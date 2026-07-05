"""Check engine: validates a level workspace by actually running CMake.

Checks combine three sources of truth:
  - static:     regexes over the player's CMakeLists.txt (comments stripped)
  - behavioral: cmake configure, build, and running the produced binaries
  - introspect: the CMake File API codemodel (target types, link deps,
                include paths, language standard)
"""

import json
import re
import shutil
import subprocess
from dataclasses import dataclass, field
from pathlib import Path

CONFIGURE_TIMEOUT = 120
BUILD_TIMEOUT = 180
RUN_TIMEOUT = 15


@dataclass
class CheckResult:
    label: str
    ok: bool
    detail: str = ""       # shown on failure (error excerpt, explanation)
    teach: str = ""        # a one-line lesson shown on failure


@dataclass
class BuildContext:
    """One configured+built variant of the workspace."""
    ws: Path
    build_dir: Path
    cache: dict = field(default_factory=dict)
    configured: bool = False
    built: bool = False
    targets: dict = field(default_factory=dict)   # name -> target codemodel json


def strip_comments(text: str) -> str:
    """Remove CMake line comments so instructional comments in the starter
    files can never satisfy a regex check."""
    out = []
    for line in text.splitlines():
        # naive but sufficient: our levels never put '#' inside quoted args
        out.append(line.split("#", 1)[0])
    return "\n".join(out)


def all_cmakelists(ws: Path):
    """Every CMakeLists.txt in the workspace, skipping build directories."""
    for p in sorted(ws.rglob("CMakeLists.txt")):
        if any(part.startswith(".cq-build") or part == "build" for part in p.parts):
            continue
        yield p


def tail(text: str, lines: int = 25) -> str:
    rows = text.strip().splitlines()
    return "\n".join(rows[-lines:])


def _run(cmd, cwd=None, timeout=CONFIGURE_TIMEOUT):
    try:
        proc = subprocess.run(cmd, cwd=cwd, capture_output=True, text=True,
                              timeout=timeout)
        return proc.returncode, proc.stdout + proc.stderr
    except subprocess.TimeoutExpired:
        return 124, f"Timed out after {timeout}s: {' '.join(map(str, cmd))}"
    except FileNotFoundError as e:
        return 127, str(e)


def configure(ctx: BuildContext) -> CheckResult:
    if ctx.build_dir.exists():
        shutil.rmtree(ctx.build_dir)
    query = ctx.build_dir / ".cmake" / "api" / "v1" / "query" / "codemodel-v2"
    query.parent.mkdir(parents=True, exist_ok=True)
    query.touch()
    cmd = ["cmake", "-S", str(ctx.ws), "-B", str(ctx.build_dir), "-G", "Ninja"]
    for k, v in ctx.cache.items():
        cmd.append(f"-D{k}={v}")
    rc, out = _run(cmd)
    ctx.configured = (rc == 0)
    if rc != 0:
        return CheckResult("CMake configures without errors", False,
                           detail=tail(out))
    _load_codemodel(ctx)
    return CheckResult("CMake configures without errors", True)


def _load_codemodel(ctx: BuildContext):
    reply = ctx.build_dir / ".cmake" / "api" / "v1" / "reply"
    ctx.targets = {}
    codemodels = sorted(reply.glob("codemodel-v2-*.json"))
    if not codemodels:
        return
    cm = json.loads(codemodels[-1].read_text())
    for cfg in cm.get("configurations", []):
        for t in cfg.get("targets", []):
            tj = json.loads((reply / t["jsonFile"]).read_text())
            ctx.targets[tj["name"]] = tj


def build(ctx: BuildContext) -> CheckResult:
    rc, out = _run(["cmake", "--build", str(ctx.build_dir)],
                   timeout=BUILD_TIMEOUT)
    ctx.built = (rc == 0)
    if rc != 0:
        return CheckResult("Project builds cleanly", False, detail=tail(out))
    return CheckResult("Project builds cleanly", True)


def _artifact(ctx: BuildContext, target: str):
    tj = ctx.targets.get(target)
    if not tj:
        return None
    for a in tj.get("artifacts", []):
        p = ctx.build_dir / a["path"]
        if p.exists():
            return p
    return None


