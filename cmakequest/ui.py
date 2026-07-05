"""Terminal UI helpers: colors, boxes, banners."""

import os
import sys
import textwrap

_COLOR = sys.stdout.isatty() or bool(os.environ.get("FORCE_COLOR"))


def _c(code: str, s: str) -> str:
    if not _COLOR:
        return s
    return f"\033[{code}m{s}\033[0m"


def bold(s):    return _c("1", s)
def dim(s):     return _c("2", s)
def red(s):     return _c("31", s)
def green(s):   return _c("32", s)
def yellow(s):  return _c("33", s)
def blue(s):    return _c("34", s)
def magenta(s): return _c("35", s)
def cyan(s):    return _c("36", s)
def orange(s):  return _c("38;5;208", s)
def gold(s):    return _c("38;5;220", s)


BANNER = r"""
        (            (
        )\ )      )  )\ )
       (()/(   ( /( (()/(     (
        /(_))  )\()) /(_))   ))\
       (_))   ((_)\ (_))    /((_)
       / __|  |  \/  |  __ _ | |__  ___
      | (__   | |\/| | / _` || / / / -_)
       \___|  |_|  |_| \__,_||_\_\ \___|
        ___                     _
       / _ \  _  _  ___  ___ | |_
      | (_) || || |/ -_)(_-< |  _|
       \__\_\ \_,_|\___|/__/  \__|
"""

FLAME = r"""
                 )
                ) \
              / ) (
              \(_)/
"""

VICTORY_FLAME = r"""
              (  .      )
           )           (              )
                 .  '   .   '  .  '  .
        (    , )(  .   )(   .  ,)(  , )
         .' ) ( . )   ,  ( ,     )   ( ,
      ). , ( .   (  ) ( , ')  .' (  ,    )
     (_,) . ), ) _) _,')  (, ) '. )  ,. (' )
"""


def hr(char="─", width=62):
    return dim(char * width)


def title_box(text: str, width: int = 62) -> str:
    inner = width - 2
    top = "╔" + "═" * inner + "╗"
    mid = "║" + text.center(inner) + "║"
    bot = "╚" + "═" * inner + "╝"
    return "\n".join(orange(l) for l in (top, mid, bot))


def wrap(text: str, width: int = 62, indent: str = "") -> str:
    out = []
    for para in text.split("\n"):
        if not para.strip():
            out.append("")
            continue
        out.append(textwrap.fill(para, width=width,
                                 initial_indent=indent, subsequent_indent=indent))
    return "\n".join(out)


def check_pass(label: str) -> str:
    return f"  {green('✔')} {label}"


def check_fail(label: str) -> str:
    return f"  {red('✘')} {bold(label)}"


def xp_bar(xp: int, total: int, width: int = 30) -> str:
    filled = int(width * min(xp, total) / total) if total else 0
    bar = gold("█" * filled) + dim("░" * (width - filled))
    return f"[{bar}] {xp}/{total} XP"
