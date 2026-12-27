"""Pinned 0.6R.1 CPU host with a separate, unpublished fixture closure."""

from pathlib import Path
import sys, subprocess, time
import numpy as np
from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "render06r1_closeout"))
from evidence import JOB, identity, observe, raw, load, REPORT
from worker import digest, environment, read, save, PASSES

root = Path(sys.argv[1])
assert (
    root.resolve() == root
    and root.parent.name in ("hard","hard2","merge","main") and root.parent.parent.name.startswith("phase07-closeout.")
    and root.parent.parent.parent == Path.cwd() / ".lab"
)
pins = load(REPORT + "build-identity.json")["second"]
for name in ("coupon", "pair"):
    src = root / "fixtures2" / (name + ".usda")
    assert src.resolve() == src and not src.stat().st_mode & 0o222
    pre = read(root / "preflight.json")[str(src.relative_to(root))]
    assert (
        pre["closure"] == {str(src.relative_to(root)): digest(src)}
        and pre["status"] == "EXACT_NATIVE"
        and pre["up"] == "Y"
        and pre["unit"] == 1
    )
    assert read(root / "assets.json")["samples"][name]["sha"] == digest(src)
    kind = "complex" if name == "pair" else "adapt"
    ref = read(JOB / "runs" / ("CPU_" + kind + "_0") / "request.json")
    elf = identity(JOB, "CPU", ref)
    exe = JOB / ref["exe"]
    pin = pins["host"]["sha256"] if name == "coupon" else pins["artifacts"][str(exe)]
    assert digest(exe) == pin and ref["device"] == "CPU"
    out = root / ("cpu-" + name)
    out.mkdir()
    env = environment(JOB, out, "CPU")
    if name == "pair":
        env["REFINE_TEST"] = "1"
    cmd = list(
        map(str, ["taskset", "-c", "0-3", exe, src, "/World/Cameras/Front", 0, 320, 180, "CPU", 8])
    )
    rec = dict(
        cmd=cmd, env=env, elf=elf, published=False, source=digest(src), host=pin, preflight=pre
    )
    save(out / "request.json", rec)
    with (out / "stdout").open("x") as so, (out / "stderr").open("x") as se:
        start = time.monotonic()
        r = subprocess.run(cmd, cwd=out, env=env, stdout=so, stderr=se, timeout=150)
        rec.update(rc=r.returncode, wall=time.monotonic() - start)
        save(out / "process.json", rec)
        r.check_returncode()
    observe(JOB, out, "CPU")
    data = raw(out)
    pic = data["color"][:, :, :3]
    assert pic.std() > 0.01 and digest(src) == rec["source"]
    Image.fromarray(np.uint8(np.clip(pic, 0, 1) ** (1 / 2.2) * 255)).save(out / "preview.png")
    rec.update(
        hashes={n: digest(out / (n + ".bin")) for n in PASSES},
        ids=np.unique(data["primId"]).tolist(),
        std=float(pic.std()),
    )
    save(out / "complete.json", rec)
    print(name, rec["wall"], rec["ids"], rec["std"])
