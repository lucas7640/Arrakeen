import bpy
from pathlib import Path
out=Path(__file__).parent
s=bpy.context.scene
p=bpy.context.preferences.addons['cycles'].preferences;p.compute_device_type='OPTIX';p.refresh_devices()
for d in p.devices:d.use=d.type=='OPTIX'
s.cycles.device='GPU';s.cycles.denoiser='OPTIX'
from mathutils import Vector,Matrix
exec((out/'base.py').read_text(encoding='utf-8-sig'))
dg=bpy.context.evaluated_depsgraph_get();out=out/'Basic'
def hit(x,z):
 h,p,n,i,o,m=s.ray_cast(dg,Vector(pos(-520+x,-5215,z)),Vector((0,1,0)),distance=24/U)
 return o.name if h else None
for f in [4065,4190,4320,5705]:
 s.frame_set(f)
 print(f,[hit(x,44) for x in [-20.1,-19.9,-.1,.1,19.9,20.1]],flush=True)
 if f==4320:
  for x in (-19.98,-9,.1,9,19.98):
   for z in [4.01,30,62,83.98]:assert hit(x,z)==None,(x,z,hit(x,z))
   assert hit(x,84.1)
  assert hit(-20.1,50) and hit(20.1,50)
 elif f in (4065,5705):
  for x in (-19.98,-9,.1,9,19.98):
   for z in [4.01,30,62,83.98]:assert 'leaf' in hit(x,z),(x,z,hit(x,z))
cam=obj(s.collection,'Review only',D.cameras.new('Opening'));s.camera=cam
p=Vector(pos(-530,-5345,32));cam.matrix_world=Matrix.Translation(p)@(Vector(pos(-520,-5200,46))-p).to_track_quat('-Z','Y').to_matrix().to_4x4()
cam.data.lens=28;s.cycles.samples=5
s.frame_set(4190);s.render.filepath=str(out/'Halfway.png');bpy.ops.render.render(write_still=True)
s.render.resolution_percentage=75;s.render.image_settings.media_type='VIDEO';s.render.ffmpeg.format='MPEG4';s.render.ffmpeg.codec='H264';s.render.ffmpeg.constant_rate_factor='HIGH'
s.render.filepath=str(out/'Doors.mp4');s.frame_start=4050;s.frame_end=4332;s.frame_step=6;bpy.ops.render.render(animation=True)
