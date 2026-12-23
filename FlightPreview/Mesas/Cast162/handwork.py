# Paul's hands for the close view: palm wraps as flat linen ribbons wound in layers, and a hand skin of its own without the orange. Metres. Never saves over the input.
# 1) blender -b --factory-startup BODY.blend --python handwork.py -- bones BONES.npz Who HARD.blend     2) blender -b --factory-startup FIGURE.blend --python handwork.py -- wrap BONES.npz OUT.blend
import bpy, sys, os, math, numpy as np
from mathutils import Vector, geometry
HERE=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,HERE); import kit as K; from kit import *
A=sys.argv[sys.argv.index("--")+1:]; U=1.5
if A[0]=="bones":
    from people import PEOPLE
    rig=D.objects["rig"]; sc.frame_set(PEOPLE[A[2]].get("frames",40)); Z={}
    for b in rig.pose.bones:
        if b.name.startswith(("hand","index","middle","ring","pinky","thumb","lowerarm")): r=rig.data.bones[b.name]; Z["p "+b.name]=np.array(b.head); Z["r "+b.name]=np.array(r.head_local); Z["e "+b.name]=np.array(r.tail_local)
    with D.libraries.load(A[3]) as (a,q): q.objects=[n for n in a.objects if n=="G forearm wrapping 1"]
    Z["z"]=np.array(co(q.objects[0])[:,2].mean()); np.savez(A[1],**Z); print("BONES",len(Z),"z",float(Z["z"])); sys.exit(0)
Z=np.load(A[1]); ob=lambda n:next(o for o in D.objects if o.name.endswith("| "+n) and "HAIR_OLD" not in o.name); hands=ob("hands"); root=hands.parent; low=float(Z["z"])-co(ob("forearm wrapping 1"))[:,2].mean()*U; off=np.array((0,0,low)); print("LOW",round(low,4))
HP=co(hands)*U+off; HF=faces(hands); RS=np.empty(len(HP)*3,"f"); hands.data.attributes["rest"].data.foreach_get("vector",RS); RS=RS.reshape(-1,3).astype(float); FI=("index","middle","ring","pinky"); full=tree((HP,HF)); G=lambda x,w:np.exp(-(x/w)**2)
def dseg(p,a,c): d=c-a; t=np.clip((p-a)@d/(d@d),0,1); return np.linalg.norm(p-a-np.outer(t,d),axis=1)
def hullr(r,f):
    p=np.stack([r*np.cos(f),r*np.sin(f)],1); h=p[geometry.convex_hull_2d([Vector(x) for x in p.tolist()])]; a=np.mod(np.arctan2(h[:,1],h[:,0]),2*math.pi); o=np.argsort(a); h,a=h[o],a[o]; i=np.searchsorted(a,np.mod(f,2*math.pi),side="right")-1; p0,p1=h[i%len(h)],h[(i+1)%len(h)]; e=p1-p0; d=np.stack([np.cos(f),np.sin(f)],1); return np.maximum(r,(p0[:,0]*e[:,1]-p0[:,1]*e[:,0])/np.where(np.abs(k:=d[:,0]*e[:,1]-d[:,1]*e[:,0])<1e-9,1e-9,k))
