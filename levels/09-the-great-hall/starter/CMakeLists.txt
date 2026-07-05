# ══════════════════════════════════════════════════════════════
#  LEVEL 9 — The Great Hall            (ROOT blueprint)
# ══════════════════════════════════════════════════════════════
#
# The hall has two wings, each with its own (empty) CMakeLists.txt:
#
#   forge/   -> must provide the library `forge_core`
#   app/     -> must provide the executable `torch`
#
# Your quest spans THREE files:
#   * this root file: project setup + add_subdirectory() for each
#     wing — and NOTHING else. No targets in the root file.
#   * forge/CMakeLists.txt and app/CMakeLists.txt: fill them in.
#
# Remember: paths inside a wing are relative to that wing.

cmake_minimum_required(VERSION 3.16)
project(Buildhalla LANGUAGES CXX)
