"""Build a Qt-free wheel layout. PySide has DT_RPATH=$ORIGIN/Qt/lib."""
from pathlib import Path
import shutil


def runtime_files(modules: Path):
    for module in ("shiboken6", "pygments", "six.py", "numpy", "numpy.libs", "OpenGL",
                   "Qt.py", "Qt_convert_enum.py"):
        yield Path(module)
    for item in (modules/"PySide6").iterdir():
        if item.suffix == ".py" or item.name in ("support", "libpyside6.abi3.so.6.8"):
            yield item.relative_to(modules)
    for name in ("Core Gui Widgets OpenGL OpenGLWidgets Svg SvgWidgets Multimedia MultimediaWidgets "
                 "Network PrintSupport Xml Test UiTools Concurrent Help Sql").split():
        yield Path("PySide6")/f"Qt{name}.abi3.so"


if __name__ == "__main__":
    group = Path(__file__).resolve().parents[2]/".lab/h"
    modules = group/"modules"
    target = group/"runtime"
    if (target/"PySide6/Qt").exists():
        raise ValueError("Unexpected second Qt installation")
    for item in runtime_files(modules):
        (target/item).parent.mkdir(parents=True, exist_ok=True)
        if (modules/item).is_dir():
            shutil.copytree(modules/item, target/item, dirs_exist_ok=True,
                            ignore=shutil.ignore_patterns("__pycache__", "*.pyi"))
        else:
            shutil.copy2(modules/item, target/item)
