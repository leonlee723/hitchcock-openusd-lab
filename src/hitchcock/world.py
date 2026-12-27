"""World v3 contracts. Pure Python client and ordinary provider, no pxr dependency."""

from dataclasses import asdict, dataclass
import hashlib
import json
import math
from pathlib import Path
import re
import subprocess
import time
from uuid import uuid4

from .protocol import Failure, identifier, require, unique
from .sdk_identity import ROOT, SDK, BUILD_ID, LOCK, digest, runtime


def canonical(data) -> bytes:
    return json.dumps(data, sort_keys=True, allow_nan=False, separators=(",", ":")).encode()


def key(data) -> str:
    return hashlib.sha256(canonical(data)).hexdigest()


@dataclass(frozen=True)
class CapabilitySpec:
    inputs: tuple[str, ...]
    outputs: tuple[str, ...]
    effect: str
    permission: str
    version: str = "0.6.0"
    provider: str = "ordinary.cpu"
    lifecycle: str = "LIMITED"
    tool: bool = False


SPECS = {
    "world.inspect": CapabilitySpec((), ("stage", "revision", "identity"), "read", "inspect"),
    "world.plan_patch": CapabilitySpec(("ops",), ("manifest", "review"), "derive", "derive"),
    "world.review_patch": CapabilitySpec(("manifest",), ("review", "changes"), "read", "review"),
    "world.publish_patch": CapabilitySpec(
        ("manifest", "approval"), ("revision", "stage"), "stage-write", "publish"
    ),
    "world.rollback_revision": CapabilitySpec(
        ("restore", "reason", "approval"), ("revision", "stage"), "stage-write", "rollback"
    ),
}
MANAGED = {
    "create_profile_mesh@1": ["size", "center", "radius"],
    "deform_mesh@1": ["delta", "source"],
    "create_box@1": ["size", "center"],
    "translate@1": ["center"],
    "visibility@1": ["value"],
}
SCHEMA = {
    "protocol": "3",
    "specs": {k: asdict(v) for k, v in SPECS.items()},
    "op": {
        "target": "absolute prim",
        "size": "local float3 m",
        "center": "parent float3 m",
        "physics": "null | homogeneous box SI",
    },
    "limits": {"ops": 4, "layers": 40, "bytes": 65536},
}


def effective(managed: bool = False, *, geometry: bool = False) -> dict:
    path = ROOT / "docs/sdk/CAPABILITY_REGISTRY.yaml"
    old = json.loads(path.read_bytes(), object_pairs_hook=unique)
    require(old["schema_version"] == 1, "VERSION_MISMATCH")
    legacy = {}
    for row in old["capabilities"]:
        name = row["capability_id"]
        require(identifier(name) and name not in legacy and name not in SPECS, "DUPLICATE_ID")
        for ref in row["openusd"]["references"]:
            require(name in old["gap_index"][str(ref)]["ids"], "BAD_REGISTRY")
        legacy[name] = dict(
            old=name,
            backend=row["backend"],
            version=row["interface_version"],
            status=row["verification"],
            evidence=row["tests"],
            source=row["source"],
            usd=row["usd_verification"],
            references=row["openusd"]["references"],
            provider=None,
            canonical=None,
            aliases=[],
            compatibility="catalog v1 only",
            tool=False,
            reason="No equivalent USD implementation validated",
            migration=row["migration"],
        )
    for i, topic in old["gap_index"].items():
        require(
            set(topic["ids"]) == {k for k, v in legacy.items() if int(i) in v["references"]},
            "BAD_REGISTRY",
        )
    schema = SCHEMA
    if managed:
        schema = dict(
            SCHEMA,
            managed=dict(
                profile="managed-lab@1",
                operation=MANAGED,
                permission="review+publish",
                lifecycle="LIMITED",
                tool=False,
            ),
        )
    if geometry:
        from .geometry.provider import specs, LIMITS

        schema = dict(
            schema, geometry={k: asdict(v) for k, v in specs().items()}, geometryLimits=LIMITS
        )
    return dict(legacy=legacy, gaps=len(old["gap_index"]), registry=digest(path), schema=schema)


def resolve(name: str) -> CapabilitySpec:
    if isinstance(name, str) and name.startswith("geometry."):
        from .geometry.provider import specs

        registry = specs()
        require(name in registry, "UNSUPPORTED_CAPABILITY")
        return registry[name]
    require(isinstance(name, str) and name in SPECS, "UNSUPPORTED_CAPABILITY")
    return SPECS[name]


