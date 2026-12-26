#!/bin/bash
set -euo pipefail
# reviewed repo, lab root, source commit, component, unique output
root=$1 lab=$2 rev=$3 name=$4 out=$5
x=$(cd "$(dirname "$0")" && pwd)
repo=$(cd "$x/../.." && pwd)
[[ $name = genesis-world || $name = quadrants ]]
mkdir "$out"
mkdir "$out"/{src,dist,home}
tree=$(git -C "$repo" rev-parse "$rev:third_party/$name")
echo "$rev $name $tree" >"$out/source"
git -C "$repo" archive "$tree" | tar xf - -C "$out/src"
# Standalone Git root for upstream CMake rev-parse. Use an actual local commit over this tree.
git init -q "$out/src"
git -C "$out/src" add -f .
test "$(git -C "$out/src" write-tree)" = "$tree"
GIT_AUTHOR_DATE=2001-01-01T00:00:00Z GIT_COMMITTER_DATE=2001-01-01T00:00:00Z git -C "$out/src" -c user.name=Hitchcock -c user.email=lab@hitchcock.invalid commit -qm "Build source $tree"
git -C "$out/src" rev-parse HEAD >>"$out/source"
b="$lab/builder/bin"
llvm=$lab/sdk/usr/lib/llvm-22
args=()
if [[ $name = quadrants ]];then
    version=$("$b/python" -c 'import json,sys;print(json.load(open(sys.argv[1]))["version"])' "$x/locks/quadrants.json")
    for dep in "$lab"/deps/*/;do
        n=$(basename "$dep")
        mkdir -p "$out/src/external/$n"
        git -C "$dep" archive "$(git -C "$dep" write-tree)" | tar xf - -C "$out/src/external/$n"
    done
    # No asset checkout. Upstream install(DIRECTORY) expects the directory.
    mkdir "$out/src/external/assets"
    args+=("SETUPTOOLS_SCM_PRETEND_VERSION_FOR_QUADRANTS=$version" "LLVM_DIR=$llvm/lib/cmake/llvm"
        "CC=$llvm/bin/clang" "CXX=$llvm/bin/clang++"
        "CMAKE_ARGS=-DQD_GLSLANG_EXECUTABLE=$lab/glsl/bin/glslangValidator -DQD_WITH_LLVM=ON -DQD_WITH_METAL=OFF -DQD_WITH_VULKAN=OFF -DQD_WITH_AMDGPU=OFF -DQD_WITH_CUDA=ON -DQD_WITH_CUDA_TOOLKIT=OFF -DUSE_LLD=ON -DCMAKE_EXPORT_COMPILE_COMMANDS=ON -DSPIRV_SKIP_TESTS=ON -DCMAKE_CXX_FLAGS_RELEASE=-O2 -DCMAKE_VERBOSE_MAKEFILE=ON")
fi
cd "$out/src"
exec env -i HOME="$out/home" LANG=C.UTF-8 PATH="$b:$llvm/bin:$root/.venv/lib/python3.12/site-packages/cmake/data/bin:$root/.venv/bin:/usr/local/cuda-12.8/bin:/usr/bin:/bin" \
 LD_LIBRARY_PATH="$lab/sdk/usr/lib/x86_64-linux-gnu:$llvm/lib" CUDA_HOME=/usr/local/cuda-12.8 \
 CMAKE_BUILD_PARALLEL_LEVEL=4 SKBUILD_BUILD_VERBOSE=true PYTHONDONTWRITEBYTECODE=1 \
 "${args[@]}" "$b/python" -IB -m build --wheel --no-isolation --outdir "$out/dist"
