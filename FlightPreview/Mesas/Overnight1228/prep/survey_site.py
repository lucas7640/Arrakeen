# One pass for a building site: finds its place, lists what stands there, plan picture with heights, flight camera path, and a small test scene. The city file is only read.
# blender -b --factory-startup FOCUS.blend --python-exit-code 1 --python survey_site.py -- OUTDIR NAME ANCHOR_REGEX HALF_M FRAME [f0 f1 step] [turn=DEG] [at=X,Y in palace metres; then the frame is the palace frame moved there] [slide=X,Y in metres of the World slide]
# Site frame: metres, origin at the middle of the anchor objects on the ground, axes of the city (turned by DEG), child of "1.6.12 | World slide".
import bpy as _blender
if not _blender.app.background:
    raise RuntimeError('Run in a fresh background Blender session')

import bpy,sys,json,re,math,time
from pathlib import Path
import numpy as np
from mathutils import Vector,Matrix
a=sys.argv[sys.argv.index('--')+1:];turn=next((float(x[5:]) for x in a if x.startswith('turn=')),0.);at=next((x[3:] for x in a if x.startswith('at=')),None);sl=next((x[6:] for x in a if x.startswith('slide=')),None);a=[x for x in a if not x.startswith(('turn=','at=','slide='))]
out,name,rx,half,fr=Path(a[0]),a[1],re.compile(a[2]),float(a[3]),int(a[4]);out.mkdir(parents=True,exist_ok=True);s=bpy.context.scene;D=bpy.data;s.frame_set(fr);t0=time.time()
ship=set(json.loads((Path(__file__).parents[2]/'Focus1613'/'data'/'ship.json').read_text()));W=D.objects['1.6.12 | World slide'];WI=W.matrix_world.inverted()
A=[WI@o.matrix_world@Vector(c) for o in D.objects if o.type=='MESH' and rx.search(o.name) and len(o.data.vertices) and not o.hide_render for c in o.bound_box];assert A,'anchor not found'
c=Vector(((min(p.x for p in A)+max(p.x for p in A))/2,(min(p.y for p in A)+max(p.y for p in A))/2,0))
c=Vector((*(float(v)/1.5 for v in sl.split(',')),0)) if sl else c
F=D.objects.new(f'{name} | frame',None);s.collection.objects.link(F);F.parent=W;F.location=c;F.rotation_euler.z=math.radians(turn);F.scale=(1/1.5,)*3;bpy.context.view_layer.update()
if at:F.matrix_world=D.objects['Palace landing decks | frame'].matrix_world@Matrix.Translation((*map(float,at.split(',')),0));bpy.context.view_layer.update();print('SITE local',[round(v,4) for v in F.location],[round(math.degrees(v),4) for v in F.rotation_euler],[round(v,5) for v in F.scale])
print('SITE frame at',[round(v,3) for v in c],'turn',turn,'slide',[round(v,2) for v in W.matrix_world.translation])
def fence():return F.matrix_world.inverted()
I=fence();dg=bpy.context.evaluated_depsgraph_get();keep=set();L=[]
for i in dg.object_instances:
    o=i.object
    if o.type!='MESH' or not len(o.data.vertices):continue
    top=(i.parent if i.is_instance and i.parent else o).original;T=I@i.matrix_world;P=[T@Vector(k) for k in o.bound_box];p=[min(q[k] for q in P) for k in range(3)];q=[max(q[k] for q in P) for k in range(3)]
    R=max(2.2*half,900)
    if q[0]<-R or p[0]>R or q[1]<-R or p[1]>R:continue
    keep.add(top.name)
    if q[0]>-half and p[0]<half and q[1]>-half and p[1]<half and (q[0]-p[0])<4*half:L.append(dict(n=o.name,top=top.name,a=[round(v,1) for v in p],b=[round(v,1) for v in q],v=len(o.data.vertices),c=[round(v,1) for v in T.translation],m=[x.name for x in o.data.materials if x][:3]))
json.dump(L,open(out/'near.json','w',encoding='utf8'),ensure_ascii=False)
if len(a)>7:
    cam={}
    for f in range(int(a[5]),int(a[6])+1,int(a[7])):
        s.frame_set(f);J=fence();m=s.camera.matrix_world;cam[f]=dict(loc=[round(v) for v in J@m.translation],look=[round(v,2) for v in (J.to_3x3()@-m.col[2].xyz).normalized()])
    json.dump(cam,open(out/'cams.json','w'));s.frame_set(fr)
