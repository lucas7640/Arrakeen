import bpy
from pathlib import Path
out=Path(__file__).parent
s=bpy.context.scene
p=bpy.context.preferences.addons['cycles'].preferences;p.compute_device_type='OPTIX';p.refresh_devices()
for d in p.devices:d.use=d.type=='OPTIX'
s.cycles.device='GPU';s.cycles.denoiser='OPTIX'
from mathutils import Matrix,Vector
exec((out/'base.py').read_text(encoding='utf-8-sig'))
out=out/'Landing/Pilgrim';out.mkdir(exist_ok=True);pilot=s.camera
cam=obj(s.collection,'Study',D.cameras.new('Study'));cam.data.clip_end=40000
def view(n,f,p=None,t=None,l=40):
 s.frame_set(f);s.camera=pilot
 if p:
  s.camera=cam;cam.data.lens=l;cam.matrix_world=Matrix.Translation(Vector(pos(*p)))@(Vector(t)-Vector(p)).to_track_quat('-Z','Y').to_matrix().to_4x4()
 s.render.filepath=str(out/(n+'.png'));bpy.ops.render.render(write_still=True)
s.cycles.samples=7

s.cycles.samples=10
view('Tower',4320,(2100,-6760,162),(1300,-4915,382),38)
view('Loggia',4320,(1470,-5530,109),(1300,-5310,40),39)
view('Speak',4320,(1300,-5382.5,34.05),(1300,-6030,9),17)
view('Walk',4320,(1300,-5188,34.05),(1300,-5360,32.7),21)
view('Gallery',4320,(1300,-4700,34.05),(1300,-5140,33.6),22)
view('Stair',4320,(1260,-3788,40),(1300,-3855,24),30)
for name,x,y in [('Front',1300,-5645),('Back',1300,-6450),('East',1870,-6030),('West',730,-6030),('OuterEast',1900,-5880),('OuterWest',700,-5880)]:
 view(name,4320,(x,y,2.05),(1300,-5382.5,34.05),44)
view('Court',4320,(3140,-8010,1550),(1300,-5530,241),42)
view('Matched',4320,(2240,-6940,633),(1210,-4960,151),34)
view('Barracks',6732,(3500,1015,113),(3570,1230,8),33)
view('Berth',6792,(3690,545,99),(4250,1070,108),46)
for f in [4210,4720,6792]:view('Pilot'+str(f),f)

