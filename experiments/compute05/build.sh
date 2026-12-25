#!/bin/bash
set -eu
if [[ ${1:-} != isolated ]]; then exec env -i HOME="$HOME" PATH=/usr/bin:/bin LANG=C.UTF-8 JOBS="${JOBS:-14}" bash "$0" isolated; fi
source scripts/unified/env.sh
w="$R/.lab/compute05"
export S="$w/sdk" CPATH="$w/sdk/include" PYTHONPATH="$B/modules"
export LD_LIBRARY_PATH="$S/lib:$P/lib:$L:$U/lib"
set -x
sha256sum -c environments/sources.sha256
python scripts/unified/verify-source.py
for dep in tbb osd;do
    cmake --install ".lab/build/usd-96c1989-gcc12-py312/$dep" --prefix "$S"
done
cmake -S .lab/src/usd -DCMAKE_PROJECT_INCLUDE="$R/scripts/unified/clang14.cmake;$R/scripts/unified/sdf-identity.cmake;$R/experiments/compute05/cache-view.cmake" -B "$w/build" -G Ninja -DCMAKE_EXPORT_COMPILE_COMMANDS=ON -DCMAKE_INSTALL_PREFIX="$S" -DCMAKE_PREFIX_PATH="$S" -DCMAKE_BUILD_TYPE=Release -DCMAKE_CXX_FLAGS_RELEASE="-O2 -fno-strict-aliasing -DNDEBUG" \
 -DPXR_BUILD_{IMAGING,USD_IMAGING,USD_TOOLS,USD_VALIDATION,EXEC}=ON -DPXR_BUILD_{TESTS,USDVIEW,EXAMPLES,TUTORIALS,MONOLITHIC}=OFF \
 -DPXR_ENABLE_MATERIALX_SUPPORT=OFF -DPXR_ENABLE_{PYTHON,GL}_SUPPORT=ON -DPython3_EXECUTABLE="$P/bin/python3.12" -DPython3_INCLUDE_DIR="$P/include/python3.12" -DPython3_LIBRARY="$P/lib/libpython3.12.so" -DTBB_ROOT="$S" -DOpenSubdiv_DIR="$S/lib/cmake/OpenSubdiv"
cmake --build "$w/build" -j "$JOBS"
ninja -C "$w/build" -t deps >"$w/usd-deps.log"
if grep -E "/\.lab/(h/sdk|compute04)/|studio-deps/.*/(oneapi|tbb|opensubdiv)/" "$w/usd-deps.log"; then
    echo "Unexpected third-party headers in SDK build" >&2
    exit 2
fi
cmake --install "$w/build"
install -m 644 "$w/build/cacheView.h" "$S/include/pxr/exec/exec/cacheView.h"
cp .lab/src/usd/{LICENSE,NOTICE}.txt "$S/"
