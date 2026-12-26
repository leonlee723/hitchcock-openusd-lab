#!/bin/bash
# Resume only an explicitly inspected SYNTHETIC conflict in a rehearsal worktree.
set -euo pipefail
d=$1 name=$2 r=$3
[[ $name =~ ^[A-Za-z0-9_-]+$ && ( $r = quadrants || $r = genesis-world ) ]]
x=$(cd "$(dirname "$0")" && pwd)
cd "$d/$name"
test "$(git branch --show-current)" = "rehearse-$name"
prefix=third_party/$r
file=genesis/engine/scene.py
if [[ $r = quadrants ]];then file=quadrants/python/export_lang.cpp;fi
test "$(git diff --name-only --diff-filter=U)" = "$prefix/$file"
git diff --cc | cmp - "$d/$name-$r.conflict"
grep -q 'SYNTHETIC upstream annotation' "$prefix/$file"
    # Use the reviewed resolution only for this exact conflict.
    test "$(sha256sum < "$d/$name-$r.conflict" | cut -d' ' -f1)" = "$(cat "$d/$name-$r.approved")"
    sed -i '/^<<<<<<< /d;/^=======$/d;/^>>>>>>> /d' "$prefix/$file"
    git add "$prefix/$file"
    git commit -qm "SYNTHETIC: preserve both annotations and $r diagnostic"
if [[ $r = genesis-world ]];then
q=$d/quadrants
release=$(git -C "$d/genesis-world" rev-parse release-$name)
for r in quadrants; do
    prefix=third_party/$r
    source=$d/source-$name-$r
    upstream=$release
    if [[ "$r" = quadrants ]];then upstream=$(git -C "$q" rev-parse filtered);fi
    git worktree add --detach "$source" "$upstream"
    echo "SYNTHETIC non-conflict" > "$source/REHEARSAL.md"
    git -C "$source" add REHEARSAL.md
    git -C "$source" commit -qm 'SYNTHETIC: documentation addition'
    git subtree merge --prefix="$prefix" --squash "$(git -C "$source" rev-parse HEAD)"
    if [[ "$r" = quadrants ]];then
        file=quadrants/python/export_lang.cpp
        sed -i '/m.def("get_version_string", get_version_string);/a\  // SYNTHETIC upstream annotation.' "$source/$file"
    else
        file=genesis/engine/scene.py
        sed -i '/^    def sim(self):/,+3{ /^$/a\    # SYNTHETIC upstream annotation.
}' "$source/$file"
    fi
    git -C "$source" commit -qam 'SYNTHETIC: adjacent change to require review'
    if git subtree merge --prefix="$prefix" --squash "$(git -C "$source" rev-parse HEAD)";then
        echo "expected conflict absent";exit 1
    fi
    test "$(git diff --name-only --diff-filter=U)" = "$prefix/$file"
    git diff --cc > "$d/$name-$r.conflict"
    echo "REVIEW $prefix/$file"
    test -f "$d/$name-$r.approved" || exit 42
    # Use the reviewed resolution only for this exact conflict.
    test "$(sha256sum < "$d/$name-$r.conflict" | cut -d' ' -f1)" = "$(cat "$d/$name-$r.approved")"
    sed -i '/^<<<<<<< /d;/^=======$/d;/^>>>>>>> /d' "$prefix/$file"
    git add "$prefix/$file"
    git commit -qm "SYNTHETIC: preserve both annotations and $r diagnostic"
done
git log --oneline --graph -20
fi
