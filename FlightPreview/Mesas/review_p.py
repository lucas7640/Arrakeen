import bpy
from pathlib import Path
out=Path(__file__).parent
s=bpy.context.scene
p=bpy.context.preferences.addons['cycles'].preferences;p.compute_device_type='OPTIX';p.refresh_devices()
for d in p.devices:d.use=d.type=='OPTIX'
s.cycles.device='GPU';s.cycles.denoiser='OPTIX'
from mathutils import Matrix,Vector
exec((out/'base.py').read_text(encoding='utf-8-sig'))
out=out/'Procession/Review';out.mkdir(exist_ok=True);pilot=s.camera
cam=obj(s.collection,'Study',D.cameras.new('Study'));cam.data.clip_end=40000
def view(n,f,p=None,t=None,l=40):
 s.frame_set(f);s.camera=pilot
 if p:
  s.camera=cam;cam.data.lens=l;cam.matrix_world=Matrix.Translation(Vector(pos(*p)))@(Vector(t)-Vector(p)).to_track_quat('-Z','Y').to_matrix().to_4x4()
 s.render.filepath=str(out/(n+'.png'));bpy.ops.render.render(write_still=True)
s.cycles.samples=10
view('Speak',4320,(1300,-5382.5,34.05),(1300,-5451,9),31)
view('Overview',4320,(2530,-8690,2060),(345,-5300,144),34)
view('Court',4320,(2740,-7850,1510),(1300,-5770,170),34)
view('Look',4320,(1300,-5382.5,34.05),(1300,-5422,11),46)
view('Porch',4320,(1300,-5520,4.74),(1300,-5382,34),36)
view('Gate',4200,(-632,-5890,144),(-520,-5190,84),35)
view('Wide',4320,(1300,-5382.5,34.05),(1300,-6030,9),17)
view('Paul',4200,(-2090,-6980,827),(-595,-4770,90),39)
view('Pilot',4400)

view('Terraces',4320,(1740,-6010,87),(1840,-6054,9),31)
view('Lanes',4320,(1670,-6450,315),(1970,-6050,1),36)
view('Stairs',4060,(-552,-5685,45),(-520,-5540,16),29)
view('Tower',4320,(1980,-6800,180),(1300,-4915,387),38)
view('Platform',4320,(1470,-5530,109),(1300,-5310,40),39)
view('Touchdown',6792)
view('Houses',6028)
view('Assembly',4320,(1300,-5382.5,34.05),(1310,-5480,12),24)
view('Crowd',4320,(1300,-5429,15),(1317,-5416,11.9),48)

