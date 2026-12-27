"""Single enrolled session per process. Legacy launch never imports this hook."""

from command_bridge import Bridge, Context, C, qt, record
from hitchcock.sdk_identity import probe, check_native
import sys, traceback


def fail(*exc):
    traceback.print_exception(*exc)
    qt.exit(2)


def start():
    ctx = Context.load()
    ident = probe()
    check_native(ident["maps"], True)
    record(ctx.output, "host", identity=ident)
    Bridge(ctx)


sys.excepthook = fail
C.QTimer.singleShot(2400, start)
