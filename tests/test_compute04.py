"""Phase 0.4 isolation and provenance. No dependency on the sibling repo for CI."""
import json
from pathlib import Path
import shutil
import pytest

from experiments.compute04 import audit, identity
from src.hitchcock.gateway import dispatch
from src.hitchcock.sdk_identity import BUILD_ID, SDK, LOCK


def test_historical_join():
    reg = json.loads(audit.REG.read_bytes())
    index = json.loads(audit.OUT.read_bytes())
    assert index["registry_sha256"] == audit.digest(audit.REG)
    groups = audit.invert(audit.GROUPS)
    rows = index["evidence"]
    assert rows.keys() == groups.keys() == {c["capability_id"] for c in reg["capabilities"]}
    assert len(rows) == len(reg["capabilities"])
    for c in reg["capabilities"]:
        key = c["capability_id"]
        row = rows[key]
        assert not c["open_for_agent"] and row["equivalence"] == "NOT_RUN"
        assert row["decision"] == groups[key]
        assert row["gaps"] == c["openusd"]["references"]
        if c["source"]:
            assert c["source"] in index["source_files"]
            assert len(row["test_lines"]) == len(c["tests"])


def test_separate_identity():
    spec = identity.configuration()
    assert spec["commit"] == LOCK["commit"] and spec["patches"] == LOCK["patches"]
    assert spec["prefix"] != LOCK["prefix"] and identity.identity(spec) != BUILD_ID
    assert set(spec["on"]) - set(LOCK["on"]) == {"ENABLE_MATERIALX_SUPPORT"}
    assert "BUILD_EXEC" in spec["off"] and "ENABLE_MATERIALX_SUPPORT" in LOCK["off"]


@pytest.mark.skipif(not (SDK/"pxrConfig.cmake").exists(), reason="requires original SDK")
def test_foreign_build_refused(tmp_path: Path):
    def call(root, action):
        req = dict(workspace="sample", request_id="test", version="2",
                   capability_id="author."+action, parameters={})
        return dispatch(json.dumps(req).encode(),root)

    original, foreign = tmp_path/"control", tmp_path/"foreign"
    original.mkdir()
    assert call(original,"create")["ok"] and call(original,"read")["ok"]
    project = original/"sample"
    index = (project/"current.json").read_bytes()
    dest = foreign/"sample"
    dest.mkdir(parents=True)
    for path in project.glob("*.usda"):
        shutil.copy(path,dest/path.name)
    # First and only write of the synthetic negative fixture.
    data = json.loads(index) | {"build_id":identity.identity(identity.configuration())}
    with (dest/"current.json").open("x") as dst:
        json.dump(data,dst)
    (dest/"current.json").chmod(0o444)
    before = {p.name:p.read_bytes() for p in dest.iterdir()}
    assert call(foreign,"read")["error"] == "BAD_PROJECT"
    assert {p.name:p.read_bytes() for p in dest.iterdir()} == before
    assert (project/"current.json").read_bytes() == index
