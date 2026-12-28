# Low-resolution stills. Nothing is saved to the .blend.
# blender -b FILE --python view.py -- OUTDIR clay|color WIDTH name[,name...]   (f1690 = flight frame, or a view below)
import bpy,sys,time
from pathlib import Path
from mathutils import Vector
a=sys.argv[sys.argv.index('--')+1:]; out=Path(a[0]).resolve(); out.mkdir(exist_ok=True,parents=True); mode=a[1]; W=int(a[2]); names=a[3].split(',')
s=bpy.context.scene; D=bpy.data; U=1.5
def w(p): return Vector(((p[0]+7.5)/U,(p[1]+8124.72)/U,p[2]/U))
VIEWS=dict(overview=((3950,-4750,620),(5150,-4060,20),30),
 top=((5185,-4300,3400),(5185,-4299,0),38),
 pads=((4560,-4230,190),(4960,-3900,20),30),
 concourse=((4640,-4110,120),(5185,-3910,60),30),
 dock=((3990,-4690,230),(4440,-5030,90),30),
 signal=((5010,-4190,150),(5185,-3910,130),26),
 gate=((4330,-3960,60),(4560,-3910,50),28),
 hall=((3790,-4290,75),(3965,-4130,18),28),
 tower=((4040,-4500,95),(4185,-4370,78),24),
 reception=((4085,-4215,60),(4270,-4075,18),28),
 yard=((3800,-4740,60),(3950,-4640,8),30),
 stacks=((3890,-4890,75),(4010,-5030,8),30),
 shelter=((4790,-4060,92),(4738,-4011,76),30),
 docks=((3960,-5330,220),(4400,-5090,105),30),
 road=((3905,-3925,20),(4300,-3985,22),24),
 arcade=((4205,-3915,14),(4260,-3990,22),24),
 door=((3835,-4190,14),(3869,-4150,9),30),
 approach=((3700,-4480,190),(4330,-4060,40),32),
 customs=((4090,-3600,75),(4300,-3400,15),28),
 barracks=((3850,-5010,50),(4000,-4880,8),28),
 paving=((4180,-4560,330),(4560,-4250,0),30),
 porch=((3900,-4924,9),(3914,-4896,6),28),
 depot=((4150,-3520,16),(4192,-3462,10),26),
 lane=((4300,-4480,60),(4400,-4360,0),28),
 petal=((4820,-4230,75),(4960,-4120,25),30))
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
