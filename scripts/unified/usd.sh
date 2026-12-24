#!/bin/bash
set -eu
if [[ ${1:-} != isolated ]]; then exec env -i HOME="$HOME" PATH=/usr/bin:/bin LANG=C.UTF-8 JOBS="${JOBS:-14}" bash "$0" isolated; fi
source "$(dirname "$0")/env.sh"
sha256sum -c environments/sources.sha256
python scripts/unified/verify-source.py
for dep in tbb osd;do
    cmake --install ".lab/build/usd-96c1989-gcc12-py312/$dep" --prefix "$S"
done
cmake -S .lab/src/usd -DCMAKE_PROJECT_INCLUDE="$R/scripts/unified/clang14.cmake;$R/scripts/unified/sdf-identity.cmake" -B "$B/build-usd" -G Ninja -DCMAKE_EXPORT_COMPILE_COMMANDS=ON -DCMAKE_INSTALL_PREFIX="$S" -DCMAKE_PREFIX_PATH="$S" -DCMAKE_BUILD_TYPE=Release -DCMAKE_CXX_FLAGS_RELEASE="-O2 -fno-strict-aliasing -DNDEBUG" \
 -DPXR_BUILD_{IMAGING,USD_IMAGING,USD_TOOLS,USD_VALIDATION}=ON -DPXR_BUILD_{TESTS,USDVIEW,EXEC,EXAMPLES,TUTORIALS,MONOLITHIC}=OFF \
 -DPXR_ENABLE_{PYTHON,GL}_SUPPORT=ON -DPython3_EXECUTABLE="$P/bin/python3.12" -DPython3_INCLUDE_DIR="$P/include/python3.12" -DPython3_LIBRARY="$P/lib/libpython3.12.so" -DTBB_ROOT="$S" -DOpenSubdiv_DIR="$S/lib/cmake/OpenSubdiv"
cmake --build "$B/build-usd" -j "$JOBS"
ninja -C "$B/build-usd" -t deps >"$B/usd-deps.log"
if grep -E "studio-deps/.*/(oneapi|tbb|opensubdiv)/" "$B/usd-deps.log"; then
    echo "Unexpected third-party headers in SDK build" >&2
    exit 2
fi
cmake --install "$B/build-usd"
cp .lab/src/usd/{LICENSE,NOTICE}.txt "$S/"
python scripts/unified/manifest.py
