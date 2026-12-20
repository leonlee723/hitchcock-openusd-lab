"""Phase 2 test service. No transport or model dependencies."""
import asyncio
from importlib import import_module, metadata, util
import os
from pathlib import Path
import sys

from .protocol import Failure, VERSION, artifact, identifier, require

INPUT = "probe.input.v1"
OUTPUT = "probe.output.v1"


def validate(request: dict) -> None:
    require(type(request.get("protocol_version")) is int and request["protocol_version"] == VERSION,
            "VERSION_MISMATCH")
    require(request.get("method") == "run" and request.get("input_schema") == INPUT
            and identifier(request.get("task_id")) and identifier(request.get("request_id"))
            and type(request.get("timeout_ms")) is int and request["timeout_ms"] > 0, "INVALID_INPUT")
    data = request.get("input")
    require(isinstance(data, dict) and data.keys() <= {"text", "delay_ms", "fail"}
            and isinstance(data.get("text"), str) and len(data["text"]) <= 4096
            and not any(0xD800 <= ord(c) <= 0xDFFF for c in data["text"])
            and type(data.get("delay_ms", 0)) is int and 0 <= data.get("delay_ms", 0) <= 60000
            and type(data.get("fail", False)) is bool, "INVALID_INPUT")


async def run(request: dict, directory: Path, emit, environment: str = "local") -> dict:
    validate(request)
    data = request["input"]
    emit("started", {"pid": os.getpid()})
    await asyncio.sleep(data.get("delay_ms", 0) / 1000)
    if data.get("fail"):
        raise Failure("EXECUTION_FAILED", "Requested probe failure")
    output = dict(pid=os.getpid(), python=sys.executable, text=data["text"])
    packages = {"core": ("watchdog", "binaryornot"), "openhands": ("binaryornot", "watchdog")}
    if environment in packages:
        name, absent = packages[environment]
        module = import_module(name)
        require(util.find_spec(absent) is None, "ENVIRONMENT_ERROR")
        output.update(package=name, version=metadata.version(name), source=module.__file__, absent=absent)
    if environment == "core":
        from watchdog.utils.dirsnapshot import DirectorySnapshot
        before = DirectorySnapshot(str(directory), recursive=False)
    emit("progress", {"step": "write"})
    name = request["request_id"] + ".txt"
    with (directory / name).open("xb") as stream:
        stream.write(data["text"].encode())
    if environment == "core":
        changes = DirectorySnapshot(str(directory), recursive=False) - before
        output["created"] = str(directory / name) in changes.files_created
    elif environment == "openhands":
        from binaryornot.check import is_binary
        output["binary"] = is_binary(directory / name, check_extensions=False)
    ref = artifact(directory, request["task_id"], name)
    return dict(output_schema=OUTPUT, output=output, artifacts=[ref])
