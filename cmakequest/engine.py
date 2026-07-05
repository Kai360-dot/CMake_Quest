"""Game engine: levels, progress, and the interactive shell."""

import json
import os
import shlex
import shutil
import subprocess
import sys
from dataclasses import dataclass
from pathlib import Path

from . import checks, ui

GAME_ROOT = Path(__file__).resolve().parent.parent
LEVELS_DIR = GAME_ROOT / "levels"
WORKSPACE_DIR = GAME_ROOT / "workspace"
PROGRESS_FILE = GAME_ROOT / ".progress.json"

RANKS = [
    (0, "Apprentice Smith"),
    (300, "Journeyman Smith"),
    (600, "Forge Smith"),
    (950, "Master Artificer"),
    (1300, "FORGE MASTER"),
]


@dataclass
class Level:
    path: Path
    meta: dict

    @property
    def id(self):     return self.meta["id"]
    @property
    def number(self): return self.meta["n"]
    @property
    def title(self):  return self.meta["title"]
    @property
    def xp(self):     return self.meta["xp"]
    @property
    def workspace(self): return WORKSPACE_DIR / self.id


def load_levels():
    levels = []
    for d in sorted(LEVELS_DIR.iterdir()):
        meta_file = d / "level.json"
        if meta_file.exists():
            levels.append(Level(d, json.loads(meta_file.read_text())))
    levels.sort(key=lambda l: l.number)
    return levels


