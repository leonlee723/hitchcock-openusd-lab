#!/bin/bash
set -euo pipefail
root=$(cd "$(dirname "$0")" && pwd)
cd "$1"
export HOME=$PWD/home TMPDIR=$PWD/tmp GIT_LFS_SKIP_SMUDGE=1
pin=bd0e2baa6748315282b8b95749d421c4b2ed8b4c
if [[ ! -e libs ]]; then
 git init libs
 git -C libs remote add origin https://projects.blender.org/blender/lib-linux_x64.git
 git -C libs fetch --depth 1 origin "$pin"
fi
cd libs
git sparse-checkout set imath openexr opencolorio openimageio openjph pugixml fmt zstd
git checkout --detach "$pin"
unset GIT_LFS_SKIP_SMUDGE
git lfs pull -I 'imath/lib/*.so*,openexr/lib/*.so*,opencolorio/lib/*.so*,openimageio/lib/*.so*,openjph/lib/*,pugixml/lib/*,fmt/lib/*,zstd/lib/*' -X '**/python*/**'
git lfs ls-files | grep ' \* '
sha256sum --quiet -c "$root/locks/libs.sha256"
