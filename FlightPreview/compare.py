import bpy
from pathlib import Path
out=Path(__file__).parent
s=bpy.context.scene
p=bpy.context.preferences.addons['cycles'].preferences;p.compute_device_type='OPTIX';p.refresh_devices()
for d in p.devices:d.use=d.type=='OPTIX'
s.cycles.device='GPU';s.cycles.denoiser='OPTIX'
out=out/'Review';prefix=Path(bpy.data.filepath).stem
s.render.image_settings.media_type='VIDEO';s.render.ffmpeg.format='MPEG4';s.render.ffmpeg.codec='H264';s.render.ffmpeg.constant_rate_factor='HIGH'
s.render.filepath=str(out/(prefix+'_Glance.mp4'));bpy.ops.render.render(animation=True) if False else None
s.frame_start=140;s.frame_end=187;bpy.ops.render.render(animation=True)
