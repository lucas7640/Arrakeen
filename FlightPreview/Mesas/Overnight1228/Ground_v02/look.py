# Builds the ground into an opened test scene, checks it, renders small stills from the flight camera and can write the drop-in file. The opened scene is never saved.
# blender -b --factory-startup SCENE.blend --python-exit-code 1 --python look.py -- OUTDIR TAG frames(5388,5484 or -) [save=FILE.blend] [before] [plan]
import bpy,sys,time,importlib.util,numpy as np
from pathlib import Path
from mathutils import Vector,Matrix
H=Path(__file__).parent;a=sys.argv[sys.argv.index('--')+1:];out=Path(a[0]);out.mkdir(parents=True,exist_ok=True);tag=a[1];fr=[int(x) for x in a[2].split(',')] if a[2]!='-' else [];s=bpy.context.scene;D=bpy.data
s.frame_set(fr[0] if fr else 5388);F=D.objects['Palace landing decks | frame'];t0=time.time()
Z=np.load(H.parent/'prep'/'ground'/'overnight_height.jpg.npy')
def height(x,y):
    c,r=int(800+x*4/3),int(800-y*4/3);return float(Z[r,c]) if 0<=r<1600 and 0<=c<1600 else 0.
def setup():
    cp=bpy.context.preferences.addons['cycles'].preferences;cp.compute_device_type='OPTIX';cp.refresh_devices()
    for d in cp.devices:d.use=d.type=='OPTIX'
    s.cycles.device='GPU';s.cycles.samples=40;s.cycles.use_denoising=True;s.render.use_motion_blur=False;s.render.use_persistent_data=True
    s.render.resolution_x,s.render.resolution_y,s.render.resolution_percentage=(1280 if 'big' in a else 960),(720 if 'big' in a else 540),100;i=s.render.image_settings;i.media_type='IMAGE';i.file_format='JPEG';i.quality=90
def shoot(tag):
    for f in fr:
        t=time.time();s.frame_set(f);s.render.filepath=str(out/f'overnight_{tag}_{f}.jpg');bpy.ops.render.render(write_still=True);print('GROUND frame',f,round(time.time()-t,1),'s',flush=True)
if 'both' in a:s.cycles.samples=40;setup();shoot('before')
if 'before' not in a:
    sp=importlib.util.spec_from_file_location('ground',H/'ground.py');G=importlib.util.module_from_spec(sp);sp.loader.exec_module(G)
    sys.path.insert(0,str(H));import stones;M=stones.make()
    col=D.collections.new('Palace ground v02');s.collection.children.link(col);root=D.objects.new('Palace ground | frame',None);col.objects.link(root);root.parent=F.parent;root.matrix_parent_inverse=F.matrix_parent_inverse.copy();root.matrix_basis=F.matrix_basis.copy();obs,log=G.build(col,root,M,height);bpy.context.view_layer.update()
    print('GROUND',log);tot=0;d=np.abs(np.array(root.matrix_world)-np.array(F.matrix_world)).max();print('GROUND frame offset',d)
    for o in obs:
        n=len(o.data.vertices);P=np.empty(n*3,'f');o.data.vertices.foreach_get('co',P);P=P.reshape(-1,3);tot+=len(o.data.polygons)
        c=np.clip((800+P[:,0]*4/3).astype(int),0,1599);r=np.clip((800-P[:,1]*4/3).astype(int),0,1599);hit=(Z[r,c]>.35)&(P[:,2]<Z[r,c]);B=P[hit]
        print('GROUND %-32s %7d faces  z %.2f..%.2f  in other things: %d %s'%(o.name,len(o.data.polygons),P[:,2].min(),P[:,2].max(),hit.sum(),np.unique(np.round(B[:,:2]/10)*10,axis=0)[:8].tolist() if hit.any() else ''))
    print('GROUND faces',tot)
    for x in a:
        if x.startswith('save='):
            f=out/x[5:];assert not f.exists(),'file exists';D.libraries.write(str(f),{col},fake_user=True,compress=True);print('GROUND saved',f,round(f.stat().st_size/1e6,1),'MB')
print('GROUND built',round(time.time()-t0,1),'s')
setup()
if 'plan' in a:
    cam=s.camera;cd=D.cameras.new('plan');cd.type='ORTHO';cd.ortho_scale=1050/1.5;cd.clip_end=5000;co=D.objects.new('plan',cd);s.collection.objects.link(co);co.matrix_world=F.matrix_world.to_quaternion().to_matrix().to_4x4();co.location=F.matrix_world@Vector((0,190,900));e=D.lights.new('p','SUN');e.energy=3;e.angle=.1;lo=D.objects.new('p',e);s.collection.objects.link(lo);lo.matrix_world=(F.matrix_world.to_quaternion()@Vector((-.45,-.75,1)).to_track_quat('Z','Y')).to_matrix().to_4x4()
    s.render.resolution_x,s.render.resolution_y=1500,620;uc=s.render.use_compositing;s.render.use_compositing=False;hid=[o for o in D.objects if o.name.startswith('163 | Susp') and not o.hide_render]
    for o in hid:o.hide_render=True
    s.camera=co;s.render.filepath=str(out/f'overnight_{tag}_plan.jpg');bpy.ops.render.render(write_still=True);s.camera=cam;lo.hide_render=True;s.render.use_compositing=uc;s.render.resolution_x,s.render.resolution_y=960,540
    for o in hid:o.hide_render=False
shoot(tag)
