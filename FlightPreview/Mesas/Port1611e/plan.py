# Layout drafts from any viewpoint (Workbench). For checking only, never a film frame.
# blender -b FILE -P plan.py -- OUT.jpg WIDTH FRAME top cx cy span [zclip]   |   OUT.jpg WIDTH FRAME eye ex ey ez tx ty tz lens
from pathlib import Path
exec((Path(__file__).resolve().parent/'lib.py').read_text('utf8'));import re
it=iter(args)
while True:
    out=next(it,None)
    if out is None:break
    W=int(next(it));f=int(next(it));mode=next(it);s.frame_set(f);cd=D.cameras.new('plan');c=D.objects.new('plan',cd);s.collection.objects.link(c);cd.clip_end=20000;cd.clip_start=1
    if mode=='top':
        x,y,sp=float(next(it)),float(next(it)),float(next(it));cd.type='ORTHO';cd.ortho_scale=sp/U;c.location=world([x,y,1100]);r=W
    else:
        e=[float(next(it)) for _ in range(6)];cd.lens=float(next(it));c.location=world(e[:3]);c.rotation_euler=(Vector(world(e[3:]))-c.location).to_track_quat('-Z','Y').to_euler();r=W*9//16
    s.camera=c;s.render.engine='BLENDER_WORKBENCH';sh=s.display.shading;sh.light='STUDIO';sh.color_type='MATERIAL';sh.show_shadows=mode=='top';sh.show_cavity=True;s.display.render_aa='5'
    for o in s.objects:
        if re.search(r'dust|glass|haze|plume|smoke|sky shell|storm|blowing',o.name,re.I):o.hide_render=True
    s.render.use_motion_blur=False;s.render.use_stamp=False;s.render.image_settings.media_type='IMAGE';s.render.image_settings.file_format='JPEG';s.render.image_settings.quality=88
    s.view_settings.exposure=1.2
    s.render.resolution_x,s.render.resolution_y,s.render.resolution_percentage=W,r,100;s.render.filepath=out;bpy.ops.render.render(write_still=True);print('PLAN',out,flush=True)
