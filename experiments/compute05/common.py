"""Boundary for trusted local probes. The driver never imports pxr."""
from __future__ import annotations
from pathlib import Path
from hashlib import sha256, file_digest
import json
import os
import re
import subprocess
import sys
import tempfile
import time

X = Path(__file__).resolve().parent
ROOT = X.parents[1]
W = ROOT/".lab/compute05"
BASE = ROOT/".lab/h/sdk"
SDK = W/"sdk"
BIN = W/"install/bin"
RES = W/"install/lib/schema"
PY = ROOT/".lab/h/usd-worker/bin/python"
PYLIB = ROOT/".lab/h/py/cpython-3.12.16-linux-x86_64-gnu/lib"
LOCK = json.loads((ROOT/"runtimes/native-deps.lock.yaml").read_bytes())["sdk"]
OLD = json.loads((BASE/"usd-sdk-manifest.json").read_bytes())["build_id"]
PROJECT = "job.snZrT0B7"
SOURCE = ROOT/".lab/dcc"/PROJECT
FORMAT = "quad-f32x3-i32-le/v1"
LIMIT = 1024*1024


def check(value, why):
    if not value:
        raise ValueError(why)


def digest(path: Path) -> str:
    with path.open("rb") as src:
        return file_digest(src, "sha256").hexdigest()


def key(data) -> str:
    return sha256(json.dumps(data,sort_keys=True,allow_nan=False).encode()).hexdigest()


def write(path: Path, data):
    with path.open("x") as dst:
        json.dump(data,dst,indent=2,allow_nan=False)
        dst.write("\n")


def job_dir(folder: Path) -> Path:
    check(folder.parent==W and folder.resolve()==folder and folder.is_dir() and
          re.fullmatch(r"run\.[a-zA-Z0-9_-]{8}",folder.name),"run path")
    return folder


def local(folder: Path, name: str) -> Path:
    check(isinstance(name,str) and re.fullmatch(r"[a-zA-Z0-9][a-zA-Z0-9_.-]{0,80}",name),"filename")
    f = folder/name
    check(f.resolve()==f and f.is_file() and f.stat().st_nlink==1 and
          0<f.stat().st_size<=LIMIT,"unsafe or oversized")
    return f


def ref(folder: Path, name: str, schema=FORMAT) -> dict:
    f=local(folder,name)
    return dict(path=name,size=f.stat().st_size,sha256=digest(f),schema=schema,
                media_type="application/octet-stream" if schema==FORMAT else "model/vnd.usdc")


def check_ref(folder: Path, actual: dict, expected: str, schema=FORMAT) -> Path:
    check(actual==ref(folder,expected,schema),"artifact mismatch")
    return local(folder,expected)


def frozen() -> dict:
    check(SOURCE.resolve()==SOURCE,"source path")
    return {f.name:digest(local(SOURCE,f.name)) for f in sorted(SOURCE.iterdir())}


def environment(sdk: Path, folder: Path, threads="4") -> dict:
    check(sdk in (SDK,BASE) and threads in ("1","4","default"),"runtime")
    env=dict(PATH="/usr/bin:/bin",LANG="C.UTF-8",HOME=str(folder),
             LD_LIBRARY_PATH=f"{sdk}/lib:{PYLIB}"+(f":{BIN.parent}/lib" if sdk==SDK else ""))
    if threads!="default":
        env["PXR_WORK_THREAD_LIMIT"]=threads
    return env


def process(folder: Path, name: str, args, sdk=SDK, threads="4", expected=0,
            timeout=90, stdin=None) -> dict:
    """Include exec and library loading in wall. Sample process threads, not pool settings."""
    start=time.perf_counter()
    with (folder/(name+".out")).open("xb") as out, (folder/(name+".err")).open("xb") as err:
        with subprocess.Popen(args,cwd=folder,env=environment(sdk,folder,threads),
                              stdin=stdin,stdout=out,stderr=err) as child:
            peak=0
            while True:
                pid,status,usage=os.wait4(child.pid,os.WNOHANG)
                if pid:
                    child.returncode=os.waitstatus_to_exitcode(status)
                    break
                peak=max(peak,len(list(Path(f"/proc/{child.pid}/task").iterdir())))
                if time.perf_counter()-start>timeout:
                    child.kill()
                time.sleep(.002)
    record=dict(command=list(map(str,args)),sdk=str(sdk.relative_to(ROOT)),pid=child.pid,
                wall_s=time.perf_counter()-start, cpu_s=usage.ru_utime+usage.ru_stime,
                peak_kib=usage.ru_maxrss,threads=threads,sampled_peak=peak,exit=child.returncode)
    write(folder/(name+".process.json"),record)
    check(child.returncode==expected,f"{name}: exit {child.returncode}, see {folder}")
    if expected==0:
        err=(folder/(name+".err")).read_text()
        check("Coding Error:" not in err and "Runtime Error:" not in err,f"Tf diagnostics in {folder}/{name}.err")
    return record


def python(folder: Path, name: str, action: str, sdk=BASE, threads="4"):
    return process(folder,name,[PY,"-IBS",X/"stage.py",sdk,action],sdk,threads)


def invoke(job: Path, kind: str, mode: str, fixture="r1.usda", tag=None, threads="4", expected=0):
    folder=job/(tag or kind+"-"+mode)
    folder.mkdir()
    args=[BIN/kind]
    if kind!="direct":
        args.append(mode)
    args.extend([local(job,fixture),RES])
    process(folder,"call",args,threads=threads,expected=expected)
    return folder


def rows(path: Path) -> list:
    return [json.loads(line) for line in path.read_text().splitlines()]


def fresh() -> Path:
    return job_dir(Path(tempfile.mkdtemp(dir=W,prefix="run.")))
