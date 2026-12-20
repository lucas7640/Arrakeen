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
out=out/'Spice121';out.mkdir(exist_ok=True);pilot=s.camera
cam=obj(s.collection,'Study',D.cameras.new('Study'));cam.data.clip_end=40000
def view(n,f,p=None,t=None,l=40):
 s.frame_set(f);s.camera=pilot
 if p:
  s.camera=cam;cam.data.lens=l;cam.matrix_world=Matrix.Translation(Vector(pos(*p)))@(Vector(t)-Vector(p)).to_track_quat('-Z','Y').to_matrix().to_4x4()
 s.render.filepath=str(out/(n+'.png'));bpy.ops.render.render(write_still=True)
s.cycles.samples=10



cam.data.clip_end=100000
def rot(x,y,z):return x*cos(pi/18)-y*sin(pi/18),x*sin(pi/18)+y*cos(pi/18),z

view('North',5020,(1560,9790,1290),(0,7780,38),32)
view('Gate',5010,(96,8560,53),(5,8260,46),32)
view('Cannons',5020,(720,8500,303),(400,8150,162),34)
view('Keep',4500,rot(0,-2810,708),rot(0,0,194),43)
view('Yard',5830,(-285,7260,255),(139,7900,40),34)
view('Water',5100,(-621,6820,293),(-300,7220,16),42)
view('Shield',5120,(1033,7815,157),(900,8100,80),41)
view('Barracks',5100,(-925,7360,163),(-856,7760,22),34)
view('Institute',5200,(612,6790,171),(841,7220,34),35)
view('Hotels',5200,(5070,-3500,224),(4650,-2810,39),30)
view('Pilot',6020)
view('District',5900,(0,7540,4650),(0,7540,0),39)
view('Receiving',6080,(59,7400,41),(1,7740,18),29)
view('City',5400,(0,0,37200),(0,0,0),35)
view('Rear',4800,rot(1091,2140,588),rot(0,588,100),41)
view('Terminal',6792,(5185,-4440,5110),(5185,-4440,0),36)

