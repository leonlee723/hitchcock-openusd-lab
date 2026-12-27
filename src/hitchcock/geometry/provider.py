"""Only these typed Python operations can be discovered. No path or executable input."""

import inspect
import hashlib
from dataclasses import fields, is_dataclass
from time import monotonic
from .arrays import np
from ..protocol import require, identifier
from .contract import Context, GeometryResult, VERSION, LIMITS
from .model import MeshData, CurveData, normal_transform, frame
from .topology import analyze
from .shapes import outline, bezier, loft, sweep, padded, revolve, frames
from .edit import chart, deform, field, refine, seam, proxy, uv_metrics
from .kernels import igl, far, trace


def functions():
    return {
        "geometry." + f.__name__.lower() + "@1": f
        for f in (
            MeshData,
            CurveData,
            frame,
            normal_transform,
            analyze,
            outline,
            bezier,
            loft,
            sweep,
            padded,
            revolve,
            frames,
            chart,
            deform,
            field,
            refine,
            seam,
            proxy,
            uv_metrics,
            igl,
            far,
            trace,
        )
    }


def specs():
    from ..world import CapabilitySpec

    return {
        name: CapabilitySpec(
            tuple(inspect.signature(fn).parameters),
            ("value", "digest", "revision"),
            "derive",
            "derive",
            VERSION,
        )
        for name, fn in functions().items()
    }


def fingerprint(value):
    h = hashlib.sha256()

    def visit(x):
        h.update(type(x).__name__.encode())
        if isinstance(x, np.ndarray):
            h.update(str((x.shape, x.dtype)).encode())
            h.update(x.tobytes())
        elif is_dataclass(x):
            for f in fields(x):
                visit(getattr(x, f.name))
        elif isinstance(x, dict):
            for k, v in x.items():
                if k not in ("maps", "cast", "build"):
                    visit(k)
                    visit(v)
        elif isinstance(x, (list, tuple)):
            for v in x:
                visit(v)
        else:
            h.update(repr(x).encode())
        h.update(b"\0")

    for item in value:
        visit(item)
    return h.hexdigest()


def invoke(name: str, context: Context, **kwargs) -> GeometryResult:
    from ..world import resolve

    started = monotonic()
    spec = resolve(name)
    require(
        type(context) == Context
        and context.permission == spec.permission == "derive"
        and name in functions(),
        "BAD_SCOPE",
    )
    require(
        context.frame == "local.Z.RH.m"
        and context.version == VERSION
        and context.seed == 707
        and context.tolerance == 1e-9
        and identifier(context.revision),
        "BAD_CONTEXT",
    )
    require(
        type(context.seconds) in (int, float) and 0 < context.seconds <= LIMITS["seconds"],
        "RESOURCE_LIMIT",
    )

    def checkpoint():
        require(context.cancel is None or not context.cancel.is_set(), "CANCELLED")
        require(monotonic() - started < context.seconds, "DEADLINE_EXCEEDED")

    checkpoint()
    fn = functions()[name]
    if fn == trace:
        require(kwargs.get("revision") == context.revision, "STALE_SOURCE")
    args = inspect.signature(fn).bind(**kwargs)
    args.apply_defaults()
    result = fn(**kwargs)
    if fn == MeshData:
        analyze(result)
        if result.st is not None:
            uv_metrics(result)
    if fn == CurveData:
        result.tangents
    from ..world import identity, key

    ident = key(identity())
    params = fingerprint([args.arguments])
    digest = fingerprint([VERSION, name, ident, context.revision, params, result])
    checkpoint()
    return GeometryResult(
        result, name, context.revision, monotonic() - started, digest, ident, params
    )
