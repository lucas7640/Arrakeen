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
out=out/'Royal111';out.mkdir(exist_ok=True);pilot=s.camera
cam=obj(s.collection,'Study',D.cameras.new('Study'));cam.data.clip_end=40000
def view(n,f,p=None,t=None,l=40):
 s.frame_set(f);s.camera=pilot
 if p:
  s.camera=cam;cam.data.lens=l;cam.matrix_world=Matrix.Translation(Vector(pos(*p)))@(Vector(t)-Vector(p)).to_track_quat('-Z','Y').to_matrix().to_4x4()
 s.render.filepath=str(out/(n+'.png'));bpy.ops.render.render(write_still=True)
s.cycles.samples=10



cam.data.clip_end=100000
def rot(x,y,z):return x*cos(pi/18)-y*sin(pi/18),x*sin(pi/18)+y*cos(pi/18),z
view('Full',6792,(5185,-4440,5110),(5185,-4440,0),36)
view('Deck',4400,rot(0,1180,115),rot(0,1044,19),32)
view('Paul',4400,rot(11,1083,32),rot(0,1065,24),44)
view('Squad',4400,rot(-79,1079,37),rot(-44,1048,24),36)
view('Rear',4400,rot(370,1780,466),rot(0,925,81),42)
view('Landing',6792,(4100,-5660,335),(4840,-4940,35),32)
view('Plan',4400,(-1400,1000,50000),(-1400,1000,0),34)
view('City',4400,(0,0,34600),(0,0,0),35)
view('Gate',3860)
view('GateWide',3900,(330,-8720,220),(0,-7980,40),31)
view('Ridge',4400,(-920,-11323,5060),(6510,-1900,100),29)
view('Port',4400,(5190,-4000,4980),(5190,-4000,0),36)
view('North',4400,(1060,-2960,4550),(-1250,9100,120),30)
view('West',4400,(4400,-12600,7600),(-6500,2000,250),31)
view('Berth',6792)
view('Pass',1991)
view('Crown',4400,(920,-3700,1450),(800,230,220),34)
view('Crossing',3949)
view('East',4400,(4500,-3400,250),(8740,-2900,425),32)
view('Link',4400,(1300,-7110,3920),(4820,-1590,0),27)

