"""Reuse the closeout host harness, including real viewport and gesture events."""

import sys, importlib.util
from PySide6 import QtWidgets as W, QtCore as C, QtTest
from command_bridge import Context

base = Context.load().repo / "experiments" / "world06b1_closeout/gui"
sys.path.insert(0, str(base))
spec = importlib.util.spec_from_file_location("closeout_profile", base / "dcc_user_setup.py")
h = importlib.util.module_from_spec(spec)
spec.loader.exec_module(h)
initial = h.exercise


def exercise():
    mode = h.mode
    h.mode = "reopen"
    yield from initial()
    if mode == "reopen":
        return
    b = h.b

    def click(action):
        widget = b.tools.widgetForAction(action)
        assert widget.isVisible()
        QtTest.QTest.mouseClick(widget, C.Qt.LeftButton)

    for w, v in zip(b.fields, ["Loft_A", ".70 .48 .54", "-1.25 0 0"]):
        w.setText(v)
    b.radius.setText(".09")
    click(b.loft)
    yield from h.approve(1, "r1")
    h.fill("Box_B", ".4 .6 .6", 0.35)
    yield from h.approve(2, "r2")
    yield from h.choose(0)
    before = h.sha(b.pointer)
    click(b.lift)
    yield from h.wait_for(lambda: b.status == "review")
    QtTest.QTest.mouseClick(b.dialog.button(W.QMessageBox.Cancel), C.Qt.LeftButton)
    yield from h.wait_for(lambda: b.status == "ready")
    assert h.sha(b.pointer) == before
    h.capture("cancel")
    click(b.lift)
    yield from h.approve(3, "r3")
    b.undo.trigger()
    yield from h.approve(4, "r4")
    b.redo.trigger()
    yield from h.approve(5, "r5")
    yield from h.choose(1)
    yield from h.drag()
    yield from h.approve(6, "r6")
    yield from h.choose(1)
    yield from h.visibility(7)
    b.undo.trigger()
    yield from h.approve(8, "r8")
    assert b.objects.count() == 2


h.exercise = exercise
