cmake_minimum_required(VERSION 3.16)
project(Buildhalla LANGUAGES CXX)

add_library(ember src/ember.cpp)

add_executable(torch src/main.cpp)
target_link_libraries(torch PRIVATE ember)
