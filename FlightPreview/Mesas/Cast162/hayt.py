# Hayt's Guild uniform in white, tan and old gold, tailored over the real body. Same design as before: high collar, tan chest piece, sash with clasp, open coat, cuffs, tall boots, long cape.
# blender -b --factory-startup BODY.blend --python hayt.py -- WORKDIR OUT.blend [skirt|cape|all]
import bpy, sys, os, math, numpy as np
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); import kit as K, cloths as C; from kit import *; from boots import boot
WD,OUT,ST=sys.argv[sys.argv.index("--")+1:][:3]; b=D.objects["body"]; rig=D.objects["rig"]; sc.frame_set(40); BP=lambda n:np.array(rig.pose.bones[n].head); BT_=lambda n:np.array(rig.pose.bones[n].tail)
bi=b.vertex_groups["body"].index; vg={g.index:g.name for g in b.vertex_groups}; bones={x.name for x in rig.data.bones}; inb=np.array([any(g.group==bi for g in v.groups) for v in b.data.vertices]); dom=np.array([max(((g.weight,vg[g.group]) for g in v.groups if vg[g.group] in bones),default=(0,""))[1] for v in b.data.vertices]); bv,bf=posed(b); bf=[f for f in bf if all(inb[i] for i in f)]
hands=np.array([d.startswith(("hand","index","middle","ring","pinky","thumb")) for d in dom]); body=tree((bv,bf))
def load(n,mat=None): N=np.load(f"{WD}/{n}.npz"); o=mesh(n.split("_")[-1],N["v"],[*map(tuple,N["f"]),*map(tuple,N["f3"])],mat); return o,N["rest"]
white=C.fabric("Hayt | white Guild wool",(.80,.775,.725),thread=.0013,twill=True); tan=C.fabric("Hayt | tan Guild cloth",(.40,.245,.125),thread=.0016); kid=C.leather("Hayt | white kid leather",(.74,.70,.63),.44); tanl=C.leather("Hayt | tan leather",(.335,.185,.088),.46); solem=C.leather("Hayt | sole leather",(.13,.072,.036),.6); au=C.gold()
coat,RC=load("Hayt_coat"); trou,RT=load("Hayt_trousers")
TOR0=np.abs(RC[:,0])<.235; RAW=(co(coat).copy(),faces(coat)); TOR=lambda o:(RAW[0],[f for f in RAW[1] if all(TOR0[i] for i in f)])          # the coat without its sleeves
# ---------------------------------------------------------------- skirt of the coat: cut wide, hangs from the waist, opens below the clasp
if ST=="skirt":
    T=tree(TOR(coat),(co(trou),faces(trou))); L=Limb(T,[(0,.005,.86),(0,.0,1.0),(0,-.006,1.20)],.40,nt=70,nf=120,smooth=5,hull=2); nr,nc=76,236; zt=1.165; ln=.655; s=np.linspace(0,ln,nr); o0=math.radians(9); lap=math.radians(12); f=np.linspace(o0-lap,o0+2*math.pi+lap,nc); q=np.mod(f-o0+math.pi,2*math.pi)-math.pi; fl=np.tan(np.radians(12.+14.*sst(np.abs(q),.4,1.5))); P=np.empty((nr,nc,3)); hem=np.zeros((nr,nc)); u=(np.arange(nc)/(nc-1))
    prof=np.array([[np.linalg.norm((L.at(z-.86,g)-np.array((0,0,z)))[:2]) for g in f] for z in np.linspace(1.165,.86,32)]); Zp=np.linspace(1.165,.86,32)
    top=prof[0]+.004; cone=top[None]+s[:,None]*fl[None]; z=zt-s*.985; body_=np.array([np.interp(-z,-Zp,prof[:,j]) for j in range(nc)]).T+.007; r=np.maximum(cone,body_); r=np.maximum.accumulate(r,0); lapz=.0055*(1-sst(u,.0,.10)); r=r+lapz[None]
    P[...,0]=np.sin(f)[None]*r; P[...,1]=-np.cos(f)[None]*r-.002; P[...,2]=z[:,None]; W=np.concatenate([np.zeros((nr,1)),np.cumsum(np.linalg.norm(np.diff(P,axis=1),axis=2),1)],1); o=grid("skirt",P); c=b.copy(); c.data=b.data.copy(); c.name="legs"; sc.collection.objects.link(c); drop(c,~inb|hands|np.isin(dom,("head","neck_01"))); bake(c); collide(c,.004,8); collide(trou,.003,8); pin=(1-sst(np.repeat(s,nc),.045,.065)); sim(o,58,K.WOOL|dict(bend=2.2,tension=22),pin,quality=7,dist=.004,shrink=-.004,log="Hayt")
    np.savez(f"{WD}/Hayt_skirt.npz",v=co(o),rest=np.c_[W.ravel(),np.repeat(s,nc),np.zeros(nr*nc)],f=gridf(nr,nc),f3=np.zeros((0,3),int),shape=(nr,nc)); print("HAYT skirt done",flush=True); sys.exit()
