"""Synthetic failure injection only. Never load this driver in a user session."""

import fcntl, json, os, hashlib
from PySide6 import QtCore as C, QtTest, QtWidgets as W
from bridge import sha, log, read


def run(b, wait_for, approve):
    b.cubes[0].trigger()
    yield from approve(1, "base")
    for direction in ["undo", "redo"]:
        action = getattr(b, direction)
        for test in ["cancel", "expire", "locked", "receipt", "dependency"]:
            before = sha(b.pointer)
            closure = b.current()["files"]
            cursor = b.cursor
            expected = b.revision
            action.trigger()
            yield from wait_for(lambda: b.status == "review")
            yield 80
            assert b.review["detail"]["op"]["reason"] == direction
            fd = None
            original = None
            confirm = W.QMessageBox.Apply
            if test == "cancel":
                confirm = W.QMessageBox.Cancel
            elif test == "expire":
                detail = dict(b.review["detail"], expires=1)
                raw = json.dumps(
                    detail, sort_keys=True, separators=(",", ":"), ensure_ascii=False
                ).encode()
                token = hashlib.sha256(raw).hexdigest()
                file = b.d.parent / ("intent-" + token + ".json")
                with file.open("xb") as stream:
                    stream.write(raw)
                file.chmod(0o444)
                b.review["intent"] = token
            elif test == "locked":
                fd = os.open(b.d, os.O_DIRECTORY)
                fcntl.flock(fd, fcntl.LOCK_EX)
            else:
                file = b.d / "component.usda" if test == "dependency" else b.pointer
                original = file.read_bytes()
                if test == "receipt":
                    doc = read(file)
                    doc["history"][-1]["request"] = "wrong"
                    raw = json.dumps(doc).encode()
                else:
                    raw = original + b"\n"
                file.chmod(0o600)
                file.write_bytes(raw)
                file.chmod(0o444)
            # Hold polling during the isolated mutation. The service still reads disk.
            b.poll.stop()
            try:
                QtTest.QTest.mouseClick(b.dialog.button(confirm), C.Qt.LeftButton)
                yield from wait_for(lambda: not b.busy)
                result = b.status
            finally:
                if fd is not None:
                    os.close(fd)
                if original is not None:
                    file.chmod(0o600)
                    file.write_bytes(original)
                    file.chmod(0o444)
            if result == "sync-failed":
                b.retry.trigger()
                yield from wait_for(lambda: not b.busy)
            b.poll.start(140)
            assert b.status == "ready" and b.revision == expected and b.cursor == cursor
            assert sha(b.pointer) == before and all(sha(b.d / k) == v for k, v in closure.items())
            assert action.isEnabled()
            log("denial", operation=direction, why=test, revision=expected, digest=before)
        action.trigger()
        yield from approve(expected + 1, direction)
