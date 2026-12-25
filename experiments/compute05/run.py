"""Fresh experiment per invocation. No project writes or general dispatch."""
import json
import resource
import subprocess
import sys
from common import (W, ROOT, SDK, BASE, PROJECT, OLD, check, digest, local, write, ref,
                    python, process, invoke, fresh, frozen, rows)
from transfer import stale, verify_events, validate
from identity import identity, loaded
import negative


def current():
    req=dict(workspace=PROJECT,request_id="snapshot",version="2",capability_id="author.read",parameters={})
    reply=json.loads(subprocess.check_output([ROOT/"hitchcock","dcc"],input=json.dumps(req).encode(),
                     env={"PATH":"/usr/bin:/bin","HOME":str(W)}))
    check(reply["ok"] and reply["output"]["build_id"]==OLD,"authority")
    data=reply["output"]
    return dict(project=PROJECT,revision=data["current"],build_id=data["build_id"],
                closure={a["path"]:a["sha256"] for a in reply["artifacts"]})


def main():
    resource.setrlimit(resource.RLIMIT_CORE,(0,0))
    job=fresh()
    print(job,flush=True)
    before=frozen()
    python(job,"source","source")
    python(job,"oracle","oracle")
    invoke(job,"plain","steps")
    for mode in ("steps","trace","stable","cold","time","structure"):
        invoke(job,"graph",mode)
    invoke(job,"graph","cold","r0.usda","prior")
    invoke(job,"direct","test")
    meta=verify_events(job)
    stale(job,current())
    negative.run(job)
    python(job,"writer","write")
    assets={s:ref(job,s+".usdc","UsdGeomMesh/v1") for s in ("S0","S2","S3")}
    check(all(a["size"]>65536 for a in assets.values()),"expected large asset")
    write(job/"assets.json",assets)
    for runtime,sdk in (("base",BASE),("candidate",SDK)):
        python(job,runtime,runtime,sdk)
        for step in assets:
            process(job,runtime+"-"+step,[sdk/"bin/usdchecker",job/(step+".usdc")],sdk)
    for left,right in zip(rows(job/"base.out"),rows(job/"candidate.out"),strict=True):
        check(left["export"]==right["export"] and left["extent"]==right["extent"],"serialization")
    loaded(job)
    validate(job)
    check(before==frozen(),"source changed")
    meta.update(status="dual read and checker PASS",review_status="UNPUBLISHED",
                parameters=dict(level=6,boundary="EDGE_ONLY",units="m",up="Y",precision="float32",
                algorithm="OpenSubdiv 3.6.1 Catmark",seed=None),assets=assets,components=identity()["parts"])
    write(job/"manifest.json",meta)
    print("PASS",job.name)


if __name__=="__main__":
    main()
