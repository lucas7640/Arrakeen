# Puts the new house models in the place of the old ones in the opened test scene (prep\settlement\site_settlement.blend), renders small stills and can write the drop-in file. The opened scene is never saved.
# blender -b --factory-startup SCENE.blend --python-exit-code 1 --python look.py -- OUTDIR TAG frames(684,700 or -) [before] [close] [day] [big] [save=FILE.blend]
import bpy,sys,time,numpy as np
from pathlib import Path
from mathutils import Vector,Matrix
sys.dont_write_bytecode=True;H=Path(__file__).parent;sys.path.insert(0,str(H));a=sys.argv[sys.argv.index('--')+1:];out=Path(a[0]);out.mkdir(parents=True,exist_ok=True);tag=a[1];fr=[int(x) for x in a[2].split(',')] if a[2]!='-' else [];s=bpy.context.scene;D=bpy.data;s.frame_set(684);F=D.objects['Settlement | frame']
cp=bpy.context.preferences.addons['cycles'].preferences;cp.compute_device_type='OPTIX';cp.refresh_devices()
for d in cp.devices:d.use=d.type=='OPTIX'
s.cycles.device='GPU';s.cycles.samples=40;s.cycles.use_denoising=True;s.render.use_motion_blur=False;s.render.use_persistent_data=True;s.render.resolution_x,s.render.resolution_y,s.render.resolution_percentage=(1280 if 'big' in a else 960),(720 if 'big' in a else 540),100;i=s.render.image_settings;i.media_type='IMAGE';i.file_format='JPEG';i.quality=90
if 'before' not in a:
    import houses
    M=houses.build();n=0;col=D.collections.new('Workers houses '+H.name.split('_')[-1])
    for k,me in M.items():
        old=next(o for o in D.objects if o.type=='MESH' and o.name.startswith('Module') and o.name.endswith(k));b=np.array(old.bound_box)*1.5;print('HOUSE swap',k,'old top',b[:,2].max().round(1),'new top',round(max(v.co.z for v in me.vertices)*1.5,1));old.data=me;n+=1;q=D.objects.new('Workers house | '+k,me);q.location=((int(k[-1])%4)*28,-24*k.startswith('Store'),0);col.objects.link(q)
    print('HOUSE models',n,'faces',sum(len(m.polygons) for m in M.values()));bpy.context.view_layer.update()
    if 'ground' in a:
        import ground;t0=time.time();gc=D.collections.new('Settlement ground '+H.name.split('_')[-1]);s.collection.children.link(gc);root=D.objects.new('Settlement ground | frame',None);gc.objects.link(root);root.parent=F.parent;root.matrix_parent_inverse=F.matrix_parent_inverse.copy();root.matrix_basis=F.matrix_basis.copy();bpy.context.view_layer.update();log={};ground.build(gc,root,F,dict(pad=D.materials['Wards | Packed silt'],stone=D.materials['163 | Worn limestone'],wall=D.materials['163 | Earthen render'],sand=D.materials['ARR19 • Dune sand']),log);bpy.context.view_layer.update();print('HOUSE ground',log,round(time.time()-t0,1),'s')
        for x in a:
            if x.startswith('gsave='):f=out/x[6:];assert not f.exists(),'file exists';W=D.objects['1.6.12 | World slide'];K=(root.parent,root.matrix_parent_inverse.copy(),root.matrix_basis.copy());loc=W.matrix_world.inverted()@root.matrix_world;root.parent=None;root.matrix_parent_inverse.identity();root.matrix_basis=loc;D.libraries.write(str(f),{gc},fake_user=True,compress=True);root.parent,root.matrix_parent_inverse,root.matrix_basis=K;bpy.context.view_layer.update();print('HOUSE saved',f,round(f.stat().st_size/1e6,1),'MB')
    for x in a:
        if x.startswith('save='):f=out/x[5:];assert not f.exists(),'file exists';D.libraries.write(str(f),{col},fake_user=True,compress=True);print('HOUSE saved',f,round(f.stat().st_size/1e6,1),'MB')
if 'close' in a or 'day' in a:
    cam=s.camera;rs=s.render.resolution_x,s.render.resolution_y
    def view(n,loc,look,lens=30):
        cd=D.cameras.new(n);cd.clip_end=5000;cd.lens=lens;co=D.objects.new(n,cd);s.collection.objects.link(co);L,K=Vector(loc),Vector(look);co.matrix_world=Matrix.LocRotScale(F.matrix_world@L,F.matrix_world.to_quaternion()@(L-K).to_track_quat('Z','Y'),None);s.camera=co;s.render.resolution_x,s.render.resolution_y=1500,840;s.render.filepath=str(out/f'overnight_{tag}_{n}.jpg');bpy.ops.render.render(write_still=True)
    V=dict(street=((-262,70,46),(-160,178,2)),row=((115,150,42),(215,262,2)),air=((-330,-40,120),(-170,130,0)),south=((-60,-60,75),(-215,-215,0)))
    if 'close' in a:[view('dusk_'+k,*v) for k,v in V.items()]
    if 'day' in a:
        uc=s.render.use_compositing;s.render.use_compositing=False;e=D.lights.new('p','SUN');e.energy=2.6;e.angle=.06;e.color=(1,.88,.74);lo=D.objects.new('p',e);s.collection.objects.link(lo);lo.matrix_world=(F.matrix_world.to_quaternion()@Vector((-.55,-.7,.75)).to_track_quat('Z','Y')).to_matrix().to_4x4();[view('day_'+k,*v) for k,v in V.items()];lo.hide_render=True;s.render.use_compositing=uc
    s.camera=cam;s.render.resolution_x,s.render.resolution_y=rs
for f in fr:t=time.time();s.frame_set(f);s.render.filepath=str(out/f'overnight_{tag}_{f}.jpg');bpy.ops.render.render(write_still=True);print('HOUSE frame',f,round(time.time()-t,1),'s',flush=True)
