"""Run build and inspection in separate interpreters using the existing OpenUSD ABI."""
import asyncio
import json
from pathlib import Path

from .invocation import Service
from .sdk_identity import runtime
from .protocol import Failure, artifact, require
from .runtime import ROOT


def check(request):
    require(request["input"] in [{"case": name} for name in ("desk", "repeat", "wide")], "INVALID_INPUT")


async def run(request, directory, emit):
    name = request["input"]["case"]
    action = request["service_id"].split(".")[1]
    output = name + (".usda" if action == "build" else ".validation.json")
    work = directory / (name + "-" + action)
    work.mkdir()
    source = directory / ("solution.py" if action == "build" else name + ".usda")
    require(source.is_file() and not source.is_symlink(), "BAD_ARTIFACT")
    # The generated program sees a fresh working directory and no model credentials in env.
    proc = await asyncio.create_subprocess_exec(
        "/bin/bash", runtime("dcc-worker")["launcher"], "desk", action, source, directory / (name + ".json"),
        cwd=work, env={"PATH": "/usr/bin:/bin", "HOME": str(work), "LANG": "C.UTF-8"},
        stdout=asyncio.subprocess.PIPE, stderr=asyncio.subprocess.PIPE)
    try:
        stdout, stderr = await proc.communicate()
    except asyncio.CancelledError:
        if proc.returncode is None:
            proc.kill()
        await proc.wait()
        raise
    (work / "stdout.log").write_bytes(stdout)
    (work / "stderr.log").write_bytes(stderr)
    info = dict(action=action, case=name, pid=proc.pid, exit_code=proc.returncode)
    if (work / "host.json").exists():
        info.update(json.loads((work / "host.json").read_text()))
    emit("executed", info)
    product = work / ("desk.usda" if action == "build" else "validation.json")
    if product.is_file() and not product.is_symlink() and (not proc.returncode or action == "validate"):
        require(not (directory / output).exists(), "TASK_EXISTS")
        product.rename(directory / output)
    else:
        raise Failure("USD_EXECUTION_FAILED", "See task host logs", **info)
    if proc.returncode:
        raise Failure("USD_VALIDATION_FAILED", "See " + output, **info)
    return dict(output_schema="usd.result.v1", output=info,
                artifacts=[artifact(directory, request["task_id"], output)])


def register_usd(api):
    for service in ("usd.build", "usd.validate"):
        api.register(service, Service("run", "usd.case.v1", "usd.result.v1", check,
                                      handler=run, timeout_ms=30000))
