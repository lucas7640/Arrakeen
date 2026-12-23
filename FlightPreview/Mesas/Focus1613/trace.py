# Step 1 of the survey: where the camera and every object are along the whole flight. Renders nothing, saves nothing to the .blend.
# blender -b --factory-startup FILE -P trace.py -- OUTDIR first step part parts       (part 0 also writes the list of drawn items)
import bpy,sys,json,time,collections,numpy as np
from pathlib import Path
a=sys.argv[sys.argv.index('--')+1:];out=Path(a[0]);first,step,part,parts=map(int,a[1:5]);s=bpy.context.scene;T0=time.time()
F=list(range(first,s.frame_end+1,step));F=F[part*len(F)//parts:(part+1)*len(F)//parts]
# collections that reach the render (view layer not excluded, not hide_render on the way down)
live=set()
def walk(l,ok):
    ok=ok and not l.exclude and not l.collection.hide_render
    if ok:live.update(o.name for o in l.collection.objects)
    for c in l.children:walk(c,ok)
walk(bpy.context.view_layer.layer_collection,True)
slide=bpy.data.objects.get('1.6.12 | World slide')
def slide_at():return np.array(slide.matrix_world.translation) if slide else np.zeros(3)
OBJ={o.name:o for o in bpy.data.objects}
for o in OBJ.values():                                       # hair grooming is not needed to know where things are
    if o.type=='CURVES':
        for m in o.modifiers:m.show_viewport=False
def snap(names):
    dg=bpy.context.evaluated_depsgraph_get();P=slide_at();M=np.empty((len(names),12),'f4');H=np.empty(len(names),bool)
    for i,n in enumerate(names):
        o=OBJ[n].evaluated_get(dg);m=np.array(o.matrix_world,dtype='d')[:3];m[:,3]-=P;M[i]=m.ravel();H[i]=o.hide_render
    return M,H
if part==0:
    s.frame_set(F[0]);dg=bpy.context.evaluated_depsgraph_get();P=slide_at();mesh={};ML=[];WHY=collections.Counter();rows=[];LM=[]
    for k in dg.object_instances:
        o=k.object
        if not k.show_self or o.type not in('MESH','CURVES','CURVE','FONT','POINTCLOUD','VOLUME','LIGHT'):continue
        top=k.parent or o
        if top.name not in live:WHY['parent not in render: '+top.name.split('.')[0][:40]]+=1;continue
        key=(o.name,);j=mesh.get(key)
        if j is None:
            j=mesh[key]=len(ML);bb=[list(v) for v in o.bound_box] if o.type!='LIGHT' else [[0,0,0]]*8;d=o.data
            ML.append(dict(object=o.name,data=d.name if d else '',type=o.type,bb=bb,tris=(len(d.loops)-2*len(d.polygons)) if o.type=='MESH' else (len(d.points) if hasattr(d,'points') else 0),mats=[x.material.name for x in o.material_slots if x.material],cam=o.visible_camera,shadow=o.visible_shadow))
        m=np.array(k.matrix_world,dtype='d')[:3].copy();m[:,3]-=P;rows.append((top.name,j,int(k.is_instance)+2*int(o.hide_render)));LM.append(m.ravel().astype('f4'))
    json.dump(dict(meshes=ML,tops=[r[0] for r in rows],mesh=[r[1] for r in rows],inst=[r[2] for r in rows]),open(out/'items.json','w'));np.save(out/'items.npy',np.array(LM,'f4'));print('TRACE skipped',WHY.most_common(12));print('TRACE items',len(rows),'meshes',len(ML),round(time.time()-T0,1),'s',flush=True)
names=sorted(n for n in live if OBJ[n].type!='EMPTY' or OBJ[n].instance_type!='NONE')
C=[];MM=[];HH=[]
for n,f in enumerate(F):
    if n%40==0:print('TRACE at',f,round(time.time()-T0,1),'s',flush=True)
    s.frame_set(f);c=s.camera;m=np.array(c.matrix_world,dtype='d')[:3].copy();m[:,3]-=slide_at();d=c.data
    C.append([f,*m.ravel(),d.lens,d.sensor_width,d.shift_x,d.shift_y]);M,H=snap(names);MM.append(M);HH.append(H)
np.savez(out/f'trace_{part}.npz',cam=np.array(C),mats=np.array(MM),hide=np.array(HH),names=np.array(names),step=step);print('TRACE part',part,'frames',len(F),'objects',len(names),round(time.time()-T0,1),'s',flush=True)
