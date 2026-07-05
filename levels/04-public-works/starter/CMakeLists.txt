# ══════════════════════════════════════════════════════════════
#  LEVEL 4 — Public Works
# ══════════════════════════════════════════════════════════════
#
# Project layout (how real libraries ship):
#
#   furnace/include/furnace/heat.h    <- public header
#   furnace/src/heat.cpp              <- implementation
#   app/main.cpp                      <- consumer
#
# Your quest:
#   1. add_library(furnace ...) from furnace/src/heat.cpp
#   2. Declare furnace's include dir ON THE TARGET, with the
#      right visibility keyword.
#   3. Link torch against furnace. Do NOT touch torch's include
#      paths — the link must deliver them.
#
# FORBIDDEN: the global include_directories() command.

cmake_minimum_required(VERSION 3.16)
project(Buildhalla LANGUAGES CXX)

add_executable(torch app/main.cpp)