# plan
cp=bpy.context.preferences.addons['cycles'].preferences;cp.compute_device_type='OPTIX';cp.refresh_devices()
for d in cp.devices:d.use=d.type=='OPTIX'
keepset=dict(cam=s.camera,x=s.render.resolution_x,y=s.render.resolution_y,p=s.render.resolution_percentage,comp=s.render.use_compositing,mb=s.render.use_motion_blur,sm=s.cycles.samples)
cd=D.cameras.new('plan');cd.type='ORTHO';cd.ortho_scale=2*half/1.5;cd.clip_end=5000;co=D.objects.new('plan',cd);s.collection.objects.link(co);co.matrix_world=F.matrix_world.to_quaternion().to_matrix().to_4x4();co.location=F.matrix_world@Vector((0,0,900))
e=D.lights.new('plan','SUN');e.energy=3;e.angle=.1;lo=D.objects.new('plan light',e);s.collection.objects.link(lo);lo.matrix_world=(Vector((-.45,-.75,1)).to_track_quat('Z','Y')).to_matrix().to_4x4();hid=[o for o in D.objects if o.name.startswith('163 | Susp') and not o.hide_render]
for o in hid:o.hide_render=True
s.camera=co;s.cycles.device='GPU';s.cycles.samples=24;s.cycles.use_denoising=True;s.render.use_motion_blur=False;s.render.use_compositing=False;s.render.resolution_x=s.render.resolution_y=1600;s.render.resolution_percentage=100;vl=bpy.context.view_layer;z0=vl.use_pass_z;vl.use_pass_z=True
i=s.render.image_settings;i.media_type='MULTI_LAYER_IMAGE';i.file_format='OPEN_EXR_MULTILAYER';i.color_depth='32';s.render.filepath=str(out/'plan.exr');bpy.ops.render.render(write_still=True);i.media_type='IMAGE';i.file_format='JPEG';i.quality=88;D.images['Render Result'].save_render(str(out/'overnight_plan.jpg'))
import OpenImageIO as oi
X=None;f=str(out/'plan.exr');b=oi.ImageBuf(f)
for k in range(b.nsubimages):
    q=oi.ImageBuf(f,k,0);px=q.get_pixels(oi.FLOAT)
    for n,ch in enumerate(q.spec().channelnames):
        if ch.split('.')[-1] in('Z','V') and 'epth' in ch:X=px[:,:,n]
H=900-X*1.5;np.save(out/'height.npy',H.astype('f4'));v=np.sqrt(np.clip(H,0,70)/70);im=np.repeat((v*235+20*(H>.05)).clip(0,255).astype('u1')[...,None],3,2);st=800/half
for m in range(-int(half//100)*100,int(half)+1,100):
    p=min(1599,int(800+m*st));im[:,p]=np.maximum(im[:,p],[60,60,150] if m else [170,60,60]);im[p]=np.maximum(im[p],[60,60,150] if m else [170,60,60])
o=oi.ImageBuf(oi.ImageSpec(1600,1600,3,oi.UINT8));o.set_pixels(oi.ROI(),im);o.write(str(out/'overnight_height.jpg'))
# test scene
for o in hid:o.hide_render=False
s.camera=keepset['cam'];D.objects.remove(co);D.objects.remove(lo);s.render.use_compositing=keepset['comp'];s.render.use_motion_blur=keepset['mb'];vl.use_pass_z=z0;s.cycles.samples=keepset['sm']
def up(o):
    while o:keep.add(o.name);o=o.parent
for o in list(D.objects):
    if o.name in keep or o==s.camera or o.type=='LIGHT' or o==F or o.name in ship or o.name.startswith('Focus |'):up(o)
for o in list(D.objects):
    if o.name in keep:
        for m in o.modifiers:
            for k in('object','target','offset_object','start_cap','end_cap','texture_coords_object'):
                q=getattr(m,k,None)
                if isinstance(q,bpy.types.Object):up(q)
        for m in o.constraints:
            q=getattr(m,'target',None)
            if q:up(q)
        if o.instance_type=='COLLECTION' and o.instance_collection:
            for q in o.instance_collection.all_objects:up(q)
src=set()
for g in D.node_groups:
    for n in g.nodes:
        for k in n.inputs:
            v=getattr(k,'default_value',None)
            if isinstance(v,bpy.types.Object):src.add(v.name)
            if isinstance(v,bpy.types.Collection):src|={q.name for q in v.all_objects}
far=[o for o in D.objects if o.name not in keep and o.name not in src and o.type in('MESH','CURVES') and not(o.type=='CURVES' and o.name in ship)];n0=len(D.objects);D.batch_remove(far);D.orphans_purge(do_recursive=True)
b=out/f'site_{out.name}.blend';assert not b.exists(),'file exists';bpy.ops.wm.save_as_mainfile(filepath=str(b),compress=False,copy=True);print('SITE objects',n0,'->',len(D.objects),'listed',len(L),round(b.stat().st_size/1e6),'MB',round(time.time()-t0),'s')
