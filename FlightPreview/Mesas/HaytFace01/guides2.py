# Scalp mesh and guide curves for a loose, parted, long hairstyle. Nothing is scattered or dropped: every guide follows a designed surface.
# Eye coordinates in metres: x to the figure's left, y backwards, z up, origin between the eyes. 1 Blender unit = 1.5 m (U).
import bpy, math, numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
C=np.array((0,.095,.015))
def sst(x,a,b): t=np.clip((x-a)/(b-a),0,1); return t*t*(3-2*t)
unit=lambda v: v/np.maximum(np.linalg.norm(v,axis=-1,keepdims=True),1e-9)
def blur(a,n,ax=0):
    for _ in range(n):
        p=np.concatenate([a.take([0],ax),a,a.take([-1],ax)],ax); m=p.shape[ax]; a=(p.take(range(0,m-2),ax)+2*p.take(range(1,m-1),ax)+p.take(range(2,m),ax))/4
    return a
class Head:
    def __init__(s,hco,hf,cco,cf): s.hb=BVHTree.FromPolygons(hco.tolist(),hf); s.cb=BVHTree.FromPolygons(cco.tolist(),cf); s.c0=Vector(C.tolist())
    def skin(s,d):
        o=[]
        for v in unit(d).reshape(-1,3): v=Vector(v.tolist()); h=s.hb.ray_cast(s.c0+v*.2,-v,.2); o.append(.2-h[3] if h[0] is not None else .08)
        return np.array(o).reshape(d.shape[:-1])
    def level(s,f,z): v=Vector((math.sin(f),-math.cos(f),0)); o=Vector((0,.095,z)); h=s.hb.ray_cast(o+v*.2,-v,.2); return np.array(h[0]) if h[0] is not None else np.array(o+v*.07)
# ---------------------------------------------------------------- hairline: distance above it in metres, with an irregular edge
def rag(x,seed): return sum(a*np.sin(x*f+seed*(1.7+k)) for k,(a,f) in enumerate(((.0026,55.),(.0024,131.),(.0017,287.))))
def above(l,cf):
    ph=np.arctan2(np.abs(l[...,0]-0*l[...,0]),-(l[...,1]-.095)); f=lambda p:np.interp(p,cf["hairline_angle"],cf["hairline_height"]); sl=(f(ph+.04)-f(ph-.04))/(.08*.088); return (l[...,2]-f(ph))/np.sqrt(1+sl*sl)+cf.get("rag",1.)*rag(l[...,0]+.6*l[...,2]+.3*l[...,1],cf["seed"])
