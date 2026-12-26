"""Stream SHA256 verification using the managed interpreter's hashlib."""
from pathlib import Path
import hashlib,sys
manifest=Path(sys.argv[1])
for line in manifest.read_text().splitlines():
    want,path=line.split('  ',1)
    with Path(path).open('rb') as f:
        got=hashlib.file_digest(f,'sha256').hexdigest()
    if got!=want:raise ValueError(path)
