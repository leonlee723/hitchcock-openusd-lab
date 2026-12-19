"""Exercise the assessment bindings on a single unrelated solid."""
from pathlib import Path
from pxr import Usd, UsdGeom


def main() -> None:
    stage = Usd.Stage.Open(str(Path(__file__).with_name("mesh.usda")))
    assert all(stage.HasAuthoredMetadata(k) for k in (
        "upAxis", "metersPerUnit", "framesPerSecond", "timeCodesPerSecond"))
    assert not stage.GetRootLayer().GetExternalReferences()
    prim, = stage.Traverse()
    print(prim.GetPath(), prim.GetTypeName(), prim.GetAuthoredRelationships())
    for attr in prim.GetAuthoredAttributes():
        assert not attr.GetTimeSamples()
        print(attr.GetName(), attr.GetTypeName())
    mesh = UsdGeom.Mesh(prim)
    assert mesh.ComputePurpose() == "default"
    assert mesh.GetOrientationAttr().Get() == "rightHanded"
    assert mesh.GetSubdivisionSchemeAttr().Get() == "none"
    assert not mesh.GetHoleIndicesAttr().Get()
    assert not mesh.GetNormalsAttr().Get()
    assert mesh.GetNormalsInterpolation() == "vertex"
    assert mesh.ComputeLocalToWorldTransform(Usd.TimeCode.Default()).GetDeterminant3() == 1
    points = mesh.GetPointsAttr().Get()
    indices = mesh.GetFaceVertexIndicesAttr().Get()
    counts = mesh.GetFaceVertexCountsAttr().Get()
    ok, reason = UsdGeom.Mesh.ValidateTopology(indices, counts, len(points))
    assert ok, reason
    print("vertex count", len(points), "face count", len(counts))


if __name__ == "__main__":
    main()