def bands(s,r,col,rough):
    """one broad and one fine band of gold thread above the hem"""
    h=s.attr("hem"); on=lambda c_,w:s.math("SUBTRACT",1.,s.step(s.math("ABSOLUTE",s.math("SUBTRACT",h,c_)),w,w+.0007)); m=s.math("MAXIMUM",on(.0480,.0075),on(.0650,.0020)); s.bump(m,.0010,.9); return s.mix(m,col,s.worn((.60,.345,.095),.55,1.25,.15,r)),s.math("ADD",rough,s.math("MULTIPLY",m,.46-rough)),s.math("MULTIPLY",m,.80)
# ---------------------------------------------------------------- finished cloth of the body and hard pieces on it
def fin(o,rest,mat,seam=None,t=.0024,dust=None,folds=None,n=1):
    setrest(o,rest); [attr(o,n_,np.asarray(v_).ravel()) for n_,v_ in zip(("seam","seam2","seam3","seam4"),seam or ())]; attr(o,"dust",np.zeros(len(rest)) if dust is None else dust); o.data.materials.append(mat); sub(o,n)
    if folds is not None: q=co(o); put(o,q+normals(o)*folds(q)[:,None])
    return thick(o,t) if t else o
nk0=BP("neck_01"); x,y,z=RC.T; ax=np.abs(x); bk_=sst(y,-.03,.02); seams=(ax-(.066+.050*sst(z,1.16,1.50))*bk_-(.082+.036*sst(z,1.16,1.42))*(1-bk_),x-.4*sst(-y,0,.05),y+.012+.4*sst(ax-(.186+.16*np.clip(1.50-z,-.6,.4)),0,.01),ax-(.186+.16*np.clip(1.50-z,-.6,.4)))
from boots import ridge
def armfold(p):          # soft folds where the arm bends and below the shoulder
    a=np.zeros(len(p))
    for sf in("_l","_r"):
        e,w,s_=BP("lowerarm"+sf),BP("hand"+sf),BP("upperarm"+sf); d1=np.linalg.norm(p-e,axis=1); a+=np.exp(-(d1/.095)**2)*.0042; t=(p-e)@(w-e)/((w-e)@(w-e)); r=np.linalg.norm(p-e-np.outer(np.clip(t,-1,1),w-e),axis=1); a+=np.where((r<.09)&(t>0),.0026*sst(t,.05,.3)*(1-sst(t,.72,.85)),0)
    a+=.0016*np.exp(-((p[:,2]-1.22)/.07)**2)*(np.abs(p[:,0])<.24); return a*(ridge(p*np.array((13.,13.,34.)),4)*.75+ridge(p*np.array((27.,27.,60.)),6)*.25)
