cmake_minimum_required(VERSION 3.16)
project(Buildhalla LANGUAGES CXX)

add_executable(torch src/main.cpp)
target_compile_features(torch PRIVATE cxx_std_23)
