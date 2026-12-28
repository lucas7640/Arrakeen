# Builds the fort parts into the opened test scene (prep\fort\site_fort.blend), checks them, renders small stills from the flight camera and can write the drop-in file. The opened scene is never saved.
# blender -b --factory-startup SCENE.blend --python-exit-code 1 --python look.py -- OUTDIR TAG frames(2700,2748 or -) [both] [before] [plan] [close] [big] [traffic] [stone] [save=FILE.blend]
import bpy,sys,time,math,numpy as np
from pathlib import Path
from mathutils import Vector,Matrix
sys.dont_write_bytecode=True
H=Path(__file__).parent;a=sys.argv[sys.argv.index('--')+1:];out=Path(a[0]);out.mkdir(parents=True,exist_ok=True);tag=a[1];fr=[int(x) for x in a[2].split(',')] if a[2]!='-' else [];s=bpy.context.scene;D=bpy.data
s.frame_set(fr[0] if fr else 2748);F=D.objects['North Fort site | frame'];t0=time.time();Z=np.load(H.parent/'prep'/'fort'/'height.npy')
def clay():
    """plain colours close to the later stones, with a small difference from slab to slab"""
    def m(n,c,v=.16,r=.85,met=0.):
        x=D.materials.new('Fort clay | '+n);x.use_nodes=True;t=x.node_tree;b=next(k for k in t.nodes if k.type=='BSDF_PRINCIPLED');b.inputs['Roughness'].default_value=r;b.inputs['Metallic'].default_value=met;at=t.nodes.new('ShaderNodeAttribute');at.attribute_name='tone';mr=t.nodes.new('ShaderNodeMapRange');mr.inputs['To Min'].default_value=1-v;mr.inputs['To Max'].default_value=1+v
        mx=t.nodes.new('ShaderNodeVectorMath');mx.operation='SCALE';mx.inputs[0].default_value=c;t.links.new(at.outputs['Fac'],mr.inputs['Value']);t.links.new(mr.outputs[0],mx.inputs['Scale']);t.links.new(mx.outputs[0],b.inputs['Base Color']);return x
    return dict(stone=m('stone',(.45,.33,.23)),pale=m('pale',(.56,.44,.32),.10),floor=m('floor',(.50,.375,.265)),paving=m('paving',(.395,.300,.215)),landing=m('landing',(.262,.208,.160)),pave_pale=m('band',(.50,.39,.28),.10),bronze=m('bronze',(.30,.19,.09),.05,.45,.8),hatch=m('hatch',(.10,.125,.115),.08,.55,.3),dark=m('dark',(.045,.04,.036),.1),joint=m('joint',(.10,.085,.07),.05),sand=m('sand',(.46,.32,.20),.05))
def setup():
    cp=bpy.context.preferences.addons['cycles'].preferences;cp.compute_device_type='OPTIX';cp.refresh_devices()
    for d in cp.devices:d.use=d.type=='OPTIX'
    s.cycles.device='GPU';s.cycles.samples=40;s.cycles.use_denoising=True;s.render.use_motion_blur=False;s.render.use_persistent_data=True
    s.render.resolution_x,s.render.resolution_y,s.render.resolution_percentage=(1280 if 'big' in a else 960),(720 if 'big' in a else 540),100;i=s.render.image_settings;i.media_type='IMAGE';i.file_format='JPEG';i.quality=90
def shoot(tag):
    for f in fr:
        t=time.time();s.frame_set(f);s.render.filepath=str(out/f'overnight_{tag}_{f}.jpg');bpy.ops.render.render(write_still=True);print('FORT frame',f,round(time.time()-t,1),'s',flush=True)
