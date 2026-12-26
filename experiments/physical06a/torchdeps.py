from pathlib import Path
import sys,re
root=Path.home()/'.cache/uv/archive-v0'
pkg=next(p for p in root.glob('*/torch-2.8.0+cu128.dist-info') if 'cp312' in (p/'WHEEL').read_text())
for k,v in re.findall('Requires-Dist: (nvidia-[^=]+|triton)==([^;]+);', (pkg/'METADATA').read_text())+[('torch','2.8.0+cu128')]:
 paths=[p for p in root.glob('*/'+k.replace('-','_')+'-'+v+'.dist-info') if 'cp312' in (p/'WHEEL').read_text() or 'py3' in (p/'WHEEL').read_text()]
 print(k,v,paths[0].parent.name if paths else '-')
