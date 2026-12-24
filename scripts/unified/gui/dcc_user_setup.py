"""Run on the Studio event loop, against a disposable two-object task."""
import hashlib
import json
import os
from pathlib import Path
import shutil
import traceback

from PySide6 import QtCore, QtGui, QtWidgets, QtOpenGLWidgets
from pxr import Gf, Sdf, Usd, UsdGeom, UsdShade
from opendcc import core
from hitchcock.sdk_identity import BUILD_ID
from studio_identity import studio_probe as probe


class Slice:
    tile = Sdf.Path("/World/Props/Tile")
    marker = Sdf.Path("/World/Props/Marker")
    target = [1.5, .65, 0.]

    def __init__(self):
        self.out = Path(os.environ["HITCHCOCK_EVIDENCE"])
        self.work = Path(os.environ["HITCHCOCK_DATA"]) / "dcc" / os.environ["HITCHCOCK_SMOKE"]
        self.qt = QtWidgets.QApplication.instance()
        self.app = core.Application.instance()
        self.timer = QtCore.QTimer()
        self.timer.setSingleShot(True)
        self.timer.timeout.connect(lambda: self.fail("timeout"))
        self.timer.start(60000)
        self.later(self.begin, 2000)

    def event(self, name, **data):
        with (self.out / "events.jsonl").open("a") as f:
            print(json.dumps(dict(event=name, **data)), file=f)

    def fail(self, reason):
        self.event("failed", reason=reason, panel=self.panel.label.text() if hasattr(self, "panel") else "")
        self.qt.exit(1)

    def later(self, function, ms=250):
        def checked():
            try:
                assert self.qt.thread() == QtCore.QThread.currentThread()
                function()
            except Exception:
                self.fail(traceback.format_exc())
        QtCore.QTimer.singleShot(ms, checked)

    def stage(self):
        stage = self.app.get_session().get_current_stage()
        assert stage.GetRootLayer().realPath == str(self.work / "work.usda")
        assert stage.GetEditTarget().GetLayer() == stage.GetRootLayer()
        return stage

    def pos(self, path):
        prim = self.stage().GetPrimAtPath(path)
        return list(UsdGeom.Xformable(prim).ComputeLocalToWorldTransform(
            Usd.TimeCode.Default()).ExtractTranslation())

    def begin(self):
        self.event("studio", **probe())
        self.window = self.app.get_main_window()
        self.window.showNormal()
        self.window.resize(1280, 820)
        self.dock = core.create_panel("hitchcock", True)
        from hitchcock_panel import Panel
        self.panel = next(w for w in self.qt.allWidgets() if isinstance(w, Panel))
        self.panel.completed.connect(lambda r: self.later(lambda: self.reply(r)))
        self.panel.send("runtime.check")

    def reply(self, response):
        assert response["ok"] and response["output"]["build_id"] == BUILD_ID
        info = response["output"]
        self.event("gateway", result=response)
        if response["capability_id"] == "runtime.check":
            self.panel.send("scene.inspect")
        elif not hasattr(self, "edited"):
            assert info["translation"] == self.pos(self.tile) == [-.5, 0, 0]
            assert info["marker"] == self.pos(self.marker) == [1.5, 0, 0]
            self.base = self.digest()
            self.camera()
            self.later(self.enable_material, 1200)
        elif response["capability_id"] == "scene.apply_operations":
            assert info["marker"] == self.target and self.digest() == self.base
            self.panel.send("reload")
        elif self.panel.reload:
            self.camera()
            self.later(self.finish, 1700)
        else:
            assert info["translation"] == self.edited and info["marker"] == [1.5, 0, 0]
            self.panel.send("scene.apply_operations", marker=self.target, revision=info["revision"])

    def digest(self):
        return hashlib.sha256((self.work / "fixture.usda").read_bytes()).hexdigest()

    def camera(self):
        self.view = self.app.get_active_view()
        self.view.look_through(Sdf.Path("/World/Cameras/Top"))
        self.widget = next(w for w in self.window.findChildren(QtOpenGLWidgets.QOpenGLWidget)
                           if w.isVisible() and w.width() > 200)
        self.app.clear_prim_selection()

    def capture(self, name):
        image = self.widget.grabFramebuffer()
        assert not image.isNull() and image.save(str(self.out / (name + ".png")))
        self.event(name, dpr=self.widget.devicePixelRatioF(), size=[image.width(), image.height()], selection=list(map(str,self.app.get_prim_selection())), tile=self.pos(self.tile), marker=self.pos(self.marker), fixture=self.digest())
        return image

    def project(self, path):
        _, _, width, height = self.view.get_viewport_dimensions()
        camera = self.view.get_camera()
        camera.horizontalAperture = max(camera.horizontalAperture, camera.verticalAperture * width / height)
        camera.verticalAperture = max(camera.verticalAperture, camera.horizontalAperture * height / width)
        frustum = camera.frustum
        point = (frustum.ComputeViewMatrix() * frustum.ComputeProjectionMatrix()).Transform(Gf.Vec3d(*self.pos(path)))
        return Gf.Vec2f((1 + point[0])*width/2, (1 - point[1])*height/2)

    def hit(self, path):
        xy = self.project(path)
        result = self.view.pick_single_prim(xy, int(core.MergeFlags.FULL_SELECTION))
        paths = list(result.get_fully_selected_paths())
        self.event("pick", xy=list(xy), paths=list(map(str, paths)))
        assert paths == [path]
        return result

    def enable_material(self):
        import ctypes
        self.widget.makeCurrent()
        try:
            gl = ctypes.CDLL("libGL.so.1")
            gl.glGetString.restype = ctypes.c_char_p
            self.event("context", renderer=gl.glGetString(0x1F01).decode(),
                       version=gl.glGetString(0x1F02).decode(),
                       camera="/World/Cameras/Top")
        finally:
            self.widget.doneCurrent()
        image = self.capture("display-color")
        x, y = map(int, self.project(self.tile))
        self.event("unshaded", color=image.pixelColor(x - 20, y - 20).getRgb())
        actions = [a for w in self.qt.allWidgets() for a in w.actions()
                   if a.text().replace("&", "") == "Enable Scene Materials"]
        assert actions, "Missing viewport material action"
        for action in actions:
            action.setChecked(True)
        self.later(self.pick, 1600)

    def pick(self):
        image = self.capture("before")
        prim = self.stage().GetPrimAtPath(self.tile)
        assert str(UsdShade.MaterialBindingAPI(prim).ComputeBoundMaterial()[0].GetPath()) == "/World/Looks/Blue"
        assert UsdGeom.Mesh(prim).GetDisplayColorAttr().Get()[0][0] > .8
        x, y = map(int, self.project(self.tile))
        color = image.pixelColor(x - 20, y - 20).getRgb()
        self.event("surface", color=color)
        assert color[2] > color[0] + 20
        self.hit(self.marker)
        self.app.set_selection(self.hit(self.tile))
        assert self.app.get_prim_selection() == [self.tile]
        self.tool = core.ViewportToolContextRegistry.create_tool_context("USD", "move_tool")
        assert self.tool
        self.app.set_current_viewport_tool(self.tool)
        self.later(self.hover, 900)

    def mouse(self, kind, dx, button=QtCore.Qt.NoButton, buttons=QtCore.Qt.NoButton):
        point = QtCore.QPointF(self.x + dx, self.y) / self.widget.devicePixelRatioF()
        self.event("mouse", kind=str(kind), logical=[point.x(), point.y()], pixels=[self.x + dx, self.y])
        self.qt.sendEvent(self.widget, QtGui.QMouseEvent(kind, point, self.widget.mapToGlobal(point), button, buttons, QtCore.Qt.NoModifier))

    def hover(self):
        self.capture("selected")
        self.x, self.y = self.project(self.tile)
        # The manipulator scales with the viewport. Aim beyond the central free-move square.
        self.handle = round(self.view.get_viewport_dimensions()[3] * .12)
        self.mouse(QtCore.QEvent.MouseMove, self.handle)
        self.widget.repaint()
        self.later(self.drag, 500)

    def drag(self):
        layer = self.stage().GetEditTarget().GetLayer()
        stack = self.app.get_undo_stack()
        stack.clear()
        before = layer.ExportToString()
        left = QtCore.Qt.LeftButton
        self.mouse(QtCore.QEvent.MouseMove, self.handle)
        self.widget.repaint()
        self.mouse(QtCore.QEvent.MouseButtonPress, self.handle, left, left)
        for x in (20, 40, 60, 80):
            self.mouse(QtCore.QEvent.MouseMove, self.handle + x, buttons=left)
        self.mouse(QtCore.QEvent.MouseButtonRelease, self.handle + 80, left)
        self.edited = self.pos(self.tile)
        self.event("drag", new=self.edited, undo_count=stack.get_size())
        assert self.edited[0] > -.45 and self.edited[1:] == [0, 0] and stack.get_size() == 1
        after = layer.ExportToString()
        stack.undo()
        assert layer.ExportToString() == before
        stack.redo()
        assert layer.ExportToString() == after
        assert self.pos(self.marker) == [1.5, 0, 0] and self.digest() == self.base
        self.after_drag(layer)

    def after_drag(self, layer):
        assert layer.Save()
        shutil.copyfile(self.work / "work.usda", self.work / "studio-edit.usda")
        self.event("undo-redo-save", translation=self.edited)
        self.app.set_current_viewport_tool(None)
        self.app.clear_prim_selection()
        self.later(self.reopen, 800)

    def reopen(self):
        self.capture("studio-edit")
        self.panel.send("scene.inspect")

    def finish(self):
        self.capture("after")
        assert self.pos(self.tile) == self.edited and self.pos(self.marker) == self.target
        self.hit(self.marker)
        assert self.digest() == self.base
        assert self.window.grab().save(str(self.out / "window.png"))
        assert self.panel.grab().save(str(self.out / "panel.png"))
        self.event("completed", **probe())
        self.timer.stop()
        self.qt.exit(0)


if os.environ["HITCHCOCK_MODE"] == "author":
    from managed import managed_slice
    unified_test = managed_slice(Slice)
else:
    unified_test = Slice()
