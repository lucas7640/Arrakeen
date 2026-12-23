# Every character in the city: root, animation, and when and how large it is in the film camera. Renders nothing.
from pathlib import Path
exec((Path(__file__).resolve().parent/'lib.py').read_text('utf8'))
def act(o):
    a=o.animation_data
    return (a.action.name if a and a.action else '-')+(' drv%d'%len(a.drivers) if a and a.drivers else '')
G={}
P=[c for c in D.collections if c.name.split('.')[0] in('Alia','Duncan','Paul','Hayt','Desert walker','Fremen elder','Fremen scout','Fremen woman') or c.name.startswith(('167 | Alia','167 | Hayt','167 | Paul','Vesper |'))]
for r in ('Arrakeen people v01','Habitation | Street cast','Homecoming 156 | New cast and fleet','Water keeper and Fremen v01'):
    c=D.collections.get(r)
    if c:
        print('WHO TREE',r,'->',[(k.name,len(k.all_objects)) for k in c.children]);P+=[k for k in c.children_recursive if k not in P and len(k.objects)]
s.frame_set(6000);bpy.context.view_layer.update();linked=set(s.collection.children_recursive)
for c in P:
    ob=[o for o in c.all_objects if o.type in('MESH','CURVES')]
    if not ob:continue
    roots={}
    for o in ob:
        q=o
        while q.parent:q=q.parent
        roots[q.name]=roots.get(q.name,0)+1
    W=np.array([list(o.matrix_world@Vector(b)) for o in ob for b in o.bound_box]);lo,hi=W.min(0),W.max(0);root=D.objects[max(roots,key=roots.get)]
    print('WHO',c.name,'| linked',c in linked,'objs',len(ob),'hid',sum(o.hide_render for o in ob),'roots',list(roots.items())[:3],'act',act(root),'parentsact',[(o.name,act(o)) for o in c.all_objects if o.type=='EMPTY'][:3],'city',np.round(city((lo+hi)/2),1).tolist(),'height m %.2f'%((hi[2]-lo[2])*U),'moving parts',[(o.name,act(o)) for o in ob if act(o)!='-'][:4])
    if c in linked:G[c.name]=(root,root.matrix_world.inverted()@Vector((lo+hi)/2),float(hi[2]-lo[2]))
for o in s.objects:
    if o.instance_type=='COLLECTION' and o.instance_collection:G['DUPLI '+o.name]=(o,Vector((0,0,.6)),1.2);print('WHO DUPLI',o.name,o.instance_collection.name,np.round(city(o.matrix_world.translation),1).tolist(),act(o),'hid',o.hide_render)
keep=set()
def up(o):
    while o and o.name not in keep:
        keep.add(o.name);[up(c.target) for c in o.constraints if getattr(c,'target',None)];o=o.parent
up(s.camera);[up(g[0]) for g in G.values()]
for o in s.objects:
    if o.name not in keep:o.hide_viewport=True
R={k:[] for k in G}
for f in range(1,6673,4):
    s.frame_set(f);c=s.camera;I=c.matrix_world.normalized().inverted();fl=c.data.lens;w=c.data.sensor_width
    for k,(r,p,h) in G.items():
        q=I@(r.matrix_world@p);z=-q.z;R[k].append((f,1920*fl/w*h/max(z,.01) if z>0 and abs(fl/w*q.x/max(z,1e-6)-c.data.shift_x)<.56 and abs(fl/w*q.y/max(z,1e-6)-c.data.shift_y)<.36 else 0,q.length*U))
for k,v in R.items():
    v=np.array(v);on=v[:,1]>2;e=np.flatnonzero(np.diff(np.r_[0,on.astype(int),0]));print('SIZE',k,'tallest %.0f px at %d'%(v[:,1].max(),v[v[:,1].argmax(),0]),'over 2 px:',[(int(v[a,0]),int(v[b-1,0]),round(float(v[a:b,1].max()))) for a,b in zip(e[::2],e[1::2])][:9])
print('WHO done',round(time.time()-T0,1))