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
out=out/'Inland';out.mkdir(exist_ok=True);pilot=s.camera
cam=obj(s.collection,'Study',D.cameras.new('Study'));cam.data.clip_end=40000
def view(n,f,p=None,t=None,l=40):
 s.frame_set(f);s.camera=pilot
 if p:
  s.camera=cam;cam.data.lens=l;cam.matrix_world=Matrix.Translation(Vector(pos(*p)))@(Vector(t)-Vector(p)).to_track_quat('-Z','Y').to_matrix().to_4x4()
 s.render.filepath=str(out/(n+'.png'));bpy.ops.render.render(write_still=True)
s.cycles.samples=12

view('Entrance',4200,(0,-8112,19),(0,-7755,13),34)
view('Barracks',4210,(-75,-8092,118),(87,-7910,4),35)
view('NewCourt',4200,(1795,-5950,1180),(1600,-3740,45),31)
view('Plan',4200,(0,0,30800),(0,0,0),36)
view('City',4200,(730,-8010,5040),(730,-4200,0),29)
view('Temple',4200,(2800,-4900,430),(1870,-3890,42),33)
view('Pilot',4250)
view('Crossing',4520)
view('Keep',4820)
view('Street',4200,(790,-7150,480),(1040,-6350,10),32)
view('District',4440,(-1550,-6210,775),(420,-5300,0),41)
view('Port',6792)
