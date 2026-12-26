set -eu
root=$1 lab=$2 out=$3 x=$4
cd "$out/src"
test "$(git write-tree)" = "$(head -1 "$out/source" | cut -d' ' -f3)"
git diff --exit-code --quiet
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