def density(l,cf): return sst(above(l,cf),0,cf["hairline_fade"])*(1-.42*(1-np.exp(-((l[...,0]-cf["part_x"])/.011)**2)*sst(l[...,2],.045,.065)))      # fullest along the part
# ---------------------------------------------------------------- the hairstyle as two designed sheets, one per side of the part: outer surface P, inner surface I
def sheets(H,cf):
    nu,ns,nz=150,80,110; m=ns+nz; u=np.linspace(0,1,nu); u1=u[:,None]; s=np.linspace(0,1,ns)[None]; PX=cf["part_x"]; FE=cf["edge_angle"][-1]; zend=cf["end_z"]; out=[]
    gx=np.linspace(-.15,.15,46); gz=np.linspace(-.02,zend-.05,90); YB=np.full((46,90),-9.)
    for i,x in enumerate(gx):
        for j,z in enumerate(gz):
            h=H.cb.ray_cast(Vector((x,.7,z)),Vector((0,-1,0)),.68)
            if h[0] is not None: YB[i,j]=h[0][1]
    for _ in range(2): q=np.pad(YB,1,mode="edge"); YB=np.max([q[1+a:47+a,1+b:91+b] for a in(-1,0,1) for b in(-1,0,1)],0)
    def yback(x,z): a=np.clip((x-gx[0])/(gx[1]-gx[0]),0,44.999); b=np.clip((z-gz[0])/(gz[1]-gz[0]),0,88.999); i,j=a.astype(int),b.astype(int); a=a-i; b=b-j; return YB[i,j]*(1-a)*(1-b)+YB[i+1,j]*a*(1-b)+YB[i,j+1]*(1-a)*b+YB[i+1,j+1]*a*b
    for g in (1,-1):
        fr=np.array([H.level(g*f if f>.12 else g*f+(PX/.09)*(1-f/.12),float(np.interp(f,cf["edge_angle"],cf["edge_height"]))) for f in np.linspace(0,FE,ns)]); fr=np.concatenate([fr[:1],blur(fr,12)[1:]]); d0=unit(fr-C); th0=math.acos(d0[0,2])
        th=np.interp(u,(0,.58,1),(th0,cf["crown"]+.12,cf["crown"])); th=blur(th,8); st=unit(np.stack([np.full(nu,PX/.09),-np.sin(th),np.cos(th)],1)); fe=FE+(math.pi-FE)*u; en=np.array([H.level(g*f if f<math.pi-1e-6 else math.pi,-.036) for f in fe]); d1=unit(en-C)
        w=np.arccos(np.clip((st*d1).sum(1),-1,1))[:,None]; D=(np.sin((1-s)*w)[...,None]*st[:,None]+np.sin(s*w)[...,None]*d1[:,None])/np.sin(w)[...,None]; D=unit(D+((1-u)**2)[:,None,None]*(d0-D[0])[None])
        if cf.get("swept"):          # combed back: every strand starts at the hairline and runs back over the head
            f0,f1=cf["swept"]; fs_=f0*(1-u)**.9; sd=unit(np.array([H.level(g*f if f>1e-6 else 0.,float(np.interp(f,cf["hairline_angle"],cf["hairline_height"]))+.002) for f in fs_])-C); sd=unit(blur(sd,4)); fe=f1+(math.pi-f1)*u; d1=unit(np.array([H.level(g*f if f<math.pi-1e-6 else math.pi,-.036) for f in fe])-C); up=(.34+1.25*u)[:,None]*np.stack([g*.62*(1-u),np.full(nu,.10),np.ones(nu)],1); md=unit(unit(sd+d1+1e-6)*(1-u)[:,None]+up); q_=np.linspace(0,1,240)[None,:,None]; B=(1-q_)**2*sd[:,None]+2*q_*(1-q_)*1.35*md[:,None]+q_*q_*d1[:,None]; B=unit(B); l_=np.concatenate([np.zeros((nu,1)),np.cumsum(np.linalg.norm(np.diff(B,axis=1),axis=2),1)],1); D=unit(np.stack([np.stack([np.interp(s[0]*l_[i,-1],l_[i],B[i,:,k]) for k in range(3)],1) for i in range(nu)]))
        r=H.skin(D); q=np.maximum(blur(r,10,1),blur(r,2,1))
        for _ in range(5): p=np.pad(q,1,mode="edge"); q=np.max([p[1+a:1+a+nu,1+b:1+b+ns] for a in(-1,0,1) for b in(-1,0,1)],0)
        q=blur(blur(q,16,0),16,1); q=np.maximum(q,r+.001); q=blur(blur(q,3,0),3,1); q=r+(q-r)*sst(u1,-.06,.11)
        a,b,c=cf["lift"]; vol=(a+(b-a)*sst(s,0,.52)+c*np.sin(np.pi*s))*(.74+.26*sst(u1,0,.18))+.0050*u1*sst(s,.25,.9); top=C+D*(q+vol)[...,None]
        tip=zend+cf["front_shorter"]*(1-u)**1.4; v=np.linspace(0,1,nz+1)[1:]; z0=top[:,-1,2]; Z=z0[:,None]+(tip-z0)[:,None]*v[None]; ph=1.58+(math.pi-1.58)*u
        ax,ay=.099*np.sin(ph)[:,None]**.8,(.104-.124*np.cos(ph))[:,None]; bx=np.interp(-Z,(.10,.18,.28,.42),cf["fall_width"])*((1-u)**.85)[:,None]; by=.165+.030*(1-(1-u1)**2)
        k=sst(-Z,.090,.180); x=ax+(bx-ax)*k; y=ay+(by-ay)*k; k=sst(-Z,.030,.115); tx,ty=np.abs(top[:,-1:,0]),top[:,-1:,1]; x=tx+(x-tx)*k; y=ty+(y-ty)*k
        tk=cf["fall_thickness"]; Tz=(tk[0]+(tk[1]-tk[0])*sst(v[None],.10,.9))*(.40+.60*sst(u1,0,.30)); yb=yback(g*x,Z)+.005+Tz; yb=np.where(-Z>.085,yb,-9); dz=np.diff(Z,axis=1)
        for j in range(nz-2,-1,-1): yb[:,j]=np.maximum(yb[:,j],yb[:,j+1]+1.15*dz[:,j])      # the hair swings out before it reaches the rim of the scarf
        y=blur(np.maximum(y,yb),8,1); y=np.maximum(y,yb-.004)
        for j in range(1,nz): y[:,j]=np.maximum(y[:,j],y[:,j-1]+.22*dz[:,j-1])
        y=blur(blur(y,12,1),6,0); P=np.concatenate([top,np.stack([g*x,y,Z],2)],1); rho=np.hypot(P[...,0],P[...,1]-.10); r2=rho.copy(); dz=np.abs(np.diff(P[...,2],axis=1)); on=(P[...,2]<.035)&(np.arange(m)[None]>ns*.5)
        for j in range(1,m): r2[:,j]=np.where(on[:,j],np.maximum(r2[:,j],r2[:,j-1]-.08*dz[:,j-1]),r2[:,j])
        r2=rho+(blur(blur(r2,24,1),6,0)-rho)*sst(np.arange(m)[None],ns*.62,ns*.85)*(.25+.75*sst(u1,.04,.35)); k=r2/np.maximum(rho,1e-6); P[...,0]*=k; P[...,1]=.10+(P[...,1]-.10)*k
        for _ in range(60): t=P[:,ns-26:ns+44]+0; P[:,ns-25:ns+43]=(t[:,:-2]+2*t[:,1:-1]+t[:,2:])/4
        n=unit(np.cross(np.gradient(P,axis=0),np.gradient(P,axis=1))); o=P-np.stack([P[...,0]*0,np.full(P.shape[:2],.095),np.minimum(P[...,2],.02)],2); n=n*np.sign((n*o).sum(2,keepdims=True)+1e-12); n[:,0]=n[:,1]; k=(sst(u1,.03,.14)+sst(np.arange(m)[None]/m,.36,.5)).clip(0,1)[...,None]; n=unit(blur(blur(unit(unit(P-C)*(1-k)+n*k),5,0),5,1))
        jj=np.arange(m)[None]; tk=cf["fall_thickness"]; T=(tk[0]+(tk[1]-tk[0])*sst(jj,ns+10,m-10))*(.40+.60*sst(u1,0,.30)); I=P-n*T[...,None]; yc=np.where(P[...,2]<-.085,yback(I[...,0],I[...,2])+.0075,-9); yc[:,:ns]=-9; dz=np.diff(P[...,2],axis=1)
        for j in range(m-2,ns,-1): yc[:,j]=np.maximum(yc[:,j],yc[:,j+1]+1.30*dz[:,j])
        yc[:,ns:]=np.maximum(yc[:,ns:],blur(yc[:,ns:],3,1)); I[...,1]=np.maximum(I[...,1],np.minimum(yc,P[...,1]-.004)); k=sst(np.arange(ns),ns-18,ns-1)[None,:,None]; I[:,:ns]=(C+D*(r+.0006)[...,None])*(1-k)+I[:,:ns]*k
        for _ in range(12): t=I[:,ns-24:ns+24]+0; I[:,ns-23:ns+23]=(t[:,:-2]+2*t[:,1:-1]+t[:,2:])/4
        L=np.concatenate([np.zeros((nu,1)),np.cumsum(np.linalg.norm(np.diff(P,axis=1),axis=2),1)],1); out.append(dict(yback=yback,g=g,P=P,I=I,N=n,L=L,D=D,ns=ns,m=m,nu=nu))
    return out
