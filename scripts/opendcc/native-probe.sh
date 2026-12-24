#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")/../../.lab/studio-deps"
if [[ ${1:-} != --isolated ]]; then
    exec env -i HOME="$PWD" PATH=/usr/bin:/bin LANG=C.UTF-8 DISPLAY="${DISPLAY:-}" \
        XAUTHORITY="${XAUTHORITY:-$HOME/.Xauthority}" /bin/bash ../../scripts/opendcc/native-probe.sh --isolated
fi
source ../../scripts/opendcc/native-env.sh
export QT_PLUGIN_PATH=$L/qt5/plugins QT_PREFERRED_BINDING=PySide2
export __NV_PRIME_RENDER_OFFLOAD=1 __GLX_VENDOR_LIBRARY_NAME=nvidia
export PYTHONPATH=$D/modules:$PYTHONPATH
/usr/bin/python3.10 -B - <<'PY'
from PySide2 import QtWidgets, QtCore, QtGui
import PySide2
import shiboken2
import Qt
from OpenGL import GL
import sys
print(sys.version, sys.executable)
print(PySide2.__file__, PySide2.__version__, shiboken2.__version__, Qt.__binding__, Qt.__version__)
app = QtWidgets.QApplication([])
print(QtCore.qVersion(), app.platformName(), app.primaryScreen().size())
context = QtGui.QOpenGLContext()
assert context.create()
surface = QtGui.QOffscreenSurface()
surface.setFormat(context.format())
surface.create()
assert context.makeCurrent(surface)
print(GL.glGetString(GL.GL_RENDERER), GL.glGetString(GL.GL_VERSION))
context.doneCurrent()
PY
if [[ -f prefix/pxrConfig.cmake ]]; then
    /usr/bin/python3.10 -B - <<'PY'
from pxr import Sdf, Usd, UsdGeom, UsdImagingGL, UsdUtils
from pathlib import Path
print(Usd.GetVersion(), Usd.__file__, UsdImagingGL.Engine.GetRendererPlugins())
assert Usd.GetVersion() == (0, 24, 5)
for label, x in [('before', 0.), ('after', .55)]:
    stage = Usd.Stage.Open(str(Path('../../reports/opendcc-phase0/smoke') / label / 'work.usda'))
    mesh = UsdGeom.Mesh.Get(stage, Sdf.Path('/World/Props/Tile'))
    layers, assets, missing = UsdUtils.ComputeAllDependencies(stage.GetRootLayer().realPath)
    assert not missing and not assets and len(layers) == 2
    pos = mesh.ComputeLocalToWorldTransform(Usd.TimeCode.Default()).ExtractTranslation()
    assert tuple(pos) == (x, 0., 0.)
    assert UsdGeom.PrimvarsAPI(mesh).GetPrimvar('weight').Get() == .25
    print(label, pos, [(p.layer.GetDisplayName(), str(p.path)) for p in
                      mesh.GetPrim().GetAttribute('xformOp:translate').GetPropertyStack()])
PY
fi
