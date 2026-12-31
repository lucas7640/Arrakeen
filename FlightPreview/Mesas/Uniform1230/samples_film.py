# ward_pic.py with every green in turn: samples_film.py -- OUTPREFIX new view:frame NUMBERS
# real light pictures of Hayt on the deck, whole figure or film camera. blender -b work/base.blend -P ward_pic.py -- OUTPREFIX WHAT view:frame ...   WHAT: before, new, old
import bpy,sys,os
from pathlib import Path
from mathutils import Vector,Matrix
H=Path(__file__).resolve().parent;sys.path.insert(0,str(H));a=sys.argv[sys.argv.index('--')+1:];D=bpy.data;s=bpy.context.scene;what=a[1]
import walk_apply,sky_clear,cam_steady
if what!='before':
    os.environ['WEAR']=what;walk_apply.apply()
else:walk_apply.apply()
sky_clear.apply();cam_steady.apply();film=s.camera
cp=bpy.context.preferences.addons['cycles'].preferences;cp.compute_device_type='OPTIX';cp.refresh_devices()
for d in cp.devices:d.use=d.type=='OPTIX'
s.render.engine='CYCLES';s.cycles.device='GPU';s.cycles.samples=int(os.environ.get('SPP','24'));s.cycles.use_denoising=True;s.cycles.denoiser='OPENIMAGEDENOISE';s.render.use_persistent_data=True;s.render.use_motion_blur=False;s.render.resolution_percentage=100;i=s.render.image_settings;i.media_type='IMAGE';i.file_format='PNG'
c=D.cameras.new('look');cam=D.objects.new('look',c);s.collection.objects.link(cam);c.lens=70;c.sensor_width=36;c.sensor_fit='VERTICAL';c.sensor_height=24;c.clip_start=.02;c.clip_end=5000;root=D.objects['167 | Hayt']
V={'front':((0,-5.6,1.25),.97),'q':((-2.9,-4.8,1.35),.97),'back':((1.6,5.4,1.4),.97),'chest':((-.75,-4.4,1.5),1.40),'cback':((1.0,4.3,1.6),1.40)}
if os.environ.get('DAY'):                                    # plain white light, to judge colours
    for l in D.lights:l.color=(1,1,1);l.use_temperature=False
    wd=D.worlds.new('plain');wd.use_nodes=True;bg=next(q for q in wd.node_tree.nodes if q.type=='BACKGROUND');bg.inputs[0].default_value=(.8,.8,.8,1);bg.inputs[1].default_value=float(os.environ['DAY']);s.world=wd
import onegreen
for num in a[3]:
    onegreen.apply(num);a[2:3]=[a[2]]
    for t in a[2:3]:
        n,f=t.split(':');s.frame_set(int(f))
        if n=='film':s.camera=film;s.render.resolution_x,s.render.resolution_y=960,540
        else:
            s.camera=cam;s.render.resolution_x,s.render.resolution_y=(480,720) if n[0]!='c' else (640,680);e,h=V[n];M=root.matrix_world;at=M@Vector((0,0,h/1.5));p=M@(Vector(e)/1.5);cam.matrix_world=Matrix.LocRotScale(p,(at-p).to_track_quat('-Z','Y'),None);c.lens=62 if n[0]!='c' else 112
        s.render.filepath=f'{a[0]}{num}_{what}_{n}_{f}.png';bpy.ops.render.render(write_still=True)
print('FILM done')
