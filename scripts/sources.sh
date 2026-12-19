#!/usr/bin/env bash
set -euxo pipefail
cd "$(dirname "$0")/.."
mkdir -p .lab/src
fetch() {
    local file=".lab/$1.tar.gz"
    if [[ ! -f "$file" ]]; then
        curl --retry 3 -fLsS "https://codeload.github.com/$2/tar.gz/$3" -o "$file.part"
        mv "$file.part" "$file"
    fi
    sha256sum "$file"
    if [[ -f environments/sources.sha256 ]]; then
        grep -F "  $file" environments/sources.sha256 | sha256sum -c -
    fi
    if [[ ! -d ".lab/src/$1" ]]; then
        local tmp
        tmp=$(mktemp -d .lab/src/tmp.XXXXXX)
        tar -xzf "$file" --strip-components=1 -C "$tmp"
        mv "$tmp" ".lab/src/$1"
    fi
}
fetch tbb oneapi-src/oneTBB v2021.12.0
fetch osd PixarAnimationStudios/OpenSubdiv v3_6_1
fetch usd PixarAnimationStudios/OpenUSD 96c1989167d2aaab5bd34627f32a321a6b79866b
