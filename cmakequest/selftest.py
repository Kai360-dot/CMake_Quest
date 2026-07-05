"""Self-test: every level's starter must FAIL its checks and every level's
solution must PASS them. Run with:  ./play.py selftest  [level-number ...]
"""

import shutil
import tempfile
from pathlib import Path

from . import checks, ui


def _run_checks(ws, level):
    results = list(checks.run_level_checks(ws, level.meta["checks"]))
    return all(r.ok for r in results), results


def _prepare(level, tmp, with_solution):
    ws = Path(tmp) / level.id
    shutil.copytree(level.path / "starter", ws)
    if with_solution:
        sol = level.path / "solution"
        for f in sol.rglob("*"):
            if f.is_file():
                dest = ws / f.relative_to(sol)
                dest.parent.mkdir(parents=True, exist_ok=True)
                shutil.copy2(f, dest)
    return ws


def run(game, args):
    numbers = [int(a) for a in args] if args else None
    failures = 0
    with tempfile.TemporaryDirectory(prefix="cmakequest-selftest-") as tmp:
        for level in game.levels:
            if numbers and level.number not in numbers:
                continue
            # 1. starter must not already pass
            ws = _prepare(level, tmp, with_solution=False)
            ok, results = _run_checks(ws, level)
            if ok:
                failures += 1
                print(ui.red(f"✘ L{level.number} starter PASSES checks "
                             f"(should fail!)"))
            else:
                first_fail = next(r for r in results if not r.ok)
                print(ui.green(f"✔ L{level.number} starter fails as expected")
                      + ui.dim(f"  ({first_fail.label})"))
            shutil.rmtree(ws)
            # 2. solution must pass
            ws = _prepare(level, tmp, with_solution=True)
            ok, results = _run_checks(ws, level)
            if ok:
                print(ui.green(f"✔ L{level.number} solution passes "
                               f"all {len(results)} checks"))
            else:
                failures += 1
                bad = [r for r in results if not r.ok]
                print(ui.red(f"✘ L{level.number} solution FAILS:"))
                for r in bad:
                    print(ui.red(f"    {r.label}"))
                    if r.detail:
                        for line in r.detail.splitlines():
                            print(ui.dim(f"      {line}"))
            shutil.rmtree(ws)
    print()
    if failures:
        print(ui.red(f"{failures} self-test failure(s)"))
    else:
        print(ui.green("All levels are consistent: starters fail, "
                       "solutions pass."))
    return 1 if failures else 0
