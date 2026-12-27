from pathlib import Path
import os, sys, runpy
from pxr import Usd, UsdGeom, UsdAppUtils

root = Path(sys.argv[1])
sdk = Path(os.environ["C04_SDK"])
ctx = runpy.run_path(str(sdk / "bin/usdrecord"))["_SetupOpenGLContext"]()
for stem in ("coupon", "pair"):
    stage = Usd.Stage.Open(str(root / "fixtures2" / (stem + ".usda")))
    recorder = UsdAppUtils.FrameRecorder("HdStormRendererPlugin", True)
    recorder.SetImageWidth(320)
    if stem == "pair":
        recorder.SetComplexity(1.2)
    recorder.SetColorCorrectionMode("sRGB")
    recorder.SetCameraLightEnabled(False)
    assert recorder.GetCurrentRendererId() == "HdStormRendererPlugin"
    assert recorder.Record(
        stage,
        UsdGeom.Camera.Get(stage, "/World/Cameras/Front"),
        Usd.TimeCode(0),
        str(root / ("storm-" + stem + ".png")),
    )
    print(stem, recorder.GetCurrentRendererId(), Usd.GetVersion(), Usd.__file__, flush=True)
    (root / (stem + "-storm.maps")).write_bytes(Path("/proc/self/maps").read_bytes())
    del recorder
