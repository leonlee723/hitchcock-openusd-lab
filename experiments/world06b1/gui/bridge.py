"""One dedicated OpenDCC session. Only the service can publish."""

from pathlib import Path
from uuid import uuid4
import time, os, json, hashlib
from shiboken6 import isValid
from PySide6 import QtCore as C, QtWidgets as W, QtGui as Q, QtOpenGLWidgets
from opendcc import core, cmds
from opendcc.actions.tool_context_actions import ToolContextActions
from opendcc.usd_editor.usd_details_view.usd_details_view import UsdDetailsView, VariantComboBox
from opendcc.usd_editor.usd_outliner.outliner import UsdOutliner
from pxr import Sdf, Usd, UsdGeom as G

qt = W.QApplication.instance()
app = core.Application.instance()
out = Path(os.environ["OUT"])
client = Path(os.environ["CLIENT"])
repo = client.parents[2]


def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def log(event, **data):
    with (out / "events.jsonl").open("a") as f:
        print(
            json.dumps(
                dict(event=event, t=time.monotonic(), utc=time.time(), pid=os.getpid(), **data)
            ),
            file=f,
        )


def read(p):
    return json.loads(p.read_bytes())


class Review(W.QFrame):
    """Inline confirmation, no modal event loop or window-manager handshake."""

    def __init__(self, parent, detail, callback):
        super().__init__(parent)
        self.setAutoFillBackground(True)
        self.setFrameShape(W.QFrame.StyledPanel)
        layout = W.QVBoxLayout(self)
        layout.addWidget(W.QLabel(f"Review r{detail['expected']} · {detail['gesture'][:12]}"))
        text = W.QLabel(json.dumps(detail["changes"], ensure_ascii=False))
        text.setTextFormat(C.Qt.PlainText)
        text.setWordWrap(True)
        text.setFixedWidth(490)
        layout.addWidget(text)
        self.buttons = {}
        for role, label in [(W.QMessageBox.Apply, "Apply"), (W.QMessageBox.Cancel, "Cancel")]:
            button = W.QPushButton(label, self)
            button.clicked.connect(lambda checked=False, b=button: callback(b))
            self.buttons[role] = button
            layout.addWidget(button)
        self.adjustSize()
        self.move(32, 72)
        self.show()
        self.raise_()

    def button(self, role):
        return self.buttons[role]

    def standardButton(self, button):
        return next(role for role, b in self.buttons.items() if b == button)


class Navigation(cmds.UndoCommand):
    def __init__(self, owner, pre, post):
        super().__init__()
        self.owner, self.pre, self.post = owner, pre, post

    def undo(self):
        if not self.owner.rebuilding:
            self.owner.navigate("undo", self.pre)

    def redo(self):
        if not self.owner.rebuilding:
            self.owner.navigate("redo", self.post)

    def merge_with(self, other):
        return False


