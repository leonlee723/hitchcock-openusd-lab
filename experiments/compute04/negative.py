"""Failure probes confined to throwaway directories and an existing read-only pilot."""
from pathlib import Path
import json
import os
import subprocess
import tempfile
from pilot import BIN, ENV, FILE, WORK, check, local, project_hashes, ref_for


def rejected(fn):
    try:
        fn()
    except ValueError:
        return
    raise AssertionError("unexpected success")


def negative(job: Path):
    before = project_hashes(job.name)
    record = json.loads(local(job,"manifest.json").read_text())
    check(record["project_hashes"]==before and not record["published"],"fixture")
    rejected(lambda: project_hashes("../other"))
    for bad in ("../"+FILE, "/tmp/"+FILE, "current.json"):
        rejected(lambda: local(job,bad))
    with tempfile.TemporaryDirectory(dir=WORK,prefix="job.") as temp:
        dest = Path(temp)
        (dest/FILE).symlink_to(job/FILE)
        rejected(lambda: local(dest,FILE))
        (dest/"mesh.txt").write_bytes(b"wrong")
        os.link(dest/"mesh.txt",dest/"quad.txt")
        rejected(lambda: local(dest,"quad.txt"))
        (dest/"control.usda").write_bytes(b"incomplete")
        expected = next(a for a in record["artifacts"] if a["path"]=="control.usda")
        check(ref_for(dest,"control.usda")["sha256"]!=expected["sha256"],"hash")
        valid = local(job,"quad.txt").read_bytes()
        def run(payload, output=subprocess.PIPE):
            return subprocess.run([BIN,"bake"],env=ENV,input=payload,stdout=output,
                                  stderr=subprocess.PIPE,timeout=15,cwd=dest)
        for payload in (b"nan "+valid,b"str "+valid,valid+b" extra",valid.rstrip()[:-1]+b"4",
                        valid.rstrip()[:-1]+b"0",b"0 "*12+b"0 1 2 3"):
            result=run(payload)
            check(result.returncode==2 and not result.stdout, "invalid input")
        with open("/dev/full","wb") as output:
            check(run(valid,output).returncode==5, "write failure")
        with subprocess.Popen([BIN,"bake"],env=ENV,cwd=dest,stdin=subprocess.PIPE,
                              stdout=subprocess.PIPE) as child:
            child.terminate()
            check(child.wait(timeout=5)==-15,"cancel")
        check(not (dest/"manifest.json").exists(),"failure published")
    check(before==project_hashes(job.name),"project changed")
    print("PASS path/links/digest invalid=6 write=5 cancel=-15 original files unchanged",len(before))
