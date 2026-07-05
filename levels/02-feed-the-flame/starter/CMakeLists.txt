# ══════════════════════════════════════════════════════════════
#  LEVEL 2 — Feed the Flame
# ══════════════════════════════════════════════════════════════
#
# main.cpp now calls spark_count(), which lives in src/sparks.cpp.
# Add it to the target — but look inside src/ first. Not every
# file in there deserves to be built…

cmake_minimum_required(VERSION 3.16)
project(Buildhalla LANGUAGES CXX)

add_executable(torch src/main.cpp)