setup()
if 'both' in a or 'before' in a:shoot('before')
if 'before' not in a:
    import importlib.util as U
    sp=U.spec_from_file_location('fort',H/'fort.py');B=U.module_from_spec(sp);sp.loader.exec_module(B)
    if 'stone' in a:sys.path.insert(0,str(H));import stones;M=stones.make()
    else:M=clay()
    col=D.collections.new('North Fort '+H.name.split('_')[-1]);s.collection.children.link(col);root=D.objects.new('North Fort | frame',None);col.objects.link(root);root.parent=F.parent;root.matrix_parent_inverse=F.matrix_parent_inverse.copy();root.matrix_basis=F.matrix_basis.copy();obs,log=B.build(col,root,M);bpy.context.view_layer.update()
    print('FORT',log,'frame offset',np.abs(np.array(root.matrix_world)-np.array(F.matrix_world)).max());tot=0;up=[]
    for o in obs:
        n=len(o.data.vertices);P=np.empty(n*3,'f');o.data.vertices.foreach_get('co',P);P=P.reshape(-1,3);tot+=len(o.data.polygons);c=(800+P[:,0]/.75).astype(int);r=(800-P[:,1]/.75).astype(int);ins=(c>=0)&(c<1600)&(r>=0)&(r<1600);h=np.zeros(n);h[ins]=Z[r[ins],c[ins]]
        base=np.where(P[:,2]>30,44.70,.45);hit=ins&(h>base)&(P[:,2]>base-.15)&(P[:,2]<h-.05);Q=P[hit];up.append(P[(P[:,2]>.45)&((P[:,2]<30)|(P[:,2]>44.65))])
        print('FORT %-38s %7d faces z %.2f..%.2f  under other things: %d %s'%(o.name,len(o.data.polygons),P[:,2].min(),P[:,2].max(),hit.sum(),np.unique(np.round(Q[:,:2]/10)*10,axis=0)[:12].astype(int).tolist() if hit.any() else ''))
    # slab tops that lie at the same height as a road or roof marking that is already there would flicker
    for n0,z0,z1 in(('yard paving',.34,.42),('roof paving',44.583,44.64)):
        me=next(o for o in obs if o.name.endswith(n0)).data;k=len(me.polygons);C=np.empty(k*3,'f');me.polygons.foreach_get('center',C);C=C.reshape(-1,3);N=np.empty(k*3,'f');me.polygons.foreach_get('normal',N);C=C[(N.reshape(-1,3)[:,2]>.99)&(C[:,2]<44.6)];C=C[(np.abs(C[:,0])<599)&(np.abs(C[:,1])<599)];h=Z[(800-C[:,1]/.75).astype(int),(800+C[:,0]/.75).astype(int)];b=(h>z0)&(h<z1);print('FORT same height as something already there:',n0,int(b.sum()),'of',len(C),np.unique(np.round(C[b][:,:2]/20)*20,axis=0)[:12].astype(int).tolist())
    print('FORT faces',tot);up=np.concatenate(up)
    if 'traffic' in a:
        # raised parts against everything that moves here: does any of them stand inside a ship, a transport or a squad?
        W=0;seen=set()
        for f in range(2450,3051,20):
            s.frame_set(f);I=np.array(F.matrix_world.inverted())
            for i in bpy.context.evaluated_depsgraph_get().object_instances:
                p=i.parent if i.is_instance and i.parent else i.object;t=p.name
                if i.object.type!='MESH' or not(t.startswith(('Fort | ','23 | Escort')) or (i.object.parent and i.object.parent.name.startswith('23 | Escort'))):continue
                C=(np.c_[np.array([[*v] for v in i.object.bound_box]),np.ones(8)]@(I@np.array(i.matrix_world)).T)[:,:3];lo,hi=C.min(0)-.3,C.max(0)+.3
                if lo[2]>50 or (hi-lo).max()>80:continue
                seen.add(t.split(' | ')[0]+' | '+t.split(' | ')[1]);k=((up>lo)&(up<hi)).all(1).sum()
                if k:W+=1;W<12 and print('FORT traffic',f,t,i.object.name,k,lo.round(1),hi.round(1))
        print('FORT traffic hits',W,sorted(seen))
    for x in a:
        if x.startswith('save='):
            f=out/x[5:];assert not f.exists(),'file exists';D.libraries.write(str(f),{col},fake_user=True,compress=True);print('FORT saved',f,round(f.stat().st_size/1e6,1),'MB')
print('FORT built',round(time.time()-t0,1),'s')
if 'plan' in a or 'close' in a:
    s.frame_set(2748);cam=s.camera;uc=s.render.use_compositing;s.render.use_compositing=False;e=D.lights.new('p','SUN');e.energy=3;e.angle=.1;lo=D.objects.new('p',e);s.collection.objects.link(lo);lo.matrix_world=(F.matrix_world.to_quaternion()@Vector((-.45,-.75,1)).to_track_quat('Z','Y')).to_matrix().to_4x4();rs=s.render.resolution_x,s.render.resolution_y
    def view(n,loc,look,scale=None,res=(1500,840)):
        cd=D.cameras.new(n);cd.clip_end=5000;co=D.objects.new(n,cd);s.collection.objects.link(co);L,K=Vector(loc),Vector(look);q=(L-K).to_track_quat('Z','Y') if scale is None else Matrix.Identity(3).to_quaternion();cd.lens=30
        if scale:cd.type='ORTHO';cd.ortho_scale=scale/1.5
        co.matrix_world=Matrix.LocRotScale(F.matrix_world@L,F.matrix_world.to_quaternion()@q,None);s.camera=co;s.render.resolution_x,s.render.resolution_y=res;s.render.filepath=str(out/f'overnight_{tag}_{n}.jpg');bpy.ops.render.render(write_still=True)
    if 'plan' in a:view('plan',(300,-20,900),(300,-20,0),640,(1500,900))
    if 'close' in a:view('close_roof',(150,-215,92),(255,-40,44));view('close_yard',(-20,205,60),(70,40,10));view('close_ramp',(575,-235,105),(495,-130,40));view('close_vents',(120,215,92),(230,120,42));view('close_end',(-60,-560,75),(30,-705,0));view('close_cistern',(-150,-215,95),(-310,-420,0));view('close_north',(60,330,95),(230,165,5))
    s.camera=cam;lo.hide_render=True;s.render.use_compositing=uc;s.render.resolution_x,s.render.resolution_y=rs
if 'before' not in a:shoot(tag)
