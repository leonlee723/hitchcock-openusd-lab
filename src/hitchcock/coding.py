"""Phase 4 Python task contract. No SDK imports or credentials."""
from pathlib import Path

from .models import settings, validate_model
from .protocol import Failure, VERSION, identifier, require

SERVICE = "coding.openhands"
INPUT = "coding.task.v1"
OUTPUT = "coding.result.v1"
FILES = ("solution.py", "test_solution.py")
TEST = "python -B -m unittest -v test_solution"
TOOLS = ("file_editor", "terminal")


class OpenHandsAdapter:
    tools = TOOLS

    async def invoke(self, invocation, task: str, **options) -> dict:
        model, endpoint = settings("openhands")
        data = dict(task=task, model=model, endpoint=endpoint)
        result = await invocation.invoke(SERVICE, data, **options)
        output = result["output"]
        refs = result["artifacts"]
        if (output.get("tests_passed") is not True or len(refs) != len(FILES)
                or {ref["path"] for ref in refs} != set(FILES)):
            failure = Failure("BAD_RESULT", "Missing expected test evidence or files")
            failure.request_id = result["request_id"]
            raise failure
        return result


def validate(request: dict) -> None:
    require(request.get("protocol_version") == VERSION, "VERSION_MISMATCH")
    require(request.get("service_id") == SERVICE and request.get("method") == "run"
            and request.get("input_schema") == INPUT and identifier(request.get("task_id"))
            and identifier(request.get("request_id")) and type(request.get("timeout_ms")) is int
            and request["timeout_ms"] > 0, "INVALID_INPUT")
    data = request.get("input")
    require(isinstance(data, dict) and set(data) == {"task", "model", "endpoint"}
            and isinstance(data["task"], str) and data["task"].strip()
            and len(data["task"]) <= 4096, "INVALID_INPUT")
    validate_model(data["model"], data["endpoint"])


def check_action(action, directory: Path) -> None:
    if hasattr(action, "path"):
        path = Path(action.path)
        require(path.name in FILES and not path.is_symlink()
                and path.resolve() == directory / path.name, "FORBIDDEN")
    else:
        require(action.command == TEST and not action.is_input and not action.reset, "FORBIDDEN")
