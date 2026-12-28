# Builds the temple roof parts into the opened test scene (prep\sanctuary\site_sanctuary.blend), checks them, renders small stills from the flight camera and can write the drop-in file. The opened scene is never saved.
# blender -b --factory-startup SCENE.blend --python-exit-code 1 --python look.py -- OUTDIR TAG frames(4860,4920 or -) [plan] [close] [big] [dusk] [traffic] [stone] [save=FILE.blend]
import bpy,sys,time,math,numpy as np
from pathlib import Path
from mathutils import Vector,Matrix
sys.dont_write_bytecode=True
H=Path(__file__).parent;a=sys.argv[sys.argv.index('--')+1:];out=Path(a[0]);out.mkdir(parents=True,exist_ok=True);tag=a[1];fr=[int(x) for x in a[2].split(',')] if a[2]!='-' else [];s=bpy.context.scene;D=bpy.data
s.frame_set(4860);F=D.objects['Sanctuary site | frame'];t0=time.time();Z=np.load(H.parent/'prep'/'sanctuary'/'height.npy');CX=-193.54
def clay():
    """plain colours close to the later stones, with a small difference from slab to slab"""
    def m(n,c,v=.16,r=.85,met=0.):
        x=D.materials.new('Temple clay | '+n);x.use_nodes=True;t=x.node_tree;b=next(k for k in t.nodes if k.type=='BSDF_PRINCIPLED');b.inputs['Roughness'].default_value=r;b.inputs['Metallic'].default_value=met;at=t.nodes.new('ShaderNodeAttribute');at.attribute_name='tone';mr=t.nodes.new('ShaderNodeMapRange');mr.inputs['To Min'].default_value=1-v;mr.inputs['To Max'].default_value=1+v
        mx=t.nodes.new('ShaderNodeVectorMath');mx.operation='SCALE';mx.inputs[0].default_value=c;t.links.new(at.outputs['Fac'],mr.inputs['Value']);t.links.new(mr.outputs[0],mx.inputs['Scale']);t.links.new(mx.outputs[0],b.inputs['Base Color']);return x
    return dict(stone=m('stone',(.47,.365,.265)),pale=m('pale',(.60,.49,.375),.10),floor=m('floor',(.57,.44,.32)),paving=m('paving',(.47,.365,.265)),green=m('green',(.055,.125,.085),.14,.6),bronze=m('bronze',(.30,.19,.09),.05,.45,.8),dark=m('dark',(.045,.04,.036),.1),joint=m('joint',(.12,.10,.08),.05),sand=m('sand',(.62,.42,.26),.03))
cp=bpy.context.preferences.addons['cycles'].preferences;cp.compute_device_type='OPTIX';cp.refresh_devices()
for d in cp.devices:d.use=d.type=='OPTIX'
s.cycles.device='GPU';s.cycles.samples=40;s.cycles.use_denoising=True;s.render.use_motion_blur=False;s.render.use_persistent_data=True;s.render.resolution_x,s.render.resolution_y,s.render.resolution_percentage=(1280 if 'big' in a else 960),(720 if 'big' in a else 540),100;i=s.render.image_settings;i.media_type='IMAGE';i.file_format='JPEG';i.quality=90
import importlib.util as U
sp=U.spec_from_file_location('roof',H/'roof.py');B=U.module_from_spec(sp);sp.loader.exec_module(B)
if 'stone' in a:sys.path.insert(0,str(H));import stones;M=stones.make()
else:M=clay()
if 'oldsand' in a:M['sand']=D.materials['ARR19 • Dune sand']          # the sand that already lies in this court
if 'noshade' in a:[print('ROOF sun',o.name,o.data.use_shadow,o.light_linking.blocker_collection and [x.name.encode('ascii','replace').decode()[:40] for x in o.light_linking.blocker_collection.objects][:6]) for o in D.objects if o.type=='LIGHT' and o.data.type=='SUN']
col=D.collections.new('Temple roof '+H.name.split('_')[-1]);s.collection.children.link(col);root=D.objects.new('Temple roof | frame',None);col.objects.link(root);root.parent=F.parent;root.matrix_parent_inverse=F.matrix_parent_inverse.copy();root.matrix_basis=F.matrix_basis@Matrix.Translation((CX,0,0));obs,log=B.build(col,root,M);bpy.context.view_layer.update();print('ROOF',log,'root',[round(v,4) for v in root.location]);tot=0;up=[]
for o in obs:
    n=len(o.data.vertices);P=np.empty(n*3,'f');o.data.vertices.foreach_get('co',P);P=P.reshape(-1,3).copy();P[:,0]+=CX;tot+=len(o.data.polygons);c=(800+P[:,0]/.75).astype(int);r=(800-P[:,1]/.75).astype(int);ins=(c>=0)&(c<1600)&(r>=0)&(r<1600);h=np.zeros(n);h[ins]=Z[r[ins],c[ins]]
    lv=np.array([.2,38.,51.8,55.4]);base=lv[np.clip(np.searchsorted(lv,P[:,2]+.45)-1,0,3)];hit=ins&(h>P[:,2]+.05)&(np.min(np.abs(h[:,None]-lv[None]),1)>.06)&(P[:,2]>base-.15);Q=P[hit];up.append(P[P[:,2]>.3]);print('ROOF %-38s %7d faces z %.2f..%.2f  under other things: %d %s'%(o.name,len(o.data.polygons),P[:,2].min(),P[:,2].max(),hit.sum(),np.unique(np.round(Q/10)*10,axis=0)[:14].astype(int).tolist() if hit.any() else ''))
