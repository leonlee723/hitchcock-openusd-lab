"""Inventory the composed USD in a separate SDK process before accepting a job."""
import sys,json,hashlib
from pathlib import Path
from pxr import Usd,UsdGeom as G,UsdShade as S,UsdLux as L
root=Path(sys.argv[1])
index={}
for group in ('fixtures2','extra','scenes0/*','settings/exec','regression/mat.00000001'):
    for src in root.glob(group+'/*.usd*'):
        if 'scenes0' in src.parts and not src.stem.startswith(('lit','motion')):continue
        key=str(src.relative_to(root))
        row=index[key]=dict(issues={},lights={},paths={},closure={})
        stage=Usd.Stage.Open(str(src))
        if not stage or stage.GetCompositionErrors():
            row.update(status='UNSUPPORTED',reason='STAGE_COMPOSITION')
            continue
        row.update(unit=G.GetStageMetersPerUnit(stage),up=G.GetStageUpAxis(stage),fps=stage.GetTimeCodesPerSecond())
        files=[Path(l.realPath) for l in stage.GetUsedLayers() if l.realPath]
        for prim in stage.Traverse():
            typ=prim.GetTypeName()
            name=str(prim.GetPath())
            row['paths'][name]=typ
            imageable=G.Imageable(prim)
            if typ=="PhysicsScene" or (imageable and imageable.ComputePurpose() in ("guide","proxy")):
                row.setdefault("excluded",[]).append(name)
                continue
            if typ not in ('','Xform','Scope','Mesh','PointInstancer','Camera','Material','Shader','DistantLight','SphereLight'):
                row['issues'][name]='UNSUPPORTED_PRIM'
            if prim.IsA(S.Shader):
                shader=S.Shader(prim)
                sid=shader.GetIdAttr().Get()
                if sid not in ('UsdPreviewSurface','UsdUVTexture','UsdPrimvarReader_float2'):
                    row['issues'][name]='UNSUPPORTED_MATERIAL'
                if sid=='UsdPreviewSurface' and any(i.GetBaseName() not in ('diffuseColor','roughness','metallic') for i in shader.GetInputs()):
                    row['issues'][name]='UNSUPPORTED_PORT'
                if sid=='UsdUVTexture':
                    asset=shader.GetInput('file').Get()
                    if asset and asset.resolvedPath:files.append(Path(asset.resolvedPath))
                    else:row['issues'][name]='MISSING_TEXTURE'
            if prim.HasAPI(L.LightAPI):
                row['lights'][name]={}
                for attr in ('intensity','exposure','normalize','angle','radius','width','height'):
                    a=prim.GetAttribute('inputs:'+attr)
                    if a:row['lights'][name][attr]=[a.Get(),a.HasAuthoredValueOpinion()]
        for p in files:
            assert p.is_file() and p.resolve()==p and p.is_relative_to(root)
            row['closure'][str(p.relative_to(root))]=hashlib.sha256(p.read_bytes()).hexdigest()
        row['status']='UNSUPPORTED' if row['issues'] else 'EXPLICIT_ADAPTER' if len(files)>1 else 'EXACT_NATIVE'
(root/'preflight.json').write_text(json.dumps(index,indent=1))
