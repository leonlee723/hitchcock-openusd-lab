#!/bin/bash
# Ubuntu 22.04 amd64. Extract files locally, never run package maintainer scripts.
set -euo pipefail
if [[ ${1:-} != --isolated ]]; then
    exec env -i HOME="$HOME" PATH=/usr/bin:/bin LANG=C.UTF-8 JOBS="${JOBS:-}" /bin/bash "$0" --isolated "${1:---unified}"
fi
cd "$(dirname "$0")/../.."
mkdir -p .lab/studio-deps/{src,root,archives,prefix/include,prefix/lib}
cd .lab/studio-deps
fetch_checked() {
    local sum=$1 file=$2 url
    shift 2
    if [[ -f $file ]]; then
        printf '%s  %s\n' "$sum" "$file" | sha256sum -c --status
        return
    fi
    for url in "$@"; do
        if curl -fLsS --retry 2 --connect-timeout 15 "$url" -o "$file.part" &&
           printf '%s  %s\n' "$sum" "$file.part" | sha256sum -c --status; then
            mv "$file.part" "$file"
            return
        fi
    done
    echo "Missing or mismatched $file" >&2
    return 1
}
while read -r sum path; do
    if [[ $2 == --modern && $path =~ /(qt[^/]*|pyside2|shiboken2|python3.10|embree|onetbb|tbb)/ ]]; then continue; fi
    file=archives/${path##*/}
    fetch_checked "$sum" "$file" "https://archive.ubuntu.com/ubuntu/$path" \
        "https://mirrors.tuna.tsinghua.edu.cn/ubuntu/$path" "https://security.ubuntu.com/ubuntu/$path"
    dpkg-deb -x "$file" root
done < ../../runtimes/studio-jammy.sha256
while read -r sum name url; do
    if [[ $2 == --modern && ($name == usd2405 || $name == tbb || $name == ads) ]]; then continue; fi
    if [[ $2 == --unified && ($name == usd2405 || $name == tbb) ]]; then continue; fi
    file=archives/$name.tar.gz
    fetch_checked "$sum" "$file" "$url"
    dest=src/${name%2405}
    mkdir -p "$dest"
    if [[ $name == usd2405 ]]; then
        tar -xzf "$file" --strip-components=1 -C "$dest" --exclude='*/testenv/*' --exclude='*/extras/usd/tutorials/*'
        tar -xzf "$file" --strip-components=1 -C "$dest" --wildcards '*/testenv/*.cpp' '*/testenv/*.h' '*/testenv/*.py'
    else
        tar -xzf "$file" --strip-components=1 -C "$dest"
    fi
done < ../../runtimes/studio-sources.lock
if [[ $2 != --modern ]]; then
../p1/uv pip install --target "$PWD/modules" --python /usr/bin/python3.10 --no-deps --require-hashes -r ../../runtimes/studio-python.lock
fi
source ../../scripts/opendcc/native-env.sh
if [[ $2 != --modern ]]; then sed -i "s|\"/usr/|\"$U/|g" "$L"/cmake/{PySide2,Shiboken2}-*/*.cmake; fi
if [[ $2 == --legacy ]]; then
ln -sfn "$D/src/tbb/include/tbb" prefix/include/tbb
for lib in tbb tbbmalloc; do
    test -f "/usr/lib/x86_64-linux-gnu/lib$lib.so.2"
    ln -sfn "/usr/lib/x86_64-linux-gnu/lib$lib.so.2" "prefix/lib/lib$lib.so"
done
fi
if [[ $2 != --modern ]]; then
ln -sfn libboost_python310.so "$L/libboost_python.so"
ln -sfn ../lib/qt5/bin/lrelease "$U/bin/lrelease"
ln -sfn /usr/share/qt5/translations "$U/translations"
fi
build_library() {
    local name=$1
    shift
    cmake -S "src/$name" -B "build/$name" -G Ninja -DCMAKE_INSTALL_PREFIX="$P" -DCMAKE_BUILD_TYPE=Release "$@"
    cmake --build "build/$name" --parallel "${JOBS:-6}"
    cmake --install "build/$name"
}
build_library openmesh -DBUILD_APPS=OFF -DOPENMESH_BUILD_SHARED=ON
build_library sentry -DSENTRY_BACKEND=none -DSENTRY_TRANSPORT=none -DSENTRY_BUILD_TESTS=OFF -DSENTRY_BUILD_EXAMPLES=OFF
if [[ $2 == --modern ]]; then exit 0; fi
build_library ads -DADS_VERSION=3.8.3 -DBUILD_EXAMPLES=OFF
if [[ $2 == --unified ]]; then exit 0; fi
exec bash ../../scripts/opendcc/build-usd.sh
