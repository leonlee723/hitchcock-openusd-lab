"""Closed set of visual research fixtures. Run from the original evidence root."""
import sys
from pathlib import Path
from verify_registry import ROOT, require, load

sys.path.insert(0,str(ROOT/'experiments/render06r1'))
from worker import digest, read, validate
from verify_buffers import verify

REPORT = 'reports/phase-0-6r-1/'
INDEX = load(REPORT+'local-files.json')
POLICY = load('reports/phase-0-6r-1-closeout/capability-profile.json')
LAB = Path.cwd()/'.lab/phase06r1.shVCGEgq'
JOB = LAB/'second'


def pinned(file: Path) -> str:
    row = INDEX[str(file.relative_to(Path.cwd()))]
    require(file.resolve()==file and file.stat().st_size==row['bytes'] and
            digest(file)==row['sha256'],'evidence')
    return row['sha256']


def facts(name: str) -> dict:
    require(name in POLICY['profiles'],'unknown fixture')
    out = JOB/'runs'/name
    receipt = pinned(out/'complete.json')
    verify(out,receipt)
    q = read(out/'request.json')
    validate(JOB,dict(q,size=tuple(q['size'])),dict(q,size=tuple(q['size'])))
    mode = POLICY['profiles'][name][0]
    status = read(out/'complete.json')['status']
    require(status==('DIAGNOSTIC_ONLY' if mode=='DIAGNOSTIC_ONLY' else 'ACCEPTED_BUFFER'),'status')
    mapping = None
    if mode=='EXPLICIT_ADAPTER':
        mapping = digest(ROOT/REPORT/'mapping.json')
        proof = load(REPORT+'mapping.json')
        require(q['closure']['fixtures2/instances.usda']==proof['source'] and
                proof['mapping']['/World/Props/Ball']['source']=='Sphere' and
                'def Mesh "Ball"' in (JOB/q['source']).read_text() and
                load(REPORT+'controls.json')['geometry']['adapt']['Ball']['pixels']==3504,'adapter')
    return dict(name=name,profile=POLICY['name'],revision=q['revision'],source=q['receipt'],
                receipt=receipt,device=q['device'],adapter=mode,mapping=mapping,publish=False)


def accept(packet: dict, features: list[str]) -> dict:
    require(packet.get('publish') is False,'publish')
    expected = facts(packet['name'])
    require(packet==expected,'identity')
    mode,*allowed = POLICY['profiles'][packet['name']]
    require(isinstance(features,list) and all(isinstance(f,str) for f in features),'features')
    require(not set(features).intersection(POLICY['unsupported']),'UNSUPPORTED')
    require(set(features)<=set(allowed),'UNVERIFIED')
    diagnostic = mode=='DIAGNOSTIC_ONLY'
    require(diagnostic or features,'empty')
    return dict(raw=True,diagnostic=diagnostic,semantic=not diagnostic,publish=False,mode=mode)
