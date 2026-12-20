"""Run inside one SDK environment. Fixed provider replies, no inference or API keys."""
from __future__ import annotations

from importlib.metadata import PackageNotFoundError, version
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch
import json
import os
import sys
import sysconfig

ROOT = Path(__file__).resolve().parents[2]
os.environ.update(LITELLM_LOCAL_MODEL_COST_MAP="True", AWS_EC2_METADATA_DISABLED="true",
                  OTEL_SDK_DISABLED="true", OPENHANDS_DISABLE_TELEMETRY="1", OPENHANDS_SUPPRESS_BANNER="1")


def check_origin(filename: str, package: str) -> None:
    expected = (Path(sysconfig.get_path("purelib")) if sys.argv[2:] == ["--wheel"]
                else ROOT / "third_party" / package)
    assert Path(filename).resolve().is_relative_to(expected.resolve()), filename


def strands_loop() -> None:
    from strands import Agent
    from strands.models import Model
    import strands

    check_origin(strands.__file__, "strands-agents")
    calls = []

    class Replay(Model):
        def get_config(self):
            return {"model_id": "offline"}

        def update_config(self, **kwargs):
            raise NotImplementedError

        def structured_output(self, *args, **kwargs):
            raise NotImplementedError

        async def stream(self, messages, *args, **kwargs):
            calls.append(messages[-1]["content"])
            yield {"messageStart": {"role": "assistant"}}
            if len(calls) == 1:
                yield {"contentBlockStart": {"start": {"toolUse": {"name": "probe", "toolUseId": "one"}}}}
                yield {"contentBlockDelta": {"delta": {"toolUse": {"input": '{"input":"check"}'}}}}
                reason = "tool_use"
            else:
                yield {"contentBlockStart": {"start": {}}}
                yield {"contentBlockDelta": {"delta": {"text": "probe-ok"}}}
                reason = "end_turn"
            yield {"contentBlockStop": {}}
            yield {"messageStop": {"stopReason": reason}}

    child = Agent(name="probe", model=Replay(), callback_handler=None)
    parent = Agent(model=Replay(), tools=[child.as_tool()], callback_handler=None)
    answer = parent("probe")
    assert str(answer).rstrip("\n") == "probe-ok" and answer.stop_reason == "end_turn"
    assert len(calls) == 3 and "check" in str(calls[1])
    result = calls[-1][0]["toolResult"]
    assert result["status"] == "success" and "probe-ok" in str(result)
    print(strands.__file__, "Agent.as_tool: child invoked, result returned")


def openhands_loop() -> None:
    import openhands.sdk
    import openhands.tools
    from openhands.sdk import Agent, Conversation, LLM, Message, TextContent, Tool
    from openhands.sdk.event import ObservationEvent
    from openhands.sdk.llm.llm_response import LLMResponse
    from openhands.sdk.llm.message import MessageToolCall
    from openhands.sdk.llm.utils.metrics import MetricsSnapshot
    from openhands.tools import FileEditorTool, TerminalTool
    from litellm.types.utils import ModelResponse

    check_origin(openhands.sdk.__file__, "openhands-sdk")
    check_origin(openhands.tools.__file__, "openhands-tools")
    assert version("openhands-tools") == version("openhands-sdk")

    def reply(id_: str, message: Message) -> LLMResponse:
        return LLMResponse(message=message, metrics=MetricsSnapshot(), raw_response=ModelResponse(id=id_))

    def call(id_: str, name: str, **args: str) -> LLMResponse:
        request = MessageToolCall(id=id_, name=name, arguments=json.dumps(args), origin="completion")
        return reply(id_, Message(role="assistant", tool_calls=[request]))

    with TemporaryDirectory() as workspace:
        script = Path(workspace) / "probe.sh"
        responses = [
            call("write", FileEditorTool.name, command="create", path=str(script), file_text="echo before"),
            call("edit", FileEditorTool.name, command="str_replace", path=str(script),
                 old_str="before", new_str="tool-ok"),
            call("run", TerminalTool.name, command="sh probe.sh"),
            reply("end", Message(role="assistant", content=[TextContent(text="probe-ok")])),
        ]
        tools = [Tool(name=FileEditorTool.name),
                 Tool(name=TerminalTool.name, params={"terminal_type": "subprocess"})]
        agent = Agent(llm=LLM(model="openai/gpt-4o", api_key="offline-test"), tools=tools)
        session = Conversation(agent=agent, workspace=workspace, max_iteration_per_run=5, visualizer=None)
        try:
            with patch.object(LLM, "generate", side_effect=responses) as model:
                session.send_message("check")
                session.run()
            assert model.call_count == 4 and "check" in str(model.call_args_list[0].kwargs["messages"])
            assert session.state.execution_status.value == "finished", session.state.execution_status
            results = [e.observation for e in session.state.events if isinstance(e, ObservationEvent)]
            assert len(results) == 3 and not any(r.is_error for r in results), results
            assert script.read_text().strip() == "echo tool-ok"
            assert results[-1].exit_code == 0 and "tool-ok" in str(results[-1].content)
            assert any("probe-ok" in str(e) for e in session.state.events)
            print(openhands.tools.__file__, "PASS openhands-tools", version("openhands-tools"),
                  "create, str_replace, subprocess exit 0")
            print(openhands.sdk.__file__, "Conversation.run: finished, reply recorded")
        finally:
            session.close()


if __name__ == "__main__":
    target = sys.argv[1]
    expected = {"core": ("strands-agents", "1.70.0"), "openhands": ("openhands-sdk", "1.73.1")}
    package, pinned = expected[target]
    assert version(package) == pinned
    allowed = {package, "openhands-tools"} if target == "openhands" else {package}
    for other in {"openhands-tools", "openhands-agent-server", "openhands-workspace",
                  "strands-harness", "strands-agents", "openhands-sdk"} - allowed:
        try:
            version(other)
        except PackageNotFoundError:
            continue
        raise AssertionError(other)
    (strands_loop if target == "core" else openhands_loop)()
    print("PASS", package, pinned, "offline model fixture")
