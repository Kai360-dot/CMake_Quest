# ══════════════════════════════════════════════════════════════
#  LEVEL 3 — The Ember Library
# ══════════════════════════════════════════════════════════════
#
# Turn src/ember.cpp into a LIBRARY target named `ember`,
# then LINK it into torch. Don't just append ember.cpp to the
# executable — that's hoarding, not engineering.

cmake_minimum_required(VERSION 3.16)
project(Buildhalla LANGUAGES CXX)

add_executable(torch src/main.cpp)
