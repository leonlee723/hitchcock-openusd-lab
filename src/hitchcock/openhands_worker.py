"""OpenHands SDK imports and per-request state stay in the coding worker."""
import os
from pathlib import Path
import re
import sys

from . import coding, models
from .protocol import Failure, artifact, require

INPUT, OUTPUT = coding.INPUT, coding.OUTPUT


async def run(request: dict, directory: Path, emit, environment: str) -> dict:
    coding.validate(request)
    require(environment == "openhands", "INVALID_BINDING")
    if any(directory.iterdir()):
        raise Failure("TASK_EXISTS", "Use a new task ID to preserve existing files")
    try:
        with (directory / ".hitchcock-request").open("x") as marker:
            marker.write(request["request_id"])
    except FileExistsError as exc:
        raise Failure("TASK_EXISTS", "Another worker owns this task") from exc
    emit("started", {"pid": os.getpid(), "python": sys.executable, "prefix": sys.prefix, "environment": environment, "task_id": request["task_id"]})
    key = os.environ.pop("HITCHCOCK_WORKER_API_KEY", None)
    os.environ.update(LITELLM_LOCAL_MODEL_COST_MAP="True", AWS_EC2_METADATA_DISABLED="true",
                      OTEL_SDK_DISABLED="true", OPENHANDS_DISABLE_TELEMETRY="1",
                      OPENHANDS_SUPPRESS_BANNER="1", LOG_LEVEL="CRITICAL")
    from openhands.sdk import Agent, Conversation, LLM, Tool
    from openhands.sdk.event import ActionEvent, ObservationEvent
    from openhands.sdk.security.confirmation_policy import AlwaysConfirm
    from openhands.tools import FileEditorTool, TerminalTool

    data = request["input"]
    llm = LLM(model="openai/" + data["model"], base_url=data["endpoint"], api_key=key or "local",
              litellm_extra_body={"thinking": {"type": "disabled"}} if data["endpoint"] == models.DEEPSEEK else {},
              native_tool_calling=True, stream=False, temperature=0, num_retries=0,
              timeout=max(1, request["timeout_ms"] // 1000))
    agent = Agent(llm=llm, tools=[Tool(name=FileEditorTool.name),
                                  Tool(name=TerminalTool.name, params={"terminal_type": "subprocess"})])
    tested = False
    attempts = 0
    edits = 0

    def observe(event):
        nonlocal tested, attempts, edits
        if isinstance(event, ActionEvent):
            payload = {"tool": event.tool_name}
            if event.tool_name == FileEditorTool.name and event.action is not None:
                payload.update(operation=event.action.command, file=Path(event.action.path).name)
            emit("action", payload)
        if isinstance(event, ObservationEvent):
            obs = event.observation
            payload = {"tool": event.tool_name, "error": obs.is_error}
            if event.tool_name == FileEditorTool.name and not obs.is_error and obs.command != "view":
                tested = False
                edits += 1
            if event.tool_name == TerminalTool.name:
                attempts += 1
                text = "\n".join(getattr(part, "text", "") for part in obs.content)
                tested = bool(not obs.is_error and obs.exit_code == 0
                              and re.search(r"Ran [1-9][0-9]* tests? in ", text)
                              and re.search(r"(?m)^OK\s*$", text))
                payload.update(command=coding.TEST, exit_code=obs.exit_code, passed=tested, error=not tested)
            emit("observation", payload)

    session = Conversation(agent=agent, workspace=str(directory), max_iteration_per_run=12,
                           callbacks=[observe], visualizer=None)
    try:
        session.set_confirmation_policy(AlwaysConfirm())
        session.send_message(
            "The task directory is new and empty. Do NOT inspect or list it. "
            "Start immediately with file_editor command=create. Do not run shell setup commands. "
            f"Use file_editor to create {directory}/solution.py and "
            f"{directory}/test_solution.py with real Python unittest cases. Only these files are allowed. "
            f"Task: {data['task']}\n"
            f"Use terminal to run exactly this command with no cd or prefix: {coding.TEST}\n"
            "Fix any failure and rerun. Finish only after tests pass. Use one tool per turn.")
        for _ in range(12):
            await session.arun()
            status = session.state.execution_status.value
            if status != "waiting_for_confirmation":
                break
            actions = session.state.get_unmatched_actions(session.state.active_branch())
            require(actions, "MISSING_ACTION")
            for event in actions:
                if event.tool_name == "finish":
                    continue
                require(event.tool_name in coding.TOOLS and event.action is not None, "FORBIDDEN")
                coding.check_action(event.action, directory)
        if status != "finished" or not tested or not edits:
            raise Failure("TEST_FAILED" if not tested else "INCOMPLETE", "No verified coding result",
                          status=status, test_runs=attempts, edits=edits)
        refs = [artifact(directory, request["task_id"], name) for name in coding.FILES]
        require(all(ref["size"] for ref in refs), "BAD_ARTIFACT")
        emit("artifacts", {"files": list(coding.FILES)})
        return dict(output_schema=OUTPUT, output=dict(summary="Created solution and unit tests",
                    tests_passed=True, test_runs=attempts, edits=edits, pid=os.getpid()), artifacts=refs)
    except Failure:
        raise
    except Exception as exc:
        raise Failure("AGENT_FAILED", "OpenHands conversation failed", reason=type(exc).__name__) from exc
    finally:
        session.close()
