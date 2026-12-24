"""Hitchcock developer CLI, entered by the isolated launcher."""
import argparse
import asyncio
import json
import os
from pathlib import Path
import subprocess
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from hitchcock.runtime import RuntimeManager


async def services(manager: RuntimeManager, args) -> int:
    from hitchcock.invocation import probe_services
    from hitchcock.protocol import Failure

    async with probe_services(manager) as api:
        if args.action == "list":
            for name, spec in api.services.items():
                print(json.dumps(dict(id=name, method=spec.method, worker=spec.worker,
                                      input_schema=spec.input_schema, output_schema=spec.output_schema)))
            return 0
        try:
            result = await api.invoke(args.target, {"text": args.text}, task_id=args.task,
                                      timeout_ms=args.timeout_ms,
                                      on_event=lambda event: print(json.dumps(event), file=sys.stderr))
            print(json.dumps(result, ensure_ascii=False))
            return 0
        except Failure as exc:
            print(json.dumps(dict(request_id=exc.request_id, message=str(exc), **exc.data())), file=sys.stderr)
            return 1


async def agents(manager: RuntimeManager, args) -> int:
    from uuid import uuid4
    from hitchcock.agents import configured
    from hitchcock.protocol import Failure

    task_id = getattr(args, "task_id", None) or uuid4().hex
    try:
        registry = configured(manager)
        async with registry.invocation:
            if args.action == "list":
                result = registry.list()
            elif args.action == "info":
                result = registry.info(args.target)
            else:
                result = await registry.invoke(args.target, args.task, caller="cli", task_id=task_id,
                                               timeout_ms=args.timeout_ms, on_event=lambda e:
                                               print(json.dumps(e), file=sys.stderr, flush=True))
                result["task_id"] = task_id
            print(json.dumps(result, ensure_ascii=False))
            return 0
    except Failure as exc:
        print(json.dumps(dict(task_id=task_id, request_id=exc.request_id, message=str(exc),
                              **exc.data())), file=sys.stderr)
        return 1


def main() -> int:
    parser = argparse.ArgumentParser(prog="hitchcock")
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("dcc")
    commands.add_parser("bootstrap").set_defaults(action="sync", target=None)
    runtime = commands.add_parser("runtime").add_subparsers(dest="action", required=True)
    runtime.add_parser("sdk")
    for name in ("list", "status", "doctor", "sync"):
        runtime.add_parser(name).add_argument("target", nargs="?")
    run = runtime.add_parser("run")
    run.add_argument("target")
    run.add_argument("args", nargs=argparse.REMAINDER)
    service = commands.add_parser("service").add_subparsers(dest="action", required=True)
    service.add_parser("list")
    invoke = service.add_parser("invoke")
    invoke.add_argument("target")
    invoke.add_argument("--task", required=True)
    invoke.add_argument("--text", required=True)
    invoke.add_argument("--timeout-ms", type=int)
    agent = commands.add_parser("agent").add_subparsers(dest="action", required=True)
    agent.add_parser("list")
    agent.add_parser("info").add_argument("target")
    call = agent.add_parser("invoke")
    call.add_argument("target")
    call.add_argument("--task", required=True)
    call.add_argument("--task-id")
    call.add_argument("--timeout-ms", type=int)
    chat = commands.add_parser("chat")
    chat.set_defaults(action="invoke", target="director")
    chat.add_argument("--task")
    chat.add_argument("--task-id")
    chat.add_argument("--timeout-ms", type=int)
    args = parser.parse_args()
    if args.command == "dcc":
        from hitchcock.gateway import dispatch
        from hitchcock.protocol import LIMIT
        from hitchcock.runtime import ROOT
        result = dispatch(sys.stdin.buffer.read(LIMIT + 1), ROOT / ".lab/dcc")
        print(json.dumps(result, ensure_ascii=False))
        return int(not result["ok"])
    if args.command == "chat" and args.task is None:
        if sys.stdin.isatty():
            print("请描述书桌（单轮委派）", file=sys.stderr)
        args.task = sys.stdin.readline().strip()
    manager = RuntimeManager(Path(os.environ["UV_PYTHON_INSTALL_DIR"]).parent)
    if args.command in ("agent", "chat"):
        return asyncio.run(agents(manager, args))
    if args.command == "service":
        return asyncio.run(services(manager, args))
    if args.action == "sdk":
        print(json.dumps(manager.sdk_status()))
        return 0
    if args.action == "run":
        return manager.execute(args.target, args.args)
    failed = False
    for key in manager.select(args.target):
        try:
            if args.action == "sync":
                manager.sync(key)
            info = manager.doctor(key) if args.action in ("sync", "doctor") else manager.describe(key)
            print(json.dumps(info), flush=True)
        except (OSError, ValueError, subprocess.SubprocessError) as exc:
            print(f"{key}: {exc}", file=sys.stderr)
            failed = True
    return int(failed)


if __name__ == "__main__":
    try:
        sys.exit(main())
    except (OSError, ValueError, TypeError, subprocess.SubprocessError) as exc:
        sys.exit(f"hitchcock: {exc}")
