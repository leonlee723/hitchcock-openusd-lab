set -eu
export PATH="$PWD/.venv/bin:/usr/bin:/bin"
cmake --version
ninja --version
target=.lab/geometry07
cmake -G Ninja -S src/hitchcock/geometry/native -B "$target" -DH="$PWD/.lab/h" -DD="$1" -DCMAKE_BUILD_TYPE=Release -DCMAKE_EXPORT_COMPILE_COMMANDS=ON
cmake --build "$target" -j 2
LD_LIBRARY_PATH="$PWD/.lab/h/sdk/lib:$PWD/.lab/h/extra/lib" ldd "$target/geometry07"
sha256sum "$target/geometry07"
