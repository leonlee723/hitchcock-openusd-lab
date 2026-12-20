"""Exercise Git subtree with a local two-package upstream. No GitHub or project writes."""
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys

SCRIPT = Path(__file__).resolve().parents[1] / "scripts/subtrees.py"


def test_subtree_lifecycle(tmp_path):
    upstream, project, fresh = (tmp_path / name for name in ("upstream", "project", "fresh"))
    env = dict(os.environ, GIT_CONFIG_NOSYSTEM="1", GIT_CONFIG_GLOBAL=os.devnull,
               GIT_ALLOW_PROTOCOL="file", GIT_CONFIG_COUNT="1",
               GIT_CONFIG_KEY_0=f"url.{upstream.as_uri()}.insteadOf",
               GIT_CONFIG_VALUE_0="https://github.com/OpenHands/software-agent-sdk.git",
               GIT_AUTHOR_NAME="Fixture", GIT_COMMITTER_NAME="Fixture",
               GIT_AUTHOR_EMAIL="test@example.invalid", GIT_COMMITTER_EMAIL="test@example.invalid",
               GIT_MERGE_AUTOEDIT="no")
    for key in ("GIT_DIR", "GIT_WORK_TREE", "GIT_INDEX_FILE", "GIT_COMMON_DIR"):
        env.pop(key, None)

    def run(repo, *args, fail=False):
        result = subprocess.run(args, cwd=repo, env=env, text=True, stdout=subprocess.PIPE,
                                stderr=subprocess.STDOUT, timeout=30)
        assert (result.returncode != 0) == fail, (args, result.stdout)
        return result.stdout.strip()

    def git(repo, *args, **kwargs):
        return run(repo, "git", *args, **kwargs)

    def commit(repo, title):
        git(repo, "add", ".")
        git(repo, "commit", "-qm", title)
        return git(repo, "rev-parse", "HEAD")

    def release(number):
        sha = commit(upstream, f"release {number}")
        git(upstream, "tag", "v" + number)
        return sha

    def tool(repo, *args, **kwargs):
        return run(repo, sys.executable, "-B", "scripts/subtrees.py", *args, **kwargs)

    for repo in (upstream, project, fresh):
        repo.mkdir()
        git(repo, "init", "-q")
    git(upstream, "config", "uploadpack.allowFilter", "true")
    git(upstream, "config", "uploadpack.allowAnySHA1InWant", "true")
    (upstream / "LICENSE").write_text("example")
    (upstream / "unrelated").write_text("excluded")
    for name in ("sdk", "tools"):
        pkg = upstream / ("openhands-" + name)
        lib = pkg / "openhands" / name
        lib.mkdir(parents=True)
        (pkg / "pyproject.toml").write_text("# fixture")
        (lib / "__init__.py").write_text("value = 1\n")
    (project / "scripts").mkdir()
    shutil.copy(SCRIPT, project / "scripts")
    commit(project, "initial")
    v1 = release("1.0.0")
    assert "Tag SHA mismatch" in tool(project, "pin", "openhands", "1.0.0", "0" * 40, fail=True)
    tool(project, "pin", "openhands", "1.0.0", v1)
    tool(project, "sync", "openhands", fail=True)
    commit(project, "pin v1")
    tool(project, "sync", "openhands")
    assert not list((project / "third_party").rglob("unrelated"))
    lock = Path("third_party/upstreams.json")
    initial = (project / lock).read_bytes()
    split = json.loads(initial)["openhands"]["packages"]["openhands-sdk"]["split"]
    git(fresh, "fetch", "--quiet", project.as_uri(), "HEAD")
    git(fresh, "checkout", "--detach", "FETCH_HEAD")
    git(fresh, "cat-file", "-e", split, fail=True)
    assert tool(fresh, "verify", "openhands").count("pristine") == 2
    git(fresh, "cat-file", "-e", split)
    print("PASS tag check, clean-tree guard, pair import and fresh clone split reconstruction")

    module = Path("openhands-sdk/openhands/sdk")
    other = Path("openhands-tools/openhands/tools/__init__.py")
    local = fresh / "third_party" / module / "__init__.py"
    local.write_text("value = 42\n")
    commit(fresh, "Hitchcock customization")
    (upstream / module / "new.py").write_text("feature = True\n")
    (upstream / other).write_text("value = 2\n")
    v2 = release("1.1.0")
    tool(fresh, "pin", "openhands", "1.1.0", v2)
    commit(fresh, "pin v2")
    tool(fresh, "sync", "openhands")
    stable = git(fresh, "rev-parse", "HEAD")
    tool(fresh, "sync", "openhands")
    assert git(fresh, "rev-parse", "HEAD") == stable
    assert local.read_text() == "value = 42\n" and local.with_name("new.py").exists()
    assert (fresh / "third_party" / other).read_text() == "value = 2\n"
    print("PASS non-overlapping changes merged, both packages updated, repeat sync idempotent")

    (fresh / lock).write_bytes(initial)
    commit(fresh, "restore v1 lock")
    tool(fresh, "sync", "openhands")
    assert not local.with_name("new.py").exists() and local.read_text() == "value = 42\n"
    assert (fresh / "third_party" / other).read_text() == "value = 1\n"
    print("PASS rollback both packages while keeping local edit")

    (upstream / module / "__init__.py").write_text("value = 3\n")
    v3 = release("1.2.0")
    tool(fresh, "pin", "openhands", "1.2.0", v3)
    commit(fresh, "pin overlapping change")
    tool(fresh, "sync", "openhands", fail=True)
    assert git(fresh, "diff", "--name-only", "--diff-filter=U") == str(local.relative_to(fresh))
    git(fresh, "merge", "--abort")
    assert local.read_text() == "value = 42\n"
    tool(fresh, "sync", "openhands", fail=True)
    local.write_text("value = 42 + 3\n")
    git(fresh, "add", str(local))
    git(fresh, "commit", "--no-edit")
    tool(fresh, "sync", "openhands")
    assert local.read_text() == "value = 42 + 3\n"
    assert (fresh / "third_party" / other).read_text() == "value = 2\n"
    assert "local changes" in tool(fresh, "verify", "openhands")
    assert not git(fresh, "status", "--porcelain")
    assert git(upstream, "rev-parse", "HEAD") == v3
    print("PASS same-line conflict, abort, manual resolution, resume and upstream unchanged")
