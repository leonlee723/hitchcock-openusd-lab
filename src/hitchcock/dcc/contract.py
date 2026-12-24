"""Managed fixture RPC v2. No file names or executable expressions from callers."""
from ..protocol import identifier, require
from ..gateway import check_translation

TILE = "/World/Props/Tile"
MARKER = "/World/Props/Marker"
OP = ".xformOp:translate"
FIELDS = {
    "publish": "actor session work expected", "rebase": "actor session work expected",
    "rollback": "actor revision expected", "list": "",
    "create": "", "read": "", "history": "revision", "begin": "actor session",
    "inspect": "actor session", "edit": "actor session work prim translation",
    "discard": "actor session work", "preview": "actor session work other",
}


def validate_managed(request: dict) -> None:
    key = request.get("capability_id")
    require(isinstance(key, str) and key.startswith("author.") and key[7:] in FIELDS, "UNKNOWN_TOOL")
    require(set(request) == {"version", "workspace", "request_id", "capability_id", "parameters"}
            and identifier(request["request_id"]), "INVALID_INPUT")
    require(identifier(request["workspace"]) and request["workspace"] != "publish", "BAD_PATH")
    params = request["parameters"]
    require(isinstance(params, dict) and set(params) == set(FIELDS[key[7:]].split()), "INVALID_INPUT")
    for field, value in params.items():
        if field == "translation":
            check_translation(value)
        elif field == "prim":
            require(value in (TILE, MARKER), "BAD_PRIM")
        elif field in ("work", "revision", "expected"):
            require(type(value) is int and 0 <= value < 1000000, "INVALID_INPUT")
        else:
            require(identifier(value), "INVALID_INPUT")
