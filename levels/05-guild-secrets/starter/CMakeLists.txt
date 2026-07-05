# ══════════════════════════════════════════════════════════════
#  LEVEL 5 — Guild Secrets
# ══════════════════════════════════════════════════════════════
#
# Three targets, one contract:
#
#   secret/   the guild's rune tables   (internal!)
#   cipher/   the public cipher library (uses secret INSIDE its .cpp)
#   app/      your torch                (may only use cipher)
#
# torch must compile WITHOUT secret/include ever appearing on its
# include path. The game will inspect the real compiler flags.
#
# Think about every link scope. One wrong keyword and the
# guild inspector catches you.

cmake_minimum_required(VERSION 3.16)
project(Buildhalla LANGUAGES CXX)

add_executable(torch app/main.cpp)
