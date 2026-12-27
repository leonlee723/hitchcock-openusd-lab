"""Export an overlay from the single resolver, plus an inventory of observed Qt surfaces."""

import json, sys, re
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "src"))
from hitchcock.world import ROOT, effective, key

data = effective(True)
print(
    json.dumps(
        dict(
            digest=key(data),
            legacyCount=len(data["legacy"]),
            gaps=data["gaps"],
            legacyDigest=key(data["legacy"]),
            schema=data["schema"],
        ),
        indent=2,
    )
)
if len(sys.argv) > 1:
    events = Path(sys.argv[1])
    native = json.loads(events.open().readline())
    folders = ROOT / "third_party/opendcc/src/packages"
    commands = []
    for folder in ("common_cmds", "common_tools", "layer_cmds"):
        for f in sorted((folders / ("opendcc.usd_editor." + folder)).glob("lib/**/*.cpp")):
            for n, line in enumerate(f.read_text().splitlines(), 1):
                if re.search(
                    r'CommandRegistry::register_command|::cmd_name\s*=|\{\s*"(?:set|clear)_prim_',
                    line,
                ):
                    commands.append([str(f.relative_to(ROOT)), n, line.strip()])
    mapping = []
    for text, objectName, kind in native["actions"]:
        if not text and not objectName:
            continue
        mapping.append(dict(text=text, object=objectName, type=kind))
    print(
        json.dumps(
            dict(host="Qt6 OpenDCC", actions=mapping, registrations=commands),
            ensure_ascii=False,
            indent=2,
        ),
        file=sys.stderr,
    )
