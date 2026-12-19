from pathlib import Path
import pytest
from pxr import Usd

from benchmarks.domain_coding.T01.evaluation.validate import command, same, solid, validate

STORM = Path(__file__).resolve().parents[1]/"experiments/phase00/storm"


@pytest.mark.parametrize("name,expected", [
    ("mesh", ((0.,0.,0.),(1.,1.,1.))),
    ("smoke", ((-0.49,0.,-0.2275),(0.49,0.7,0.2275))),
])
def test_composed_geometry(name: str, expected: tuple) -> None:
    stage = Usd.Stage.Open(str(STORM / (name+".usda")))
    low, high = solid(list(stage.Traverse())[-1]).bounds
    assert low == pytest.approx(expected[0])
    assert high == pytest.approx(expected[1])


@pytest.mark.parametrize("before,after", [
    ("0,3,2,1", "0,3,2,99"), ("0,3,2,1", "1,2,3,0"),
    ('"none"', '"catmullClark"'), ("4,4,4,4,4,4", "4,4,4,4,4,3"),
])
def test_mesh_rejection(tmp_path: Path, before: str, after: str) -> None:
    path = tmp_path/"sample.usda"
    path.write_text((STORM/"mesh.usda").read_text().replace(before, after))
    stage = Usd.Stage.Open(str(path))
    with pytest.raises(ValueError, match="E04"):
        solid(stage.GetDefaultPrim())


def test_unrelated_asset_is_not_a_submission() -> None:
    with pytest.raises(ValueError, match="E12"):
        validate(STORM/"smoke.usda", {})


def test_repeat_tolerance() -> None:
    assert same({"v":[1.]}, {"v":[1.0000001]})
    assert not same({"v":[1.]}, {"v":[1.00001]})
    assert not same({"p":"a"}, {"p":"b"})


def test_checker_diagnostic(tmp_path: Path) -> None:
    malformed = tmp_path/"invalid.usda"
    malformed.write_text('#usda 1.0\ndef Xform "X" {\n float xformOp:rotateXYZ = (1,2,3)\n}\n')
    with pytest.raises(ValueError, match="failed"):
        command(["usdchecker", str(malformed)], tmp_path, "bad")
