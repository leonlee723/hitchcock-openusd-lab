"""Real Strands loop and OpenHands SDK with replay or authorized providers. Run in Core."""
import argparse
import asyncio
import json
import os
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
from unittest.mock import patch
from uuid import uuid4

from strands import Agent

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(Path(__file__).resolve().parent))
from hitchcock import models
from hitchcock.agents import as_strands_tool, configured
from hitchcock.runtime import RuntimeManager
from hitchcock.models import internal_model, settings
from replay import replay


async def main(live: bool):
    registry = configured(RuntimeManager(Path(os.environ["UV_PYTHON_INSTALL_DIR"]).parent))
    task = "strands-" + uuid4().hex
    events = []
    async with registry.invocation:
        tool = as_strands_tool(registry, "openhands", task_id=task, on_event=events.append)
        assert not registry.info("openhands")["loaded"] and "openhands.sdk" not in sys.modules
        print("Core", os.getpid(), sys.executable, "worker loaded before call: false")
        model = internal_model("director")
        try:
            agent = Agent(model=model, tools=[tool], callback_handler=None)
            async with asyncio.timeout(360):
                await agent.invoke_async("Use openhands once to implement and test volume(a,b,c) for a cuboid. "
                                         "Report the result briefly without further tool calls.")
            results = [block["toolResult"] for message in agent.messages
                       for block in message["content"] if "toolResult" in block]
            assert len(results) == 1 and results[0]["status"] == "success"
            assert "test_solution.py" in str(results[0]) and "solution.py" in str(results[0])
            if live:
                for event in events:
                    print(json.dumps(event))
                print("PASS Strands received successful tool result and artifact references")
        finally:
            await model.client.aclose()
        assert not registry.info("openhands")["loaded"] and "openhands.sdk" not in sys.modules
        assert events and events[0]["payload"]["pid"] != os.getpid()
        assert events[-1]["type"] == "artifacts"
        if not live:
            assert [e["payload"]["exit_code"] for e in events if "exit_code" in e["payload"]] == [1, 0]
        print("Task", task, "Worker", events[0]["payload"]["pid"])


if __name__ == "__main__":
    os.environ["no_proxy"] = "127.0.0.1"
    parser = argparse.ArgumentParser()
    parser.add_argument("--live", action="store_true", help="Use both authorized endpoints")
    if parser.parse_args().live:
        settings("openhands")
        asyncio.run(main(True))
    else:
        main_key, coding_key = uuid4().hex, uuid4().hex
        with (replay("director", expected_key=main_key) as (primary, turns),
              replay(expected_key=coding_key) as (endpoint, calls), TemporaryDirectory() as folder):
            config = Path(folder) / "models.toml"
            config.write_text(f"""[director]
model = "director-fixture"
base_url = "{primary}"
api_key_env = "REPLAY_MAIN_KEY"
[openhands]
model = "local-fixture"
base_url = "{endpoint}"
api_key_env = "REPLAY_CODING_KEY"
""")
            with (patch.object(models, "CONFIG", config),
                  patch.dict(os.environ, REPLAY_MAIN_KEY=main_key, REPLAY_CODING_KEY=coding_key)):
                for role in ("DIRECTOR", "OPENHANDS"):
                    for field in ("MODEL", "BASE_URL"):
                        os.environ.pop(f"HITCHCOCK_{role}_{field}", None)
                asyncio.run(main(False))
            assert all(key not in str(turns + calls) for key in (main_key, coding_key))
            assert primary != endpoint and len(turns) == 2 and len(calls) == 6
            assert all(t["model"] == "director-fixture" for t in turns)
            assert all(c["model"] == "local-fixture" for c in calls)
            result = turns[-1]["messages"][-1]
            assert result["role"] == "tool" and "test_solution.py" in str(result)
            print("PASS director 2 requests, openhands 6 requests, distinct endpoints and Bearer keys (TOML replay)")
