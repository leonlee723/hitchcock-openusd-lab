#!/usr/bin/env bash
# Invoke from a clean run directory. Only the local task and runtime are mounted.
set -eu
root=$(cd "$(dirname "$0")/.." && pwd)
prefix="$root/.lab/install/usd-96c1989-gcc12-py312"
pyhome=$("$root/.venv/bin/python" -I -S -c 'import sys; print(sys.base_prefix)')
[[ -f generator.py && -f parameters.json && ! -L generator.py && ! -L parameters.json ]]
[[ ! -e asset.usda && ! -L asset.usda ]]
exec /usr/bin/bwrap --die-with-parent --new-session --unshare-all --clearenv \
    --ro-bind /usr/lib /usr/lib --symlink usr/lib /lib --symlink usr/lib64 /lib64 \
    --ro-bind /usr/lib64 /usr/lib64 --ro-bind "$pyhome" /python \
    --ro-bind "$prefix/lib" /usd/lib --ro-bind "$prefix/plugin" /usd/plugin \
    --proc /proc --dev /dev --tmpfs /tmp --bind "$PWD" /task \
    --ro-bind "$PWD/parameters.json" /task/parameters.json \
    --ro-bind "$PWD/generator.py" /task/generator.py --chdir /task \
    --setenv HOME /tmp --setenv PATH /python/bin --setenv LANG C.UTF-8 \
    --setenv PYTHONPATH /usd/lib/python3.12/site-packages --setenv LD_LIBRARY_PATH /usd/lib:/python/lib \
    /python/bin/python3.12 -B -S generator.py --params parameters.json --output asset.usda --seed 0
