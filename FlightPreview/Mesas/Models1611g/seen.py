# How many screen pixels each added object really gets, cockpit and buildings included. Flat ID colours, no lighting.
# blender -b FILE -P seen.py -- OUTDIR COLLECTION_PREFIX frame...
from pathlib import Path
exec((Path(__file__).resolve().parent/'lib.py').read_text('utf8'));import re
out=Path(args[0]);pre=tuple(args[1].split(','));new=[o for c in D.collections if c.name.startswith(pre) for o in c.objects];pal=[(1,0,0),(0,1,0),(0,0,1),(1,1,0),(1,0,1),(0,1,1),(1,.5,0),(.5,0,1),(1,1,1),(.5,1,.5)]
for o in s.objects:
    o.color=(0,0,0,1)
    if re.search(r'dust|glass|haze|plume|smoke|sky shell|storm|windscreen|blowing',o.name,re.I) and o not in new:o.hide_render=True
for i,o in enumerate(new):o.color=(*pal[i%len(pal)],1)
s.render.engine='BLENDER_WORKBENCH';sh=s.display.shading;sh.light='FLAT';sh.color_type='OBJECT';sh.show_cavity=False;sh.show_shadows=False;s.display.render_aa='OFF';s.render.use_motion_blur=False;s.render.use_stamp=False
s.view_settings.view_transform='Standard';s.view_settings.look='None';s.view_settings.exposure=0;s.view_settings.gamma=1;s.view_settings.use_curve_mapping=False
s.render.image_settings.media_type='IMAGE';s.render.image_settings.file_format='PNG';s.render.image_settings.color_mode='RGB';s.render.resolution_x,s.render.resolution_y,s.render.resolution_percentage=1920,1080,100
for f in map(int,args[2:]):
    s.frame_set(f);p=str(out/f'id_{f:04d}.png');s.render.filepath=p;bpy.ops.render.render(write_still=True);im=D.images.load(p);a=np.empty(1920*1080*4,'f');im.pixels.foreach_get(a);a=a.reshape(-1,4)[:,:3];r=[]
    for i,o in enumerate(new):
        c=np.array(pal[i%len(pal)]);m=(abs(a-np.where(c==.5,.735,c))<.12).all(1)|(abs(a-c)<.12).all(1);n=int(m.sum())
        if n:y,x=np.divmod(np.where(m)[0],1920);r.append('%s %d px (x %d-%d, y %d-%d)'%(o.name,n,x.min(),x.max(),1080-y.max(),1080-y.min()))
    print('SEEN',f,' | '.join(r) or 'nothing',flush=True)