print('ROOF faces',tot,'built',round(time.time()-t0,1),'s');up=np.concatenate(up)
if 'traffic' in a:
    # raised parts against everything that moves here
    pos={};W=0;seen=set()
    for f in range(4500,5261,20):
        s.frame_set(f);I=np.array(F.matrix_world.inverted())
        for i in bpy.context.evaluated_depsgraph_get().object_instances:
            if i.object.type!='MESH' or i.object.name.startswith('Temple roof'):continue
            p=i.parent if i.is_instance and i.parent else i.object;key=(p.name,i.object.name,tuple(i.persistent_id[:2]) if i.is_instance else 0);m=I@np.array(i.matrix_world);old=pos.get(key);pos[key]=m[:3,3]
            if old is None or np.abs(old-m[:3,3]).max()<.05:continue
            C=(np.c_[np.array([[*v] for v in i.object.bound_box]),np.ones(8)]@m.T)[:,:3];lo,hi=C.min(0)-.3,C.max(0)+.3
            if lo[2]>75 or (hi-lo).max()>120 or lo[0]>420 or hi[0]<-810 or lo[1]>110 or hi[1]<-1110:continue
            seen.add(p.name.split(' | ')[0]);k=((up>lo)&(up<hi)).all(1).sum()
            if k:W+=1;W<12 and print('ROOF traffic',f,p.name,i.object.name,k,lo.round(1),hi.round(1))
    print('ROOF traffic hits',W,'moving things over the site',sorted(seen)[:12])
for x in a:
    if x.startswith('save='):f=out/x[5:];assert not f.exists(),'file exists';D.libraries.write(str(f),{col},fake_user=True,compress=True);print('ROOF saved',f,round(f.stat().st_size/1e6,1),'MB')
if 'plan' in a or 'close' in a or 'dusk' in a:
    s.frame_set(4860);cam=s.camera;uc=s.render.use_compositing;s.render.use_compositing=False;e=D.lights.new('p','SUN');e.energy=3;e.angle=.1;lo=D.objects.new('p',e);s.collection.objects.link(lo);lo.matrix_world=(F.matrix_world.to_quaternion()@Vector((.45,.75,.8)).to_track_quat('Z','Y')).to_matrix().to_4x4();rs=s.render.resolution_x,s.render.resolution_y
    def view(n,loc,look,scale=None,res=(1500,840)):
        cd=D.cameras.new(n);cd.clip_end=5000;co=D.objects.new(n,cd);s.collection.objects.link(co);L,K=Vector(loc),Vector(look);q=(L-K).to_track_quat('Z','Y') if scale is None else Matrix.Identity(3).to_quaternion();cd.lens=30
        if scale:cd.type='ORTHO';cd.ortho_scale=scale/1.5
        co.matrix_world=Matrix.LocRotScale(root.matrix_world@L,F.matrix_world.to_quaternion()@q,None);s.camera=co;s.render.resolution_x,s.render.resolution_y=res;s.render.filepath=str(out/f'overnight_{tag}_{n}.jpg');bpy.ops.render.render(write_still=True)
    if 'plan' in a:view('plan',(270,-230,900),(270,-230,0),700,(1500,1500))
    if 'close' in a:view('close_shells',(400,-80,150),(250,40,52));view('close_court',(560,-160,190),(330,-90,20));view('close_wall',(150,330,120),(60,100,35));view('close_axis',(90,-60,130),(0,30,45))
    if 'dusk' in a:lo.hide_render=True;s.render.use_compositing=uc;view('dusk_court',(600,-230,210),(300,-110,10));view('dusk_roof',(330,-110,150),(150,40,52))
    s.camera=cam;lo.hide_render=True;s.render.use_compositing=uc;s.render.resolution_x,s.render.resolution_y=rs
for f in fr:
    t=time.time();s.frame_set(f);s.render.filepath=str(out/f'overnight_{tag}_{f}.jpg');bpy.ops.render.render(write_still=True);print('ROOF frame',f,round(time.time()-t,1),'s',flush=True)