class Game:
    def __init__(self):
        self.levels = load_levels()
        self.progress = self._load_progress()

    # ------------------------------------------------------------ state --

    def _load_progress(self):
        if PROGRESS_FILE.exists():
            return json.loads(PROGRESS_FILE.read_text())
        return {"completed": {}, "current": None, "hints": {}}

    def _save(self):
        PROGRESS_FILE.write_text(json.dumps(self.progress, indent=2))

    @property
    def xp(self):
        return sum(e["xp"] for e in self.progress["completed"].values())

    @property
    def total_xp(self):
        return sum(l.xp for l in self.levels)

    def rank(self):
        current = RANKS[0][1]
        for threshold, name in RANKS:
            if self.xp >= threshold:
                current = name
        return current

    def level_by_number(self, n):
        for l in self.levels:
            if l.number == n:
                return l
        return None

    def current_level(self):
        cid = self.progress.get("current")
        for l in self.levels:
            if l.id == cid:
                return l
        return None

    def is_unlocked(self, level):
        if os.environ.get("CMAKEQUEST_UNLOCK"):
            return True
        if level.number == 1:
            return True
        prev = self.level_by_number(level.number - 1)
        return prev is not None and prev.id in self.progress["completed"]

    def is_complete(self, level):
        return level.id in self.progress["completed"]

    # ---------------------------------------------------------- commands --

    def cmd_levels(self, *_):
        print()
        print(ui.title_box("THE FORGE OF BUILDHALLA — QUEST MAP"))
        print()
        for l in self.levels:
            done = self.is_complete(l)
            unlocked = self.is_unlocked(l)
            if done:
                mark, name = ui.green("✔"), ui.dim(l.title)
            elif unlocked:
                mark, name = ui.orange("▶"), ui.bold(l.title)
            else:
                mark, name = ui.dim("🔒"), ui.dim("???")
            xp = ui.gold(f"{l.xp} XP")
            teaches = ui.dim(l.meta.get("teaches", "")) if unlocked else ""
            print(f"  {mark} {l.number:>2}. {name:<40} {xp}")
            if teaches:
                print(f"        {teaches}")
        print()
        print(f"  {ui.xp_bar(self.xp, self.total_xp)}   "
              f"Rank: {ui.magenta(ui.bold(self.rank()))}")
        print()

    def cmd_start(self, *args):
        if not args:
            print("Usage: start <level-number>")
            return
        try:
            n = int(args[0])
        except ValueError:
            print("Usage: start <level-number>")
            return
        level = self.level_by_number(n)
        if not level:
            print(f"No level {n}.")
            return
        if not self.is_unlocked(level):
            print(ui.red(f"Level {n} is still locked — "
                         f"complete level {n - 1} first."))
            return
        ws = level.workspace
        if not ws.exists():
            shutil.copytree(level.path / "starter", ws)
        self.progress["current"] = level.id
        self._save()
        self.cmd_brief()

    def cmd_brief(self, *_):
        level = self.current_level()
        if not level:
            print("No active level. Try: start 1")
            return
        m = level.meta
        print()
        print(ui.title_box(f"LEVEL {level.number} — {level.title.upper()}"))
        print()
        print(ui.wrap(ui.dim(m["story"]), indent="  "))
        print()
        print(f"  {ui.orange('⚒ YOUR QUEST')}")
        print(ui.wrap(m["goal"], indent="  "))
        print()
        if m.get("docs"):
            print(f"  {ui.cyan('📜 SCROLLS (commands you will need)')}")
            for d in m["docs"]:
                print(f"     {ui.cyan(d)}")
            print()
        print(f"  {ui.yellow('🗺 WORKSPACE')}  {level.workspace}")
        self._print_tree(level.workspace)
        print()
        print(ui.dim("  Edit the CMakeLists.txt (try `edit`), "
                     "then run `check`. Stuck? `hint`."))
        print()

    def _print_tree(self, root: Path):
        entries = []
        for p in sorted(root.rglob("*")):
            if any(part.startswith(".cq-build") for part in p.parts):
                continue
            entries.append(p)
        for p in entries:
            rel = p.relative_to(root)
            depth = len(rel.parts) - 1
            icon = "📁" if p.is_dir() else ("🔧" if p.name == "CMakeLists.txt" else "  ")
            print(f"     {'  ' * depth}{icon} {rel.parts[-1]}")

    def cmd_check(self, *_):
        level = self.current_level()
        if not level:
            print("No active level. Try: start 1")
            return
        if not level.workspace.exists():
            print("Workspace missing — run `start` again.")
            return
        print()
        print(ui.dim(f"  Stoking the forge for level {level.number}…"))
        print()
        all_ok = True
        for res in checks.run_level_checks(level.workspace,
                                           level.meta["checks"]):
            if res.ok:
                print(ui.check_pass(res.label))
            else:
                all_ok = False
                print(ui.check_fail(res.label))
                if res.detail:
                    print()
                    for line in res.detail.splitlines():
                        print(ui.dim(f"      {line}"))
                if res.teach:
                    print()
                    print(f"      {ui.cyan('💡 ' + res.teach)}")
        print()
        if all_ok:
            self._complete(level)
        else:
            print(ui.yellow("  The forge sputters. Fix it and `check` again."))
            print()

    def _complete(self, level):
        first_time = not self.is_complete(level)
        if first_time:
            self.progress["completed"][level.id] = {"xp": level.xp}
            self._save()
        print(ui.gold(ui.VICTORY_FLAME))
        print(ui.title_box(f"⚒  LEVEL {level.number} FORGED  ⚒"))
        print()
        if first_time:
            print(f"  {ui.gold(f'+{level.xp} XP')}   "
                  f"{ui.xp_bar(self.xp, self.total_xp)}")
            print(f"  Rank: {ui.magenta(ui.bold(self.rank()))}")
        else:
            print(ui.dim("  (already conquered — no new XP)"))
        lesson = level.meta.get("lesson")
        if lesson:
            print()
            print(f"  {ui.cyan('📖 WHAT YOU LEARNED')}")
            print(ui.wrap(lesson, indent="  "))
        nxt = self.level_by_number(level.number + 1)
        print()
        if nxt:
            print(f"  Next: {ui.bold(f'start {nxt.number}')} — "
                  f"{ui.orange(nxt.title)}")
        else:
            print(ui.gold(ui.bold("  🏆 You have restored the Forge of "
                                  "Buildhalla. You are a FORGE MASTER. 🏆")))
        print()

    def cmd_hint(self, *_):
        level = self.current_level()
        if not level:
            print("No active level. Try: start 1")
            return
        hints = level.meta.get("hints", [])
        used = self.progress["hints"].get(level.id, 0)
        if used >= len(hints):
            print(ui.dim("  The old master has no more hints for this level. "
                         "Perhaps read the scrolls: `brief`."))
            return
        print()
        print(f"  {ui.yellow('🔮 HINT')} "
              f"{ui.dim(f'({used + 1}/{len(hints)})')}")
        print(ui.wrap(hints[used], indent="  "))
        print()
        self.progress["hints"][level.id] = used + 1
        self._save()

    def cmd_edit(self, *_):
        level = self.current_level()
        if not level:
            print("No active level. Try: start 1")
            return
        target = level.workspace / "CMakeLists.txt"
        editor = os.environ.get("EDITOR") or os.environ.get("VISUAL")
        if editor:
            subprocess.call([*shlex.split(editor), str(target)])
        else:
            print(f"  Open this file in your editor:\n    {target}")
            print(ui.dim("  (set $EDITOR to have `edit` open it for you)"))

    def cmd_path(self, *_):
        level = self.current_level()
        if level:
            print(level.workspace)
        else:
            print("No active level.")

    def cmd_reset(self, *_):
        level = self.current_level()
        if not level:
            print("No active level.")
            return
        if level.workspace.exists():
            shutil.rmtree(level.workspace)
        shutil.copytree(level.path / "starter", level.workspace)
        print(f"  Level {level.number} workspace reforged from scratch.")

    def cmd_solve(self, *_):
        level = self.current_level()
        if not level:
            print("No active level.")
            return
        answer = input(ui.yellow("  Surrender to the old master? He will write "
                                 "the CMakeLists for you. [y/N] ")).strip().lower()
        if answer != "y":
            print(ui.dim("  Wise. The forge respects persistence."))
            return
        sol = level.path / "solution"
        for f in sol.rglob("*"):
            if f.is_file():
                dest = level.workspace / f.relative_to(sol)
                dest.parent.mkdir(parents=True, exist_ok=True)
                shutil.copy2(f, dest)
        print(ui.dim("  The solution has been copied into your workspace. "
                     "Study it, then run `check`."))

    def cmd_progress(self, *_):
        print()
        print(f"  {ui.xp_bar(self.xp, self.total_xp)}")
        print(f"  Rank: {ui.magenta(ui.bold(self.rank()))}")
        done = len(self.progress["completed"])
        print(f"  Levels forged: {done}/{len(self.levels)}")
        print()

    def cmd_next(self, *_):
        for l in self.levels:
            if not self.is_complete(l) and self.is_unlocked(l):
                self.cmd_start(str(l.number))
                return
        print(ui.gold("  Nothing left to forge — you have beaten the game!"))

    def cmd_help(self, *_):
        rows = [
            ("levels", "show the quest map"),
            ("start <n>", "begin (or return to) level n"),
            ("brief", "re-read the current level briefing"),
            ("edit", "open the current CMakeLists.txt in $EDITOR"),
            ("check", "fire the forge: run CMake and judge your work"),
            ("hint", "reveal the next hint for the current level"),
            ("next", "jump to the first unfinished level"),
            ("path", "print the current workspace path"),
            ("reset", "restore the current level's starter files"),
            ("solve", "give up and see the solution"),
            ("progress", "show XP and rank"),
            ("quit", "leave the forge (progress is saved)"),
        ]
        print()
        for cmd, desc in rows:
            print(f"  {ui.orange(cmd.ljust(12))} {desc}")
        print()

    # -------------------------------------------------------------- REPL --

    COMMANDS = {
        "levels": cmd_levels, "ls": cmd_levels, "map": cmd_levels,
        "start": cmd_start, "brief": cmd_brief, "check": cmd_check,
        "hint": cmd_hint, "edit": cmd_edit, "path": cmd_path,
        "reset": cmd_reset, "solve": cmd_solve, "progress": cmd_progress,
        "next": cmd_next, "help": cmd_help,
    }

    def dispatch(self, argv):
        cmd, *rest = argv
        fn = self.COMMANDS.get(cmd)
        if fn is None:
            print(f"Unknown command: {cmd} (try `help`)")
            return
        fn(self, *rest)

    def repl(self):
        print(ui.orange(ui.BANNER))
        print(ui.dim("        The Forge of Buildhalla — learn modern CMake "
                     "by rebuilding it".center(62)))
        print()
        if self.xp == 0:
            print(ui.wrap(
                "The great Forge of Buildhalla has gone cold. Its build "
                "scripts — ancient, tangled, full of globs and global "
                "flags — finally collapsed. You are the new apprentice. "
                "Relight the forge, one CMakeLists.txt at a time.", indent="  "))
            print()
            print(f"  Type {ui.orange('start 1')} to begin, "
                  f"or {ui.orange('help')} for commands.")
        else:
            print(f"  Welcome back, {ui.magenta(ui.bold(self.rank()))}. "
                  f"{ui.xp_bar(self.xp, self.total_xp)}")
            print(f"  Type {ui.orange('next')} to continue your quest.")
        print()
        while True:
            try:
                line = input(ui.orange("⚒ forge> ")).strip()
            except (EOFError, KeyboardInterrupt):
                print()
                break
            if not line:
                continue
            if line in ("quit", "exit", "q"):
                break
            self.dispatch(shlex.split(line))
        print(ui.dim("  The embers keep glowing. Your progress is saved.\n"))


def main(argv=None):
    argv = list(sys.argv[1:] if argv is None else argv)
    game = Game()
    if not argv:
        game.repl()
    elif argv[0] == "selftest":
        from . import selftest
        sys.exit(selftest.run(game, argv[1:]))
    else:
        game.dispatch(argv)