class Front:
    """hair that falls forward: past the ear, over the front of the shoulder and down the chest, always in front of the clothes"""
    def __init__(s,H,cf,g):
        s.f=cf["front_fall"]; s.g=g; s.x=np.linspace(.02,.26,42); s.z=np.linspace(-.03,-.70,130); Y=np.full((42,130),.3)
        for i,x in enumerate(s.x):
            for j,z in enumerate(s.z):
                h=H.cb.ray_cast(Vector((g*x,-.8,float(z))),Vector((0,1,0)),1.1)
                if h[0] is not None: Y[i,j]=h[0][1]
        for _ in range(2): q=np.pad(Y,1,mode="edge"); Y=np.min([q[1+a:43+a,1+b:131+b] for a in(-1,0,1) for b in(-1,0,1)],0)
        dz=s.z[0]-s.z[1]
        for j in range(128,-1,-1): Y[:,j]=np.minimum(Y[:,j],Y[:,j+1]+1.05*dz)          # swings forward before it reaches the shoulder
        s.Y=blur(blur(Y,3,0),3,1); s.Y=np.minimum(s.Y,Y+.002)
    def y(s,x,z): a=np.clip((np.abs(x)-s.x[0])/(s.x[1]-s.x[0]),0,40.999); b=np.clip((s.z[0]-z)/(s.z[0]-s.z[1]),0,128.999); i,j=np.asarray(a).astype(int),np.asarray(b).astype(int); a=a-i; b=b-j; return s.Y[i,j]*(1-a)*(1-b)+s.Y[i+1,j]*a*(1-b)+s.Y[i,j+1]*(1-a)*b+s.Y[i+1,j+1]*a*b
    def lay(s,P,on,lock,h,rng,uc):
        z=P[...,2]; mz=-z; k=sst(mz,-.050,.085)*on[:,None]; nk=lock.max()+1; cx=rng.uniform(-1,1,nk)[lock][:,None]; own=rng.normal(0,.0075,len(P))[:,None]; X=np.interp(mz,(-.05,.03,.12,.20,.30,.45),s.f["x"])+cx*np.interp(mz,(0,.12,.30),(.004,.020,.034))+own; ys=np.interp(mz,(-.05,.03,.12,.20),(.050,.030,.004,-.030))+.012*rng.uniform(-1,1,nk)[lock][:,None]+s.f.get("back",0.)*np.clip(uc[lock]/s.f["reach"],0,1)[:,None]**1.3*(1-sst(mz,.10,.19)); Yt=np.minimum(ys,s.y(X,z)-.004-s.f["depth"]*h); Q=P.copy(); Q[...,0]=P[...,0]*(1-k)+s.g*X*k; Q[...,1]=P[...,1]*(1-k)+Yt*k; return Q
