"""Record importer output without correcting axis or silently fixing physics."""
from contract import *
from sim import load,snapshot
import sys
root=Path(sys.argv[1])
kind,prefix=sys.argv[2:]
d=load(root,prefix)
file=str(root/d['root'])
print(d['revision'],file,flush=True)
if kind=='nw':
    import newton,warp as wp
    wp.init()
    wp.set_device('cpu')
    b=newton.ModelBuilder()
    meta=b.add_usd(file)
    m=b.finalize(device='cpu')
    result=dict(labels=m.body_label,shapes=m.shape_label,**{k:snapshot(getattr(m,k)) for k in
        ['body_q','body_inertia','body_mass','body_com','shape_scale','world_gravity','shape_material_mu',
         'shape_material_restitution','shape_body','shape_flags','shape_transform'] if hasattr(m,k)})
else:
    from genesis_adapter import boot
    gs,torch=boot('cpu')
    s=gs.Scene(show_viewer=False)
    actors=s.add_stage(gs.morphs.USD(file=file))
    print('actors',len(actors),flush=True)
    s.build()
    result=[dict(name=str(a.name),position=a.get_pos().tolist(),bounds=a.get_AABB().tolist(),
        mass=float(a.get_mass()) if a.n_dofs else None,dofs=a.n_dofs,inertia=a.get_links_inertia().tolist(),
        links=[str(link.name) for link in a.links]) for a in actors]
print(json.dumps(result,default=str))
write(root/(kind+prefix+'-direct.json'),result)