wide,th,NF=.0205,.00095,180; wrapm=ob("forearm wrapping 1").data.materials[0]
for g,sf in((1,"_l"),(-1,"_r")):
    B=lambda n:Z["p "+n+sf]; R=lambda n:Z["r "+n+sf]; w=B("hand"); ks=np.array([B(f+"_01") for f in FI]); fw=unit((ks[1]+ks[2])/2-w); e1=unit(ks[0]-ks[3]); e1=unit(e1-fw*(e1@fw)); e2=np.cross(e1,fw)*g; fore=unit(w-B("lowerarm"))
    if e2@np.cross(ks[3]-ks[0],ks[1]-w)*-g<0: pass
    # the palm without fingers and thumb, sorted out on the relaxed hand
    rw=R("hand"); rk=np.array([R(f+"_01") for f in FI]); rf=unit((rk[1]+rk[2])/2-rw); ra=unit(rk[3]-rk[0]); v=(RS-rw)@rf; u=(RS-rw)@ra; kv=np.interp(u,[(k-rw)@ra for k in rk],[(k-rw)@rf for k in rk]); T1,T2,T3=R("thumb_01"),R("thumb_02"),R("thumb_03"); thumb=np.minimum(dseg(RS,T1*.45+T2*.55,T2),dseg(RS,T2,T3)); side=np.sign(RS[:,0])==g; palm=side&(v<kv+.004)&(thumb>.0175); T=tree((HP,[f for f in HF if all(palm[i] for i in f)])); fa=ob(f"forearm wrapping {g}"); T0=tree((HP,[f for f in HF if all(palm[i] for i in f)]),(co(fa)*U+off,faces(fa)))
    ku=[(k-w)@e1 for k in ks][::-1]; kt=[(k-w)@fw for k in ks][::-1]; tm=max(kt)+.006; t=np.arange(-.042,tm,.0007); nt=len(t); C=np.where(t[:,None]<0,w+fore*t[:,None],w+fw*t[:,None]); C=blur(C,30); ph=np.arange(NF)/NF*2*math.pi; dirs=np.cos(ph)[:,None]*e1+np.sin(ph)[:,None]*e2; r=np.full((nt,NF),np.nan)
    for i in range(nt):
        for j in range(NF):
            h=(T0 if t[i]<.004 else T).ray_cast(Vector((C[i]+dirs[j]*.080).tolist()),Vector((-dirs[j]).tolist()),.079)
            if h[0] is not None: r[i,j]=.080-h[3]
    hole=np.isnan(r)|(r<.006); dors=np.mean([(HP[side&palm]-w)@e2]); hi=np.argwhere(hole&(t[:,None]>.004)&(np.cos(ph)[None]>.2));
    for i in range(nt):
        ok=~hole[i]; r[i]=np.interp(np.arange(NF),np.nonzero(ok)[0],r[i,ok],period=NF) if ok.sum()>20 else r[i-1]
    TH=(np.array([B("thumb_01")*.45+B("thumb_02")*.55,B("thumb_02")])-w); a_=TH.mean(0); pth=math.atan2(a_@e2,a_@e1); tc=a_@fw; tlo,thi=(t[hi[:,0]].min(),t[hi[:,0]].max()) if len(hi) else (tc-.014,tc+.014); print("HAND",g,"palm length mm",round(max(kt)*1000),"thumb at mm",round(tc*1000),"angle",round(math.degrees(pth)),"hole mm",round(tlo*1000),round(thi*1000))
    # cloth is taut: it bridges hollows, at most 3 mm
    q=np.array([np.minimum(hullr(x,ph),x+.0030) for x in r]); q=blur(blur(q,14,0),5,1,True); q=np.maximum(q,blur(blur(r,2,0),1,1,True)); q=blur(blur(q,3,0),2,1,True); P0=C[:,None]+dirs[None]*q[...,None]; dt=np.gradient(P0,axis=0); df=np.roll(P0,-1,1)-np.roll(P0,1,1); N=unit(np.cross(dt,df)); N*=np.sign((N*dirs[None]).sum(-1,keepdims=True)); N=unit(blur(blur(N,4,0),3,1,True))
    # where every turn runs: on the thumb side it parts below and above the thumb, on the far side the turns lie in even steps
    lim=lambda f:np.interp(np.cos(f)*.034,ku,kt)-.0125; ki=float(lim(pth)); top=max(thi+.007,ki-.013); lowk=min(tlo+.004,tc-.012); near=[-.018,-.006,lowk-.004,ki-.027,ki-.0175,ki-.0085]; wn=[1.,1.,.95,.72,.70,.76]; far_=np.linspace(-.022,float(lim(pth+math.pi))-wide*.42,7)
    keys=[]; [keys.extend([(2*math.pi*k-math.pi,far_[k],1.),(2*math.pi*k,near[k],wn[k])]) for k in range(6)]; keys.append((2*math.pi*5+math.pi,far_[6],1.)); keys=np.array(keys); s0=-math.pi; s1=2*math.pi*5+math.pi*.80; ds=2*math.pi/NF; s=np.arange(s0,s1,ds); ix=np.clip(np.searchsorted(keys[:,0],s,side="right")-1,0,len(keys)-2); x=(s-keys[ix,0])/(keys[ix+1,0]-keys[ix,0]); x=(1-np.cos(np.pi*x))/2; x=np.where(ix%2==0,x**2.3,1-(1-x)**2.3); ce=keys[ix,1]*(1-x)+keys[ix+1,1]*x; wd=wide*(keys[ix,2]*(1-x)+keys[ix+1,2]*x); rng=np.random.default_rng(7+g); nw=lambda n,a:blur(np.interp(np.arange(len(s)),np.linspace(0,len(s),n),rng.normal(0,a,n)),6); ce=ce+nw(26,.0007); nu=26; uu=np.linspace(0,1,nu); TT=ce[:,None]+(uu-.5)[None]*wd[:,None]; TT[:,:4]+=(nw(90,.00028)*1.)[:,None]*np.linspace(1,0,4); TT[:,-4:]+=(nw(90,.00028)*1.)[:,None]*np.linspace(0,1,4); TT=np.clip(TT,t[2],t[-3])
    fb=np.mod(np.round((pth+s)/ds).astype(int),NF); M=np.zeros((nt,NF)); H=np.zeros(TT.shape); tix=lambda x:(x-t[0])/(t[1]-t[0])
    for k in range(int(np.ceil(len(s)/NF))):
        a=np.arange(k*NF,min(len(s),(k+1)*NF)); m=M.copy()
        for _ in range(3): m=np.maximum.reduce([m,np.roll(m,1,1),np.roll(m,-1,1),np.vstack([m[:1],m[:-1]]),np.vstack([m[1:],m[-1:]])])
        m=blur(blur(m,3,0),3,1,True)
        for i in a: H[i]=np.interp(tix(TT[i]),np.arange(nt),m[:,fb[i]])+th+.00025
        for i in a: c=np.nonzero((t>=TT[i,0])&(t<=TT[i,-1]))[0]; M[c,fb[i]]=np.maximum(M[c,fb[i]],np.interp(t[c],TT[i],H[i]))
    H=blur(H,4,0); H=blur(H,1,1); pinch=np.clip((1-wd/wide)/.38,0,1)[:,None]; wn2=nw(40,1.)[:,None]; U_=uu[None]*np.ones((len(s),1)); bend=np.exp(-((np.mod(pth+s+math.pi*.62+math.pi,2*math.pi)-math.pi)/.55)**2)[:,None]
    H+=np.sin(np.pi*U_)**.6*(pinch*.00065*np.sin(U_*19+wn2*.8)+bend*.00040*np.sin(U_*12.5+s[:,None]*1.3+wn2)+.00016*np.sin(U_*8+s[:,None]*2.1+wn2)); H+=(np.exp(-(U_/.05)**2)+np.exp(-((1-U_)/.05)**2))*.00018          # a few folds along the pull, a firm woven edge
    e_=sst(s,s1-.50,s1-.06)[:,None]; H=H*(1-e_)+.0002*e_          # the end is tucked in under the turn before
    I=tix(TT); J=np.broadcast_to(fb[:,None].astype(float),I.shape); lk=lambda Q:look(np.concatenate([Q,Q[:,:1]],1),I,J); P=lk(P0)+unit(lk(N))*H[...,None]
    o=grid(f"palm {g}",P,wrapm); mid=(co(o)*0+np.repeat(C[np.clip(I,0,nt-1).astype(int)].reshape(-1,3),1,0)); flip=((normals(o)*(co(o)-mid)).sum(1)).mean()<0
    if flip: o.data.flip_normals()
    n0=0; p=co(o); h0=H.ravel()
    for i in range(len(p)):          # never inside the hand
        h=full.find_nearest(Vector(p[i].tolist()),.02)
        if h[0] is None: continue
        d=(Vector(p[i].tolist())-h[0]).dot(h[1]); need=max(.0006,min(h0[i],.0045)*.80)
        if d<need and abs(d)<.012: p[i]+=np.array(h[1])*(need-d); n0+=1
    P=blur(blur(p.reshape(len(s),nu,3),2,0),1,1); put(o,P.reshape(-1,3)); setrest(o,np.stack([(s[:,None]*.033)*np.ones((1,nu)),U_*wide,U_*0],-1).reshape(-1,3)); attr(o,"dust",np.full(U_.size,.50)); attr(o,"seam",(np.minimum(U_,1-U_)*wide+.02).ravel()); thick(o,th*.85)
    drop(fa,((co(fa)*U+off-w)@fore)>-.012); old=ob(f"palm wrapping {g}"); nm=old.name; D.objects.remove(old); put(o,(co(o)-off)/U); o.name=nm; o.parent=root; o.matrix_parent_inverse.identity(); [c.objects.unlink(o) for c in list(o.users_collection)]; hands.users_collection[0].objects.link(o); print("WRAP",g,len(o.data.vertices),"points, pushed out",n0,"height mm",(H.min()*1000).round(2),(H.max()*1000).round(2),"width at the thumb mm",(wd.min()*1000).round(1),flush=True)
