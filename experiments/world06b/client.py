"""Trusted synthetic review harness. No approval endpoint on the public Gateway."""

import json
from pathlib import Path
import sys
import time

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "src"))
from hitchcock.world import canonical, invoke, key


def read(p):
    return json.loads(p.read_bytes())


def ops(view, width=1.1, physical=False):
    result = []
    for i, path in enumerate(view["stage"]["items"]):
        z = view["stage"]["metadata"]["upAxis"]["value"] == "Z"
        proposal = None
        if physical and (i == 0 or physical == "both"):
            known = view["stage"]["items"][path]["mass"] is not None
            proposal = dict(
                assumption="solid-uniform-local",
                label="box",
                kg=None if known else 3.0,
                source="authored" if known else "synthetic-test",
            )
        result.append(
            dict(
                target=path,
                center=[-0.95 + i * 1.9, 0, 0],
                size=[width, 0.6, 0.9] if z else [width, 0.9, 0.6],
                physics=proposal,
            )
        )
    return result


def approve(root, task, view, args, review, scope, expires=60):
    permission = "publish" if "manifest" in args else "rollback"
    data = dict(
        testOnly=True,
        actor="fixture-reviewer",
        project=task,
        expected=view["revision"],
        permission=permission,
        params=args,
        review=review,
        scope=scope,
        closure=view["stage"]["closure"],
        expires=time.time() + expires,
        identity=view["identity"],
    )
    token = key(data)
    file = root / ("approval-" + token + ".json")
    with file.open("xb") as out:
        out.write(canonical(data))
    file.chmod(0o444)
    return dict(**args, approval=token)


def plan(root, task, view, operations):
    rev = view["revision"]
    out = invoke(root, task, "world.plan_patch", rev, ops=operations)
    args = dict(manifest=out["manifest"])
    review = invoke(root, task, "world.review_patch", rev, **args)
    assert review["review"] == out["review"] and review["scope"] == [
        o["target"] for o in operations
    ]
    return approve(root, task, view, args, out["review"], review["scope"])


def rollback(root, task, view, number):
    history = read(root / task / "current.json")["history"]
    args = approve(
        root,
        task,
        view,
        dict(restore=number, reason="review"),
        key(history[number]),
        read(root / ("project-" + task + ".json"))["targets"],
    )
    return invoke(root, task, "world.rollback_revision", view["revision"], **args)
