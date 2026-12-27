"""Scoped synthetic client. Confirmation is separate from planning and never a tool."""

from dataclasses import asdict
import json, re, time
from uuid import uuid4
from .world import ROOT, InvocationContext, canonical, key, identity, managed_store, restore_scope
from .gateway import dispatch
from .protocol import Failure, require


def read(p):
    require(
        p.resolve() == p
        and p.is_file()
        and p.stat().st_nlink == 1
        and not p.stat().st_mode & 0o222
        and p.stat().st_size <= 4194304,
        "BAD_PATH",
    )
    return json.loads(p.read_bytes())


class Session:
    def __init__(self, task: str, *, store=ROOT / ".lab/world-lab"):
        require(re.fullmatch("session[0-9a-f]{32}", task), "BAD_SCOPE")
        self.task = task
        self.root = managed_store(store) / task
        self.dir = self.root / task
        self.spec = read(self.root / f"project-{task}.json")
        grant = read(self.root.parent / "grants" / task)
        require(
            key(self.spec) == grant["spec"] and self.spec["root"] == str(self.root), "BAD_SCOPE"
        )
        self.actor = self.spec["reviewer"]
        self.trace = self.root / "trace.jsonl"

    def call(self, name, expected=-1, rid=None, **params):
        c = InvocationContext(self.task, expected, self.actor, time.time() + 30, False, identity())
        req = dict(
            version="3",
            request_id=rid or uuid4().hex,
            workspace=self.task,
            capability_id="world." + name,
            parameters=params,
            context=asdict(c),
        )
        t = time.time()
        reply = dispatch(canonical(req), self.root)
        with self.trace.open("ab") as f:
            f.write(canonical(dict(start=t, end=time.time(), request=req, result=reply)) + b"\n")
        if not reply["ok"]:
            raise Failure(reply["error"], name)
        out = reply["output"]
        require(
            out["identity"] == c.identity and out["request"] == req["request_id"],
            "IDENTITY_MISMATCH",
        )
        return out

    def inspect(self):
        return self.call("inspect")

    def review(self, expected, op, gesture):
        if "restore" in op:
            require(
                set(op) == {"restore", "reason"}
                and type(op["restore"]) is int
                and 0 <= op["restore"] < expected
                and op["reason"] in ["undo", "redo"],
                "INVALID_INPUT",
            )
            v = self.inspect()
            require(v["revision"] == expected, "CONFLICT")
            row = read(self.dir / "current.json")["history"][op["restore"]]
            params = op
            report = dict(
                review=key(row),
                changes=[dict(fromRevision=expected, toContent=op["restore"], root=row["root"])],
                scope=restore_scope(self.spec, row),
            )
        else:
            plan = self.call("plan_patch", expected, ops=[op])
            params = dict(manifest=plan["manifest"])
            report = self.call("review_patch", expected, **params)
            require(report["review"] == plan["review"], "INTEGRITY")
        data = dict(
            task=self.task,
            expected=expected,
            gesture=gesture,
            op=op,
            params=params,
            review=report["review"],
            scope=report["scope"],
            changes=report["changes"],
            expires=time.time() + 60,
            identity=key(identity()),
        )
        path = self.root / ("intent-" + key(data) + ".json")
        with path.open("xb") as f:
            f.write(canonical(data))
        path.chmod(0o444)
        return dict(intent=key(data), detail=data)

    def confirm(self, intent, gesture):
        require(re.fullmatch("[a-f0-9]{64}", intent), "BAD_PATH")
        data = read(self.root / ("intent-" + intent + ".json"))
        require(
            key(data) == intent
            and data["task"] == self.task
            and data["gesture"] == gesture
            and data["identity"] == key(identity())
            and time.time() < data["expires"],
            "STALE_APPROVAL",
        )
        params = data["params"]
        rollback = "restore" in params
        v = self.inspect()
        expected = data["expected"]
        require(v["revision"] == expected, "CONFLICT")
        ticket = dict(
            testOnly=True,
            project=self.task,
            actor=self.actor,
            permission="rollback" if rollback else "publish",
            expected=expected,
            closure=v["stage"]["closure"],
            identity=v["identity"],
            scope=data["scope"],
            params=params,
            review=data["review"],
            expires=data["expires"],
            profile=key(self.spec),
            reviewer="local-test-confirm",
            request=gesture,
        )
        token = key(ticket)
        path = self.root / ("approval-" + token + ".json")
        try:
            with path.open("xb") as f:
                f.write(canonical(ticket))
        except FileExistsError:
            raise Failure("CONFLICT", "duplicate gesture")
        path.chmod(0o444)
        result = self.call(
            "rollback_revision" if rollback else "publish_patch",
            expected,
            gesture,
            approval=token,
            **params,
        )
        require(
            result["receipt"]["request"] == gesture and result["receipt"]["approval"] == token,
            "INTEGRITY",
        )
        return result
