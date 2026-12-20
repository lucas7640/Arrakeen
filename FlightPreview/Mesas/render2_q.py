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
out=out/'Sunward/Gate';out.mkdir(exist_ok=True);pilot=s.camera
cam=obj(s.collection,'Study',D.cameras.new('Study'));cam.data.clip_end=40000
def view(n,f,p=None,t=None,l=40):
 s.frame_set(f);s.camera=pilot
 if p:
  s.camera=cam;cam.data.lens=l;cam.matrix_world=Matrix.Translation(Vector(pos(*p)))@(Vector(t)-Vector(p)).to_track_quat('-Z','Y').to_matrix().to_4x4()
 s.render.filepath=str(out/(n+'.png'));bpy.ops.render.render(write_still=True)
s.cycles.samples=12
view('Court',6028,at(-2,-15.7,1.73),at(.6,0,3.64),23)
view('Lane',6028,at(-9,-19.7,1.63),at(8,-19.9,3.84),23)
view('Rooftops',6028,at(56,-89,55),at(0,0,5.3),32)
view('Block',6028,at(216,-366,195),at(-40,-33,8),36)
view('Cockpit',6028)

view('Approach',4200,(1045,-8880,1730),(632,-6532,50),32)
view('Port',6792,(4755,1655,5100),(4755,1655,0),37)
view('Descent',6792)
view('Boulevard',4210,(314,-7650,138),(719,-7480,0),31)
view('PortStalls',6792,(3544,1481,4.1),(3529,1459,2.8),37)
view('Terraces',4340,at(-27,-48,23),at(24,32,10),37)
view('Aisle',4200,at(-1.38,-19.8,1.62),at(0,2,5.5),22)
view('District',5780,(2430,-2020,2210),(1410,-467,0),31)
view('Ground',4200,(1100,-7385,21),(1300,-5745,270),32)
view('Saddle',3970)
view('Roads',4200,(410,-5710,6270),(410,-5710,0),37)
view('PilotWest',5515)
view('Merchants',4200,(505,-7555,8.8),(481,-7585,3.2),33)
view('Pass',4200,(0,-8112,19),(0,-7755,13),34)
view('Aerial',4200,(-230,-8400,1130),(420,-6490,50),34)
view('Plan',4310,(0,0,29500),(0,0,0),36)

