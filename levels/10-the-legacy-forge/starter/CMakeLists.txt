# ══════════════════════════════════════════════════════════════
#  BOSS LEVEL — The Legacy Forge
# ══════════════════════════════════════════════════════════════
#  Below is the old master's ORIGINAL blueprint, preserved exactly
#  as the day the forge collapsed. Run `check` to watch it fail.
#  Then rewrite it — modern style, no mercy.
# ══════════════════════════════════════════════════════════════

cmake_minimum_required(VERSION 3.16)
project(LegacyForge)

# just force the standard everywhere, works on my machine
set(CMAKE_CXX_FLAGS "${CMAKE_CXX_FLAGS} -std=c++17")

# headers for everyone!
include_directories(gear/include)
include_directories(vault/include)

# saves typing when we add files (what could go wrong)
file(GLOB GEAR_SOURCES gear/src/*.cpp)
file(GLOB VAULT_SOURCES vault/src/*.cpp)

add_library(vault ${VAULT_SOURCES})
add_library(gear ${GEAR_SOURCES})

# everything links everything, saves thinking
link_libraries(gear vault)

add_executable(golem app/main.cpp)
