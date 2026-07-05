cmake_minimum_required(VERSION 3.16)
project(Buildhalla LANGUAGES CXX)

add_library(furnace furnace/src/heat.cpp)
target_include_directories(furnace PUBLIC furnace/include)

add_executable(torch app/main.cpp)
target_link_libraries(torch PRIVATE furnace)
