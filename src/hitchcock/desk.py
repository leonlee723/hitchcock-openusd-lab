"""Phase 5. In-process agents own intent and approval, never author the USD themselves."""
import json
import os
from pathlib import Path
import sys
from uuid import uuid4

from .agents import as_strands_tool
from .models import internal_model
from .protocol import Failure, artifact, require

DIRECTOR = """You are Hitchcock's assistant director. For a wooden writing desk delegate the user's
original brief verbatim to prop. Do not solve it yourself. Report only verified results in the
user's language. If the tool fails, report the failure without claiming delivery."""

BRIEF = """You are the prop agent for a static walnut writing desk, four legs, one drawer and brass pull.
Choose the necessary tools yourself. Use dimensions in metres. Defaults 1.4, 0.7, 0.76.
Do not invent assets for unsupported requests. The desk plan tool records the dimensions.
The openhands tool provides the exact part plan and generator contract to the coder automatically.
You direct its work. Only the coder writes Python. Its own tests do not establish USD validity.
Acceptance requires independent builds and passing inspections for ALL cases: desk (original),
repeat (same parameters), wide (width +0.20 m). Use case names exactly as listed.
If a candidate fails, decide whether to request a corrected generator from openhands, giving
specific feedback. A replacement invalidates all prior builds. Budget: two coding calls total.
Do not repeat successful work. Finish after all cases pass or explain why you cannot deliver."""

PLAN = """Local metres Y up, ground Y=0, front +Z. One /Desk Xform defaultPrim.
All components are axis-aligned UsdGeom.Cube size 1, translate then scale by full dimensions.
Let w,d,h = width,depth,height. Centers and full sizes in XYZ. Stable paths relative to /Desk:
Top (0,h-.02,0) size (w,.04,d).
Legs/FL,FR,BL,BR at x=+-(w/2-.065), z=+-(d/2-.065), y=(h-.04)/2,
L negative X, F positive Z. size (.055,h-.04,.055).
Frame/Back (0,h-.10,-d/2+.065) size (w-.185,.12,.03).
Frame/Left,Right (+-(w/2-.065),h-.10,0) size (.03,.12,d-.185).
Drawer/Front (0,h-.105,d/2-.045) size (w-.21,.11,.02).
Drawer/Bottom (0,h-.144,.045) size (w-.24,.012,d-.20).
Drawer/Left,Right (+-(w/2-.127),h-.098,.045) size (.014,.08,d-.20).
Drawer/Back (0,h-.098,-d/2+.152) size (w-.268,.08,.014).
Drawer/Pull (0,h-.105,d/2-.0225) size (.15,.018,.025).
Looks/Wood UsdShade.Material diffuseColor (.31,.115,.045), roughness .38.
Looks/Brass diffuseColor (.65,.36,.10), roughness .26, metallic .85 only on Pull.
Use UsdPreviewSurface shaders with connected surface outputs and explicitly call
UsdShade.MaterialBindingAPI.Apply(cube.GetPrim()).Bind(material) for each Cube.
Declare shader.CreateOutput("surface", Sdf.ValueTypeNames.Token) before connecting it.
No external assets, animation or other geometry. 24 fps and timeCodesPerSecond. Single self-contained USDA."""

PROGRAM = """Generate an actual parameterized OpenUSD Python generator. In solution.py define
layout(width, depth, height) as a pure Python function computing the parts below, and
build(width, depth, height, output) that uses layout to write to output (string path) via pxr.
Import pxr ONLY inside build. No execution on import. Worker has no pxr, so test_solution.py
must use unittest on layout math, counts and width changes only. A separate USD host runs build.
Use only standard library and pxr. Use Gf.Vec3d for translate, Vec3f for scale and colors.
Set /Desk as stage defaultPrim and save the root layer. Explicitly set
UsdGeom.SetStageMetersPerUnit(stage, 1.0), UsdGeom.SetStageUpAxis(stage, UsdGeom.Tokens.y),
stage.SetFramesPerSecond(24), stage.SetTimeCodesPerSecond(24), and cube.CreateSizeAttr(1.0) on EVERY cube.
"""


def identity():
    return dict(pid=os.getpid(), python=sys.executable, prefix=sys.prefix)


def save(path: Path, data) -> None:
    path.write_text(json.dumps(data, indent=2, ensure_ascii=False, allow_nan=False) + "\n")


async def run_loop(agent, task, turns):
    try:
        result = await agent.invoke_async(task, limits={"turns": turns})
        require(result.stop_reason == "end_turn", "AGENT_INCOMPLETE")
        return str(result).strip()
    except Failure:
        raise
    except Exception as exc:
        raise Failure("MODEL_FAILED", "Agent inference failed", reason=type(exc).__name__) from exc


