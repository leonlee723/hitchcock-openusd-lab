from worker import *
w=Path(sys.argv[1])
def render(name,src,t=0,size=(320,180),device='CPU'):
    try:
        q=packet(w,w/src,t,device,size)
        execute(w,name,q,q.copy())
    except Exception as e: print(name,'FAILED',e,flush=True)
for name in ('tilt','instmesh','instcontrol','cage','rounded','far','near','focusOff','points'):
    render(name,'extra/'+name+'.usda')
render('points1','extra/points.usda',1)
for name in ('adapt','double','expose','unnorm','dark','sphere1','sphere2','standalone','standmesh','tex','texflip','texsrgb'):
    render(name,'fixtures2/'+name+'.usda')
for m in ('candidate-red','candidate-blue','candidate-flat','preview-red','preview-blue','lit-red','lit-blue'):
    render(m,'regression/mat.00000001/'+m+'.usda',0,(336,192))
for dev in ('CUDA','OPTIX'):
    for case in ('adapt','q-exec2'):
        render(dev+'_'+case,'fixtures2/'+case+'.usda',device=dev)
render('gpu4','scenes0/SOURCE_PRISTINE/lit.usda',8,(960,540),'CUDA')
for src in sorted((w/'fixtures2').glob('patch*.usda')):
    if src.stem not in ('patchbadport','patchbadshader','patchabsent'):
        render(src.stem,'fixtures2/'+src.name)
for part in ('cloth','softstiffdrag'):
    for t in (0,12,24):
        render('close'+part+str(t),'scenes0/Newton/litclose'+part+'.usda',t,(960,540))
