"""Standalone MaterialX. Only pinned core and format modules, never pxr."""
from pathlib import Path
import sys
import time
import resource
import re

w = Path(__file__).resolve().parents[2] / ".lab/compute04"
out = Path(sys.argv[1]).absolute()
assert out.parent==w and out.resolve()==out and out.is_dir()
assert re.fullmatch(r"(mat|timing)\.[A-Za-z0-9]{8}", out.name)
sys.path.insert(0, str(w/"mxpython"))
import MaterialX as mx

start = time.perf_counter()
lib = mx.createDocument()
files = mx.loadLibraries(["libraries"], mx.FileSearchPath(str(w/"mxpython/MaterialX")), lib)
assert mx.__version__ == "1.39.5" and files
print(mx.__version__, len(files), "library files", len(lib.getNodeDefs()), "definitions")
for name, rgb in [("red", (.95,.025,.01)), ("blue", (.01,.06,.95)), ("flat", (.95,.025,.01))]:
    doc = mx.createDocument()
    doc.setDataLibrary(lib)
    noise = doc.addNode("noise3d", "Grain", "float")
    noise.setInputValue("amplitude", 0. if name=="flat" else .7)
    noise.setInputValue("pivot", .5)
    color = doc.addNode("mix", "Tint", "color3")
    color.setInputValue("fg", mx.Color3(*rgb))
    color.setInputValue("bg", mx.Color3(.025))
    color.setConnectedNode("mix", noise)
    surface = doc.addNode("standard_surface", "Surface", "surfaceshader")
    surface.setInputValue("specular_roughness", .65)
    surface.setConnectedNode("base_color", color)
    doc.addMaterialNode("Cloth", surface)
    path = out / (name + ".mtlx")
    assert not path.exists() and not path.is_symlink()
    assert doc.validate()[0], doc.validate()
    mx.writeToXmlFile(doc, str(path))
    other = mx.createDocument()
    other.setDataLibrary(lib)
    mx.readFromXmlFile(other, str(path))
    for _ in range(10):
        assert other.validate()[0], other.validate()
    assert other.getNode("Surface").getConnectedNode("base_color").getName() == "Tint"
    assert other.getNode("Tint").getConnectedNode("mix").getName() == "Grain"
    assert other.getNode("Tint").getInput("fg").getValue() == mx.Color3(*rgb)
    assert other.getNode("Cloth").getConnectedNode("surfaceshader").getName() == "Surface"
    assert other.getNode("Grain").getInput("amplitude").getValue()==noise.getInput("amplitude").getValue()
    print(name, "valid", [(n.getName(), n.getNodeDef().getName()) for n in other.getNodes()])
    other.getNode("Surface").getInput("base_color").setNodeName("Missing")
    valid, message = other.validate()
    assert not valid
    print("broken", valid, message.strip())
print("elapsed_s", time.perf_counter()-start, "maxrss_kib",resource.getrusage(resource.RUSAGE_SELF).ru_maxrss)
with (out/"mx.maps").open("x") as dst:
    dst.write(Path("/proc/self/maps").read_text())
