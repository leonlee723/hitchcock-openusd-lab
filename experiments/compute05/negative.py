"""Failure probes isolated from any user index. Failed experiments have no publish action."""
from pathlib import Path
import json
import os
import signal
import subprocess
import time
from common import (BIN, SDK, RES, LIMIT, PROJECT, FORMAT, check, local, ref, check_ref,
                    invoke, frozen, environment, write, job_dir, rows)
from identity import identity
from transfer import validate, fresh_revision


def rejected(fn):
    try:
        fn()
    except (ValueError,FileExistsError):
        return
    raise AssertionError("unexpected success")


def files(folder: Path):
    folder.mkdir()
    name="valid.bin"
    f=folder/name
    f.write_bytes(b"valid")
    row=ref(folder,name)
    for bad in ("../valid.bin",str(f),"/etc/passwd","..","sub/file"):
        rejected(lambda:local(folder,bad))
    (folder/"soft").symlink_to(f)
    rejected(lambda:local(folder,"soft"))
    os.link(f,folder/"hard")
    rejected(lambda:local(folder,"hard"))
    rejected(lambda:local(folder,name))
    copy=folder/"copy"
    copy.write_bytes(b"valid")
    r=ref(folder,copy.name)
    for diff in [dict(path="other"),dict(size=3),dict(sha256="0"*64),dict(schema="wrong")]:
        rejected(lambda:check_ref(folder,r|diff,copy.name))
    copy.write_bytes(b"other")
    rejected(lambda:check_ref(folder,r,copy.name))
    copy.write_bytes(b"")
    rejected(lambda:local(folder,copy.name))
    copy.write_bytes(b"x"*(LIMIT+1))
    rejected(lambda:local(folder,copy.name))
    rejected(lambda:folder.mkdir())


def run(job: Path):
    before=frozen()
    files(job/"paths")
    rejected(lambda:job_dir(job.parent/"run.invalid"))
    rejected(lambda:invoke(job,"graph","steps"))
    data=validate(job)
    wrong=dict(project=PROJECT,revision=1,closure=data["source"]["source"]["closure"],build_id=identity()["runtime"])
    rejected(lambda:fresh_revision(data["source"]["source"],wrong))
    bads={
        "negative":("double lab:width = 2.0","double lab:width = -2"),
        "zero":("double lab:width = 2.0","double lab:width = 0"),
        "nan":("double lab:width = 2.0","double lab:width = nan"),
        "inf":("double lab:width = 2.0","double lab:width = inf"),
        "type":("double lab:width = 2.0",'string lab:width = "bad"'),
        "missing":("double lab:width = 2.0",""),
        "range":("[0, 1, 2, 3]","[0, 1, 2, 4]"),
        "repeat":("[0, 1, 2, 3]","[0, 1, 2, 2]"),
        "short":("[0, 1, 2, 3]","[0, 1, 2]"),
        "budget":("int lab:levels = 6","int lab:levels = 30"),
    }
    source=local(job,"r1.usda").read_text()
    results={}
    for name,(old,new) in bads.items():
        check(old in source,"fixture changed")
        path=job/(name+".usda")
        with path.open("x") as out:
            out.write(source.replace(old,new,1))
        d=invoke(job,"graph","cold",path.name,"bad-"+name,expected=2)
        check(not list(d.glob("*.bin")),"invalid artifact")
        results[name]=dict(exit=2,reason=(d/"call.err").read_text().splitlines()[-1])
    d=invoke(job,"graph","bad-edit",expected=2)
    check("callback errors" in (d/"call.err").read_text() and
          not list(d.glob("*.bin")),"callback failure")
    results["bad-edit"]=dict(exit=2,reason=(d/"call.err").read_text().splitlines()[-2:])
    invoke(job,"plain","invalid")
    for cause in ("cancel","timeout"):
        d=job/cause
        d.mkdir()
        cmd=[BIN/"graph","load",local(job,"r1.usda"),RES]
        with (d/"stdout").open("wb") as dst,(d/"stderr").open("wb") as err:
            with subprocess.Popen(cmd,cwd=d,env=environment(SDK,d),stdout=dst,stderr=err) as p:
                start=time.monotonic()
                while p.poll() is None and time.monotonic()-start<25:
                    if b'"iterations"' in (d/"stdout").read_bytes():
                        break
                    time.sleep(.02)
                if p.poll()!=None or time.monotonic()-start>=25:
                    p.kill()
                    raise RuntimeError("no live kernel")
                if cause=="cancel":
                    p.terminate()
                else:
                    try:
                        p.wait(timeout=.05)
                        raise RuntimeError("expected timeout")
                    except subprocess.TimeoutExpired:
                        p.kill()
                code=p.wait(timeout=5)
        check(code==(-signal.SIGTERM if cause=="cancel" else -signal.SIGKILL),"signal")
        check(not list(d.glob("*.bin")) and not (d/"manifest.json").exists(),"partial publish")
        results[cause]=dict(exit=code,wall_s=time.monotonic()-start,
                            progress=rows(d/"stdout")[-1],published=False)
    resumed=invoke(job,"graph","cold",tag="recovered")
    check(ref(resumed,"S9-A.bin")==ref(job/"graph-cold","S9-A.bin"),"restart")
    check(frozen()==before,"negative changed source")
    write(job/"negative.json",dict(failures=results,restarted=True,source_unchanged=True,
          paths="absolute/traversal/symlink/hardlink/changed/empty/oversize/schema/digest/size/repeat rejected"))
