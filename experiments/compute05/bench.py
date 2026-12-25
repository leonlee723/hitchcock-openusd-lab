"""Three independent processes per kind and budget. No Tf trace."""
from collections import defaultdict
import json
from math import ceil
from pathlib import Path
import sys
from common import SDK, check, digest, invoke, job_dir, python, rows, write
from transfer import compare, validate


def quantiles(data):
    values=sorted(data)
    return [values[ceil(len(values)*q)-1] for q in (.50,.95)]


def main(job: Path):
    validate(job)
    groups=defaultdict(list)
    expected={"repeat":set(),"cold":set(range(9)),"width":{0,1,2,3},"transform":{2},"marker":{8}}
    hashes={w:[digest(job/"plain-steps"/f"{step}-{p}.bin") for p in "AB"]
            for w,step in ((2,"S0"),(3,"S2"))}
    procs=[]
    with (job/"timing.jsonl").open("x") as raw:
        for budget in ("1","4","default"):
            for trial in range(3):
                results={}
                order=["python","plain","graph"]
                for kind in order[trial:]+order[:trial]:
                    tag=f"bench-{budget}-{trial}-{kind}"
                    folder=job/tag
                    if kind=="python":
                        folder.mkdir()
                        python(folder,"call","bench",SDK,budget)
                    else:
                        invoke(job,kind,"bench",tag=tag,threads=budget)
                    process=json.loads((folder/"call.process.json").read_bytes())
                    maps=(folder/("bench.maps" if kind=="python" else "loaded.maps")).read_text()
                    check("/.lab/h/sdk/" not in maps and "libkernel05.so" in maps and
                          ("libusd_execUsd.so" in maps)==(kind=="graph"),"runtime")
                    procs.append(dict(tag=tag,**process))
                    results[kind]=rows(folder/"call.out")
                    check(len(results[kind])==121,tag)
                    for row in results[kind]:
                        print(json.dumps(dict(budget=budget,trial=trial,kind=kind,**row)),file=raw)
                        groups[budget,kind,row["step"]].append(row)
                for oracle,plain,graph in zip(*(results[k] for k in order),strict=True):
                    compare(plain,oracle)
                    compare(graph,oracle)
                    check(oracle["sha256"]==hashes[oracle["inputs"][0]],"ctypes arrays")
                    check(oracle["step"]==plain["step"]==graph["step"],"bench phase")
                    delta={i for i,(a,b) in enumerate(zip(graph["before"],graph["after"])) if b>a and i<10}
                    check(delta==expected[graph["step"]],(trial,graph["step"],delta))
                print(budget,trial,"PASS",flush=True)
    summary=[]
    for (budget,kind,phase),samples in groups.items():
        n=len(samples)
        check(n==(3 if phase=="cold" else 90),"sample count")
        fields={k for k in samples[0] if k.endswith("_us") and
                (n==3 or k not in ("setup_us","plugin_us","build_us"))}
        values={k:[s[k] for s in samples] for k in sorted(fields)}
        summary.append(dict(budget=budget,kind=kind,phase=phase,n=n,
            metrics=values if n==3 else {k:quantiles(v) for k,v in values.items()}))
    write(job/"bench.json",dict(processes=procs,cold="raw",warm="nearest rank p50 p95",summary=summary))


if __name__=="__main__":
    main(job_dir(Path(sys.argv[1]).absolute()))
