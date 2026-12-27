"""Managed application entry and in-session Qt integration checks."""

from bridge import *
import traceback, sys, ctypes
from PySide6 import QtTest
import gesture
from hitchcock.sdk_identity import probe, check_native

mode = os.environ["MODE"]
scene = Path(os.environ["SCENE"])
heart = []


def fail(*ex):
    traceback.print_exception(*ex)
    sys.stderr.flush()
    qt.exit(2)


sys.excepthook = fail


def later(ms, fn):
    C.QTimer.singleShot(ms, fn)


def capture(name):
    img = b.gl.grabFramebuffer()
    assert img.save(str(out / (name + ".png")))
    b.win.grab().save(str(out / (name + "-ui.png")))
    s = b.host.get_current_stage()
    assert s.GetRootLayer().realPath == str(b.d / b.current()["root"])
    p = s.GetPrimAtPath(b.target)
    status = None
    if p:
        status = dict(
            xyz=list(p.GetAttribute("xformOp:translate").Get() * G.GetStageMetersPerUnit(s)),
            value=G.Imageable(p).ComputeVisibility(),
            variant=p.GetVariantSet("displayState").GetVariantSelection(),
        )
        assert any(
            x.currentText() == status["variant"] for x in b.details.findChildren(VariantComboBox)
        )
    model = b.tree.outliner.tree_view().model()

    def names(index=None):
        if index is None:
            index = C.QModelIndex()
        rows = []
        for i in range(model.rowCount(index)):
            child = model.index(i, 0, index)
            rows.extend(
                str(child.sibling(i, k).data())
                for k in range(model.columnCount())
                if child.sibling(i, k).data()
            )
            rows.extend(names(child))
        return rows

    labels = names()
    log(
        "frame",
        name=name,
        stage=s.GetRootLayer().realPath,
        win=int(b.win.winId()),
        rev=b.revision,
        selection=list(map(str, app.get_prim_selection())),
        status=status,
        tree=labels,
        stack=b.stack.get_size(),
        cursor=b.cursor,
        sha=sha(out / (name + ".png")),
    )
    assert (b.name in labels) == bool(p), labels


def wait_for(fn, seconds=25):
    t = time.monotonic()
    while not fn():
        assert time.monotonic() - t < seconds, (b.status, b.revision)
        yield 35


def approve(n, name):
    yield from wait_for(lambda: b.status == "review")
    yield 60
    b.dialog.grab().save(str(out / (name + "-review.png")))
    QtTest.QTest.mouseClick(b.dialog.button(W.QMessageBox.Apply), C.Qt.LeftButton)
    yield from wait_for(lambda: b.status == "ready" and b.revision == n)
    yield 380
    capture(name)


def drag(cancel=False):
    b.tool.trigger()
    yield 320
    gesture.begin(b.gl)
    assert b.preview
    for i in range(1, 106):
        gesture.step(b.gl, i)
        if i == 68:
            b.gl.grabFramebuffer().save(str(out / ("cancel.png" if cancel else "preview.png")))
            assert sha(b.pointer) == b.preview["pin"] and not b.stage.GetSessionLayer().empty
        yield 12
    if cancel:
        QtTest.QTest.keyClick(b.gl, C.Qt.Key_Escape)
    gesture.end(b.gl, 105)
    yield 60
    assert not b.preview


