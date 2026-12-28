# Puts the new rock walls on the opened city copy in memory, hides the old ones there, renders small stills, can write the drop-in file. The opened city is never saved.
# blender -b --factory-startup CITY.blend --python-exit-code 1 --python look.py -- OUTDIR TAG frames(636,684 or -) [old] [day] [dusk] [big] [save=FILE.blend]
import bpy,sys,time,json,numpy as np
from pathlib import Path
from mathutils import Vector,Matrix
sys.dont_write_bytecode=True;H=Path(__file__).parent;sys.path.insert(0,str(H));a=sys.argv[sys.argv.index('--')+1:];out=Path(a[0]);out.mkdir(parents=True,exist_ok=True);tag=a[1];fr=[int(x) for x in a[2].split(',')] if a[2]!='-' else [];s=bpy.context.scene;D=bpy.data;s.frame_set(636);W=D.objects['1.6.12 | World slide'];t0=time.time()
import rocks
if 'old' not in a:
    col=D.collections.new('Rock walls '+H.name.split('_')[-1]);s.collection.children.link(col);root=D.objects.new('Rock walls | frame',None);col.objects.link(root);O=rocks.build(col,root);print('ROCK built',round(time.time()-t0,1),'s')
    for l in rocks.LOG:print('ROCK wall, length, rows, near rows, faces, fallen blocks, half width, height',l)
    for x in a:
        if x.startswith('save='):f=out/x[5:];assert not f.exists(),'file exists';D.libraries.write(str(f),{col},fake_user=True,compress=True);print('ROCK saved',f,round(f.stat().st_size/1e6,1),'MB')
    root.parent=W
    for n in rocks.NAMES:D.objects[n].hide_render=True
bpy.context.view_layer.update();cp=bpy.context.preferences.addons['cycles'].preferences;cp.compute_device_type='OPTIX';cp.refresh_devices()
for d in cp.devices:d.use=d.type=='OPTIX'
s.cycles.device='GPU';s.cycles.samples=40;s.cycles.use_denoising=True;s.render.use_motion_blur=False;s.render.use_persistent_data=True;s.render.resolution_x,s.render.resolution_y,s.render.resolution_percentage=(1280 if 'big' in a else 960),(720 if 'big' in a else 540),100;i=s.render.image_settings;i.media_type='IMAGE';i.file_format='JPEG';i.quality=90
if 'day' in a or 'dusk' in a:
    cam=s.camera;rs=s.render.resolution_x,s.render.resolution_y;J=json.load(open(H.parent/'prep'/'rock_view.json'));CP={f:p for f,p in J['cam']}
    def view(n,nm,f,lens=30):          # from the flight path, 45 m ahead of the ship, towards the nearest part of the wall
        p=np.array([q for q in J['pts'][nm] if q[4]==f]);c=p[np.argsort(p[:,3])[:max(8,len(p)//3)],:3].mean(0);P=np.array(CP[f]);d=(c-P)/np.linalg.norm(c-P);P=(P+d*45)/U;c=c/U;cd=D.cameras.new(n);cd.clip_end=30000;cd.lens=lens;co=D.objects.new(n,cd);s.collection.objects.link(co);co.matrix_world=W.matrix_world@Matrix.LocRotScale(Vector(P),(Vector(P)-Vector(c)).to_track_quat('Z','Y'),None);s.camera=co;s.render.resolution_x,s.render.resolution_y=1500,840;s.render.filepath=str(out/f'overnight_{tag}_{n}.jpg');bpy.ops.render.render(write_still=True)
    U=1.5;V=dict(w21=('Wadi 21 | West',648),w21b=('Wadi 21 | West',840),w11=('Wadi 11 | West',504),e21=('Wadi 21 | East',864))
    if 'dusk' in a:[view('dusk_'+k,*v) for k,v in V.items()]
    if 'day' in a:
        uc=s.render.use_compositing;s.render.use_compositing=False;e=D.lights.new('p','SUN');e.energy=2.6;e.angle=.02;e.color=(1,.88,.74);lo=D.objects.new('p',e);s.collection.objects.link(lo);lo.matrix_world=(W.matrix_world.to_quaternion()@Vector((-.55,-.7,.62)).to_track_quat('Z','Y')).to_matrix().to_4x4();[view('day_'+k,*v) for k,v in V.items()];lo.hide_render=True;s.render.use_compositing=uc
    s.camera=cam;s.render.resolution_x,s.render.resolution_y=rs
for f in fr:t=time.time();s.frame_set(f);s.render.filepath=str(out/f'overnight_{tag}_{f}.jpg');bpy.ops.render.render(write_still=True);print('ROCK frame',f,round(time.time()-t,1),'s',flush=True)
