"""Model-free application API for named workspaces under a trusted root."""
import json
import math
from pathlib import Path
import re
import subprocess
import sys
from time import monotonic

from .sdk_identity import runtime
from .protocol import Failure, LIMIT, encode, identifier, require, unique
ROOT = Path(__file__).resolve().parents[2]

TOOLS = {"runtime.check": {"runtime"}, "scene.create_fixture": set(),
         "scene.inspect": set(), "scene.apply_operations": {"prim", "translation"},
         "capability.describe": {"id"}, "capability.list": set()}
FILTERS = {"domain", "backend", "verification", "readiness"}


def catalog(action: str, params: dict) -> dict:
    rows = json.loads((ROOT / "docs/sdk/CAPABILITY_REGISTRY.yaml").read_text())["capabilities"]
    if action == "capability.describe":
        for row in rows:
            if row["capability_id"] == params["id"]:
                return row
        raise Failure("UNKNOWN_ID", "Unknown capability")
    require(params.keys() <= FILTERS and all(isinstance(v, str) for v in params.values()),
            "INVALID_INPUT")
    return {"ids": [row["capability_id"] for row in rows
                    if all(row.get(k) == v for k, v in params.items())]}


def validate(request: dict) -> None:
    if request.get("version") == "3":
        from .world import validate as validate_world
        return validate_world(request)
    if request.get("version") == "2":
        from .dcc.contract import validate_managed
        return validate_managed(request)
    key = request.get("capability_id")
    require(isinstance(key, str) and key in TOOLS, "UNKNOWN_TOOL")
    fields = {"capability_id", "request_id", "version", "workspace", "parameters"}
    if key in ("scene.create_fixture", "scene.apply_operations"):
        fields.add("expected_revision")
    require(set(request) == fields and identifier(request["request_id"]), "INVALID_INPUT")
    require(request["version"] == "1", "VERSION_MISMATCH")
    require(identifier(request["workspace"]) and request["workspace"] != "publish", "BAD_PATH")
    params = request["parameters"]
    require(isinstance(params, dict) and (key == "capability.list" or params.keys() == TOOLS[key]
            or (key == "scene.create_fixture" and params == {"profile": "unified"})),
            "INVALID_INPUT")
    if key == "capability.describe":
        require(identifier(params["id"]), "INVALID_INPUT")
    if key == "runtime.check":
        require(params["runtime"] == "dcc-worker", "RUNTIME_UNAVAILABLE")
    if key == "scene.create_fixture":
        require(request["expected_revision"] == "new", "REVISION_CONFLICT")
    if key == "scene.apply_operations":
        require(isinstance(request["expected_revision"], str)
                and re.fullmatch("[0-9a-f]{64}", request["expected_revision"]), "INVALID_INPUT")
        require(params["prim"] in ("/World/Props/Tile", "/World/Props/Marker"), "BAD_PRIM")
        xyz = params["translation"]
        check_translation(xyz)


def check_translation(xyz: list) -> None:
    require(isinstance(xyz, list) and len(xyz) == 3 and
            all(type(x) in (float, int) and abs(x) <= 10 and math.isfinite(x)
                for x in xyz), "INVALID_INPUT")


def worker(root: Path, request: dict) -> dict:
    frame = encode(dict(id=request["request_id"], method="invoke", params=request))
    require(not root.is_symlink(), "BAD_PATH")
    if request["capability_id"] in ("scene.create_fixture", "author.create"):
        root.mkdir(parents=True, exist_ok=True)
    elif request["capability_id"] == "runtime.check":
        root = ROOT
    else:
        require(root.is_dir(), "BAD_PATH")
    proc = subprocess.run(["/bin/bash", runtime("dcc-worker")["launcher"],
                           "author" if request["version"] in ("2", "3") else "smoke"], cwd=root, input=frame,
                          env={"PATH": "/usr/bin:/bin", "LANG": "C.UTF-8", "HOME": str(root)},
                          stdout=subprocess.PIPE, timeout=15)
    require(proc.returncode == 0 and len(proc.stdout) <= LIMIT, "WORKER_ERROR")
    reply = json.loads(proc.stdout, object_pairs_hook=unique)
    require(reply["id"] == request["request_id"] and reply["jsonrpc"] == "2.0")
    if "error" in reply:
        error = reply["error"]
        raise Failure(error["data"]["code"], error["message"], **error["data"].get("details", {}))
    return reply["result"]


def dispatch(raw: bytes, root: Path) -> dict:
    start = monotonic()
    result = dict(ok=False, artifacts=[], diagnostics=[], error=None, status="failed",
                  request_id=None, capability_id=None, version="1", workspace=None)
    try:
        require(len(raw) <= LIMIT, "TOO_LARGE")
        request = json.loads(raw, object_pairs_hook=unique)
        require(isinstance(request, dict), "INVALID_INPUT")
        for k in ("request_id", "capability_id", "workspace"):
            if identifier(request.get(k)):
                result[k] = request[k]
        if request.get("version") in ("2", "3"):
            result["version"] = request["version"]
        validate(request)
        key = request["capability_id"]
        if key.startswith("capability."):
            result.update(output=catalog(key, request["parameters"]))
        else:
            result.update(worker(root, request))
        result.update(ok=True, status="completed")
    except Failure as exc:
        result["error"] = exc.code
        if exc.details:
            result["details"] = exc.details
    except (ValueError, RecursionError):
        result["error"] = "INVALID_INPUT"
    except subprocess.TimeoutExpired:
        result["error"] = "TIMEOUT"
    except OSError:
        result["error"] = "WORKER_ERROR"
    if result["error"]:
        result["diagnostics"].append(result["error"])
    result["metrics"] = {"elapsed_ms": round((monotonic() - start) * 1000, 2)}
    return result
