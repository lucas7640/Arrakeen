# Low-resolution stills. Nothing is saved to the .blend.
# blender -b FILE --python view.py -- OUTDIR clay|color WIDTH name[,name...]   (names: f735 = flight frame, or a view below)
import bpy,sys,time
from pathlib import Path
from mathutils import Vector
a=sys.argv[sys.argv.index('--')+1:]; out=Path(a[0]).resolve(); out.mkdir(exist_ok=True,parents=True); mode=a[1]; W=int(a[2]); names=a[3].split(',')
s=bpy.context.scene; D=bpy.data; U=1.5
def w(p): return Vector(((p[0]+7.5)/U,(p[1]+8124.72)/U,p[2]/U))
VIEWS=dict(overview=((4050,-13750,420),(5080,-14480,60),32),
 yard=((4330,-14180,125),(4800,-14560,60),30),
 tower=((4405,-14205,128),(4552,-14362,98),34),
 silos=((4560,-14480,120),(4790,-14733,75),32),
 mill=((5180,-14030,190),(5520,-14389,130),32),
 podium=((4425,-14185,62),(4538,-14340,62),32),
 deck=((4935,-13905,120),(5066,-14030,48),34),
 hall=((4530,-13960,95),(4630,-14055,40),36),
 house=((4760,-14470,175),(4680,-14614,140),36),
 west=((4300,-14900,170),(4760,-14760,70),32),
 top=((5000,-13900,900),(5050,-14560,30),32))
cp=bpy.context.preferences.addons['cycles'].preferences;cp.compute_device_type='OPTIX';cp.refresh_devices()
for d in cp.devices:d.use=d.type=='OPTIX'
s.render.engine='CYCLES';s.cycles.device='GPU';s.cycles.use_denoising=True;s.cycles.denoiser='OPENIMAGEDENOISE'
s.cycles.use_adaptive_sampling=True;s.cycles.adaptive_threshold=.06;s.cycles.samples=48;s.cycles.max_bounces=4;s.cycles.volume_bounces=0
s.render.use_persistent_data=True;s.render.use_motion_blur=False;s.render.use_compositing=False;s.render.use_stamp=False
s.render.image_settings.file_format='PNG';s.render.image_settings.color_mode='RGB'
s.render.resolution_x=W;s.render.resolution_y=W*9//16;s.render.resolution_percentage=100
if mode=='clay':
    m=D.materials.new('clay view');b=m.node_tree.nodes.get('Principled BSDF');b.inputs['Base Color'].default_value=(.42,.40,.37,1);b.inputs['Roughness'].default_value=.8
    s.view_layers[0].material_override=m
    wd=D.worlds.new('clay sky');wd.node_tree.nodes['Background'].inputs[0].default_value=(.62,.70,.82,1);wd.node_tree.nodes['Background'].inputs[1].default_value=.55;s.world=wd
    for o in s.objects:
        if o.type=='LIGHT':o.hide_render=True
        if o.type=='MESH' and o.dimensions.z>1500:o.hide_render=True;print('HIDDEN in clay view',o.name)
    l=D.lights.new('clay sun','SUN');l.energy=3.2;l.angle=.02;l.color=(1,.95,.88);o=D.objects.new('clay sun',l);s.collection.objects.link(o)
    o.rotation_euler=Vector((.62,-.55,-.52)).to_track_quat('-Z','Y').to_euler()
    s.view_settings.exposure=0
c=D.cameras.new('view');c.sensor_width=36;c.clip_end=60000;c.clip_start=.5;v=D.objects.new('view',c);s.collection.objects.link(v);flight=s.camera
for n in names:
    t=time.time()
    if n[0]=='f' and n[1:].isdigit():s.frame_set(int(n[1:]));s.camera=flight
    else:
        p,q,L=VIEWS[n];v.location=w(p);v.rotation_euler=(w(q)-w(p)).to_track_quat('-Z','Y').to_euler();c.lens=L;s.camera=v
    f=out/f'{n}.png';assert not f.exists(),f
    s.render.filepath=str(f);bpy.ops.render.render(write_still=True);print('STILL',n,round(time.time()-t,1),flush=True)
