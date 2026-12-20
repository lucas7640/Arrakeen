import bpy
from pathlib import Path
out=Path(__file__).parent
s=bpy.context.scene
p=bpy.context.preferences.addons['cycles'].preferences;p.compute_device_type='OPTIX';p.refresh_devices()
for d in p.devices:d.use=d.type=='OPTIX'
s.cycles.device='GPU';s.cycles.denoiser='OPTIX'
from mathutils import Matrix,Vector
out=out/'Review'
s.cycles.samples=5
def movie(n,a,b):
 s.render.resolution_percentage=75
 s.render.image_settings.media_type='VIDEO';s.render.ffmpeg.format='MPEG4';s.render.ffmpeg.codec='H264';s.render.ffmpeg.constant_rate_factor='HIGH'
 s.frame_start=a;s.frame_end=b;s.render.filepath=str(out/(n+'.mp4'));bpy.ops.render.render(animation=True)
if 'Population' in bpy.data.filepath:
 camera=bpy.data.objects.new('Survey',bpy.data.cameras.new('Survey'));s.collection.objects.link(camera);s.camera=camera;camera.data.lens=32
 for j,label in enumerate(['East court','Customs north']):
  origin=bpy.data.objects['Anchor | '+label].location
  for i in range(24):
   f=j*24+i+1
   p=origin+Vector(((3.5-i*.041)/1.5,-6.52,2.26));target=origin+Vector((0,-.27,.689))
   camera.location=p;camera.rotation_euler=(target-p).to_track_quat('-Z','Y').to_euler()
   for k in ['location','rotation_euler']:camera.keyframe_insert(k,frame=f)
  s.frame_set(j*24+12);s.render.filepath=str(out/(label+'.png'));bpy.ops.render.render(write_still=True)
 movie('Population',1,48)
else:
 movie('Pilot',4186,4233)

