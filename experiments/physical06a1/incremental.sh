#!/bin/bash
# Optional S08 rehearsal only. A1Q0 and A1Q1 must use separate clean build.sh calls.
set -euo pipefail
root=$1 lab=$2 rev=$3
x=$(cd "$(dirname "$0")" && pwd)
repo=$(cd "$x/../.." && pwd)
out=$lab/Q2
name=quadrants
prev=$lab/Q1
test "$(cat "$lab/Q1.rc")" = 0
test -f "$lab/manifests/SOURCE_CUSTOM.json"
tree=$(git -C "$repo" rev-parse "$rev:third_party/$name")
old=$(head -1 "$prev/source"|cut -d' ' -f3)
file=quadrants/python/export_lang.cpp
test "$(git -C "$repo" diff --name-only "$old" "$tree")" = "$(printf '%s\n' REHEARSAL.md "$file")"
test "$(git -C "$prev/src" write-tree)" = "$old"
git -C "$prev/src" diff --exit-code --quiet
mkdir "$out"
mkdir "$out/dist" "$out/home"
echo "$rev $name $tree" >"$out/source"
for path in REHEARSAL.md "$file";do
  git -C "$repo" show "$tree:$path" > "$prev/src/$path"
  git -C "$prev/src" add -f "$path"
done
test "$(git -C "$prev/src" write-tree)" = "$tree"
GIT_AUTHOR_DATE=2001-01-01T00:00:00Z GIT_COMMITTER_DATE=2001-01-01T00:00:00Z git -C "$prev/src" -c user.name=Hitchcock -c user.email=lab@hitchcock.invalid commit -qm "Rehearse $tree"
git -C "$prev/src" rev-parse HEAD >>"$out/source"
# Reuse the exact compiler invocation, skip the already staged dependency extraction.
cd "$prev/src"
b="$lab/builder/bin"
llvm=$lab/sdk/usr/lib/llvm-22
args=()
    version=$("$b/python" -c 'import json,sys;print(json.load(open(sys.argv[1]))["version"])' "$x/locks/quadrants.json")
    args+=("SETUPTOOLS_SCM_PRETEND_VERSION_FOR_QUADRANTS=$version" "LLVM_DIR=$llvm/lib/cmake/llvm"
        "CC=$llvm/bin/clang" "CXX=$llvm/bin/clang++"
        "CMAKE_ARGS=-DQD_GLSLANG_EXECUTABLE=$lab/glsl/bin/glslangValidator -DQD_WITH_LLVM=ON -DQD_WITH_METAL=OFF -DQD_WITH_VULKAN=OFF -DQD_WITH_AMDGPU=OFF -DQD_WITH_CUDA=ON -DQD_WITH_CUDA_TOOLKIT=OFF -DUSE_LLD=ON -DCMAKE_EXPORT_COMPILE_COMMANDS=ON -DSPIRV_SKIP_TESTS=ON -DCMAKE_CXX_FLAGS_RELEASE=-O2 -DCMAKE_VERBOSE_MAKEFILE=ON")
exec env -i HOME="$out/home" LANG=C.UTF-8 PATH="$b:$llvm/bin:$root/.venv/lib/python3.12/site-packages/cmake/data/bin:$root/.venv/bin:/usr/local/cuda-12.8/bin:/usr/bin:/bin" \
 LD_LIBRARY_PATH="$lab/sdk/usr/lib/x86_64-linux-gnu:$llvm/lib" CUDA_HOME=/usr/local/cuda-12.8 \
 CMAKE_BUILD_PARALLEL_LEVEL=4 SKBUILD_BUILD_VERBOSE=true PYTHONDONTWRITEBYTECODE=1 \
 "${args[@]}" "$b/python" -IB -m build --wheel --no-isolation --outdir "$out/dist"
