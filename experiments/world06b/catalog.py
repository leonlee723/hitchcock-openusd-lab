"""Validate both directions of the frozen gap index and emit the single effective view."""

from pathlib import Path
import json
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "src"))
from hitchcock.world import effective, key

data = effective()
print(json.dumps({"digest": key(data), **data}, ensure_ascii=False, indent=2))
