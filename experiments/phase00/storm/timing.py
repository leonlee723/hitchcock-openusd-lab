"""Measure a persistent, GPU-synchronized Storm viewport, without display swap."""
import time
start = time.perf_counter_ns()
import argparse
import json
import math
from pathlib import Path
from statistics import mean, median
from OpenGL import GL
from PySide6.QtGui import QGuiApplication, QOffscreenSurface, QOpenGLContext
from PySide6.QtOpenGL import QOpenGLFramebufferObject
from pxr import UsdImagingGL, Usd, UsdGeom, Gf, Glf


def run(asset: Path, out: Path, count: int) -> None:
    app = QGuiApplication([])
    surface = QOffscreenSurface()
    surface.create()
    context = QOpenGLContext()
    assert context.create() and context.makeCurrent(surface)
    renderer = GL.glGetString(GL.GL_RENDERER).decode()
    assert "NVIDIA" in renderer, renderer
    fbo = QOpenGLFramebufferObject(640, 480)
    assert fbo.bind()
    stage = Usd.Stage.Open(str(asset))
    cameras = Usd.Stage.Open("benchmarks/domain_coding/T01/evaluation/cameras.usda")
    cam = UsdGeom.Camera(cameras.GetPrimAtPath("/Review/perspective")).GetCamera(0)
    frustum = cam.frustum
    origin = Gf.Vec3d(frustum.position)
    engine = UsdImagingGL.Engine()
    engine.SetRendererPlugin("HdStormRendererPlugin")
    assert engine.GetCurrentRendererId() == "HdStormRendererPlugin"
    engine.SetRendererAov("color")
    engine.SetRenderViewport(Gf.Vec4d(0, 0, 640, 480))
    engine.SetRenderBufferSize(Gf.Vec2i(640, 480))
    params = UsdImagingGL.RenderParams()
    params.colorCorrectionMode = "sRGB"
    params.frame = Usd.TimeCode(0)
    light = Glf.SimpleLight()
    light.ambient = ambient = (0.01, 0.01, 0.01, 1.)
    material = Glf.SimpleMaterial()
    material.ambient = (0.2, 0.2, 0.2, 1.)
    material.specular = (0.1, 0.1, 0.1, 1.)
    material.shininess = 32.
    root = stage.GetPseudoRoot()

    def draw(i: int) -> float:
        before = time.perf_counter_ns()
        frustum.position = origin + Gf.Vec3d(0.13 * math.sin(i*math.tau/120), 0, 0)
        engine.SetCameraState(frustum.ComputeViewMatrix(), frustum.ComputeProjectionMatrix())
        light.position = (*frustum.position, 1.)
        light.transform = frustum.ComputeViewInverse()
        engine.SetLightingState([light], material, ambient)
        engine.Render(root, params)
        GL.glFinish()
        assert engine.IsConverged()
        return (time.perf_counter_ns()-before)/1e6

    first = draw(0)
    ready = (time.perf_counter_ns()-start)/1e6
    for i in range(30):
        draw(i)
    begin = time.perf_counter_ns()
    samples = [draw(i) for i in range(count)]
    fps = 1e9*count/(time.perf_counter_ns()-begin)
    for i in (0, 30):
        draw(i)
        assert fbo.toImage().save(str(out / f"view{i}.png"))
    print(json.dumps(dict(asset=str(asset), renderer=renderer, plugin=engine.GetCurrentRendererId(),
        init_to_first_ms=ready, first_draw_ms=first, mean_ms=mean(samples), median_ms=median(samples),
        p95_ms=sorted(samples)[math.ceil(.95*count)-1], max_ms=max(samples), fps=fps,
        over_24fps_budget=sum(x>1000/24 for x in samples), samples_ms=samples)))
    del draw, engine
    fbo.release()


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("asset", type=Path)
    parser.add_argument("out", type=Path)
    parser.add_argument("--count", type=int, default=480)
    args = parser.parse_args()
    run(args.asset, args.out, args.count)
