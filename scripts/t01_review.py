"""Package sealed results for local blind review without altering image bytes."""
from base64 import b64encode
from datetime import datetime
import hashlib
import json
from pathlib import Path
import random

TASK = Path("benchmarks/domain_coding/T01")
RUNS = TASK / "DC-00"
OUT = Path("reports/phase00/t01")


def digest(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def record(i: int) -> dict:
    run = RUNS / str(i)
    src = run / "attempt1"
    case = OUT / str(i)
    results = json.loads((case/"validation.json").read_text())
    assert len(results) == 6 and all(v["structural"] == "PASS" for v in results.values())
    assert digest(src/"parameters.json") == digest(TASK/"input/parameters.json")
    assert digest(src/"asset.usda") == results["default"]["sha256"] == results["repeat"]["sha256"]
    assert (src/"exit_code.txt").read_text().strip() == "0"
    start = datetime.fromisoformat((run/"start").read_text().strip())
    end = datetime.fromisoformat((src/"end.txt").read_text().strip())
    frames = sorted(case.glob("*/*.png"))
    assert len(frames) == 6
    return dict(id="DC-00/T01", run=i, phase="00", task_id="T01", dc_group="DC-00",
                status="PARTIAL", hypothesis="Native authoring of an editable desk",
                **{k:v for k,v in json.loads((RUNS/"session.json").read_text()).items()
                   if k not in ("date","client","limitations")}, model=None, review_model=None,
                prompt_path=str(TASK/"input/prompt.txt"), versions_report="VERSIONS.md",
                input_hash=digest(TASK/"freeze/manifest.sha256"), output_hash=digest(src/"asset.usda"),
                validation_version=digest(TASK/"evaluation/validate.py"),
                allowed_dependencies=["stdlib", "pxr"], commands=[(src/"command.txt").read_text().strip()],
                generator_lines=len((src/"generator.py").read_text().splitlines()),
                generator_hash=digest(src/"generator.py"), first_execution=True,
                first_attempt_pass=None, final_pass=None, structural="PASS", visual="NOT_RUN",
                acceptance="freeze/protocol.json", api_error_count=0, error_codes=[], repair_count=0,
                feedback_rounds=0, human_interventions=0, unintended_changes=0,
                knowledge_pack_commit=None, skill_commit=None, external_asset_approval=False,
                elapsed_seconds=None, supervisor_start_to_exit_upper_seconds=(end-start).total_seconds(),
                logs=[str(src), str(case/"validation.json")], visual_evidence=[str(f) for f in frames],
                limitations="Outer tools not physically restricted. Model and exact dispatch time unavailable.")


def main() -> None:
    records = [record(i) for i in range(1,4)]
    (OUT/"records.json").write_text(json.dumps(records, indent=2))
    order = [1,2,3]
    random.Random(20261217).shuffle(order)
    html = """<!doctype html><html lang="zh"><meta charset="utf-8">
<title>T01 · 盲评</title><style>
body{background:#171b20;color:#f3f4f7;font:16px/1.6 system-ui;max-width:1400px;margin:3% auto;padding:0 2%}
section{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(320px,100%),1fr));gap:16px}
img{width:100%;display:block;background:#101317}label{display:block;padding:8px;background:#252b32}
select,button{padding:6px;font:inherit}h2{margin-top:2em;border-top:1px solid #667;padding-top:12px}
textarea{width:100%;height:8em}p{color:#c6d6e4}</style>
<h1>T01 · 书桌白模盲评</h1>
<p>每组先看默认尺寸，再看组合尺寸。请检查是否完整入画、桌腿与桌面接触是否自然，以及是否有穿插或破面。
每图 1–5 分，3 分表示可辨认且无明显缺陷。任一图低于 3 分或有明确缺陷，请在回复中说明。所有选择只在本页内处理。</p>"""
    for label, i in zip("ABC",order):
        html += f"<h2>样本 {label}</h2>"
        for case, title in [("default","默认尺寸"),("combined","组合尺寸")]:
            html += f"<h3>{title}</h3><section>"
            for view, name in [("front","正面"),("side","侧面"),("perspective","透视")]:
                data = b64encode((OUT/str(i)/case/(view+".png")).read_bytes()).decode()
                html += f'<label><img alt="{name}" src="data:image/png;base64,{data}">{name} <select data-id="{label} {title} {name}"><option value="">待评</option>'
                html += "".join(f"<option>{n}</option>" for n in range(1,6))+"</select></label>"
            html += "</section>"
    html += """<h2>评审结果</h2><p>复制下面的分数回复，并注明是否存在明确缺陷。刷新页面会清空选择。</p>
<textarea readonly id="scores"></textarea><script>
document.onchange=()=>document.getElementById('scores').value=Array.from(document.querySelectorAll('select'),s=>s.dataset.id+' '+(s.value||'待评')).join(' / ')
</script></html>"""
    (OUT/"review.html").write_text(html)
    (OUT/"review-key.json").write_text(json.dumps(dict(zip("ABC",order))))


if __name__ == "__main__":
    main()
