"""Local cooperative transactions for owned, sealed fixture workspaces only."""

from . import managed
import fcntl
import importlib.util
import json
import os
from pathlib import Path
import time
from .authoring import INDEX, Project, protected
from .world_usd import closure, compose, context, derive, open_stage, verify_patch
from ..protocol import require, encode, unique, artifact
from ..sdk_identity import BUILD_ID, digest, LOCK
from ..world import canonical, check_time, identity, key, SPECS


def load(path):
    protected(path, 4194304)
    return json.loads(path.read_bytes(), object_pairs_hook=unique)


def capabilities(project):
    require(
        project["type"] == "general@1" and project["resolver"] == "flat-local@1", "BAD_RESOLVER"
    )
    require(
        0 < len(project["targets"]) <= 8
        and len(set(project["targets"])) == len(project["targets"]),
        "BAD_SCOPE",
    )
    require(
        all(
            isinstance(p, str)
            and p.startswith("/")
            and ".." not in p
            and not any(p.startswith(other + "/") for other in project["targets"] if p != other)
            for p in project["targets"]
        ),
        "BAD_SCOPE",
    )
    names = set(SPECS)
    ids = set()
    writable = True
    for ext in project["extensions"]:
        require(
            set(ext) == {"id", "version", "provides", "requires", "permissions"},
            "INVALID_EXTENSION",
        )
        require(ext["id"] not in ids, "DUPLICATE_ID")
        ids.add(ext["id"])
        for provided in ext["provides"]:
            require(provided not in names and provided.startswith(ext["id"] + "."), "DUPLICATE_ID")
            names.add(provided)
        if ext != {
            "id": "lab",
            "version": 1,
            "provides": ["lab.describe"],
            "requires": ["world.inspect"],
            "permissions": ["read"],
        }:
            writable = False
    return writable


