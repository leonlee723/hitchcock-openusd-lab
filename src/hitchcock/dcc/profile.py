"""One static profile family. Only the planner supplies an anonymous edit target."""

import json
from pathlib import Path
import sys
from pxr import UsdGeom as G
from ..protocol import require
from ..world import canonical
from .world_usd import source

# The isolated worker starts with -I -S. Use the already provisioned CPU runtime.
from ..geometry.runtime import RUNTIME as runtime, package_hash, NUMPY_SHA256

require(package_hash() == NUMPY_SHA256, "IDENTITY_MISMATCH")
if str(runtime) not in sys.path:
    sys.path.append(str(runtime))
import numpy as np

require(
    np.__version__ == "1.26.4" and Path(np.__file__).resolve().is_relative_to(runtime),
    "IDENTITY_MISMATCH",
)
from ..geometry.usd import units, verify_mesh, write_mesh
from ..geometry.shapes import loft, outline
from ..geometry.edit import deform, chart


def generate(recipe):
    w, d, h = recipe["size"]
    r = recipe["radius"]
    shift = recipe["lift"]
    require(
        0.05 <= min(w, d, h) <= max(w, d, h) <= 3
        and 0.005 <= r < min(w, d) / 2 - 0.001
        and abs(shift) <= min(0.25, 0.6 * h),
        "INVALID_INPUT",
    )
    shape = loft(outline(w, d, r), [[0, 0, -h / 2, 1], [0, 0, h / 2, 1]])
    shape = chart(shape, "profile", 80)
    return deform(shape, (shape.points[:, 2] > 0).astype(float), [0, 0, 1], shift)


def recipe_of(m):
    p = m.GetPrim()
    require(
        p
        and p.IsA(G.Mesh)
        and not p.IsInstance()
        and not p.IsInstanceProxy()
        and not p.GetChildren()
        and not p.GetAppliedSchemas()
        and not p.GetVariantSets().GetNames()
        and not p.HasAuthoredReferences()
        and not p.HasAuthoredPayloads()
        and not p.GetInherits().GetAllDirectInherits(),
        "BAD_SCOPE",
    )
    expected = {
        "points",
        "extent",
        "faceVertexCounts",
        "faceVertexIndices",
        "orientation",
        "subdivisionScheme",
        "normals",
        "primvars:displayColor",
        "primvars:st",
        "primvars:st:indices",
    }
    require({a.GetName() for a in p.GetAuthoredProperties()} == expected, "UNSUPPORTED_ATTRIBUTES")
    text = p.GetCustomDataByKey("hitchcock:profile")
    require(type(text) == str and len(text) < 512, "BAD_SCOPE")
    recipe = json.loads(text)
    require(set(recipe) == {"size", "radius", "lift"}, "BAD_SCOPE")
    return recipe


def apply(stage, dest, op):
    path = op["target"] + "/Visual"
    axis, unit = units(stage)
    edit = op["kind"] == "deform_mesh@1"
    origin = []
    old = None
    if edit:
        p = stage.GetPrimAtPath(op["target"])
        require(
            not p.GetAppliedSchemas()
            and len(p.GetChildren()) == 1
            and set(p.GetVariantSets().GetNames()) == {"displayState"}
            and {a.GetName() for a in p.GetAuthoredProperties()}
            == {"visibility", "xformOp:translate", "xformOpOrder"},
            "BAD_SCOPE",
        )
        prev = G.Mesh.Get(stage, path)
        recipe = recipe_of(prev)
        before = generate(recipe)
        old = before.digest
        require(op["source"] == old, "STALE_SOURCE")
        verify_mesh(prev, before, axis, unit)
        origin = source(prev.GetPointsAttr())
        recipe["lift"] += op["delta"]
        m = G.Mesh(dest.OverridePrim(path))
    else:
        recipe = dict(size=op["size"], radius=op["radius"], lift=0.0)
        m = G.Mesh.Define(dest, path)
        m.CreateDisplayColorAttr([(0.12, 0.48, 0.87)])
    shape = generate(recipe)
    write_mesh(m, shape, axis, unit, edit=edit)
    m.GetPrim().SetCustomDataByKey("hitchcock:profile", canonical(recipe).decode())
    return (
        old,
        dict(
            params=op,
            output=shape.digest,
            axis=axis,
            local="Z RH m",
            change="points[80:160], extent, uniform normals, profile digest"
            if edit
            else "Xform/Visual 160 points, 82 faces, split st",
            risk="static synthetic only, no physical update",
            maxLift=min(0.25, 0.6 * recipe["size"][2]),
        ),
        origin,
    )


def verify(stage, m, patch, evidence):
    recipe = recipe_of(m)
    shape = generate(recipe)
    require(shape.digest == evidence["output"], "INTEGRITY")
    verify_mesh(m, shape, *units(stage))
    for a in [m.GetPointsAttr(), m.GetNormalsAttr(), m.GetExtentAttr()]:
        require(Path(a.GetPropertyStack()[0].layer.realPath).name == patch.name, "WRONG_TARGET")
