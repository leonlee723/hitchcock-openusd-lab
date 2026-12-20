#!/usr/bin/env python3
"""Pin selected Git trees, then add or merge them as squashed subtrees."""
import argparse
import json
import os
from pathlib import Path, PurePosixPath
import re
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parents[1]
LOCK = ROOT / "third_party/upstreams.json"
PROJECTS = {
    "strands": ("https://github.com/strands-agents/harness-sdk.git", "python/v", ("strands-agents",)),
    "openhands": ("https://github.com/OpenHands/software-agent-sdk.git", "v",
                  ("openhands-sdk", "openhands-tools")),
}


def git(*args, cwd=ROOT, data=None, env=None):
    return subprocess.check_output(["git", *args], cwd=cwd, input=data, env=env).decode().strip()


def check(condition, message):
    if not condition:
        raise SystemExit(message)


def snapshot(package, tree, cwd=ROOT):
    # --squash stores the tree and split ID, but not the split commit in a new clone.
    # A deterministic root commit can be recovered from that tree without the remote.
    env = os.environ.copy()
    for role in ("AUTHOR", "COMMITTER"):
        env[f"GIT_{role}_NAME"] = "Hitchcock upstream"
        env[f"GIT_{role}_EMAIL"] = "upstream@hitchcock.invalid"
        env[f"GIT_{role}_DATE"] = "2000-01-01T00:00:00+0000"
    return git("-c", "commit.gpgsign=false", "commit-tree", tree,
               "-m", f"Filtered upstream tree for {package}", cwd=cwd, env=env)


def selection(package):
    if package == "strands-agents":
        return "strands-py", "src/strands", {
            "strands-py/" + name: name for name in
            ("LICENSE", "NOTICE", "README.md", "hatch_build.py", "pyproject.toml")
        } | {"shared/model-info.json": "src/strands/models/model_info.json"}
    return package, "openhands/" + package.split("-")[1], {
        "LICENSE": "LICENSE", package + "/pyproject.toml": "pyproject.toml"}


def filtered_tree(repo, package, commit):
    base, runtime, extra = selection(package)
    paths = [base + "/" + runtime, *extra]
    entries = {}
    for line in git("ls-tree", "-rz", commit, "--", *paths, cwd=repo).split("\0"):
        if not line:
            continue
        meta, path = line.split("\t", 1)
        if path in extra:
            target = extra[path]
        else:
            check(path.startswith(paths[0] + "/"), "Unexpected source path")
            if base != "strands-py" and PurePosixPath(path).name in {"AGENTS.md", "README.md"}:
                continue
            target = path[len(base) + 1:]
        check(meta.split()[0] in {"100644", "100755"} and target not in entries,
              f"Unexpected mode or duplicate: {path}")
        entries[target] = meta
    check(set(extra.values()) <= entries.keys() and runtime + "/__init__.py" in entries,
          f"Missing required source in {package}")
    # Fetch only selected blobs, in one batch. No upstream checkout or code execution.
    blobs = sorted({meta.split()[-1] for meta in entries.values()})
    git("fetch", "--quiet", "--no-tags", "--no-write-fetch-head", "--filter=blob:none",
        "origin", "--stdin", cwd=repo, data=("\n".join(blobs) + "\n").encode())
    git("read-tree", "--empty", cwd=repo)
    index = "".join(f"{entries[path]}\t{path}\0" for path in sorted(entries))
    git("update-index", "-z", "--index-info", data=index.encode(), cwd=repo)
    tree = git("write-tree", cwd=repo)
    split = snapshot(package, tree, repo)
    git("fetch", "--quiet", "--no-tags", "--no-write-fetch-head", str(repo),
        split + ":refs/hitchcock/upstream/" + split)
    print(package, len(entries), "files", tree, split, flush=True)
    return {"path": base, "tree": tree, "split": split}


