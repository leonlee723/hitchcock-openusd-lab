"""Small JSON-RPC 2.0 profile for local, single-flight workers."""
import asyncio
import hashlib
import json
from pathlib import Path
import re

LIMIT = 65536
VERSION = 1


class Failure(Exception):
    def __init__(self, code: str, message: str, **details):
        super().__init__(message)
        self.code = code
        self.details = details
        self.request_id = None

    def data(self) -> dict:
        return dict(code=self.code, retryable=False, details=self.details)


def require(ok: bool, code: str = "PROTOCOL_ERROR") -> None:
    if not ok:
        raise Failure(code, "Invalid " + code.lower().replace("_", " "))


def identifier(value: str) -> bool:
    return isinstance(value, str) and bool(re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_.-]{0,79}", value))


def encode(message: dict) -> bytes:
    try:
        raw = json.dumps({"jsonrpc": "2.0", **message}, ensure_ascii=False,
                         allow_nan=False, separators=(",", ":")).encode() + b"\n"
    except (TypeError, ValueError, RecursionError) as exc:
        raise Failure("PROTOCOL_ERROR", "Invalid JSON value") from exc
    require(len(raw) <= LIMIT)
    return raw


def unique(pairs: list) -> dict:
    values = dict(pairs)
    require(len(values) == len(pairs))
    return values


async def read(reader: asyncio.StreamReader) -> dict:
    try:
        raw = await reader.readline()
        if not raw:
            raise Failure("WORKER_EXIT", "Protocol stream closed")
        require(raw.endswith(b"\n") and len(raw) <= LIMIT)
        obj = json.loads(raw.decode("utf-8"), object_pairs_hook=unique)
        require(isinstance(obj, dict) and obj.pop("jsonrpc", None) == "2.0")
        encode(obj)  # Reject NaN, infinity and lone surrogates.
        return obj
    except (ValueError, RecursionError) as exc:
        raise Failure("PROTOCOL_ERROR", "Invalid UTF-8 JSON frame") from exc


def artifact(directory: Path, task: str, name: str) -> dict:
    require(identifier(name), "BAD_ARTIFACT")
    path = directory / name
    require(path.is_file() and not path.is_symlink(), "BAD_ARTIFACT")
    with path.open("rb") as stream:
        sha = hashlib.sha256()
        for chunk in iter(lambda: stream.read(1048576), b""):
            sha.update(chunk)
        digest = sha.hexdigest()
    return dict(task_id=task, artifact_id=name, path=name,
                media_type={".py": "text/x-python", ".json": "application/json",
                            ".usda": "model/vnd.usda"}.get(path.suffix, "text/plain"),
                size=path.stat().st_size, sha256=digest)


def validate_result(result: dict, schema: str, directory: Path, task: str) -> None:
    require(isinstance(result, dict) and set(result) == {"output_schema", "output", "artifacts"}
            and result.get("output_schema") == schema
            and isinstance(result.get("output"), dict) and isinstance(result.get("artifacts"), list))
    for ref in result["artifacts"]:
        require(isinstance(ref, dict) and ref == artifact(directory, task, ref.get("path")),
                "BAD_ARTIFACT")
