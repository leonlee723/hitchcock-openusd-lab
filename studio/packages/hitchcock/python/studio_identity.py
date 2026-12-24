"""Studio-only Qt imports, after QApplication initialization."""
from pathlib import Path


def studio_probe() -> dict:
    import Qt
    import shiboken6
    import PySide6
    from PySide6 import QtCore
    from hitchcock.sdk_identity import ROOT, SDK, check, check_native, probe

    result = probe()
    check_native(result["maps"], True)
    modules = SDK.parent / ("packages" if SDK == ROOT / "sdk" else "runtime")
    imports = {m.__name__: str(Path(m.__file__).resolve()) for m in (Qt, PySide6, QtCore, shiboken6)}
    check(all(Path(file).is_relative_to(modules) for file in imports.values()), "foreign binding")
    check(Qt.__binding__ == "PySide6" and
          QtCore.qVersion() == PySide6.__version__ == shiboken6.__version__ == "6.8.3", "wrong Qt")
    plugin = next(p for p in result["maps"] if p.endswith("/libqxcb.so"))
    abi = QtCore.QPluginLoader(plugin).metaData()["version"]
    check(abi >> 8 == 0x0608, "wrong QPA ABI")
    return dict(**result, imports=imports, binding=Qt.__binding__, qt=QtCore.qVersion(),
                pyside=PySide6.__version__, shiboken=shiboken6.__version__, qpa_abi=abi)
