#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")/../.."
root=$PWD
out=$(mktemp -d "$root/.lab/h/release.XXXXXXXX")
echo "Output $out"
.venv/bin/python scripts/unified/package/assemble.py "$out/stage"
.venv/bin/cmake -S scripts/unified/package -B "$out/cpack" -DSTAGE="$out/stage"
.venv/bin/cpack --config "$out/cpack/CPackConfig.cmake" -B "$out/packages" -G TGZ
.venv/bin/cpack --config "$out/cpack/CPackConfig.cmake" -B "$out/packages" -G DEB
cd "$out/packages"
sha256sum *.tar.gz *.deb |tee ../SHA256SUMS
stat -c '%s %n' *.tar.gz *.deb
dpkg-deb --info *.deb |tee ../metadata.txt
dpkg-deb -c *.deb >../contents.txt
