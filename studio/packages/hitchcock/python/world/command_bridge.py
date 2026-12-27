"""One dedicated OpenDCC session. Only the service can publish."""

from pathlib import Path
import re
from dataclasses import dataclass
from uuid import uuid4
import time, os, json, hashlib
from shiboken6 import isValid
from PySide6 import QtCore as C, QtWidgets as W, QtGui as Q, QtOpenGLWidgets
from opendcc import core, cmds
from opendcc.actions.tool_context_actions import ToolContextActions
from opendcc.usd_editor.usd_details_view.usd_details_view import UsdDetailsView, VariantComboBox
from opendcc.usd_editor.usd_outliner.outliner import UsdOutliner
from pxr import Sdf, Usd, UsdGeom as G

# UI adapters only. The service validates the authoritative operation schema.
ACTIONS = {
    "create_box@1": ("Create Box", {"size", "center"}),
    "create_profile_mesh@1": ("Rounded loft", {"size", "center", "radius"}),
    "deform_mesh@1": ("Lift top", {"source", "delta"}),
    "translate@1": ("Move", {"center"}),
    "visibility@1": ("Visibility", {"value"}),
}
qt = W.QApplication.instance()
app = core.Application.instance()


@dataclass(frozen=True)
class Context:
    repo: Path
    space: str
    scene: Path
    identity: dict
    output: Path

    @classmethod
    def load(cls):
        output = Path.cwd()
        d = read(output / "session.json")
        root = Path(__file__).resolve().parents[5]
        check(str(root) == d["repo"] and sha(Path(__file__)) == d["bridge"], "module identity")
        return cls(root, d["name"], Path(d["scene"]), d["identity"], output)


def check(ok, why):
    if not ok:
        raise RuntimeError(why)


