import sys
from pathlib import Path
sys.path.insert(0,str(Path.cwd()/"scripts/opendcc"))
from managed_world import launch
launch(*sys.argv[1:],setup=Path(__file__).parent/"race",extras=dict(TEST_CASE="race"))
