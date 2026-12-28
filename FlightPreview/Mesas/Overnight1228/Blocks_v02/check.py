# every new piece inside the outline of its block; pieces that touch neither the old lid nor another held piece; run on the drop-in file: blender -b --factory-startup FILE.blend --python check.py
import bpy,json,numpy as np
from pathlib import Path
from collections import Counter,defaultdict
from mathutils.bvhtree import BVHTree
B={int(r['n'].split('|')[1].split('•')[0]):r for r in json.load(open(Path(__file__).resolve().parents[1]/'prep'/'blocks.json'))};O=[o for o in bpy.data.objects if o.name.startswith('Block roof | ')];out=[];hang=[];np_=0;top=0;low=[]
for n,o in enumerate(sorted(O,key=lambda o:o.name)):
    num=int(o.name.split('|')[1].split('.')[0]);r=B[num];P=np.array(r['roof'])[:,:2];a=np.sum(P[:,0]*np.roll(P[:,1],-1)-np.roll(P[:,0],-1)*P[:,1]);P=P if a>0 else P[::-1];v=np.empty(len(o.data.vertices)*3,'f');o.data.vertices.foreach_get('co',v);v=(v.reshape(-1,3)+np.array(o.location))*1.5;e=np.roll(P,-1,0)-P;l=np.linalg.norm(e,axis=1);d=np.min(np.stack([(e[i,0]*(v[:,1]-P[i,1])-e[i,1]*(v[:,0]-P[i,0]))/l[i] for i in range(len(P))]),axis=0);out.append((round(float(d.min()),2),num));v[:,2]-=r['top'];top=max(top,v[:,2].max())
    p=list(range(len(v)))
    def rt(i):
        while p[i]!=i:p[i]=p[p[i]];i=p[i]
        return i
    for g in o.data.polygons:
        q=[rt(i) for i in g.vertices]
        for x in q[1:]:p[rt(x)]=rt(q[0])
    G=defaultdict(list);[G[rt(g.vertices[0])].append(tuple(g.vertices)) for g in o.data.polygons];np_+=len(G);K=list(G.values());bb=[];
    for g in K:i=np.unique(np.concatenate([np.array(x) for x in g]));bb.append((v[i].min(0),v[i].max(0)))
    lo=np.array([x[0] for x in bb]);hi=np.array([x[1] for x in bb]);held=lo[:,2]<=.001;low.append(lo[:,2].min())
    if n%6==0:          # real contact on every sixth block
        T=[None]*len(K);todo=[i for i in range(len(K)) if held[i]];tree=lambda i:T[i] or T.__setitem__(i,BVHTree.FromPolygons(v.tolist(),K[i])) or T[i]
        while todo:
            i=todo.pop();c=np.where(~held&(lo<=hi[i]+.02).all(1)&(hi>=lo[i]-.02).all(1))[0]
            for j in c:
                if tree(i).overlap(tree(j)):held[j]=True;todo.append(j)
        hang+=[(num,lo[i].round(1).tolist(),hi[i].round(1).tolist(),len(K[i])) for i in np.where(~held)[0]]
print('CHK blocks',len(O),'pieces',np_,'least distance from the old edge (m, minus = over the edge)',sorted(out)[:5],'highest point over the old roof',round(float(top),1),'lowest piece starts',round(min(low),2));print('CHK pieces that hang (every 6th block)',len(hang),hang[:12])
