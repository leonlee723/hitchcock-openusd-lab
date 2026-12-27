"""Dedicated application entry for enrolled, generated worlds only."""

import json, os, sys, shutil
from pathlib import Path
from uuid import uuid4

repo = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(repo / "src"))
from hitchcock.sdk_identity import BUILD_ID, digest
from hitchcock.world import managed_store, key, identity
from hitchcock.managed_client import Session
from hitchcock.protocol import require, Failure

PIN = "51674cd96a4b27750393342b385db4e07599c7be545a0a4160311efaadca55b4"
ui = repo / "studio/packages/hitchcock/python/world"


def release():
    candidates = [
        p for p in (repo / ".lab/h").glob("release.*/stage/manifest.json") if digest(p) == PIN
    ]
    require(len(candidates) == 1, "IDENTITY_MISMATCH")
    root = candidates[0].resolve().parent
    m = json.loads((root / "manifest.json").read_bytes())
    require(m["build_id"] == BUILD_ID, "IDENTITY_MISMATCH")
    for name in ("host/bin/dcc_base.bin", "sdk/plugin/usd/hdStorm.so", "sdk/lib/libusd_usd.so"):
        require(digest(root / name) == m["files"][name]["sha256"], "IDENTITY_MISMATCH")
    return root


def location(name):
    import re

    require(re.fullmatch("[A-Za-z0-9][A-Za-z0-9._-]{0,79}", name), "BAD_PATH")
    p = repo / ".lab" / name / "world-lab"
    require(p.resolve() == p, "BAD_PATH")
    return p


def provision(name, axis):
    from synthetic_world import seal, generate
    from hitchcock.world import MANAGED
    import time

    require(axis in ("Y", "Z"), "INVALID_INPUT")
    store = location(name)
    if not store.exists():
        store.mkdir(mode=0o700, parents=True)
        seal(
            store / "enrollment.json",
            dict(
                profile="synthetic-ui@1", store=str(store), sdk=BUILD_ID, identity=key(identity())
            ),
        )
    managed_store(store)
    task = "session" + uuid4().hex
    root = store / task
    root.mkdir(mode=0o700)
    generate(root, task, axis == "Z")
    prop = root / f"project-{task}.json"
    spec = json.loads(prop.read_bytes())
    spec.update(
        profile="managed-lab@1",
        reviewer="operator-" + uuid4().hex,
        role="synthetic-editor",
        session=task,
        root=str(root),
        allowed=spec["targets"][0].rsplit("/", 1)[0],
        operations=list(MANAGED),
        expires=time.time() + 14400,
        identity=identity(),
    )
    index = root / task / "current.json"
    state = json.loads(index.read_bytes())
    state["project"] = key(spec)
    for path, value in ((prop, spec), (index, state)):
        temp = path.with_suffix(".new")
        seal(temp, value)
        os.replace(temp, path)
    grants = store / "grants"
    grants.mkdir(exist_ok=True, mode=0o700)
    seal(grants / task, dict(spec=key(spec), initial=state["history"][0]))
    print(task)


def serve(c):
    raw = sys.stdin.buffer.read(65537)
    require(len(raw) <= 65536, "INVALID_INPUT")
    m = json.loads(raw)
    action = m["action"]
    try:
        require(
            not set(m).difference(
                {"id", "action", "revision", "gesture", "op", "selection", "intent"}
            ),
            "INVALID_INPUT",
        )
        if action == "inspect":
            result = c.inspect()
        elif action == "plan":
            result = c.review(m["revision"], m["op"], m["gesture"])
        elif action == "confirm":
            result = c.confirm(m["intent"], m["gesture"])
        else:
            raise Failure("BAD_SCOPE", "unknown action")
        reply = dict(ok=True, out=result)
    except Failure as exc:
        reply = dict(ok=False, error=exc.code)
    data = json.dumps(dict(reply, id=m["id"], session=c.task)).encode()
    require(len(data) <= 65536, "RESOURCE_LIMIT")
    sys.stdout.buffer.write(data)


def launch(name, task, label, *, setup=ui, extras=None):
    import re

    os.umask(0o077)
    root = release()
    store = managed_store(location(name))
    c = Session(task, store=store)
    v = c.inspect()
    require(v["writable"] and v["identity"] == identity(), "BAD_SCOPE")
    scene = c.dir / v["record"]["root"]
    require(scene.parent == c.dir and scene.resolve() == scene, "BAD_PATH")
    require(re.fullmatch("[a-zA-Z0-9_-]{1,60}", label), "BAD_PATH")
    out = store.parent / label
    out.mkdir()
    host = root / "host"
    app = out / "app"
    (app / "bin").mkdir(parents=True)
    exe = app / "bin/dcc_base.bin"
    shutil.copy2(host / "bin/dcc_base.bin", exe)
    for n in ("lib", "plugin", "configs", "packages", "i18n"):
        (app / n).symlink_to(host / n)
    home = out / "home"
    home.mkdir()
    (out / "session.json").write_text(
        json.dumps(
            dict(
                repo=str(repo),
                name=name,
                scene=str(scene),
                identity=v["identity"],
                release=str(root),
                manifest=PIN,
                bridge=digest(ui / "command_bridge.py"),
            )
        )
    )
    paths = [
        setup,
        ui,
        root / "src",
        root / "sdk/lib/python3.12/site-packages",
        host / "lib/python3.12/site-packages",
        root / "packages",
    ]
    libs = [
        root / "sdk/lib",
        host / "lib",
        host / "plugin/opendcc",
        host / "plugin/usd",
        root / "lib",
        root / "packages/PySide6",
        root / "packages/shiboken6",
        *sorted(host.glob("packages/*/lib")),
    ]
    env = dict(
        HOME=str(home),
        TMPDIR=str(home),
        CUDA_CACHE_PATH=str(home / "cuda"),
        XDG_CACHE_HOME=str(home / "cache"),
        PATH="/usr/bin:/bin",
        LANG="C.UTF-8",
        DISPLAY=os.environ["DISPLAY"],
        XAUTHORITY=os.environ.get("XAUTHORITY", str(Path.home() / ".Xauthority")),
        __NV_PRIME_RENDER_OFFLOAD="1",
        __GLX_VENDOR_LIBRARY_NAME="nvidia",
        PXR_WORK_THREAD_LIMIT="4",
        PYTHONNOUSERSITE="1",
        PYTHONDONTWRITEBYTECODE="1",
        PYTHONHOME=str(root / "runtimes/python"),
        PYTHONPATH=":".join(map(str, paths)),
        QT_PLUGIN_PATH=str(root / "plugins/qt"),
        QT_PREFERRED_BINDING="PySide6",
        LD_LIBRARY_PATH=":".join(map(str, libs)),
        OCIO=str(repo / "scripts/opendcc/studio.ocio"),
        PXR_PLUGINPATH_NAME=f"{root}/sdk/lib/usd:{root}/sdk/plugin/usd",
    )
    os.chdir(out)
    os.execve(exe, [str(exe), str(scene)], env | (extras or {}))


if __name__ == "__main__":
    os.umask(0o077)
    action, name, *args = sys.argv[1:]
    if action == "provision":
        provision(name, *args)
    elif action == "open":
        launch(name, *args)
    elif action == "serve":
        serve(Session(*args, store=managed_store(location(name))))
    else:
        raise SystemExit("provision SPACE Y|Z or open SPACE SESSION RUN")
