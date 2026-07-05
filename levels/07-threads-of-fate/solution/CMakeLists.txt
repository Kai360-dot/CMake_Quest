cmake_minimum_required(VERSION 3.16)
project(Buildhalla LANGUAGES CXX)

find_package(Threads REQUIRED)

add_executable(torch src/main.cpp)
target_compile_features(torch PRIVATE cxx_std_17)
target_link_libraries(torch PRIVATE Threads::Threads)
