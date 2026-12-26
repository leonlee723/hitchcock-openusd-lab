"""Add a separate lighting opinion, never modify imported layers."""
from imports import *
from pxr import UsdLux
from world import fresh
for d in Path(sys.argv[1]).iterdir():
    for name in ('motion','cloth','softstiffdrag','S0','S2'):
        p=d/(name+('.usdc' if name.startswith('S') else '.usda'))
        if not p.exists():continue
        src=Usd.Stage.Open(str(p))
        out=d/('lit.usda' if name=='motion' else 'lit'+name+'.usda')
        s=fresh(out,False,p)
        light=UsdLux.DistantLight.Get(s,'/World/Lights/Key')
        require(bool(light),'no key')
        light.CreateNormalizeAttr(True)
        s.SetStartTimeCode(src.GetStartTimeCode())
        s.SetEndTimeCode(src.GetEndTimeCode())
        s.GetRootLayer().Save()
        print(out,light.GetIntensityAttr().Get(),s.GetEndTimeCode())
