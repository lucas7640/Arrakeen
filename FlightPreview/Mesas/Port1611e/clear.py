# Clearance check for everything added in the newest collections. Renders nothing.
# blender -b FILE -P clear.py -- COLLECTION_PREFIX CRAFT.npz step
from pathlib import Path
exec((Path(__file__).resolve().parent/'lib.py').read_text('utf8'))
from mathutils.bvhtree import BVHTree
import re
pre=tuple(args[0].split(','));cr=np.load(args[1]);step=int(args[2]);s.frame_set(1)
new=[o for c in D.collections if c.name.startswith(pre) for o in c.objects];names={o.name for o in new};assert new
ignore=re.compile(r'dust|haze|plume|smoke|blowing|sand sheet|storm|sky|glass shell',re.I);hidden=[]
order=[0,4,7,3,1,5,6,2]                                                    # bound_box order to box order
fr=sorted(set(range(1,6673,step))|set(range(600,820,8)));Q={}
others=[o for o in s.objects if o.name not in names and not o.hide_viewport]
stat=[o for o in others if o.type=='MESH' and not o.hide_render and len(o.data.polygons) and not ignore.search(o.name)]
B=[(o,wcoords(o)) for o in stat if 0<len(o.data.vertices)<60000 and not (lambda p:any(q.animation_data and q.animation_data.action for q in p))([o]+[x for x in (o.parent,o.parent.parent if o.parent else None) if x])]
ctl=[o for o in others if o.type=='EMPTY' and re.match(r'Dray \d\d •',o.name)];DP={}
for o in others:
    if o not in ctl:o.hide_viewport=True
for f in fr:
    s.frame_set(f);dg=bpy.context.evaluated_depsgraph_get();DP[f]=np.array([city(np.array(o.evaluated_get(dg).matrix_world)[:3,3]) for o in ctl])
    for k in dg.object_instances:
        if k.is_instance and k.parent and k.parent.original.name in names and k.object.type=='MESH':
            me=k.object.data;nv=len(me.vertices);M4=np.array(k.matrix_world)
            bx=coords(me).reshape(-1,8,3) if nv<=400 and nv%8==0 and len(me.polygons)*8==nv*6 else np.array(k.object.bound_box)[None,order]   # our own parts are plain boxes: test each one
            for h,bb in enumerate(bx):Q.setdefault((k.parent.original.name,tuple(k.persistent_id[:4])+(me.name,h)),{})[f]=city(bb@M4[:3,:3].T+M4[:3,3])
key=list(Q);print('CHECK parts',len(key),'poses',sum(len(v) for v in Q.values()),'t',round(time.time()-T0,1),flush=True)
allp=np.concatenate([np.array(list(v.values())).reshape(-1,3) for v in Q.values()]);lo,hi=allp.min(0)-30,allp.max(0)+30
Vs=[];Ts=[];Ow=[];n=0;own=[]
for o,w in B:
    if (w.max(0)<lo).any() or (w.min(0)>hi).any():continue
    o.data.calc_loop_triangles();t=np.empty(len(o.data.loop_triangles)*3,'i');o.data.loop_triangles.foreach_get('vertices',t);t=t.reshape(-1,3);c0=w[t].min(1);c1=w[t].max(1);k=((c1>lo)&(c0<hi)).all(1)
    if k.any():Vs.append(w);Ts.append(t[k]+n);own+=[o.name]*int(k.sum());n+=len(w)
Vs=np.concatenate(Vs);Ts=np.concatenate(Ts);H=BVHTree.FromPolygons(Vs.tolist(),Ts.tolist());print('CHECK static triangles',len(Ts),flush=True)
F=((3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7));hits={};tz={}

for k in key:
    P=np.array(list(Q[k].values()));mv=np.ptp(P.reshape(len(P),-1),0).max()>.05
    if not mv:P=P[:1]
    ff=list(Q[k])
    for a in range(0,len(P),400):
        X=P[a:a+400].copy();c=X.mean(1,keepdims=True);d=X-c;ln=np.linalg.norm(d[:,:,:2],axis=2,keepdims=True);X[:,:,:2]+=d[:,:,:2]/np.maximum(ln,.01)*.6;lowest=X[:,:,2].min(1)[:,None];X[:,:,2]=np.maximum(X[:,:,2],lowest+.12)
        fs=[tuple(b*8+i for i in q) for b in range(len(X)) for q in F]
        for i,j in BVHTree.FromPolygons(X.reshape(-1,3).tolist(),fs).overlap(H):hits.setdefault((k[0],own[j]),set()).add(ff[a+i//6] if mv else 0);tz[(k[0],own[j])]=max(tz.get((k[0],own[j]),-99),Vs[Ts[j],2].max())
for k,v in sorted(hits.items()):print('CHECK TOUCH',k,'top of touched part z %.2f'%tz[k],len(v),sorted(v)[:6])
# aircraft: distance from every moving part to each craft, at the same frame
names_c=cr['n'].tolist();ix=[i for i,q in enumerate(names_c) if q.startswith(('Return |','Passage |'))];pos=city(cr['A'][:,:,:3,3]);best=(9e9,)
for k in key:
    for f,b in Q[k].items():
        i=np.argmin(abs(cr['fr']-f))
        if abs(int(cr['fr'][i])-f)>4:continue
        d=np.linalg.norm(np.maximum(np.maximum(b.min(0)-pos[i,ix],pos[i,ix]-b.max(0)),0),axis=1);m=int(d.argmin())
        if d[m]<best[0]:best=(float(d[m]),f,k[0],names_c[ix[m]])
print('CHECK closest approach to any craft in metres',best)
dm=(9e9,)
for k in key:
    for f,b in Q[k].items():
        if len(ctl):
            d=np.linalg.norm(np.maximum(np.maximum(b.min(0)-DP[f],DP[f]-b.max(0)),0),axis=1);m=int(d.argmin())
            if d[m]<dm[0]:dm=(float(d[m]),f,k[0],ctl[m].name)
print('CHECK closest approach to the existing Dray traffic in metres',dm,'controls',len(ctl))
# ground contact and frame-to-frame speed
for o in new:
    z=np.array([b[:,2].min() for k in key if k[0]==o.name for b in Q[k].values()])
    if len(z):print('CHECK base height %-30s %.2f to %.2f'%(o.name,z.min(),z.max()))
print('CHECK done',len(hits),'touching pairs',round(time.time()-T0,1),'s')
