#!/bin/bash
# Build just a derived caller against the original plugin, outside its build tree.
set -eu
source scripts/unified/env.sh
d=$1
mkdir "$d/label"
old=$R/experiments/compute05
sdk=$R/.lab/compute05
export CPATH="$sdk/sdk/include" PYTHONPATH="$B/modules" PXR_WORK_THREAD_LIMIT=4
export LD_LIBRARY_PATH="$sdk/install/lib:$sdk/sdk/lib:$P/lib:$L:$U/lib"
cp "$old/graph.cpp" "$old/kernel.h" "$d/label/"
sed 's/if (i==5) edit(m,"lab:unused",42.);/if (i==5) require(a.SetDisplayName("Package A"),"label");/' "$old/fixture.h" >"$d/label/fixture.h"
cd "$d/label"
grep SetDisplayName fixture.h
"$U/bin/clang++-14" -std=c++17 -O2 -DNDEBUG -DPXR_BOOST_PYTHON_NO_PY_SIGNATURES \
 -isystem "$sdk/sdk/include" -isystem "$P/include/python3.12" graph.cpp -o graph \
 -L"$sdk/install/lib" -lkernel05 -L"$sdk/sdk/lib" -lusd_execUsd -lusd_usdGeom -lusd_usd -lusd_sdf -lusd_tf -lusd_gf -lusd_vt -lusd_trace -lusd_exec -lusd_ef -lusd_vdf -lusd_plug -lusd_arch -lusd_python -L"$P/lib" -lpython3.12 -ldl
./graph steps "$d/params.usda" "$sdk/install/lib/schema" >stdout
"$P/bin/python3.12" -IB - <<'PY'
import json
rows=list(map(json.loads,open('stdout')))
r=rows[5]
assert r['step']=='S5' and r['before']==r['after'] and rows[4]['A']==r['A']
print(r['before'],r['after'],r['notices'])
PY
