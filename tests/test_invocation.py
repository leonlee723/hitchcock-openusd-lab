"""Run with python -m pytest after ./hitchcock bootstrap. No model, network or pytest plugins."""
import asyncio
import json
import os
import selectors
from pathlib import Path
import subprocess

import pytest

from src.hitchcock.invocation import Invocation, Service, probe_services
from src.hitchcock.protocol import Failure, LIMIT, artifact, encode, read, validate_result
from src.hitchcock.runtime import ROOT, RuntimeManager, load_registry
from src.hitchcock import probe


@pytest.fixture
def manager(tmp_path):
    home = Path(os.environ.get("HITCHCOCK_HOME", ROOT / ".lab/p1"))
    (tmp_path / "envs").symlink_to(home / "envs")
    for name in ("uv", "python"):
        (tmp_path / name).symlink_to(home / name)
    runtime = RuntimeManager(tmp_path)
    if not all(runtime.python(env).is_file() for env in ("core", "openhands")):
        pytest.skip("Run ./hitchcock bootstrap for integration tests")
    return runtime


async def fails(awaitable, code):
    with pytest.raises(Failure) as caught:
        await awaitable
    exc = caught.value
    assert exc.code == code and exc.request_id, (exc.code, exc.details)
    print(code, exc.request_id, exc.details)
    return exc


@pytest.mark.parametrize("raw", [
    b"not-json\n", b'{"jsonrpc":"2.0"}', b"\xff\n", b"[]\n", b"{}\n",
    b'{"jsonrpc":"2.0","a":NaN}\n', b'{"jsonrpc":"2.0","id":1,"id":2}\n',
    b"x" * (LIMIT + 1) + b"\n",
])
def test_invalid_frame(raw):
    async def check():
        reader = asyncio.StreamReader(limit=LIMIT)
        reader.feed_data(raw)
        reader.feed_eof()
        with pytest.raises(Failure, match="Invalid"):
            await read(reader)
    asyncio.run(check())


@pytest.mark.parametrize(("old", "new"), [
    ("startup_ms = 5000", "startup_ms = false"),
    ("idle_ms = 30000", "idle_ms = 0"),
    ('environment = "core"', 'environment = "unknown"'),
    ('"stdio-jsonrpc"', '"grpc"'),
    ('"src/hitchcock/worker.py"', '"../escape.py"'),
])
def test_invalid_workers(tmp_path, old, new):
    manifest = tmp_path / "config.toml"
    manifest.write_text((ROOT / "configs/runtimes.toml").read_text().replace(old, new, 1))
    with pytest.raises(ValueError):
        load_registry(manifest)


def test_artifact_verification(tmp_path):
    file = tmp_path / "result"
    file.write_text("original")
    ref = artifact(tmp_path, "one", file.name)
    for change in (dict(path="../result"), dict(task_id="other"), dict(size=0), dict(sha256="wrong")):
        with pytest.raises(Failure):
            validate_result(dict(output_schema="v1", output={}, artifacts=[ref | change]), "v1", tmp_path, "one")
    file.write_text("tampered")
    with pytest.raises(Failure):
        validate_result(dict(output_schema="v1", output={}, artifacts=[ref]), "v1", tmp_path, "one")


def test_transports(manager):
    async def check():
        async with probe_services(manager) as api:
            assert all(c.proc is None for c in api.channels.values())
            pids, hashes = set(), set()
            for name, package in [("probe.local", None), ("probe.core", "watchdog"),
                                  ("probe.openhands", "binaryornot")]:
                events = []
                data = {"text": "line 1\n中文"}
                result = await api.invoke(name, data, task_id="test", on_event=events.append)
                print(name, result, events)
                out = result["output"]
                pids.add(out["pid"])
                assert out["text"] == data["text"] and out.get("package") == package
                if name == "probe.core":
                    assert out["created"] is True
                elif name == "probe.openhands":
                    assert out["binary"] is False
                if package:
                    assert out["python"] == str(manager.python(name.split(".")[1]))
                else:
                    assert out["pid"] == os.getpid()
                assert [e["sequence"] for e in events] == [1, 2]
                assert all(e["request_id"] == result["request_id"] for e in events)
                hashes.add(result["artifacts"][0]["sha256"])
                await fails(api.invoke(name, {"text": 1}, task_id="test"), "INVALID_INPUT")
                await fails(api.invoke(name, {"text": "", "fail": True}, task_id="test"), "EXECUTION_FAILED")
            assert len(pids) == 3 and len(hashes) == 1
            await fails(api.invoke("missing", {}, task_id="test"), "UNAVAILABLE")
            await fails(api.invoke("probe.local", data, task_id="../outside"), "INVALID_INPUT")
    asyncio.run(check())