class Bridge(C.QObject):
    def __init__(self, scene):
        super().__init__()
        self.win = app.get_main_window()
        self.win.resize(1480, 890)
        self.gl = next(
            w
            for w in self.win.findChildren(QtOpenGLWidgets.QOpenGLWidget)
            if w.isVisible() and w.width() > 200
        )
        self.gl.setFixedSize(720, 405)
        self.host = app.get_session()
        self.stack = app.get_undo_stack()
        self.stack.set_enabled(False)
        self.task = scene.parent.name
        self.d = repo / ".lab/world-lab" / self.task / self.task
        assert self.d == scene.parent and self.d.resolve() == self.d
        self.spec = read(self.d.parent / ("project-" + self.task + ".json"))
        self.name = "Box_" + self.spec["allowed"].split("/")[-1]
        self.target = self.spec["allowed"] + "/" + self.name
        self.pointer = self.d / "current.json"
        self.rows = []
        self.cursor = 0
        self.rebuilding = False
        self.busy = False
        self.preview = None
        self.revision = -1
        self.pending = None
        self.cancelled = False
        self.fail_load = False
        self.delay = False
        self.drop = False
        self.status = "opening"
        self.proc = None
        self.notice = W.QLabel("Managed World", self.win)
        self.win.statusBar().addPermanentWidget(self.notice)
        self.tool = ToolContextActions().get_action("USD", "move_tool")
        self.select = ToolContextActions().get_action("USD", "select_tool")
        self.actions = self.win.findChildren(Q.QAction)
        self.cubes = [a for a in self.actions if getattr(a, "_prim_type", None) == "Cube"]
        self.cubes.sort(key=lambda a: type(a.parent()).__name__ != "CreateGeometryMenu")
        assert type(self.cubes[0].parent()).__name__ == "CreateGeometryMenu"
        self.undo = self.win.findChild(Q.QAction, "undo_action")
        self.redo = self.win.findChild(Q.QAction, "redo_action")
        assert self.cubes and self.undo and self.redo
        for a in self.cubes:
            a.triggered.disconnect()
            a.triggered.connect(self.create)
        for a in self.actions:
            if (
                a not in [*self.cubes, self.undo, self.redo, self.tool, self.select]
                and not a.menu()
            ):
                a.setEnabled(False)
                Q.QAction.setShortcuts(a, [])
        for s in self.win.findChildren(Q.QShortcut):
            s.setEnabled(False)
        for w in self.win.findChildren(W.QToolBar):
            w.hide()
        self.tools = W.QToolBar("Managed", self.win)
        self.tools.addActions([self.select, self.tool, self.undo, self.redo])
        self.retry = self.tools.addAction("Sync")
        self.retry.triggered.connect(self.retry_sync)
        self.win.addToolBar(self.tools)
        self.deny = []
        for a in self.win.menuBar().actions():
            if a.text().replace("&", "") not in ("Edit", "Create"):
                a.setEnabled(False)
        for a in self.actions:
            if not a.menu() and a not in [
                *self.cubes,
                self.undo,
                self.redo,
                self.tool,
                self.select,
            ]:
                self.deny.append(a)
        self.tree = UsdOutliner()
        self.details = UsdDetailsView()
        self.dock = W.QDockWidget("USD", self.win)
        panels = W.QSplitter(C.Qt.Vertical)
        panels.addWidget(self.tree)
        panels.addWidget(self.details)
        self.dock.setWidget(panels)
        self.win.addDockWidget(C.Qt.RightDockWidgetArea, self.dock)
        self.tree.setEnabled(False)
        self.details._tabs.setTabEnabled(1, False)
        self.details._tabs.setTabEnabled(2, False)
        VariantComboBox.updateVariantSelection = lambda combo, index: self.property_edit(combo)
        log(
            "native",
            cube=str(type(self.cubes[0])),
            menus=[type(a.parent()).__name__ for a in self.cubes],
            actions=[(a.text(), a.objectName(), type(a).__name__) for a in self.actions],
            win=int(self.win.winId()),
        )
        qt.installEventFilter(self)
        self.poll = C.QTimer(self)
        self.poll.timeout.connect(self.tick)
        self.poll.start(140)
        self.request("inspect")

    def mark(self, state):
        self.status = state
        for action in [self.undo, self.redo]:
            if state != "ready":
                action.setEnabled(False)
        if state == "ready":
            self.undo.setEnabled(self.cursor > 0)
            self.redo.setEnabled(self.cursor < len(self.rows))
        self.notice.setText(f"Managed r{self.revision}  {state}")
        log(
            "state", state=state, revision=self.revision, cursor=self.cursor, entries=len(self.rows)
        )

    def rebuild(self):
        self.rebuilding = True
        self.stack.set_enabled(False)
        self.stack.set_enabled(True)
        self.handles = [Navigation(self, *row) for row in self.rows]
        for h in self.handles:
            self.stack.push(h, False)
        for _ in range(len(self.rows) - self.cursor):
            self.stack.undo()
        self.rebuilding = False
        self.undo.setEnabled(self.cursor > 0)
        self.redo.setEnabled(self.cursor < len(self.rows))

    def navigate(self, kind, target):
        # Leave the native UndoStack mutex before crossing the service boundary.
        C.QTimer.singleShot(0, lambda: self.submit(dict(restore=target, reason=kind)))

    def create(self):
        w = float(os.environ["WIDTH"])
        self.submit(dict(kind="create_box@1", target=self.target, size=[w, w, w], center=[0, 0, 0]))

    def property_edit(self, combo):
        if (
            combo.variantSetName != "displayState"
            or str(combo.prim.GetPath()) != self.target
            or combo.currentText() not in ["shown", "hidden"]
        ):
            self.mark("unsupported")
            return
        self.submit(
            dict(
                kind="visibility@1",
                target=self.target,
                value="inherited" if combo.currentText() == "shown" else "invisible",
            )
        )

    def clean(self):
        s = self.host.get_current_stage()
        return (
            s == self.stage
            and s.GetEditTarget().GetLayer() == s.GetSessionLayer()
            and s.GetSessionLayer().empty
            and s.GetSessionLayer().ExportToString() == self.session_base
            and all(not l.dirty for l in s.GetUsedLayers() if not l.anonymous)
        )

    def current(self):
        return read(self.pointer)["history"][-1]

    def retry_sync(self):
        if self.busy or self.preview:
            return
        if self.revision >= 0 and not self.clean():
            self.mark("dirty")
            return
        if not self.pending and self.current()["revision"] != self.revision:
            self.rows = []
            self.cursor = 0
        self.request("inspect")

    def tick(self):
        self.deny = [a for a in self.deny if isValid(a)]
        for a in self.deny:
            if a.isEnabled():
                a.setEnabled(False)
        if self.revision < 0 or self.busy or self.status != "ready":
            return
        if self.current()["revision"] != self.revision:
            if self.preview:
                self.preview["cancel"] = True
                return
            self.external()

    def external(self):
        if not self.clean():
            self.mark("dirty")
            return
        self.rows = []
        self.cursor = 0
        self.rebuild()
        self.mark("CONFLICT")
        self.request("inspect")

    def submit(self, op):
        if self.busy or self.status != "ready" or self.preview:
            log("denied", why="single-flight")
            return
        if not self.clean():
            self.mark("dirty")
            return
        if self.current()["revision"] != self.revision:
            self.external()
            return
        if "restore" in op:
            self.rebuild()
        self.pending = dict(
            op=op,
            gesture=uuid4().hex,
            revision=self.revision,
            selection=list(map(str, app.get_prim_selection())),
        )
        self.cancelled = False
        self.request("plan", delay=self.delay, **self.pending)

    def request(self, action, **data):
        self.busy = True
        self.mark(action)
        msg = dict(id=uuid4().hex, action=action, **data)
        proc = C.QProcess(self)
        self.proc = proc
        env = C.QProcessEnvironment()
        for k, v in dict(
            PATH="/usr/bin:/bin",
            HOME=str(out / "home"),
            TMPDIR=str(out / "home"),
            LANG="C.UTF-8",
            PYTHONDONTWRITEBYTECODE="1",
        ).items():
            env.insert(k, v)
        proc.setProcessEnvironment(env)
        proc.setWorkingDirectory(str(repo))
        proc.setStandardErrorFile(str(out / "worker.err"), C.QIODevice.Append)
        proc.errorOccurred.connect(
            lambda e: self.reply(proc, -1, msg) if e == C.QProcess.FailedToStart else None
        )
        proc.finished.connect(lambda rc, _: self.reply(proc, rc, msg))
        proc.start(str(repo / ".venv/bin/python"), ["-B", str(client), self.task, "serve"])
        proc.write(json.dumps(msg).encode())
        proc.closeWriteChannel()
        log("request", msg=msg)
        C.QTimer.singleShot(30000, lambda: self.timeout(proc))

    def timeout(self, proc):
        if self.proc is proc and self.busy:
            log("timeout")
            proc.kill()

    def reply(self, proc, rc, msg):
        if self.proc is not proc:
            log("late-ignored")
            return
        self.proc = None
        raw = bytes(proc.readAllStandardOutput())
        proc.deleteLater()
        action = msg["action"]
        try:
            result = json.loads(raw) if not rc and raw and len(raw) <= 65536 else {}
        except ValueError:
            result = {}
        if not isinstance(result, dict):
            result = {}
        log("reply", id=msg["id"], rc=rc, size=len(raw), error=result.get("error"))
        if (
            result.get("id") != msg["id"]
            or result.get("session") != self.task
            or not result.get("ok")
        ):
            if action == "confirm":
                self.mark("unknown")
                self.request("inspect")
                return
            self.busy = False
            if action == "inspect":
                self.mark("sync-failed")
            else:
                self.abort(result.get("error", "worker-failed"))
            return
        v = result["out"]
        if action == "plan":
            if (
                self.cancelled
                or not self.clean()
                or self.pending["selection"] != list(map(str, app.get_prim_selection()))
            ):
                self.abort("cancelled")
                return
            self.mark("review")
            self.review = v
            self.dialog = Review(self.win, v["detail"], self.decide)
            log("review-shown", gesture=self.pending["gesture"])
            return
        if action == "confirm":
            self.mark("committed")
            self.request("inspect")
            return
        if action == "inspect":
            if self.revision >= 0 and not self.clean():
                self.busy = False
                self.mark("dirty")
                return
            if v["record"] != self.current():
                self.request("inspect")
                return
            if self.pending and v["record"].get("request") != self.pending["gesture"]:
                if v["revision"] == self.revision:
                    self.abort("not-committed")
                    return
                self.rows = []
                self.cursor = 0
                self.pending = None
                self.mark("CONFLICT")
            if self.fail_load:
                self.fail_load = False
                self.busy = False
                self.mark("committed-sync-failed")
                return
            self.attach(v)

    def decide(self, button):
        if self.status != "review":
            return
        self.dialog.hide()
        self.dialog.deleteLater()
        if (
            self.dialog.standardButton(button) != W.QMessageBox.Apply
            or not self.clean()
            or self.pending["selection"] != list(map(str, app.get_prim_selection()))
        ):
            self.abort("cancelled")
            return
        self.request(
            "confirm", gesture=self.pending["gesture"], intent=self.review["intent"], drop=self.drop
        )
        self.drop = False

    def abort(self, why):
        self.pending = None
        self.busy = False
        self.mark(why)
        self.win.statusBar().showMessage(why, 4000)
        self.rebuild()
        self.details.update_data()
        self.mark("ready")

    def attach(self, v):
        start = time.monotonic()
        row = v["record"]
        path = self.d / row["root"]
        old = self.host.get_current_stage()
        stage = Usd.Stage.Open(str(path), load=Usd.Stage.LoadNone)
        assert not stage.GetCompositionErrors()
        layers = {}
        for layer in stage.GetUsedLayers():
            if not layer.anonymous:
                p = Path(layer.realPath)
                assert p.parent == self.d and not layer.dirty
                layers[p.name] = sha(p)
                layer.SetPermissionToSave(False)
                layer.SetPermissionToEdit(False)
        assert layers == row["files"]
        stage.SetEditTarget(stage.GetSessionLayer())
        stage.GetSessionLayer().SetPermissionToEdit(False)
        app.clear_prim_selection()
        self.stack.set_enabled(False)
        self.host.set_current_stage(stage)
        if old != stage:
            self.host.close_stage(old)
        self.stage = stage
        self.session_base = stage.GetSessionLayer().ExportToString()
        self.revision = v["revision"]
        if self.pending:
            a = self.pending
            if "restore" in a["op"]:
                self.cursor += 1 if a["op"]["reason"] == "redo" else -1
            else:
                self.rows = self.rows[: self.cursor] + [(a["revision"], self.revision)]
                self.cursor += 1
            self.pending = None
        app.get_active_view().look_through(Sdf.Path(self.spec["camera"]))
        if stage.GetPrimAtPath(self.target):
            app.set_prim_selection([Sdf.Path(self.target)])
        self.details.update_data()
        self.tree.outliner.tree_view().expandAll()
        self.rebuild()
        self.busy = False
        self.mark("ready")
        log(
            "attach",
            revision=self.revision,
            root=str(path),
            files=layers,
            receipt=row,
            stages=len(self.host.get_stage_list()),
            elapsed=time.monotonic() - start,
        )

    def eventFilter(self, obj, ev):
        t = ev.type()
        if t == C.QEvent.Close and obj is self.win and self.preview:
            self.preview["cancel"] = True
            self.release()
        if t == C.QEvent.Close and obj is self.win and self.busy:
            self.cancelled = True
            ev.ignore()
            return True
        if t == C.QEvent.KeyPress and ev.key() in (
            C.Qt.Key_Delete,
            C.Qt.Key_Backspace,
            C.Qt.Key_F2,
        ):
            return True
        if t in (C.QEvent.Drop, C.QEvent.ContextMenu):
            return True
        if t == C.QEvent.KeyPress and ev.key() == C.Qt.Key_Escape:
            if self.preview:
                self.preview["cancel"] = True
                self.release()
                return True
            if self.status == "plan":
                self.cancelled = True
        if t == C.QEvent.Shortcut and obj not in (self.undo, self.redo, self.select, self.tool):
            return True
        if obj is not self.gl:
            return False
        if t == C.QEvent.MouseButtonPress and ev.button() == C.Qt.LeftButton and not ev.modifiers():
            if self.busy or self.status != "ready":
                return True
            if (
                app.get_current_viewport_tool()
                and app.get_current_viewport_tool().get_name() == "move_tool"
            ):
                if not self.clean() or list(map(str, app.get_prim_selection())) != [self.target]:
                    return True
                self.stack.set_enabled(False)
                self.preview = dict(
                    pin=sha(self.pointer),
                    t=time.monotonic(),
                    updates=[],
                    cancel=False,
                    selection=self.target,
                )
                self.stage.GetSessionLayer().SetPermissionToEdit(True)
        if self.preview and t == C.QEvent.MouseMove:
            self.preview["updates"].append(time.monotonic())
        if self.preview and t == C.QEvent.MouseButtonRelease:
            C.QTimer.singleShot(0, self.release)
        return False

    def release(self):
        if not self.preview:
            return
        drag = self.preview
        self.preview = None
        layer = self.stage.GetSessionLayer()
        attr = self.stage.GetPrimAtPath(self.target).GetAttribute("xformOp:translate")
        xyz = list(attr.Get() * G.GetStageMetersPerUnit(self.stage))
        edited = bool(layer.GetAttributeAtPath(self.target + ".xformOp:translate"))
        layer.Clear()
        layer.SetPermissionToEdit(False)
        self.rebuild()
        log("drag", drag=drag, xyz=xyz, edited=edited)
        if self.current()["revision"] != self.revision:
            self.external()
            return
        if (
            drag["cancel"]
            or not edited
            or list(map(str, app.get_prim_selection())) != [self.target]
        ):
            return
        self.submit(dict(kind="translate@1", target=self.target, center=xyz))
