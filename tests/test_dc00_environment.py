from pathlib import Path
import subprocess


def test_local_execution(tmp_path: Path) -> None:
    launcher = Path(__file__).resolve().parents[1]/"environments/dc00-python.sh"
    (tmp_path/"parameters.json").write_text("{}")
    (tmp_path/"generator.py").write_text("""
from pathlib import Path
import sys
from pxr import Usd
assert Usd.GetVersion() == (0, 26, 11)
assert not Path('/home').exists() and not Path('/usd/bin').exists()
assert not Path('/task/reports').exists()
assert sys.argv[1:] == ['--params','parameters.json','--output','asset.usda','--seed','0']
try:
    Path('parameters.json').write_text('changed')
except OSError:
    pass
else:
    raise AssertionError('input is writable')
assert Usd.Stage.CreateNew('asset.usda')
""")
    subprocess.run(["bash", str(launcher)], cwd=tmp_path, check=True)
    assert (tmp_path/"asset.usda").is_file()
    assert (tmp_path/"parameters.json").read_text() == "{}"
