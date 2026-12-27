from worker import *
w=Path(sys.argv[1])
def one(name,file,t=0,size=(320,180),device='CPU'):
    q=packet(w,w/file,t,device,size)
    try: execute(w,name,q,q.copy())
    except Exception as ex:print('FAIL',name,ex,flush=True)
for case in ('base','dim','rough','metal','subdiv','curves','instances','planes','area','dof','blur',
             'q-exec0','q-exec2','q-ordinary0','q-ordinary2'):
    one('repeat' if case=='base' else case,'fixtures2/'+case+'.usda')
one('moving','fixtures2/base.usda',1)
for v in ('Newton','SOURCE_PRISTINE','SOURCE_CUSTOM'):
    for t in ([8] if v=='SOURCE_CUSTOM' else LIMITS['frames']):
        one(v+str(t),'scenes0/'+v+'/lit.usda',t,(960,540))
        if v=='SOURCE_PRISTINE':one('aligned'+str(t),'scenes0/'+v+'/lit.usda',t)
for name in ('cloth','softstiffdrag'):
    for t in (0,12,24):one(name+str(t),'scenes0/Newton/lit'+name+'.usda',t,(960,540))
for case in ('S0','S2'):one(case,'settings/exec/lit'+case+'.usda',size=(336,192))
one('direct','scenes0/SOURCE_PRISTINE/motion.usda',0,(960,540))
