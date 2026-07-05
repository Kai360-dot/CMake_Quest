# ══════════════════════════════════════════════════════════════
#  LEVEL 7 — Threads of Fate
# ══════════════════════════════════════════════════════════════
#
# main.cpp summons four std::thread ghost smiths. Thread support
# is a SYSTEM dependency — different on every platform.
#
# Your quest:
#   1. Ask CMake to find it:  find_package(Threads REQUIRED)
#   2. Link the IMPORTED target it provides into torch.
#
# FORBIDDEN: hardcoding -pthread or -lpthread. That's guessing
# another platform's flags; imported targets KNOW them.

cmake_minimum_required(VERSION 3.16)
project(Buildhalla LANGUAGES CXX)

add_executable(torch src/main.cpp)
target_compile_features(torch PRIVATE cxx_std_17)
