#!/bin/bash
# Cycles FindUSDPixar asks for the Metal generator even on Linux.
# This SDK has no Metal target. Keep every other linker argument verbatim.
set -eu
test "$(uname -s)" = Linux
args=()
for arg in "$@";do
 if [[ $arg == -lMaterialXGenMsl ]];then
  echo "Linux MX probe: omit unused Apple Metal generator $arg" >&2
 else
  args+=("$arg")
 fi
done
exec "${args[@]}"
