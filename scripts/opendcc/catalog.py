"""Read a frozen Blender registry and its gap index. Never import the source SDK."""
from collections import Counter
import hashlib
import json
from pathlib import Path
import re
import sys

import yaml

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "docs/sdk"
SOURCE = Path(sys.argv[1]).resolve()
REGISTRY = SOURCE / "docs/sdk/CAPABILITY_REGISTRY.yaml"
GAP = SOURCE / "benchmarks/aged-sofa/reports/OPENUSD_GAP_ANALYSIS.md"


def strategy(row: dict) -> str:
    if row["implementation"] == "case":
        return "defer"
    if row["backend"] == "portable":
        return "portable reuse"
    key = row["capability_id"]
    if key in {"geo.deform.lattice", "mat.graph.portable", "geo.surface.subdiv",
               "mat.graph.weave", "mat.graph.cloth", "sim.rigid.contact"}:
        return "OpenDCC reuse candidate"
    if key.startswith(("sim.cloth", "geo.curve.transport", "geo.binding", "qa.image")):
        return "independent compute"
    if key.startswith(("io.usd.", "geo.mesh.", "geo.curve.", "mat.", "camera.", "env.",
                       "scene.", "geo.field.", "qa.mesh.", "render.job.configure")):
        return "USD adapter"
    return "defer"


def generate() -> None:
    source = yaml.safe_load(REGISTRY.read_text())
    rows = source["capabilities"]
    ids = [r["capability_id"] for r in rows]
    if len(set(ids)) != len(rows) or any(not r["interface_version"] for r in rows if r["implementation"] == "implemented"):
        raise ValueError("duplicate ID or missing version")
    gaps = {}
    for num, label, keys in re.findall(r"^\|(\d+)\|([^|]+)\|([^|]+)\|", GAP.read_text(), re.M):
        values = [s.strip() for s in keys.split(",")]
        if set(values) - set(ids) or num in gaps:
            raise ValueError((num, values))
        gaps[num] = dict(label=label, ids=values)
    lines = ["# OpenUSD 迁移矩阵", "", "原验证仅指源项目。所有行 USD 验证均为 NOT_RUN，禁止直接暴露。",
             "", "|ID|接口|原后端|原验证|Gap|迁移|", "|---|---|---|---|---|---|"]
    for r in rows:
        key = r["capability_id"]
        refs = [n for n, gap in gaps.items() if key in gap["ids"]]
        if set(map(str, r["openusd"]["references"])) != set(refs):
            raise ValueError((key, refs, r["openusd"]))
        if r["implementation"] == "implemented" and not (SOURCE / r["source"]).is_file():
            raise FileNotFoundError(r["source"])
        r.update(migration=strategy(r), usd_verification="NOT_RUN", readiness="closed",
                 exposure="catalog", open_for_agent=False)
        lines.append(f"|{key}|{r['interface_version'] or '—'}|{r['backend'] or '—'}|{r['verification']}|"
                     f"{','.join(refs)}|{r['migration']}|")
    source["gap_index"] = gaps
    source["source_sha256"] = {p.name: hashlib.sha256(p.read_bytes()).hexdigest()
                               for p in [REGISTRY, GAP]}
    for name, data in [("CAPABILITY_REGISTRY.yaml", json.dumps(source, ensure_ascii=False, indent=2)),
                       ("OPENUSD_MIGRATION_MATRIX.md", "\n".join(lines))]:
        path = OUT / name
        if "--check" in sys.argv:
            if path.read_text() != data + "\n":
                raise ValueError(name)
        else:
            path.write_text(data + "\n")
    print(len(rows), "capabilities", len(gaps), "gaps")
    for fields in [("implementation", "backend"), ("migration",)]:
        print(Counter(tuple(r[k] for k in fields) for r in rows))


if __name__ == "__main__":
    generate()
