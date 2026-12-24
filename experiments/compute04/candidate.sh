#!/bin/bash
set -euo pipefail
if [[ ${1:-} != isolated ]]; then exec env -i HOME="$HOME" PATH=/usr/bin:/bin LANG=C.UTF-8 bash "$0" isolated; fi
source scripts/unified/env.sh
w="$R/.lab/compute04"
b="$w/feature"
export S="$b/sdk" CPATH="$b/sdk/include" PYTHONPATH="$B/modules"
export LD_LIBRARY_PATH="$S/lib:$P/lib:$L:$U/lib"
flags="-O2 -fno-strict-aliasing -DNDEBUG"
bash experiments/compute04/prepare.sh
python scripts/unified/verify-source.py
sha256sum -c environments/sources.sha256
for dep in tbb osd; do
    cmake --install ".lab/build/usd-96c1989-gcc12-py312/$dep" --prefix "$S"
done
test -f "$w/xt.deb" || curl -fsSL https://archive.ubuntu.com/ubuntu/pool/main/libx/libxt/libxt-dev_1.2.1-1_amd64.deb -o "$w/xt.deb"
echo "4599635479833cd439495be538fd46eba221575a0d14339a70c32f5f28f60355  $w/xt.deb" | sha256sum -c -
dpkg-deb -x "$w/xt.deb" "$w/xt"
args=(-DX11_Xt_INCLUDE_PATH="$w/xt/usr/include" -DX11_Xt_LIB=/usr/lib/x86_64-linux-gnu/libXt.so.6 -G Ninja -DCMAKE_BUILD_TYPE=Release -DCMAKE_INSTALL_PREFIX="$S" -DCMAKE_EXPORT_COMPILE_COMMANDS=ON -DCMAKE_CXX_FLAGS_RELEASE="$flags" -DCMAKE_PREFIX_PATH="$S")
cmake -S "$w/materialx-1.39.5" -B "$b/mx" "${args[@]}" -DMATERIALX_BUILD_SHARED_LIBS=ON -DMATERIALX_INSTALL_RESOURCES=OFF \
 -DMATERIALX_BUILD_{PYTHON,TESTS,GEN_OSL,GEN_MDL,GEN_MSL,GEN_SLANG,VIEWER,GRAPH_EDITOR}=OFF
cmake --build "$b/mx" -j12
cmake --install "$b/mx"
cmake -S .lab/src/usd -DCMAKE_PROJECT_INCLUDE="$R/scripts/unified/clang14.cmake;$R/scripts/unified/sdf-identity.cmake" -B "$b/usd" "${args[@]}" \
 -DPXR_BUILD_{IMAGING,USD_IMAGING,USD_TOOLS,USD_VALIDATION}=ON -DPXR_BUILD_{TESTS,USDVIEW,EXEC,EXAMPLES,TUTORIALS,MONOLITHIC}=OFF \
 -DPXR_ENABLE_{MATERIALX,PYTHON,GL}_SUPPORT=ON -DPython3_EXECUTABLE="$P/bin/python3.12" -DPython3_INCLUDE_DIR="$P/include/python3.12" -DPython3_LIBRARY="$P/lib/libpython3.12.so" -DTBB_ROOT="$S" -DOpenSubdiv_DIR="$S/lib/cmake/OpenSubdiv"
grep -qx 'PXR_BUILD_EXEC:BOOL=OFF' "$b/usd/CMakeCache.txt"
grep -qx 'PXR_ENABLE_MATERIALX_SUPPORT:BOOL=ON' "$b/usd/CMakeCache.txt"
cmake --build "$b/usd" -j14
cmake --install "$b/usd"
ninja -C "$b/usd" -t deps >"$b/deps"
if grep -E '/\.lab/h/sdk|studio-deps/.*/(oneapi|tbb|opensubdiv)/' "$b/deps"; then exit 2; fi
