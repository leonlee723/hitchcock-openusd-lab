"""Local integration tests, including real workers and disposable failure injection."""

from concurrent.futures import ThreadPoolExecutor
import fcntl
import json
import math
import os
from pathlib import Path
import shutil
import subprocess
import time
import pytest
from client import read, ops, approve, plan, rollback
from hitchcock.gateway import dispatch
from hitchcock.protocol import Failure, LIMIT
from hitchcock.world import (
    ROOT,
    box,
    canonical,
    convert,
    effective,
    identity,
    invoke,
    key,
    refresh_policy,
    resolve,
)
from hitchcock.sdk_identity import digest

HERE = Path(__file__).resolve().parent
TASK = "rack"


@pytest.fixture(scope="session")
def seed(tmp_path_factory):
    work = tmp_path_factory.mktemp("source")
    for name in ("home", "tmp"):
        (work / name).mkdir()
    subprocess.run(
        ["bash", ROOT / "experiments/render06r/sdk.sh", work, HERE / "fixtures.py", work / "world"],
        cwd=ROOT,
        check=True,
    )
    return work / "world"


@pytest.fixture
def project(seed, tmp_path):
    return shutil.copytree(seed, tmp_path / "world")


def request(**kw):
    return (
        dict(
            version="3",
            workspace=TASK,
            request_id="typed",
            capability_id="world.inspect",
            parameters={},
            context=dict(
                actor="fixture-reviewer",
                expected=-1,
                deadline=time.time() + 60,
                cancel=False,
                project=TASK,
                identity=identity(),
            ),
        )
        | kw
    )


def inspect(project):
    return invoke(project, TASK, "world.inspect")


def reject(code, func, *args, **kwargs):
    with pytest.raises(Failure) as caught:
        func(*args, **kwargs)
    assert caught.value.code == code


def test_catalog():
    catalog = effective()
    assert len(catalog["legacy"]) == 97 and catalog["gaps"] == 61
    for name, entry in catalog["legacy"].items():
        assert not entry["tool"] and entry["canonical"] is None
        reject("UNSUPPORTED_CAPABILITY", resolve, name)
    assert resolve("world.plan_patch").permission == "derive"


def test_units():
    for u in (1.0, 0.01):
        assert convert(2, "velocity", u, 1, 24) == 2 / u
        assert convert(2, "acceleration", u, 1, 24) == 2 / u
        assert convert(2, "mass", u, 1, 24) == 2
        assert convert(2, "inertia", u, 1, 24) == 2 / u**2
        assert convert(math.pi, "angularVelocity", u, 1, 24) == 180
        assert convert(0.5, "time", u, 1, 30) == 15
        result = box([1, 0.5, 0.2], u)
        assert len(set(map(tuple, result["points"]))) == 8
        assert len(result["faceVertexIndices"]) == 24
    reject("BAD_UNIT", box, [1, 2, 3], 0.1)
    for flag in (True, None):
        reject("REVIEW_REQUIRED", refresh_policy, flag)


def test_wire(project):
    for field in identity():
        q = request()
        q["context"]["identity"][field] = "wrong"
        assert dispatch(canonical(q), project)["error"] == (
            "UNSUPPORTED_BACKEND" if field == "provider" else "IDENTITY_MISMATCH"
        )
    for c, error in [
        ({"cancel": True}, "CANCELLED"),
        ({"deadline": 0}, "TIMEOUT"),
        ({"project": "elsewhere"}, "INVALID_INPUT"),
    ]:
        q = request()
        q["context"].update(c)
        assert dispatch(canonical(q), project)["error"] == error
    for q in [
        request(version="99"),
        request(workspace="../escape"),
        request(extra=True),
        request(capability_id="unregistered"),
        request(parameters={"unexpected": 1}),
    ]:
        assert not dispatch(canonical(q), project)["ok"]
    for raw in [b"{}" * LIMIT, b'{"a":1,"a":2}', b"[", b"null", b'{"version":3}']:
        assert not dispatch(raw, project)["ok"]
    assert inspect(project)["revision"] == 0


