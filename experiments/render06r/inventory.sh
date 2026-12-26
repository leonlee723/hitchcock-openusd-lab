#!/bin/bash
set -euo pipefail
export LC_ALL=C
roots=(.lab/physical06a .lab/physical061 .lab/h/sdk)
find "${roots[@]}" -printf '%p\t%y\t%s\t%T@\t%l\0' | sort -z > "$1.stat"
find "${roots[@]}" -type f \( -name '*.nb[ic]' -o -path '.lab/h/sdk/*' -o -name '*.py' -o -name '*.cpp' -o -name '*.h' -o -path '*/jobs/*' \) -print0 | sort -z | xargs -0 sha256sum > "$1.sha"
