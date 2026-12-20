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


def main() -> int:
    parser = argparse.ArgumentParser(prog="hitchcock")
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("bootstrap").set_defaults(action="sync", target=None)
    runtime = commands.add_parser("runtime").add_subparsers(dest="action", required=True)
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
    args = parser.parse_args()
    manager = RuntimeManager(Path(os.environ["UV_PYTHON_INSTALL_DIR"]).parent)
    if args.command == "service":
        return asyncio.run(services(manager, args))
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
