"""Service registry and transport-independent asynchronous application entry point."""
import asyncio
from dataclasses import dataclass
from typing import Callable
from uuid import uuid4

from . import probe
from .protocol import Failure, VERSION, identifier, require, validate_result
from .runtime import RuntimeManager
from .stdio import Channel


@dataclass(frozen=True)
class Service:
    method: str
    input_schema: str
    output_schema: str
    validate: Callable
    handler: Callable | None = None
    worker: str | None = None
    timeout_ms: int = 5000
    worker_env: Callable[[], dict[str, str]] | None = None


class Invocation:
    def __init__(self, manager: RuntimeManager):
        self.manager = manager
        self.services = {}
        self.channels = {}

    def register(self, name: str, service: Service) -> None:
        if (not identifier(name) or name in self.services
                or (service.worker is None) == (service.handler is None)):
            raise ValueError("Expected unique service and exactly one binding")
        if service.worker is not None:
            spec = self.manager.workers.get(service.worker)
            if not spec or not spec["enabled"]:
                raise ValueError("Unavailable worker")
            self.channels[name] = Channel(self.manager, service.worker, name,
                                          (service.method, service.input_schema, service.output_schema),
                                          worker_env=service.worker_env)
        self.services[name] = service

    async def __aenter__(self):
        return self

    async def __aexit__(self, *exc):
        await asyncio.gather(*(channel.stop() for channel in self.channels.values()))

    async def invoke(self, service_id: str, data: dict, *, task_id: str,
                     timeout_ms: int | None = None, on_event: Callable | None = None) -> dict:
        rid = uuid4().hex
        channel = self.channels.get(service_id)
        sequence = 0

        def event(item: dict):
            nonlocal sequence
            sequence += 1
            require(isinstance(item, dict) and item.get("request_id") == rid
                    and type(item.get("sequence")) is int and item["sequence"] == sequence
                    and identifier(item.get("type")) and isinstance(item.get("payload"), dict))
            if on_event:
                on_event(item)

        def emit(kind, payload):
            event(dict(request_id=rid, sequence=sequence + 1, type=kind, payload=payload))

        try:
            require(service_id in self.services, "UNAVAILABLE")
            service = self.services[service_id]
            maximum = channel.spec["request_ms"] if channel else service.timeout_ms
            budget = maximum if timeout_ms is None else timeout_ms
            require(identifier(task_id) and type(budget) is int and budget > 0, "INVALID_INPUT")
            request = dict(protocol_version=VERSION, request_id=rid, task_id=task_id,
                           service_id=service_id, method=service.method, input_schema=service.input_schema,
                           input=data, timeout_ms=min(maximum, budget))
            service.validate(request)
            directory = self.manager.home / "tasks" / task_id
            directory.mkdir(parents=True, exist_ok=True)
            require(not directory.is_symlink(), "INVALID_INPUT")
            if channel:
                result = await channel.invoke(request, directory, event)
            else:
                async with asyncio.timeout(request["timeout_ms"] / 1000):
                    result = await service.handler(request, directory, emit)
            try:
                validate_result(result, service.output_schema, directory, task_id)
            except Failure:
                if channel:
                    await channel.stop()
                raise
            return dict(request_id=rid, **result)
        except (Failure, TimeoutError, OSError, asyncio.CancelledError) as exc:
            if isinstance(exc, Failure):
                failure = exc
            elif isinstance(exc, asyncio.CancelledError):
                failure = Failure("CANCELLED", "Request cancelled")
            elif isinstance(exc, TimeoutError):
                failure = Failure("TIMEOUT", "Request deadline exceeded")
            else:
                failure = Failure("EXECUTION_FAILED", "Task I/O failed")
            failure.request_id = rid
            if failure.code in {"CANCELLED", "TIMEOUT", "WORKER_EXIT"}:
                failure.details["candidate"] = "incomplete"
            raise failure


def probe_services(manager: RuntimeManager) -> Invocation:
    api = Invocation(manager)
    contract = ("run", probe.INPUT, probe.OUTPUT, probe.validate)
    api.register("probe.local", Service(*contract, handler=probe.run))
    for env in ("core", "openhands"):
        worker = env + "-probe"
        if manager.workers.get(worker, {}).get("enabled"):
            api.register("probe." + env, Service(*contract, worker=worker))
    return api
