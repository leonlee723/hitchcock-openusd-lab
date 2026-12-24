"""Isolated native process. Neither CWD nor a user site is a module search root."""
import json
from pathlib import Path
import runpy
import sys

root = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(root / "src"))
from hitchcock.sdk_identity import SDK, LOCK, probe

command = sys.argv.pop(1)
if command == "dcc":
    from hitchcock.gateway import dispatch
    from hitchcock.protocol import LIMIT
    result = dispatch(sys.stdin.buffer.read(LIMIT+1), Path(sys.argv[1]) / "dcc")
    print(json.dumps(result))
    sys.exit(0 if result["ok"] else 1)
sys.path.insert(0, str(SDK / LOCK["python_path"]))
record = probe()
if command == "probe":
    print(json.dumps(record))
elif command == "author":
    from hitchcock.dcc.authoring import serve
    serve()
elif command in ("smoke", "desk"):
    entry = "dcc/smoke.py" if command == "smoke" else "usd_host.py"
    runpy.run_path(str(root / "src/hitchcock" / entry), run_name="__main__")
elif command == "inspect":
    from hitchcock.dcc.smoke import inspect
    from pxr import Usd, UsdGeom
    cpp = Usd.Stage.Open(str(Path(sys.argv[1]).with_name("cpp.usda")))
    if not cpp or not UsdGeom.Cube.Get(cpp, "/Cube"):
        raise RuntimeError("Cannot read C++ stage")
    print(json.dumps(inspect(Path(sys.argv[1]).resolve(), json.loads(sys.argv[2]),
                             json.loads(sys.argv[3]))))
else:
    sys.exit("Unknown SDK entry")
