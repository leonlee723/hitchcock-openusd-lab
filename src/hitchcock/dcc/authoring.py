"""Single-flight, local Linux USD projects. Only current.json commits a snapshot."""
import fcntl
import json
import os
from pathlib import Path
import re
import sys
from tempfile import NamedTemporaryFile, TemporaryDirectory
from uuid import uuid4

from pxr import Gf, Sdf, Usd, UsdGeom

from ..gateway import check_translation, validate
from ..protocol import Failure, LIMIT, artifact, encode, require, unique
from ..sdk_identity import BUILD_ID, digest
from .contract import TILE, MARKER, OP
from .smoke import fixture, ANCHOR, ZERO

BASE = "base.usda"
INDEX = "current.json"
INITIAL = {TILE: ZERO, MARKER: ANCHOR}


def base_text() -> str:
    layer = Sdf.Layer.CreateAnonymous(".usda")
    layer.ImportFromString(fixture(True))
    layer.pseudoRoot.SetInfo("upAxis", "Y")
    return layer.ExportToString()


def opinions(values: dict, children: tuple = ()) -> str:
    stage = Usd.Stage.CreateInMemory()
    for prim in values:
        require(prim in INITIAL, "BAD_PRIM")
        xyz = values[prim]
        check_translation(xyz)
        stage.OverridePrim(prim).CreateAttribute(OP[1:], Sdf.ValueTypeNames.Double3,
                                                 custom=False).Set(Gf.Vec3d(*xyz))
    layer = Sdf.Layer.CreateAnonymous(".usda")
    layer.TransferContent(stage.GetRootLayer())
    if children:
        root = layer.pseudoRoot
        for field, value in dict(defaultPrim="World", upAxis="Y", metersPerUnit=1.,
                                 framesPerSecond=24., timeCodesPerSecond=24.).items():
            root.SetInfo(field, value)
        layer.subLayerPaths = list(children)
    return layer.ExportToString()


def protected(path: Path, limit: int = 16384) -> None:
    require(not path.is_symlink() and path.is_file() and path.stat().st_nlink == 1
            and path.stat().st_size <= limit and not path.stat().st_mode & 0o222, "BAD_PATH")


def guard(stage: Usd.Stage, target: str | None = None) -> None:
    """Only a local working layer may receive opinions. Never save it in place."""
    for layer in stage.GetLayerStack():
        layer.SetPermissionToSave(False)
        layer.SetPermissionToEdit(layer.anonymous or Path(layer.realPath).name == target)
        if target and Path(layer.realPath).name == target:
            stage.SetEditTarget(layer)
    if target:
        require(Path(stage.GetEditTarget().GetLayer().realPath).name == target, "BAD_TARGET")


