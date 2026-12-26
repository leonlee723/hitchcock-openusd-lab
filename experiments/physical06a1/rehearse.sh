#!/bin/bash
# $1 audited lab root $2 new branch suffix. Caller supplies verified filtered object stores.
set -euo pipefail
d=$1
name=$2
c=$d/candidate
g=$d/genesis-world
q=$d/quadrants
base=$(cat "$d/pristine")
prev=$(git -C "$g" rev-parse HEAD^)
old=$(git -C "$g" rev-parse filtered^{tree})
export GIT_INDEX_FILE=$d/index-$name
git -C "$g" read-tree "$old"
git -C "$g" diff --name-only "$prev" HEAD > "$d/delta-$name"
diff -u <(printf '%s\n' RELEASE.md genesis/version.py pyproject.toml) "$d/delta-$name"
git -C "$g" ls-tree "$prev" RELEASE.md genesis/version.py pyproject.toml | git -C "$g" update-index --index-info
tree=$(git -C "$g" write-tree)
unset GIT_INDEX_FILE
prior=$(git -C "$g" commit-tree "$tree" -m "Filtered parent $prev")
release=$(git -C "$g" commit-tree "$old" -p "$prior" -m "Filtered release $(git -C "$g" rev-parse HEAD)")
git -C "$g" update-ref refs/heads/release-$name "$release"
git -C "$c" worktree add -b "rehearse-$name" "$d/$name" "$base~2"
cd "$d/$name"
git fetch --no-tags "$g" release-$name
git subtree add --prefix=third_party/genesis-world --squash "$prior"
git cherry-pick "$(cat "$d/custom")"
git subtree merge --prefix=third_party/genesis-world --squash "$release"
test "$(git rev-parse HEAD:third_party/genesis-world)" = "$(git rev-parse "$(cat "$d/custom"):third_party/genesis-world")"
echo "REAL filtered $prev $tree $prior -> $release $old"
git subtree add --prefix=third_party/quadrants --squash "$q" filtered
git cherry-pick "$(cat "$d/qpatch")"
for r in genesis-world quadrants; do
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