def refresh_policy(dirty: bool | None) -> str:
    require(dirty is False, "REVIEW_REQUIRED")
    return "NEW_PROCESS_ONLY"


def managed_store(store: Path) -> Path:
    """Accept the original lab or an explicitly enrolled isolated synthetic store."""
    lab = ROOT / ".lab"
    require(store.resolve() == store and store.name == "world-lab", "BAD_PATH")
    if store.parent != lab:
        require(
            store.parent.parent == lab and re.fullmatch(r"[A-Za-z0-9._-]{1,80}", store.parent.name),
            "BAD_SCOPE",
        )
        grant = store / "enrollment.json"
        require(
            grant.is_file()
            and grant.resolve() == grant
            and grant.stat().st_nlink == 1
            and not grant.stat().st_mode & 0o222
            and grant.stat().st_size < 4096
            and json.loads(grant.read_bytes())
            == dict(
                profile="synthetic-ui@1", store=str(store), sdk=BUILD_ID, identity=key(identity())
            ),
            "BAD_SCOPE",
        )
    return store


def restore_scope(spec: dict, row: dict) -> list[str]:
    # A rollback switches the entire validated revision, including added children.
    return (
        [spec["allowed"], row["root"]]
        if spec.get("profile") == "managed-lab@1"
        else spec["targets"]
    )


def identity() -> dict:
    sources = [
        "world.py",
        "dcc/managed.py",
        "dcc/profile.py",
        "managed_client.py",
        "world_state.py",
        "gateway.py",
        "protocol.py",
        "sdk_identity.py",
        "dcc/world_store.py",
        "dcc/world_usd.py",
        "dcc/authoring.py",
    ]
    files = [ROOT / "src/hitchcock" / n for n in sources]
    geometry = ROOT / "src/hitchcock/geometry"
    files.extend(sorted(geometry.glob("*.py")))
    files.extend(sorted((geometry / "native").glob("*")))
    files.extend(ROOT / name for name in (
        "runtimes/runtime_manifest.yaml", "runtimes/geometry-native.lock.json",
        "runtimes/native-deps.lock.yaml", "scripts/geometry/prepare.sh",
        "scripts/geometry/probe.sh", "scripts/geometry/job.py",
    ))
    source = subprocess.check_output(
        ["git", "-C", ROOT, "log", "-1", "--format=%H", "--", *files], text=True
    ).strip()
    rt = runtime("dcc-worker")
    return dict(
        protocol="3",
        provider="ordinary.cpu",
        device="cpu",
        sdk=BUILD_ID,
        manifest=digest(SDK / "usd-sdk-manifest.json"),
        runtime=rt["id"],
        executable=digest(Path(rt["executable"])),
        abi=LOCK["soabi"],
        launcher=digest(Path(rt["launcher"])),
        schema=key(effective(True)["schema"]),
        registry=key(effective(True)),
        code=key([digest(f) for f in files]),
        source=source,
    )


@dataclass(frozen=True)
class InvocationContext:
    project: str
    expected: int
    actor: str
    deadline: float
    cancel: bool
    identity: dict


def check_time(c: dict) -> None:
    require(c["cancel"] is False, "CANCELLED")
    require(type(c["deadline"]) in (float, int) and math.isfinite(c["deadline"]), "INVALID_INPUT")
    require(time.time() < c["deadline"] <= time.time() + 120, "TIMEOUT")