def run_target(ctx: BuildContext, spec) -> CheckResult:
    target = spec["target"]
    label = spec.get("label", f"Running `{target}` produces the right output")
    exe = _artifact(ctx, target)
    if exe is None:
        return CheckResult(label, False,
                           detail=f"No executable artifact found for target "
                                  f"`{target}`. Does the target exist?")
    rc, out = _run([str(exe)], timeout=RUN_TIMEOUT)
    if rc != 0:
        return CheckResult(label, False,
                           detail=f"`{target}` exited with code {rc}:\n{tail(out)}")
    for needle in spec.get("expect", []):
        if needle not in out:
            return CheckResult(label, False,
                               detail=f"Expected the output to contain:\n"
                                      f"    {needle!r}\nbut got:\n{tail(out, 10)}",
                               teach=spec.get("teach", ""))
    for needle in spec.get("expect_not", []):
        if needle in out:
            return CheckResult(label, False,
                               detail=f"The output must NOT contain {needle!r} "
                                      f"in this configuration, but got:\n{tail(out, 10)}",
                               teach=spec.get("teach", ""))
    return CheckResult(label, True)


# ---------------------------------------------------------------- static ----

def check_match(ws: Path, spec) -> CheckResult:
    label = spec.get("label", f"CMakeLists.txt matches {spec['pattern']}")
    rel = spec.get("file", "CMakeLists.txt")
    path = ws / rel
    if not path.exists():
        return CheckResult(label, False, detail=f"{rel} does not exist.")
    text = strip_comments(path.read_text())
    if re.search(spec["pattern"], text, re.IGNORECASE | re.MULTILINE):
        return CheckResult(label, True)
    return CheckResult(label, False, detail=spec.get("message", ""),
                       teach=spec.get("teach", ""))


def check_forbid(ws: Path, spec) -> CheckResult:
    label = spec.get("label", f"No forbidden `{spec['pattern']}`")
    files = [ws / spec["file"]] if "file" in spec else list(all_cmakelists(ws))
    for path in files:
        if not path.exists():
            continue
        text = strip_comments(path.read_text())
        m = re.search(spec["pattern"], text, re.IGNORECASE | re.MULTILINE)
        if m:
            line_no = text[:m.start()].count("\n") + 1
            return CheckResult(
                label, False,
                detail=f"Found `{m.group(0).strip()}` in "
                       f"{path.relative_to(ws)} (line {line_no}).\n"
                       f"{spec.get('message', '')}",
                teach=spec.get("teach", ""))
    return CheckResult(label, True)


# ----------------------------------------------------------- introspect ----

def check_target_exists(ctx: BuildContext, spec) -> CheckResult:
    name, kind = spec["name"], spec.get("kind")
    label = spec.get("label", f"Target `{name}` exists")
    tj = ctx.targets.get(name)
    if not tj:
        known = ", ".join(sorted(ctx.targets)) or "(none)"
        return CheckResult(label, False,
                           detail=f"No target named `{name}`. "
                                  f"Targets found: {known}",
                           teach=spec.get("teach", ""))
    if kind:
        actual = tj.get("type", "")
        ok = actual == kind or (kind == "LIBRARY" and actual.endswith("LIBRARY"))
        if not ok:
            return CheckResult(label, False,
                               detail=f"`{name}` is a {actual}, expected {kind}.",
                               teach=spec.get("teach", ""))
    return CheckResult(label, True)


def check_target_links(ctx: BuildContext, spec) -> CheckResult:
    target, dep = spec["target"], spec["dep"]
    label = spec.get("label", f"`{target}` links against `{dep}`")
    tj = ctx.targets.get(target)
    if not tj:
        return CheckResult(label, False, detail=f"No target named `{target}`.")
    deps = {d["id"].split("::")[0] for d in tj.get("dependencies", [])}
    if dep in deps:
        return CheckResult(label, True)
    return CheckResult(label, False,
                       detail=f"`{target}` does not depend on `{dep}`. "
                              f"Its dependencies: {sorted(deps) or '(none)'}",
                       teach=spec.get("teach", ""))


def _include_paths(tj) -> list:
    paths = []
    for cg in tj.get("compileGroups", []):
        for inc in cg.get("includes", []):
            paths.append(inc["path"].replace("\\", "/"))
    return paths