def grid(S,X,u,j):
    a=np.clip(u,0,1)*(S["nu"]-1); i=np.minimum(a.astype(int),S["nu"]-2); a=a-i; b=np.clip(j,0,S["m"]-1.001); k=b.astype(int); b=b-k; e=(...,None) if X.ndim==3 else (...,); a=a[e]; b=b[e]; return X[i,k]*(1-a)*(1-b)+X[i+1,k]*a*(1-b)+X[i,k+1]*(1-a)*b+X[i+1,k+1]*a*b
# ---------------------------------------------------------------- scalp: even quads, one flat UV map, two islands so nothing is ever averaged across the part
def scalp(H,cf,K,root,col,W,U):
    PX=cf["part_x"]; a=unit(np.array((PX/.09,.52,.85))); e1=unit(np.array((1.,0,0))-a*a[0]); e2=np.cross(a,e1); h=.052; n=34; V=[];F=[];UV=[];side=[]; base=0; PD=[]
    for g in(1,-1):
        A,B=np.meshgrid(np.arange(0,n+1)*h*g,np.arange(-n,n+1)*h,indexing="ij"); r=np.hypot(A,B); ok=r<1.80; th=2*np.arcsin(np.minimum(r/2,.999)); sr=np.sin(th)/np.maximum(r,1e-9); d=np.cos(th)[...,None]*a+(sr*A)[...,None]*e1+(sr*B)[...,None]*e2; d[...,0]+=(PX/.09-np.cos(th)*a[0])*np.exp(-(A/.55)**2); d=unit(d)      # the first column runs exactly along the part
        rr=H.skin(d); rr=np.minimum(rr,blur(blur(rr,2,0),2,1)+.002); p=C+d*(rr-.0008)[...,None]; dn=density(p,cf)*ok; nb=lambda x:np.max([np.pad(x,1)[1+i:1+i+x.shape[0],1+j:1+j+x.shape[1]] for i in(-1,0,1) for j in(-1,0,1)],0); keep=nb(dn)>0; id_=np.full(A.shape,-1); id_[keep]=np.arange(keep.sum())+base
        q=np.stack([id_[:-1,:-1],id_[1:,:-1],id_[1:,1:],id_[:-1,1:]],-1).reshape(-1,4); q=q[(q>=0).all(1)]; q=q if g>0 else q[:,::-1]; F+=q.tolist(); V.append(p[keep]); UV.append(np.stack([.5+(A+g*.02)[keep]/3.8,.5+B[keep]/3.8],1)); side.append(np.full(keep.sum(),g)); PD.append(dn[keep]); base+=keep.sum()
    V=np.concatenate(V); UV=np.concatenate(UV); side=np.concatenate(side); dn=np.concatenate(PD); me=bpy.data.meshes.new(f"{K} | scalp"); me.from_pydata((W(V)/U).tolist(),[],F); uv=me.uv_layers.new(name="ScalpUV"); lv=np.empty(len(me.loops),int); me.loops.foreach_get("vertex_index",lv); uv.data.foreach_set("uv",UV[lv].astype("f").ravel())
    ab=above(V,cf); ph=np.arctan2(np.abs(V[:,0]),-(V[:,1]-.095)); reg=np.select([np.abs(V[:,0]-PX)<.006,(ab<.018)&(ph<.62),(ab<.018)&(ph<1.4),(ab<.03)&(ph>2.1),V[:,2]>.085,ph<2.1],[5,0,1,4,3,2],3)
    for nme,val in(("density",dn),("length",np.interp(ph,(0,1.3,3.14),(.9,.95,1.))),("clump",.6+.4*sst(ab,0,.03)),("frizz",1-.6*sst(ab,0,.05))): me.attributes.new(nme,"FLOAT","POINT").data.foreach_set("value",val.astype("f"))
    me.attributes.new("side","INT","POINT").data.foreach_set("value",side.astype("i")); me.attributes.new("region","INT","POINT").data.foreach_set("value",reg.astype("i")); o=bpy.data.objects.new(f"{K} | scalp",me); o.parent=root; col.objects.link(o); o.hide_render=True; return o,V,UV,side,dn,F
