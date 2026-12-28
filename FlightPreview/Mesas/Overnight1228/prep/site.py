# Makes a small test scene from the fast render copy: only what stands within reach of a building site. The city file is only read; the result is a NEW file for testing, never for the city.
# blender -b --factory-startup FOCUS.blend --python-exit-code 1 --python site.py -- OUT.blend OUT.json x0 x1 y0 y1 frame   (metres, palace frame)
import bpy as _blender
if not _blender.app.background:
    raise RuntimeError('Run in a fresh background Blender session')

import bpy,sys,json,time
from pathlib import Path
from mathutils import Vector
a=sys.argv[sys.argv.index('--')+1:];out=Path(a[0]);assert not out.exists(),'file exists';x0,x1,y0,y1=map(float,a[2:6]);s=bpy.context.scene;s.frame_set(int(a[6]));t0=time.time()
F=bpy.data.objects['Palace landing decks | frame'];I=F.matrix_world.inverted();dg=bpy.context.evaluated_depsgraph_get();ship=set(json.loads((Path(__file__).parents[2]/'Focus1613'/'data'/'ship.json').read_text()))
keep=set();L=[]
for i in dg.object_instances:
    o=i.object
    if o.type!='MESH' or not len(o.data.vertices):continue
    top=(i.parent if i.is_instance and i.parent else o).original
    T=I@i.matrix_world;P=[T@Vector(c) for c in o.bound_box];p=[min(q[k] for q in P) for k in range(3)];q=[max(q[k] for q in P) for k in range(3)]
    if q[0]<x0 or p[0]>x1 or q[1]<y0 or p[1]>y1:continue
    keep.add(top.name)
    if i.is_instance or q[0]-p[0]<1500:L.append(dict(n=o.name,top=top.name,a=[round(v,1) for v in p],b=[round(v,1) for v in q],v=len(o.data.vertices),c=[round(v,1) for v in T.translation],m=[x.name for x in o.data.materials if x][:3]))
json.dump(L,open(a[1],'w',encoding='utf8'),ensure_ascii=False)
def up(o):
    while o: keep.add(o.name);o=o.parent
for o in list(bpy.data.objects):
    if o.name in keep or o.type in('LIGHT','CAMERA','EMPTY') and (o==s.camera or o.type=='LIGHT' or o==F) or o.name in ship or o.name.startswith('Focus |'):up(o)
for o in list(bpy.data.objects):          # rigs and helpers that kept things point to
    if o.name in keep:
        for m in o.modifiers:
            for k in ('object','target','offset_object','start_cap','end_cap','texture_coords_object'):
                q=getattr(m,k,None)
                if isinstance(q,bpy.types.Object):up(q)
        for c in o.constraints:
            q=getattr(c,'target',None)
            if q:up(q)
        if o.instance_type=='COLLECTION' and o.instance_collection:
            for q in o.instance_collection.all_objects:up(q)
far=[o for o in bpy.data.objects if o.name not in keep and o.type=='MESH' and not o.users_collection==() ]
src=set()
for g in bpy.data.node_groups:
    for n in g.nodes:
        for k in n.inputs:
            v=getattr(k,'default_value',None)
            if isinstance(v,bpy.types.Object):src.add(v.name)
            if isinstance(v,bpy.types.Collection):src|={q.name for q in v.all_objects}
far=[o for o in far if o.name not in src];n0=len(bpy.data.objects);bpy.data.batch_remove(far)
bpy.data.orphans_purge(do_recursive=True);bpy.ops.wm.save_as_mainfile(filepath=str(out),compress=False,copy=True)
print('SITE objects',n0,'->',len(bpy.data.objects),'instances listed',len(L),round(out.stat().st_size/1e6),'MB',round(time.time()-t0),'s')
