"""Development-only OpenDCC package. All stage access stays on the UI thread."""
import json
import os
from pathlib import Path
import uuid

from Qt import QtCore, QtWidgets
from opendcc import core, stage_utils
from opendcc.packaging import PackageEntryPoint


class Panel(QtWidgets.QWidget):
    completed = QtCore.Signal(dict)

    def __init__(self):
        super().__init__()
        self.root = Path(os.environ["HITCHCOCK_ROOT"])
        self.data = Path(os.environ["HITCHCOCK_DATA"])
        self.task = os.environ["HITCHCOCK_SMOKE"]
        self.label = QtWidgets.QLabel("Hitchcock • " + self.task)
        self.label.setWordWrap(True)
        self.label.setTextFormat(QtCore.Qt.PlainText)
        self.setMinimumSize(420, 310)
        layout = QtWidgets.QVBoxLayout(self)
        layout.addWidget(self.label)
        self.proc = QtCore.QProcess(self)
        env = QtCore.QProcessEnvironment()
        env.insert("PATH", "/usr/bin:/bin")
        env.insert("HOME", str(self.data))
        env.insert("HITCHCOCK_DATA", str(self.data))
        self.proc.setProcessEnvironment(env)
        self.proc.finished.connect(self.finish)
        self.proc.errorOccurred.connect(lambda *_: self.label.setText(self.proc.errorString()))
        self.timer = QtCore.QTimer(self)
        self.timer.setSingleShot(True)
        self.timer.timeout.connect(self.proc.kill)
        for name, action in [("Ping", "runtime.check"), ("Inspect", "scene.inspect"),
                             ("Open / Reload", "reload"), ("Cancel", "cancel")]:
            button = QtWidgets.QPushButton(name)
            button.clicked.connect(lambda checked=False, key=action: self.send(key))
            if os.environ.get("HITCHCOCK_MODE") == "author":
                button.setEnabled(False)
            layout.addWidget(button)

    def send(self, action, *, marker=None, revision=None):
        if action == "cancel":
            self.proc.kill()
            return
        if self.proc.state() != QtCore.QProcess.NotRunning:
            return
        self.reload = action == "reload"
        self.rid = uuid.uuid4().hex
        request = dict(request_id=self.rid, workspace=self.task, version="1",
                       capability_id="scene.inspect" if self.reload else action,
                       parameters={"runtime": "dcc-worker"} if action == "runtime.check" else {})
        if action == "scene.apply_operations":
            request.update(parameters=dict(prim="/World/Props/Marker", translation=marker),
                           expected_revision=revision)
        self.submit(request)

    def submit(self, request):
        self.rid = request["request_id"]
        self.proc.start(str(self.root / "hitchcock"), ["dcc"])
        self.proc.write(json.dumps(request).encode())
        self.proc.closeWriteChannel()
        self.timer.start(17000)

    def finish(self, *args):
        self.timer.stop()
        try:
            response = json.loads(bytes(self.proc.readAllStandardOutput()))
            if os.environ.get("HITCHCOCK_MODE") == "author":
                if response["request_id"] != self.rid:
                    raise RuntimeError("Request mismatch")
                self.label.setText(str(response.get("details") or response["error"] or
                                       (response["capability_id"], response["output"]["current"])))
                self.completed.emit(response)
                return
            if response["request_id"] != self.rid or not response["ok"]:
                self.label.setText(str(response["error"]))
                return
            output = response["output"]
            session = core.Application.instance().get_session()
            stage = session.get_current_stage()
            if self.reload:
                if stage and any(layer.dirty for layer in stage.GetLayerStack()):
                    self.label.setText("Unsaved changes. Reload refused.")
                    return
                path = self.data / "dcc" / self.task / "work.usda"
                stage_utils.open_stage(str(path))
                stage = session.get_current_stage()
                if not stage or stage.GetRootLayer().realPath != str(path):
                    raise RuntimeError("Stage open failed")
            current = (stage.GetRootLayer().identifier, len(list(stage.Traverse()))) if stage else None
            lines = [f"Hitchcock SDK {output['sdk']} • {self.task}",
                     f"Worker {output['pid']}    Python {output['python']}    USD " +
                     ".".join(map(str, output["usd"]))]
            if current:
                lines.extend([f"Current stage ({current[1]} prims)", current[0]])
            if "translation" in output:
                lines.extend([output["prim"], f"Worker translation {output['translation']} m",
                              f"Revision {output['revision'][:16]}"])
            self.label.setText("\n".join(lines))
            self.completed.emit(response)
        except (ValueError, KeyError, RuntimeError) as exc:
            self.label.setText("Worker / reload error: " + str(exc))


class HitchcockEntryPoint(PackageEntryPoint):
    def initialize(self, package):
        from studio_identity import studio_probe as probe
        probe()
        if QtWidgets.QApplication.instance():
            core.PanelFactory.instance().register_panel("hitchcock", Panel, "Hitchcock", True, "")