# ---------------------------------------------------------------- skin of the hands
def val(n): a=np.empty(len(HP),"f"); hands.data.attributes[n].data.foreach_get("value",a); return a.astype(float)
tip=np.zeros(len(HP)); edge=np.zeros(len(HP)); warm,nail=val("warm"),val("nail")
for sf in("_l","_r"):
    for f in(*FI,"thumb"): a,c=Z[f"r {f}_03{sf}"],Z[f"e {f}_03{sf}"]; L=np.linalg.norm(c-a); x=(RS-a)@(c-a)/L/L; near=dseg(RS,a,c)<.0150; tip=np.maximum(tip,near*sst(x,.30,.95)); edge=np.maximum(edge,near*sst(x,.94,.98)*nail)
attr(hands,"tip",tip*(1-nail)); attr(hands,"knuckle",np.clip(warm*(1-tip),0,1)); attr(hands,"nailedge",edge)
m=hands.data.materials[0].copy(); m.name=root.name+" hand skin"; hands.data.materials[0]=m; nt_=m.node_tree; n=nt_.nodes; L=nt_.links.new; p=next(x for x in n if x.type=="BSDF_PRINCIPLED"); hs=next(x for x in n if x.type=="HUE_SAT"); hs.inputs["Saturation"].default_value=.84; hs.inputs["Value"].default_value=.93
for x in n:
    if x.type=="ATTRIBUTE" and x.attribute_name=="warm": x.attribute_name="tip"
