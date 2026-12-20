#!/bin/bash
# P3-05: build outside the vendored trees and test only non-editable distributions.
set -euo pipefail
cd "$(dirname "$0")/../.."
home=${HITCHCOCK_HOME:-"$PWD/.lab/p1"}
uv="$home/uv"
python="$home/python/cpython-3.12.12-linux-x86_64-gnu/bin/python3.12"
export UV_CACHE_DIR="$home/cache" UV_PYTHON_INSTALL_DIR="$home/python"
export SOURCE_DATE_EPOCH=1704067200 PYTHONHASHSEED=0
unset PYTHONPATH PYTHONHOME VIRTUAL_ENV SETUPTOOLS_SCM_PRETEND_VERSION
./hitchcock runtime doctor py312
mkdir -p .lab/p3
work=$(mktemp -d "$PWD/.lab/p3/run.XXXXXXXX")
echo "Build directory: $work"
timeout_source="$PWD/.lab/p3/func_timeout-4.3.5.tar.gz"
if [[ ! -f "$timeout_source" && ${UV_OFFLINE:-0} == 0 ]]; then
    url=$(grep -o 'https:[^"]*func_timeout-4.3.5.tar.gz' integrations/openhands/uv.lock)
    curl -fsSL --retry 2 --max-time 120 "$url" -o "$work/timeout.tar.gz"
    timeout_source="$work/timeout.tar.gz"
fi
echo "74cd3c428ec94f4edfba81f9b2f14904846d5ffccc27c92433b8b5939b5575dd  $timeout_source" | sha256sum -c -
if [[ $timeout_source == "$work/timeout.tar.gz" ]]; then
    timeout_source="$PWD/.lab/p3/func_timeout-4.3.5.tar.gz"
    mv "$work/timeout.tar.gz" "$timeout_source"
fi
build() {
    "$uv" --no-config build --wheel --python "$python" --no-python-downloads \
        -b reports/v0.3/phase0/build.txt --out-dir "$work/wheels" "$1"
}
for package in strands-agents openhands-sdk openhands-tools; do
    mkdir "$work/$package"
    tar -C "third_party/$package" --exclude='*.egg-info' --exclude=__pycache__ --exclude=build \
        --exclude=dist -cf - . | tar -C "$work/$package" -xf -
    if [[ $package == strands-agents ]]; then
        SETUPTOOLS_SCM_PRETEND_VERSION=1.70.0 build "$work/$package"
    else
        # Preserve sdist resource modes after Git checkout without changing the working tree.
        find "$work/$package/openhands" -type f -exec chmod go-w {} +
        build "$work/$package"
    fi
done
build "$timeout_source"
(cd "$work/wheels" && sha256sum *.whl | tee SHA256SUMS)
links=()
for folder in "$home/wheels" "$home/tools-wheels"; do
    if [[ -d "$folder" ]]; then links+=(--find-links "$folder"); fi
done
for env in core openhands; do
    if [[ $env == core ]]; then
        project=strands
        wheels=("$work"/wheels/strands_agents-1.70.0-*.whl)
    else
        project=openhands
        wheels=("$work"/wheels/openhands_{sdk,tools}-1.73.1-*.whl "$work"/wheels/func_timeout-4.3.5-*.whl)
    fi
    exe="$work/$env/bin/python"
    "$uv" --no-config venv -p "$python" "$work/$env"
    "$uv" export --locked --project "integrations/$project" --python "$python" --no-emit-local \
        --no-emit-package func-timeout >"$work/$env.txt"
    # Preseed only locally cached mirror wheels that match entries in this lock.
    if (( ${#links[@]} )); then
        "$python" -I - "$home" "integrations/$project/uv.lock" >"$work/$env.local.txt" <<'PYTHON'
from pathlib import Path
import sys, tomllib
home = Path(sys.argv[1])
for package in tomllib.loads(Path(sys.argv[2]).read_text())["package"]:
    for wheel in package.get("wheels", []):
        filename = wheel["url"].split("/")[-1]
        if any((home / folder / filename).is_file() for folder in ("wheels", "tools-wheels")):
            print(f"{package['name']}=={package['version']} --hash={wheel['hash']}")
            break
PYTHON
        if [[ -s "$work/$env.local.txt" ]]; then
            "$uv" --no-config pip install --python "$exe" --require-hashes --no-deps --no-index \
                "${links[@]}" -r "$work/$env.local.txt"
        fi
    fi
    "$uv" --no-config pip install --python "$exe" --require-hashes --no-deps --only-binary :all: \
        -r "$work/$env.txt"
    "$uv" --no-config pip install --python "$exe" --no-index --no-deps "${wheels[@]}"
    "$uv" --no-config pip check --python "$exe"
    site=$("$exe" -I -B -c 'import sysconfig; print(sysconfig.get_path("purelib"))')
    if [[ $env == core ]]; then
        modules=("$site/strands")
    else
        modules=("$site/openhands/sdk" "$site/openhands/tools")
    fi
    "$exe" -I -m compileall -q -f --invalidation-mode checked-hash -s "$site" "${modules[@]}"
    echo "PASS compileall $env $(find "${modules[@]}" -type f -name '*.py' | wc -l) Python files"
    env -i PATH=/usr/bin:/bin HOME=/tmp bwrap --unshare-net --ro-bind / / --dev /dev --proc /proc \
        --tmpfs /tmp --tmpfs "$PWD/third_party" "$exe" -I -B experiments/build/check.py "$env"
done
