# Checks a factory file: loose parts, contact with kept parts, moving vehicles, flight clearance. Saves nothing.
import bpy,numpy as np,time
from pathlib import Path
from mathutils.bvhtree import BVHTree
P=Path(__file__).resolve().parent;D=bpy.data;U=1.5;O=np.array([7.5,8124.72,0]);T=time.time();s=bpy.context.scene;s.frame_set(735);bpy.context.view_layer.update()
new=list(D.collections['Spice factory v01 | new parts'].all_objects);old=[o for c in('Existing factory | from 1.6.16b','Terrain and roads') for o in D.collections[c].objects if o.type=='MESH' and o.dimensions.z<1500]
def W(o):
    a=np.empty(len(o.data.vertices)*3,'f');o.data.vertices.foreach_get('co',a);M=np.array(o.matrix_world);return (a.reshape(-1,3)@M[:3,:3].T+M[:3,3])*U-O
def loose(me):
    n=len(me.vertices);g=np.arange(n);e=np.empty(len(me.edges)*2,'i');me.edges.foreach_get('vertices',e);e=e.reshape(-1,2)
    while True:
        m=np.minimum(g[e[:,0]],g[e[:,1]]);h=g.copy();np.minimum.at(h,e[:,0],m);np.minimum.at(h,e[:,1],m);h=h[h]
        if(h==g).all():return np.unique(g,return_inverse=True)[1]
        g=h
def bvh(o,w):return BVHTree.FromPolygons(w.tolist(),[p.vertices[:] for p in o.data.polygons])
# 1. every separate piece of a module must touch the rest of it, or the ground / a kept part
OW=[(o,W(o)) for o in old];lo=np.array([3200,-15750]);hi=np.array([6300,-13650]);OT=[]
for o,w in OW:
    if not len(w):continue
    if (w.max(0)[:2]<lo).any() or (w.min(0)[:2]>hi).any():continue
    OT.append((o,w,bvh(o,w)))
seen=set();loosecount=0
for o in new:
    if o.data.name in seen:continue
    seen.add(o.data.name);w=W(o);g=loose(o.data);n=g.max()+1;tr=bvh(o,w);pv=[g[p.vertices[0]] for p in o.data.polygons];link=np.arange(n)
    def root(i):
        while link[i]!=i:i=link[i]
        return i
    for a,b in tr.overlap(tr):
        if pv[a]!=pv[b]:
            i,j=root(pv[a]),root(pv[b])
            if i!=j:link[j]=i
    L=np.full((n,3),1e9);H=-L;np.minimum.at(L,g,w);np.maximum.at(H,g,w)
    grp={}
    for i in range(n):grp.setdefault(root(i),[]).append(i)
    hit=set()
    for q,z,t in OT:
        for a,b in tr.overlap(t):hit.add(root(pv[a]))
    for r,m in grp.items():
        if r in hit or len(m)==max(len(x) for x in grp.values()):continue
        a=L[m].min(0);b=H[m].max(0);inside=any((L[k]<=a+.01).all() and (H[k]>=b-.01).all() for k in range(n) if root(k)!=r)
        loosecount+=1
        if loosecount<40:print('LOOSE',o.name,'pieces',len(m),'centre',((a+b)/2-W(o).mean(0)*0-np.array(o.matrix_world.translation)*U+O).round(1).tolist(),'size',(b-a).round(1).tolist(),'enclosed' if inside else '')
print('LOOSE total',loosecount,'t',round(time.time()-T,1))
# 2. new against kept parts
for o in new:
    w=W(o);t=bvh(o,w)
    for q,z,k in OT:
        if (z.max(0)<w.min(0)).any() or (z.min(0)>w.max(0)).any():continue
        h=t.overlap(k)
        if h:
            v=np.array([w[i] for a,b in h[:4000] for i in o.data.polygons[a].vertices]);print('MEETS',o.name,'|',q.name[-52:],len(h),v.min(0).round(0).tolist(),v.max(0).round(0).tolist())
print('t',round(time.time()-T,1))
# 3. moving things, boxes grown by 0.3 m, and the ship
m=np.load(P/'movers.npz');B=m['B'];N=m['N'];bad={}
for o in new:
    w=W(o);t=bvh(o,w);a=w.min(0);b=w.max(0);k=np.where(((B[:,0]-.3<b)&(B[:,1]+.3>a)).all(1))[0]
    for i in k:
        l,h=B[i,0]-.3,B[i,1]+.3;l[2]+=.35
        c=[(x,y,z) for x in(l[0],h[0]) for y in(l[1],h[1]) for z in(l[2],h[2])]
        if t.overlap(BVHTree.FromPolygons(c,[(0,1,3,2),(4,5,7,6),(0,1,5,4),(2,3,7,6),(0,2,6,4),(1,3,7,5)])):bad.setdefault((o.name,str(N[i])),[]).append(int(m['F'][i]))
for k,v in bad.items():print('MOVER HIT',k,len(v),sorted(set(v))[:6])
print('MOVER pairs',len(bad))
best=(1e9,)
trees=[(o,bvh(o,W(o))) for o in new]
for f in range(640,801,4):
    s.frame_set(f);c=np.array(s.camera.matrix_world.translation)*U-O
    for o,t in trees:
        d=t.find_nearest(c.tolist())[3]
        if d<best[0]:best=(round(d,1),f,o.name)
print('CLOSEST to the ship camera',best,'t',round(time.time()-T,1))
g=set()
for (a,c),n in zip(B,N):
    if 'Works' in str(n) and a[2]<60:
        for x in range(int(a[0]//20),int(c[0]//20)+1):
            for y in range(int(a[1]//20),int(c[1]//20)+1):g.add((x,y))
print('GRID 20 m, columns from x 4400')
for y in range(-14100//20,-14720//20,-1):print(y*20,''.join('#' if (x,y) in g else '.' for x in range(4400//20,5040//20)))
