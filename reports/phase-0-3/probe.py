from pxr import Usd,Sdf,UsdGeom,Gf
s=Usd.Stage.CreateInMemory()
a=UsdGeom.Xform.Define(s,'/World').AddTranslateOp().GetAttr()
a.Set(Gf.Vec3d(0))
w=Sdf.Layer.CreateAnonymous('.usda')
s.GetSessionLayer().subLayerPaths=[w.identifier]
s.SetEditTarget(w)
s.GetRootLayer().SetPermissionToEdit(False)
w.SetPermissionToSave(False)
a.Set(Gf.Vec3d(1))
print(Usd.GetVersion(),s.GetEditTarget().GetLayer()==w,w.permissionToSave,a.Get(),[i.layer.identifier for i in a.GetPropertyStack()],w.ExportToString())
try:
 s.SetEditTarget(s.GetRootLayer())
 a.Set(Gf.Vec3d(2))
except Exception as e: print(type(e).__name__,a.Get())
assert a.Get()==Gf.Vec3d(1)
