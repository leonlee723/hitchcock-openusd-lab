#!/bin/bash
# Restore the selected tree one commit before v1.6.0, then integrate the real release.
set -euo pipefail
lab=$1 name=$2
[[ $name =~ ^[A-Za-z0-9_-]+$ ]]
x=$(cd "$(dirname "$0")" && pwd)
q=$lab/quadrants
candidate=$lab/candidate
prev=9cc776610609a5cdea8a1f2f49b9568c03f482f0
current=fbf1db63b12f6e25b5e8dd16d911b907c1ceebcc
test "$(git -C "$q" rev-parse "$current^")" = "$prev"
git -C "$q" diff --name-status "$prev" "$current"|diff - "$x/locks/quadrants.delta"
mapfile -t paths < <(cut -f2 "$x/locks/quadrants.delta")
git -C "$q" ls-tree "$prev" -- "${paths[@]}" >"$lab/$name.ls"
test "$(wc -l <"$lab/$name.ls")" = 22
test "$(grep -c '^100644 blob ' "$lab/$name.ls")" = 22
cut -f1 "$lab/$name.ls"|cut -d' ' -f3 |git -C "$q" -c fetch.negotiationAlgorithm=noop fetch --no-write-fetch-head --no-tags --no-recurse-submodules --filter=blob:none origin --stdin
export GIT_INDEX_FILE=$lab/index-$name
git -C "$q" read-tree filtered
git -C "$q" update-index --index-info <"$lab/$name.ls"
prior=$(git -C "$q" write-tree)
unset GIT_INDEX_FILE
origin=$(git -C "$q" commit-tree "$prior" -m "Filtered $prev")
tree=$(git -C "$q" rev-parse filtered^{tree})
next=$(git -C "$q" commit-tree "$tree" -p "$origin" -m "Filtered $current")
echo "REAL $prev $prior $origin -> $current $tree $next"
git -C "$q" update-ref "refs/heads/release-$name" "$next"
git -C "$candidate" worktree add -b "rehearse-$name" "$lab/$name" phase-0.6A
cd "$lab/$name"
git fetch --no-tags "$q" release-$name
git subtree add --prefix=third_party/quadrants --squash "$origin"
git cherry-pick "$(cat "$lab/qpatch")"
git subtree merge --prefix=third_party/quadrants --squash "$next"
test "$(git rev-parse HEAD:third_party/quadrants)" = "$(git rev-parse "$(cat "$lab/custom"):third_party/quadrants")"
git log --oneline --graph -7
git rev-parse HEAD:third_party/quadrants
