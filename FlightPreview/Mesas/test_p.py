import bpy
from pathlib import Path
out=Path(__file__).parent
s=bpy.context.scene
p=bpy.context.preferences.addons['cycles'].preferences;p.compute_device_type='OPTIX';p.refresh_devices()
for d in p.devices:d.use=d.type=='OPTIX'
s.cycles.device='GPU';s.cycles.denoiser='OPTIX'
from mathutils import Matrix,Vector
exec((out/'base.py').read_text(encoding='utf-8-sig'))
out=out/'Procession/Test';out.mkdir(exist_ok=True);pilot=s.camera
cam=obj(s.collection,'Study',D.cameras.new('Study'));cam.data.clip_end=40000
def view(n,f,p=None,t=None,l=40):
 s.frame_set(f);s.camera=pilot
 if p:
  s.camera=cam;cam.data.lens=l;cam.matrix_world=Matrix.Translation(Vector(pos(*p)))@(Vector(t)-Vector(p)).to_track_quat('-Z','Y').to_matrix().to_4x4()
 s.render.filepath=str(out/(n+'.png'));bpy.ops.render.render(write_still=True)
s.cycles.samples=7
view('Speak',4320,(1300,-5382.5,34.05),(1300,-5451,9),31)
view('Overview',4320,(3090,-8530,1820),(345,-5300,144),38)
view('Court',4320,(2530,-7490,1300),(1300,-5840,120),39)
view('Look',4320,(1300,-5382.5,34.05),(1300,-5422,11),46)
view('Porch',4320,(1300,-5428,12.06),(1300,-5350,35),36)
view('Gate',4200,(-846,-6110,192),(-520,-5130,88),37)
view('Wide',4320,(1300,-5382.5,34.05),(1300,-6030,9),17)
view('Paul',4200,(-2090,-6980,827),(-595,-4770,90),39)
view('Pilot',4400)

