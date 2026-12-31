# Which parts cut into each other, in numbers. Runs on work/light.blend with everything new put in. -- WHAT frame frame ...   WHAT: arms, robe, all
# Depth is measured from skin points of one part into the closed shape of the other (nearest face, and the point is behind it).
import bpy,sys,os,time,numpy as np
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
HERE=Path(__file__).resolve().parent;sys.path.insert(0,str(HERE));D=bpy.data;s=bpy.context.scene;a=sys.argv[sys.argv.index('--')+1:];what=a[0];fr=[int(x) for x in a[1:]];t0=time.time()
if len(fr)==3 and fr[2]<20:fr=list(range(fr[0],fr[1]+1,fr[2]))

if not os.environ.get('OLD'):
    import walk_apply;walk_apply.apply()
off_={'new':'Hayt | old uniform','old':'Hayt | new uniform'}.get(os.environ.get('WEAR'));gone=set(D.collections[off_].objects) if off_ else set()
if 'Hayt | new uniform, first cut' in D.collections:gone|=set(D.collections['Hayt | new uniform, first cut'].objects)
M=[o for o in D.objects if o.type=='MESH' and o not in gone];find=lambda *k:[o for o in M if any(o.name.startswith(q) for q in k)]
def sided(o,sfx):
    """points that belong to one side's arm and hand"""
    nm=[g.name for g in o.vertex_groups];ok=np.zeros(len(o.data.vertices),bool);bone=np.full(len(ok),-1)
    for v in o.data.vertices:
        b=max(v.groups,key=lambda g:g.weight,default=None)
        if b is not None and nm[b.group].endswith(sfx):ok[v.index]=True;bone[v.index]=b.group
    return ok,bone,nm
HH=find('Hayt | hands')[0];PH=find('Paul | hands')[0];hr,hb,hn=sided(HH,'_r');hl,_,_=sided(HH,'_l');pr,pb,pn=sided(PH,'_r')
def ev(o,dg):
    e=o.evaluated_get(dg);m=e.to_mesh();v=np.empty(len(m.vertices)*3,'f');m.vertices.foreach_get('co',v);v=v.reshape(-1,3);mw=np.array(o.matrix_world);w=v@mw[:3,:3].T+mw[:3,3];return e,m,w
def tree(objs,dg,near=None,r=.35,mask=None):
    V=[];F=[];n=0
    for o in objs:
        e,m,w=ev(o,dg);t=np.empty(len(m.loop_triangles)*3,'i');m.loop_triangles.foreach_get('vertices',t);t=t.reshape(-1,3)
        if mask is not None and len(mask)==len(w):t=t[mask[t].all(1)]
        if near is not None:t=t[(np.abs(w[t[:,0]]-near).max(1)<r)]
        V.append(w);F.append(t+n);n+=len(w);e.to_mesh_clear()
    V=np.concatenate(V);F=np.concatenate(F);u,i=np.unique(F,return_inverse=True)
    return BVHTree.FromPolygons(V[u].tolist(),i.reshape(-1,3).tolist()) if len(F) else None
def depth(P,T,ax=None,lim=.03):
    """mm inside, per point (0 = outside). Clothes are open tubes, so a point only counts as inside when the surface lies outward of it, seen from the middle of that arm"""
    out=np.zeros(len(P))
    if T is None:return out
    for i,p in enumerate(P.tolist()):
        h=T.find_nearest(p,lim)
        if h[0] is None:continue
        x=Vector(p)-h[0]
        if x.dot(h[1])>=0:continue
        if ax is not None:
            e,w=ax;u=w-e;t_=np.clip((np.array(p)-e)@u/(u@u),0,1);r=np.array(p)-e-u*t_;rn=np.linalg.norm(r)
            if rn>1e-6:
                g=T.ray_cast(p,(r/rn).tolist(),lim)
                if g[0] is None or Vector((r/rn).tolist()).dot(g[1])<0:continue
        out[i]=x.length*1500
    return out
