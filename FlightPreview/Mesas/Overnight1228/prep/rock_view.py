# what the camera sees of the big ground and rock meshes: share of the picture, distance, and which part of each rock (slide metres) is seen from how near
import bpy,sys,json,numpy as np,collections
from pathlib import Path
from mathutils.bvhtree import BVHTree
from mathutils import Vector
S=bpy.context.scene;U=1.5;sl=bpy.data.objects['1.6.12 | World slide'];V=[];F=[];own=[];names=[];n0=0
for o in S.objects:
    if o.type!='MESH' or o.hide_render or o.parent is not sl or len(o.data.polygons)<2 or len(o.data.polygons)>1200000:continue
    me=o.data;mt=' '.join(m.name for m in me.materials if m)
    if not('Bedded sandstone' in mt or 'Dune sand' in mt or max(o.dimensions)*U>6000):continue
    v=np.empty(len(me.vertices)*3,'f');me.vertices.foreach_get('co',v);M=np.array(o.matrix_local);v=v.reshape(-1,3)@M[:3,:3].T+M[:3,3];names.append(o.name);V.append(v*U);F+=[tuple(i+n0 for i in p.vertices) for p in me.polygons];own+=[len(names)-1]*len(me.polygons);n0+=len(v)
V=np.concatenate(V);T=BVHTree.FromPolygons(V.tolist(),F);print('RV objects',len(names),'faces',len(F));near=collections.defaultdict(lambda:(9e9,0));pts=collections.defaultdict(list);cam=[]
for f in range(456,1177,24):
    S.frame_set(f);c=S.camera;M=np.array(sl.matrix_world.inverted()@c.matrix_world);R=M[:3,:3]/np.linalg.norm(M[:3,0]);P=M[:3,3]*U;t=c.data.sensor_width/2/c.data.lens;cnt=collections.Counter();cam.append((f,P.round(1).tolist()))
    for x in np.linspace(-.98,.98,64):
        for y in np.linspace(-.98,.98,36):
            d=R@np.array([x*t,y*t*9/16,-1.]);d/=np.linalg.norm(d);h=T.ray_cast(Vector(P),Vector(d),40000)
            if h[0] is None:continue
            k=names[own[h[2]]];cnt[k]+=1
            if h[3]<near[k][0]:near[k]=(h[3],f)
            if h[3]<2500 and('Wadi' in k or 'Saffron' in k or 'massif' in k.lower()):pts[k].append((*[round(q,1) for q in h[0]],round(h[3]),f))
    print('RV',f,[(k,round(100*v/2304)) for k,v in cnt.most_common(5)])
for k,v in sorted(near.items(),key=lambda q:q[1][0])[:16]:print('RV near',round(v[0]),v[1],k)
for k,p in pts.items():p=np.array(p);print('RV part',k,len(p),'x',p[:,0].min(),p[:,0].max(),'y',p[:,1].min(),p[:,1].max(),'z',p[:,2].min(),p[:,2].max(),'within 600 m',int((p[:,3]<600).sum()))
json.dump(dict(pts=pts,cam=cam),open(Path(__file__).with_name('rock_view.json'),'w'))
