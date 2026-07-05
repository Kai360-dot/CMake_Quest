cmake_minimum_required(VERSION 3.16)
project(Buildhalla LANGUAGES CXX)

option(WITH_LORE "Bake the chronicle of lore into the torch" OFF)

add_executable(torch src/main.cpp)
target_compile_definitions(torch PRIVATE $<$<BOOL:${WITH_LORE}>:WITH_LORE>)
