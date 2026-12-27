set -eo pipefail
z=$(cd "$(dirname "$0")/../../.." && pwd)
id=$1;shift
log=$z/logs/$id
test ! -e "$log"
export XAUTHORITY=${XAUTHORITY:-$HOME/.Xauthority}
export HOME=$z/home TMPDIR=${EXPERIMENT_TMP:-$z/tmp} PYTHONDONTWRITEBYTECODE=1 XDG_CACHE_HOME=$z/home/cache CUDA_CACHE_PATH=$z/home/cuda UV_OFFLINE=1
{ date -Is; pwd; printf '%q ' "$@"; echo; } > "$log.cmd"
rc=0
/usr/bin/time -f 'wall=%e RSS_KB=%M' -o "$log.time" "$@" > "$log" 2>"$log.err" || rc=$?
echo "$rc" > "$log.rc"
echo "$id $rc"
exit "$rc"
