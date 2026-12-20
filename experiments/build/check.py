"""Verify built distributions inside a clean, network-disabled environment."""
from email.parser import BytesParser
from importlib.metadata import distribution, version
from pathlib import Path
import runpy
import sys
import time
from zipfile import ZipFile


def verify(name: str, pinned: str) -> None:
    stem = f"{name.replace('-', '_')}-{pinned}"
    wheel = Path(sys.prefix).parent / "wheels" / f"{stem}-py3-none-any.whl"
    info = f"{stem}.dist-info"
    installed = distribution(name)
    assert installed.version == pinned
    with ZipFile(wheel) as archive:
        assert archive.testzip() is None
        metadata = BytesParser().parsebytes(archive.read(f"{info}/METADATA"))
        assert metadata["Name"].lower().replace("_", "-") == name and metadata["Version"] == pinned
        assert archive.read(f"{info}/licenses/LICENSE")
        if name == "strands-agents":
            assert archive.read(f"{info}/licenses/NOTICE")
            assert archive.read("strands/models/model_info.json")
        count = 0
        for member in archive.namelist():
            if member.startswith(info + "/") or member.endswith("/"):
                continue
            path = installed.locate_file(member)
            assert path.resolve().is_relative_to(Path(sys.prefix))
            assert path.read_bytes() == archive.read(member), member
            count += 1
        assert count > 0
        print("PASS metadata, license, installed payload", name, pinned, count)


def native_probes() -> None:
    from func_timeout import func_timeout, FunctionTimedOut
    from grpc._cython import cygrpc
    from lupa import LuaRuntime
    import tree_sitter
    import tree_sitter_bash

    assert func_timeout(1, sum, args=([20, 22],)) == 42
    try:
        func_timeout(0.05, time.sleep, args=(0.2,))
    except FunctionTimedOut:
        print("PASS func-timeout normal and timeout paths")
    else:
        raise AssertionError("timeout not enforced")
    parser = tree_sitter.Parser(tree_sitter.Language(tree_sitter_bash.language()))
    root = parser.parse(b"echo ok").root_node
    assert root.type == "program" and not root.has_error
    assert LuaRuntime().eval("6 * 7") == 42
    assert cygrpc.__file__.endswith(".so")
    for name in ("tree-sitter", "tree-sitter-bash", "lupa", "grpcio"):
        print("PASS native probe", name, version(name))


if __name__ == "__main__":
    from pydantic_core import from_json

    assert from_json(b"[42]") == [42]
    print("PASS pydantic-core", version("pydantic-core"))
    if sys.argv[1] == "core":
        verify("strands-agents", "1.70.0")
    else:
        verify("openhands-sdk", "1.73.1")
        verify("openhands-tools", "1.73.1")
        verify("func-timeout", "4.3.5")
        native_probes()
    sys.argv.append("--wheel")
    runpy.run_path(str(Path(__file__).parents[1] / "runtime/sdk_smoke.py"), run_name="__main__")
