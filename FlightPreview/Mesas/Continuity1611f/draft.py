# Fast unlit draft views from the saved pilot camera (Workbench, about a second each). For layout checks only.
# blender -b FILE -P draft.py -- OUTDIR PREFIX WIDTH frame [frame ...]
import bpy,sys,time
from pathlib import Path
s=bpy.context.scene;a=sys.argv[sys.argv.index('--')+1:];out=Path(a[0]);W=int(a[2])
s.render.engine='BLENDER_WORKBENCH';sh=s.display.shading;sh.light='STUDIO';sh.color_type='MATERIAL';sh.show_shadows=False;sh.show_cavity=True
s.display.render_aa='5';s.render.use_motion_blur=False;s.render.use_stamp=False
s.render.image_settings.media_type='IMAGE';s.render.image_settings.file_format='JPEG';s.render.image_settings.quality=88
s.render.resolution_x,s.render.resolution_y,s.render.resolution_percentage=W,W*9//16,100
import re
for o in s.objects:
    if re.search(r'dust|glass|haze|plume|smoke|sky shell|storm|windscreen|reflection',o.name,re.I):o.hide_render=True
for f in map(int,a[3:]):
    t=time.time();s.frame_set(f);s.render.filepath=str(out/f'{a[1]}_{f:04d}.jpg');bpy.ops.render.render(write_still=True);print('DRAFT',f,round(time.time()-t,1),flush=True)
