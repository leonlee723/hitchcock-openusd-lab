#!/bin/bash
set -e
source ../../scripts/opendcc/native-env.sh
export CC=$U/bin/clang-14 CXX=$U/bin/clang++-14
cmake -S src/usd -B build/usd -G Ninja -DCMAKE_INSTALL_PREFIX=$P -DCMAKE_BUILD_TYPE=Release -DCMAKE_CXX_FLAGS_RELEASE="-O0 -DNDEBUG" -DPXR_BUILD_TESTS=OFF -DPXR_BUILD_EXAMPLES=OFF -DPXR_BUILD_TUTORIALS=OFF -DPXR_BUILD_USDVIEW=OFF -DPython3_EXECUTABLE=/usr/bin/python3.10 -DPython3_INCLUDE_DIR=$U/include/python3.10 -DPython3_LIBRARY=$L/libpython3.10.so -DTBB_ROOT_DIR=$P -DOPENSUBDIV_ROOT_DIR=$U -DBOOST_ROOT=$U -DBOOST_LIBRARYDIR=$L -DCMAKE_POLICY_DEFAULT_CMP0167=OLD
cmake --build build/usd -j "${JOBS:-14}"
cmake --install build/usd
