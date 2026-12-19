#!/usr/bin/env bash
# Invoke a single command without inheriting a different toolkit or pxr.
set -eu
root=$(cd "$(dirname "$0")/.." && pwd)
export VIRTUAL_ENV="$root/.venv"
export CUDA_HOME=/usr/local/cuda-12.8
export CUDA_PATH="$CUDA_HOME" CUDAToolkit_ROOT="$CUDA_HOME" CUDA_TOOLKIT_ROOT_DIR="$CUDA_HOME"
export CUDACXX="$CUDA_HOME/bin/nvcc"
export LAB_PREFIX="$root/.lab/install/usd-96c1989-gcc12-py312"
export PATH="$VIRTUAL_ENV/bin:$CUDA_HOME/bin:$LAB_PREFIX/bin:/usr/bin:/bin"
export LD_LIBRARY_PATH="$CUDA_HOME/lib64:$LAB_PREFIX/lib"
export PYTHONNOUSERSITE=1 PYTHONPATH="$LAB_PREFIX/lib/python3.12/site-packages"
unset PXR_PLUGINPATH_NAME PYTHONHOME CPATH CPLUS_INCLUDE_PATH LIBRARY_PATH LD_PRELOAD CMAKE_PREFIX_PATH CONDA_PREFIX
export __NV_PRIME_RENDER_OFFLOAD=1 __GLX_VENDOR_LIBRARY_NAME=nvidia
[[ $(readlink -f "$(command -v nvcc)") == "$CUDACXX" ]] || exit 2
nvcc --version | grep -q 'release 12\.8,' || exit 2
exec "$@"
