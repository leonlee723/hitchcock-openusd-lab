#!/bin/bash
# Fetch and compare by default. Only an explicitly reviewed dev tip can be merged.
set -euo pipefail
source_root=$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)
cd "$(git rev-parse --show-toplevel)"
lock=upstream.lock.yaml
[[ -f $lock ]] || lock="$source_root/upstream.lock.yaml"
field() { awk -v key="$1:" '$1 == key {print $2}' "$lock"; }
fail() { echo "$*" >&2; exit 1; }
url=$(field url)
remote=$(field remote)
ref=$(field ref)
pin=$(field sha)
tree=$(field tree)
prefix=$(field prefix)
[[ $url == https://github.com/opendccplatform/OpenDCC.git && $ref == refs/heads/dev &&
   $remote == opendcc-upstream && $prefix == third_party/opendcc && $pin =~ ^[a-f0-9]{40}$ ]] || fail "Unexpected upstream lock"
[[ $(git rev-parse "HEAD:$prefix") == "$tree" && -z $(git status --porcelain -- "$prefix") ]] || fail "Local subtree differs from lock"
if ! git remote get-url "$remote" >/dev/null 2>&1; then
    git remote add --no-tags -t dev "$remote" "$url"
    git remote set-url --push "$remote" disabled://readonly
fi
[[ $(git remote get-url --all "$remote") == "$url" &&
   $(git remote get-url --push --all "$remote") == disabled://readonly ]] || fail "Expected fetch-only upstream"
git fetch --no-tags "$remote" "$ref:refs/remotes/$remote/dev"
tip=$(git rev-parse "refs/remotes/$remote/dev")
[[ $(git rev-parse "$pin^{tree}") == "$tree" ]] || fail "Pinned upstream tree mismatch"
git merge-base --is-ancestor "$pin" "$tip" || fail "Upstream history diverged. Review manually."
echo "$url $ref"
echo "pinned=$pin upstream=$tip pending=$(git rev-list --count "$pin..$tip")"
git diff --shortstat "$pin" "$tip"
git diff --name-status "$pin" "$tip" -- LICENSE.txt NOTICE.txt THIRD_PARTY_LICENSES.txt requirements.txt
[[ $# == 0 || ( $# == 1 && $1 == --check ) ]] && exit 0
[[ $# == 1 && $1 == "$tip" ]] || fail "Pass the reviewed full dev SHA or --check"
[[ $tip != "$pin" ]] || exit 0
[[ $(git branch --show-current) == upgrade/opendcc-* && -z $(git status --porcelain) ]] || fail "Use a clean upgrade/opendcc-* worktree"
git subtree merge --prefix="$prefix" "$tip" --squash
next=$(git rev-parse "$tip^{tree}")
[[ $(git rev-parse "HEAD:$prefix") == "$next" ]] || fail "Merged tree mismatch"
merge=$(git rev-parse HEAD)
tmp=$(mktemp ./upstream.lock.yaml.XXXXXXXX)
sed -e "s/^sha:.*/sha: $tip/" -e "s/^tree:.*/tree: $next/" -e "s/^merge:.*/merge: $merge/" "$lock" >"$tmp"
chmod 644 "$tmp"
mv "$tmp" upstream.lock.yaml
echo "Merged $merge. Review overlay, rebuild and verify GUI before integrating."
