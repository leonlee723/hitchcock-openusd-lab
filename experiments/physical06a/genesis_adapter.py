"""Genesis rigid adapter. Deliberately limit supported projections to solid boxes."""
from contract import *
import ctypes
import numpy as np

# Bind matching toolkit SONAMEs in the subprocess before torch's wheel RPATH.
def toolkit():
    cuda=Path('/usr/local/cuda-12.8')
    versions=read(cuda/'version.json')
    require(versions['cuda']['version']=='12.8.1','local CUDA pin')
    for name in ('cudart','nvJitLink','nvrtc','cublasLt','cublas','cufft','curand','cusparse','cusolver'):
        ctypes.CDLL(str(cuda/'lib64'/('lib'+name+'.so')),mode=ctypes.RTLD_GLOBAL)

def boot(device):
    toolkit()
    import torch
    import genesis as gs
    require(torch.version.cuda=='12.8','torch toolkit')
    gs.init(backend=gs.cpu if device=='cpu' else gs.cuda,seed=6081,precision='32',logging_level='warning')
    print('Genesis',gs.__version__,gs.device,gs.backend,torch.__version__,flush=True)
    require(gs.device.type==device,'fallback')
    return gs,torch

class Genesis:
    def __init__(self,m,device):
        gs,torch=boot(device)
        self.torch=torch
        self.scene=gs.Scene(sim_options=gs.options.SimOptions(dt=m['dt'],substeps=1,gravity=tuple(m['gravity'])),
                       show_viewer=False,show_FPS=False)
        self.box=[]
        for o in m['objects']:
            material=gs.materials.Rigid(friction=o['mu'],rho=o['mass']/math.prod(o['size']) if o['dynamic'] else 1000.)
            body=self.scene.add_entity(morph=gs.morphs.Box(size=tuple(o['size']),pos=tuple(o['pos']),
                                       fixed=not o['dynamic']),material=material)
            if o['dynamic']: self.box.append(body)
        self.scene.build()
        require(all(b.get_pos().device.type==device for b in self.box),'tensor device')
        self.info=dict(version=str(gs.__version__),torch=str(torch.__version__),solver='Rigid',device=device,
             body_mass=[float(b.get_mass()) for b in self.box],
             inertia=[b.get_links_inertia().cpu().tolist() for b in self.box],
             aabb=[b.get_AABB().cpu().tolist() for b in self.box],options=str(self.scene.sim.rigid_solver._options))
        print(self.info,flush=True)
    def advance(self,f):
        for body,x in zip(self.box,f):
            if x:body.links[0].apply_external_force(self.torch.tensor([x,0.,0.],device=body.get_pos().device))
        self.scene.step(update_visualizer=False)
    def observe(self):
        return self.torch.stack([self.torch.cat([b.get_pos(),b.get_quat()[[1,2,3,0]],b.get_vel(),b.get_ang()])
                                 for b in self.box]).cpu().numpy().copy()
    def count(self):
        return sum(len(b.get_contacts()['geom_a']) for b in self.box)
    def reset(self):
        self.scene.reset()

