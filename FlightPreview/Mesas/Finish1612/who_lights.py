# Which cabin light makes the lower-left glare and the blue on the pillars? One small render per light. Saves nothing.
from pathlib import Path
exec((Path(__file__).resolve().parent/'lib.py').read_text('utf8'))
cp=bpy.context.preferences.addons['cycles'].preferences;cp.compute_device_type='OPTIX';cp.refresh_devices()
for d in cp.devices:d.use=d.type=='OPTIX'
s.render.resolution_x,s.render.resolution_y,s.render.resolution_percentage=640,360,100;s.cycles.samples=64;s.cycles.use_adaptive_sampling=False;s.cycles.use_denoising=True;s.render.use_motion_blur=False;s.render.use_persistent_data=True;s.render.use_compositing=False
s.render.image_settings.media_type='IMAGE';s.render.image_settings.file_format='OPEN_EXR'
f=int(args[1]);s.frame_set(f);cam=s.camera.matrix_world.translation
print('WHO dof',s.camera.data.dof.use_dof,s.camera.data.dof.aperture_fstop)
L=[o for o in s.objects if o.type=='LIGHT' and not o.hide_render and (o.matrix_world.translation-cam).length*1.5<8]
def shot(tag):
    p=args[0]+tag+'.exr';s.render.filepath=p;bpy.ops.render.render(write_still=True);i=D.images.load(p,check_existing=False);a=np.empty(len(i.pixels),'f');i.pixels.foreach_get(a);a=a.reshape(360,640,4)[...,:3].copy();D.images.remove(i);return a
base=shot('base');R={'glare':(slice(12,72),slice(40,175)),'left pillar':(slice(100,250),slice(180,215)),'all':(slice(0,360),slice(0,640))}
for k,(y,x) in R.items():print('WHO base',k,(base[y,x].mean((0,1))*1000).round(2).tolist(),'max',(base[y,x].max((0,1))*1000).round(1).tolist())
for n_,o in enumerate(L):
    o.hide_render=True;a=shot('t');o.hide_render=False
    print('WHO',o.name,{k:((base[y,x]-a[y,x]).mean((0,1))*1000).round(2).tolist() for k,(y,x) in R.items()},'glare peak drop',((base-a)[R['glare']].max((0,1))*1000).round(1).tolist(),flush=True)