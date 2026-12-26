# GCC 12 rejects the specialized bool ctor in USD 26.11.1 in C++20.
if(CMAKE_SOURCE_DIR STREQUAL CMAKE_CURRENT_SOURCE_DIR)
  cmake_language(DEFER CALL set_property TARGET cycles_hydra hdCycles PROPERTY CXX_COMPILER_LAUNCHER "${HITCH_CLANG}")
endif()
