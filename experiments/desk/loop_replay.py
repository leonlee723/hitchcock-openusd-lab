"""Exercise the actual Strands loop with scripted model events and an archived coding fixture."""
import asyncio
import json
import os
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
from unittest.mock import patch

from strands.models.llamacpp import LlamaCppModel

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "src"))
from hitchcock import desk
from hitchcock.agents import configured
from hitchcock.protocol import Failure, artifact
from hitchcock.runtime import RuntimeManager


class ScriptedModel(LlamaCppModel):
    def __init__(self, actions):
        super().__init__(model_id="scripted")
        self.actions = iter(actions)

    async def stream(self, messages, *args, **kwargs):
        name, arguments = next(self.actions)
        yield {"messageStart": {"role": "assistant"}}
        if name:
            if name == "openhands" and arguments["instructions"] == "fix fixture failure":
                assert "fixture failure" in str(messages[-1])
            use = {"name": name, "toolUseId": "call_" + str(len(messages))}
            yield {"contentBlockStart": {"start": {"toolUse": use}}}
            yield {"contentBlockDelta": {"delta": {"toolUse": {"input": json.dumps(arguments)}}}}
        else:
            yield {"contentBlockStart": {"start": {}}}
            yield {"contentBlockDelta": {"delta": {"text": "I am done"}}}
        yield {"contentBlockStop": {}}
        yield {"messageStop": {"stopReason": "tool_use" if name else "end_turn"}}


async def check(home):
    registry = configured(RuntimeManager(home))
    attempts = []

    async def code(api, task, task_id, **kwargs):
        directory = home / "tasks" / task_id
        directory.mkdir()
        attempts.append(task)
        sample = ROOT / "reports/v0.3/phase5/prop"
        source = (sample / "solution.py").read_text()
        if len(attempts) == 1:
            source = 'def build(*args): raise ValueError("fixture failure")'
        (directory / "solution.py").write_text(source)
        (directory / "test_solution.py").write_bytes((sample / "test_solution.py.txt").read_bytes())
        return dict(output=dict(pid=-1), artifacts=[artifact(directory, task_id, name)
                                                    for name in ("solution.py", "test_solution.py")])

    registry._adapters["coding.openhands"].invoke = code
    plan = ("plan_desk", dict(width=1.4, height=.76, depth=.70))
    finish = (None, {})
    actions = [plan, ("openhands", dict(instructions="build desk")), ("usd_build", dict(case="desk")),
               ("openhands", dict(instructions="fix fixture failure"))]
    # A different ordering from the original Python orchestration.
    for case in ("wide", "desk", "repeat"):
        actions += [("usd_build", dict(case=case)), ("usd_validate", dict(case=case))]
    with patch.object(desk, "internal_model", side_effect=[
        ScriptedModel([plan, finish]), ScriptedModel([*actions, finish])
    ]):
        async with registry.invocation:
            try:
                await registry.invoke("prop", "desk", caller="cli", task_id="early")
            except Failure as exc:
                assert exc.code == "INCOMPLETE_ASSET", exc
            else:
                raise AssertionError("Early completion accepted")
            assert not attempts and not (home / "tasks/early/manifest.json").exists()
            result = await registry.invoke("prop", "desk", caller="cli", task_id="repair")
    directory = home / "tasks/repair"
    assert result["output"]["prop"]["pid"] == os.getpid()
    assert len(attempts) == 2 and "fix fixture failure" in attempts[1]
    assert (directory / "rejected-1/solution.py").exists()
    assert (directory / "desk.usda").read_bytes() == (directory / "repeat.usda").read_bytes()
    assert (directory / "wide.usda").read_bytes() != (directory / "desk.usda").read_bytes()
    for ref in result["artifacts"]:
        assert ref == artifact(directory, "repair", ref["path"])
    print("PASS early finish rejected, model-directed repair, wide-first builds, independent validation")


if __name__ == "__main__":
    with TemporaryDirectory() as folder:
        asyncio.run(check(Path(folder)))
