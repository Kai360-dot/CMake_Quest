cmake_minimum_required(VERSION 3.16)
project(Buildhalla LANGUAGES CXX)

add_library(secret secret/src/runes.cpp)
target_include_directories(secret PUBLIC secret/include)

add_library(cipher cipher/src/cipher.cpp)
target_include_directories(cipher PUBLIC cipher/include)
target_link_libraries(cipher PRIVATE secret)

add_executable(torch app/main.cpp)
target_link_libraries(torch PRIVATE cipher)
