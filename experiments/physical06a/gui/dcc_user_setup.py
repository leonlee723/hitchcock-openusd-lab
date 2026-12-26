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
    global stage
    stage=app.get_session().get_current_stage()
    assert stage.GetRootLayer().realPath==str(out.parent/'motion.usda')
    for layer in stage.GetUsedLayers():
        if not layer.anonymous:
            layer.SetPermissionToSave(False)
            layer.SetPermissionToEdit(False)
    stage.SetEditTarget(stage.GetSessionLayer())
    app.get_active_view().look_through(Sdf.Path("/World/Cameras/Front"))
    later(lambda: show(0),1200)

import time
frames=[0,8,24,48]
def show(i):
    app.set_current_time(float(frames[i]))
    later(lambda:capture(i),750)

def snap(name):
    frame=widget.grabFramebuffer()
    assert (frame.width(),frame.height())==(960,540) and frame.save(str(out/(name+'.png')))
    ys=[y for x in range(0,960,5) for y in range(0,540,5)
        if frame.pixelColor(x,y).blue()>frame.pixelColor(x,y).red()+40]
    result[name]=dict(centroid=sum(ys)/max(len(ys),1),count=len(ys),tc=float(app.get_current_time()))
    (out/'frames.json').write_text(json.dumps(result,indent=1))
    assert len(ys)>200 and not stage.GetRootLayer().dirty

def capture(i):
    name='f'+str(frames[i])
    snap(name)
    assert result[name]['tc']==frames[i]
    if i<3:
        show(i+1)
        return
    assert result['f24']['centroid']>result['f0']['centroid']+70
    if os.getenv('LIVE'):
        app.set_current_time(0.)
        result['stream']=[]
        (out/'ready').touch()
        later(poll,50)
    else: finish()

def poll():
    f=out.parent/os.environ['LIVE']/'latest'
    log=result['stream']
    if not f.exists():
        later(poll,50)
        return
    r=json.loads(f.read_text())
    i=r['step']
    if log and log[-1]['step']==i:
        later(poll,20)
        return
    assert r['revision']==json.loads((out.parent/'handoff.json').read_text())['revision']
    assert i%10==0 and (not log or log[-1]['step']<i)
    for name,(x,y,z) in zip(('LightBox','HeavyBox'),r['xyz']):
        p=stage.GetPrimAtPath('/World/Props/'+name)
        p.GetAttribute('xformOp:translate').Set((x,z,-y),float(i//10))
    app.set_current_time(float(i//10))
    def drew():
        snap('live'+str(i))
        assert result['live'+str(i)]['tc']==i//10
        log.append(dict(step=i,age_ms=1000*(time.monotonic()-r['t']),xyz=r['xyz']))
        if i==480:
            assert len(log)>3 and result['live480']['centroid']>result['live'+str(log[0]['step'])]['centroid']+60
            finish()
        else:later(poll,5)
    later(drew,55)

def finish():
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
