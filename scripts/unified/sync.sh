#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")/../.."
exec env -i HOME="$HOME" PATH=/usr/bin:/bin UV_PROJECT_ENVIRONMENT="$PWD/.lab/u/worker" UV_PYTHON_DOWNLOADS=never \
 .lab/p1/uv sync --project runtimes/usd-python --python /usr/bin/python3.10 --offline --locked