def dimensions(text: str):
    try:
        data = json.loads(text.removeprefix("```json").removesuffix("```"))
    except ValueError:
        raise Failure("INVALID_BRIEF", "Expected a desk specification") from None
    limits = {"width": (1, 2), "depth": (.55, .95), "height": (.70, .85)}
    require(isinstance(data, dict) and data.keys() == limits.keys(), "INVALID_BRIEF")
    for name, (low, high) in limits.items():
        require(type(data[name]) in (float, int) and low <= data[name] <= high, "INVALID_BRIEF")
    return data


def compare_width(directory: Path) -> dict:
    def measure(case):
        report = json.loads((directory / f"{case}.validation.json").read_text())
        require(report["status"] == "PASS", "INVALID_REPORT")
        return {key: part["bounds"] for key, part in report["measurements"].items()}

    base, wide = measure("desk"), measure("wide")
    changes = {}
    for key, delta in (("Top", .20), ("Legs/FL", -.10), ("Legs/FR", .10),
                       ("Legs/BL", -.10), ("Legs/BR", .10), ("Drawer/Front", .20)):
        def value(parts):
            box = parts["/Desk/" + key]
            return (box[0] + box[3]) / 2 if key.startswith("Legs/") else box[3] - box[0]

        before, after = value(base), value(wide)
        require(abs(after - before - delta) <= 1e-5, "WIDTH_MISMATCH")
        changes[key] = dict(before=before, after=after, expected_delta=delta)
    return dict(rebuild_identical=True, changes=changes)


class Director:
    def __init__(self, registry):
        self.registry = registry

    async def __call__(self, request, directory, emit):
        task = request["input"]["task"]
        task_id = request["task_id"]
        require(not any(directory.iterdir()), "TASK_EXISTS")
        metadata = dict(**identity(), request_id=request["request_id"], task=task)
        emit("director", metadata)
        results = []

        def accepted(result):
            results.append(result)
            output = result["output"]
            return dict(status=output["status"], parameters=output["parameters"],
                        files=[ref["path"] for ref in result["artifacts"]])

        tool = as_strands_tool(self.registry, "prop", caller="director", task_id=task_id,
                               on_event=lambda event: emit("prop", event), on_result=accepted)
        from strands import Agent
        from strands.tools.executors import SequentialToolExecutor

        model = internal_model("director")
        try:
            director = Agent(name="director", model=model, system_prompt=DIRECTOR, tools=[tool],
                             tool_executor=SequentialToolExecutor(), callback_handler=None)
            summary = await run_loop(director, task, turns=4)
        finally:
            await model.client.aclose()
        require(len(results) == 1, "DELEGATION_FAILED")
        result = results[0]
        save(directory / "director.json", dict(**metadata, prop_request=result["request_id"], summary=summary))
        return dict(output_schema="desk.result.v1", output=dict(**result["output"], director=identity(),
                    summary=summary), artifacts=result["artifacts"] + [artifact(directory, task_id, "director.json")])


class Prop:
    def __init__(self, registry):
        self.registry = registry

    async def __call__(self, request, directory, emit):
        task_id = request["task_id"]
        task = request["input"]["task"]
        require(not any(directory.iterdir()), "TASK_EXISTS")
        trace = directory / "trace.jsonl"
        try:
            trace.touch(exist_ok=False)
        except FileExistsError:
            raise Failure("TASK_EXISTS", "Task already claimed") from None

        def record(kind, payload):
            with trace.open("a") as stream:
                stream.write(json.dumps(dict(type=kind, payload=payload), ensure_ascii=False) + "\n")
            emit(kind, payload)

        record("prop.started", dict(**identity(), task_id=task_id, request_id=request["request_id"]))
        from strands import Agent
        from strands.tools.executors import SequentialToolExecutor
        from .desk_tools import tools_for

        job = DeskJob(self.registry, directory, task_id, task, record)
        model = internal_model("prop")
        try:
            prop = Agent(name="prop", model=model, system_prompt=BRIEF, tools=tools_for(job),
                         tool_executor=SequentialToolExecutor(), callback_handler=None)
            await run_loop(prop, task, turns=20)
            return job.publish()
        except Failure as exc:
            record("failed", dict(code=exc.code, request_id=exc.request_id))
            raise
        finally:
            await model.client.aclose()