def replace_json(path, data):
    path.chmod(0o600)
    path.write_bytes(canonical(data))
    path.chmod(0o444)


@pytest.mark.parametrize("mode", ["unknown", "duplicate", "missing", "resolver"])
def test_extension(project, mode):
    path = project / "project-rack.json"
    spec = read(path)
    ext = read(project / "project-container.json")["extensions"][0]
    if mode == "resolver":
        spec["resolver"] = "http"
    if mode == "unknown":
        ext["id"] = "film"
        ext["provides"] = ["film.describe"]
    if mode == "missing":
        ext["requires"] = ["no.dep"]
    spec["extensions"] = [ext, ext] if mode == "duplicate" else [ext]
    replace_json(path, spec)
    current = project / TASK / "current.json"
    replace_json(current, read(current) | {"project": key(spec)})
    if mode in ("resolver", "duplicate"):
        reject("BAD_RESOLVER" if mode == "resolver" else "DUPLICATE_ID", inspect, project)
    else:
        v = inspect(project)
        assert not v["writable"] and v["stage"]["extensions"] == [ext]
        reject("REVIEW_REQUIRED", plan, project, TASK, v, ops(v))


@pytest.mark.parametrize(
    "name", ["entry.usda", "component.usda", "patch", "manifest", "ticket", "symlink", "hardlink"]
)
def test_tamper(project, name):
    v = inspect(project)
    packet = plan(project, TASK, v, ops(v))
    d = project / TASK
    current = d / "current.json"
    pin = digest(current)
    manifest = d / (packet["manifest"] + ".json")
    target = {
        "manifest": manifest,
        "patch": d / read(manifest)["patch"],
        "ticket": project / ("approval-" + packet["approval"] + ".json"),
    }.get(name, d / name)
    if name in ("symlink", "hardlink"):
        target = d / "component.usda"
        other = project / "external"
        target.rename(other)
        if name == "symlink":
            target.symlink_to(other)
        else:
            target.hardlink_to(other)
            (project / "alias").hardlink_to(other)
        reject("BAD_PATH", invoke, project, TASK, "world.publish_patch", 0, **packet)
    else:
        if name in ("manifest", "ticket"):
            replace_json(target, read(target) | {"actor": "altered"})
        else:
            target.chmod(0o600)
            with target.open("a") as stream:
                stream.write("\n# drift\n")
            target.chmod(0o444)
        reject(
            "STALE_APPROVAL" if name == "ticket" else "INTEGRITY",
            invoke,
            project,
            TASK,
            "world.publish_patch",
            0,
            **packet,
        )
    assert digest(current) == pin


def test_scope(project):
    v = inspect(project)
    op = ops(v)[0]
    for change, code in [
        ({"size": [0, 1, 1]}, "INVALID_INPUT"),
        ({"center": [True, 2, 1]}, "INVALID_INPUT"),
        ({"target": "/Foreign"}, "BAD_SCOPE"),
        ({"target": "../bad"}, "BAD_SCOPE"),
        ({"size": [1, "1", 1]}, "INVALID_INPUT"),
        ({"size": [1, 2]}, "INVALID_INPUT"),
        ({"attr": "x"}, "INVALID_INPUT"),
    ]:
        reject(code, invoke, project, TASK, "world.plan_patch", 0, ops=[op | change])
    for bad in (float("nan"), float("inf")):
        q = request(
            capability_id="world.plan_patch", parameters={"ops": [op | {"size": [bad, 1, 1]}]}
        )
        assert dispatch(json.dumps(q).encode(), project)["error"] == "INVALID_INPUT"
    reject("RESOURCE_LIMIT", invoke, project, TASK, "world.plan_patch", 0, ops=[op] * 5)
    reject("DUPLICATE_ID", invoke, project, TASK, "world.plan_patch", 0, ops=[op, op])
    assert inspect(project)["revision"] == 0


