"""Linux SDK rejection cases and two-object workload, no model requests."""
import json
import subprocess
import pytest
from src.hitchcock.gateway import dispatch
from src.hitchcock.sdk_identity import BUILD_ID, LOCK, ROOT, SDK

pytestmark = pytest.mark.skipif(not (SDK / "usd-sdk-manifest.json").is_file(),
                                reason="unified SDK must be installed")


def test_wrong_cmake_sdk(tmp_path):
    result = subprocess.run([ROOT/".venv/bin/cmake", "-S", ROOT/"scripts/unified/probe",
                             "-B", tmp_path/"build", "-DSDK="+str(tmp_path),
                             "-DEXPECTED_ID="+BUILD_ID], capture_output=True)
    assert result.returncode and b"Expected explicit SDK" in result.stderr


@pytest.mark.parametrize("fault", ["id", "version", "abi", "plugin"])
def test_fail_closed(tmp_path, fault):
    # Use the actual interpreter and installed binary inputs. Only the temporary manifest changes.
    program = """
import json,sys,shutil
from pathlib import Path
sys.path.insert(0,sys.argv[1])
from hitchcock.sdk_identity import validate,SDK,BUILD_ID
target=Path(sys.argv[2])
manifest=json.loads((SDK/'usd-sdk-manifest.json').read_text())
fault=sys.argv[3]
if fault=='version': manifest['configuration']['api']=[0,24,5]
if fault=='plugin':
    for key in manifest["essential"]:
        if key == "plugin/usd/hdStorm/resources/plugInfo.json":
            continue
        path=target/key
        path.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(SDK/key, path)
(target/'usd-sdk-manifest.json').write_text(json.dumps(manifest))
validate(target, 'wrong' if fault=='id' else BUILD_ID)
"""
    target = tmp_path
    python = ROOT/("/usr/bin/python3.10" if fault == "abi" else ".lab/h/usd-worker/bin/python")
    result = subprocess.run([python, "-I", "-c", program,
                                 ROOT/"src", target, fault], capture_output=True)
    message = dict(id=b"wrong build ID", version=b"version/configuration", abi=b"wrong Python ABI",
                   plugin=b"missing or foreign plugin/usd/hdStorm")[fault]
    assert result.returncode and message in result.stderr


def test_two_prim_writer(tmp_path):
    def run(key, params, **kwargs):
        return dispatch(json.dumps(dict(request_id="t", version="1", workspace="pair",
                                       capability_id=key, parameters=params, **kwargs)).encode(), tmp_path)
    created = run("scene.create_fixture", {"profile":"unified"}, expected_revision="new")
    assert created["ok"] and created["output"]["build_id"] == BUILD_ID
    assert created["output"]["usd"] == LOCK["api"]
    task = tmp_path/"pair"
    before = {p.name:p.read_bytes() for p in task.iterdir()}
    edit = dict(prim="/World/Props/Marker", translation=[1.5,.65,0])
    for params, rev, error in [(edit,"f"*64,"REVISION_CONFLICT"),
                               (edit|{"prim":"/World/Fake"},"a"*64,"BAD_PRIM"),
                               (edit|{"translation":[0,0,100]},"a"*64,"INVALID_INPUT")]:
        assert run("scene.apply_operations", params, expected_revision=rev)["error"] == error
        assert {p.name:p.read_bytes() for p in task.iterdir()} == before
    changed = run("scene.apply_operations", edit, expected_revision=created["output"]["revision"])
    assert changed["ok"] and changed["output"]["marker"] == edit["translation"]
    assert changed["output"]["translation"] == [0,0,0]
    assert (task/"fixture.usda").read_bytes() == before["fixture.usda"]
