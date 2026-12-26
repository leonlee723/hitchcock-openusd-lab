from fixtures import *
w=Path(sys.argv[1])
d=w/'extra'
d.mkdir()
for case in ('tilt','instmesh','instcontrol','cage','rounded','far','near','focusOff','points'):
    s=fresh(d/(case+'.usda'))
    cam=setup(s)
    if case=='tilt':
        m=mesh(s,'/World/Props/Test/Visual',[(-1,-1,0),(1,-1,0),(1,1,0),(-1,1,0)],[0,1,2,3],(.2,.5,.8))
        m.CreateNormalsAttr([(0,0,1)]*4)
        m.SetNormalsInterpolation('vertex')
        m.AddRotateYOp().Set(30)
        cam.AddRotateXOp().Set(5)
    elif case in ('far','near','focusOff'):
        for i,z in enumerate((2,-2)):
            x=-1.4+2.8*i
            mesh(s,f'/World/Props/Focus{i}/Visual',[(x-.8,-1,z),(x+.8,-1,z),(x+.8,1,z),(x-.8,1,z)],[0,1,2,3],(.8,.8,.8))
        if case!='focusOff':
            cam.CreateFStopAttr(2)
            cam.CreateFocusDistanceAttr(10 if case=='near' else 14)
    else:
        pts=[(x,y,z) for y in (-.75,.75) for x,z in ((-.75,.75),(.75,.75),(.75,-.75),(-.75,-.75))]
        path='/World/Props/Group/Proto' if case=='instmesh' else '/World/Props/Box/Visual'
        if case=='instmesh':
            a=G.PointInstancer.Define(s,'/World/Props/Group')
            a.CreatePrototypesRel().AddTarget(path)
            a.CreateProtoIndicesAttr([0,0])
            a.CreateIdsAttr([42,54])
            a.CreatePositionsAttr([(-1.4,0,0),(1.4,0,0)])
        m=mesh(s,path,pts,IND,(.17,.62,.2))
        if case=='rounded':
            m.CreateSubdivisionSchemeAttr('catmullClark')
            m.CreateCreaseIndicesAttr([0,1])
            m.CreateCreaseLengthsAttr([2])
            m.CreateCreaseSharpnessesAttr([3])
        if case=='points':
            for t,k in [(0,1),(1,2)]:
                values=[(x*k,y,z) for x,y,z in pts]
                m.GetPointsAttr().Set(values,t)
                m.GetExtentAttr().Set(G.PointBased.ComputeExtent(values),t)
    s.GetRootLayer().Save()
