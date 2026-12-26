"""Validate local captured render receipts before consumption. No publication."""
from pathlib import Path
import json,hashlib

def file_hash(path:Path)->str:
    with path.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()

def consume(out:Path, request:str, identity:str)->dict:
    def regular(name:str)->Path:
        p=out/name
        if p.name!=name or p.resolve()!=p or not p.is_file() or p.stat().st_nlink!=1:
            raise ValueError('INVALID_ARTIFACT')
        return p
    rec=json.loads(regular('complete.json').read_bytes())
    if rec['request']!=request or file_hash(regular('request.json'))!=request:
        raise ValueError('STALE_REVISION')
    q=json.loads(regular('request.json').read_bytes())
    if rec['rc'] or rec['published'] or rec['job']!=out.name or q['library']!=identity or q['publish']:
        raise ValueError('WRONG_BUILD')
    w,h=q['size']
    for buf,n in {'color':4,'depth':1,'normal':3,'primId':1,'instanceId':1}.items():
        if rec['files'].get(buf+'.bin',[None])[0]!=4*w*h*n:
            raise ValueError('SHAPE')
    for name,(length,digest) in rec['files'].items():
        p=regular(name)
        if p.stat().st_size!=length or file_hash(p)!=digest:
            raise ValueError('INVALID_ARTIFACT')
    if not rec['stats']['rgb'][0]>.02 or rec['stats']['rgb'][2]<=100:
        raise ValueError('DARK')
    return rec
