"""Repeat the accepted UI intentions in an independent typed client session."""

import json, sys
from client_cli import Session, apply

source = Session(sys.argv[1])
dest = Session(sys.argv[2])
rows = json.loads((source.dir / "current.json").read_bytes())["history"]
for i, row in enumerate(rows[1:4]):
    manifest = json.loads((source.dir / (row["reason"]["manifest"] + ".json")).read_bytes())
    op = manifest["ops"][0]
    v = apply(dest, i, op)
    assert v["revision"] == i + 1
    print(json.dumps(dict(task=dest.task, op=op, receipt=v["receipt"])))
