import bpy
from pathlib import Path
out=Path(__file__).parent
s=bpy.context.scene
p=bpy.context.preferences.addons['cycles'].preferences;p.compute_device_type='OPTIX';p.refresh_devices()
for d in p.devices:d.use=d.type=='OPTIX'
s.cycles.device='GPU';s.cycles.denoiser='OPTIX'
from mathutils import Matrix,Vector
exec((out/'base.py').read_text(encoding='utf-8-sig'))
plan=json.loads((out/'Sunward/plan2.json').read_text())
_,x0,y0,t0,*_=plan['test']
def at(x,y,z):return (x0+cos(t0)*x-sin(t0)*y,y0+sin(t0)*x+cos(t0)*y,z)
out=out/'Divide';out.mkdir(exist_ok=True);pilot=s.camera
cam=obj(s.collection,'Study',D.cameras.new('Study'));cam.data.clip_end=40000
def view(n,f,p=None,t=None,l=40):
 s.frame_set(f);s.camera=pilot
 if p:
  s.camera=cam;cam.data.lens=l;cam.matrix_world=Matrix.Translation(Vector(pos(*p)))@(Vector(t)-Vector(p)).to_track_quat('-Z','Y').to_matrix().to_4x4()
 s.render.filepath=str(out/(n+'.png'));bpy.ops.render.render(write_still=True)
s.cycles.samples=10



cam.data.clip_end=100000
view('Valley',1727)
view('Pass',1991)
view('Turn',2620)
view('Range',4400,(5100,-15200,10300),(-7100,-1600,30),29)
view('Map',4400,(-2400,-1300,59000),(-2400,-1300,0),31)
view('West',4400,(-2280,2660,780),(-11900,1020,1050),32)
view('Across',4400,(5390,2820,477),(-6500,-2680,610),42)
view('High',4400,(-16800,-13600,4200),(-10300,-2800,550),31)
view('Flight',2300)
view('Gate',3850)
view('Skyline',4400,(-4450,-1900,57),(-11000,-2900,680),34)
view('Open',4400,(9000,-16400,5200),(10800,-2700,0),31)
view('Glance',1800)
view('Dome',4400,(0,0,85000),(0,0,0),34)

