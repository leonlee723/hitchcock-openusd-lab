"""Snapshot and artifact readers. Legacy evidence is pinned by an external trusted ledger."""

from dataclasses import dataclass, asdict
import json
import math
from pathlib import Path
import struct
from .world import key
from .protocol import require
from .sdk_identity import digest


@dataclass(frozen=True)
class WorldSnapshot:
    project: str
    revision: str
    closure: str
    entities: tuple[str, ...]


@dataclass(frozen=True)
class SimulationRequest:
    snapshot: WorldSnapshot
    solver: str
    device: str
    build: str
    dt: float
    frame: str
    steps: int
    seed: int | None
    budget: int


@dataclass(frozen=True)
class RuntimeState:
    request: SimulationRequest
    run: str
    step: int
    seconds: float
    sha256: str
    shape: tuple[int, ...]
    fields: str
    source: str

    def check(self, trusted):
        require(
            self == trusted
            and type(self.step) is int
            and 0 <= self.step <= self.request.steps
            and self.seconds == self.step * self.request.dt,
            "STALE_SNAPSHOT",
        )

    def bake(self, target: str, center: list, size: list):
        """A proposal only. The caller still needs current scope, review and approval."""
        from .world import vector

        vector(center, False)
        vector(size, True)
        require(target in self.request.snapshot.entities, "BAD_SCOPE")
        return dict(
            source=asdict(self),
            op=dict(target=target, center=center, size=size, physics=None),
            status="REVIEW_REQUIRED",
            publish=False,
        )


@dataclass(frozen=True)
class Signal:
    kind: str
    entity: str
    channel: str
    revision: str
    step: int
    time: float
    expires: float
    frame: str
    units: str
    dtype: str
    shape: tuple
    values: tuple
    profile: str = "synthetic-validation-only"

    def validate(self, state: RuntimeState, now: float):
        require(
            self.profile == "synthetic-validation-only"
            and self.entity in state.request.snapshot.entities
            and self.revision == state.request.snapshot.revision
            and self.step == state.step
            and self.time == state.seconds
            and self.time <= now <= self.expires <= self.time + 1,
            "STALE_SNAPSHOT",
        )
        require(
            (self.kind, self.channel, self.units)
            in (("action", "force", "N"), ("observation", "pose.xyz", "m"))
            and self.frame == state.request.frame
            and self.shape == (3,)
            and self.dtype == "float32"
            and len(self.values) == 3,
            "UNSUPPORTED",
        )
        require(
            all(type(v) in (float, int) and math.isfinite(v) and abs(v) <= 10 for v in self.values),
            "BAD_RANGE",
        )
        return dict(
            id=key(asdict(self)),
            step=state.step,
            status="VALIDATED_ONLY",
            executed=False,
            provenance=state.sha256,
        )


@dataclass(frozen=True)
class Artifact:
    path: str
    sha256: str
    size: int
    shape: tuple
    dtype: str
    origin: str
    unit: str
    semantic: str
    format: str = "raw-le"

    def validate(self, root: Path):
        require(
            self.path == "color.bin"
            and self.shape == (180, 320, 4)
            and self.dtype == "<f4"
            and self.size == 180 * 320 * 4 * 4
            and self.format == "raw-le"
            and self.origin == "lower-left"
            and self.semantic == "linear-beauty"
            and self.unit == "relative",
            "INVALID_ARTIFACT",
        )
        path = root / self.path
        require(
            path.resolve() == path
            and path.is_file()
            and path.stat().st_nlink == 1
            and path.stat().st_size == self.size
            and digest(path) == self.sha256,
            "INTEGRITY",
        )
        require(
            all(math.isfinite(v) for (v,) in struct.iter_unpack("<f", path.read_bytes())),
            "INVALID_ARTIFACT",
        )


@dataclass(frozen=True)
class RenderReceipt:
    snapshot: WorldSnapshot
    job: str
    requested: str
    actual: str
    build: str
    device: str
    actual_device: str
    camera: str
    time: int
    samples: int
    artifact: Artifact
    receipt: str
    feature: str = "beauty"
    profile: str = "linux-sm86-visual-research-v1"
    published: bool = False
    status: str = "ACCEPTED_BUFFER"
    depth: str = "camera-Z metres, foreground mask only, unavailable for measurement"

    def check(self, trusted, out: Path):
        require(
            self.feature == "beauty" and not self.published and self.status == "ACCEPTED_BUFFER",
            "UNSUPPORTED",
        )
        require(
            self.device == self.actual_device == "CPU"
            and self.requested == self.actual == "HdCyclesPlugin",
            "IDENTITY_MISMATCH",
        )
        require(
            self == trusted and self.snapshot.closure and self.snapshot.revision, "STALE_SNAPSHOT"
        )
        self.artifact.validate(out)


