# ══════════════════════════════════════════════════════════════
#  LEVEL 8 — Choose Your Path
# ══════════════════════════════════════════════════════════════
#
# main.cpp contains an #ifdef WITH_LORE block. Your quest:
#
#   1. Declare a user-facing switch:  option(WITH_LORE "..." OFF)
#   2. When it's ON, compile torch with the WITH_LORE definition.
#      Attach it to the TARGET — bonus style points for a
#      generator expression:  $<$<BOOL:${WITH_LORE}>:WITH_LORE>
#
# The game will configure your project TWICE (-DWITH_LORE=ON and
# =OFF) and run both torches. Both must behave.

cmake_minimum_required(VERSION 3.16)
project(Buildhalla LANGUAGES CXX)

add_executable(torch src/main.cpp)
