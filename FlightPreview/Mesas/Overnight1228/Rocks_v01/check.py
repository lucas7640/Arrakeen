# new rock walls against ships, houses and ground, in the full city copy (in memory only). blender -b --factory-startup CITY --python check.py -- WALLS.blend
import bpy,sys,numpy as np,collections,math
from mathutils.bvhtree import BVHTree
from mathutils import Vector
S=bpy.context.scene;D=bpy.data;U=1.5;f=sys.argv[sys.argv.index('--')+1];sl=D.objects['1.6.12 | World slide'];S.frame_set(636)
with D.libraries.load(f) as (a,b):b.collections=[c for c in a.collections if c.startswith('Rock walls')]
N=[o for o in b.collections[0].objects if o.type=='MESH'];OLD=[D.objects[o.name.split(' | ',1)[1].split('.')[0]] for o in N]
def tree(L,loc=False):
    V=[];F=[];n=0
    for o in L:v=np.empty(len(o.data.vertices)*3,'f');o.data.vertices.foreach_get('co',v);M=np.array(o.matrix_local) if o.parent is sl else None;v=v.reshape(-1,3);v=(v@M[:3,:3].T+M[:3,3] if M is not None else v+np.array(o.location))*U;V.append(v);F+=[tuple(i+n for i in p.vertices) for p in o.data.polygons];n+=len(v)
    V=np.concatenate(V);return BVHTree.FromPolygons(V.tolist(),F),V
Tn,Vn=tree(N);To,Vo=tree(OLD);dn=Vector((0,0,-1))
def top(T,x,y):h=T.ray_cast(Vector((x,y,900)),dn);return h[0].z if h[0] is not None else None
# 1 loose pieces: every separate piece (fallen block) must reach into the rock below it
tot=bad=0
for o in N:
    v=np.empty(len(o.data.vertices)*3,'f');o.data.vertices.foreach_get('co',v);v=(v.reshape(-1,3)+np.array(o.location))*U;p=list(range(len(v)))
    def rt(i):
        while p[i]!=i:p[i]=p[p[i]];i=p[i]
        return i
    for g in o.data.polygons:
        q=[rt(i) for i in g.vertices]
        for x in q[1:]:p[rt(x)]=rt(q[0])
    G=collections.defaultdict(list);[G[rt(i)].append(i) for i in range(len(v))];big=[i for k,i in G.items() if len(i)>200];small=[i for k,i in G.items() if 3<len(i)<=200];B=set().union(*map(set,big));Tb=BVHTree.FromPolygons(v.tolist(),[tuple(g.vertices) for g in o.data.polygons if g.vertices[0] in B])
    for i in small:
        tot+=1;w=v[i];l=w[np.argmin(w[:,2])];h=Tb.ray_cast(Vector((l[0],l[1],l[2]+.02)),dn);u=Tb.ray_cast(Vector((l[0],l[1],l[2])),-dn)
        if u[0] is None and h[0] is not None and h[3]>.05:
            c=w.mean(0);h2=Tb.ray_cast(Vector(c),dn)
            if Tb.ray_cast(Vector(c),-dn)[0] is None and (h2[0] is None or h2[0].z<w[:,2].min()):bad+=1
print('CR fallen blocks',tot,'not lying in the slope',bad)
# 2 houses, lamps, roads, people: every vertex of everything else (instances too), near the walls. Bad = under the new rock but not under the old one, or left hanging where the old rock carried it
import time
lo,hi=Vn.min(0),Vn.max(0);cell=25.;occ=set(map(tuple,np.unique(np.floor(np.r_[Vn,Vo][:,:2]/cell).astype(int),axis=0)));X0=np.floor(lo[:2]/cell).astype(int)-30;Nx=np.floor((hi[:2]-lo[:2])/cell).astype(int)+60;grid=np.zeros(Nx,bool)
for i,j in occ:
    if 0<=i-X0[0]<Nx[0] and 0<=j-X0[1]<Nx[1]:grid[i-X0[0],j-X0[1]]=True
