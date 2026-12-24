"""Hitchcock's agent API. Only the tool adapter imports Strands."""
from dataclasses import asdict, dataclass
from pathlib import Path
import tomllib
from typing import Callable, Protocol

from . import coding, models
from .invocation import Invocation, Service
from .protocol import identifier, require
from .runtime import ROOT, RuntimeManager, fields


@dataclass(frozen=True)
class AgentSpec:
    kind: str
    capabilities: tuple[str, ...]
    input_schema: str
    output_schema: str
    callers: tuple[str, ...]
    tools: tuple[str, ...] = ()
    enabled: bool = True
    service: str = ""
    factory: str = ""


class CodingAgentAdapter(Protocol):
    """The invocation owns runtime selection, events, cancellation and artifacts."""

    async def invoke(self, invocation: Invocation, task: str, *, task_id: str,
                     timeout_ms: int | None = None, on_event: Callable | None = None) -> dict: ...


class AgentRegistry:
    def __init__(self, invocation: Invocation, adapters: dict[str, CodingAgentAdapter] | None = None):
        self.invocation = invocation
        self._adapters = dict(adapters or {})
        self._agents = {}
        self._instances = {}

    def register(self, name: str, spec: AgentSpec, factory: Callable | None = None) -> None:
        require(identifier(name) and isinstance(spec.service, str), "INVALID_AGENT")
        require(name not in self._agents, "DUPLICATE_AGENT")
        require(type(spec.enabled) is bool and spec.kind in ("internal", "external")
                and identifier(spec.input_schema) and identifier(spec.output_schema)
                and spec.capabilities and spec.callers, "INVALID_AGENT")
        for values in (spec.capabilities, spec.callers, spec.tools):
            require(isinstance(values, tuple) and all(identifier(v) for v in values)
                    and len(values) == len(set(values)), "INVALID_AGENT")
        if spec.kind == "external":
            service = self.invocation.services.get(spec.service)
            require(not spec.factory and factory is None and service and service.worker
                    and (spec.input_schema, spec.output_schema) == (service.input_schema, service.output_schema),
                    "INVALID_BINDING")
            adapter = self._adapters.get(spec.service)
            require(adapter and set(spec.tools) == set(adapter.tools), "INVALID_BINDING")
        else:
            require(not spec.service and callable(factory), "INVALID_BINDING")
            async def local(request, directory, emit):
                if name not in self._instances:
                    self._instances[name] = factory()
                return await self._instances[name](request, directory, emit)

            self.invocation.register("internal." + name, Service(
                "run", spec.input_schema, spec.output_schema, lambda _: None, handler=local, timeout_ms=900000))
        self._agents[name] = spec

    def load(self, path: Path, factories: dict | None = None) -> None:
        doc = tomllib.loads(path.read_text())
        fields(doc, "schema_version agents")
        require(type(doc["schema_version"]) is int and doc["schema_version"] == 1
                and isinstance(doc["agents"], dict), "INVALID_CONFIG")
        for name, item in doc["agents"].items():
            require(isinstance(item, dict), "INVALID_CONFIG")
            binding = "factory" if item.get("kind") == "internal" else "service"
            fields(item, "kind capabilities input_schema output_schema callers tools enabled " + binding)
            require(identifier(item[binding]), "INVALID_BINDING")
            for key in ("capabilities", "callers", "tools"):
                require(isinstance(item[key], list), "INVALID_CONFIG")
                item[key] = tuple(item[key])
            self.register(name, AgentSpec(**item), (factories or {}).get(item.get("factory")))

    def info(self, name: str) -> dict:
        require(name in self._agents, "UNKNOWN_AGENT")
        spec = self._agents[name]
        channel = self.invocation.channels.get(spec.service)
        return dict(id=name, **asdict(spec), loading="lazy",
                    loaded=name in self._instances or bool(channel and channel.proc))

    def list(self) -> list[dict]:
        return [self.info(name) for name in self._agents]

    def authorize(self, name: str, caller: str) -> AgentSpec:
        require(name in self._agents, "UNKNOWN_AGENT")
        spec = self._agents[name]
        require(spec.enabled, "DISABLED_AGENT")
        require(caller in spec.callers, "FORBIDDEN")
        if caller in self._agents:
            parent = self._agents[caller]
            require(parent.enabled and name in parent.tools, "FORBIDDEN")
        return spec

    async def invoke(self, name: str, task: str, *, caller: str, task_id: str,
                     timeout_ms: int | None = None, on_event: Callable | None = None) -> dict:
        spec = self.authorize(name, caller)
        require(isinstance(task, str) and task.strip() and len(task) <= 4096, "INVALID_INPUT")
        options = dict(task_id=task_id, timeout_ms=timeout_ms, on_event=on_event)
        if spec.service:
            return await self._adapters[spec.service].invoke(self.invocation, task, **options)
        return await self.invocation.invoke("internal." + name, {"task": task}, **options)


def configured(manager: RuntimeManager) -> AgentRegistry:
    api = Invocation(manager)
    api.register(coding.SERVICE, Service("run", coding.INPUT, coding.OUTPUT, coding.validate,
                                         worker="openhands-coding", worker_env=models.openhands_env))
    registry = AgentRegistry(api, {coding.SERVICE: coding.OpenHandsAdapter()})
    from .desk import Prop, Director
    from .usd_service import register_usd

    register_usd(api)
    registry.load(ROOT / "configs/agents.toml", {"prop": lambda: Prop(registry),
                                                "director": lambda: Director(registry)})
    return registry


def as_strands_tool(registry: AgentRegistry, name: str, *, task_id: str,
                    caller: str = "strands", timeout_ms: int | None = None, on_event=None, on_result=None):
    spec = registry.authorize(name, caller)
    from strands import tool

    @tool(name=name, description="Delegate a task. Capabilities: " + ", ".join(spec.capabilities))
    async def delegate(task: str) -> dict:
        """Run the authorized agent and return its summary and artifact references."""
        result = await registry.invoke(name, task, caller=caller, task_id=task_id,
                                       timeout_ms=timeout_ms, on_event=on_event)
        if on_result:
            return on_result(result)
        return result

    return delegate
