import sys,csv,hashlib,base64,zipfile
from pathlib import Path
w=Path(__file__).parent
out=w/'wheels'
out.mkdir(exist_ok=True)
for l in (w/'torch.list').read_text().splitlines():
 name,v,d=l.split()
 root=Path.home()/'.cache/uv/archive-v0'/d
 record=next(root.glob('*.dist-info/RECORD'))
 tag=next(l[5:] for l in (record.parent/'WHEEL').read_text().splitlines() if l.startswith('Tag: '))
 path=out/(name.replace('-','_')+'-'+v+'-'+tag+'.whl')
 print(path,flush=True)
 with zipfile.ZipFile(path,'x') as z:
    for f,h,s in csv.reader(record.open()):
        p=root/f
        assert p.resolve().is_relative_to(root) and p.is_file(),f
        if h:
            with p.open('rb') as src:assert 'sha256='+base64.urlsafe_b64encode(hashlib.file_digest(src,'sha256').digest()).decode().strip('=')==h,f
        z.write(p,f)
