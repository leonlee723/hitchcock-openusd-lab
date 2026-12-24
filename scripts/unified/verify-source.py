"""Verify cached source inputs against the pinned GitHub archive before CMake."""
from pathlib import Path
import sys
import tarfile

sys.path.insert(0, str(Path(__file__).resolve().parents[2]/"src"))
from hitchcock.sdk_identity import LOCK, ROOT, check, digest

archive = ROOT/".lab/usd.tar.gz"
check(digest(archive) == LOCK["archive_sha256"], "source archive")
count = 0
with tarfile.open(archive,"r|gz") as items:
    for member in items:
        if not member.isfile():
            continue
        name, rel = member.name.split("/",1)
        check(name == "OpenUSD-"+LOCK["commit"], "wrong source commit")
        source = ROOT/".lab/src/usd"/rel
        check(source.read_bytes() == items.extractfile(member).read(), f"source mismatch {rel}")
        count += 1
print(LOCK["tag"], LOCK["commit"], count, "source files matched")
