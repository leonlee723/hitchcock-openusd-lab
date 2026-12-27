"""Extension of the World catalog for local typed calls, never a wire dispatcher."""

from dataclasses import dataclass
from threading import Event

VERSION = "0.7.0"
LIMITS = dict(vertices=65536, triangles=100000, rays=10000, level=2, seconds=30, bytes=67108864)


@dataclass(frozen=True)
class Context:
    revision: str
    permission: str = "derive"
    frame: str = "local.Z.RH.m"
    version: str = VERSION
    seconds: float = 30
    cancel: Event | None = None
    seed: int = 707
    tolerance: float = 1e-9


@dataclass(frozen=True)
class GeometryResult:
    value: object
    method: str
    revision: str
    elapsed: float
    digest: str
    identity: str
    parameters: str
    provider: str = "ordinary.cpu"
    version: str = VERSION
    status: str = "unpublished"
    warnings: tuple = ("General self-intersection not certified",)