def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def record(out, event, **data):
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
        op = detail["op"]
        label = ACTIONS[op["kind"]][0] if "kind" in op else op["reason"]
        layout.addWidget(W.QLabel(label + " · " + ", ".join(detail["scope"])))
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
    def __init__(self, context, logger=record):
        super().__init__()
        check(not getattr(qt, "managed_bridge", None), "one managed process per session")
        qt.managed_bridge = self
        self.context = context
        self.log = lambda event, **kw: logger(context.output, event, **kw)
        scene = context.scene
        self.win = app.get_main_window()
        self.gl = next(
            w
            for w in self.win.findChildren(QtOpenGLWidgets.QOpenGLWidget)
            if w.isVisible() and w.width() > 200
        )

        self.host = app.get_session()
        self.stack = app.get_undo_stack()
        self.stack.set_enabled(False)
        self.task = scene.parent.name
        self.d = context.repo / ".lab" / context.space / "world-lab" / self.task / self.task
        check(self.d == scene.parent and self.d.resolve() == self.d, "workspace")
        self.spec = read(self.d.parent / ("project-" + self.task + ".json"))
        check(
            self.spec["identity"] == context.identity and self.spec["session"] == self.task,
            "session identity",
        )
        self.pointer = self.d / "current.json"
        self.rows = []
        self.cursor = 0
        self.rebuilding = False
        self.busy = False
        self.preview = None
        self.revision = -1
        self.pending = None
        self.cancelled = False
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
        self.objects = W.QComboBox()
        self.objects.setPlaceholderText("Select managed object")
        self.objects.activated.connect(self.choose)
        self.tools.addWidget(self.objects)
        self.fields = []
        for title, default in [("Name", ""), ("Size (m)", "0.6 0.6 0.6"), ("Center (m)", "0 0 0")]:
            self.tools.addWidget(W.QLabel(title))
            field = W.QLineEdit(default)
            field.setMaxLength(80)
            field.setMaximumWidth(125)
            self.tools.addWidget(field)
            self.fields.append(field)
        self.tools.addWidget(W.QLabel("Radius (m)"))
        self.radius = W.QLineEdit("0.10")
        self.radius.setFixedWidth(56)
        self.tools.addWidget(self.radius)
        self.loft = self.tools.addAction("Loft")
        self.loft.setToolTip("Rounded loft · local width, depth, height in metres")
        self.loft.triggered.connect(lambda: self.create(profile=True))
        self.tools.addWidget(W.QLabel("Δh (m)"))
        self.delta = W.QLineEdit("0.20")
        self.delta.setFixedWidth(56)
        self.tools.addWidget(self.delta)
        self.lift = self.tools.addAction("Lift top")
        self.lift.triggered.connect(self.deform)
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
        self.log(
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
        self.log(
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

    def choose(self, index):
        if not self.busy and not self.preview and self.status == "ready" and index >= 0:
            path = self.objects.itemData(index)
            if self.editable(path):
                app.set_prim_selection([Sdf.Path(path)])
                self.details.update_data()
                self.log("selected", path=path, revision=self.revision)

    def editable(self, path):
        if not path or path.rpartition("/")[0] != self.spec["allowed"]:
            return False
        p = self.stage.GetPrimAtPath(path)
        if (
            not p
            or not p.IsA(G.Xform)
            or not p.GetChild("Visual")
            or p.IsInstance()
            or p.IsInstanceProxy()
        ):
            return False
        x = G.Xformable(p)
        return (
            not x.GetResetXformStack()
            and not x.TransformMightBeTimeVarying()
            and list(x.GetXformOpOrderAttr().Get() or []) == ["xformOp:translate"]
        )

    def selected(self):
        paths = list(map(str, app.get_prim_selection()))
        return paths[0] if len(paths) == 1 and self.editable(paths[0]) else None

    def deny_input(self, reason):
        self.log("denied", why=reason)
        self.win.statusBar().showMessage(reason, 4000)

    def deform(self):
        target = self.selected()
        if not target or self.busy or self.status != "ready":
            return self.deny_input("Select one managed loft")
        source = self.stage.GetPrimAtPath(target + "/Visual").GetCustomDataByKey(
            "hitchcock:geometry"
        )
        try:
            delta = float(self.delta.text())
            if not source or not 1e-5 <= abs(delta) <= 0.25:
                raise ValueError
        except ValueError:
            return self.deny_input("Expected managed loft and signed lift up to 0.25 m")
        self.submit(dict(kind="deform_mesh@1", target=target, source=source, delta=delta))

    def create(self, checked=False, *, profile=False):
        if self.busy or self.status != "ready":
            return self.deny_input("single-flight")
        name, size, center = [field.text().strip() for field in self.fields]
        if not re.fullmatch("[A-Za-z_][A-Za-z0-9_]{0,39}", name):
            return self.deny_input("Invalid name")
        path = self.spec["allowed"] + "/" + name
        if self.stage.GetPrimAtPath(path):
            return self.deny_input("CONFLICT")
        try:
            size, center = ([float(x) for x in v.split()] for v in (size, center))
            if (
                len(size) != 3
                or len(center) != 3
                or not all(0.001 <= x <= 100 for x in size)
                or not all(abs(x) <= 100 for x in center)
            ):
                raise ValueError
        except ValueError:
            return self.deny_input("Expected three finite metre values")
        if profile:
            try:
                radius = float(self.radius.text())
                if not 0.005 <= radius < min(size[:2]) / 2:
                    raise ValueError
            except ValueError:
                return self.deny_input("Invalid corner radius")
            return self.submit(
                dict(
                    kind="create_profile_mesh@1",
                    target=path,
                    size=size,
                    center=center,
                    radius=radius,
                )
            )
        self.submit(dict(kind="create_box@1", target=path, size=size, center=center))

    def property_edit(self, combo):
        target = self.selected()
        if (
            not target
            or not combo.prim
            or combo.prim.GetStage() != self.stage
            or str(combo.prim.GetPath()) != target
            or combo.variantSetName != "displayState"
            or combo.currentText() not in ("shown", "hidden")
        ):
            return self.deny_input("Unsupported or stale selection")
        self.submit(
            dict(
                kind="visibility@1",
                target=target,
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
        try:
            current = self.current()["revision"]
        except (OSError, ValueError, KeyError, IndexError) as exc:
            if self.preview:
                self.preview["cancel"] = True
            self.log("pointer-error", error=str(exc))
            self.mark("sync-failed")
            return
        if current != self.revision:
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
            self.log("denied", why="single-flight")
            return
        if not self.clean():
            self.mark("dirty")
            return
        if self.current()["revision"] != self.revision:
            self.external()
            return
        if "restore" in op:
            self.rebuild()
        if "restore" not in op:
            kind = op.get("kind")
            if (
                kind not in ACTIONS
                or kind not in self.spec["operations"]
                or set(op) != {"kind", "target", *ACTIONS[kind][1]}
            ):
                return self.deny_input("Unsupported operation")
        self.pending = dict(
            op=op,
            gesture=uuid4().hex,
            revision=self.revision,
            selection=list(map(str, app.get_prim_selection())),
        )
        self.cancelled = False
        self.request("plan", **self.pending)

    def request(self, action, **data):
        self.busy = True
        self.mark(action)
        out = self.context.output
        repo = self.context.repo
        client = repo / "scripts/opendcc/managed_world.py"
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
        proc.start(
            str(repo / ".venv/bin/python"),
            ["-B", str(client), "serve", self.context.space, self.task],
        )
        data = json.dumps(msg).encode()
        check(len(data) <= 65536, "oversized intent")
        proc.write(data)
        proc.closeWriteChannel()
        self.log("request", msg=msg)
        proc.started.connect(lambda: self.log("worker", id=msg["id"], worker_pid=proc.processId()))
        C.QTimer.singleShot(30000, lambda: self.timeout(proc))

    def timeout(self, proc):
        if self.proc is proc and self.busy:
            self.log("timeout")
            proc.kill()

    def reply(self, proc, rc, msg):
        try:
            self.receive(proc, rc, msg)
        except Exception as exc:
            self.busy = False
            self.log("reply-error", error=str(exc))
            if msg.get("action") == "plan":
                self.pending = None
            self.mark("sync-failed")

    def receive(self, proc, rc, msg):
        if self.proc is not proc:
            self.log("late-ignored")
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
        self.log("reply", id=msg["id"], rc=rc, size=len(raw), error=result.get("error"))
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
            self.log("review-shown", gesture=self.pending["gesture"])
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
                matches = [
                    r["revision"]
                    for r in read(self.pointer)["history"]
                    if r.get("request") == self.pending["gesture"]
                ]
                self.log("reconcile", matched=matches, latest=v["revision"])
                if v["revision"] == self.revision:
                    self.abort("not-committed")
                    return
                self.rows = []
                self.cursor = 0
                self.pending = None
                self.mark("CONFLICT")
            try:
                self.attach(v)
            except Exception as exc:
                self.busy = False
                self.log("sync-error", error=str(exc), revision=v["revision"], pending=self.pending)
                self.mark("committed-sync-failed" if self.pending else "sync-failed")
                self.win.statusBar().showMessage(str(exc) + " — Sync to retry", 8000)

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
            "confirm",
            gesture=self.pending["gesture"],
            intent=self.review["intent"],
        )

    def abort(self, why):
        self.pending = None
        self.busy = False
        self.mark(why)
        self.win.statusBar().showMessage(why, 4000)
        self.rebuild()
        self.details.update_data()
        self.mark("ready")

    def open_stage(self, path):
        return Usd.Stage.Open(str(path), load=Usd.Stage.LoadNone)

    def refresh(self, stage, selection):
        self.objects.clear()
        for p in stage.GetPrimAtPath(self.spec["allowed"]).GetChildren():
            path = str(p.GetPath())
            if self.editable(path):
                self.objects.addItem(p.GetName(), path)
        index = self.objects.findData(selection) if selection else -1
        self.objects.setCurrentIndex(index)
        if index >= 0:
            app.set_prim_selection([Sdf.Path(selection)])
        self.details.update_data()
        self.tree.outliner.tree_view().expandAll()
        self.rebuild()

    def attach(self, v):
        start = time.monotonic()
        row = v["record"]
        path = self.d / row["root"]
        old = self.host.get_current_stage()
        check(
            C.QThread.currentThread() == qt.thread() and app.get_session() == self.host,
            "session changed",
        )
        check(
            v["identity"] == self.context.identity
            and v["stage"]["project"] == self.task
            and v["revision"] == row["revision"] >= self.revision
            and path.resolve() == path
            and path.parent == self.d,
            "wrong receipt",
        )
        stage = self.open_stage(path)
        check(
            stage
            and not stage.GetCompositionErrors()
            and stage.GetRootLayer().realPath == str(path),
            "composition",
        )
        for field in ("upAxis", "metersPerUnit", "framesPerSecond", "timeCodesPerSecond"):
            check(stage.GetMetadata(field) == v["stage"]["metadata"][field]["value"], field)
        layers = {}
        for layer in stage.GetUsedLayers():
            if not layer.anonymous:
                p = Path(layer.realPath)
                check(p.parent == self.d and not layer.dirty, "foreign or dirty layer")
                layers[p.name] = sha(p)
                layer.SetPermissionToSave(False)
                layer.SetPermissionToEdit(False)
        check(layers == row["files"] == v["stage"]["dependencies"], "closure mismatch")
        stage.SetEditTarget(stage.GetSessionLayer())
        stage.GetSessionLayer().SetPermissionToEdit(False)
        check(
            self.current() == row
            and (self.clean() if self.revision >= 0 else old.GetSessionLayer().empty),
            "stale or dirty",
        )
        previous = list(app.get_prim_selection())
        selected = str(previous[0]) if len(previous) == 1 else None
        snapshot = self.rows, self.cursor, self.revision
        try:
            app.clear_prim_selection()
            self.stack.set_enabled(False)
            self.host.set_current_stage(stage)
            check(self.host.get_current_stage() == stage, "native switch")
            self.stage = stage
            if self.pending:
                a = self.pending
                if "restore" in a["op"]:
                    self.cursor += 1 if a["op"]["reason"] == "redo" else -1
                else:
                    selected = a["op"]["target"]
                    self.rows = self.rows[: self.cursor] + [(a["revision"], v["revision"])]
                    self.cursor += 1
            self.refresh(stage, selected)
            check(self.current() == row and self.host.get_current_stage() == stage, "superseded")
            if old != stage:
                self.host.close_stage(old)
                check(old not in self.host.get_stage_list(), "cache release")
        except Exception:
            self.rows, self.cursor, self.revision = snapshot
            self.stage = old
            app.clear_prim_selection()
            self.host.set_current_stage(old)
            if stage != old and stage in self.host.get_stage_list():
                self.host.close_stage(stage)
            if previous:
                app.set_prim_selection(previous)
            Bridge.refresh(self, old, str(previous[0]) if previous else None)
            raise
        self.session_base = stage.GetSessionLayer().ExportToString()
        self.revision = v["revision"]
        self.pending = None
        self.busy = False
        self.mark("ready")
        self.log(
            "attach",
            revision=self.revision,
            root=str(path),
            files=layers,
            receipt=row,
            stages=len(self.host.get_stage_list()),
            elapsed=time.monotonic() - start,
            worker=v["pid"],
            provider=v["identity"]["provider"],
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
        if (
            obj in self.fields
            and t == C.QEvent.KeyPress
            and ev.key() in (C.Qt.Key_Backspace, C.Qt.Key_Delete)
        ):
            return False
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
                target = self.selected()
                if not target or not self.clean():
                    return True
                self.stack.set_enabled(False)
                token = uuid4().hex
                layer = Sdf.Layer.CreateAnonymous("preview-" + token)
                self.drag_layer = layer
                self.preview = dict(
                    pin=sha(self.pointer),
                    t=time.monotonic(),
                    updates=[],
                    cancel=False,
                    selection=target,
                    token=token,
                    revision=self.revision,
                    initial=list(
                        self.stage.GetPrimAtPath(target).GetAttribute("xformOp:translate").Get()
                    ),
                )
                session = self.stage.GetSessionLayer()
                session.SetPermissionToEdit(True)
                try:
                    session.subLayerPaths.insert(0, layer.identifier)
                finally:
                    session.SetPermissionToEdit(False)
                self.stage.SetEditTarget(layer)
        if self.preview and t == C.QEvent.MouseMove:
            if self.selected() != self.preview["selection"]:
                self.preview["cancel"] = True
            self.preview["updates"].append(time.monotonic())
        if self.preview and t == C.QEvent.MouseButtonRelease:
            C.QTimer.singleShot(0, self.release)
        return False

    def release(self):
        if not self.preview:
            return
        drag = self.preview
        self.preview = None
        layer = self.drag_layer
        target = drag["selection"]
        stage = self.stage
        session = stage.GetSessionLayer()
        attr = layer.GetAttributeAtPath(target + ".xformOp:translate")
        xyz = (
            list(attr.default * G.GetStageMetersPerUnit(stage))
            if attr and attr.default is not None
            else None
        )
        stage.SetEditTarget(session)
        session.SetPermissionToEdit(True)
        try:
            if layer.identifier in session.subLayerPaths:
                session.subLayerPaths.remove(layer.identifier)
        finally:
            session.SetPermissionToEdit(False)
        self.drag_layer = None
        self.rebuild()
        self.log("drag", drag=drag, xyz=xyz, edited=bool(attr), owned=layer.ExportToString())
        if not self.clean():
            self.mark("dirty")
            return
        if sha(self.pointer) != drag["pin"]:
            self.external()
            return
        if drag["cancel"] or xyz is None or self.selected() != target:
            return
        self.submit(dict(kind="translate@1", target=target, center=xyz))
