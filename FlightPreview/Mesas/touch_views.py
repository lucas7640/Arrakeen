import bpy
from pathlib import Path
out=Path(__file__).parent
s=bpy.context.scene
p=bpy.context.preferences.addons['cycles'].preferences;p.compute_device_type='OPTIX';p.refresh_devices()
for d in p.devices:d.use=d.type=='OPTIX'
s.cycles.device='GPU';s.cycles.denoiser='OPTIX'
from mathutils import Matrix,Vector
exec((out/'base.py').read_text(encoding='utf-8-sig'))
out=out/'Landing/Final';pilot=s.camera
cam=obj(s.collection,'Study',D.cameras.new('Study'));cam.data.clip_end=40000
def view(n,f,p=None,t=None,l=40):
 s.frame_set(f);s.camera=pilot
 if p:
  s.camera=cam;cam.data.lens=l;cam.matrix_world=Matrix.Translation(Vector(pos(*p)))@(Vector(t)-Vector(p)).to_track_quat('-Z','Y').to_matrix().to_4x4()
 s.render.filepath=str(out/(n+'.png'));bpy.ops.render.render(write_still=True)
s.cycles.samples=7
for f in [6792,6648,6708,6788,6815]:view('Pilot'+str(f),f)
for f in [6648,6708,6792]:view('Berth'+str(f),f,(3690,545,99),(4250,1070,108),46)
view('Barracks',6732,(3500,1015,113),(3570,1230,8),33)
view('Standards',6610,(3550,1120,28),(3540,1210,19),38)
view('Precinct',4350,(2240,-6940,633),(1210,-4960,151),34)
view('Port',6732,(3200,30,990),(4660,1700,0),32)
view('Steps',10,(1723.55,-280.2,55),(1754.13,-367.61,6),35)

