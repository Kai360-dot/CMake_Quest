cmake_minimum_required(VERSION 3.16)
project(Buildhalla LANGUAGES CXX)

add_library(vault vault/src/power.cpp)
target_include_directories(vault PUBLIC vault/include)

add_library(gear gear/src/gear.cpp)
target_include_directories(gear PUBLIC gear/include)
target_link_libraries(gear PRIVATE vault)

add_executable(golem app/main.cpp)
target_compile_features(golem PRIVATE cxx_std_23)
target_link_libraries(golem PRIVATE gear)