skip=set(o.name for o in OLD)|set(o.name for o in N);I=np.array(sl.matrix_world.inverted());co={};cand=[];nm=[];t0=time.time();cont=[];ni=0
for q in bpy.context.evaluated_depsgraph_get().object_instances:
    o=q.object
    if o.type!='MESH' or o.name in skip or o.original.hide_render or 'dust' in o.name.lower() or 'Sky' in o.name or 'Sand plain' in o.name or 'Crescents' in o.name or 'Wadi' in o.name or 'Saffron' in o.name:continue
    M=I@np.array(q.matrix_world);c=M[:3,3]*U;r=max(o.dimensions)*U*1.2+50
    if (c[:2]<lo[:2]-r).any() or (c[:2]>hi[:2]+r).any():continue
    k=o.data.name
    if k not in co:v=np.empty(len(o.data.vertices)*3,'f');o.data.vertices.foreach_get('co',v);co[k]=v.reshape(-1,3)[::max(1,len(v)//3//200000)]
    v=(co[k]@M[:3,:3].T+M[:3,3])*U;ni+=1
    for s_,L in((0.,cand),(120.,cont)):
        w=v+[s_,s_,0];g=np.floor(w[:,:2]/cell).astype(int)-X0;ok=((g>=0)&(g<Nx)).all(1);w=w[ok];g=g[ok];w=w[grid[g[:,0],g[:,1]]&(w[:,2]<400)]
        if len(w):L.append((o.name,w[::max(1,len(w)//400)]))
def buried(L):
    c=collections.Counter();ex={}
    for nm,w in L:
        for p in w:
            a=top(Tn,p[0],p[1])
            if a is not None and a>p[2]+1.:
                b_=top(To,p[0],p[1])
                if b_ is None or b_<p[2]+1.:c[nm]+=1;ex.setdefault(nm,(round(a-p[2],1),p.round().tolist()))
    return c,ex
c1,ex=buried(cand);c2,_=buried(cont);hang=collections.Counter()
for nm,w in cand:
    k=w[np.argmin(w[:,2])];a,b_=top(To,k[0],k[1]),top(Tn,k[0],k[1])
    if a is not None and abs(a-k[2])<2.5 and a>3 and (b_ is None or b_<k[2]-2):hang[nm]+=1
print('CR city things looked at',ni,'touching the walls area',len(cand),'points newly under rock',sum(c1.values()),[(k,v,ex[k]) for k,v in c1.most_common(8)],'left hanging',dict(hang.most_common(6)),'| control moved by 120 m:',sum(c2.values()),'points of',len(c2),'things | s',round(time.time()-t0))# 3 the ground must reach over the lower edge of the walls
gr=[o for o in S.objects if o.type=='MESH' and o.parent is sl and not o.hide_render and max(o.dimensions)*U>3000 and o not in OLD and 'dust' not in o.name.lower() and 'Sky' not in o.name and 'Wadi' not in o.name and len(o.data.polygons)<1500000];Tg,_=tree(gr);E=0;gap=[]
for o in N:
    v=np.empty(len(o.data.vertices)*3,'f');o.data.vertices.foreach_get('co',v);v=(v.reshape(-1,3)+np.array(o.location))*U;w=v[v[:,2]<-7.]
    for p in w[::7]:
        E+=1;h=Tg.ray_cast(Vector((p[0],p[1],p[2])),Vector((0,0,1)))
        if h[0] is None:gap.append(p.round(1).tolist())
print('CR lower edge points',E,'not covered by ground',len(gap),gap[:4],'ground meshes',[o.name for o in gr][:12])
# 4 everything that moves against the ground
pos={}
for f in(456,800):
    S.frame_set(f);I=sl.matrix_world.inverted()
    for o in S.objects:
        if o.type in('MESH','CAMERA') and not o.hide_render:pos.setdefault(o.name,[]).append(np.array((I@o.matrix_world).translation)*U)
MV=[D.objects[k] for k,p in pos.items() if len(p)==2 and np.linalg.norm(p[0]-p[1])>5 and (max(D.objects[k].dimensions)*U>1.5 or D.objects[k].type=='CAMERA')];W={}
for f in range(456,1177,8):
    S.frame_set(f);I=sl.matrix_world.inverted()
    for o in MV:
        p=(I@o.matrix_world).translation*U
        if (np.array(p)<lo-300).any() or (np.array(p)>hi+300).any():continue
        r=[]
        for T in(Tn,To):h=T.find_nearest(p,3000);r.append(h[3] if h[0] is not None else 9999)
        if o.name not in W or r[0]<W[o.name][0]:W[o.name]=(round(r[0]),round(r[1]),f)
k=sorted(W.items(),key=lambda q:q[1][0]);print('CR moving things',len(MV),'near the walls',len(W),'nearest: name (new m, old m, frame)',k[:8],'camera',W.get(S.camera.name))
S.frame_set(W[S.camera.name][2]);p=(sl.matrix_world.inverted()@S.camera.matrix_world).translation*U
for nm_,T in(('new',Tn),('old',To)):h=T.find_nearest(p,3000);print('CR closest pass',nm_,'camera',[round(q) for q in p],'rock',[round(q) for q in h[0]],'m',round(h[3]))