# ---------------------------------------------------------------- guides
def build(H,cf,K,root,col,W,U):
    rng=np.random.default_rng(cf["seed"]); SH=sheets(H,cf); EX=[]
    for A,B in((SH[0],SH[1]),(SH[1],SH[0])): E=dict(A); E.update({k:np.concatenate([A[k],B[k][::-1][1:]]) for k in("P","I","N","L")}); E["nu"]=2*A["nu"]-1; EX.append(E)      # past the middle of the back a lock may cross to the other side
    ob,V,UV,side,dn,F=scalp(H,cf,K,root,col,W,U); F=np.array(F); FR=[];FT={}; G=[];GU=[];LK=[];info=[]; nl=0; M=cf["guide_points"]
    fc=V[F].mean(1); fu=UV[F].mean(1); fd=dn[F].mean(1); fs=side[F[:,0]]
    for S,E in zip(SH,EX):
        i=np.nonzero((fs==S["g"])&(fd>.10))[0]; near=i[np.abs(fc[i,0]-cf["part_x"])<.0042]; near=near[np.argsort(fc[near,1])]; pick=[near[k] for k in np.unique(np.linspace(0,len(near)-1,cf["part_guides"]).round().astype(int))]; d=np.min([np.linalg.norm(fc[i]-fc[k],axis=1) for k in pick],0)          # evenly spread roots
        for _ in range(cf["guides_per_side"]-len(pick)): k=i[np.argmax(d)]; pick.append(k); d=np.minimum(d,np.linalg.norm(fc[i]-fc[k],axis=1))
        pick=np.array(pick); R=fc[pick]; n=len(R); g=S["g"]; D=np.concatenate([S["D"],unit(S["P"][:,S["ns"]:S["ns"]+16]-C)],1); us=np.linspace(0,1,S["nu"])
        u0=np.empty(n); j0=np.empty(n)
        for a,x in enumerate(unit(R-C)): q=((D-x)**2).sum(2); b=np.unravel_index(np.argmin(q),q.shape); u0[a]=us[b[0]]; j0[a]=b[1]
        L0=grid(S,S["L"],u0,j0); Lr=grid(S,S["L"],u0,np.full(n,S["ns"]+6.)); rank=np.clip(L0/Lr,0,1)
        # large locks: seeds spread over the roots, wider at the back, narrower round the face
        nk=cf["locks_per_side"]; X=np.stack([u0*.30,L0*1.15],1); sd=[int(np.argmin(u0+rank))]; d=np.linalg.norm(X-X[sd[0]],axis=1)
        for _ in range(nk-1): k=int(np.argmax(d*rng.uniform(.72,1,n))); sd.append(k); d=np.minimum(d,np.linalg.norm(X-X[k],axis=1))
        lk=np.argmin(((X[:,None]-X[sd][None])**2).sum(2)*rng.uniform(.75,1.3,nk)[None],1); uc=np.array([u0[lk==k].mean() if (lk==k).any() else .5 for k in range(nk)]); rc=np.array([rank[lk==k].mean() if (lk==k).any() else .5 for k in range(nk)])
        dr=rng.uniform(-1,1,nk)*cf["lock_drift"]*sst(uc,.02,.2)+rng.uniform(-.5,1,nk)*cf["back_crossing"]*sst(uc,.62,.85)+cf["sweep_back"]*(1-sst(uc,0,.35)); hp=rng.uniform(-1,1,nk)*cf["lock_depth"]; ln=1-rng.uniform(*cf["lock_length_variation"],nk)-.05*rc; ln[[k for k in np.argsort(uc+.9*rc) if (lk==k).any()][:cf["loose_front"]]]*=.62; pf=rng.uniform(0,6.28,nk); wl=rng.uniform(.85,1.2,nk)*cf["wave_length"]; wa=rng.uniform(.55,1.25,nk)*cf["wave_amount"]; tw=rng.uniform(-1,1,nk); pull=rng.uniform(.75,1.1,nk)*cf["lock_tightness"]
        t=np.linspace(0,1,M)[None]; t=t**1.12; Lt=S["L"][:, -1]; Le=np.interp(u0,us,Lt); L=L0[:,None]+(Le*ln[lk]*(1-rng.uniform(0,.05,n))-L0)[:,None]*t; ls=L-L0[:,None]
        c=(pull[lk][:,None]*sst(ls,.05,.30)); u=u0[:,None]+(uc[lk]-u0)[:,None]*c+dr[lk][:,None]*sst(ls,.02,.26); u=np.clip(np.where(u<.004,.004+(.004-u)*.3,u),0,1.35); ue=u/2; S0=S; S=E
        # depth in the mass: hair rooted near the part lies on top, hair rooted lower lies under it
        LrT=grid(S,S["L"],ue,np.full(u.shape,S["ns"]+6.)); rk=rank[:,None]+(rc[lk]-rank)[:,None]*c*.8; q0=np.clip(1-L0[:,None]/np.maximum(L,1e-4),0,1)**cf["root_rise"]; h=np.minimum(np.where(L<LrT,q0,1-rk),q0); rel=u-u0[:,None]*0-uc[lk][:,None]; h=np.clip(h*cf["layer_fill"]+(1-cf["layer_fill"])*sst(ls,0,.05),0,1)
        J=np.empty(L.shape); ii=np.clip((ue*(S["nu"]-1)).round().astype(int),0,S["nu"]-1)
        for a in range(n):
            for b in range(M): J[a,b]=np.interp(L[a,b],S["L"][ii[a,b]],np.arange(S["m"]))
        O=grid(S,S["P"],ue,J); I=grid(S,S["I"],ue,J); Nn=grid(S,S["N"],ue,J); Pp=I+(O-I)*h[...,None]; fr_=np.zeros(n,bool)
        if cf.get("front_fall"): ff=Front(H,cf,g); pk=[k for k in np.argsort(uc) if (lk==k).any() and uc[k]<cf["front_fall"]["reach"]]; pk=[k for q_,k in enumerate(pk) if (q_*cf["front_fall"]["share"])%1<cf["front_fall"]["share"]-1e-9]; fr_=np.isin(lk,pk); Pp=ff.lay(Pp,fr_,lk,h,rng,uc); FT[g]=ff
        FR.append(fr_); T=unit(np.gradient(Pp,axis=1)); B=unit(np.cross(Nn,T))
        am=(wa[lk][:,None]*sst(ls,.07,.24)); ph=2*np.pi*ls/wl[lk][:,None]+pf[lk][:,None]; Pp=Pp+B*(am*np.sin(ph))[...,None]+Nn*(am*.45*np.sin(ph+1.3)+hp[lk][:,None]*sst(ls,.05,.16)+cf["lock_round"]*(1-np.clip(np.abs(rel)/.05,0,1)**2)*sst(ls,.04,.14))[...,None]
        fl=[k for k in np.argsort(uc+.9*rc) if (lk==k).any()][:cf["loose_front"]]          # loose pieces by the face: shorter, swinging a little forward
        for q,k in enumerate(fl):
            on=lk==k; s_=sst(ls[on],.05,.20); Pp[on]=Pp[on]+s_[...,None]*np.array((g*(.006+.004*q),-.020-.006*q,0))+(np.sin(2*np.pi*ls[on]/.12+q)*.007*s_)[...,None]*np.array((g,.4,0))
        Pp=Pp+(R-Pp[:,0])[:,None]*np.exp(-ls/.016)[...,None]; G.append(Pp); GU.append(fu[pick]); LK.append(lk+nl); nl+=nk
    G=np.concatenate(G); GU=np.concatenate(GU); LK=np.concatenate(LK); FR=np.concatenate(FR); GS=np.where(np.arange(len(G))<len(G)//2,SH[0]["g"],SH[1]["g"])
    for b_ in range(2,G.shape[1]):          # a guide never jumps: past the end of the sheet it simply goes on
        far=np.linalg.norm(G[:,b_]-G[:,b_-1],axis=1)>.055; G[far,b_]=G[far,b_-1]+(G[far,b_-1]-G[far,b_-2])*.8
    if cf.get("tidy"):          # short hair under a hood: a guide that climbs off the head or runs far too long takes the shape of its nearest good neighbour
        R0=G[:,0].copy(); zt=G[:,:,2].max(1); lg=np.linalg.norm(np.diff(G,axis=1),axis=2).sum(1); bad=(zt>.138)|(lg>cf["tidy"])|((R0[:,2]<.0)&(R0[:,1]>.10)&(zt>R0[:,2]+.02)); ok_=np.nonzero(~bad)[0]
        for a in np.nonzero(bad)[0]: k=ok_[np.argmin(np.linalg.norm(R0[ok_]-R0[a],axis=1))]; G[a]=R0[a]+(G[k]-R0[k])
        print("GUIDES tidied",int(bad.sum()),flush=True)
    if cf.get("cut"):          # a barber's cut: longest on top at the front, short at the sides and the back
        zz,ll=cf["cut"]; ck=rng.uniform(.86,1.08,LK.max()+1)[LK]
        for a in range(len(G)): s_=np.r_[0,np.cumsum(np.linalg.norm(np.diff(G[a],axis=0),axis=1))]; to=min(s_[-1],float(np.interp(G[a,0,2],zz,ll))*ck[a]); q=np.linspace(0,to,G.shape[1]); G[a]=np.stack([np.interp(q,s_,G[a,:,k]) for k in range(3)],1)
    # nothing may pass through the head, the ears, the neck or the scarf
    push=0; yb_=SH[0]["yback"]
    for it in range(3):
        mv=np.zeros(G.shape)
        for a in range(len(G)):
            for b in range(1,G.shape[1]):
                p=Vector(G[a,b].tolist()); want=.0016+.0040*min(1,b/3)
                if FR[a] and p.z<-.10: p.y=min(p.y,float(FT[GS[a]].y(np.array(p.x),np.array(p.z)))-.004-.0015*min(1,b/3))
                elif p.z<-.085 and not FR[a]: y_=float(yb_(np.array(p.x),np.array(p.z)))+.005+.0015*min(1,b/3); push+=(it==0 and p.y<y_); p.y=max(p.y,y_)
                for T_ in((H.hb,) if p.z>-.12 else ()):
                    q,nn,_,ds=T_.find_nearest(p,.035)
                    if q is None: continue
                    sd=(p-q).dot(nn)
                    if sd<want: p=p+nn*(want-sd); push+=it==0
                mv[a,b]=np.array(p)-G[a,b]
        G=G+mv; s=G[:,1:-1]+0; s=(G[:,:-2]+2*G[:,1:-1]+G[:,2:])/4; G[:,2:-1]=G[:,2:-1]*.35+s[:,1:]*.65 if it<2 else G[:,2:-1]
    inside=0
    for x in G[~FR][:,2:].reshape(-1,3):
        p=Vector(x.tolist())
        q,nn,_,ds=H.hb.find_nearest(p,.02); inside+=(q is not None and (p-q).dot(nn)<-.0005 and p.z>-.12) or (p.z<-.085 and p.y<float(yb_(np.array(p.x),np.array(p.z)))-.008)
    ang=np.degrees(np.arcsin(np.clip([(unit(G[a,2]-G[a,0])@unit(G[a,0]-C)) for a in range(len(G))],-1,1))); le=np.linalg.norm(np.diff(G,axis=1),axis=2).sum(1)
    print("GUIDES",len(G),"points",M,"locks",nl,"| pushed",push,"still inside",inside,"| root angle deg median",round(float(np.median(ang)),1),"p10-p90",np.percentile(ang,(10,90)).round(1).tolist(),"| length m",le.min().round(3),le.max().round(3),"| scalp quads",len(F),flush=True)
    cu=bpy.data.hair_curves.new(f"{K} | guides"); cu.add_curves([M]*len(G)); cu.attributes["position"].data.foreach_set("vector",(W(G)/U).astype("f").ravel()); r=cu.attributes.get("radius") or cu.attributes.new("radius","FLOAT","POINT"); r.data.foreach_set("value",np.tile(np.linspace(.0011,.0006,M)/U,len(G)).astype("f"))
    cu.attributes.new("surface_uv_coordinate","FLOAT2","CURVE").data.foreach_set("vector",GU.astype("f").ravel()); cu.attributes.new("lock","INT","CURVE").data.foreach_set("value",LK.astype("i")); cu.surface=ob; cu.surface_uv_map="ScalpUV"
    go=bpy.data.objects.new(f"{K} | guides",cu); go.parent=root; col.objects.link(go); go.hide_render=True; return ob,go,G,V,dn,SH

