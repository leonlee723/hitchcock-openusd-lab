#!/bin/bash
# Isolated local simulation. No remote access, no modification of approved pins.
set -euxo pipefail
lab=$1
orig=$2
ref=$3
test ! -e "$lab/drill"
git worktree add -b "lab/fixture-${lab##*.}" "$lab/feed" "$ref"
git worktree add -b "lab/rollback-${lab##*.}" "$lab/drill" "$orig"
cd "$lab/drill"
prefix=third_party/cycles
sed -i '1iLocal patch fixture' "$prefix/README.md"
git commit -m 'test only: local patch' -- "$prefix/README.md"
pin=$(git rev-parse HEAD)
git format-patch -1 --stdout > "$lab/test.patch"
echo 'Compatible fixture' >>"$lab/feed/BUILDING.md"
git -C "$lab/feed" commit -m 'simulated independent change' -- BUILDING.md
git subtree merge --prefix="$prefix" --squash "$(git -C "$lab/feed" rev-parse HEAD)"
grep 'Local patch' "$prefix/README.md"
git revert --no-edit -m 1 HEAD
test "$(git rev-parse HEAD^{tree})" = "$(git rev-parse "$pin^{tree}")"
sed -i '1iConflicting upstream fixture' "$lab/feed/README.md"
git -C "$lab/feed" commit -m 'simulated same-line conflict' -- README.md
if git subtree merge --prefix="$prefix" --squash "$(git -C "$lab/feed" rev-parse HEAD)";then exit 1;fi
git ls-files -u
git diff --cc
test -n "$(git ls-files -u -- "$prefix/README.md")"
git merge --abort
git revert --no-edit "$pin"
test "$(git rev-parse HEAD^{tree})" = "$(git rev-parse "$orig^{tree}")"
git am "$lab/test.patch"
test "$(git rev-parse HEAD^{tree})" = "$(git rev-parse "$pin^{tree}")"
git revert --no-edit HEAD
test "$(git rev-parse HEAD^{tree})" = "$(git rev-parse "$orig^{tree}")"
test "$(git rev-parse HEAD:$prefix)" = "$(cat experiments/render06r1/locks/tree)"
bash -n experiments/render06r1/build.sh
git status -sb
