"""Automated Studio adapter. Only native stage operations run on the event thread."""
import os
from pathlib import Path
from uuid import uuid4

from opendcc import core, stage_utils
from PySide6 import QtCore
from pxr import Sdf
from hitchcock.dcc.authoring import guard, opinions
from hitchcock.dcc.contract import TILE, MARKER, OP
from hitchcock.sdk_identity import BUILD_ID
from studio_identity import studio_probe

H = dict(actor="human", session="H")
P = dict(actor="program", session="P")


def managed_slice(base):
    class Managed(base):
        def stage(self):
            stage = self.app.get_session().get_current_stage()
            assert stage.GetRootLayer().realPath == str(self.work / self.root)
            target = stage.GetEditTarget().GetLayer()
            assert target.anonymous if not self.target else target.realPath == str(self.work / self.target)
            return stage

        def can_switch(self):
            stage = self.stage()
            dirty = [x for x in stage.GetLayerStack() if x.dirty and not x.anonymous]
            return not dirty or (dirty == [stage.GetEditTarget().GetLayer()]
                                 and dirty[0].ExportToString() == getattr(self, "saved_text", None))

        def attach(self, info):
            if not self.can_switch():
                self.event("dirty-reload-refused", reason="unsaved work", target=self.target)
                return False
            self.root, self.target = info["root"], info["target"]
            stage_utils.open_stage(str(self.work / self.root))
            stage = self.app.get_session().get_current_stage()
            guard(stage, self.target)
            if not self.target:
                stage.SetEditTarget(stage.GetSessionLayer())
            self.camera()
            assert not self.app.get_prim_selection()
            self.verify(info)
            return True

        def verify(self, info):
            stage = self.stage()
            for prop, data in info["properties"].items():
                attr = stage.GetAttributeAtPath(prop)
                assert list(attr.Get()) == data["value"]
                assert [Path(x.layer.realPath).name for x in attr.GetPropertyStack()] == data["stack"]
            assert stage.GetAttributeAtPath(TILE + ".primvars:weight").Get() == .25
            assert stage.GetAttributeAtPath(MARKER + ".size").Get() == .45
            assert not stage.GetCompositionErrors()
            self.event("verified", root=self.root, target=self.target, properties=info["properties"])

        def begin(self):
            self.event("studio", task=self.work.name, gui_pid=os.getpid(), **studio_probe())
            self.window = self.app.get_main_window()
            self.window.showNormal()
            self.window.resize(1280, 820)
            self.dock = core.create_panel("hitchcock", True)
            from hitchcock_panel import Panel
            self.panel = next(w for w in self.qt.allWidgets() if isinstance(w, Panel))
            self.panel.completed.connect(lambda r: self.later(lambda: self.advance(r), 10))
            actions = {act for w in self.qt.allWidgets() for act in w.actions()
                       if "save" in act.text().lower() or "save" in act.objectName().lower()}
            for act in actions:
                act.setEnabled(False)
            assert all(not act.isEnabled() for act in actions)
            assert {"save_current_layer_action", "save_current_layer_as_action"} <= {a.objectName() for a in actions}
            self.event("disabled", actions=[a.text() for a in actions])
            self.ticks = 0
            self.pulse = QtCore.QTimer(self.panel)
            self.pulse.timeout.connect(self.tick)
            self.pulse.start(50)
            self.flow = self.workflow()
            self.advance()

        def tick(self):
            self.ticks += 1

        def advance(self, reply=None):
            if reply:
                self.event("reply", result=reply, ticks=self.ticks - self.start_tick)
                assert reply["error"] == self.error
                if reply["ok"]:
                    assert reply["output"]["build_id"] == BUILD_ID and reply["output"]["pid"] != os.getpid()
            try:
                step = self.flow.send(reply)
            except StopIteration:
                return
            if step is None:
                return
            if isinstance(step, int):
                self.later(self.advance, step)
                return
            action, params, self.error = step
            self.start_tick = self.ticks
            self.panel.submit(dict(request_id=uuid4().hex, version="2", workspace=self.work.name,
                                   capability_id="author." + action, parameters=params))

        def after_drag(self, layer):
            self.local = layer.ExportToString()
            assert self.local == opinions({TILE: self.edited})
            assert layer.dirty and not layer.permissionToSave
            self.event("undo-redo", local=self.local)
            self.app.set_current_viewport_tool(None)
            self.app.clear_prim_selection()
            self.advance()

        def workflow(self):
            initial = (yield "read", {}, None)["output"]
            self.root, self.target = initial["root"], None
            stage = self.app.get_session().get_current_stage()
            guard(stage)
            stage.SetEditTarget(stage.GetSessionLayer())
            self.verify(initial)
            assert initial["current"] == 0
            self.base = self.digest()
            human = (yield "begin", H, None)["output"]
            assert self.attach(human)
            program = (yield "begin", P, None)["output"]
            assert program["revision"] == human["revision"] == 0 and program["target"] != self.target
            self.later(self.enable_material, 1000)
            yield None
            stage = self.stage()
            layer = stage.GetEditTarget().GetLayer()
            edit = dict(**P, work=0, prim=MARKER, translation=self.target_xyz)
            yield "edit", dict(edit, actor="wrong"), "NOT_OWNER"
            assert layer.dirty and layer.ExportToString() == self.local
            assert not self.attach(initial)
            assert any(x.dirty for x in stage.GetLayerStack())
            result = (yield "edit", edit, None)["output"]
            assert self.ticks > self.start_tick and layer.ExportToString() == self.local
            assert self.pos(self.marker) == [1.5, 0, 0]
            saved = (yield "edit", dict(**H, work=0, prim=TILE, translation=self.edited), None)["output"]
            assert layer.ExportToString() == self.local
            assert Sdf.Layer.FindOrOpen(str(self.work / saved["target"])).ExportToString() == self.local
            self.saved_text = self.local
            self.event("saved", file=saved["target"], dirty=layer.dirty)
            preview = (yield "preview", dict(**H, other="P", work=1), None)["output"]
            assert preview["preview"]["file"] == result["target"]
            stage.GetSessionLayer().subLayerPaths = [str(self.work / result["target"])]
            guard(stage, self.target)
            yield 900
            assert self.pos(self.tile) == self.edited and self.pos(self.marker) == self.target_xyz
            assert layer.ExportToString() == self.local and self.digest() == self.base
            self.capture("preview")
            self.hit(self.marker)
            assert stage.GetAttributeAtPath(MARKER + OP).GetPropertyStack()[0].layer.realPath == str(self.work / result["target"])
            yield "publish", dict(**H, work=1, expected=0), None
            yield "publish", dict(**P, work=1, expected=0), "REVISION_CONFLICT"
            assert "stale" in self.panel.label.text()
            self.panel.grab().save(str(self.out / "conflict.png"))
            self.hit(self.tile)
            yield "rebase", dict(**P, work=1, expected=1), None
            two = (yield "publish", dict(**P, work=2, expected=1), None)["output"]
            assert layer.ExportToString() == self.local
            assert self.attach(two)
            self.app.get_undo_stack().clear()
            yield 1300
            self.capture("published")
            self.hit(self.marker)
            assert self.pos(self.marker) == self.target_xyz
            restored = (yield "rollback", dict(actor="director", expected=2, revision=1), None)["output"]
            assert self.attach(restored)
            yield 1300
            self.capture("rollback")
            self.hit(self.marker)
            assert self.pos(self.tile) == self.edited and self.pos(self.marker) == [1.5, 0, 0]
            assert self.digest() == self.base and self.root != two["root"]
            self.event("completed", ticks=self.ticks, **studio_probe())
            self.timer.stop()
            self.qt.exit(0)

        target_xyz = [1.5, .65, 0.]

        def digest(self):
            import hashlib
            return hashlib.sha256((self.work / "base.usda").read_bytes()).hexdigest()

    return Managed()
