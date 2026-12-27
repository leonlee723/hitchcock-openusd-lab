#!/bin/bash
set -eu
s=$PWD/.lab/compute04/feature/sdk
p=$PWD/.lab/h/py/cpython-3.12.16-linux-x86_64-gnu
export TMPDIR=$1/tmp
source=$(dirname "$0")/host.cpp
if [[ ${2:-} == hostRefine ]];then
 sed '/    p.frame=/a\    if(std::getenv("REFINE_TEST")) p.complexity=1.3f;' "$source" > "$1/refine.cpp"
 source=$1/refine.cpp
fi
g++ -std=c++17 -I"$s/include" -I"$p/include/python3.12" "$source" -o "$1/${2:-host}" \
 -L"$s/lib" -L"$p/lib" -Wl,-rpath-link,"$s/lib:$p/lib" -lusd_{usdImagingGL,usdImaging,hd,usdGeom,usd,sdf,tf,gf,vt,ar,plug,work,python,arch} -ltbb -lpython3.12