class Project:
    def __init__(self, directory: Path, request: dict):
        self.dir = directory
        self.task = request["workspace"]
        self.command = request["request_id"]
        self.p = request["parameters"]
        self.action = request["capability_id"][7:]
        self.refs = {}

    def put(self, kind: str, text: str) -> dict:
        name = BASE if kind == "base" else f"{kind}-{uuid4().hex}.usda"
        path = self.dir / name
        with path.open("x") as out:
            out.write(text)
        path.chmod(0o444)
        return dict(file=name, sha256=digest(path))

    def verify(self, ref: dict, kind: str, text: str) -> str:
        name = ref["file"]
        require(name == BASE if kind == "base" else
                re.fullmatch(kind + r"-[a-f0-9]{32}\.usda", name), "BAD_PATH")
        path = self.dir / name
        protected(path)
        require(path.read_bytes() == text.encode() and digest(path) == ref["sha256"], "FOREIGN_EDIT")
        self.refs[name] = artifact(self.dir, self.task, name)
        return name

    def commit(self) -> None:
        data = json.dumps(self.state, allow_nan=False, indent=2) + "\n"
        require(len(data.encode()) <= 4194304, "PROJECT_FULL")
        with NamedTemporaryFile(dir=self.dir, prefix=".pending-", delete=False, mode="w") as f:
            f.write(data)
        path = Path(f.name)
        path.chmod(0o444)
        path.replace(self.dir / INDEX)

    def revision(self, number: int) -> dict:
        require(0 <= number <= self.current, "UNKNOWN_REVISION")
        rev = self.state["history"][number]
        self.verify(rev, "rev", opinions(rev["values"], (BASE,)))
        return rev

    def session(self, name: str, *, owned: bool = True) -> dict:
        item = self.state["sessions"].get(name)
        require(item and (not owned or item["actor"] == self.p["actor"]), "NOT_OWNER")
        require(item["session"] == name and all(
            entry is item or item["file"] != entry["file"]
            for entry in self.state["sessions"].values()), "BAD_TARGET")
        require(item["status"] == "open", "CLOSED")
        self.verify(item, "work", opinions(item["values"]))
        rev = self.revision(item["base"])
        self.verify(item["view"], "view", opinions({}, (item["file"], rev["file"])))
        if owned and "work" in self.p and item["work"] != self.p["work"]:
            raise Failure("WORK_CONFLICT", "Stale work", work=item["work"], base=item["base"],
                          current=self.current)
        return item

    def snapshot(self, item: dict) -> None:
        item.update(self.put("work", opinions(item["values"])))
        rev = self.revision(item["base"])
        item["view"] = self.put("view", opinions({}, (item["file"], rev["file"])))

    def inspect(self, rev: dict, item: dict | None = None, other: dict | None = None) -> dict:
        root = item["view"]["file"] if item else rev["file"]
        stage = Usd.Stage.Open(str(self.dir / root))
        sources = [rev]
        if item:
            sources.insert(0, item)
        if other:
            stage.GetSessionLayer().subLayerPaths = [str(self.dir / other["file"])]
            sources.insert(0, other)
        guard(stage, item["file"] if item else None)
        layers = sorted(x.realPath for x in stage.GetUsedLayers() if not x.anonymous)
        names = {BASE, root, *(s["file"] for s in sources)}
        require(layers == sorted(str(self.dir / n) for n in names)
                and not stage.GetCompositionErrors() and stage.GetDefaultPrim().GetPath() == "/World"
                and UsdGeom.GetStageUpAxis(stage) == "Y" and UsdGeom.GetStageMetersPerUnit(stage) == 1
                and stage.GetFramesPerSecond() == stage.GetTimeCodesPerSecond() == 24, "BAD_STAGE")
        props = {}
        for prim, initial in INITIAL.items():
            attr = stage.GetAttributeAtPath(prim + OP)
            stack = [Path(spec.layer.realPath).name for spec in attr.GetPropertyStack()]
            expected = [s for s in sources if prim in s["values"]]
            value = list(attr.Get())
            require(stack == [s["file"] for s in expected] + [BASE]
                    and value == (expected[0]["values"][prim] if expected else initial)
                    and attr.GetTypeName() == Sdf.ValueTypeNames.Double3 and not attr.GetNumTimeSamples(),
                    "BAD_STACK")
            props[prim + OP] = dict(value=value, stack=stack,
                                    prim_stack=[Path(x.layer.realPath).name for x in attr.GetPrim().GetPrimStack()])
        weight = stage.GetAttributeAtPath(TILE + ".primvars:weight")
        require(weight.Get() == .25 and len(weight.GetPropertyStack()) == 1
                and stage.GetAttributeAtPath(MARKER + ".size").Get() == .45, "BAD_STAGE")
        return dict(root=root, target=item["file"] if item else None, layers=sorted(names),
                    properties=props, axis="Y", fps=24, meters=1, weight=weight.Get())

    def compare(self, item: dict | None) -> None:
        base = item["base"] if item else self.current
        touched = set()
        for step in self.state["history"][base + 1:]:
            touched.update(step["touched"])
        conflicts = sorted(touched.intersection(item["values"])) if item else []
        if self.p["expected"] != self.current or (base != self.current and self.action != "rebase") or conflicts:
            raise Failure("REVISION_CONFLICT", "Inspect before retry", base=base, current=self.current,
                          expected=self.p["expected"], properties=[k + OP for k in conflicts],
                          reason="overlap" if conflicts else "stale")

    def publish(self, item: dict | None, source: dict) -> dict:
        self.compare(item)
        parent = self.revision(self.current)
        values = parent["values"] | item["values"] if item else source["values"]
        touched = sorted(item["values"] if item else INITIAL)
        record = dict(**self.put("rev", opinions(values, (BASE,))), values=values,
                      command=self.command, parent=self.current, actor=self.p["actor"],
                      touched=touched, dependency=self.state["base"]["sha256"], result="published")
        if item:
            record.update(session=item["session"], base=item["base"], input=item["sha256"],
                          work=item["work"], layer=item["file"])
            item.update(status="published", closed_by=self.command)
        else:
            record.update(restore=self.p["revision"])
        self.state["history"].append(record)
        self.current += 1
        return self.revision(self.current)

    def run(self) -> dict:
        action, p = self.action, self.p
        if action == "create":
            self.state = dict(project=self.task, build_id=BUILD_ID, base=self.put("base", base_text()),
                              history=[dict(**self.put("rev", opinions({}, (BASE,))), values={},
                                            command=self.command, parent=None)], sessions={})
        else:
            index = self.dir / INDEX
            protected(index, 4194304)
            self.state = json.loads(index.read_bytes(), object_pairs_hook=unique)
            require(self.state["project"] == self.task and self.state["build_id"] == BUILD_ID, "BAD_PROJECT")
        self.verify(self.state["base"], "base", base_text())
        self.current = len(self.state["history"]) - 1
        number = p.get("revision", self.current)
        rev = self.revision(number)
        item = other = None
        sessions = self.state["sessions"]
        name = p.get("session")
        if action == "rollback":
            require(p["actor"] == "director", "NOT_OWNER")
            self.inspect(rev)
            rev = self.publish(None, rev)
            number = self.current
        elif action == "begin":
            require(name not in sessions, "ALREADY_EXISTS")
            item = sessions[name] = dict(actor=p["actor"], session=name, work=0, status="open",
                                         base=self.current, values={}, changes=[], command=self.command)
            self.snapshot(item)
        elif name:
            item = self.session(name)
            number = item["base"]
            rev = self.revision(number)
            if action in ("publish", "rebase"):
                require(item["values"], "EMPTY")
                self.inspect(rev, item)
                if action == "publish":
                    rev = self.publish(item, rev)
                    item = None
                else:
                    self.compare(item)
                    rev = self.revision(self.current)
                    item.update(base=self.current, work=item["work"] + 1)
                    self.snapshot(item)
                    item["changes"].append(dict(command=self.command, rebase_from=number, base=self.current))
                number = self.current
            elif action == "edit":
                prim = p["prim"]
                before = item["values"].get(prim, rev["values"].get(prim, INITIAL[prim]))
                stage = Usd.Stage.Open(str(self.dir / item["view"]["file"]))
                guard(stage, item["file"])
                require(stage.GetAttributeAtPath(prim + OP).Set(Gf.Vec3d(*p["translation"])), "BAD_TARGET")
                item["values"][prim] = p["translation"]
                require(stage.GetEditTarget().GetLayer().ExportToString() == opinions(item["values"]),
                        "FOREIGN_EDIT")
                item["work"] += 1
                self.snapshot(item)
                item["changes"].append(dict(command=self.command, property=prim+OP, before=before,
                                            after=p["translation"], base=number, file=item["file"]))
            elif action == "discard":
                item.update(status="discarded", closed_by=self.command)
            elif action == "preview":
                other = self.session(p["other"], owned=False)
                require(other["base"] == number, "REVISION_CONFLICT")
                require(not item["values"].keys() & other["values"].keys(), "OVERLAP")
        scene = self.inspect(rev, item, other)
        if other:
            other = {k: v for k, v in other.items() if k != "changes"}
        if name:
            require(len(sessions[name]["changes"]) <= 64, "SESSION_FULL")
        require(self.current < 1024, "PROJECT_FULL")
        if action == "list":
            scene["revisions"] = list(range(self.current + 1))
        result = dict(output=dict(build_id=BUILD_ID, pid=os.getpid(), current=self.current,
                                revision=number, record=rev, session=item, preview=other, **scene),
                      artifacts=list(self.refs.values()))
        encode(dict(id=self.command, result=result))  # fail before committing an oversized reply
        if action in ("create", "begin", "edit", "discard", "publish", "rebase", "rollback"):
            self.commit()
        return result


