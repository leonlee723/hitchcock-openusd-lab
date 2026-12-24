#!/bin/bash
set -eu
source "$(dirname "$0")/env.sh"
ulimit -c 0
for option in -fstrict-aliasing -fno-strict-aliasing;do
    "$CXX" -std=c++17 -O2 -fPIC -DNDEBUG -I"$P/include/python3.12" "$option" scripts/unified/probe/keywords.cpp \
        -L"$P/lib" -lpython3.12 -L"$S/lib" -lusd_python -lusd_boost -o "$B/keywords$option"
    result=0
    PYTHONHOME="$P" "$B/keywords$option" || result=$?
    echo "$option exit=$result"
    if [[ $option == -fno-strict-aliasing ]];then exit "$result";fi
done
