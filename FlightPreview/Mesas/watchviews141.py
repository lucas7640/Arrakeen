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
out=out/'Watch141';out.mkdir(exist_ok=True);pilot=s.camera
cam=obj(s.collection,'Study',D.cameras.new('Study'));cam.data.clip_end=40000
def view(n,f,p=None,t=None,l=40):
 s.frame_set(f);s.camera=pilot
 if p:
  s.camera=cam;cam.data.lens=l;cam.matrix_world=Matrix.Translation(Vector(pos(*p)))@(Vector(t)-Vector(p)).to_track_quat('-Z','Y').to_matrix().to_4x4()
 s.render.filepath=str(out/(n+'.png'));bpy.ops.render.render(write_still=True)
s.cycles.samples=6



cam.data.clip_end=100000
def rot(x,y,z):return x*cos(pi/18)-y*sin(pi/18),x*sin(pi/18)+y*cos(pi/18),z



for name,x,y,z in [('West',-9850,-2010,1233),('North',-4930,11440,1234),('Optics',-6830,9150,1779)]:
 view(name,4500,(x+105,y-222,z+96),(x+9,y,z-10),35)
view('Wall',4400,(3260,-8750,330),(3600,-8298,85),40)
view('Guard',4500,rot(0,-2810,708),rot(0,0,194),43)
view('Port',4800,rot(1091,2140,588),rot(0,588,100),41)
view('Pilot',4250)