src=p.inputs["Base Color"].links[0].from_socket
def mixc(fac,a,col,how="MULTIPLY"):
    x=n.new("ShaderNodeMix"); x.data_type="RGBA"; x.blend_type=how; L(fac,x.inputs[0]); L(a,x.inputs[6]); x.inputs[7].default_value=(*col,1); return x.outputs[2]
def at_(nme,k): a=n.new("ShaderNodeAttribute"); a.attribute_name=nme; q=n.new("ShaderNodeMath"); q.operation="MULTIPLY"; L(a.outputs["Fac"],q.inputs[0]); q.inputs[1].default_value=k; return q.outputs[0]
c=mixc(at_("knuckle",.55),src,(.86,.88,.97)); c=mixc(at_("nail",.45),c,(.74,.50,.43),"MIX"); c=mixc(at_("nailedge",.45),c,(.80,.70,.60),"MIX"); L(c,p.inputs["Base Color"]); p.inputs["Subsurface Weight"].default_value=.30; p.inputs["Subsurface Radius"].default_value=(1,.55,.40); p.inputs["Subsurface Scale"].default_value=.0008
for x in n:
    if x.type=="BUMP": x.inputs["Strength"].default_value=.20
bpy.ops.file.pack_all(); bpy.ops.wm.save_as_mainfile(filepath=A[2]); print("HANDWORK saved",flush=True)
