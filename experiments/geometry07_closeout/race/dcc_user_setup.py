from command_bridge import *
import traceback, sys, ctypes, gesture
from PySide6 import QtTest
from hitchcock.sdk_identity import probe, check_native
import command_bridge

mode = os.environ["TEST_CASE"]
out = Path.cwd()
ctx = Context.load()
repo = ctx.repo
heart = []


def log(event, **kw):
    record(out, event, **kw)


def fail(*ex):
    traceback.print_exception(*ex)
    sys.stderr.flush()
    qt.exit(2)


sys.excepthook = fail


def later(ms, fn):
    C.QTimer.singleShot(ms, fn)


def capture(name):
    assert b.gl.grabFramebuffer().save(str(out / (name + ".png")))
    b.win.grab().save(str(out / (name + "-ui.png")))
    s = b.host.get_current_stage()
    assert s == b.stage and s.GetRootLayer().realPath == str(b.d / b.current()["root"])
    state = {}
    for p in s.GetPrimAtPath(b.spec["allowed"]).GetChildren():
        if p.GetChild("Visual"):
            state[str(p.GetPath())] = dict(
                xyz=list(p.GetAttribute("xformOp:translate").Get() * G.GetStageMetersPerUnit(s)),
                value=G.Imageable(p).ComputeVisibility(),
            )
    log(
        "frame",
        name=name,
        rev=b.revision,
        stage=s.GetRootLayer().realPath,
        selection=list(map(str, app.get_prim_selection())),
        state=state,
        win=int(b.win.winId()),
        stack=b.stack.get_size(),
        cursor=b.cursor,
        sha=sha(out / (name + ".png")),
    )
    assert len(b.host.get_stage_list()) == 1 and len(state) == b.objects.count()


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


def drag(cancel=False, inject=False):
    target = b.selected()
    gesture.offset = round(
        b.stage.GetPrimAtPath(target).GetAttribute("xformOp:translate").Get()[0]
        * G.GetStageMetersPerUnit(b.stage)
        * 150
    )
    b.tool.trigger()
    yield 380
    gesture.begin(b.gl)
    assert b.preview
    layer = b.stage.GetSessionLayer()
    for i in range(1, 106):
        gesture.step(b.gl, i)
        if i == 68:
            b.gl.grabFramebuffer().save(str(out / f"preview-{b.revision}-{cancel}.png"))
            assert sha(b.pointer) == b.preview["pin"] and not b.drag_layer.empty
            if inject:
                layer.SetPermissionToEdit(True)
                layer.customLayerData = {"foreign": "retain"}
                other = Sdf.Layer.CreateAnonymous("independent")
                other.customLayerData = {"source": "independent"}
                layer.subLayerPaths.append(other.identifier)
                layer.SetPermissionToEdit(False)
                before = other.ExportToString()
                log("injection", session=layer.ExportToString(), other=before)
        yield 12
    if cancel:
        QtTest.QTest.keyClick(b.gl, C.Qt.Key_Escape)
    gesture.end(b.gl, 105)
    yield 80
    assert not b.preview
    if inject:
        log("retained", session=layer.ExportToString(), other=other.ExportToString())
        assert (
            b.status == "dirty"
            and layer.customLayerData["foreign"] == "retain"
            and list(layer.subLayerPaths) == [other.identifier]
            and other.ExportToString() == before
        )
        layer.SetPermissionToEdit(True)
        layer.subLayerPaths.remove(other.identifier)
        layer.ClearCustomLayerData()
        layer.SetPermissionToEdit(False)
        assert b.clean()
        b.retry.trigger()
        yield from wait_for(lambda: b.status == "ready")
        yield 400


def fill(name, size, x):
    for w, text in zip(b.fields, [name, size, f"{x} 0 0"]):
        w.setText(text)
    log("cube", name=name, size=size, center=x)
    b.cubes[0].trigger()


