# Low-cost stills from the saved pilot camera. Settings change in memory only, nothing is saved to the .blend.
# blender -b FILE -P stills.py -- PREFIX frame [frame ...]
import bpy,sys,time
from pathlib import Path
P=Path(__file__).resolve().parent;s=bpy.context.scene;a=sys.argv[sys.argv.index('--')+1:]
cp=bpy.context.preferences.addons['cycles'].preferences;cp.compute_device_type='OPTIX';cp.refresh_devices()
for d in cp.devices:d.use=d.type=='OPTIX'
s.render.engine='CYCLES';s.cycles.device='GPU';s.cycles.use_denoising=True;s.cycles.denoiser='OPENIMAGEDENOISE'
s.cycles.use_adaptive_sampling=True;s.cycles.adaptive_threshold=.08;s.cycles.samples=32
s.cycles.max_bounces=4;s.cycles.volume_bounces=0;s.cycles.transparent_max_bounces=10
s.render.use_persistent_data=True;s.render.use_motion_blur=False;s.render.use_stamp=False
s.render.image_settings.media_type='IMAGE';s.render.image_settings.file_format='PNG';s.render.image_settings.color_mode='RGB'
s.render.resolution_x,s.render.resolution_y,s.render.resolution_percentage=1920,1080,100
assert s.camera.name.startswith('167 | Paul')
for f in map(int,a[1:]):
    out=P/f'{a[0]}_{f}.png';assert not out.exists()
    t=time.time();s.frame_set(f);s.render.filepath=str(out);bpy.ops.render.render(write_still=True);print('STILL',f,round(time.time()-t,1),'s',flush=True)
