# ⚒ CMake Quest — The Forge of Buildhalla

A terminal game that teaches **modern CMake** the only way that sticks:
by making you write real `CMakeLists.txt` files for real C++ projects,
and judging them with a real CMake.

There are games for git, vim, and regex. This one is for the build system
everyone uses and nobody learns properly.

```
./play.py
⚒ forge> start 1
```

## How it works

Each level drops C++ source files and a broken (or missing) `CMakeLists.txt`
into `workspace/<level>/`. You edit the file with **your own editor**, then run
`check`. The game doesn't just grep your file — it fires the forge:

- **configures and builds** your project with CMake + Ninja,
- **runs the binaries** and checks their output,
- **introspects your targets** through the CMake File API — it can see your
  real include paths, link dependencies, and language standard, so it knows
  whether that dependency you were told to keep PRIVATE actually leaked,
- and rejects **forbidden anti-patterns** (`file(GLOB)`, global
  `include_directories()`, `CMAKE_CXX_FLAGS` surgery, …).

Anti-patterns don't just fail a lint rule — they fail *for real*. Try
`file(GLOB)` on level 2 and the half-finished `dragon_wip.cpp` lying in `src/`
will torch your build. That's the lesson.

## The quest

| # | Level | Teaches |
|---|-------|---------|
| 1 | First Spark | `cmake_minimum_required` · `project()` · `add_executable()` — targets are the atoms |
| 2 | Feed the Flame | list sources explicitly; the `file(GLOB)` trap |
| 3 | The Ember Library | `add_library()` · `target_link_libraries()` with explicit scope |
| 4 | Public Works | `target_include_directories(PUBLIC)` — usage requirements travel with the target |
| 5 | Guild Secrets | PRIVATE dependencies; the game inspects your compile flags for leaks |
| 6 | Standard Issue | `target_compile_features(cxx_std_23)` instead of global flags |
| 7 | Threads of Fate | `find_package()` and imported `Namespace::Target`s |
| 8 | Choose Your Path | `option()` · `target_compile_definitions()` · generator expressions (built twice: ON and OFF) |
| 9 | The Great Hall | `add_subdirectory()` — components own their blueprints |
| 10 | ⚔ BOSS: The Legacy Forge | refactor a collapsed legacy CMakeLists into modern CMake |

1490 XP total. Ranks from **Apprentice Smith** to **FORGE MASTER**.
Progress persists in `.progress.json`; levels unlock in order.

## Commands

```
levels        the quest map              hint     progressive hints (3/level)
start <n>     begin level n              edit     open CMakeLists in $EDITOR
brief         re-read the briefing       reset    restore starter files
check         run CMake and be judged    solve    surrender; study the solution
next          first unfinished level     progress XP and rank
```

Every command also works one-shot: `./play.py check`, `./play.py start 3`, …

## Requirements

- Python 3.8+ (stdlib only, nothing to install)
- CMake ≥ 3.20 and Ninja
- A C++ compiler with C++23 support for levels 6 and 10 (GCC 14+, Clang 17+)

## For tinkerers

- `CMAKEQUEST_UNLOCK=1 ./play.py` unlocks all levels.
- `./play.py selftest` verifies every level: the starter must fail its checks
  and the solution must pass them. Run it after editing or adding levels.
- A level is just a folder in `levels/`: `level.json` (story, hints, checks) +
  `starter/` + `solution/`. Check types: `match`, `forbid` (regexes over
  comment-stripped CMakeLists), `target_exists`, `target_links`,
  `target_includes`, `target_not_includes`, `std_at_least` (File API),
  `run` (execute and match output), and `variant` (rebuild with different
  cache flags). Add a folder, run the selftest, and your level is live.
