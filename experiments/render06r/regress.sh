#!/bin/bash
set -euo pipefail
w=$1
export TMPDIR=$w/tmp HOME=$w/home PYTHONDONTWRITEBYTECODE=1
git rev-parse HEAD phase-0.6A.1^{} baseline/pre-0.6R^{} 30663d4^{tree} b9c0fbd^{tree}
sha256sum --quiet -c "$w/baseline.sha256" reports/phase-0-4/native.sha256 reports/phase-0-5/{source,inputs}.sha256 environments/sources.sha256 reports/phase-0-6a/inputs.sha256 reports/phase-0-6a-1/regression/cache-incident.sha256
.lab/p1/envs/core/bin/python -B scripts/subtrees.py verify
.venv/bin/python -B experiments/physical06a1/verify_source.py "$PWD" custom
.venv/bin/python -B scripts/opendcc/verify-native.py
.venv/bin/python -B scripts/unified/native_audit.py .lab/h/release.T2sEL9k6/stage
.venv/bin/python -B scripts/unified/audit.py .lab/h/release.T2sEL9k6