def check_target_includes(ctx: BuildContext, spec, want: bool) -> CheckResult:
    target, needle = spec["target"], spec["needle"]
    default = (f"`{target}` sees headers from …{needle}…" if want else
               f"`{target}` must NOT see headers from …{needle}… (keep it private!)")
    label = spec.get("label", default)
    tj = ctx.targets.get(target)
    if not tj:
        return CheckResult(label, False, detail=f"No target named `{target}`.")
    paths = _include_paths(tj)
    has = any(needle in p for p in paths)
    if has == want:
        return CheckResult(label, True)
    if want:
        detail = (f"`{target}` compiles without `{needle}` on its include path.\n"
                  f"Include paths: {paths or '(none)'}")
    else:
        detail = (f"`{target}`'s include path leaks `{needle}`:\n"
                  f"  {paths}\n"
                  f"A dependency that is an implementation detail must be "
                  f"linked PRIVATE so its usage requirements do not propagate.")
    return CheckResult(label, False, detail=detail, teach=spec.get("teach", ""))


def check_std_at_least(ctx: BuildContext, spec) -> CheckResult:
    target, minimum = spec["target"], int(spec["min"])
    label = spec.get("label", f"`{target}` compiles as C++{minimum} or newer")
    tj = ctx.targets.get(target)
    if not tj:
        return CheckResult(label, False, detail=f"No target named `{target}`.")
    def rank(std):
        # chronological order of C++ standards; 98 predates 11/14/17/...
        return std + 100 if std < 90 else std

    stds = []
    for cg in tj.get("compileGroups", []):
        std = cg.get("languageStandard", {}).get("standard")
        if std:
            stds.append(int(std))
    if stds and min(rank(s) for s in stds) >= rank(minimum):
        return CheckResult(label, True)
    got = f"C++{stds[0]}" if stds else "the compiler default"
    return CheckResult(label, False,
                       detail=f"`{target}` is being compiled with {got}, "
                              f"but this level requires at least C++{minimum} "
                              f"declared on the target itself.",
                       teach=spec.get("teach", ""))


# -------------------------------------------------------------- pipeline ----

def _static_checks(ws, specs):
    for spec in specs:
        if spec["type"] == "match":
            yield check_match(ws, spec)
        elif spec["type"] == "forbid":
            yield check_forbid(ws, spec)


def _build_checks(ctx, specs):
    """Checks that need a configured+built tree, in spec order."""
    for spec in specs:
        t = spec["type"]
        if t == "target_exists":
            yield check_target_exists(ctx, spec)
        elif t == "target_links":
            yield check_target_links(ctx, spec)
        elif t == "target_includes":
            yield check_target_includes(ctx, spec, want=True)
        elif t == "target_not_includes":
            yield check_target_includes(ctx, spec, want=False)
        elif t == "std_at_least":
            yield check_std_at_least(ctx, spec)
        elif t == "run":
            yield run_target(ctx, spec)


def run_level_checks(ws: Path, checks: list):
    """Run all checks for a level. Yields CheckResult in order; stops after
    the first failure (later checks would be meaningless noise)."""
    static = [c for c in checks if c["type"] in ("match", "forbid")]
    main = [c for c in checks if c["type"] not in ("match", "forbid", "variant")]
    variants = [c for c in checks if c["type"] == "variant"]

    failed = False
    for res in _static_checks(ws, static):
        yield res
        if not res.ok:
            return

    ctx = BuildContext(ws=ws, build_dir=ws / ".cq-build")
    res = configure(ctx)
    yield res
    if not res.ok:
        return
    res = build(ctx)
    yield res
    if not res.ok:
        return

    for res in _build_checks(ctx, main):
        yield res
        if not res.ok:
            return

    for var in variants:
        cache = var["cache"]
        suffix = "-".join(f"{k}_{v}" for k, v in cache.items())
        vlabel = var.get("label",
                         "with " + " ".join(f"-D{k}={v}" for k, v in cache.items()))
        vctx = BuildContext(ws=ws, build_dir=ws / f".cq-build-{suffix}",
                            cache=cache)
        res = configure(vctx)
        res.label = f"[{vlabel}] {res.label}"
        yield res
        if not res.ok:
            return
        res = build(vctx)
        res.label = f"[{vlabel}] {res.label}"
        yield res
        if not res.ok:
            return
        for res in _build_checks(vctx, var.get("checks", [])):
            res.label = f"[{vlabel}] {res.label}"
            yield res
            if not res.ok:
                return
