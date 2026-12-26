from pathlib import Path
import json,hashlib
for stage in ['phase-0-4','phase-0-5']:
 d=Path('reports')/stage
 paths=(d/'delivery').read_text().splitlines()
 declared=[line.split('  ',1)[1] for line in (d/'checksums.sha256').read_text().splitlines()]
 assert sorted(paths)==sorted(declared+[str(d/'checksums.sha256')])
 files=json.loads((d/'local-files.json').read_bytes())
 for f,v in files.items():
    p=Path(f)
    with p.open('rb') as src:
        assert p.stat().st_size==v['bytes'] and hashlib.file_digest(src,'sha256').hexdigest()==v['sha256'],f
 print(stage,len(paths),len(files),'verified')