def execute(request: dict) -> dict:
    validate(request)
    if request["version"] == "3":
        from .world_store import execute_world
        return execute_world(request)
    require(request["version"] == "2", "VERSION_MISMATCH")
    root = Path.cwd()
    directory = root / request["workspace"]
    create = request["capability_id"] == "author.create"
    require(not directory.is_symlink() and (create or directory.is_dir()), "BAD_PATH")
    fd = os.open(root if create else directory, os.O_DIRECTORY | os.O_NOFOLLOW)
    try:
        fcntl.flock(fd, fcntl.LOCK_EX)
        if create:
            require(not directory.exists() and not directory.is_symlink(), "ALREADY_EXISTS")
            with TemporaryDirectory(dir=root) as temp:
                result = Project(Path(temp), request).run()
                Path(temp).rename(directory)
                return result
        return Project(directory, request).run()
    finally:
        os.close(fd)


def serve() -> None:
    msg = json.loads(sys.stdin.buffer.readline(LIMIT + 1), object_pairs_hook=unique)
    try:
        response = dict(result=execute(msg["params"]))
    except Failure as exc:
        response = dict(error=dict(code=-32000, message=str(exc), data=exc.data()))
    except (KeyError, TypeError, ValueError, RuntimeError, OSError, IndexError) as exc:
        print(type(exc).__name__, str(exc)[:250], file=sys.stderr)
        response = dict(error=dict(code=-32001, message="Invalid state", data={"code": "BAD_STATE"}))
    sys.stdout.buffer.write(encode(dict(id=msg["id"], **response)))
