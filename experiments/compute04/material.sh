#!/bin/bash
set -eu
p=$PWD/.lab/h/py/cpython-3.12.16-linux-x86_64-gnu
env -i PATH=/usr/bin:/bin LANG=C.UTF-8 LD_LIBRARY_PATH="$p/lib" "$p/bin/python3.12" -IBS experiments/compute04/material.py "$1"
