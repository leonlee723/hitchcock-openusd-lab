#!/usr/bin/env bash
# bash environments/core.sh bash scripts/build.sh tbb osd usd
set -euxo pipefail
cd "$(dirname "$0")/.."
: "${LAB_PREFIX:?run through environments/core.sh}"
for component in "$@"; do
    case "$component" in
    tbb) flags=(-DTBB_TEST=OFF -DTBB_STRICT=OFF -DCMAKE_INSTALL_LIBDIR=lib) ;;
    osd) flags=(-DNO_{EXAMPLES,TUTORIALS,REGRESSION,DOC,OMP,CUDA,OPENCL,DX,TESTS,GLEW,GLFW,PTEX,TBB}=ON -DOSD_PATCH_SHADER_SOURCE_GLSL=ON) ;;
    usd) flags=(-DPXR_BUILD_{IMAGING,USD_IMAGING,USDVIEW,USD_TOOLS,USD_VALIDATION,TESTS}=ON
        -DPXR_BUILD_{EXEC,EXAMPLES,TUTORIALS,MONOLITHIC}=OFF
        -DPXR_ENABLE_PYTHON_SUPPORT=ON -DPXR_ENABLE_GL_SUPPORT=ON
        -DPython3_EXECUTABLE="$VIRTUAL_ENV/bin/python"
        -DCMAKE_PREFIX_PATH="$LAB_PREFIX" -DTBB_ROOT="$LAB_PREFIX"
        -DCMAKE_CXX_FLAGS_RELEASE="-O1 -DNDEBUG") ;;
    *) exit 2 ;;
    esac
    build=".lab/build/$(basename "$LAB_PREFIX")/$component"
    cmake -S ".lab/src/$component" -B "$build" -G Ninja -DCMAKE_INSTALL_PREFIX="$LAB_PREFIX" \
        -DCMAKE_BUILD_TYPE=Release "${flags[@]}"
    /usr/bin/time -v cmake --build "$build" --target install --parallel "${JOBS:-10}"
done
