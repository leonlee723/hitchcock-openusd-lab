from pathlib import Path
import sys

sys.path.insert(0, str(Path.cwd() / "scripts/opendcc"))
from managed_world import launch

name, task, label, mode = sys.argv[1:]
launch(
    name,
    task,
    label,
    setup=Path(__file__).parent / "gui",
    extras=dict(TEST_CASE=mode, HITCHCOCK_TRACE_PICK="1"),
)
