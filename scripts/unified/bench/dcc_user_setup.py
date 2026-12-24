"""Measure Qt event-loop edits through synchronous GPU framebuffer readback."""
import ctypes
import json
import os
from pathlib import Path
import statistics
import time
import traceback

from opendcc import core
from pxr import Gf, Sdf, UsdGeom
if os.environ["QT_PREFERRED_BINDING"] == "PySide6":
    from PySide6 import QtCore, QtWidgets
    from PySide6.QtOpenGLWidgets import QOpenGLWidget
else:
    from PySide2 import QtCore, QtWidgets
    from PySide2.QtWidgets import QOpenGLWidget

out = Path(os.environ["BENCH_DIR"])
qt = QtWidgets.QApplication.instance()
app = core.Application.instance()


def later(fn, ms=0):
    def run():
        try:
            fn()
        except BaseException:
            traceback.print_exc()
            qt.exit(2)
    QtCore.QTimer.singleShot(ms, run)


class Measure:
    def begin(self):
        self.stage = app.get_session().get_current_stage()
        window = app.get_main_window()
        if not self.stage or not self.stage.GetPrimAtPath("/World/Top"):
            later(self.begin, 25)
            return
        window.showNormal()
        window.resize(1440, 900)
        self.stage.SetEditTarget(self.stage.GetSessionLayer())
        self.camera = self.stage.GetPrimAtPath("/World/Top")
        self.pan = self.camera.GetAttribute("xformOp:translate")
        self.home = self.pan.Get()
        self.orbit = UsdGeom.Xformable(self.camera).AddRotateYOp()
        self.zoom = self.camera.GetAttribute("focalLength")
        side = int(Path(self.stage.GetRootLayer().realPath).parent.name)
        self.move = self.stage.GetPrimAtPath(f"/World/M{side*(side//2)+side//2}").GetAttribute("xformOp:translate")
        self.origin = self.move.Get()
        self.view = app.get_active_view()
        self.view.look_through(Sdf.Path("/World/Top"))
        self.widget = next(w for w in window.findChildren(QOpenGLWidget) if w.isVisible() and w.width()>200)
        dpr = self.widget.devicePixelRatioF()
        self.widget.setFixedSize(round(960/dpr), round(540/dpr))
        later(self.first, 50)

    def first(self):
        image = self.widget.grabFramebuffer()
        assert image.width() == 960 and image.height() == 540
        colors = [image.pixelColor(x,y) for x in range(0,960,9) for y in range(0,540,9)]
        if sum(c.blue() > c.red()+20 for c in colors) < 100:
            later(self.first, 25)
            return
        self.result = dict(first_observed_ms=(time.time_ns()-int(os.environ["START_NS"]))/1e6,
                           qt=QtCore.qVersion(), scene=self.stage.GetRootLayer().realPath,
                           prims=len(list(self.stage.Traverse())), resolution=[960,540],
                           dpr=self.widget.devicePixelRatioF(), swap_interval=self.widget.format().swapInterval())
        assert image.save(str(out/"first.png"))
        self.widget.makeCurrent()
        gl = ctypes.CDLL("libGL.so.1")
        gl.glGetString.restype = ctypes.c_char_p
        self.result.update(renderer=gl.glGetString(0x1F01).decode(), gl=gl.glGetString(0x1F02).decode())
        self.widget.doneCurrent()
        paths = {line.split()[-1] for line in Path("/proc/self/maps").read_text().splitlines()
                 if "/" in line}
        self.result["imaging"] = sorted(p for p in paths if p.endswith(("/hdStorm.so", "/libusd_hgiGL.so")))
        assert len(self.result["imaging"]) == 2 and "NVIDIA" in self.result["renderer"]
        self.result["camera"] = str(self.camera.GetPath())
        self.result["target"] = str(self.move.GetPath())
        self.i = 0
        self.samples = {}
        self.previous = image
        later(self.edit, 500)

    def edit(self):
        self.kind = ["camera", "transform"][self.i // 6]
        k = self.i % 6 + 1
        self.t = time.perf_counter_ns()
        if self.kind=="camera":
            self.orbit.Set(k*.5)
            rotation = Gf.Rotation(Gf.Vec3d(0,1,0), k*.5)
            self.pan.Set(rotation.TransformDir(self.home) + Gf.Vec3d(k*.2, k*.1, 0))
            self.zoom.Set(50+k)
        else:
            self.move.Set(self.origin + Gf.Vec3d(k*.35, k*.25, 2))
        later(self.read)

    def read(self):
        frame = self.widget.grabFramebuffer()
        elapsed = (time.perf_counter_ns()-self.t)/1e6
        if frame == self.previous:
            assert elapsed < 3000, self.kind
            later(self.read, 1)
            return
        self.samples.setdefault(self.kind, []).append(elapsed)
        self.previous = frame
        self.i += 1
        if self.i in (6,12):
            assert frame.save(str(out/(self.kind+".png")))
        if self.i < 12:
            later(self.edit, 50)
            return
        assert not self.stage.GetRootLayer().dirty
        self.result.update(samples_ms=self.samples, warm_min_median_max_ms={
            k:[min(v[1:]),statistics.median(v[1:]),max(v[1:])] for k,v in self.samples.items()})
        (out/"times.json").write_text(json.dumps(self.result)+"\n")
        qt.exit(0)


benchmark = Measure()
later(benchmark.begin, 100)
