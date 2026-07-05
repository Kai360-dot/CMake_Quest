# ══════════════════════════════════════════════════════════════
#  LEVEL 6 — Standard Issue
# ══════════════════════════════════════════════════════════════
#
# Run `check` right now and watch the build fail: main.cpp uses
# C++23 (std::println, concepts) and the compiler default is older.
#
# Fix it the modern way: declare the LANGUAGE REQUIREMENT on the
# target. Do not set global variables, do not hand-roll -std flags.
#
# FORBIDDEN: set(CMAKE_CXX_STANDARD ...), CMAKE_CXX_FLAGS

cmake_minimum_required(VERSION 3.16)
project(Buildhalla LANGUAGES CXX)

add_executable(torch src/main.cpp)