def bone(rig,b):o=D.objects[rig];return np.array(o.matrix_world@o.pose.bones[b].head)
def rep(d):return (round(float(d.max()),1),int((d>2).sum()))
s_=lambda P,k:P[::max(1,len(P)//k)]
arm=find('Paul | coat','Paul | sleeve hem','Paul | forearm wrapping');cuff=find('Hayt | shirt cuff -1','Hayt | sleeve placket -1','Hayt | cuff -1','Hayt | cuff ring -1','Hayt | cuff strap -1','Hayt | coat');skirt=find('Hayt | skirt','Hayt | robe skirt');hem=find('Hayt | gold hem','Hayt | hem')
if what=='names':print([o.name for o in M if o.name.startswith('Hayt') and not o.hide_render])
W={}
for f in fr:
    s.frame_set(f);dg=bpy.context.evaluated_depsgraph_get();line=[f]
    e,m,w=ev(HH,dg);H=w;e.to_mesh_clear()
    if what in('arms','all'):
        e,m,w=ev(PH,dg);P=w;e.to_mesh_clear();c=H[hr].mean(0)
        T1=tree(arm,dg,c,.25);T2=tree([PH],dg,c,.25,pr);T3=tree(cuff,dg,P[pr].mean(0),.25);T4=tree([HH],dg,P[pr].mean(0),.25,hr)
        hi=np.where(hr)[0][::14];pi_=np.where(pr)[0][::14]
        HI,PA='Hayt 1.6.2 rig','Paul 1.6.2 rig';aP=(bone(PA,'lowerarm_r'),bone(PA,'hand_r'));aH=(bone(HI,'lowerarm_r'),bone(HI,'hand_r'));ok_=hb[hi]!=hn.index('lowerarm_r');hi=hi[ok_];pi_=pi_[pb[pi_]!=pn.index('lowerarm_r')];d1=depth(H[hi],T1,aP);d2=depth(H[hi],T2);d3=depth(P[pi_],T3,aH);d4=depth(P[pi_],T4)
        def worst(d,idx,b,n):return n[b[idx[d.argmax()]]] if d.max()>0 else '-'
        print(f,'Hayt hand in Paul sleeve/wrap mm',rep(d1),worst(d1,hi,hb,hn),'| in Paul hand',rep(d2),worst(d2,hi,hb,hn),'| Paul hand in Hayt cuff/sleeve',rep(d3),worst(d3,pi_,pb,pn),'| in Hayt hand',rep(d4),worst(d4,pi_,pb,pn),flush=True)
    if what in('robe','all'):
        near=H[hl].mean(0);SK=find('Hayt | coat skirt');tr=[o for o in M if o.name.startswith('Hayt') and ('trousers' in o.name or 'boot' in o.name) and 'sole' not in o.name]
        Tn=tree(SK,dg);res={}
        for o in tr:
            e,m,w=ev(o,dg);e.to_mesh_clear();w=s_(w,2500);res[o.name.split('|')[1].strip()]=w
        out=[]
        ctr=np.array(D.objects['167 | Hayt'].matrix_world)
        for k,w in res.items():
            sd='l' if ' 1' in k or '1.001' in k and '-1' not in k else 'r';rig=D.objects['Hayt 1.6.2 rig'];J=[np.array(rig.matrix_world@rig.pose.bones[b+q].head) for q in('_l','_r') for b in('thigh','calf','foot')];bad=[]
            for p in w.tolist():                                  # does the cloth lie inside the leg here, with nothing of it outside?
                q=np.array(p);best=None
                for a_,b_ in((J[0],J[1]),(J[1],J[2]),(J[3],J[4]),(J[4],J[5])):
                    u=b_-a_;t_=np.clip((q-a_)@u/(u@u),0,1);r_=q-a_-u*t_;l_=np.linalg.norm(r_)
                    if best is None or l_<best[0]:best=(l_,r_)
                r_=best[1]/max(best[0],1e-9);h=Tn.ray_cast(p,(-r_).tolist(),.025)
                if h[0] is None or h[3]*1500<1.5 or Tn.ray_cast(p,r_.tolist(),.4)[0] is not None:continue
                bad.append(h[3]*1500)
            out.append((k,len(bad),round(max(bad),1) if bad else 0))
        TT=tree(SK,dg,near,.2);hd=depth(H[np.where(hl)[0][::20]],TT);TR_=tree(SK,dg,H[hr].mean(0),.2);hd2=depth(H[np.where(hr)[0][::20]],TR_)
        print(f,'through the robe',[o for o in out if o[1]],'| left hand',rep(hd),'right hand',rep(hd2),flush=True)
print('time',round(time.time()-t0))
