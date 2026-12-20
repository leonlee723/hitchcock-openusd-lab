"""Deliberately bad peers for the Phase 2 contract tests."""
import json
import os
import platform
import sys
import time


def send(**frame):
    print(json.dumps({"jsonrpc": "2.0", **frame}), flush=True)


scenario, env = sys.argv[1:]
hello = json.loads(input())
send(id=hello["id"], result=dict(protocol_version=9 if scenario == "version" else 1,
     service_id=scenario, environment=env, method="run", pid=os.getpid(), prefix=sys.prefix, python_version=platform.python_version(),
     input_schema="probe.input.v1", output_schema="probe.output.v1"))
if scenario == "version":
    assert not sys.stdin.readline()
    sys.exit(0)
request = json.loads(input())
rid = request["id"]
if scenario == "wrong":
    send(id="other", result={})
elif scenario == "gap":
    send(method="event", params=dict(request_id=rid, type="started", sequence=2, payload={}))
elif scenario == "flood":
    try:
        sys.stdout.write("x" * 500000)
    except BrokenPipeError:
        pass
elif scenario == "bad":
    print("not JSON", flush=True)
elif scenario == "stuck":
    time.sleep(30)
elif scenario == "late":
    cancel = json.loads(input())
    assert cancel["params"]["request_id"] == rid
    send(id=rid, result=dict(output_schema="probe.output.v1", output={}, artifacts=[]))
elif scenario == "crash":
    os._exit(23)