cp_=co(coat); gone=(cp_[:,1]<nk0[1]-.02)&(cp_[:,2]>1.548)&(np.abs(cp_[:,0])<.075); RC=RC[~gone]; seams=tuple(q_[~gone] for q_ in seams); drop(coat,gone); fin(coat,RC,white,seams,folds=armfold); coat.name="coat"
fin(trou,RT,tan,(RT[:,1],),t=0); trou.name="trousers"
N=dict(np.load(f"{WD}/Hayt_skirt.npz")); nr,nc=N["shape"]; sk=grid("coat skirt",N["v"].reshape(nr,nc,3)); s_=N["rest"][:,1].reshape(nr,nc); w_=N["rest"][:,0].reshape(nr,nc); edge=np.minimum(np.minimum(w_,w_[:,-1:]-w_),s_[-1,0]-s_); wn=w_/w_[:,-1:]; attr(sk,"hem",(s_[-1,0]-s_).ravel()); fin(sk,N["rest"],C.fabric("Hayt | white Guild wool with gold hem bands",(.80,.775,.725),thread=.0013,twill=True,depth=.00008,extra=bands),[edge-.021]+[(wn-k)*w_[:,-1:] for k in(.245,.5,.755)],t=.0030,dust=(.55*sst(s_,.40,.655)).ravel())
P=N["v"].reshape(nr,nc,3); path=np.concatenate([P[6:,0],P[-1,1:-1],P[6:,-1][::-1]]); path=resample(path,.005); NT=of(sk); nn=np.array([(lambda h:h[1][:] if h[0] is not None else (0,0,1))(NT.find_nearest(Vector(p.tolist()),.05)) for p in path]); tube("coat hem edge",path+blur(nn,3)*.0008,.0030,au,seg=8)
CT=of(coat,sk,trou)
# diagonal closing with gold piping
def front(xs,zs,T=None): return np.array([(lambda h:np.array(h[0])+np.array(h[1])*.0012 if h[0] is not None else np.array((x_,-.1,z_)))((T or CT).ray_cast(Vector((float(x_),-.7,float(z_))),Vector((0,1,0)),1.)) for x_,z_ in zip(xs,zs)])
t=np.linspace(0,1,60); q=front(.104-.062*t,1.345-.185*t); tube("coat piping",resample(blur(q,4),.005),.0032,au,seg=8)
# ---------------------------------------------------------------- collars
nk,hd=BP("neck_01"),BP("head"); axn=unit(hd-nk); base=nk-axn*.055; NL=Limb(tree((bv,[f for f in bf if all(dom[i] in("neck_01","spine_03","head") for i in f)])),[base,nk,nk+axn*.10],.20,nt=60,nf=96,smooth=4,hull=1)
def collar(name,t0f,t1f,hf,f0,f1,mat,tk,m=30,n=200,base=False):
    F=np.linspace(f0,f1,n); T=np.linspace(0,1,m)[:,None]; TT=t0f(F)[None]*(1-T)+t1f(F)[None]*T; FF=np.broadcast_to(F,TT.shape); P=NL.at(TT,FF,hf(T,FF)); o=(name,);
    if base:          # sewn on: the foot of the collar grows out of the coat
        bt=tree(RAW); q=P[0]; q=np.array([bt.find_nearest(Vector(p.tolist()),.2)[0][:] for p in q]); q=blur(q,14); hh=[bt.find_nearest(Vector((p-axn*.010).tolist()),.2) for p in q]; q=blur(np.array([np.array(x[0])+np.array(x[1])*.0030 for x in hh]),8); k=sst(T,0,.42)[...,None]; P=q[None]*(1-k)+P*k
    o=grid(name,P,mat); setrest(o,np.stack([FF*.075,TT,TT*0],-1).reshape(-1,3)); [attr(o,n_,v_) for n_,v_ in((("seam",np.minimum.reduce([np.broadcast_to((1-T)*.07,TT.shape),(FF-f0)*.08,(f1-FF)*.08]).ravel()-.012),) if name!="inner collar" else ())]; thick(o,tk,offset=1.); return P,F