def validate(req: dict) -> None:
    require(
        set(req)
        == {"version", "workspace", "request_id", "capability_id", "parameters", "context"},
        "INVALID_INPUT",
    )
    require(req["version"] == "3", "VERSION_MISMATCH")
    require(
        identifier(req["workspace"])
        and req["workspace"] != "publish"
        and identifier(req["request_id"]),
        "BAD_PATH",
    )
    name = req["capability_id"]
    require(type(name) == str and name in SPECS, "UNSUPPORTED_CAPABILITY")
    spec = resolve(name)
    c, p = req["context"], req["parameters"]
    require(
        type(c) is dict
        and set(c) == set(InvocationContext.__annotations__)
        and c["project"] == req["workspace"]
        and identifier(c["actor"])
        and type(c["expected"]) is int
        and -1 <= c["expected"] < 1000,
        "INVALID_INPUT",
    )
    require(type(p) is dict and set(p) == set(spec.inputs), "INVALID_INPUT")
    for k in ("manifest", "approval"):
        if k in p:
            require(isinstance(p[k], str) and re.fullmatch("[a-f0-9]{64}", p[k]), "INVALID_INPUT")
    if "restore" in p:
        require(
            type(p["restore"]) is int
            and 0 <= p["restore"] < c["expected"]
            and identifier(p["reason"]),
            "INVALID_INPUT",
        )
    if "ops" in p:
        require(type(p["ops"]) is list and 0 < len(p["ops"]) <= 4, "RESOURCE_LIMIT")
        for op in p["ops"]:
            if isinstance(op, dict) and "kind" in op:
                kind = op["kind"]
                require(
                    len(p["ops"]) == 1 and type(kind) is str and kind in MANAGED,
                    "UNSUPPORTED_CAPABILITY",
                )
                require(
                    set(op) == {"kind", "target", *MANAGED[kind]}
                    and isinstance(op["target"], str)
                    and len(op["target"]) <= 200,
                    "INVALID_INPUT",
                )
                if kind == "deform_mesh@1":
                    require(
                        type(op["source"]) == str
                        and re.fullmatch("[0-9a-f]{64}", op["source"])
                        and type(op["delta"]) in (int, float)
                        and 1e-5 <= abs(op["delta"]) <= 0.25,
                        "INVALID_INPUT",
                    )
                if kind == "create_profile_mesh@1":
                    require(
                        type(op["radius"]) in (int, float) and 0.005 <= op["radius"] <= 1.5,
                        "INVALID_INPUT",
                    )
                if "value" in op:
                    require(op["value"] in ("inherited", "invisible"), "INVALID_INPUT")
                for field in ("size", "center"):
                    if field in op:
                        vector(op[field], field == "size")
                continue
            require(
                type(op) is dict and set(op) == set(SCHEMA["op"]) and isinstance(op["target"], str),
                "INVALID_INPUT",
            )
            vector(op["size"], True)
            vector(op["center"], False)
    check_time(c)
    require(
        isinstance(c["identity"], dict) and c["identity"].get("provider") == "ordinary.cpu",
        "UNSUPPORTED_BACKEND",
    )
    require(c["identity"] == identity(), "IDENTITY_MISMATCH")
    canonical(req)


def invoke(
    root: Path, project: str, name: str, expected=-1, actor="fixture-reviewer", **params
) -> dict:
    from .gateway import dispatch

    c = InvocationContext(project, expected, actor, time.time() + 30, False, identity())
    req = dict(
        workspace=project,
        capability_id=name,
        request_id=uuid4().hex,
        version="3",
        parameters=params,
        context=asdict(c),
    )
    answer = dispatch(canonical(req), root)
    if not answer["ok"]:
        raise Failure(answer["error"], name + " " + answer["error"])
    output = answer["output"]
    require(
        type(output) is dict
        and output.get("identity") == c.identity
        and set(resolve(name).outputs) <= set(output),
        "IDENTITY_MISMATCH",
    )
    return output


def vector(v, positive):
    require(
        type(v) is list
        and len(v) == 3
        and all(
            type(n) in (float, int)
            and abs(n) <= 100
            and math.isfinite(n)
            and (not positive or n >= 0.001)
            for n in v
        ),
        "INVALID_INPUT",
    )


def box(size: list, unit: float) -> dict:
    """Full side lengths in metres, local box centred at the origin."""
    vector(size, True)
    require(unit in (1.0, 0.01), "BAD_UNIT")
    h = [v / (2 * unit) for v in size]
    points = [
        [x * h[0], y * h[1], z * h[2]]
        for z in (-1, 1)
        for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1))
    ]
    return dict(
        points=points,
        faceVertexCounts=[4] * 6,
        extent=[[-a for a in h], h],
        faceVertexIndices=[3, 2, 1, 0, 4, 5, 6, 7, 0, 1, 5, 4, 1, 2, 6, 5, 2, 3, 7, 6, 3, 0, 4, 7],
    )


def convert(value: float, kind: str, mpu: float, kg: float, rate: float) -> float:
    """SI to authored units. USD angular velocity is degrees/s."""
    require(
        all(type(v) in (int, float) and math.isfinite(v) for v in [value, mpu, kg, rate])
        and min(mpu, kg, rate) > 0,
        "BAD_UNIT",
    )
    scale = dict(
        length=1 / mpu,
        mass=1 / kg,
        inertia=1 / (kg * mpu**2),
        velocity=1 / mpu,
        acceleration=1 / mpu,
        angularVelocity=180 / math.pi,
        time=rate,
    )
    require(kind in scale, "BAD_UNIT")
    return value * scale[kind]
