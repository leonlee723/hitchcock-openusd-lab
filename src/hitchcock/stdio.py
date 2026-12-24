"""Single-flight asyncio transport. A channel belongs to one task and one environment."""
import asyncio
from contextlib import suppress
import hashlib
from pathlib import Path

from .protocol import Failure, LIMIT, VERSION, encode, read, require
from .runtime import ROOT, RuntimeManager


class Channel:
    def __init__(self, manager: RuntimeManager, worker: str, service: str, contract: tuple[str, str, str],
                 *, worker_env=None):
        self.worker_env = worker_env
        self.manager = manager
        self.spec = manager.workers[worker]
        self.environment = self.spec["environment"]
        self.service = service
        self.method, self.input_schema, self.output_schema = contract
        self.proc = None
        self.idle = None
        self.reaper = None
        self.owner = None
        self.last_exit = None
        self.busy = False

    def fingerprint(self, directory: Path) -> tuple:
        env = self.manager.envs[self.environment]
        project = ROOT / env["project"]
        python = self.manager.python(self.environment)
        files = [project / "uv.lock", project / "pyproject.toml", ROOT / self.spec["entrypoint"]]
        version = self.manager.version(self.environment).rsplit(".", 1)[0]
        packages = python.parents[1] / "lib" / ("python" + version) / "site-packages"
        return (directory, python.resolve(), python.stat().st_mtime_ns, packages.stat().st_mtime_ns,
                *(hashlib.sha256(path.read_bytes()).digest() for path in files))

    def expire(self) -> None:
        self.idle = None
        self.reaper = asyncio.create_task(self.stop())

    async def stop(self) -> None:
        if self.reaper is not None and self.reaper is not asyncio.current_task():
            await self.reaper
            self.reaper = None
        if self.idle:
            self.idle.cancel()
            self.idle = None
        proc, self.proc = self.proc, None
        if proc is None:
            return
        proc.stdin.close()

        async def drain():
            while await proc.stdout.read(LIMIT):
                pass

        # A bad peer may have filled stdout. Drain while waiting to avoid a pipe deadlock.
        draining = asyncio.create_task(drain())
        try:
            await asyncio.wait_for(proc.wait(), self.spec["stop_ms"] / 1000)
        except (TimeoutError, asyncio.CancelledError) as exc:
            with suppress(ProcessLookupError):
                proc.kill()
            await proc.wait()
            if isinstance(exc, asyncio.CancelledError):
                raise
        finally:
            self.last_exit = proc.returncode
            draining.cancel()
            await asyncio.gather(draining, return_exceptions=True)

    async def send(self, **frame) -> None:
        self.proc.stdin.write(encode(frame))
        await self.proc.stdin.drain()

    async def receive(self, rid: str, event) -> dict:
        while True:
            msg = await read(self.proc.stdout)
            if msg.get("method") == "event":
                require(set(msg) == {"method", "params"})
                event(msg["params"])
                continue
            require(msg.get("id") == rid and set(msg) in ({"id", "result"}, {"id", "error"}))
            if "result" in msg:
                return msg["result"]
            error = msg["error"]
            require(isinstance(error, dict) and type(error.get("code")) is int
                    and isinstance(error.get("message"), str))
            data = error.get("data")
            require(isinstance(data, dict) and isinstance(data.get("code"), str)
                    and data.get("retryable") is False and isinstance(data.get("details"), dict))
            failure = Failure(data["code"], error["message"])
            failure.details = data["details"]
            raise failure

    async def start(self, directory: Path) -> None:
        if self.reaper is not None:
            await self.reaper
            self.reaper = None
        fingerprint = self.fingerprint(directory)
        if self.proc and self.proc.returncode is None and self.owner == fingerprint:
            return
        await self.stop()
        python = self.manager.python(self.environment)
        env = {"PATH": f"{python.parent}:/usr/bin:/bin", "HOME": str(directory),
               "VIRTUAL_ENV": str(python.parents[1]), "LANG": "C.UTF-8"}
        if self.worker_env:
            env.update(self.worker_env())
        async with asyncio.timeout(self.spec["startup_ms"] / 1000):
            self.proc = await asyncio.create_subprocess_exec(
                python, "-I", "-B", ROOT / self.spec["entrypoint"], self.service, self.environment,
                stdin=asyncio.subprocess.PIPE, stdout=asyncio.subprocess.PIPE,
                stderr=None, cwd=directory, env=env, limit=LIMIT)
            await self.send(id="init", method="initialize",
                            params=dict(service_id=self.service, protocol_version=VERSION))
            hello = await self.receive("init", lambda _: require(False))
            require(hello == dict(protocol_version=VERSION, service_id=self.service, pid=self.proc.pid,
                                  prefix=str(python.parents[1]), environment=self.environment,
                                  method=self.method, input_schema=self.input_schema, output_schema=self.output_schema,
                                  python_version=self.manager.version(self.environment)),
                    "HANDSHAKE_FAILED")
        self.owner = fingerprint

    async def cancel(self, rid: str) -> bool:
        # Only an explicit cancellation acknowledgement permits reuse.
        try:
            async with asyncio.timeout(self.spec["stop_ms"] / 1000):
                await self.send(method="cancel", params={"request_id": rid})
                await self.receive(rid, lambda _: None)
        except Failure as exc:
            return exc.code == "CANCELLED"
        except (OSError, TimeoutError):
            pass
        return False

    async def invoke(self, request: dict, directory: Path, event) -> dict:
        if self.busy:
            raise Failure("BUSY", "Worker already has an active request")
        self.busy = True
        if self.idle:
            self.idle.cancel()
        rid = request["request_id"]
        sent = reusable = False
        try:
            async with asyncio.timeout(request["timeout_ms"] / 1000):
                await self.start(directory)
                params = {k: v for k, v in request.items() if k != "request_id"}
                await self.send(id=rid, method="invoke", params=params)
                sent = True
                result = await self.receive(rid, event)
                reusable = True
                return result
        except (TimeoutError, asyncio.CancelledError) as exc:
            reusable = sent and await self.cancel(rid)
            code = "CANCELLED" if isinstance(exc, asyncio.CancelledError) else "TIMEOUT"
            raise Failure(code, "Request interrupted", acknowledged=reusable) from exc
        except (Failure, OSError) as exc:
            if isinstance(exc, Failure) and exc.code != "WORKER_EXIT":
                raise
            started = self.proc is not None
            await self.stop()
            raise Failure("WORKER_EXIT" if started else "UNAVAILABLE", "Worker unavailable",
                          exit_code=self.last_exit if started else None) from exc
        finally:
            if reusable and self.spec["reuse"]:
                self.idle = asyncio.get_running_loop().call_later(
                    self.spec["idle_ms"] / 1000, self.expire)
            else:
                await self.stop()
            self.busy = False
