set -euo pipefail
cd "$(dirname "${BASH_SOURCE[0]}")/../.."
export R=$PWD B=$PWD/.lab/h D=$PWD/.lab/studio-deps
export U=$D/root/usr S=$B/sdk H=$B/host
export L=$U/lib/x86_64-linux-gnu
export PATH=$R/.venv/bin:$U/bin:/usr/bin:/bin
export CC=$U/bin/clang-14 CXX=$U/bin/clang++-14
export PYTHONNOUSERSITE=1 PYTHONDONTWRITEBYTECODE=1
export P=$B/py/cpython-3.12.16-linux-x86_64-gnu Q=$B/qt/6.8.3/gcc_64
export PYTHONPATH=$S/lib/python3.12/site-packages:$B/modules
export LD_LIBRARY_PATH=$S/lib:$P/lib:$L:$U/lib
export CPATH=$S/include
export CPLUS_INCLUDE_PATH=$U/include:$U/include/x86_64-linux-gnu
export LIBRARY_PATH=$L
mkdir -p "$B"
