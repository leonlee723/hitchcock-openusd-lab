"""Join measured tracing intervals to separately observed callback deltas."""
from pathlib import Path
import json
import sys
from common import check, rows, job_dir
from transfer import compare


def inspect(job: Path, mode: str):
    folder=job/("graph-"+mode)
    events=json.loads((folder/"trace.json").read_bytes())["traceEvents"]
    markers=[e for e in events if e["name"] in {f"S{i}" for i in range(9)}]
    expected=rows(job/"checked.jsonl")[:13]
    actual=rows(folder/"call.out")
    proc=json.loads((folder/"call.process.json").read_bytes())
    check(len(markers)==2*len(expected),"scopes")
    edits=["cold","none","A.width","A.xform","Marker.weight","Marker.unused","A.height","restore","none"]
    for i,(row,want) in enumerate(zip(actual,expected,strict=True)):
        start,end=markers[2*i:2*i+2]
        check(start["name"]==end["name"]==row["step"]==want["actual"]["step"]
              and start["ph"]=="B" and end["ph"]=="E","step")
        compare(row,want["expected"])
        delta=[b-a for a,b in zip(row["before"],row["after"])]
        check(delta==want["delta"] and proc["pid"]==row["pid"],"trace parity")
        calls=[e["name"].split("__::")[-1] for e in events
               if e["ph"] in ("X","B") and start["ts"]<=e["ts"]<end["ts"]]
        counters={key:calls.count(key) for key in ("ExecUsdSystem::PrepareRequest",
              "ExecUsd_RequestImpl::Compile","VdfScheduler::Schedule","ExecUsdSystem::Compute")}
        check(counters["ExecUsdSystem::Compute"]==1,"trace coverage")
        print(json.dumps(want|dict(mode=mode,stage_id=row["pid"],actual=row,delta=delta,
              exit=proc["exit"],edit=edits[min(i,8)],timeCode="Default",trace=counters)))


if __name__=="__main__":
    folder=job_dir(Path(sys.argv[1]).absolute())
    for mode in ("trace","stable"):
        inspect(folder,mode)
