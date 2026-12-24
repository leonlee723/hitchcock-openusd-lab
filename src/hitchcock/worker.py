"""Isolated service worker. Only its private pipe descriptor carries protocol bytes."""
import asyncio
import os
import platform
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from hitchcock import coding, probe
from hitchcock.protocol import Failure, LIMIT, VERSION, encode, identifier, read, require


async def serve(service: str, environment: str) -> None:
    wire = os.fdopen(os.dup(1), "wb")
    os.dup2(2, 1)
    if service == coding.SERVICE:
        require(environment == "openhands", "INVALID_BINDING")
        from hitchcock import openhands_worker as handler
    else:
        handler = probe
    reader = asyncio.StreamReader(limit=LIMIT)
    pipe, _ = await asyncio.get_running_loop().connect_read_pipe(
        lambda: asyncio.StreamReaderProtocol(reader), sys.stdin.buffer)

    def send(**message):
        wire.write(encode(message))
        wire.flush()

    def error(rid, exc, number=-32001):
        send(id=rid, error=dict(code=number, message=str(exc), data=exc.data()))

    async def invoke(rid: str, params: dict):
        sequence = 0

        def emit(kind, payload):
            nonlocal sequence
            sequence += 1
            send(method="event", params=dict(request_id=rid, sequence=sequence, type=kind, payload=payload))

        try:
            print(f"invoke {service} {rid}", file=sys.stderr, flush=True)
            result = await handler.run(dict(params, request_id=rid), Path.cwd(), emit, environment)
            send(id=rid, result=result)
        except asyncio.CancelledError:
            error(rid, Failure("CANCELLED", "Worker stopped request"))
        except Failure as exc:
            error(rid, exc)
        except Exception:
            error(rid, Failure("EXECUTION_FAILED", "Service execution failed"))

    active = None
    current = None
    initialized = False
    try:
        while True:
            try:
                message = await read(reader)
            except Failure as exc:
                if exc.code != "WORKER_EXIT":
                    error(None, exc, -32700)
                break
            method = message.get("method")
            params = message.get("params")
            rid = message.get("id")
            if method == "cancel" and rid is None:
                if active and not active.done() and isinstance(params, dict) and params.get("request_id") == current:
                    active.cancel()
                continue
            if not identifier(rid) or not isinstance(params, dict):
                error(None, Failure("INVALID_INPUT", "Invalid request"), -32600)
            elif method == "initialize" and not initialized:
                if params != {"protocol_version": VERSION, "service_id": service}:
                    error(rid, Failure("VERSION_MISMATCH", "Unsupported handshake"))
                    break
                initialized = True
                send(id=rid, result=dict(protocol_version=VERSION, service_id=service,
                                         pid=os.getpid(), python_version=platform.python_version(),
                                         prefix=sys.prefix, environment=environment,
                                         method="run", input_schema=handler.INPUT, output_schema=handler.OUTPUT))
            elif not initialized or method != "invoke" or params.get("service_id") != service:
                error(rid, Failure("UNAVAILABLE", "Unknown service or method"), -32601)
            elif active and not active.done():
                error(rid, Failure("BUSY", "Worker is busy"))
            else:
                current = rid
                active = asyncio.create_task(invoke(rid, params))
                await asyncio.sleep(0)  # Enter cancellation handler before reading another frame.
    finally:
        if active:
            active.cancel()
            await asyncio.gather(active, return_exceptions=True)
        pipe.close()
        wire.close()


if __name__ == "__main__":
    asyncio.run(serve(*sys.argv[1:]))
