#!/bin/bash
set -euo pipefail
cd "$1"
export HOME=$PWD/home TMPDIR=$PWD/tmp GIT_LFS_SKIP_SMUDGE=1
sha=7c48cb71e997a022595910549ab6c5a8bb6c0e8d
for url in https://projects.blender.org/blender/cycles.git https://github.com/blender/cycles.git; do
  git ls-remote "$url" HEAD
done
git init cycles
git -C cycles remote add origin "$url"
git -C cycles fetch --filter=blob:none --depth 1 origin "$sha"
cd cycles
test "$(git rev-parse FETCH_HEAD)" = "$sha"
test "$(git rev-parse FETCH_HEAD^{tree})" = 48714ef36b944c2f5a9cdddf58036c31fc0d798f
git sparse-checkout set --no-cone '/*' '!/examples/' '!/web/' '!/lib/'
git checkout --detach "$sha"
git status -sb
git ls-tree HEAD
git ls-tree HEAD lib/linux_x64