def test_lifecycle(manager):
    async def check():
        async with probe_services(manager) as api:
            channel = api.channels["probe.core"]

            async def run(task="test", **kwargs):
                return (await api.invoke("probe.core", {"text": "ok"}, task_id=task, **kwargs))["output"]["pid"]

            pid = await run()
            assert await run() == pid
            slow = dict(text="slow", delay_ms=3000)
            exc = await fails(api.invoke("probe.core", slow, task_id="test", timeout_ms=80), "TIMEOUT")
            assert exc.details["acknowledged"] and await run() == pid
            started = asyncio.Event()
            task = asyncio.create_task(api.invoke("probe.core", slow, task_id="test",
                                                   on_event=lambda e: started.set()))
            await asyncio.wait_for(started.wait(), 2)
            await fails(run(), "BUSY")
            task.cancel()
            exc = await fails(task, "CANCELLED")
            assert exc.details["acknowledged"]
            assert not (manager.home / "tasks/test" / (exc.request_id + ".txt")).exists()
            assert await run() == pid
            print("reused after timeout and cancel", pid)
            other = await run("other")
            assert other != pid
            print("task changed", other)
            crashed = await fails(api.invoke("probe.core", slow, task_id="other",
                                  on_event=lambda e: channel.proc.kill()), "WORKER_EXIT")
            assert crashed.details["exit_code"] == -9 and channel.proc is None
            channel.spec["idle_ms"] = 50
            recovered = await run("other")
            assert recovered != other
            proc = channel.proc
            assert await asyncio.wait_for(proc.wait(), 2) == 0
            assert channel.proc is None
            print("recovered, idle exit", recovered, proc.returncode)
            channel.spec["reuse"] = False
            await run()
            assert channel.proc is None
            channel.spec["reuse"] = True
            await run()
            proc = channel.proc
        assert proc.returncode == 0
        print("context exit", proc.pid, proc.returncode)
    asyncio.run(check())


@pytest.mark.parametrize(("scenario", "expected"), [
    ("flood", "PROTOCOL_ERROR"), ("wrong", "PROTOCOL_ERROR"), ("gap", "PROTOCOL_ERROR"), ("bad", "PROTOCOL_ERROR"),
    ("version", "HANDSHAKE_FAILED"), ("late", "TIMEOUT"), ("stuck", "TIMEOUT"),
    ("crash", "WORKER_EXIT"),
])
def test_bad_peer(manager, scenario, expected):
    async def check():
        spec = manager.workers["core-probe"]
        spec.update(entrypoint="tests/fixtures/fault_worker.py", stop_ms=100)
        async with Invocation(manager) as api:
            api.register(scenario, Service("run", probe.INPUT, probe.OUTPUT, probe.validate, worker="core-probe"))
            channel = api.channels[scenario]
            print("fault", scenario)
            await fails(api.invoke(scenario, {"text": "x"}, task_id="test", timeout_ms=500), expected)
            assert channel.proc is None
            print("peer exit", channel.last_exit)
            if scenario == "stuck":
                assert channel.last_exit == -9
            if scenario == "crash":
                assert channel.last_exit == 23
    asyncio.run(check())


