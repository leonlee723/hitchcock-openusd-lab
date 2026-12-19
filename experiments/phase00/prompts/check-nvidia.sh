#!/usr/bin/env bash
set -euxo pipefail
cd "$(dirname "$0")/../../.."
root=$PWD
code="$root/experiments/phase00/prompts"
dir="$root/.lab/ca-review"
mkdir -p "$dir/joint_agent/prompts/data"
cd "$dir"
src=https://raw.githubusercontent.com/NVIDIA-Omniverse/usd-content-agents/0709377ed35fb066361a0d6735d21984b885fe36
for path in LICENSE NOTICE apps/joint_agent/joint_agent/prompts/{schema.py,library.py,matching.py,rendering.py,data/ur10e.yaml}; do
    [[ -f ${path##*/} ]] || curl -fsSL "$src/$path" -o "${path##*/}"
done
sha256sum -c "$code/nvidia.sha256"
cp schema.py library.py matching.py rendering.py joint_agent/prompts/
cp ur10e.yaml joint_agent/prompts/data/
[[ -d env ]] || uv venv --python 3.12.12 env
uv pip sync --require-hashes --python env/bin/python "$code/nvidia-requirements.txt"
bwrap --unshare-net --die-with-parent --ro-bind / / --dev /dev --proc /proc --tmpfs /tmp \
    --clearenv --setenv PYTHONPATH "$dir" "$dir/env/bin/python" -B "$code/check_nvidia.py"