class DeskJob:
    """Request-local capabilities and acceptance criteria. Only the agent chooses actions."""
    cases = ("desk", "repeat", "wide")

    def __init__(self, registry, directory: Path, task_id: str, task: str, record):
        self.registry, self.directory = registry, directory
        self.task_id, self.task, self.record = task_id, task, record
        self.params = None
        self.child = None
        self.attempts = 0
        self.built = {}
        self.validated = set()
        self.error = None

    def plan(self, width, depth, height):
        require(self.params is None, "PLAN_ALREADY_SET")
        params = dimensions(json.dumps(dict(width=width, depth=depth, height=height)))
        save(self.directory / "spec.json", dict(task=self.task, task_id=self.task_id, asset="/Desk",
             project=None, scene=None, shot=None, unit="m", tolerance=1e-5, parameters=params, plan=PLAN))
        self.params = params
        self.record("planned", params)
        return dict(parameters=params, cases=self.cases)

    def archive(self):
        rejected = self.directory / "rejected-1"
        rejected.mkdir()
        names = ["solution.py", "test_solution.py"]
        names += [case + suffix for case in self.cases for suffix in
                  (".json", ".usda", ".validation.json", "-build", "-validate")]
        for name in names:
            path = self.directory / name
            if path.exists():
                path.rename(rejected / name)
        self.child = None
        self.built.clear()
        self.validated.clear()
        self.error = None

    async def code(self, instructions: str):
        require(self.params is not None, "MISSING_PLAN")
        require(self.attempts < 2, "CODING_BUDGET_EXHAUSTED")
        require(isinstance(instructions, str) and 0 < len(instructions.strip()) <= 900, "INVALID_INPUT")
        if self.attempts:
            self.archive()
        self.attempts += 1
        child = "code-" + uuid4().hex
        self.record("delegate", dict(agent="openhands", task_id=child, attempt=self.attempts))
        prompt = PROGRAM + PLAN + "\nProp instructions: " + instructions
        result = await self.registry.invoke("openhands", prompt, caller="prop", task_id=child,
                                            on_event=lambda event: self.record("coding", event))
        require(result["output"]["pid"] != os.getpid(), "INVALID_BINDING")
        self.record("coded", result)
        source = self.directory.parent / child
        for ref in result["artifacts"]:
            require(ref == artifact(source, child, ref["path"]), "BAD_ARTIFACT")
            (self.directory / ref["path"]).write_bytes((source / ref["path"]).read_bytes())
        self.child = child
        return dict(status="coded", remaining_attempts=2-self.attempts, layout_tests="passed")

    def parameters(self, case):
        if case == "wide":
            return dict(self.params, width=round(self.params["width"] + .20, 6))
        return self.params

    async def usd(self, service, case):
        require(service in ("usd.build", "usd.validate") and service in
                self.registry.info("prop")["tools"], "FORBIDDEN")
        require(case in self.cases, "INVALID_CASE")
        require(self.child is not None, "MISSING_GENERATOR")
        require(self.error is None, "CANDIDATE_REJECTED")
        if service == "usd.build":
            require(case not in self.built, "ALREADY_BUILT")
            save(self.directory / f"{case}.json", self.parameters(case))
        else:
            require(case in self.built, "MISSING_BUILD")
            require(case not in self.validated, "ALREADY_VALIDATED")
            require(self.built[case] == artifact(self.directory, self.task_id, case+".usda"), "BAD_ARTIFACT")
        try:
            response = await self.registry.invocation.invoke(service, {"case": case}, task_id=self.task_id,
                on_event=lambda event: self.record("usd", event))
        except Failure as exc:
            if exc.code not in ("USD_EXECUTION_FAILED", "USD_VALIDATION_FAILED"):
                raise
            reason = exc.code
            if exc.code == "USD_VALIDATION_FAILED":
                report = json.loads((self.directory / f"{case}.validation.json").read_text())
                reason = json.dumps(report["errors"][:2])
            elif service == "usd.build":
                lines = (self.directory / f"{case}-build/stderr.log").read_text(errors="replace").splitlines()
                if lines:
                    reason = lines[-1]
            self.error = dict(status="rejected", case=case, reason=reason[:600], remaining_attempts=2-self.attempts)
            self.record("rejected", self.error)
            return self.error
        self.record(service, response)
        if service == "usd.build":
            self.built[case] = response["artifacts"][0]
        else:
            self.validated.add(case)
        return dict(case=case, status="built" if service == "usd.build" else "validated",
                    built=sorted(self.built), validated=sorted(self.validated))

    def publish(self):
        require(not self.error and self.validated == set(self.cases), "INCOMPLETE_ASSET")
        directory, task_id = self.directory, self.task_id
        for case, ref in self.built.items():
            require(ref == artifact(directory, task_id, case+".usda"), "BAD_ARTIFACT")
        require((directory / "desk.usda").read_bytes() == (directory / "repeat.usda").read_bytes(),
                "NONDETERMINISTIC")
        changes = compare_width(directory)
        save(directory / "comparison.json", changes)
        self.record("approved", changes)
        names = ["spec.json", "comparison.json", "solution.py", "test_solution.py", "trace.jsonl"]
        names += [f"{case}.{suffix}" for case in self.cases for suffix in ("json", "usda", "validation.json")]
        refs = [artifact(directory, task_id, name) for name in names]
        save(directory / "manifest.json", refs)
        return dict(output_schema="desk.result.v1", output=dict(status="PASS", asset="desk.usda",
                    prop=identity(), coding_task=self.child, parameters=self.params,
                    width_variant=self.parameters("wide")),
                    artifacts=refs + [artifact(directory, task_id, "manifest.json")])
