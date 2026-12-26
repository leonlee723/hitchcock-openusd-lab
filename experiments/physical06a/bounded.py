from contract import *
import newton as nt,warp as wp,sys

wp.init()
wp.set_device('cpu')
runs={}
for target in (0.,.25,.7):
    b=nt.ModelBuilder(gravity=wp.vec3(0.))
    link=b.add_link()
    b.add_shape_box(body=link,hx=.2,hy=.05,hz=.05)
    j=b.add_joint_revolute(-1,link,axis=wp.vec3(0.,0.,1.),limit_lower=-.4,limit_upper=.4,
              target_q=min(target,.39),target_ke=10.,target_kd=1.)
    b.add_articulation([j])
    m=b.finalize(device='cpu')
    s,t=m.state(),m.state()
    nt.eval_fk(m,m.joint_q,m.joint_qd,s)
    pipe=nt.CollisionPipeline(m)
    contacts=pipe.contacts()
    c=m.control()
    solver=nt.solvers.SolverXPBD(m,iterations=8)
    angles=[]
    for i in range(480):
        s.clear_forces()
        if target>.4 and i>=240:
            import numpy as np
            s.body_f.assign(np.array([[0,0,0,0,0,1]],dtype="f"))
        pipe.collide(s,contacts)
        solver.step(s,t,c,contacts,1/240)
        s,t=t,s
        v=s.body_q.numpy()[0]
        require(sum(abs(v[:5]))<.001,'axis')
        angles.append(2*math.atan2(v[5],v[6]))
    print(target,min(angles),max(angles),angles[-1])
    runs[str(target)]=angles
write(Path(sys.argv[1])/'bounded.json',runs)
for k,a in runs.items():
    require(max(map(abs,a))<.43 and abs(a[-1]-min(float(k),.4))<.02,'limit')
