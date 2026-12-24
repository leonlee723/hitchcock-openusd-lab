"""Loaded by the upstream startup hook only during the local acceptance run."""
import hashlib
import json
import os
from pathlib import Path
import sys
import traceback

from PySide6 import QtCore, QtWidgets, QtOpenGLWidgets
from pxr import Sdf, Usd, UsdGeom, UsdImagingGL
from opendcc import core


class StudioTest:
    def __init__(self):
        self.app = core.Application.instance()
        self.root = Path(os.environ["HITCHCOCK_ROOT"])
        self.out = Path(os.environ["HITCHCOCK_EVIDENCE"])
        self.task = os.environ["HITCHCOCK_SMOKE"]
        self.work = Path(os.environ["HITCHCOCK_DATA"]) / "dcc" / self.task
        self.fixture = self.digest()
        self.bridge = os.environ["HITCHCOCK_MODE"] == "bridge"
        self.tile = Sdf.Path("/World/Props/Tile")
        self.qt = QtWidgets.QApplication.instance()
        self.timer = QtCore.QTimer()
        self.timer.setSingleShot(True)
        self.timer.timeout.connect(lambda: self.fail("GUI timeout"))
        self.timer.start(50000)
        self.later(self.begin, 2000)

    def digest(self):
        return hashlib.sha256((self.work / "fixture.usda").read_bytes()).hexdigest()

    def event(self, name, **data):
        with (self.out / "events.jsonl").open("a") as stream:
            print(json.dumps(dict(event=name, **data)), file=stream)

    def fail(self, message):
        self.event("failed", message=message)
        self.qt.exit(1)

    def later(self, callback, delay=100):
        def checked():
            try:
                assert QtCore.QThread.currentThread() == self.qt.thread()
                callback()
            except Exception:
                self.fail(traceback.format_exc())
        QtCore.QTimer.singleShot(delay, checked)

    def stage(self):
        return self.app.get_session().get_current_stage()

    def begin(self):
        import Qt
        import PySide6
        import shiboken6
        self.window = self.app.get_main_window()
        manipulator = core.ViewportMoveManipulator()
        states = []
        for locked in (True, False):
            manipulator.set_locked(locked)
            states.append(manipulator.is_locked())
        assert states == [True, False]
        self.event("host", move_lock=states, qt_py=Qt.__version__, python=sys.version, usd=Usd.GetVersion(), pxr=Usd.__file__,
                   qt=QtCore.qVersion(), pyside=PySide6.__version__, shiboken=shiboken6.__version__,
                   plugins=UsdImagingGL.Engine.GetRendererPlugins(),
                   package="hitchcock_panel" in sys.modules)
        paths = {line.split()[-1] for line in Path("/proc/self/maps").read_text().splitlines()}
        libs = sorted(p for p in paths if Path(p).name.startswith(
            ("libQt6Core", "libpython", "libusd_", "libtbb.", "libboost_python", "libopendcc_core")))
        (self.out / "libs.log").write_text("\n".join(libs) + "\n")
        assert all("usd-96c1989" not in p for p in libs)
        assert self.bridge == ("hitchcock_panel" in sys.modules)
        self.window.showNormal()
        self.window.resize(1280, 820)
        if self.bridge:
            self.dock = core.create_panel("hitchcock", True)
            cls = sys.modules["hitchcock_panel"].Panel
            self.panel = next(w for w in self.qt.allWidgets() if isinstance(w, cls))
            self.panel.completed.connect(lambda r: self.later(lambda: self.reply(r)))
            self.panel.send("runtime.check")
        else:
            self.view()

    def reply(self, result):
        self.event("panel", result=result)
        assert result["ok"]
        if result["capability_id"] == "runtime.check":
            self.panel.send("scene.inspect")
        elif not self.panel.reload:
            self.rev = result["output"]["revision"]
            self.panel.send("reload")
        else:
            assert result["output"]["translation"] == self.expected()
            self.view()

    def expected(self):
        return [.55, 0, 0] if hasattr(self, "edit") else [0, 0, 0]

    def view(self):
        stage = self.stage()
        assert stage and stage.GetRootLayer().realPath == str(self.work / "work.usda")
        self.app.get_active_view().look_through(Sdf.Path("/World/Cameras/Top"))
        self.app.set_prim_selection([self.tile])
        assert self.tile in self.app.get_prim_selection()
        self.later(self.capture, 2200)

    def capture(self):
        stage = self.stage()
        assert self.digest() == self.fixture and len(stage.GetLayerStack(False)) == 2
        mesh = UsdGeom.Mesh.Get(stage, self.tile)
        xyz = list(mesh.ComputeLocalToWorldTransform(Usd.TimeCode.Default()).ExtractTranslation())
        assert xyz == self.expected()
        label = "after" if hasattr(self, "edit") else "before"
        widget = next(w for w in self.window.findChildren(QtOpenGLWidgets.QOpenGLWidget)
                      if w.isVisible() and w.width() > 200)
        assert widget.isValid()
        assert widget.grabFramebuffer().save(str(self.out / (label + "-viewport.png")))
        assert self.window.grab().save(str(self.out / (label + ".png")))
        if self.bridge:
            assert self.panel.isVisible()
            assert self.panel.grab().save(str(self.out / (label + "-panel.png")))
        self.event(label, path=stage.GetRootLayer().realPath, translation=xyz,
                   prim_count=len(list(stage.Traverse())), fixture=self.fixture,
                   selection=[str(p) for p in self.app.get_prim_selection()])
        if not self.bridge or label == "after":
            self.timer.stop()
            self.event("completed")
            self.qt.exit(0)
            return
        self.edit = QtCore.QProcess()
        env = QtCore.QProcessEnvironment()
        env.insert("PATH", "/usr/bin:/bin")
        env.insert("HOME", str(self.out))
        self.edit.setProcessEnvironment(env)
        self.edit.finished.connect(lambda *_: self.later(self.edited))
        self.edit.start(str(self.root / "hitchcock"), ["dcc"])
        req = dict(version="1", workspace=self.task, request_id="studio-edit",
                   capability_id="scene.apply_operations", expected_revision=self.rev,
                   parameters=dict(prim=str(self.tile), translation=self.expected()))
        self.edit.write(json.dumps(req).encode())
        self.edit.closeWriteChannel()

    def edited(self):
        response = json.loads(bytes(self.edit.readAllStandardOutput()))
        self.event("worker", result=response)
        assert response["ok"] and response["output"]["revision"] != self.rev
        self.panel.send("reload")


studio_test = StudioTest()
