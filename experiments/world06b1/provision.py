"""Offline test provisioner. Only generates fresh synthetic USD, never imports a project."""

from pathlib import Path
import sys, time, os
from uuid import uuid4

repo = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(repo / "src"), str(repo / "experiments/world06b")]
from fixtures import generate, seal
from hitchcock.world import identity, key, MANAGED
import json


def provision(axis):
    assert repo.parent.name.startswith("phase06b1.") and repo.parent.parent.name == ".lab"
    assert axis in ["Y", "Z"]
    task = "session" + uuid4().hex
    store = repo / ".lab/world-lab"
    root = store / task
    root.mkdir(parents=True, mode=0o700)
    generate(root, task, axis == "Z")
    prop = root / ("project-" + task + ".json")
    spec = json.loads(prop.read_bytes())
    spec.update(
        profile="managed-lab@1",
        reviewer="operator-" + uuid4().hex,
        role="synthetic-editor",
        session=task,
        root=str(root),
        allowed=spec["targets"][0].rsplit("/", 1)[0],
        operations=list(MANAGED),
        expires=time.time() + 14400,
        identity=identity(),
    )
    index = root / task / "current.json"
    state = json.loads(index.read_bytes())
    state["project"] = key(spec)
    for path, value in [(prop, spec), (index, state)]:
        temp = path.with_suffix(".new")
        seal(temp, value)
        os.replace(temp, path)
    grants = store / "grants"
    grants.mkdir(exist_ok=True, mode=0o700)
    seal(grants / task, dict(spec=key(spec), initial=state["history"][0]))
    print(task)


if __name__ == "__main__":
    provision(sys.argv[1])