def test_cli_streams(manager):
    result = subprocess.run([ROOT / "hitchcock", "service", "invoke", "probe.core", "--task", "streams",
                             "--text", "one\ntwo"], capture_output=True, text=True, timeout=10, check=True,
                            env={**os.environ, "HITCHCOCK_HOME": str(manager.home)})
    assert json.loads(result.stdout)["output"]["text"] == "one\ntwo"
    assert "invoke probe.core" in result.stderr and '"sequence": 2' in result.stderr


def test_wire(manager, tmp_path):
    worker = ROOT / manager.workers["core-probe"]["entrypoint"]
    params = dict(protocol_version=1, task_id="wire", method="run", service_id="probe.core",
                  input_schema="probe.input.v1", timeout_ms=2000, input=dict(text="a\n中文"))
    init = encode(dict(id="init", method="initialize", params=dict(protocol_version=1, service_id="probe.core")))
    request = encode(dict(id="wire", method="invoke", params=params))
    with subprocess.Popen([manager.python("core"), "-I", "-B", worker, "probe.core", "core"],
                          cwd=tmp_path, stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                          stderr=subprocess.PIPE) as peer:
        peer.stdin.write(init + request)
        peer.stdin.flush()
        # The worker continues listening after a reply. Use a separate reader with a deadline.
        with selectors.DefaultSelector() as selector:
            selector.register(peer.stdout, selectors.EVENT_READ)
            raw = b""
            while raw.count(b"\n") < 4:
                assert selector.select(3)
                part = os.read(peer.stdout.fileno(), 65536)
                assert part
                raw += part
        out, err = peer.communicate(timeout=3)
        assert not out and peer.returncode == 0 and b"invoke probe.core wire" in err
    print("stdin", (init + request).decode(), "stdout", raw.decode(), "stderr", err.decode())
    frames = list(map(json.loads, raw.splitlines()))
    assert all(frame["jsonrpc"] == "2.0" for frame in frames)
    assert frames[0]["id"] == "init" and frames[0]["result"]["pid"] == peer.pid
    assert [f["method"] for f in frames[1:3]] == ["event", "event"]
    assert frames[-1]["id"] == "wire" and frames[-1]["result"]["output"]["text"] == "a\n中文"


def test_worker_config_and_registration(manager):
    manager.workers["core-probe"]["enabled"] = False
    api = probe_services(manager)
    assert "probe.core" not in api.services
    with pytest.raises(ValueError):
        api.register("test", Service("run", probe.INPUT, probe.OUTPUT, probe.validate, worker="core-probe"))
    with pytest.raises(ValueError):
        api.register("probe.local", api.services["probe.local"])


def test_local_deadline_and_cancel(manager):
    async def check():
        async with probe_services(manager) as api:
            slow = dict(text="no", delay_ms=1000)
            await fails(api.invoke("probe.local", slow, task_id="test", timeout_ms=10), "TIMEOUT")
            started = asyncio.Event()
            job = asyncio.create_task(api.invoke("probe.local", slow, task_id="test",
                                                 on_event=lambda e: started.set()))
            await asyncio.wait_for(started.wait(), 1)
            job.cancel()
            await fails(job, "CANCELLED")
            assert not list((manager.home / "tasks/test").iterdir())
    asyncio.run(check())


def test_startup_deadline(manager):
    async def check():
        manager.workers["core-probe"]["startup_ms"] = 1
        async with probe_services(manager) as api:
            await fails(api.invoke("probe.core", {"text": "x"}, task_id="test"), "TIMEOUT")
            assert api.channels["probe.core"].proc is None
    asyncio.run(check())


def test_parallel_environments(manager):
    async def check():
        async with probe_services(manager) as api:
            jobs = [api.invoke(name, {"text": name}, task_id="parallel")
                    for name in ("probe.core", "probe.openhands")]
            core, other = await asyncio.gather(*jobs)
            assert core["output"]["created"] and not other["output"]["binary"]
            assert core["request_id"] != other["request_id"]
            assert core["output"]["pid"] != other["output"]["pid"]
    asyncio.run(check())
