"""XPBD particles. SI. No external assets."""
import sys
import numpy as np
import newton as nt
import warp as wp
from contract import Path,write,require

def run(name:str):
    cloth=not name.startswith("soft")
    b=nt.ModelBuilder(gravity=wp.vec3(0.,0.,-9.81 if cloth else 0.))
    args=dict(pos=wp.vec3(0.,0.,.4),rot=wp.quat_identity(),vel=wp.vec3(0.),
        cell_x=.08,cell_y=.08,fix_left=name!='free',particle_radius=.01)
    if cloth:
        b.add_cloth_grid(**args,dim_x=6,dim_y=4,mass=.02,add_springs=True,spring_ke=2000.,spring_kd=1.)
        b.add_ground_plane()
    else:
        stiffness=100000. if name=="softstiffdrag" else 10000.
        b.add_soft_grid(**args,dim_x=2,dim_y=2,dim_z=2,cell_z=.08,density=1000.,
                        k_mu=stiffness,k_lambda=stiffness,k_damp=1.)
    m=b.finalize(device='cpu')
    pipe=nt.CollisionPipeline(m)
    contacts=pipe.contacts()
    solver=nt.solvers.SolverXPBD(m,iterations=8,soft_body_relaxation=.15)
    s,t=m.state(),m.state()
    c=m.control()
    pts=[s.particle_q.numpy().copy()]
    right=pts[0][:,0]>.15
    force=np.zeros_like(pts[0])
    force[right,0]=-1
    for i in range(960):
        s.clear_forces()
        if not cloth and "drag" in name:
            s.particle_f.assign(force*(i<96)-5*s.particle_qd.numpy())
        elif not cloth and i<96:s.particle_f.assign(force)
        pipe.collide(s,contacts)
        solver.step(s,t,c,contacts,1/960)
        s,t=t,s
        if (i+1)%4==0:pts.append(s.particle_q.numpy().copy())
    arr=np.array(pts)
    require(np.isfinite(arr).all() and abs(arr).max()<2,'finite')
    z=arr[:,:,2]
    x=arr[:,right,0].mean(axis=1)
    print(name,arr.shape,'z',z.min(),z[-1].min(),z[-1].max(),'x',x[[0,24,48,-1]],flush=True)
    write(Path(sys.argv[1])/(name+'.json'),dict(points=arr.tolist(),tri=m.tri_indices.numpy().reshape(-1).tolist()))
    if cloth:
        require(z.min()>-.02 and z[-1].min()<.2 and abs(z[-1].max()-(.4 if name=='cloth' else .01))<.04,'support')
    else:
        require(x[24]<x[0]-.0001 and abs(x[-1]-x[0])<abs(x[24]-x[0]),'recovery')

wp.init()
wp.set_device('cpu')
for name in sys.argv[2:]:run(name)
