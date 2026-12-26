"""Offline staging from the reviewed 0.6A uv archives, no core wheel in resolver."""
from pathlib import Path
import json,csv,zipfile,base64,hashlib,re,sys
from email.parser import BytesParser
root,dest=map(Path,sys.argv[1:])
old=root/'.lab/physical06a'
dest.mkdir()
def digest(p):
    with p.open('rb') as f:return hashlib.file_digest(f,'sha256')
def norm(s):return re.sub('[-_.]+','-',s.lower())
def repack(folder,out):
    rec=folder/'RECORD'
    with zipfile.ZipFile(out,'x') as archive:
        for name,h,size in csv.reader(rec.open()):
            src=folder.parent/name
            assert src.resolve().is_relative_to(folder.parent.resolve()) and src.is_file()
            if h:assert 'sha256='+base64.urlsafe_b64encode(digest(src).digest()).decode().rstrip('=')==h,src
            elif src!=rec:raise ValueError(name)
            archive.write(src,name)
packages=json.loads((root/'reports/phase-0-6a/gen-packages.json').read_text())
archives=list((old/'cache/archive-v0').glob('*/*.dist-info'))
lines=[]
for pkg in packages:
    name,v=pkg['name'],pkg['version']
    if name in ('quadrants','genesis-world'):continue
    target=name.replace('-','_')+'-'+v
    wheels=list((old/'wheels').glob(target+'-*.whl'))
    if wheels:
        f=wheels[0]
    else:
        matches=[d for d in archives if d.name.lower()==target.lower()+'.dist-info']
        assert matches,(name,v)
        folder=matches[0]
        tag=next(t for t in BytesParser().parsebytes((folder/'WHEEL').read_bytes()).get_all('Tag') if not t.startswith('py2'))
        f=dest/(target+'-'+tag+'.whl')
        repack(folder,f)
    lines.append(f'{name}=={v} --hash=sha256:{digest(f).hexdigest()}')
print('\n'.join(sorted(lines)))
