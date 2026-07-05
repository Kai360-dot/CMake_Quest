cmake_minimum_required(VERSION 3.16)
project(Buildhalla LANGUAGES CXX)

add_executable(torch
    src/main.cpp
    src/sparks.cpp
)
