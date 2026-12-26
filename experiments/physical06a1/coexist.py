"""Adapt compute05 coexist to monitored Quadrants load."""
from pathlib import Path
import json
import os
import re
import shutil
import subprocess
import sys
import time
sys.path.insert(0,str(Path.cwd()/"experiments/compute05"))
from common import (ROOT, SDK, BIN, RES, check, environment, job_dir, local,
                    digest, rows, write, frozen)


def launch(folder, cmd, cwd, env):
    with (folder/"stdout").open("xb") as out, (folder/"stderr").open("xb") as err:
        return subprocess.Popen(cmd,cwd=cwd,env=env,stdout=out,stderr=err,start_new_session=True)


def first(path, pattern):
    if path.exists():
        m=re.search(pattern,path.read_text(errors="replace"))
        if m:
            return Path(m[1])


def sample(pid):
    proc=Path(f"/proc/{pid}")
    try:
        vals=(proc/"stat").read_text().rsplit(")",1)[1].split()
        info=dict(re.findall(r"^(VmHWM|VmRSS|Threads):\s*(\d+)",(proc/"status").read_text(),re.M))
        return dict(pid=pid,cpu_s=(int(vals[11])+int(vals[12]))/os.sysconf("SC_CLK_TCK"),
                    **{k:int(v) for k,v in info.items()})
    except (FileNotFoundError,ProcessLookupError):
        return None


def run(job, n, trial):
    folder=job/f"gui-{n}-{trial}"
    folder.mkdir()
    basic={k:os.environ[k] for k in ("HOME","DISPLAY","XAUTHORITY") if k in os.environ}
    basic.update(PATH="/usr/bin:/bin",LANG="C.UTF-8")
    workers=[]
    processes=[]
    gui=studio=gpu=None
    pid=None
    start=time.monotonic()
    observed=[]
    before=frozen()
    try:
        for i in range(n):
            d=folder/f"load-{i}"
            d.mkdir()
            from launch import command
            cmd,env=command(ROOT,job.parents[1],job.name,sys.argv[4],"kernels",[job,"quad",sys.argv[4],"load"])
            p=launch(d,cmd,d,env)
            workers.append((p,d))
            processes.append(p)
            while b'completed' not in (d/"stdout").read_bytes():
                check(p.poll() is None and time.monotonic()-start<25,"load warmup")
                time.sleep(.025)
        if shutil.which("nvidia-smi",path=basic["PATH"]):
            d=folder/"gpu"
            d.mkdir()
            gpu=launch(d,["nvidia-smi","--query-gpu=timestamp,utilization.gpu,memory.used",
                         "--format=csv,noheader,nounits","-l","1"],d,basic)
            processes.append(gpu)
        gui=launch(folder,["bash","scripts/unified/authoring-slice.sh","gui"],ROOT,basic)
        processes.append(gui)
        with (folder/"samples.jsonl").open("x") as samples:
            while gui.poll() is None:
                elapsed=time.monotonic()-start
                check(elapsed<120 and all(p.poll() is None for p,d in workers),"watchdog")
                if not studio:
                    author=first(folder/"stdout",r"Author (.+)")
                    if author:
                        studio=first(author/"studio.log",r"Studio run (.+)")
                if studio and (studio/"events.jsonl").exists():
                    for line in (studio/"events.jsonl").read_bytes().splitlines(keepends=True)[len(observed):]:
                        if not line.endswith(b"\n"):
                            break
                        item=json.loads(line)
                        pid=item.get("gui_pid",pid)
                        ev=dict(t=elapsed,event=item["event"])
                        if item["event"]=="reply":
                            reply=item["result"]
                            ev.update(action=reply["capability_id"],ticks=item["ticks"],error=reply["error"],
                                      elapsed_ms=reply.get("metrics",{}).get("elapsed_ms"))
                        observed.append(ev)
                print(json.dumps(dict(t=elapsed,gui=sample(pid) if pid else None,
                                      load=[sample(p.pid) for p,d in workers])),file=samples)
                time.sleep(.1)
    finally:
        for p in processes:
            if p.poll() is None:
                os.killpg(p.pid,15)
                try:
                    p.wait(timeout=5)
                except subprocess.TimeoutExpired:
                    os.killpg(p.pid,9)
                    p.wait()
        progress=[dict(exit=p.returncode,last=re.findall(r"completed ([0-9]+)",(d/"stdout").read_text())) for p,d in workers]
        result=dict(exit=gui and gui.returncode,elapsed=time.monotonic()-start,workers=progress,
                    studio=str(studio),events=observed,gpu=gpu and gpu.returncode)
        write(folder/"observed.json",result)
    check(gui.returncode==0 and studio and frozen()==before,"GUI")
    data=rows(studio/"events.jsonl")
    replies=[v for v in data if v["event"]=="reply"]
    check(len(replies)==12 and all(v["ticks"]>0 for v in replies),"ticks")
    check([v["result"]["error"] for v in replies if v["result"]["error"]]==
          ["NOT_OWNER","REVISION_CONFLICT"],"negative")
    check(len([ev for ev in observed if ev["event"]=="reply"])==12,"observed")
    check(all(p["exit"]==-15 and p["last"] for p in progress),"load")
    print(folder.name,studio,digest(studio/"events.jsonl"),"PASS",flush=True)


if __name__=="__main__":
    job=Path(sys.argv[1]).resolve()
    run(job,int(sys.argv[2]),int(sys.argv[3]))
