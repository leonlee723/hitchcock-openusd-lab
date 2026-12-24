"""Read two job-local outputs on the frozen Studio's event loop."""
import ctypes
import json
import os
from pathlib import Path
import traceback
from PySide6 import QtCore, QtWidgets, QtOpenGLWidgets
from pxr import Sdf, UsdGeom, UsdShade
from opendcc import core, stage_utils, cmds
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
    focus("control.usda")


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
    assert not stage.GetRootLayer().dirty and count==(4 if name=="control.usda" else 4225)
    assert str(UsdShade.MaterialBindingAPI(mesh).ComputeBoundMaterial()[0].GetPath())=="/World/Looks/Surface"
    assert frame.save(str(out/(name+".png")))
    pixels=sum(frame.pixelColor(x,y).blue()>frame.pixelColor(x,y).red()+40
               for x in range(0,frame.width(),4) for y in range(0,frame.height(),4))
    assert pixels>1000
    result[name]=dict(blue_samples=pixels,points=count,width=frame.width(),height=frame.height())
    if name=="control.usda":
        stage_utils.open_stage(str(out.parent/"baked.usdc"))
        focus("baked.usdc")
        return
    assert .63 < pixels/result["control.usda"]["blue_samples"] < .74
    widget.makeCurrent()
    gl=ctypes.CDLL("libGL.so.1")
    gl.glGetString.restype=ctypes.c_char_p
    result["gpu"]=gl.glGetString(0x1F01).decode()
    widget.doneCurrent()
    identity=probe()
    check_native(identity["maps"],True)
    assert "NVIDIA" in result["gpu"] and any(p.endswith("/hdStorm.so") for p in identity["maps"])
    result["identity"]=identity
    (out/"frames.json").write_text(json.dumps(result,indent=2))
    later(command)


def command():
    stage=stage_utils.new_stage()
    assert stage.GetRootLayer().anonymous
    UsdGeom.Xform.Define(stage,"/World")
    mat=UsdShade.Material.Define(stage,"/World/Test")
    stack=app.get_undo_stack()
    stack.clear()
    reply=cmds.create_mesh("Grid","plane",parent=Sdf.Path("/World"),u_segments=3,v_segments=2,
                           width=2.,depth=1.,change_selection=False)
    assert reply.is_successful()
    mesh=UsdGeom.Mesh.Get(stage,"/World/Grid")
    assert len(mesh.GetPointsAttr().Get())==12 and list(mesh.GetFaceVertexCountsAttr().Get())==[4]*6
    assert cmds.assign_material(material=mat.GetPath(),prims=[mesh.GetPrim()]).is_successful()
    binding=UsdShade.MaterialBindingAPI(mesh.GetPrim())
    assert binding.ComputeBoundMaterial()[0].GetPath()==mat.GetPath()
    stack.undo()
    assert not binding.ComputeBoundMaterial()[0]
    stack.redo()
    assert binding.ComputeBoundMaterial()[0].GetPath()==mat.GetPath()
    result["commands"]=dict(points=12,quads=6,binding=str(mat.GetPath()),undo_redo=True)
    (out/"viewport.json").write_text(json.dumps(result,indent=2))
    qt.exit(0)


later(begin,2400)
