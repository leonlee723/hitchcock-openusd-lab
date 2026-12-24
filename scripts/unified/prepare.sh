#!/bin/bash
# Use the Phase 0.1 Jammy toolchain cache. No apt install or shell profile edits.
set -euo pipefail
if [[ ${1:-} != isolated ]]; then exec env -i HOME="$HOME" PATH=/usr/bin:/bin LANG=C.UTF-8 bash "$0" isolated; fi
source "$(dirname "$0")/env.sh"
uv=$R/.lab/p1/uv
if [[ ! -x $CC || ! -f $D/build/openmesh/cmake_install.cmake || ! -f $D/build/sentry/cmake_install.cmake ]];then
    bash scripts/opendcc/prepare.sh --modern
fi
"$uv" python install 3.12.16 --install-dir "$B/py" --no-bin
"$uv" pip install --target "$B/modules" --python "$P/bin/python3.12" --no-deps --require-hashes -r runtimes/studio-qt6.lock
cd "$B"
fetch_source() {
    if [[ ! -e $1.tar.gz ]];then
        curl -fLsS --retry 3 "https://codeload.github.com/$2/tar.gz/refs/tags/$3" -o "$1.tar.gz.part"
        mv "$1.tar.gz.part" "$1.tar.gz"
    fi
}
fetch_source embree RenderKit/embree v3.13.5
fetch_source ads githubuser0xFFFF/Qt-Advanced-Docking-System 4.3.1
if [[ ! -e clang-headers.deb ]];then
    curl -fsSL --retry 3 https://mirrors.aliyun.com/ubuntu/pool/universe/l/llvm-toolchain-18/libclang-common-18-dev_18.1.3-1ubuntu1_amd64.deb -o clang-headers.deb.part
    mv clang-headers.deb.part clang-headers.deb
fi
if [[ ! -x $Q/bin/qmake || ! -e $Q/lib/libicuuc.so.73 ]];then
    "$uv" pip install --target "$B/tools" --python "$R/.venv/bin/python" aqtinstall==3.3.0
    qt_fetch() {
        PYTHONPATH=$B/tools "$R/.venv/bin/python" -m aqt install-qt linux desktop 6.8.3 linux_gcc_64 \
          -b https://mirrors.aliyun.com/qt --keep "$@"
    }
    mkdir -p qt/icufetch
    (cd qt && qt_fetch --archives qtbase qtsvg qttools qtdeclarative --modules qtmultimedia)
    (cd qt/icufetch && qt_fetch --archives icu && cp -a 6.8.3/gcc_64/lib/libicu* "$Q/lib/")
fi
if [[ ! -e oiio.tar.xz ]];then
    curl -fLsS --retry 3 https://mirrors.aliyun.com/ubuntu/pool/universe/o/openimageio/openimageio_2.2.18.0+dfsg.orig.tar.xz -o oiio.tar.xz
fi
if [[ ! -e robin-map-dev.deb ]];then
    curl -fLsS --retry 3 https://mirrors.aliyun.com/ubuntu/pool/universe/r/robin-map/robin-map-dev_0.6.3-1_all.deb -o robin-map-dev.deb
fi
sha256sum -c "$R/runtimes/qt6.sha256"
dpkg-deb -x clang-headers.deb parser
dpkg-deb -x robin-map-dev.deb oiio-deps
mkdir -p oiio
tar -xf oiio.tar.xz --strip-components=1 -C oiio
for item in Core Gui Widgets OpenGL OpenGLWidgets Svg Multimedia;do
    cmp "$Q/lib/libQt6$item.so.6" "$B/modules/PySide6/Qt/lib/libQt6$item.so.6"
done
for name in ads embree; do
    mkdir -p "$name"
    tar -xzf "$name.tar.gz" --strip-components=1 -C "$name"
done
cd "$R"
python scripts/unified/runtime_modules.py
bash scripts/unified/sync.sh
