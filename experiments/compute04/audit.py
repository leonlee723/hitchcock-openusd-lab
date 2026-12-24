"""Produce a join by historical ID, never an executable capability registry."""
import ast
from functools import lru_cache
from hashlib import sha256
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[2]
LAB = ROOT.parent / "hitchcock-blender-lab"
DOC = ROOT/"docs/sdk"
REG = DOC/"CAPABILITY_REGISTRY.yaml"
OUT = DOC/"COMPUTE_EVIDENCE.json"

# Family names resolve to decisions, exact source paths, remaining tests and gates in COMPUTE_DECISIONS.md.
GROUPS = {
    "assembly": "scene.asset.assemble scene.asset.assembly scene.layout.sofa",
    "form": "geo.contour.round geo.curve.cubic geo.surface.loft geo.surface.revolve geo.surface.padded geo.curve.sweep geo.core.form",
    "seam": "geo.mesh.refine geo.curve.stitch geo.curve.transport geo.binding.remap geo.seam.bind",
    "field": "geo.field.fade geo.field.pressure geo.field.fold geo.field.apply geo.deform.lattice geo.history.settle",
    "mesh": "geo.mesh.create qa.mesh.inspect io.usd.mesh io.usd.primvars qa.data.compare",
    "subdiv": "geo.surface.subdiv",
    "uv": "mat.uv.rotate mat.uv.project mat.panel.unwrap geo.uv.metrics",
    "shade": "mat.binding.sofa io.usd.shade mat.surface.bind_pair mat.graph.portable",
    "cloth": "mat.params.fabric mat.graph.weave mat.graph.cloth mat.graph.attributes mat.pattern.wood mat.pattern.yarn mat.surface.displace mat.yarn.offset",
    "wear": "mat.aging.state mat.aging.exposure mat.aging.spill mat.aging.masks mat.aging.surface mat.history.fields mat.surface.patina mat.damage.edge geo.aging.fibers",
    "damage": "geo.damage.seam geo.damage.tear geo.damage.stitch_break geo.damage.loose_fiber geo.damage.fray geo.damage.layer_exposure",
    "asset": "scene.version.manifest scene.project.load scene.asset.publish scene.asset.resolve scene.graph.validate mat.source.verify",
    "shot": "scene.shot.compose scene.shot.publish scene.shot.lock scene.link.build scene.shot.stage",
    "set": "env.panel.build env.layout.scatter camera.lens.create camera.studio.pose camera.light.group env.studio.world geo.history.tree",
    "review": "qa.scene.explode qa.image.render qa.image.temporal qa.image.feedback qa.image.critique render.quality.capture",
    "render": "render.job.configure render.job.optix render.sequence.run render.shot.run render.mode.diagnostic render.job.cpu",
    "motion": "sim.cloth.solve sim.rigid.contact sim.cloth.relax anim.keys.evaluate anim.motion.retarget char.rig.skeleton char.skin.weights fx.volume.smoke fx.particle.emit",
}
PROBES = {
    "C42+C49": "geo.mesh.create qa.mesh.inspect io.usd.mesh io.usd.primvars",
    "C45": "geo.surface.subdiv",
    "C42+C48a": "mat.binding.sofa io.usd.shade",
    "C47+C48": "mat.graph.portable",
    "C49+C50": "scene.version.manifest scene.asset.resolve",
}
TESTS = {"test_"+name for name in "sections properties seam fields material compare".split()}


def invert(groups: dict) -> dict:
    result = {}
    for family, ids in groups.items():
        for key in ids.split():
            assert key not in result, key
            result[key] = family
    return result


@lru_cache(None)
def functions(name: str) -> dict:
    path = LAB/name
    assert path.resolve().is_relative_to(LAB)
    return {node.name:node.lineno for node in ast.walk(ast.parse(path.read_bytes()))
            if isinstance(node,ast.FunctionDef)}


def digest(path: Path) -> str:
    return sha256(path.read_bytes()).hexdigest()


def generate() -> dict:
    registry = json.loads(REG.read_bytes())
    groups, probes = invert(GROUPS), invert(PROBES)
    paths = {LAB/"pyproject.toml",LAB/"src/hitchcock_blender_lab/dcc/__init__.py"}
    paths.update((LAB/"docs/sdk").glob("*.md"))
    paths.update((LAB/"benchmarks/aged-sofa/reports").glob("PHASE*md"))
    paths.add(LAB/"benchmarks/aged-sofa/phase3/fabric.json")
    for name,h in registry["source_sha256"].items():
        p = LAB/("docs/sdk" if name.endswith(".yaml") else "benchmarks/aged-sofa/reports")/name
        assert digest(p)==h
        paths.add(p)
    rows = {}
    for c in registry["capabilities"]:
        key = c["capability_id"]
        assert key not in rows and not c["open_for_agent"]
        refs = c["openusd"]["references"]
        assert sorted(refs)==sorted(int(i) for i,g in registry["gap_index"].items() if key in g["ids"])
        row = dict(decision=groups[key], gaps=refs, component=probes.get(key),
                   usd_scope="PARTIAL" if key in probes else "NOT_RUN", equivalence="NOT_RUN")
        if c["source"]:
            paths.add(LAB/c["source"])
            row["line"] = functions(c["source"])[c["entry"]]
            row["test_lines"] = []
            for spec in c["tests"]:
                path, fn = spec.split(":")
                paths.add(LAB/path)
                row["test_lines"].append(functions(path)[fn])
                if path=="tests/test_sdk.py" and fn in TESTS:
                    row["source_replay"]=fn
        else:
            assert c["implementation"] in ("research","gap")
        rows[key]=row
    assert rows.keys()==groups.keys() and probes.keys()<=rows.keys()
    return dict(registry_sha256=digest(REG), source="../hitchcock-blender-lab",
                source_files={str(p.relative_to(LAB)):digest(p) for p in sorted(paths)}, evidence=rows)


if __name__=="__main__":
    data = json.dumps(generate(),ensure_ascii=False,indent=2)+"\n"
    if sys.argv[1:]==["--check"]:
        assert OUT.read_text()==data, "source or decisions changed"
    elif not sys.argv[1:]:
        OUT.write_text(data)
    else:
        raise SystemExit("usage: audit.py [--check]")
    print(len(json.loads(data)["evidence"]), "checked IDs",digest(OUT))
