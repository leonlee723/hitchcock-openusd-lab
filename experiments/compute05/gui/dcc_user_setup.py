"""Read three job-local outputs on the frozen Studio's event loop."""
import ctypes
import json
import os
from pathlib import Path
import traceback
from PySide6 import QtCore, QtWidgets, QtOpenGLWidgets
from pxr import Sdf, UsdGeom, UsdShade
from opendcc import core, stage_utils
from hitchcock.sdk_identity import probe, check_native

out = Path(os.environ["OUT"])
qt = QtWidgets.QApplication.instance()
app = core.Application.instance()
result = {"pid":os.getpid()}


def later(fn, ms=1400):
    def invoke():
        try:
            fn()
        except Exception:
            traceback.print_exc()
            qt.exit(2)
    QtCore.QTimer.singleShot(ms,invoke)


def begin():
    global widget
    window=app.get_main_window()
    window.showNormal()
    window.resize(1440,900)
    widget=next(w for w in window.findChildren(QtOpenGLWidgets.QOpenGLWidget)
                if w.isVisible() and w.width()>200)
    scale=widget.devicePixelRatioF()
    widget.setFixedSize(round(960/scale),round(540/scale))
    actions=[a for w in qt.allWidgets() for a in w.actions()
             if a.text().replace("&","")=="Enable Scene Materials"]
    assert actions
    for action in actions:
        action.setChecked(True)
    focus("S0.usdc")


def focus(name):
    stage=app.get_session().get_current_stage()
    assert stage.GetRootLayer().realPath==str(out.parent / name)
    stage.GetRootLayer().SetPermissionToSave(False)
    stage.GetRootLayer().SetPermissionToEdit(False)
    stage.SetEditTarget(stage.GetSessionLayer())
    app.get_active_view().look_through(Sdf.Path("/World/Cameras/Top"))
    later(lambda: capture(stage,name),2200)


def capture(stage,name):
    frame=widget.grabFramebuffer()
    mesh=UsdGeom.Mesh.Get(stage,"/World/Props/Patch")
    count=len(mesh.GetPointsAttr().Get())
    assert not stage.GetRootLayer().dirty and count==4225 and (frame.width(),frame.height())==(960,540)
    assert str(UsdShade.MaterialBindingAPI(mesh).ComputeBoundMaterial()[0].GetPath())=="/World/Looks/Surface"
    from pxr import Usd
    step=name[:2]
    key=step if step not in result else "return"
    assert frame.save(str(out/(key+".png")))
    xs=[x for x in range(0,frame.width(),4) for y in range(0,frame.height(),4)
        if frame.pixelColor(x,y).blue()>frame.pixelColor(x,y).red()+40]
    assert len(xs)>1000
    extent=mesh.GetExtentAttr().Get()
    tx=mesh.ComputeLocalToWorldTransform(Usd.TimeCode.Default())[3][0]
    assert extent==UsdGeom.PointBased.ComputeExtent(mesh.GetPointsAttr().Get())
    assert tx==(.75 if step=="S3" else .25)
    result[key]=dict(blue_samples=len(xs),centroid=sum(xs)/len(xs),span=max(xs)-min(xs),
                     points=count,width=frame.width(),height=frame.height(),root=name,
                     prim=str(mesh.GetPath()),extent=list(map(list,extent)),tx=tx)
    (out/"frames.json").write_text(json.dumps(result,indent=2))
    if key!="return":
        target={"S0":"S2","S2":"S3","S3":"S0"}[key]+".usdc"
        stage_utils.open_stage(str(out.parent/target))
        focus(target)
        return
    a,b,c,d=[result[k] for k in ("S0","S2","S3","return")]
    assert 1.44<b["blue_samples"]/a["blue_samples"]<1.56
    assert 1.44<b["span"]/a["span"]<1.56
    assert .97<c["blue_samples"]/b["blue_samples"]<1.03
    assert 85<c["centroid"]-b["centroid"]<105
    assert a["extent"]==d["extent"] and b["extent"]==c["extent"]
    assert abs(a["centroid"]-d["centroid"])<2 and a["span"]==d["span"]
    widget.makeCurrent()
    gl=ctypes.CDLL("libGL.so.1")
    gl.glGetString.restype=ctypes.c_char_p
    result["gpu"]=gl.glGetString(0x1F01).decode()
    widget.doneCurrent()
    identity=probe()
    check_native(identity["maps"],True)
    assert "NVIDIA" in result["gpu"] and any(p.endswith("/hdStorm.so") for p in identity["maps"])
    result["identity"]=identity
    (out/"viewport.json").write_text(json.dumps(result,indent=2))
    qt.exit(0)


later(begin,2400)
