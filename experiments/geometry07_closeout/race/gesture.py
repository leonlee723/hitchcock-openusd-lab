from PySide6 import QtCore as C, QtWidgets as W, QtGui as Q

left = C.Qt.LeftButton
none = C.Qt.NoButton


def mouse(gl, t, x, b=none, buttons=none):
    point = C.QPointF(gl.width() // 2 + offset + x, gl.height() // 2)
    ev = Q.QMouseEvent(t, point, gl.mapToGlobal(point), b, buttons, C.Qt.NoModifier)
    W.QApplication.sendEvent(gl, ev)


def begin(gl):
    for _ in range(3):
        mouse(gl, C.QEvent.MouseMove, 80)
        gl.repaint()
        gl.grabFramebuffer()
    mouse(gl, C.QEvent.MouseButtonPress, 80, left, left)


def step(gl, i):
    mouse(gl, C.QEvent.MouseMove, 80 + i, none, left)


def end(gl, i):
    mouse(gl, C.QEvent.MouseButtonRelease, 80 + i, left)