def test_concurrency(project):
    v = inspect(project)
    initial = v["stage"]["closure"]
    a, b = [plan(project, TASK, v, ops(v, w)[:1]) for w in (0.7, 0.9)]

    def publish(packet):
        try:
            return invoke(project, TASK, "world.publish_patch", 0, **packet)["revision"]
        except Failure as exc:
            return exc.code

    with ThreadPoolExecutor(2) as pool:
        assert set(pool.map(publish, [a, b])) == {1, "CONFLICT"}
    v = inspect(project)
    assert v["revision"] == 1
    assert rollback(project, TASK, v, 0)["revision"] == 2
    assert inspect(project)["stage"]["closure"] == initial
    assert publish(a) == "CONFLICT"


def test_lock_and_replan(project):
    v = inspect(project)
    a, b = [plan(project, TASK, v, [o]) for o in ops(v)]
    fd = os.open(project / TASK, os.O_DIRECTORY)
    try:
        fcntl.flock(fd, fcntl.LOCK_EX)
        reject("CONFLICT", invoke, project, TASK, "world.publish_patch", 0, **a)
    finally:
        os.close(fd)
    invoke(project, TASK, "world.publish_patch", 0, **a)
    reject("CONFLICT", invoke, project, TASK, "world.publish_patch", 0, **b)
    v = inspect(project)
    b = plan(project, TASK, v, ops(v)[1:])
    assert invoke(project, TASK, "world.publish_patch", 1, **b)["revision"] == 2


def test_approval(project):
    v = inspect(project)
    a = plan(project, TASK, v, ops(v))
    ticket = read(project / ("approval-" + a["approval"] + ".json"))
    args = approve(project, TASK, v, ticket["params"], ticket["review"], ticket["scope"], -1)
    reject("STALE_APPROVAL", invoke, project, TASK, "world.publish_patch", 0, **args)
    reject("REVIEW_REQUIRED", invoke, project, TASK, "world.publish_patch", 0, actor="foreign", **a)
    reject(
        "BAD_PATH", invoke, project, TASK, "world.publish_patch", 0, **(a | {"approval": "0" * 64})
    )
    assert inspect(project)["revision"] == 0


def test_physics(project):
    v = inspect(project)
    known, unknown = ops(v, physical="both")
    for op, value, code in [
        (known, 9, "MASS_OVERRIDE"),
        (unknown, -1, "BAD_MASS"),
        (unknown, None, "REVIEW_REQUIRED"),
    ]:
        edit = op | {"physics": op["physics"] | {"kg": value}}
        reject(code, invoke, project, TASK, "world.plan_patch", 0, ops=[edit])
    edit = unknown | {"physics": unknown["physics"] | {"assumption": "hollow"}}
    reject("INVALID_INPUT", invoke, project, TASK, "world.plan_patch", 0, ops=[edit])
    a = plan(project, TASK, v, [known])
    invoke(project, TASK, "world.publish_patch", 0, **a)
    reject(
        "REVIEW_REQUIRED",
        invoke,
        project,
        TASK,
        "world.plan_patch",
        1,
        ops=[known | {"physics": None}],
    )
    assert inspect(project)["revision"] == 1


@pytest.mark.parametrize("mode,rc,rev", [("before", 91, 0), ("after", 92, 1), ("coverage", 0, 0)])
def test_crash(project, mode, rc, rev):
    packet = plan(project, TASK, inspect(project), ops(inspect(project), physical=True))
    req = request(capability_id="world.publish_patch", parameters=packet)
    req["context"]["expected"] = 0
    h = ROOT / ".lab/h"
    env = dict(
        PATH="/usr/bin:/bin",
        HOME=str(project),
        PXR_WORK_THREAD_LIMIT="4",
        LD_LIBRARY_PATH=f"{h}/sdk/lib:{h}/py/cpython-3.12.16-linux-x86_64-gnu/lib",
    )
    result = subprocess.run(
        [h / "usd-worker/bin/python", "-I", "-B", "-S", HERE / "fault.py", mode],
        env=env,
        input=canonical(req),
        cwd=project,
        timeout=20,
        check=False,
    )
    assert result.returncode == rc
    assert inspect(project)["revision"] == rev