def choose(i):
    QtTest.QTest.keyClick(b.objects, C.Qt.Key_Home if i == 0 else C.Qt.Key_End)
    yield 300
    assert b.selected() == b.objects.itemData(i), (b.selected(), i)


def visibility(n):
    combo = next(
        x
        for x in b.details.findChildren(VariantComboBox)
        if x.variantSetName == "displayState" and x.isVisible()
    )
    assert str(combo.prim.GetPath()) == b.selected()
    QtTest.QTest.keyClick(combo, C.Qt.Key_Up)
    yield from approve(n, "r" + str(n))


def recovery():
    pin0 = sha(b.pointer)
    fill("Stale", ".5 .6 .7", 0)
    app.set_prim_selection([Sdf.Path(b.spec["targets"][0])])
    yield from wait_for(lambda: not b.busy)
    assert sha(b.pointer) == pin0 and not b.cursor
    app.clear_prim_selection()
    old = b.stage
    original_open = b.open_stage
    original_refresh = b.refresh
    orig_reply = b.reply

    def lost(proc, rc, msg):
        if msg["action"] == "confirm":
            proc.readAllStandardOutput()
            b.reply = orig_reply
        orig_reply(proc, rc, msg)

    b.reply = lost
    b.open_stage = lambda path: original_open(out / "missing.usda")
    fill("Recovery", ".5 .6 .7", 0)
    b.cubes[0].trigger()
    yield from wait_for(lambda: b.status == "review")
    QtTest.QTest.mouseClick(b.dialog.button(W.QMessageBox.Apply), C.Qt.LeftButton)
    yield from wait_for(lambda: b.status == "committed-sync-failed")
    pin = sha(b.pointer)
    assert b.current()["revision"] == 1

    def verify():
        assert (
            sha(b.pointer) == pin
            and b.stage == old == b.host.get_current_stage()
            and not b.busy
            and not b.cursor
            and b.revision == 0
            and len(b.host.get_stage_list()) == 1
        )
        log("recovered-old", root=old.GetRootLayer().realPath, pin=pin, status=b.status)

    verify()

    def foreign(path):
        stage = original_open(path)
        extra = out / "unlisted.usda"
        extra.write_text("#usda 1.0\n")
        stage.GetSessionLayer().subLayerPaths.append(str(extra))
        return stage

    b.open_stage = foreign
    b.retry.trigger()
    yield from wait_for(lambda: not b.busy)
    verify()
    b.open_stage = original_open

    def broken(stage, selection):
        original_refresh(stage, selection)
        assert b.host.get_current_stage() == stage and stage != old
        log("switched", root=stage.GetRootLayer().realPath)
        raise RuntimeError("post-switch UI failure")

    b.refresh = broken
    b.retry.trigger()
    yield from wait_for(lambda: not b.busy)
    verify()
    b.refresh = original_refresh
    b.retry.trigger()
    yield from wait_for(lambda: b.status == "ready")
    assert b.revision == 1 and b.cursor == 1 and sha(b.pointer) == pin
    yield 450
    capture("retry")
    b.reply(object(), 1, {})
    assert not b.busy and b.clean()
    b.undo.trigger()
    yield from approve(2, "undo")
    b.redo.trigger()
    yield from approve(3, "redo")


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
    fill("RaceA",".55 .7 .8",0)
    yield from approve(1,"created")
    b.tool.trigger()
    yield 430
    gesture.offset=0
    gesture.begin(b.gl)
    assert b.preview
    for i in range(1,25):
        gesture.step(b.gl,i)
        yield 15
    layer=b.stage.GetSessionLayer()
    layer.SetPermissionToEdit(True)
    layer.customLayerData={"race":"still here"}
    layer.SetPermissionToEdit(False)
    yield from external("invisible")
    assert b.preview and b.current()["revision"]==2 and b.revision==1
    gesture.end(b.gl,24)
    yield from wait_for(lambda:b.status=="dirty" and not b.preview)
    assert layer.customLayerData["race"]=="still here" and b.current()["revision"]==2 and b.revision==1
    log("dirty-held",session=layer.ExportToString(),head=b.current(),active=b.revision)
    layer.SetPermissionToEdit(True)
    layer.ClearCustomLayerData()
    layer.SetPermissionToEdit(False)
    b.retry.trigger()
    yield from wait_for(lambda:b.revision==2 and b.status=="ready")
    yield 400
    capture("external")
    assert not b.cursor
    # Hold a real finished client after its durable commit, discard stdout and
    # race another client before allowing the GUI to reconcile the lost reply.
    held=[]
    reply=b.reply
    def hold(proc,rc,msg):
        if msg["action"]=="confirm":
            assert rc==0
            proc.readAllStandardOutput()
            held.append((proc,rc,msg))
        else:reply(proc,rc,msg)
    b.reply=hold
    fill("RaceB",".5 .6 .7",1)
    yield from wait_for(lambda:b.status=="review")
    QtTest.QTest.mouseClick(b.dialog.button(W.QMessageBox.Apply),C.Qt.LeftButton)
    yield from wait_for(lambda:held)
    assert b.revision==2 and b.current()["revision"]==3
    yield from external("inherited")
    assert b.current()["revision"]==4
    b.reply=reply
    reply(*held[0])
    yield from wait_for(lambda:b.revision==4 and b.status=="ready")
    yield 400
    capture("unknown")
    assert not b.stack.can_undo() and not b.pending
    assert b.stage.GetPrimAtPath(b.spec["allowed"]+"/RaceB")
    assert any(r["event"]=="reconcile" and r["matched"]==[3] and r["latest"]==4 for r in map(json.loads,(out/"events.jsonl").read_text().splitlines()))
    fill("Reject",".4 .5 .6",1)
    yield from wait_for(lambda:b.status=="review")
    QtTest.QTest.mouseClick(b.dialog.button(W.QMessageBox.Cancel),C.Qt.LeftButton)
    yield from wait_for(lambda:not b.busy)
    assert b.current()["revision"]==4 and not b.stage.GetPrimAtPath(b.spec["allowed"]+"/Reject")

