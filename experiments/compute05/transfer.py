"""Small manifests and immutable local buffers. No public capability or publisher."""
from pathlib import Path
import json
import tempfile
from common import (W, SOURCE, OLD, PROJECT, check, check_ref, digest, job_dir, key,
                    local, rows, frozen, ref, write)
from identity import identity
from mesh import decode


def compare(actual, expected):
    # These inputs and extrema are exactly representable binary fractions.
    for name in ("A","B","marker"):
        check(actual[name]==expected[name],(name,actual["step"],"oracle mismatch"))


def prepare(job: Path):
    job_dir(job)
    original=frozen()
    info=identity()
    fixtures=[]
    for r in (0,1):
        data=json.loads(local(job,f"r{r}.json").read_bytes())
        source=data["source"]
        check(data["project_hashes"]==original and data["fixture"]==digest(local(job,f"r{r}.usda")) and
              source["revision"]==r and source["project"]==PROJECT and source["sdk"]==OLD and
              all(original[n]==h for n,h in source["closure"].items()),"input provenance")
        fixtures.append(data)
    return dict(run_id=job.name,source=fixtures[1],runtime=info["runtime"],algorithm=info["backend"],
                status="validated intermediate",published=False)


def verify_events(job: Path):
    expected=rows(job/"oracle.out")
    plain=rows(job/"plain-steps/call.out")
    graph=rows(job/"graph-steps/call.out")
    check(len(plain)==9 and len(graph)==13 and len(expected)==13,"step count")
    expected_sets=[set(range(9)),set(),{0,1,2,3},{2},{8},set(),{0,1,2,3},{0,1,2,3,8},set()]
    names=["A.points","A.local","A.world","A.far","B.points","B.local","B.world","B.far","Marker"]
    meta=prepare(job)
    frames={}
    events=[]
    def verify(row,expected_row,keys,run):
        compare(row,expected_row)
        delta=[v-u for u,v in zip(row["before"],row["after"])]
        check(len(delta)==12 and not delta[9] and all(x>=0 for x in delta),"callback errors")
        active={i for i,v in enumerate(delta[:9]) if v}
        item=dict(run_id=job.name,stage_id=row["pid"],request_id=row["request"],
                  input_version=run,expected=expected_row,actual=row,delta=delta,
                  expected_keys=sorted(keys),active=[names[i] for i in sorted(active)],
                  runtime=meta["runtime"])
        events.append(item)
        with (job/"checked.jsonl").open("a") as out:
            print(json.dumps(item),file=out)
        check(active==keys,(row["step"],"expected",keys,"actual",active))
    for index,row in enumerate(graph):
        i=min(index,8)
        step=f"S{i}"
        check(row["step"]==plain[i]["step"]==expected[i]["step"]==step and
              row["pid"]==graph[0]["pid"] and row["request"]==1,"lifetime")
        compare(plain[i],expected[i])
        verify(row,expected[i],expected_sets[i],"r1/"+step)
        if index>8:
            continue
        inputs=expected[i]["inputs"]
        for prim,width,height,levels in (("A",inputs[0],inputs[1],6),("B",1.,.5,1)):
            name=step+"-"+prim+".bin"
            f=local(job/"graph-steps",name)
            check(digest(f)==digest(local(job/"plain-steps",name)),"ordinary/graph arrays")
            _,_,summary=decode(f,width,height,levels)
            if prim=="A":
                frames[step]=dict(inputs=inputs,geometry=summary,file=ref(job/"graph-steps",name))
    cold,=rows(job/"graph-cold/call.out")
    check(cold["pid"]!=graph[0]["pid"],"fresh process")
    verify(cold,expected[0],expected_sets[0],"r1/reopen")
    check(digest(job/"graph-cold/S9-A.bin")==frames["S0"]["file"]["sha256"],"cold bytes")
    times=rows(job/"graph-time/call.out")
    check(len(times)==4,"time")
    for i,(row,oracle,keys) in enumerate(zip(times,expected[9:],[expected_sets[0],{0,1,2,3},{0,1,2,3},set()])):
        verify(row,oracle,keys,"time/"+str(i))
    first,expired,last=rows(job/"graph-structure/call.out")
    check(not expired["valid"] and last["request"]==2,"expiration")
    compare(first,expected[0])
    compare(last,expected[0])
    meta["frames"]=frames
    write(job/"intermediate.json",meta)
    return meta


def validate(job: Path):
    data=json.loads(local(job,"intermediate.json").read_bytes())
    info=prepare(job)
    check({k:v for k,v in data.items() if k!="frames"}==info,"backend or source mismatch")
    oracle=rows(local(job,"oracle.out"))
    for i in range(9):
        step=f"S{i}"
        row=data["frames"][step]
        check(row["inputs"]==oracle[i]["inputs"],"parameters")
        check_ref(job/"graph-steps",row["file"],step+"-A.bin")
    return data


def fresh_revision(source: dict, current: dict):
    check(source["project"]==current["project"] and source["revision"]==current["revision"] and
          source["closure"]==current["closure"] and source["sdk"]==current["build_id"],"stale revision")


def stale(job: Path, current: dict):
    for r in (0,1):
        record=json.loads(local(job,f"r{r}.json").read_bytes())
        source=record["source"]
        folder=job/("prior" if r==0 else "graph-cold")
        result,=rows(folder/"call.out")
        transform=source["transform"][3][0]
        check(result["A"]["world"][0][0]==transform-1,"snapshot transform")
        buf=ref(folder,"S9-A.bin")
        try:
            fresh_revision(source,current)
            state="current"
        except ValueError:
            state="STALE"
        check((state=="STALE")==(r==0),"revision decision")
        write(job/f"result-r{r}.json",dict(run_id=job.name,source=source,output=buf,status=state,
              world=result["A"]["world"],snapshot=record["fixture"],published=False,
              runtime=identity()["runtime"],algorithm=identity()["backend"],folder=folder.name))
    check(digest(job/"prior/S9-A.bin")==digest(job/"graph-cold/S9-A.bin"),"local invariant")
