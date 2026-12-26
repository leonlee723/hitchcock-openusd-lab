w=$PWD/.lab/physical06a
x=$PWD/experiments/physical06a
e=$PWD/reports/phase-0-6a
u=$PWD/.lab/p1/uv
p=$PWD/.lab/p1/envs/core/bin/python
q=$PWD/.lab/h/py/cpython-3.12.16-linux-x86_64-gnu/bin/python3.12
g=$w/gen/bin/python
clean(){ env -i HOME="$w/home" PATH=/usr/bin:/bin LANG=C.UTF-8 UV_SYSTEM_CERTS=true UV_CACHE_DIR="$w/cache" UV_HTTP_TIMEOUT=100 UV_PYTHON_DOWNLOADS=never UV_LINK_MODE=copy "$@"; }
gate(){
 local name=$1 code; shift
 test ! -e "$w/$name.log" || return 90
 /usr/bin/time -o "$w/$name.time" -f '%e wall %U user %S sys %M KiB' "$@" >"$w/$name.log" 2>&1
 code=$?
 { printf '%s %s ' "$name" "$code"; printf '%q ' "$@"; echo; } >>"$w/gates"
 echo "$name $code"; if ((code));then tail -5 "$w/$name.log"|cut -c1-180;fi
 return "$code"
}
n=$w/nw/bin/python; h=/usr/local/cuda-12.8; export a=$w/nw/lib/python3.12/site-packages b=$w/gen/lib/python3.12/site-packages
sim(){ local id=$1 backend=$2 device=$3 prefix=$4 hz=$5 mode=${6:-run}
mkdir "$d/$id" && gate "$id" timeout 720 bash $x/run.sh "$backend" sim.py "$d" "$backend" "$device" "$prefix" "$hz" "$d/$id" "$mode"; }