def legacy(root: Path, index: dict):
    """Adapter for one reviewed Genesis bake and one CPU diagnostic renderer family."""

    def pin(p):
        row = index[str(p.relative_to(root))]
        require(
            p.resolve() == p
            and p.is_file()
            and p.stat().st_size == row["bytes"]
            and digest(p) == row["sha256"],
            "INTEGRITY",
        )
        return row["sha256"]

    def read(p):
        pin(p)
        return json.loads(p.read_bytes())

    job = root / ".lab/phase06r1.shVCGEgq/second"
    out = job / "runs/CPU_physics_0"
    q = read(out / "request.json")
    r = read(out / "complete.json")
    require(
        r["request"] == pin(out / "request.json")
        and r["rc"] == 0
        and r["status"] == "ACCEPTED_BUFFER"
        and not r["published"]
        and not q["publish"],
        "ORPHAN",
    )
    for path, h in q["closure"].items():
        require(pin(job / path) == h, "INTEGRITY")
    src = job / "scenes0/SOURCE_PRISTINE/gs4"
    s = read(src / "session.json")
    solver = read(src / "verified.json")
    require(
        s["complete"]
        and s["backend"] == "gen"
        and not s["published"]
        and q["receipt"] == pin(src / "verified.json")
        and solver["variant"] == q["variant"]
        and solver["build"] == q["build"]
        and s["revision"] == q["revision"]
        and q["step"] == q["time"] * 10
        and s["dt"] == 1 / 240
        and s["frame"] == "Z-up SI"
        and s["shape"] == [481, 2, 13]
        and s["dtype"] == "<f4",
        "STALE_SNAPSHOT",
    )
    bodies = tuple(v["path"] for v in s["projection"]["objects"] if v["dynamic"])
    require(
        len(set(bodies)) == 2 and s["output"]["sha256"] == pin(src / "states.npy"),
        "INVALID_ARTIFACT",
    )
    snap = WorldSnapshot(q["variant"], q["revision"], key(q["closure"]), bodies)
    sim = SimulationRequest(
        snap, s["backend"], solver["device"], solver["build"], s["dt"], s["frame"], 480, None, 50152
    )
    state = RuntimeState(
        sim,
        s["run_id"],
        q["step"],
        q["step"] * s["dt"],
        s["output"]["sha256"],
        tuple(s["shape"]),
        s["columns"],
        pin(src / "session.json"),
    )
    log = (out / "stdout").read_text().splitlines()
    pin(out / "stdout")
    size, h = r["files"]["color.bin"]
    image = Artifact(
        "color.bin", h, size, (180, 320, 4), "<f4", "lower-left", "relative", "linear-beauty"
    )
    render = RenderReceipt(
        snap,
        r["job"],
        q["renderer"],
        next(v.split()[1] for v in log if v.startswith("renderer ")),
        q["library"],
        q["device"],
        next(v.split()[1] for v in log if v.startswith("device ")),
        q["camera"],
        q["time"],
        q["samples"],
        image,
        pin(out / "complete.json"),
    )
    require(
        q["library"] == pin(job / "install/hydra/hdCycles.so") and h == pin(out / "color.bin"),
        "WRONG_BUILD",
    )
    render.check(render, out)
    return state, render, out


@dataclass(frozen=True)
class ExecutionReceipt:
    owner: str
    provider: str
    device_uuid: str
    budget_mib: int
    deadline: float
    cancel_requested: bool
    status: str
    rc: int
    released: bool
    artifact: Artifact | None

    def validate(self, trace: list[dict]) -> bool:
        require(
            self.released
            and [item["state"] for item in trace] == ["REQUEST", "ACQUIRED", "RELEASED"]
            and all(
                t["owner"] == self.owner
                and t["uuid"] == self.device_uuid
                and t["MiB"] == self.budget_mib
                for t in trace
            ),
            "STALE_LEASE",
        )
        require(
            self.provider and 0 < self.budget_mib <= 8192 and math.isfinite(self.deadline),
            "RESOURCE_LIMIT",
        )
        expected = (
            "CANCELLED"
            if self.cancel_requested
            else (
                "TIMEOUT"
                if trace[-1]["time"] >= self.deadline
                else ("FAILED" if self.rc else "COMPLETE")
            )
        )
        require(self.status == expected, "INVALID_STATE")
        require((self.artifact is not None) == (self.status == "COMPLETE"), "ORPHAN")
        return self.status == "COMPLETE"