front_=lambda F:np.exp(-(np.minimum(F,2*math.pi-F)/.75)**2)
collar("inner collar",lambda F:.040-.036*front_(F),lambda F:.112+.012*sst(np.abs(F-math.pi),2.,0)*0-.012*front_(F)+.0*F,lambda T,F:.0042+.010*(1-sst(T,0,.30))+.0014*np.sin(T*math.pi*9)**2*sst(T,.25,.4),0,2*math.pi,tan,.002)
g_=math.radians(17); P,F=collar("standing collar",lambda F:.004+.004*front_(F),lambda F:.103-.026*front_(F),lambda T,F:.0135+.020*T**1.5+.0*T,g_,2*math.pi-g_,white,.0045,base=True); tube("collar seam cord",resample(blur(P[1],4),.004),.0021,au,seg=8);
rim=np.concatenate([P[:,0],P[-1,1:-1],P[:,-1][::-1]]); tube("collar edge",resample(rim,.004)+0,.0032,au,seg=8)
YT=tree(RAW,*[(co(D.objects[n_]),faces(D.objects[n_])) for n_ in('inner collar','standing collar')])          # the chest piece lies over the coat and over the foot of the collar
# chest piece: ribbed tan cloth, padded, pointed below
nu,nv=230,190; u=np.linspace(-1,1,nu); xw=.168; X=u*xw; zb=1.300+.118*np.abs(u)**.92-.004*np.cos(u*3.1); zt_=1.553+.036*sst(np.abs(X),.022,.095)-.25*np.clip(np.abs(X)-.115,0,1); v=np.linspace(0,1,nv)[:,None]; Z=zt_*(1-v)+zb*v; gx,gz=np.meshgrid(np.linspace(-.19,.19,58),np.linspace(1.27,1.60,54)); Y=front(gx.ravel(),gz.ravel(),YT).reshape(54,58,3)[...,1]; Yn=Y.copy();
for _ in range(1): p_=np.pad(Yn,1,mode="edge"); Yn=np.min([p_[1+a:55+a,1+c:59+c] for a in(-1,0,1) for c in(-1,0,1)],0)
Y=blur(blur(Yn,3,0),3,1); yy=look(Y,(Z-1.27)/.33*53,(np.broadcast_to(X,Z.shape)+.19)/.38*57); de=np.minimum.reduce([(1-np.abs(np.broadcast_to(u,Z.shape)))*xw,(zt_-Z),(Z-zb)*.8]); pad=.0035+.0060*sst(de,0,.016); rib=np.abs(np.sin(np.pi*np.broadcast_to(X,Z.shape)/.0105))**.6; pad=pad+.0016*rib*sst(de,.013,.017); Pp=np.stack([np.broadcast_to(X,Z.shape),yy-pad,Z],-1); yoke_P=Pp; yoke_N=unit(blur(blur(unit(np.cross(np.gradient(Pp,axis=1),np.gradient(Pp,axis=0))),12,0),12,1)); yoke_N=yoke_N*np.sign(-yoke_N[...,1:2]); yk=grid("yoke",Pp,None,flip=True); rr=np.stack([np.broadcast_to(X,Z.shape),Z,Z*0],-1).reshape(-1,3); fin(yk,rr,tan,(de-.0135,),t=.004,n=0); bd=np.concatenate([Pp[:,0],Pp[-1,1:-1],Pp[:,-1][::-1],Pp[0,1:-1][::-1]]); tube("yoke edge",resample(bd,.005)+np.array((0,-.0006,0)),.0034,au,closed=True,seg=8)
# padded shoulder boards: ribbed tan cloth with a gold edge and the Guild disc
RT_=tree(RAW)
for g,sf in((1,"_l"),(-1,"_r")):
    sh=BP("upperarm"+sf); O=sh+np.array((-g*.055,.004,-.045)); nt,nv_=150,90; t=np.linspace(0,1,nt)[:,None]; v=np.linspace(-1,1,nv_)[None]; w=.040+.009*t; aa=np.radians(-37+(97-13*np.abs(v)**3)*t); y=v*w; RR=np.empty((nt,nv_)); Dv=np.stack([g*np.sin(aa),aa*0,np.cos(aa)],-1)
    for i in range(nt):
        for j in range(nv_):
            q=O+np.array((0,y[i,j],0)); h=RT_.ray_cast(Vector((q+Dv[i,j]*.26).tolist()),Vector((-Dv[i,j]).tolist()),.26); RR[i,j]=.26-h[3] if h[0] is not None else np.nan
    RR=np.where(np.isnan(RR),np.nanmedian(RR),RR); RR=blur(blur(RR,14,0),14,1); Pb=O+np.stack([y*0,y,y*0],-1)+Dv*RR[...,None]; nn=unit(np.cross(np.gradient(Pb,axis=0),np.gradient(Pb,axis=1))); nn*=np.sign((nn*Dv).sum(-1,keepdims=True)); ln_=np.concatenate([np.zeros((1,nv_)),np.cumsum(np.linalg.norm(np.diff(Pb,axis=0),axis=2),0)],0); de=np.minimum.reduce([(1-np.abs(np.broadcast_to(v,y.shape)))*w,ln_,ln_[-1:]-ln_]); pad=.0040+.0062*sst(de,0,.013)+.0014*np.abs(np.sin(np.pi*y/.0098))**.6*sst(de,.0105,.0145); Pp=Pb+nn*pad[...,None]; o=grid(f"shoulder board {g}",Pp,None,flip=g<0); fin(o,np.stack([y,ln_,y*0],-1).reshape(-1,3),tan,(de-.0110,),t=.0045,n=0); bd=np.concatenate([Pp[:,0],Pp[-1,1:-1],Pp[:,-1][::-1],Pp[0,1:-1][::-1]]); tube(f"shoulder board edge {g}",resample(bd,.004),.0030,au,closed=True,seg=8)
YN=yoke_N; YP=yoke_P
for g in(1,-1):          # the gold discs fasten the upper corners of the chest piece
    d_=np.linalg.norm(YP[...,[0,2]]-np.array((g*.1475,1.5630)),axis=2); i,j=np.unravel_index(np.argmin(d_),d_.shape); p=YP[i,j]; n=YN[i,j]; t1_=unit(np.cross(n,(0,0,1.))); t2_=np.cross(n,t1_); prof=[(0,.0088),(.005,.0087),(.0065,.0071),(.0085,.0065),(.0105,.0077),(.0125,.0077),(.0145,.0053),(.0185,.0049),(.0205,.0039),(.0215,.0013),(.0215,-.006)]; th=np.arange(64)/64*2*math.pi; grid(f"chest disc {g}",np.array([[p+(t1_*math.cos(a)+t2_*math.sin(a))*r+n*z for a in th] for r,z in prof]),au,wrap=True)