class WorldProject(Project):
    def __init__(self, directory, request):
        super().__init__(directory, request)
        self.c = request["context"]
        self.action = request["capability_id"]
        self.spec = load(directory.parent / ("project-" + self.task + ".json"))
        self.managed = self.spec["profile"] == "managed-lab@1"
        if self.managed:
            managed.grant(self)
        require(
            self.spec["id"] == self.task
            and (self.managed or self.spec["profile"] == "synthetic-only@1"),
            "BAD_SCOPE",
        )
        self.writable = capabilities(self.spec)
        # Only a locally provisioned lab can opt in to the synthetic approver.
        self.writable &= self.managed or any(
            p.name.startswith("phase06b.") and p.parent.name == ".lab" for p in directory.parents
        )
        self.state = load(directory / INDEX)
        self.current = len(self.state["history"]) - 1
        self.head = self.state["history"][-1]
        require(
            self.head["revision"] == self.current and self.state["project"] == key(self.spec),
            "INTEGRITY",
        )
        self.pin = key(self.state)
        if self.managed:
            managed.history(self)
        if "approval" in self.head:
            previous = load(directory.parent / ("approval-" + self.head["approval"] + ".json"))
            require(key(previous) == self.head["approval"], "INTEGRITY")
            if "manifest" in previous["params"]:
                mid = previous["params"]["manifest"]
                accepted = load(directory / (mid + ".json"))
                require(
                    key(accepted) == mid and accepted["files"] == self.head["files"], "INTEGRITY"
                )
        self.expected = self.c["expected"]
        if self.action != "world.inspect":
            require(self.expected == self.current, "CONFLICT")
            require(self.writable and self.c["actor"] == self.spec["reviewer"], "REVIEW_REQUIRED")
        self.stage, self.files = open_stage(directory, self.head["root"])
        require(self.files == self.head["files"], "INTEGRITY")
        self.view = context(self.stage, self.spec, self.current, self.files)

    def read_manifest(self):
        token = self.p["manifest"]
        data = load(self.dir / (token + ".json"))
        require(key(data) == token, "INTEGRITY")
        require(
            data["expected"] == self.current
            and data["closure"] == self.view["closure"]
            and data["project"] == self.task
            and data["identity"] == self.c["identity"],
            "STALE_APPROVAL",
        )
        self.check_files(data)
        staged, files = open_stage(self.dir, data["root"])
        require(files == data["files"], "INTEGRITY")
        report = (
            managed.verify(self.stage, staged, data, self.spec)
            if self.managed
            else verify_patch(self.stage, staged, data)
        )
        require(key(report) == data["review"], "INTEGRITY")
        return data, report

    def check_files(self, data):
        require(closure(self.dir, data["root"]) == data["files"], "INTEGRITY")

    def plan(self):
        ops = self.p["ops"]
        require(
            self.managed == ("kind" in ops[0])
            and all(("kind" in op) == self.managed for op in ops),
            "BAD_SCOPE",
        )
        text, evidence = (managed.derive if self.managed else derive)(
            self.stage, self.spec, ops, self.current, self.view["closure"]
        )
        patch = self.put("patch", text)["file"]
        root = self.put("snapshot", compose(self.stage, patch, self.head["root"]))["file"]
        staged, files = open_stage(self.dir, root)
        data = dict(
            project=self.task,
            request=self.command,
            expected=self.current,
            identity=self.c["identity"],
            closure=self.view["closure"],
            ops=ops,
            evidence=evidence,
            patch=patch,
            root=root,
            files=files,
            risk="synthetic static SI validation only",
            permission="publish",
            deterministic=True,
        )
        report = (
            managed.verify(self.stage, staged, data, self.spec)
            if self.managed
            else verify_patch(self.stage, staged, data)
        )
        data["review"] = key(report)
        token = key(data)
        path = self.dir / (token + ".json")
        with path.open("xb") as out:
            out.write(canonical(data))
        path.chmod(0o444)
        self.refs[token] = artifact(self.dir, self.task, path.name)
        check_time(self.c)
        return dict(
            manifest=token,
            review=data["review"],
            evidence=evidence,
            patch=patch,
            root=root,
            validation=report["checks"],
            digest=files[patch],
        )

    def switch(self):
        is_publish = self.action == "world.publish_patch"
        if is_publish:
            data, _ = self.read_manifest()
            target = {k: data[k] for k in ("root", "files")}
            scope = [op["target"] for op in data["ops"]]
            review = data["review"]
        else:
            target = self.state["history"][self.p["restore"]]
            self.check_files(target)
            scope = managed.restore_scope(self.spec, target)
            review = key(target)
        token = self.p["approval"]
        ticket = self.dir.parent / ("approval-" + token + ".json")
        approved = load(ticket)
        args = {k: v for k, v in self.p.items() if k != "approval"}
        want = dict(
            testOnly=True,
            project=self.task,
            actor=self.c["actor"],
            permission=SPECS[self.action].permission,
            expected=self.current,
            closure=self.view["closure"],
            identity=self.c["identity"],
            scope=scope,
            params=args,
            review=review,
            expires=approved["expires"],
        )
        if self.managed:
            want.update(profile=key(self.spec), reviewer="local-test-confirm", request=self.command)
        require(key(approved) == token and approved == want, "STALE_APPROVAL")
        revision = self.current + 1
        record = dict(
            root=target["root"],
            files=target["files"],
            revision=revision,
            parent=self.current,
            approval=token,
            reason=args,
            request=self.command,
            review=review,
        )
        next_view = context(
            open_stage(self.dir, target["root"])[0], self.spec, revision, target["files"]
        )
        reply = self.answer(dict(revision=revision, stage=next_view, receipt=record))
        encode(dict(id=self.command, result=reply))
        fd = os.open(self.dir, os.O_DIRECTORY | os.O_NOFOLLOW)
        try:
            try:
                fcntl.flock(fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
            except BlockingIOError:
                require(False, "CONFLICT")
            require(key(load(self.dir / INDEX)) == self.pin, "CONFLICT")
            require(
                key(load(self.dir.parent / ("project-" + self.task + ".json"))) == key(self.spec),
                "INTEGRITY",
            )
            require(
                key(load(ticket)) == token and time.time() < approved["expires"], "STALE_APPROVAL"
            )
            require(identity() == self.c["identity"], "IDENTITY_MISMATCH")
            if is_publish:
                require(
                    key(load(self.dir / (args["manifest"] + ".json"))) == args["manifest"],
                    "INTEGRITY",
                )
            self.check_files(self.head)
            self.check_files(target)
            check_time(self.c)
            if self.managed:
                managed.grant(self)
                require(
                    not any(i.get("request") == self.command for i in self.state["history"]),
                    "CONFLICT",
                )
            self.state["history"].append(record)
            self.commit()
            return reply
        finally:
            os.close(fd)

    def answer(self, out):
        require(set(SPECS[self.action].outputs) <= set(out) | {"identity"}, "INVALID_OUTPUT")
        return dict(
            output=dict(**out, identity=self.c["identity"], request=self.command, pid=os.getpid()),
            artifacts=list(self.refs.values()),
        )

    def run(self):
        if self.action == "world.inspect":
            return self.answer(
                dict(
                    stage=self.view,
                    revision=self.current,
                    record=self.head,
                    writable=self.writable,
                    actual=dict(
                        build=BUILD_ID,
                        abi=sysconfig_abi(),
                        modules={
                            k: importlib.util.find_spec("pxr." + k) is not None
                            for k in ("Exec", "ExecUsd", "UsdMtlx")
                        },
                        disabled=LOCK["off"],
                    ),
                )
            )
        if self.action == "world.plan_patch":
            return self.answer(self.plan())
        if self.action == "world.review_patch":
            data, report = self.read_manifest()
            return self.answer(
                dict(
                    **report,
                    review=data["review"],
                    evidence=data["evidence"],
                    scope=[op["target"] for op in data["ops"]],
                    risk=data["risk"],
                )
            )
        return self.switch()


def sysconfig_abi():
    import sysconfig

    return sysconfig.get_config_var("SOABI")


def execute_world(request):
    directory = Path.cwd() / request["workspace"]
    require(directory.is_dir() and directory.resolve() == directory, "BAD_PATH")
    require(
        sysconfig_abi() == LOCK["soabi"]
        and digest(Path("/proc/self/exe")) == request["context"]["identity"]["executable"],
        "IDENTITY_MISMATCH",
    )
    return WorldProject(directory, request).run()
