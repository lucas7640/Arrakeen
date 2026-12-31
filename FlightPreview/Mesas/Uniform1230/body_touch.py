# do Hayt's own arms and hands go into his clothes while he walks? The new or old uniform (WEAR). Runs on work/light.blend. -- frame frame step
# For every point of hands and lower sleeves: is it inside belt, sheath, tails, trousers or chest. Closed shapes by nearest face; thin sheets by the way they were crossed (which side the shoulder is on).
import bpy,sys,os,numpy as np
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
H=Path(__file__).resolve().parent;sys.path.insert(0,str(H));import walk_apply;walk_apply.apply();import wardrobe
D=bpy.data;s=bpy.context.scene;a=[int(x) for x in sys.argv[sys.argv.index('--')+1:]];fr=range(a[0],a[1]+1,a[2]);W=os.environ['WEAR'];C=D.collections[wardrobe.NEW if W=='new' else wardrobe.OLD].objects;rig=D.objects['Hayt 1.6.2 rig'];iv=lambda:np.linalg.inv(np.array(rig.matrix_world))
hands=next(o for o in rig.children if o.name.startswith('Hayt | hands'));coat=next(o for o in C if o.name.startswith('Hayt | coat') and not any(k in o.name for k in('skirt','hem','pip')))
K={'sheath':[o for o in C if o.name.startswith('09g')],'tails':[o for o in C if 'Side tail' in o.name],'belt':[o for o in C if o.name.startswith(('Hayt | sash','09e'))],'legs':[o for o in C if 'trousers' in o.name],'robe':[o for o in C if 'coat skirt' in o.name]}
def side(o):
    n=[g.name for g in o.vertex_groups];r=np.zeros(len(o.data.vertices),int);lo=np.zeros(len(r))
    for v in o.data.vertices:
        for g in v.groups:
            q=n[g.group]
            if q.startswith(('lowerarm','hand','index','middle','ring','pinky','thumb')):lo[v.index]+=g.weight;r[v.index]=1 if q.endswith('_l') else -1
            if q.startswith('upperarm'):lo[v.index]+=g.weight*.999
    return r*(lo>.6),lo
bands={sg:next(o for o in C if o.name.startswith('Hayt | shirt cuff %d'%sg)) for sg in(1,-1)};K['chest']=[o for o in C if o.name.startswith(('Hayt | square vents','Hayt | vent turned','Hayt | chest shield','Hayt | front piping','Hayt | folded front','Hayt | stillsuit front','Hayt | green shoulder'))]
Sh,_=side(hands);Sc,lc=side(coat)
def ev(o,dg):
    e=o.evaluated_get(dg);m=e.to_mesh();v=np.empty(len(m.vertices)*3,'f');m.vertices.foreach_get('co',v);t=np.empty(len(m.loop_triangles)*3,'i');m.loop_triangles.foreach_get('vertices',t);M=iv()@np.array(o.matrix_world);v=(v.reshape(-1,3)@M[:3,:3].T+M[:3,3])*1.5;e.to_mesh_clear();return v,t.reshape(-1,3)
def tree(L,dg):
    V=[];F=[];n=0
    for o in L:v,t=ev(o,dg);V.append(v);F.append(t+n);n+=len(v)
    return BVHTree.FromPolygons(np.concatenate(V).tolist(),np.concatenate(F).tolist()) if V else None
worst={}
for f in fr:
    s.frame_set(f);dg=bpy.context.evaluated_depsgraph_get();hv,_=ev(hands,dg);cv,_=ev(coat,dg);J={sg:[np.array((rig.pose.bones[b+q].matrix).translation)*1.5 for b in('upperarm_','lowerarm_','hand_','middle_02_')] for sg,q in((1,'l'),(-1,'r'))};line=[]
    for k,L in K.items():
        T=tree(L,dg)
        if not T:continue
        for sg,nm in((1,'left'),(-1,'right')):
            P=np.concatenate([hv[Sh==sg][::25],cv[Sc==sg][::25],ev(bands[sg],dg)[0][::30]]);j=J[sg];n=0;dmax=0;near=9.
            for p in P.tolist():
                q=np.array(p);b=None                                                    # nearest point on the arm's own middle line: a surface between it and the skin has cut into the arm
                for u0,u1 in zip(j[:-1],j[1:]):
                    u=u1-u0;t=np.clip((q-u0)@u/(u@u),0,1);c=u0+t*u;l=np.linalg.norm(q-c)
                    if b is None or l<b[0]:b=(l,c)
                d=(q-b[1])/max(b[0],1e-9);h=T.ray_cast(b[1].tolist(),d.tolist(),b[0])
                if h[0] is not None:n+=1;dmax=max(dmax,(b[0]-h[3])*1000)
            for p in P[::6].tolist():
                g=T.find_nearest(p,.2)
                if g[0] is not None:near=min(near,g[3])
            if n:line.append((nm,k,n,round(dmax,1)))
            w=worst.setdefault((nm,k),[0,0,9.,0]);w[2],w[3]=(near,f) if near<w[2] else (w[2],w[3])
            if dmax>w[1]:w[0],w[1]=f,dmax
    print('BT',f,line,flush=True)
for k,w in worst.items():print('BT worst',k,'cut mm',round(w[1],1),'at',w[0],'| closest mm',round(w[2]*1000,1),'at',w[3])
