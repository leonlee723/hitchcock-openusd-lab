"""Legacy mode native action smoke. Never imports any managed adapter."""

import os, sys, json, traceback
from pathlib import Path
from PySide6 import QtCore as C, QtWidgets as W, QtGui as Q
from opendcc import core

app = core.Application.instance()
qt = W.QApplication.instance()
scene = Path(os.environ["SCENE"])
out = Path.cwd()


def fail(*exc):
    traceback.print_exception(*exc)
    qt.exit(2)


sys.excepthook = fail


def legacy():
    win = app.get_main_window()
    stage = app.get_session().get_current_stage()
    assert stage.GetRootLayer().realPath == str(scene)
    create = next(
        a
        for a in win.findChildren(Q.QAction)
        if getattr(a, "_prim_type", None) == "Cube"
        and type(a.parent()).__name__ == "CreateGeometryMenu"
    )
    create.trigger()
    assert stage.GetPrimAtPath("/Cube")
    win.findChild(Q.QAction, "undo_action").trigger()
    assert not stage.GetPrimAtPath("/Cube")
    win.findChild(Q.QAction, "redo_action").trigger()
    assert stage.GetPrimAtPath("/Cube")
    win.grab().save(str(out / "legacy.png"))
    (out / "done.json").write_text(
        json.dumps(
            dict(
                pid=os.getpid(),
                path="/Cube",
                stack=app.get_undo_stack().get_size(),
                undo=True,
                redo=True,
            )
        )
    )
    qt.exit(0)


C.QTimer.singleShot(2400, legacy)
