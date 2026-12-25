"""Unit checks and an isolated, real v2 rejection. Native graph tests run separately."""
import json
from pathlib import Path
import shutil
import struct
import sys

import pytest
from src.hitchcock.gateway import dispatch
from src.hitchcock.sdk_identity import SDK, BUILD_ID, ROOT

sys.path.insert(0,str(ROOT/"experiments/compute05"))
try:
    from common import LOCK, check_ref, ref
    from identity import configuration, spec
    from mesh import decode
    from negative import files
    from transfer import fresh_revision
finally:
    sys.path.pop(0)


def test_candidate_flags():
    assert configuration()!=BUILD_ID
    assert spec["commit"]==LOCK["commit"]
    assert "BUILD_EXEC" in spec["on"] and "BUILD_EXEC" in LOCK["off"]
    assert "ENABLE_MATERIALX_SUPPORT" in spec["off"]


def test_artifact_denials(tmp_path):
    files(tmp_path/"case")
    path=tmp_path/"buffer"
    path.write_bytes(b"abcd")
    meta=ref(tmp_path,path.name)
    path.write_bytes(b"dcba")
    with pytest.raises(ValueError,match="mismatch"):
        check_ref(tmp_path,meta,path.name)


@pytest.mark.parametrize("raw", [b"",struct.pack("<ii",-1,4),struct.pack("<ii",9,16),
                                  struct.pack("<ii",9,16)+bytes(9*12+16*4)])
def test_bad_mesh(raw,tmp_path):
    path=tmp_path/"bad"
    path.write_bytes(raw)
    with pytest.raises(ValueError):
        decode(path,2,1,1)


@pytest.mark.parametrize("field",["project","revision","closure","build_id"])
def test_stale(field):
    source=dict(project="demo",revision=0,closure={"base":"old"},sdk=BUILD_ID)
    expected=dict(project="demo",revision=0,closure={"base":"old"},build_id=BUILD_ID)
    fresh_revision(source,expected)
    with pytest.raises(ValueError,match="stale"):
        fresh_revision(source,expected|{field:"other"})


@pytest.mark.skipif(not (SDK/"pxrConfig.cmake").is_file(),reason="requires frozen native USD")
def test_exec_id_is_not_a_project_migration(tmp_path: Path):
    def call(root,action):
        req=dict(workspace="sample",version="2",request_id="probe",
                 capability_id="author."+action,parameters={})
        return dispatch(json.dumps(req).encode(),root)
    old=tmp_path/"original"
    old.mkdir()
    assert call(old,"create")["ok"] and call(old,"read")["ok"]
    src=old/"sample"
    data=(src/"current.json").read_bytes()
    dest=tmp_path/"foreign/sample"
    dest.mkdir(parents=True)
    for layer in src.glob("*.usda"):
        shutil.copy(layer,dest/layer.name)
    with (dest/"current.json").open("x") as f:
        json.dump(json.loads(data)|{"build_id":configuration()},f)
    (dest/"current.json").chmod(0o444)
    before={p.name:p.read_bytes() for p in dest.iterdir()}
    assert call(dest.parent,"read")["error"]=="BAD_PROJECT"
    assert before=={p.name:p.read_bytes() for p in dest.iterdir()}
    assert (src/"current.json").read_bytes()==data
