# Checks a port file. Saves nothing.   blender -b FILE --python checks.py -- parts|traffic
import bpy,sys,numpy as np,time
from pathlib import Path
from mathutils.bvhtree import BVHTree
MODE=sys.argv[sys.argv.index('--')+1];P=Path(__file__).resolve().parent;D=bpy.data;U=1.5;O=np.array([7.5,8124.72,0]);T=time.time();s=bpy.context.scene
new=list(next(c for c in D.collections if c.name in('Spaceport v01 | new parts','Spaceport | new parts')).all_objects)
def W(o):
    a=np.empty(len(o.data.vertices)*3,'f');o.data.vertices.foreach_get('co',a);M=np.array(o.matrix_world);return (a.reshape(-1,3)@M[:3,:3].T+M[:3,3])*U-O
def loose(me):
    n=len(me.vertices);g=np.arange(n);e=np.empty(len(me.edges)*2,'i');me.edges.foreach_get('vertices',e);e=e.reshape(-1,2)
    while True:
        m=np.minimum(g[e[:,0]],g[e[:,1]]);h=g.copy();np.minimum.at(h,e[:,0],m);np.minimum.at(h,e[:,1],m);h=h[h]
        if(h==g).all():return np.unique(g,return_inverse=True)[1]
        g=h
def bvh(o,w):return BVHTree.FromPolygons(w.tolist(),[p.vertices[:] for p in o.data.polygons])
def kind(o):return o.name.rstrip('0123456789 ')
bad=sum(not np.isfinite(W(o)).all() for o in new);print('BAD numbers',bad)
if MODE=='parts':
    lo=np.array([3700,-5800]);hi=np.array([6700,-3100]);OT=[]
    for c in('Existing port | from 1.6.16b','Surroundings'):
        for o in D.collections[c].objects:
            if o.type!='MESH' or o.dimensions.z>1500 or o['old collection'].startswith(('202','43')):continue
            w=W(o)
            if len(w) and not((w.max(0)[:2]<lo).any() or (w.min(0)[:2]>hi).any()):OT.append((o,w,bvh(o,w)))
    print('kept parts compared',len(OT),'t',round(time.time()-T,1));seen=set();total=0
    for o in new:
        w=W(o);tr=bvh(o,w);hits=[];boxes=(w.min(0)-.01,w.max(0)+.01)
        for q,z,t in OT:
            if (z.max(0)<boxes[0]).any() or (z.min(0)>boxes[1]).any():continue
            h=tr.overlap(t)
            if h:hits.append((q,h))
        if not hits:print('NOT STANDING on anything',o.name)
        key=(kind(o),o.data.name)
        for q,h in hits:
            v=np.array([w[i] for a,b in h[:3000] for i in o.data.polygons[a].vertices])
            if v[:,2].max()-w[:,2].min()>3.2 and 'Container' not in o.name:print('MEETS',o.name,'|',q.name[-54:],len(h),v.min(0).round(0).tolist(),v.max(0).round(0).tolist())
        if key in seen:continue
        seen.add(key);g=loose(o.data);n=g.max()+1;pv=[g[p.vertices[0]] for p in o.data.polygons];link=list(range(n))
        def root(i):
            while link[i]!=i:i=link[i]
            return i
        for a,b in tr.overlap(tr):
            if pv[a]!=pv[b]:
                i,j=root(pv[a]),root(pv[b])
                if i!=j:link[j]=i
        L=np.full((n,3),1e9);H=-L;np.minimum.at(L,g,w);np.maximum.at(H,g,w);grp={};stand={root(pv[a]) for q,h in hits for a,b in h}
        for i in range(n):grp.setdefault(root(i),[]).append(i)
        for r,m in grp.items():
            if r in stand:continue
            total+=1;a=L[m].min(0);b=H[m].max(0)
            if total<40:print('LOOSE',o.name,'pieces',len(m),'local centre',((a+b)/2-np.array(o.matrix_world.translation)*U+O).round(1).tolist(),'size',(b-a).round(1).tolist())
    print('LOOSE total',total,'modules',len(seen),'t',round(time.time()-T,1))
    big=[o.name for o in new if kind(o)=='Container stack' and ((W(o).max(0)-W(o).min(0))>np.array([14,66,17.05])).any()];print('STACKS bigger than the old blocks',big)
    for i,o in enumerate(new):
        if kind(o) in('Freight hall','Reception hall','Customs depot','Atreides barracks'):w=W(o);print('SIZE',o.name,(w.max(0)-w.min(0)).round(1).tolist(),w.min(0).round(1).tolist())
else:
    B=[];N=[];F=[]
    for i in(0,1):m=np.load(P/f'movers_{i}.npz');B.append(m['B']);N.append(m['N']);F.append(m['F'])
    B=np.concatenate(B);N=np.concatenate(N);F=np.concatenate(F);bad={}
    print('moving boxes',len(B),'frames',len(set(F.tolist())))
    trees=[]
    for o in new:
        w=W(o);t=bvh(o,w);trees.append((o,t));a=w.min(0);b=w.max(0);k=np.where(((B[:,0]-.3<b)&(B[:,1]+.3>a)).all(1))[0]
        for i in k:
            l,h=B[i,0]-.3,B[i,1]+.3;l=l.copy();l[2]+=.35;c=[(x,y,z) for x in(l[0],h[0]) for y in(l[1],h[1]) for z in(l[2],h[2])]
            if t.overlap(BVHTree.FromPolygons(c,[(0,1,3,2),(4,5,7,6),(0,1,5,4),(2,3,7,6),(0,2,6,4),(1,3,7,5)])):bad.setdefault((kind(o),str(N[i])),[]).append((o.name,int(F[i])))
    for k,v in bad.items():print('MOVER HIT',k,len(v),v[:3])
    print('MOVER pairs',len(bad),'t',round(time.time()-T,1));best=(1e9,)
    for f in range(1500,1901,10):
        s.frame_set(f);c=np.array(s.camera.matrix_world.translation)*U-O
        for o,t in trees:
            d=t.find_nearest(c.tolist())[3]
            if d<best[0]:best=(round(d,1),f,o.name)
    print('CLOSEST to the ship camera',best)
print('t',round(time.time()-T,1))