def exercise():
    yield from wait_for(lambda: b.status == "ready")
    yield 500
    b.gl.makeCurrent()
    gl = ctypes.CDLL("libGL.so.1")
    gl.glGetString.restype = ctypes.c_char_p
    gpu = gl.glGetString(0x1F01).decode()
    b.gl.doneCurrent()
    ident = probe()
    check_native(ident["maps"], True)
    assert "NVIDIA" in gpu and any(v.endswith("/hdStorm.so") for v in ident["maps"])
    (out / "identity.json").write_text(json.dumps(dict(host=ident, gpu=gpu)))
    capture("initial")
    if mode == "reopen":
        return
    if mode == "denials":
        import guard_cases

        yield from guard_cases.run(b, wait_for, approve)
        return
    if mode == "limit":
        initial = sha(b.pointer)
        b.cubes[0].trigger()
        yield from wait_for(lambda: not b.busy)
        assert initial == sha(b.pointer) and "RESOURCE_LIMIT" in (out / "events.jsonl").read_text()
        return
    before = sha(b.pointer)
    denied = [
        a
        for a in b.deny
        if isValid(a)
        and any(
            k in a.text().lower()
            for k in ("save", "paste", "delete", "remove", "rename", "script", "layer", "copy")
        )
    ]
    assert len(denied) >= 3
    for a in denied:
        assert not a.isEnabled(), a.text()
        # A disabled action cannot be invoked by a keyboard shortcut.
    QtTest.QTest.keyClick(b.gl, C.Qt.Key_S, C.Qt.ControlModifier)
    QtTest.QTest.keyClick(b.gl, C.Qt.Key_Delete)
    assert sha(b.pointer) == before
    log("guard", denied=[a.text() for a in denied])
    b.delay = True
    b.cubes[0].trigger()
    b.cubes[0].trigger()
    yield 220
    QtTest.QTest.keyClick(b.gl, C.Qt.Key_Escape)
    yield from wait_for(lambda: not b.busy)
    assert b.revision == 0 and sha(b.pointer) == before and b.cursor == 0
    b.delay = False
    b.cubes[0].trigger()
    app.set_prim_selection([Sdf.Path(b.spec["targets"][0])])
    yield from wait_for(lambda: not b.busy)
    assert sha(b.pointer) == before and b.cursor == 0
    app.clear_prim_selection()
    b.cubes[0].trigger()
    yield from approve(1, "created")
    yield from drag(True)
    assert b.status == "ready" and b.cursor == 1 and b.clean()
    b.drop = True
    yield from drag()
    yield from approve(2, "moved")
    combo = next(
        x
        for x in b.details.findChildren(VariantComboBox)
        if x.variantSetName == "displayState" and x.isVisible()
    )
    QtTest.QTest.keyClick(combo, C.Qt.Key_Up)
    yield from approve(3, "hidden")
    for n in range(4, 10):
        (b.undo if n < 7 else b.redo).trigger()
        yield from approve(n, "nav" + str(n))
    b.undo.trigger()
    yield from approve(10, "branch")
    assert b.stack.can_redo()
    combo = next(
        x
        for x in b.details.findChildren(VariantComboBox)
        if x.variantSetName == "displayState" and x.isVisible()
    )
    QtTest.QTest.keyClick(combo, C.Qt.Key_Up)
    yield from approve(11, "fork")
    assert not b.stack.can_redo() and not b.redo.isEnabled()
    b.poll.stop()
    yield from external("inherited")
    assert b.current()["revision"] == 12 and b.revision == 11
    b.fail_load = True
    b.undo.trigger()
    yield from wait_for(lambda: b.status == "committed-sync-failed")
    b.retry.trigger()
    yield from wait_for(lambda: b.status == "ready" and b.revision == 12)
    assert not b.cursor and not b.stack.can_undo()
    yield 450
    capture("external")
    b.poll.start(140)
    layer = b.stage.GetSessionLayer()
    layer.SetPermissionToEdit(True)
    layer.customLayerData = {"review": "unsaved"}
    layer.SetPermissionToEdit(False)
    yield from external("invisible")
    yield from wait_for(lambda: b.status == "dirty")
    assert (
        b.revision == 12
        and b.current()["revision"] == 13
        and layer.customLayerData["review"] == "unsaved"
    )
    # Explicitly discard only the injected synthetic opinion.
    layer.SetPermissionToEdit(True)
    layer.Clear()
    layer.SetPermissionToEdit(False)
    b.external()
    yield from wait_for(lambda: b.status == "ready" and b.revision == 13)
    yield 430
    capture("resolved")
    b.reply(object(), 1, dict())
    assert b.revision == 13


def external(value):
    proc = C.QProcess()
    env = C.QProcessEnvironment()
    for k, v in dict(
        PATH="/usr/bin:/bin", HOME=str(out / "home"), TMPDIR=str(out / "home"), LANG="C.UTF-8"
    ).items():
        env.insert(k, v)
    proc.setProcessEnvironment(env)
    proc.setWorkingDirectory(str(repo))
    proc.start(str(repo / ".venv/bin/python"), ["-B", str(client), b.task, "serve"])
    proc.write(
        json.dumps(
            dict(
                id="external",
                action="direct",
                revision=b.revision,
                op=dict(kind="visibility@1", target=b.target, value=value),
            )
        ).encode()
    )
    proc.closeWriteChannel()
    yield from wait_for(lambda: proc.state() == C.QProcess.NotRunning)
    answer = json.loads(bytes(proc.readAllStandardOutput()))
    assert answer["ok"], answer
    log("external", workerPid=answer["out"]["pid"], receipt=answer["out"]["receipt"])


def pump():
    try:
        delay = next(sequence)
    except StopIteration:
        (out / "done.json").write_text(
            json.dumps(dict(pid=os.getpid(), revision=b.revision, heart=heart))
        )
        qt.exit(0)
        return
    later(delay, pump)


def start():
    if mode == "legacy":
        return legacy()
    global b, sequence, timer
    b = Bridge(scene)
    timer = C.QTimer(b)
    timer.timeout.connect(lambda: heart.append(time.monotonic()))
    timer.start(32)
    if mode != "manual":
        sequence = exercise()
        pump()


later(2400, start)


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
