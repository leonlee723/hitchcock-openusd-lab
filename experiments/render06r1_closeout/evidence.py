"""Recompute measurements from read-only raw evidence. Print JSON to stdout."""
import itertools
import json
import os
import subprocess
import numpy as np
from capability_guard import LAB, JOB, REPORT, load, pinned, require, read, digest, validate, verify
from verify_registry import git
from worker import PASSES, verify_kernel, SDK

DEVICES = ('CPU','CUDA','OPTIX')
KINDS = dict(base='fixtures2/base.usda',adapt='fixtures2/adapt.usda',
             complex='fixtures2/complex.usda',physics='scenes0/SOURCE_PRISTINE/lit.usda')


def identity(job, device, q):
    pin=load(REPORT+'build-identity.json')[job.name]
    require(git('rev-parse','HEAD:third_party/cycles')==pin['tree'],'source')
    plugin=job/'install/hydra/hdCycles.so'
    require(digest(plugin)==pin['plugin']['sha256']==q['library'],'plugin')
    require(pin['plugin']['id'] in subprocess.check_output(['readelf','-n',plugin],text=True),'ELF')
    require(digest(job/q['exe'])==q['host'] and digest(SDK/'usd-sdk-manifest.json')==q['sdk'],'ABI')
    if device!='CPU':
        verify_kernel(job,device,pin['kernel'])
    return pin['plugin']['id']


def observe(job, out, device):
    log=(out/'stdout').read_text()
    maps={line.split()[-1] for line in (out/'maps').read_text().splitlines() if '/' in line}
    for key in ['device '+device,'renderer HdCyclesPlugin','samples 8','converged ',
                'cycles:integrator:seed default 0 effective 0']:
        require(key in log,key)
    require({p for p in maps if p.endswith('/hdCycles.so')}=={str(job/'install/hydra/hdCycles.so')},'maps')
    usd=[p for p in maps if '/libusd_' in p]
    require(usd and all(p.startswith(str(SDK/'lib')+'/') for p in usd),'USD')
    if device!='CPU':
        require('CUDA_NVIDIA' in log and any('/libcuda.so' in p for p in maps),'GPU')
    if device=='CUDA':
        require('Using precompiled kernel' in log,'CUDA')
    if device=='OPTIX':
        require(all(s in log for s in ('OptiX: Loading module from ','OptiX: modules created in ','OptiX BVH'))
                and any('/libnvoptix.so' in p for p in maps),'OPTIX')


def raw(out):
    result={}
    for name,c in zip(PASSES,(4,1,3,1,1),strict=True):
        v=np.fromfile(out/(name+'.bin'),'<i4' if name.endswith('Id') else '<f4').reshape(180,320,c)[::-1]
        require(np.isfinite(v).all(),name)
        result[name]=v
    return result


def compare(out, reference, adapt):
    a,b=raw(out),raw(reference)
    rgb=float(np.mean(np.abs(a['color'][:,:,:3]-b['color'][:,:,:3]),dtype=np.float64))
    z=float(np.max(np.abs(a['depth']-b['depth'])))
    ids=int(np.count_nonzero(a['primId']!=b['primId']))
    require(rgb<=1e-4 and z<=1e-4 and ids==0,str((out,rgb,z,ids)))
    if adapt:
        y,x=np.where(a['primId'][:,:,0]==1)
        require([x.min(),y.min(),x.max()+1,y.max()+1]==[176,55,243,122] and
                len(x)==3504 and np.count_nonzero(a['primId']==3)==702 and a['color'][:,:,:3].max()>1,'geometry')
    return dict(rgbMAE=rgb,depthMax=z,idMismatch=ids)


def review():
    rows={}
    for job in (JOB,LAB/'repeat'):
        for device,kind,i in itertools.product(DEVICES,KINDS,range(4 if job==JOB else 1)):
            name=f'{device}_{kind}_{i}'
            out=job/'runs'/name
            verify(out,pinned(out/'complete.json'))
            q=read(out/'request.json')
            validate(job,dict(q,size=tuple(q['size'])),dict(q,size=tuple(q['size'])))
            require((q['source'],q['unit'],q['device'],q['time'],q['size'])==
                    (KINDS[kind],1,device,8 if kind=='physics' else 0,[320,180]),'request')
            status=read(out/'complete.json')['status']
            require(status==('DIAGNOSTIC_ONLY' if kind=='base' else 'ACCEPTED_BUFFER'),'intent')
            ref=JOB/'runs'/f'{device if job!=JOB else "CPU"}_{kind}_0'
            other=read(ref/'request.json')
            require(all(q[k]==other[k] for k in ['closure','time','camera','revision','receipt']),'input')
            observe(job,out,device)
            rows[job.name+'/'+name]=dict(status=status,elf=identity(job,device,q),
                                         **compare(out,ref,kind=='adapt'))
    return rows


def failures():
    def mx(case):
        p=LAB/'mx2'/('lit-'+case)/'color.bin'
        pinned(p)
        return np.fromfile(p,'<f4').reshape(-1,4)[:,:3]
    gray=mx('candidate-red')
    require(all(np.array_equal(gray,mx('candidate-'+c)) for c in ('blue','flat')),'MX drift')
    red,blue=[mx('preview-'+c).mean(0) for c in ('red','blue')]
    require(red[0]>red[2] and blue[2]>blue[0],'control')
    for a,b in [('base','blur'),('tex','texsrgb')]:
        require(pinned(JOB/'runs'/a/'color.bin')==pinned(JOB/'runs'/b/'color.bin'),a)
    results={}
    for run in ['dynamic3','dynamicSingle']:
        count=bad=ground=0
        peak=0
        src=LAB/'jobs'/run/run
        require(digest(src/'states.npy')==digest(LAB/'scenes0/SOURCE_PRISTINE/gs4/states.npy'),'states')
        for t in (0,8,24,48):
            img=raw(JOB/'runs'/f'aligned{t}')
            obs=np.load(src/f'{10*t}.npz')
            for j,i in enumerate((0,2,4),1):
                mask=np.pad(img['primId'][:,:,0]==i,2)
                interior=np.logical_and.reduce([mask[y:y+180,x:x+320] for x,y in itertools.product(range(5),repeat=2)])
                diff=np.abs(img['depth'][:,:,0][interior]-obs['depth'][interior])
                require(np.all(obs['ids'][interior]==j),'ID')
                count+=len(diff)
                misses=int((diff>.02).sum())
                bad+=misses
                if i==0:
                    ground+=misses
                peak=max(peak,float(diff.max()))
        require((count,bad,ground)==(58740,16441 if run=='dynamic3' else 0,16284 if run=='dynamic3' else 0),'mask')
        results[run]=dict(count=count,bad=bad,ground=ground,peak=peak)
    return dict(sensor=results,MX='FAIL',sRGB='FAIL',motionBlur='FAIL')


if __name__=='__main__':
    print(json.dumps(dict(renders=review(),controls=failures()),indent=2))
