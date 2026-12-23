# Real render time per frame. FILM settings as saved, or CHEAP (50 percent size, 32 samples) for picture comparison. Saves nothing to the .blend.
# blender -b FILE -P rtime.py -- OUTPREFIX film|cheap frame [frame ...]
import bpy,sys,time
s=bpy.context.scene;a=sys.argv[sys.argv.index('--')+1:];cp=bpy.context.preferences.addons['cycles'].preferences;cp.compute_device_type='OPTIX';cp.refresh_devices()
for d in cp.devices:d.use=d.type=='OPTIX'
s.render.use_persistent_data=True;s.render.image_settings.media_type='IMAGE';s.render.image_settings.file_format='PNG'
if a[1]=='cheap':
    s.render.use_motion_blur=False;s.render.resolution_percentage=50;s.cycles.samples=32;s.cycles.use_adaptive_sampling=False;s.cycles.use_denoising=False;s.cycles.max_bounces=3;s.cycles.volume_bounces=0
for o in a[2:]:
    if '=' in o:k,v=o.split('=');[setattr(q.cycles,k[2:],eval(v)) for q in bpy.data.objects if q.name.startswith('Vesper | hair')] if k[:2]=='h.' else setattr(s.render,k[2:],eval(v)) if k[:2]=='r.' else setattr(s.cycles,k,type(getattr(s.cycles,k))(eval(v)));print('SETTING',k,v);continue
    t=time.time();s.frame_set(int(o));u=time.time();import os;n=f'{a[0]}_{o}.png';n=n if not os.path.exists(n) else n[:-4]+'_again.png';s.render.filepath=n;bpy.ops.render.render(write_still=True);print('RTIME',o,'scene',round(u-t,2),'s, render',round(time.time()-u,2),'s',flush=True)