def external(value):
    proc = C.QProcess()
    env = C.QProcessEnvironment()
    for k, v in dict(
        PATH="/usr/bin:/bin", HOME=str(out / "home"), TMPDIR=str(out / "home"), LANG="C.UTF-8"
    ).items():
        env.insert(k, v)
    proc.setProcessEnvironment(env)
    proc.start(
        str(repo / ".venv/bin/python"),
        [
            "-B",
            str(repo / "experiments/world06b1_closeout/replay.py"),
            ctx.space,
            b.task,
            "external",
        ],
    )
    proc.write(
        json.dumps(
            dict(
                revision=b.current()["revision"], op=dict(kind="visibility@1", target=b.selected(), value=value)
            )
        ).encode()
    )
    proc.closeWriteChannel()
    yield from wait_for(lambda: proc.state() == C.QProcess.NotRunning)
    assert proc.exitCode() == 0, bytes(proc.readAllStandardError())
    log("external", receipt=json.loads(bytes(proc.readAllStandardOutput()))["receipt"])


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


def run_driver():
    global b, sequence, timer
    log(
        "module",
        path=command_bridge.__file__,
        digest=sha(Path(command_bridge.__file__)),
        thread=str(C.QThread.currentThread()),
    )
    assert "bridge" not in sys.modules
    if not getattr(qt, "managed_bridge", None):
        return later(5, run_driver)
    b = qt.managed_bridge
    b.win.resize(1480, 890)
    b.gl.setFixedSize(720, 405)
    original = b.refresh

    def refresh(stage, selection):
        original(stage, selection)
        app.get_active_view().look_through(Sdf.Path(b.spec["camera"]))

    b.refresh = refresh
    timer = C.QTimer(b)
    timer.timeout.connect(lambda: heart.append(time.monotonic()))
    timer.start(32)
    sequence = exercise()
    pump()


later(2500, run_driver)
