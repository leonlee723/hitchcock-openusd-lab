# Source from .lab/studio-deps, inside a clean build subprocess.
export D=$PWD U=$PWD/root/usr P=$PWD/prefix
export L=$U/lib/x86_64-linux-gnu
export PATH=$D/../../.venv/bin:$U/bin:$L/qt5/bin:/usr/bin:/bin
export LD_LIBRARY_PATH=$P/lib:$P/lib64:$L:$U/lib
export PYTHONPATH=$P/lib/python:$U/lib/python3/dist-packages
export PYTHONNOUSERSITE=1
export CC=/usr/bin/gcc-12 CXX=/usr/bin/g++-12
export CMAKE_PREFIX_PATH=$P:$U
export CPATH=$U/include:$U/include/x86_64-linux-gnu
export LIBRARY_PATH=$L
