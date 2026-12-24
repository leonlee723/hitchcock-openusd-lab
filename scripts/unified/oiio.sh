#!/bin/bash
set -eu
if [[ ${1:-} != isolated ]]; then exec env -i HOME="$HOME" PATH=/usr/bin:/bin LANG=C.UTF-8 JOBS="${JOBS:-10}" bash "$0" isolated; fi
source "$(dirname "$0")/env.sh"
export CPATH="$B/oiio-deps/usr/include:$U/include/OpenEXR"
exr=()
for name in Half Iex IlmImf IlmThread Imath;do exr+=("-DOPENEXR_${name^^}_LIBRARY=/usr/lib/x86_64-linux-gnu/lib$name-2_5.so.25");done
cmake -S "$B/oiio" -B "$B/build-oiio" -G Ninja "${exr[@]}" -DCMAKE_BUILD_TYPE=Release \
 -DCMAKE_IGNORE_PATH="$L/cmake/IlmBase;$L/cmake/OpenEXR" -DOPENEXR_ROOT="$U" -DILMBASE_ROOT="$U" \
 -DCMAKE_CXX_STANDARD=17 -DCMAKE_EXPORT_COMPILE_COMMANDS=ON -DCMAKE_INSTALL_PREFIX="$B/image" \
 -DCMAKE_PREFIX_PATH="$B/oiio-deps/usr;$U" -DCMAKE_POLICY_DEFAULT_CMP0167=OLD \
 -DBoost_FILESYSTEM_LIBRARY_RELEASE=/usr/lib/x86_64-linux-gnu/libboost_filesystem.so.1.74.0 \
 -DBoost_THREAD_LIBRARY_RELEASE="$L/libboost_thread.so.1.74.0" -DBOOST_ROOT="$U" -DBOOST_LIBRARYDIR="$L" \
 -DFMT_INCLUDE_DIR="$U/include/OpenImageIO/detail" -DBUILD_MISSING_FMT=OFF -DBUILD_MISSING_ROBINMAP=OFF \
 -DUSE_{OpenCV,OpenVDB,TBB,FFmpeg,LibRaw,Qt5,PYTHON,OpenColorIO,Field3D,HEIF,DCMTK,OpenJPEG,WebP,OpenGL,OpenGLUT,OpenEXRCore}=OFF \
 -DOIIO_BUILD_TOOLS=OFF -DOIIO_BUILD_TESTS=OFF -DBUILD_DOCS=OFF -DINSTALL_DOCS=OFF -DINSTALL_FONTS=OFF -DEMBEDPLUGINS=OFF
cmake --build "$B/build-oiio" --target OpenImageIO OpenImageIO_Util -j "$JOBS"
mkdir -p "$B/image/lib"
cp -a "$B"/build-oiio/lib/libOpenImageIO*.so* "$B/image/lib/"
