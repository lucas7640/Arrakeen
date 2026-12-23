# Do the film's landing, Hayt's walk, Paul's walk and the flight fit the new decks? Renders nothing.
from pathlib import Path
exec((Path(__file__).resolve().parent/'lib.py').read_text('utf8'))
from mathutils.bvhtree import BVHTree
fr=D.objects['Palace landing decks | frame'];bpy.context.view_layer.update();INV=fr.matrix_world.inverted();c=next(k for k in D.collections if k.name.startswith('Palace landing decks 2.0'))
T={}
for o in c.all_objects:
    if o.type=='MESH' and not o.hide_render:
        pass
AV=[];AF=[];AN=[];k0=0
for o in c.all_objects:
    if o.type=='MESH' and not o.hide_render:
        a=coords(o.data);W=np.array(INV@o.matrix_world);a=a@W[:3,:3].T+W[:3,3];AV.append(a);AF+=[tuple(i+k0 for i in p.vertices) for p in o.data.polygons];AN+=[o.name]*len(o.data.polygons);k0+=len(a)
ONE=BVHTree.FromPolygons(np.concatenate(AV).tolist(),AF);T={'all':ONE};print('TREE',round(time.time()-T0),flush=True)
def down(p):
    b=(-99,'')
    for n,t in T.items():
        h=t.ray_cast(Vector(p)+Vector((0,0,.6)),Vector((0,0,-1)),6)
        if h[0] and h[0].z>b[0]:b=(h[0].z,AN[h[2]])
    return b
def near(p,r):
    b=(r,'')
    for n,t in T.items():
        h=t.find_nearest(Vector(p),b[0])
        if h[0] and h[3]<b[0]:b=(h[3],AN[h[2]])
    return b
cam=s.camera
for o in D.objects:
    if len(o.modifiers) and not o.name.startswith('Ornithopter'):o.hide_viewport=True
air=D.objects['Passage | Airframe'];hy=D.objects['167 | Hayt'];ship=D.collections['Ornithopter 2.3'].all_objects;b0=(9,'')
RIG=[]
S=[o for o in D.objects if o.name.startswith('Ornithopter 2.3 |') and o.type=='MESH' and not o.hide_render]
LOC={o.name:coords(o.data)[::max(1,len(o.data.vertices)//12)] for o in S};print('S',len(S),round(time.time()-T0),flush=True)
for f in (5400,5500,5560,5600,5640,5680,5700,5713,5760):
    s.frame_set(f);p=INV@air.matrix_world.translation;P=[]
    for o in S:
        a=LOC[o.name];W=np.array(INV@o.matrix_world);a=a@W[:3,:3].T+W[:3,3];P+=[(tuple(q),o.name) for q in a]
    low=min(P,key=lambda q:q[0][2]);near_=min(((near(q,15),n) for q,n in P[::3]),key=lambda t:t[0][0]);print('SHIP',f,'eye',[round(v,2) for v in p],'lowest',round(low[0][2],2),low[1][18:],'at',[round(v,1) for v in low[0][:2]],'stone below',down((low[0][0],low[0][1],low[0][2]))[0].__round__(3),'closest stone',round(near_[0][0],2),near_[0][1],near_[1][18:],round(time.time()-T0),flush=True)
f0=5761
for f in list(range(5761,6673,38))+[6672]:
    s.frame_set(f);p=INV@hy.matrix_world.translation;g=down(p);q=INV@cam.matrix_world.translation;k=near(q,20);gc=down(Vector(q)-Vector((0,0,1.2)));print('WALK',f,'Hayt',[round(v,2) for v in p],'stone',round(g[0],3),'gap',round(p.z-g[0],3),g[1][-18:],'| camera',[round(v,2) for v in q],'above stone',round(q.z-gc[0],2),'closest',round(k[0],2),k[1],flush=True)
b=(400,'',0)
for f in range(1,5400,8):
    s.frame_set(f);q=INV@air.matrix_world.translation
    if (q-Vector((0,40,60))).length<330:
        k=near(q,b[0])
        if k[0]<b[0]:b=(k[0],k[1],f)
print('FLIGHT closest pass to the new decks',b,'done',round(time.time()-T0))