"""Additional per-object and image-space diagnostics, separate from receipt validation."""
from analyze import *
result={}
for k in ['near','far','focusOff']:
    im=raw(k,'color')
    result[k]=[float(np.abs(np.diff(im[65:115,i:i+160,0].mean(0))).max()) for i in (0,160)]
normals=raw('tilt','normal')[interior(raw('tilt')==0)]
result['tiltedMedian']=np.median(normals,axis=0).tolist()
result['tiltedMax']=float(np.max(np.linalg.norm(normals-[.5,0,np.sqrt(.75)],axis=1)))
result['instances']=[np.unique(raw('instmesh','instanceId')[:,x:x+160][raw('instmesh')[:,x:x+160]==0]).tolist() for x in (0,160)]
for a,b in [('base','CUDA_base_1'),('SOURCE_PRISTINE8','gpu4'),('cage','rounded'),('points','points1'),('softstiffdrag0','softstiffdrag12')]:
    mask=(raw(a)>=0)&(raw(b)>=0)
    result[a+'-'+b]=dict(idsChanged=int(np.sum(raw(a)!=raw(b))),rgbMAE=float(np.mean(np.abs(raw(a,'color')-raw(b,'color'))[:,:,:3])),
        depthDelta=float(np.max(np.abs(raw(a,'depth')-raw(b,'depth'))[mask])))
for name in ['S0','S2','q-exec0','q-exec2','moving','base','points','points1']:
    result[name]=bounds(raw(name)==0)
save(w/'metrics.json',result)
sheet(['instmesh','tilt','cage','rounded','near','far','focusOff','points1','CUDA_base_1','gpu4','q-ordinary0','q-ordinary2'],'extra')
a=Image.new('RGB',(960,360))
for i,n in enumerate(['base','dim','instances','subdiv']):
    a.paste(Image.open(w/f'storm-{n}.png'),(320*(i%2),180*(i//2)))
for j,f in enumerate(['candidate-red','candidate-blue']):
    im=Image.open(w/f'regression/mat.00000001/{f}.png')
    im.thumbnail((320,180))
    a.paste(im,(640,180*j))
a.save(w/'storm.png')
