"""Read-only viewer probe in the official OpenDCC event loop."""

import ctypes
import json
import os
from pathlib import Path
import time
import traceback
from PySide6 import QtCore, QtWidgets, QtOpenGLWidgets
from pxr import UsdGeom as G, Sdf
from opendcc import core
from hitchcock.sdk_identity import probe, check_native, digest

start = time.monotonic()
out = Path(os.environ["OUT"])
scene = Path(os.environ["SCENE"])
d = scene.parent
spec = json.loads((d.parent / ("project-" + d.name + ".json")).read_text())
record = json.loads((d / "current.json").read_text())["history"][-1]
qt = QtWidgets.QApplication.instance()
app = core.Application.instance()


def later(fn, delay):
    def call():
        try:
            fn()
        except Exception:  # noqa: BLE001 - Qt callbacks must terminate the probe on failure.
            traceback.print_exc()
            qt.exit(2)

    QtCore.QTimer.singleShot(delay, call)


def begin():
    global widget, stage
    window = app.get_main_window()
    window.showNormal()
    window.resize(1440, 900)
    widget = next(
        w
        for w in window.findChildren(QtOpenGLWidgets.QOpenGLWidget)
        if w.isVisible() and w.width() > 200
    )
    scale = widget.devicePixelRatioF()
    widget.setFixedSize(round(960 / scale), round(540 / scale))
    stage = app.get_session().get_current_stage()
    assert stage.GetRootLayer().realPath == str(scene) == str(d / record["root"])
    for layer in stage.GetUsedLayers():
        if not layer.anonymous:
            assert not layer.dirty
            layer.SetPermissionToSave(False)
            layer.SetPermissionToEdit(False)
    stage.SetEditTarget(stage.GetSessionLayer())
    app.get_active_view().look_through(Sdf.Path(spec["camera"]))
    later(capture, 1800)


def capture():
    img = widget.grabFramebuffer()
    assert (img.width(), img.height()) == (960, 540) and img.save(str(out / "frame.png"))
    widget.makeCurrent()
    gl = ctypes.CDLL("libGL.so.1")
    gl.glGetString.restype = ctypes.c_char_p
    gpu = gl.glGetString(0x1F01).decode()
    widget.doneCurrent()
    identity = probe()
    check_native(identity["maps"], True)
    assert "NVIDIA" in gpu and any(p.endswith("/hdStorm.so") for p in identity["maps"])
    used = {
        Path(l.realPath).name: digest(Path(l.realPath))
        for l in stage.GetUsedLayers()
        if not l.anonymous
    }
    assert used == record["files"]
    items = {}
    for path in spec["targets"]:
        prim = stage.GetPrimAtPath(path)
        mesh = G.Mesh(prim.GetChild("Visual"))
        items[path] = dict(
            extent=[list(v) for v in mesh.GetExtentAttr().Get()] if mesh else None,
            position=list(G.Xformable(prim).GetLocalTransformation().ExtractTranslation()),
            mass=prim.GetAttribute("physics:mass").Get(),
        )
    parent = stage.GetPrimAtPath(spec["targets"][0]).GetParent()
    assert parent.GetCustomDataByKey("foreign:override") == "director"
    assert parent.GetCustomDataByKey("foreign:note") == "retain"
    assert parent.GetAttribute("foreign:pulse").GetTimeSamples() == [
        0.0,
        stage.GetTimeCodesPerSecond(),
    ]
    assert not stage.GetRootLayer().dirty
    result = dict(
        pid=os.getpid(),
        gpu=gpu,
        identity=identity,
        layers=used,
        revision=record["revision"],
        root=record["root"],
        items=items,
        camera=spec["camera"],
        unit=G.GetStageMetersPerUnit(stage),
        axis=G.GetStageUpAxis(stage),
        variant=parent.GetVariantSets().GetAllVariantSelections(),
        rate=stage.GetTimeCodesPerSecond(),
        elapsed=time.monotonic() - start,
        frame=digest(out / "frame.png"),
    )
    (out / "viewport.json").write_text(json.dumps(result, indent=2))
    qt.exit(0)


later(begin, 2400)
