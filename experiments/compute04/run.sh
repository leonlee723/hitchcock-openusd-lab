#!/bin/bash
set -euo pipefail
x=experiments/compute04
job=$(mktemp -d "$PWD/.lab/compute04/job.XXXXXXXX")
task=${job##*/}
echo "Job $job"
invoke(){
    printf '{"version":"2","request_id":"%s","workspace":"%s","capability_id":"author.%s","parameters":%s}' "$1" "$task" "$1" "$2"|./hitchcock dcc >>"$job/events.jsonl"
}
invoke create '{}'
invoke begin '{"actor":"human","session":"H"}'
invoke edit '{"actor":"human","session":"H","work":0,"prim":"/World/Props/Tile","translation":[0.25,0,0]}'
invoke publish '{"actor":"human","session":"H","work":1,"expected":0}'
invoke read '{}'
bash "$x/python.sh" compute "$job" "$task"
bash "$x/python.sh" verify "$job"
for file in control.usda baked.usdc;do
    bash scripts/unified/tool.sh usdchecker "$job/$file"
done
invoke history '{"revision":1}'
invoke read '{}'
bash "$x/python.sh" negative "$job"