# sash with pressed pleats, gold cords and the Guild clasp
SB=Limb(tree(TOR(coat),(co(sk),faces(sk))),[(0,.0,1.02),(0,-.003,1.12),(0,-.008,1.24)],.40,nt=60,nf=144,smooth=16,hull=2); t0,t1=.062,.156; h=lambda T,F:.0030+.0022*np.abs(np.cos((T-t0)/(t1-t0)*math.pi*5))**.7; sa=closed_band("sash",SB,t0,t1,h,.005,tan,m=84,n=300); V=co(sa); setrest(sa,np.c_[np.tile(np.arange(300)/300*1.02,len(V)//300),V[:,2],V[:,2]*0])
F=np.arange(260)/260*2*math.pi
for i,tt in enumerate((t0+.001,t1-.001)): tube(f"sash edge {i}",SB.at(np.full(260,tt),F,np.full(260,.0050)),.0040,au,closed=True,seg=10)
def old(name):
    with D.libraries.load(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),"Cast159","Heroes_Cast_159.blend")) as (a,q): q.objects=[n for n in a.objects if n==name]
    o=q.objects[0]; p=co(o)*1.5; me=o.data.copy(); n=D.objects.new(name.split(" | ")[-1],me); me.materials.clear(); me.materials.append(au); sc.collection.objects.link(n); put(n,p); D.objects.remove(o); return n
cl=old("Hayt | Guild clasp"); p=co(cl); c=(p.min(0)+p.max(0))/2; at=SB.at(np.array([(t0+t1)/2]),np.array([math.radians(5)]),np.array([.004]))[0]; put(cl,(p-c)*1.12+at+np.array((0,-.006,0)))
# ---------------------------------------------------------------- cuffs and gloves
def orig(o,q): return q
ARM=tree((bv,[f for f in bf if all(dom[i].startswith(("hand","lowerarm")) for i in f)]),(co(coat),faces(coat)))
for g,sf in((1,"_l"),(-1,"_r")):
    e,w,m3=BP("lowerarm"+sf),BP("hand"+sf),BP("middle_01"+sf); a=unit(e-w); LL=Limb(ARM,[w+(m3-w)*.42,w,w+a*.17],.105,nt=70,nf=120,smooth=5,hull=1); L0=LL.len; W0=np.linalg.norm((m3-w)*.42)
    top=lambda F:.012*np.cos(F-(math.pi/2 if g<0 else -math.pi/2)); h=lambda T,F:.0082+.0064*sst(T,W0-.01,W0+.13)
    cu=closed_band(f"cuff {g}",LL,W0+.001,W0+.128,h,.0040,tanl,m=70,n=220); V=co(cu); ncol=220; TT=np.repeat(np.arange(len(V)//ncol),ncol); FF=np.tile(np.arange(ncol)/ncol*2*math.pi,len(V)//ncol); d_=((V-w)@a); back=np.sin(FF-(math.pi/2 if g>0 else 3*math.pi/2))*.040; setrest(cu,np.c_[FF*.04,d_,d_*0]); attr(cu,"seam",back); attr(cu,"seam3",d_-.112)
    Fq=np.arange(200)/200*2*math.pi
    for i,(tt,r_) in enumerate(((W0+.126,.0044),(W0+.116,.0026),(W0+.003,.0032))): tube(f"cuff ring {g} {i}",LL.at(np.full(200,tt),Fq,np.full(200,float(h(np.array(tt),0))+.0004)),r_,au,closed=True,seg=10)
    # a strap with a small gold buckle on the outside of the wrist
    tt=W0+.028; st=closed_band(f"cuff strap {g}",LL,tt-.0075,tt+.0075,float(h(np.array(tt),0))+.0030,.0024,tanl,m=10,n=200); setrest(st,co(st)); fo=(math.pi/2 if g>0 else 3*math.pi/2); pt=LL.at(np.array([tt]),np.array([fo]),np.array([.014]))[0]; no=unit(pt-LL.at(np.array([tt]),np.array([fo]),np.array([-.02]))[0]); up=a-no*(a@no); up=unit(up); si=np.cross(up,no); k=np.linspace(0,2*math.pi,33)[:-1]; sq=lambda v:np.sign(v)*np.abs(v)**.35; tube(f"cuff buckle {g}",pt+np.outer(sq(np.cos(k))*.0088,si)+np.outer(sq(np.sin(k))*.0115,up),.0020,au,closed=True,seg=8); tube(f"cuff buckle pin {g}",[pt-si*.0085+no*.0008,pt+si*.0085+no*.0008],.0013,au,seg=8)
    if not os.environ.get("GLOVES"): continue          # bare hands since 22 December, the gloves stay available
    ok=np.array([d.startswith(("hand","index","middle","ring","pinky","thumb")) and d.endswith(sf) for d in dom])&inb; near=((bv-w)@a<.035)&(np.linalg.norm(bv-w-np.outer((bv-w)@a,a),axis=1)<.07)&np.array([d=="lowerarm"+sf for d in dom]); ok|=near; use=[f for f in bf if all(ok[i] for i in f)]; ids=sorted({i for f in use for i in f}); mp={i:k_ for k_,i in enumerate(ids)}; gl=mesh(f"glove {g}",bv[ids],[tuple(mp[i] for i in f) for f in use],tanl); p=co(gl); put(gl,p+normals(gl)*.0011); kn=[BP(f"{f}_01{sf}") for f in("index","middle","ring","pinky")]; axk=unit(kn[3]-kn[0]); fw=unit((kn[1]+kn[2])/2-w); pn=np.cross(axk,fw)*(1 if g>0 else -1); p=co(gl); bk=(normals(gl)@pn)<.1; sd=np.full(len(p),.5)
    setrest(gl,np.array([b.data.vertices[i].co[:] for i in ids])); sub(gl,2); p=co(gl); n=normals(gl)          # three raised seams on the back of the hand, soft creases at the wrist
    outn=-pn if (n[np.abs((p-w)@fw-.05)<.02]@pn).mean()>0 else pn; kmid=(kn[0]+kn[3])/2; pick=[]; t_=(p-w)@fw; add=np.zeros(len(p))
    for k_ in(1,2):
        c0=w+(kn[k_]-w)*.25+axk*(-.5+k_)*0; c1=(kn[k_-1]+kn[k_])/2
    for kk in((kn[0]+kn[1])/2,(kn[1]+kn[2])/2,(kn[2]+kn[3])/2):
        s0=w+(kk-w)*.38; s1=w+(kk-w)*.90; tt=np.clip((p-s0)@(s1-s0)/((s1-s0)@(s1-s0)),0,1); dd=np.linalg.norm(np.cross(p-s0-np.outer(tt,s1-s0),np.broadcast_to(pn,p.shape)),axis=1); add+=np.exp(-(dd/.0016)**2)*.0014*(np.sign(n@pn)*(1 if (kn[1]-w)@pn*0+1>0 else -1)>0.2)
    add+=ridge(p*70.,8)*.0009*np.exp(-((t_-.004)/.018)**2); put(gl,p+n*add[:,None])
# ---------------------------------------------------------------- boots
for g,sf in((1,"_l"),(-1,"_r")):
    ok=np.isin(dom,("calf"+sf,"foot"+sf,"ball"+sf))&inb&(bv[:,2]<.572); boot("Hayt",bv,bf,ok,BP("foot"+sf),BP("calf"+sf),g,.500,kid,solem,au)
for g,sf in((1,"_l"),(-1,"_r")):          # ankle strap with a gold buckle, and a gold-edged band under the knee like the cuffs
    A_=BP("foot"+sf); k_=BP("calf"+sf); a=unit(k_-A_); BL=Limb(of(D.objects[f"boot {g}"]),[A_+a*.03,A_+a*.20,A_+a*.42],.13,nt=80,nf=120,smooth=5,hull=1); Fq=np.arange(200)/200*2*math.pi
    for nme,ta,tb,hh in((f"boot strap {g}",.050,.076,.0022),(f"boot band {g}",.292,.338,.0030)): st=closed_band(nme,BL,ta,tb,lambda T,F:hh+.0006*0*T,.0030,tanl,m=24,n=220); V=co(st); fw_=np.tile(np.arange(220)/220*.36,len(V)//220); tt_=(V-A_)@a-.03; setrest(st,np.c_[fw_,tt_,tt_*0]); attr(st,"seam",np.minimum(tt_-ta,tb-tt_)-.0035)
    for i,tt in enumerate((.292,.338)): tube(f"boot band ring {g} {i}",BL.at(np.full(200,tt),Fq,np.full(200,.0042)),.0028,au,closed=True,seg=8)
    fo=math.pi/2-.55 if g>0 else 3*math.pi/2+.55; pt=BL.at(np.array([.063]),np.array([fo]),np.array([.0068]))[0]; no=unit(pt-BL.at(np.array([.063]),np.array([fo]),np.array([-.02]))[0]); up=unit(a-no*(a@no)); si=np.cross(up,no); k=np.linspace(0,2*math.pi,33)[:-1]; sq=lambda v:np.sign(v)*np.abs(v)**.35; tube(f"boot buckle {g}",pt+np.outer(sq(np.cos(k))*.0135,si)+np.outer(sq(np.sin(k))*.0180,up),.0025,au,closed=True,seg=8); tube(f"boot buckle pin {g}",[pt-si*.0130+no*.001,pt+si*.0130+no*.001],.0017,au,seg=8)
under(trou,of(D.objects["boot 1"],D.objects["boot -1"]),.004,.06,only=co(trou)[:,2]<.545)
p=co(trou)          # below the knee the trouser legs lie close, so nothing pokes through the skirt
for i in np.nonzero(p[:,2]<.66)[0]:
    h_=body.find_nearest(Vector(p[i].tolist()),.2)
    if h_[0] is None: continue
    d_=(Vector(p[i].tolist())-h_[0]).dot(h_[1]); p[i]-=np.array(h_[1])*max(d_-.007,0)*float(sst(np.array(.66-p[i,2]),0,.08))
put(trou,p)
bpy.ops.object.select_all(action="DESELECT")
keepers=[o for o in sc.objects if o.type=="MESH" and o.name not in("body","eyes","lashes","teeth")]
if ST=="hard":
    for o in keepers: o.name="G "+o.name
    D.libraries.write(OUT,set(o for o in keepers),fake_user=True); print("HAYT hard parts",[len(o.data.vertices) for o in keepers],flush=True); sys.exit()
# ---------------------------------------------------------------- the cape: laid over the shoulders, then left to hang
raw=lambda n:(lambda N_:mesh("raw "+n,N_["v"],[*map(tuple,N_["f"]),*map(tuple,N_["f3"])]))(np.load(f"{WD}/{n}.npz"))
hit=[raw("Hayt_coat"),raw("Hayt_skirt")]; bn,_,_=band("raw sash",SB,t0-.004,t1+.004,.0085,None,m=8,n=90); hit.append(bn)
for g in(1,-1): bn=mesh(f"raw hand {g}",*(lambda q:(q[0],q[1]))(posed(b)),None); drop(bn,~np.array([d.startswith(("hand","index","middle","ring","pinky","thumb","lowerarm")) and d.endswith("_l" if g>0 else "_r") for d in dom])|~inb); hit.append(bn)
bn=mesh("raw feet",*posed(b)); drop(bn,~np.isin(dom,("foot_l","foot_r","ball_l","ball_r","calf_l","calf_r"))|~inb); put(bn,co(bn)+normals(bn)*.028); hit.append(bn)
HT=of(*hit); cx,cy=nk[0],nk[1]+.004; na,ns=126,300; PH=np.radians(np.linspace(-128,128,na)); smax=2.0; tab=np.empty((na,ns,3)); Ls=np.empty(na); sg=np.linspace(0,smax,ns); rs=np.arange(.080,.46,.006); outl=np.zeros((na,60)); zo=np.linspace(1.50,.03,60)
for i,ph in enumerate(PH):
    d=np.array((math.sin(ph),math.cos(ph))); hs=[]
    for r in rs: h=HT.ray_cast(Vector((cx+d[0]*r,cy+d[1]*r,1.95)),Vector((0,0,-1)),1.); hs.append(h[0][2] if h[0] is not None and h[0][2]>1.28 else np.nan)
    hs=np.array(hs); i0=int(np.argmax(~np.isnan(hs))); hs[:i0]=hs[i0]; n_=int(np.argmax(np.isnan(hs))) if np.isnan(hs).any() else len(rs); outl[i,0]=rs[max(n_-1,1)]
    for j,z_ in enumerate(zo): h=HT.ray_cast(Vector((cx+d[0]*.9,cy+d[1]*.9,float(z_))),Vector((-d[0],-d[1],0)),.88); outl[i,j]=max(outl[i,j],.9-h[3] if h[0] is not None else 0)
def hull(r):
    """outline without hollows, so the cape never starts inside an arm"""
    p=np.stack([np.sin(PH)*r,np.cos(PH)*r],1); ix=sorted(range(len(p)),key=lambda i:tuple(p[i])); cr=lambda o,a,b_:(a[0]-o[0])*(b_[1]-o[1])-(a[1]-o[1])*(b_[0]-o[0]); H=[]
    for seq in(ix,ix[::-1]):
        h_=[]
        for i in seq:
            while len(h_)>1 and cr(p[h_[-2]],p[h_[-1]],p[i])<=0: h_.pop()
            h_.append(i)
        H+=h_[:-1]
    q=p[H]; out=r.copy()
    for k,ph in enumerate(PH):
        d=np.array((math.sin(ph),math.cos(ph)))
        for a,b_ in zip(q,np.roll(q,-1,0)):
            e=b_-a; den=d[0]*e[1]-d[1]*e[0]
            if abs(den)<1e-9: continue
            t_=(a[0]*e[1]-a[1]*e[0])/den; w_=(a[0]*d[1]-a[1]*d[0])/den
            if t_>0 and -1e-6<=w_<=1+1e-6: out[k]=max(out[k],t_)
    return out
outl=np.stack([hull(outl[:,j]) for j in range(60)],1); outl=blur(np.maximum.reduce([outl,np.concatenate([outl[:1],outl[:-1]]),np.concatenate([outl[1:],outl[-1:]])]),3,0)
for i,ph in enumerate(PH):
    d=np.array((math.sin(ph),math.cos(ph))); hs=[]
    for r in rs: h=HT.ray_cast(Vector((cx+d[0]*r,cy+d[1]*r,1.95)),Vector((0,0,-1)),1.); hs.append(h[0][2] if h[0] is not None and h[0][2]>1.28 else np.nan)
    hs=np.array(hs); i0=int(np.argmax(~np.isnan(hs))); hs[:i0]=hs[i0]; ok=~np.isnan(hs); n_=int(np.argmin(ok)) if not ok.all() else len(rs); r1=rs[:n_]; z1=np.maximum.accumulate(hs[:n_][::-1])[::-1]+.012; z1=blur(z1,3); ze=z1[-1]; zz=np.linspace(ze-.02,.03,200); back=1-sst(abs(math.degrees(ph)),60,110); r2=np.interp(-zz,-zo,outl[i])+.016; r2=np.maximum.accumulate(np.maximum(r2,r1[-1]+.012+(ze-zz)*math.tan(math.radians(4))+np.clip(ze-zz-.45,0,2)*math.tan(math.radians(9))*back)); r2=r2+.014*np.sin(ph*13+.6)*sst(ze-zz,.15,.9)*back; R_=np.concatenate([r1,r2]); Z_=np.concatenate([z1,zz]); Q=np.stack([cx+d[0]*R_,cy+d[1]*R_,Z_],1); Q[1:-1]=blur(Q,16)[1:-1]; l=np.r_[0,np.cumsum(np.linalg.norm(np.diff(Q,axis=0),axis=1))]; Ls[i]=l[-1]; tab[i]=np.stack([np.interp(sg,l,Q[:,k]) for k in range(3)],1)
nr,nc=132,132; u=np.linspace(-1,1,nc); t=np.linspace(0,1,nr)[:,None]; Lb=np.interp(0,PH,Ls); lim=np.radians(122-50*sst(t*Lb,.19,.40)); fi=u[None]*lim; L_=np.interp(fi,PH,Ls); S_=t*L_; G=look(tab,(fi-PH[0])/(PH[1]-PH[0]),S_/smax*(ns-1)); W=np.concatenate([np.zeros((nr,1)),np.cumsum(np.linalg.norm(np.diff(G,axis=1),axis=2),1)],1); W=W-W[:,nc//2-1:nc//2+1].mean(1,keepdims=True)
ds=.150; dk=np.array([np.unravel_index(np.argmin((fi-g*math.radians(113))**2*.03+(S_-ds)**2),fi.shape) for g in(1,-1)]); a_=np.degrees(np.abs(fi)); q_=.085+.190*sst(a_,45,80); pin=1-sst(S_,q_,q_+.045)          # the shoulder part of the cape is a fitted yoke, the rest hangs from it
mid_=G[:,nc//2]; s_em=float(np.interp(-1.335,-mid_[:,2],S_[:,nc//2])); print("CAPE length",round(float(Lb),3),"emblem at",round(s_em,3),flush=True)
for o in hit: collide(o,.006,3)
cp=grid("long cape",G); sim(cp,int(os.environ.get("CAPE_FRAMES","64")),dict(mass=.32,tension=18,shear=6,bend=1.1,damp=5,air=1.),pin.ravel(),quality=7,dist=.005,shrink=-.004,log="Hayt")
np.savez(f"{WD}/Hayt_cape.npz",v=co(cp),rest=np.c_[W.ravel(),S_.ravel(),np.zeros(nr*nc)],hem=(L_-S_).ravel(),shape=(nr,nc),disc=dk,em=s_em,f=gridf(nr,nc),f3=np.zeros((0,3),int)); print("HAYT cape done",flush=True)