def fetch(project, version, commit):
    url, prefix, packages = PROJECTS[project]
    check(re.fullmatch(r"[0-9]+\.[0-9]+\.[0-9]+", version), "Expected X.Y.Z")
    check(re.fullmatch("[0-9a-f]{40}", commit), "Supply the reviewed Git SHA")
    tag = prefix + version
    with tempfile.TemporaryDirectory() as repo:
        git("init", "-q", cwd=repo)
        git("remote", "add", "origin", url, cwd=repo)
        git("config", "remote.origin.promisor", "true", cwd=repo)
        git("config", "remote.origin.partialclonefilter", "blob:none", cwd=repo)
        git("fetch", "--no-tags", "--depth=1", "--filter=blob:none",
            "origin", "refs/tags/" + tag, cwd=repo)
        check(git("rev-parse", "FETCH_HEAD^{commit}", cwd=repo) == commit, "Tag SHA mismatch")
        selected = {p: filtered_tree(repo, p, commit) for p in packages}
    return dict(repository=url, version=version, tag=tag, commit=commit, packages=selected)


def baseline(package):
    prefix = "third_party/" + package
    last = git("log", "-1", "--format=%H", "--grep=^git-subtree-dir: " + prefix + "/*$", "HEAD")
    if not last:
        return None
    tree = git("rev-parse", last + "^{tree}")
    split = snapshot(package, tree)
    check("git-subtree-split: " + split in git("show", "-s", "--format=%B", last).splitlines(),
          "Unrecognized subtree baseline: " + package)
    return split


def sync(project, pin, verify):
    url, prefix, packages = PROJECTS[project]
    check(re.fullmatch(r"[0-9]+\.[0-9]+\.[0-9]+", pin["version"])
          and re.fullmatch("[0-9a-f]{40}", pin["commit"]), "Invalid version or commit")
    check(pin["repository"] == url and pin["tag"] == prefix + pin["version"]
          and set(pin["packages"]) == set(packages), "Inconsistent upstream lock")
    for package in packages:
        item = pin["packages"][package]
        path = "third_party/" + package
        old = baseline(package)
        split = item["split"]
        check(item["path"] == selection(package)[0]
              and all(re.fullmatch("[0-9a-f]{40}", x) for x in (split, item["tree"])),
              "Invalid path, split or tree")
        if old != split:
            check(not verify, "Baseline differs from lock: " + package)
            # Historical squash trees remain reachable even if local split refs are absent.
            if subprocess.run(["git", "cat-file", "-e", item["tree"] + "^{tree}"], cwd=ROOT,
                              stderr=subprocess.DEVNULL).returncode:
                check(fetch(project, pin["version"], pin["commit"]) == pin, "Rebuilt lock differs")
            check(snapshot(package, item["tree"]) == split, "Split does not match tree")
            action = "merge" if old else "add"
            message = f"{action.capitalize()} {package} {pin['tag']} from {pin['commit']}"
            result = subprocess.run(["git", "subtree", action, "--prefix=" + path, "--squash",
                                     "-m", message, split], cwd=ROOT)
            check(result.returncode == 0, f"Stopped at {package}. Inspect git status before continuing.")
        check(baseline(package) == split and git("rev-parse", split + "^{tree}") == item["tree"],
              "Unexpected subtree history")
        current = git("rev-parse", "HEAD:" + path)
        print(package, split, "pristine" if current == item["tree"] else "local changes")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="action", required=True)
    pin = commands.add_parser("pin")
    pin.add_argument("project", choices=PROJECTS)
    pin.add_argument("version")
    pin.add_argument("commit")
    for command in ("sync", "verify"):
        commands.add_parser(command).add_argument("project", nargs="?", choices=PROJECTS)
    args = parser.parse_args()
    lock = json.loads(LOCK.read_text()) if LOCK.exists() else {}
    if args.action == "pin":
        LOCK.parent.mkdir(exist_ok=True)
        lock[args.project] = fetch(args.project, args.version, args.commit)
        LOCK.write_text(json.dumps(lock, sort_keys=True, indent=2) + "\n")
        return
    if args.action == "sync":
        check(not git("status", "--porcelain"), "Commit the reviewed lock on a clean branch first")
    for project in ([args.project] if args.project else PROJECTS):
        sync(project, lock[project], args.action == "verify")


if __name__ == "__main__":
    main()
