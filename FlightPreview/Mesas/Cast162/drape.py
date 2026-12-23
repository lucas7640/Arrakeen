# Paul's loose cloth: robe skirt and hooded mantle hang by a real cloth simulation; then shawl, sash and neck wrapping are laid on top.
# blender -b --factory-startup BODY.blend --python drape.py -- WORKDIR Paul|Paul_seat skirt|mantle|dress
import bpy, sys, os, math, numpy as np
HERE=os.path.dirname(os.path.abspath(__file__)); sys.path[:0]=[HERE]
import kit as K, cloths as C; from kit import *; from people import PEOPLE; from boots import ridge; from wraps import strip
WD,WHO,ST=sys.argv[sys.argv.index("--")+1:][:3]; S=PEOPLE[WHO]; SEAT=bool(S.get("seat")); b=D.objects["body"]; rig=D.objects["rig"]; sc.frame_set(S.get("frames",40)); BP=lambda n:np.array(rig.pose.bones[n].head)
bi=b.vertex_groups["body"].index; vg={g.index:g.name for g in b.vertex_groups}; bones={x.name for x in rig.data.bones}; inb=np.array([any(g.group==bi for g in v.groups) for v in b.data.vertices]); dom=np.array([max(((g.weight,vg[g.group]) for g in v.groups if vg[g.group] in bones),default=(0,""))[1] for v in b.data.vertices]); bv,bf=posed(b); bf=[f for f in bf if all(inb[i] for i in f)]
isin=lambda *w:np.array([d.startswith(w) for d in dom])&inb
def part(name,test,gap):
    """a piece of the posed body, let out by gap, as something the cloth lies on"""
    o=mesh(name,bv,bf); put(o,bv+normals(o)*gap); drop(o,~(test&inb)); return o
raw=lambda n:(lambda N:mesh("raw "+n,N["v"],[*map(tuple,N["f"]),*map(tuple,N["f3"])]))(np.load(f"{WD}/{WHO}_{n}.npz"))
def seat(words=("seat",)):
    Z=np.load(os.path.join(HERE,"cockpit",S["SEATFILE"] if "SEATFILE" in S else "ornithopter23_pilot_space.npz")); out=[]
    for k in [k[:-2] for k in Z.files if k.endswith("|v")]:
        if any(w in k for w in words): out.append(mesh("raw "+k,Z[k+"|v"]+np.array((0,0,1.11)),[tuple(dict.fromkeys(int(i) for i in f)) for f in Z[k+"|f"]]))
    return out
def outward(o,flip=True):
    """faces of a hanging cloth look away from the body"""
    p=co(o); d=p-np.array((p[:,0].mean(),p[:,1].mean(),0))*np.array((1,1,0)); d[:,2]=0
    if (normals(o)*d).sum(1).mean()<0: o.data.flip_normals(); o.data.update()
    return o
coat=raw("coat"); legs=part("legs",isin("thigh","calf","foot","ball","pelvis"),.021); arms=part("arms",isin("lowerarm","hand","thumb","index","middle","ring","pinky"),.008); head=part("skull",isin("head","neck"),.016)
nk,hd=BP("neck_01"),BP("head"); wz=float((BP("spine_01")*.35+BP("spine_02")*.65)[2]); wc=BP("spine_01")*.35+BP("spine_02")*.65
if ST=="skirt":
    sl=seat() if SEAT else []; TT=tree((co(coat),[f for f in faces(coat) if all(abs(co(coat)[i][0])<.225 for i in f)]),(co(legs),faces(legs)))
    if not SEAT:
        z1=wz+.005; L=Limb(TT,[(wc[0],wc[1],z1-.45),(wc[0],wc[1],z1-.2),(wc[0],wc[1],z1+.04)],.42,nt=70,nf=120,smooth=6,hull=2); nr,nc=110,230; ln=z1-.105; s=np.linspace(0,ln,nr); o0=math.radians(7); f=np.linspace(o0,2*math.pi-o0,nc); q=np.abs(np.mod(f+math.pi,2*math.pi)-math.pi); fl=np.tan(np.radians(8.5+5.5*sst(q,.5,1.5))); Zp=np.linspace(z1,z1-.45,40); prof=np.array([[np.linalg.norm((L.at(z-z1+.45,g)-np.array((wc[0],wc[1],z)))[:2]) for g in f] for z in Zp]); top=prof[0]+.004; cone=top[None]+s[:,None]*fl[None]; z=z1-s*.99; body_=np.array([np.interp(-z,-Zp,prof[:,j]) for j in range(nc)]).T+.008
        ft=np.concatenate([co(legs)[co(legs)[:,2]<.40]]); r=np.maximum(cone,body_)
        r=np.maximum.accumulate(r,0); uu=np.linspace(0,1,nc)[None]; os_=np.radians(-8.+27.*sst(s,.20,.95))[:,None]; FF=os_+uu*(2*math.pi-2*os_); r=r+.0075*(1-sst(uu,.02,.10))+.012*np.sin(FF*15+.8)*sst(s,.12,.8)[:,None]; P=np.stack([wc[0]+np.sin(FF)*r,wc[1]-np.cos(FF)*r,np.broadcast_to(z[:,None],r.shape)],-1); fr,dist_=70,.004
    else:
        nr,nc=84,190; ln=.56; s=np.linspace(0,ln,nr); f=np.radians(np.concatenate([np.linspace(36,128,nc//2),np.linspace(232,324,nc//2)])); z1=wz-.02; TS=tree((co(coat),faces(coat)),(co(legs),faces(legs)),*[(co(o),faces(o)) for o in sl]); P=np.empty((nr,nc,3)); LT=Limb(tree((co(coat),[f_ for f_ in faces(coat) if all(abs(co(coat)[i][0])<.225 for i in f_)])),[(wc[0],wc[1],z1-.02),(wc[0],wc[1],z1+.06)],.40,nt=20,nf=120,smooth=6,hull=2)
        for j,g in enumerate(f):
            d=np.array((math.sin(g),-math.cos(g))); p0=LT.at(np.array([.02]),np.array([g]),np.array([.005]))[0]; rs=np.arange(0,.75,.006); hs=[]
            for r_ in rs: h=TS.ray_cast(Vector((p0[0]+d[0]*r_,p0[1]+d[1]*r_,z1+.02)),Vector((0,0,-1)),1.2); hs.append(h[0][2]+.014 if h[0] is not None else .10)
            hs=np.array(hs); hs[0]=z1; hs=np.minimum(hs,z1); hs=np.maximum.accumulate(hs[::-1])[::-1]; hs=np.maximum(hs,z1-rs*2.2); hs=np.maximum.accumulate(hs[::-1])[::-1]; hs=blur(hs,4); Q=np.stack([p0[0]+d[0]*rs,p0[1]+d[1]*rs,hs],1); l=np.r_[0,np.cumsum(np.linalg.norm(np.diff(Q,axis=0),axis=1))]; P[:,j]=np.stack([np.interp(s,l,Q[:,k]) for k in range(3)],1)
        P[:,:nc//2]=blur(P[:,:nc//2],3,1); P[:,nc//2:]=blur(P[:,nc//2:],3,1); fr,dist_=60,.004
    W=np.concatenate([np.zeros((nr,1)),np.cumsum(np.linalg.norm(np.diff(P,axis=1),axis=2),1)],1); o=grid("skirt",P); F_=gridf(nr,nc)
    if SEAT: F_=np.array([q_ for q_ in F_ if not(q_[0]%nc==nc//2-1)]); D.objects.remove(o); o=mesh("skirt",P.reshape(-1,3),F_)
    for c_ in [legs,coat]+sl: collide(c_,.003,8)
    pin=1-sst(np.repeat(s,nc),.022,.045); sim(o,fr,K.LINEN|dict(mass=.34,bend=.8),pin,quality=6,dist=dist_,shrink=-.004,log=WHO); np.savez(f"{WD}/{WHO}_skirt.npz",v=co(o),rest=np.c_[W.ravel(),np.repeat(s,nc),np.zeros(nr*nc)],f=F_,f3=np.zeros((0,3),int),shape=(nr,nc)); print("DRAPE skirt done",flush=True); sys.exit()
# ---------------------------------------------------------------- eye coordinates, to place the hood on the face
E=posed(D.objects["eyes"])[0]; x0=(E[:,0].min()+E[:,0].max())/2; ce=[(q.min(0)+q.max(0))/2 for q in(E[E[:,0]>x0],E[E[:,0]<=x0])]; mid=(ce[0]+ce[1])/2; ln_=ce[0]-ce[1]; yaw=math.atan2(ln_[1],ln_[0]); cy,sy=math.cos(yaw),math.sin(yaw); RZ=np.array(((cy,-sy,0),(sy,cy,0),(0,0,1.)))
if ST=="mantle":
    sl=seat() if SEAT else []; sk=outward(raw("skirt")); obs=[coat,arms]+([] if SEAT else [sk]); HT=of(*obs); torso=tree((co(coat),faces(coat)),*([] if SEAT else [(co(sk),faces(sk))]))
    nc=184; th=np.arange(nc)/nc*2*math.pi; TH=np.array((0,45,90,135,180.)); a=np.degrees(np.where(th>math.pi,2*math.pi-th,th)); sg=np.where(th>math.pi,-1.,1.); sn=np.sin(np.radians(a))
    def ring(tab): q=np.stack([np.interp(a,TH,np.array(tab)[:,k]) for k in range(3)],1); q[:,0]*=sg; return blur(q,7,0,True)
    E0=np.stack([sg*.093*sn,np.interp(a,(0,45,90,135,180),(-.022,.002,.014,-.012,-.040)),-.041-.113*np.cos(np.radians(a))],1); E0=blur(E0,4,0,True); E0+=np.stack([sg*.0030*np.sin(th*5+1),.0045*np.sin(th*7+2)+.003*np.sin(th*3),.0025*np.sin(th*4+.5)],1)
    K1=ring(((0,-.040,-.186),(.100,-.004,-.140),(.121,.050,-.030),(.101,.040,.104),(0,.050,.166))); K2=ring(((0,-.060,-.215),(.122,.000,-.190),(.136,.080,-.135),(.110,.180,-.030),(0,.228,.045))); ph=np.radians(np.interp(a,TH,(0,46,90,136,180)))*sg; w=lambda q:q@RZ.T+mid; c0=np.array((nk[0],nk[1]+.004)); dr=np.stack([np.sin(ph),-np.cos(ph)],1)
    N0=np.c_[c0+dr*.128,np.interp(a,TH,(-.205,-.190,-.175,-.165,-.160))+mid[2]]; rs=np.arange(.140,.60 if SEAT else .50,.006); zo=np.linspace(mid[2]-.10,.05,64); prof=[]; outl=np.zeros((nc,64)); lim=np.full(nc,99.)
    for j in range(nc):
        d=dr[j]; hs=[]
        for r in rs: h=HT.ray_cast(Vector((c0[0]+d[0]*r,c0[1]+d[1]*r,mid[2]-.10)),Vector((0,0,-1)),.75 if SEAT else .42); hs.append(h[0][2] if h[0] is not None else np.nan)
        hs=np.array(hs); prof.append(hs)
        for k,z_ in enumerate(zo): h=torso.ray_cast(Vector((c0[0]+d[0]*.9,c0[1]+d[1]*.9,float(z_))),Vector((-d[0],-d[1],0)),.88) if SEAT else HT.ray_cast(Vector((c0[0]+d[0]*.9,c0[1]+d[1]*.9,float(z_))),Vector((-d[0],-d[1],0)),.88); outl[j,k]=.9-h[3] if h[0] is not None else 0
    outl=np.maximum.reduce([np.roll(outl,k,0) for k in(-2,-1,0,1,2)]); outl=blur(np.maximum.accumulate(outl,1) if not SEAT else outl,6,0,True); ns=360; smax=2.4; tab=np.empty((nc,ns,3)); LL=np.empty(nc); S0=np.empty(nc); sgr=np.linspace(0,smax,ns); hemz=np.full(nc,.055)
    front=1-sst(np.abs(np.degrees(ph)),48,74); lf=.70 if SEAT else .0
    for j in range(nc):
        d=dr[j]; hs=prof[j].copy(); ok=~np.isnan(hs); n_=int(np.argmin(ok)) if not ok.all() else len(rs); n_=max(n_,8); hs=np.where(np.isnan(hs),np.interp(rs,rs[ok],hs[ok]) if ok.any() else mid[2]-.3,hs); r1=rs[:n_]; z1=np.maximum.accumulate(hs[:n_][::-1])[::-1]+.014; N0[j,2]=max(N0[j,2],z1[0]+.010); z1=blur(z1,3); ze=z1[-1]; back=sst(abs(math.degrees(ph[j])),60,110); zz=np.linspace(ze-.02,-.9,260); r2=np.interp(-zz,-zo,outl[j])+.018; r2=np.maximum.accumulate(np.maximum(r2,r1[-1]+.010+(ze-zz)*math.tan(math.radians(3 if SEAT else 5))+(0 if SEAT else np.clip(ze-zz-.45,0,2)*math.tan(math.radians(8))*back))); r2=r2+(0 if SEAT else .026*np.sin(ph[j]*12+.7)*(1+.35*np.sin(ph[j]*5+2)))*sst(ze-zz,.12,1.)*back; R_=np.r_[r1,r2]; Z_=np.r_[z1,zz]; hood=np.stack([w(E0[j]),w(K1[j]),w(K2[j]),N0[j]]); body_=np.stack([c0[0]+d[0]*R_,c0[1]+d[1]*R_,Z_],1)
        if SEAT: body_[:,1]=np.minimum(body_[:,1],.22+.12*(body_[:,2]-.51)/.60-.012)
        t=np.linspace(0,1,60)[:,None]; q0,q1,q2,q3=hood; m1,m2=q1*1.0,q2*1.0; seg=lambda p,q,r,s_,t:.5*((2*q)+(-p+r)*t+(2*p-5*q+4*r-s_)*t*t+(-p+3*q-3*r+s_)*t**3); hp=np.concatenate([seg(2*q0-q1,q0,q1,q2,t),seg(q0,q1,q2,q3,t[1:]),seg(q1,q2,q3,body_[2],t[1:])]); Q=np.concatenate([hp,body_[1:]]); l=np.r_[0,np.cumsum(np.linalg.norm(np.diff(Q,axis=0),axis=1))]; lh=l[len(hp)-1]; Q=np.stack([np.interp(sgr,l,Q[:,k]) for k in range(3)],1); Q[1:-1]=blur(Q,10)[1:-1]; tab[j]=Q; S0[j]=lh
        zc=Q[:,2]; iz=lambda z_:sgr[np.nonzero(zc>z_)[0][-1]] if (zc>z_).any() else lh; LL[j]=(lh+.13*front[j]+(.36 if back<.5 else .47)*(1-front[j])) if SEAT else iz(wz-.055)*front[j]+iz(.050)*(1-front[j])
    LL=blur(LL,3,0,True); S0=blur(S0,6,0,True); n1,n2=46,46 if SEAT else 108; t=np.r_[np.linspace(0,1,n1,endpoint=False),np.linspace(0,1,n2)]; nr=n1+n2; Sg=np.where((np.arange(nr)<n1)[:,None],t[:,None]*S0[None],S0[None]+t[:,None]*(LL-S0)[None]); jj=np.broadcast_to(np.arange(nc),(nr,nc)); G=look(tab,jj.astype(float).clip(0,nc-1.002),Sg/smax*(ns-1)); G[:,nc-1]=look(tab[[nc-1,nc-1]],np.zeros(nr),Sg[:,nc-1]/smax*(ns-1)); G=blur(G,2,1,True)
    print("MANTLE hood length back",round(float(S0[nc//2]),3),"front",round(float(S0[0]),3),"total back",round(float(LL[nc//2]),3),"front",round(float(LL[0]),3),flush=True)
    m=outward(grid("mantle",G,wrap=True)); clear(m,of(head),.004,only=np.repeat(np.arange(nr)<n1+4,nc),rounds=3,e=edges(m)); under_=of(coat,arms); low_=np.repeat(np.arange(nr)>n1*.7,nc); print("MANTLE lifted off the clothes",clear(m,under_,.010,only=low_,rounds=4,e=edges(m)),flush=True); P=co(m).reshape(nr,nc,3); wd=np.linalg.norm(P-np.roll(P,-1,1),axis=2); W=np.cumsum(wd,1)-wd
    for c_ in obs+[head]+sl: collide(c_,.004,6)
    sh=np.repeat(np.where(np.arange(nr)<n1,-.030,-.010),nc); pin=np.repeat(np.where(np.arange(nr)<2,.55,0),nc); pin=np.maximum(pin,(np.repeat(np.arange(nr),nc)<n1*.55)*.012); sim(m,int(os.environ.get("MF","60")),K.LINEN|dict(mass=.30,bend=.75,tension=16),pin,quality=6,dist=.005,shrink=sh,log=WHO); print("MANTLE after the run, still touching",clear(m,under_,.0065,only=low_,rounds=3,e=edges(m)),flush=True)
    np.savez(f"{WD}/{WHO}_mantle.npz",v=co(m),rest=np.c_[W.ravel(),Sg.ravel(),np.zeros(nr*nc)],hem=(LL[None]-Sg).ravel(),shape=(nr,nc),n1=n1,f=gridf(nr,nc,True),f3=np.zeros((0,3),int)); print("DRAPE mantle done",flush=True); sys.exit()
# ================================================================ dress: finished cloth, then shawl, sash and neck wrapping
linen=C.fabric("Paul | undyed linen",(.47,.375,.255),thread=.0015,rough=.92,dust=.50,spread=.16,lo=.62); inner=C.fabric("Paul | mantle inside",(.27,.205,.135),thread=.0015,rough=.95,dust=.2); earth=C.fabric("Paul | robe, dark earth",(.088,.055,.034),thread=.0016,rough=.92,dust=.42); dark=C.fabric("Paul | neck cloth",(.050,.038,.029),thread=.0012,rough=.94,dust=.18,spread=.18); belt=C.leather("Paul | belt leather",(.095,.052,.026),.50)
def fin(o,rest,mat,seams=(),t=.0024,dust=0.,n=1,lining=None):
    setrest(o,rest); [attr(o,k,np.asarray(v).ravel()) for k,v in zip(("seam","seam2","seam3","seam4"),seams)]; attr(o,"dust",np.broadcast_to(dust,(len(o.data.vertices),))); o.data.materials.append(mat); sub(o,n); return thick(o,t,lining=lining) if t else o
N=np.load(f"{WD}/{WHO}_skirt.npz"); nr,nc=N["shape"]; sk=mesh("robe skirt",N["v"],N["f"]); s_=N["rest"][:,1].reshape(nr,nc); w_=N["rest"][:,0].reshape(nr,nc); halves=[(0,nc//2),(nc//2,nc)] if SEAT else [(0,nc)]; ed=np.concatenate([np.minimum(w_[:,a:z]-w_[:,a:a+1],w_[:,z-1:z]-w_[:,a:z]) for a,z in halves],1); hem=s_[-1,0]-s_; wn=w_/w_[:,-1:]; outward(sk); q=N["v"].copy(); tmp=normals(sk); q+=tmp*(ridge(q*np.array((9.,9.,3.)),5)*.0010)[:,None]; put(sk,q); fin(sk,N["rest"],earth,[np.minimum(ed,hem)-.024]+([] if SEAT else [(wn-k)*w_[:,-1:] for k in(.25,.5,.75)]),t=.0030,dust=(.15+.75*(1-sst(hem,.0,.42))).ravel())
N=np.load(f"{WD}/{WHO}_mantle.npz"); nr,nc=N["shape"]; n1=int(N["n1"]); dup=lambda a:np.concatenate([a.reshape(nr,nc,-1),a.reshape(nr,nc,-1)[:,:1]],1); mv=dup(N["v"]); RM=dup(N["rest"]); RM[:,-1,0]=RM[:,-2,0]+np.linalg.norm(mv[:,-1]-mv[:,-2],axis=1); RM=RM.reshape(-1,3); mt=outward(grid("hooded mantle",mv)); row_=np.repeat(np.arange(nr),nc+1); em_=edges(mt); p_=co(mt); e0_=(np.tile(np.arange(nc+1),nr)%nc==0); hood_=((row_>4)&(row_<n1*.75)&~e0_).astype(float); put(mt,relax(p_,em_,7,hood_,.5)); fold_=((row_>=n1*.70)&(row_<n1*1.16)&~e0_).astype(float); put(mt,relax(co(mt),em_,9,fold_,.5)); print("DRESS mantle lifted at the neck",clear(mt,of(coat,arms),.011,only=(row_>n1*.45)&~e0_,rounds=5,e=em_),flush=True); mv=co(mt).reshape(nr,nc+1,3); mv[:,0]=mv[:,-1]=(mv[:,1]+mv[:,-2])/2; put(mt,mv.reshape(-1,3)); mv=mv.reshape(-1,3); hem=dup(N["hem"]).ravel(); s_=RM[:,1]; mid_=np.minimum(RM[:,0],np.repeat(RM[:,0].reshape(nr,-1)[:,-1],nc+1)-RM[:,0]); q=co(mt)+normals(mt)*(ridge(mv*np.array((8.,8.,3.5)),3)*.0011*sst(s_,.06,.2))[:,None]; put(mt,q); MT=(co(mt).copy(),faces(mt)); rim=co(mt).reshape(nr,nc+1,3)[0,:-1]; fin(mt,RM,linen,(np.minimum(hem,s_)-.021,mid_-.0022),t=.0028,dust=np.clip(.10+.85*(1-sst(MT[0][:,2],.03,.42)),0,1) if not SEAT else .15,lining=inner); tube("hood edge",resample(blur(rim,2,0,True),.005,True),.0029,linen,closed=True,seg=10)
# neck wrapping: dark linen, wound loosely from the collar to under the chin
nb=np.array([d in("neck_01","spine_03","head","clavicle_l","clavicle_r") for d in dom]); ax=unit(hd-nk); NL=Limb(tree((bv,[f for f in bf if all(nb[i] for i in f)])),[nk-ax*.055,nk,nk+ax*.095],.17,nt=60,nf=96,smooth=8,hull=2); o=strip("neck wrapping",NL,.012,.118,.026,1.55,.0075,.0060,3,dark,R=.075,wob=.006,crease=.0022); thick(o,.0016)
# sash: broad dark linen with a leather belt over it
TB=tree((co(coat),[f for f in faces(coat) if all(abs(co(coat)[i][0])<.225 for i in f)])); up=.055; SB=Limb(TB,[(wc[0],wc[1],wz-.075),(wc[0],wc[1],wz),(wc[0],wc[1],wz+.09)],.40,nt=50,nf=144,smooth=12,hull=2); h=lambda T,F:.0050+.0030*np.abs(np.cos((T-.045)/.095*math.pi*4.5+.35*np.sin(F*2+1)))**.7; sa=closed_band("sash",SB,.045,.140,h,.005,dark,m=70,n=300); V=co(sa); setrest(sa,np.c_[np.tile(np.arange(300)/300*.95,len(V)//300),V[:,2],V[:,2]*0]); st=closed_band("belt",SB,.078,.112,lambda T,F:.0105+0*T,.0040,belt,m=16,n=260); V=co(st); k=len(V)//260; setrest(st,np.c_[np.tile(np.arange(260)/260*.95,k),V[:,2],V[:,2]*0]); attr(st,"seam",np.minimum(V[:,2]-V[:,2].min(),V[:,2].max()-V[:,2])-.0045)
# shawl: a pleated sweep of linen from the left shoulder across the chest, round the right arm and up the back
k_=.30 if SEAT else .58; A_=BP("upperarm_l")+np.array((-.010,.0,.052)); B_=BP("upperarm_r")*(1-k_)+BP("lowerarm_r")*k_+np.array((-.045,0,-.01)); c_=(A_+B_)/2; e1=unit(A_-B_); fw=np.array((0,-1.,0)); a_=unit(np.cross(e1,fw)); a_=a_*np.sign(a_[2]); ST_=tree(MT,(co(coat),faces(coat))); SL=Limb(ST_,[c_-a_*.27,c_,c_+a_*.27],.55,nt=110,nf=180,ref=fw,smooth=9,hull=3)
nt,na=112,300; v=np.linspace(0,1,nt)[:,None]; F=np.arange(na)/na*2*math.pi; mi=SL.nt//2; al=np.stack([np.cos(F),np.sin(F)],1)@np.array((SL.X[mi]@e1,SL.Y[mi]@e1)); al=al/np.abs(al).max(); near=sst(al,-.35,.95); wide=.165 if SEAT else .270; width=(wide*(1-near)+.110*near)[None]; T=.27+((-.010 if SEAT else -.020)*(1-near)+.012*near)[None]+(v-.52)*width
def fold(x,seed):          # soft rounded folds of unequal height that rise and die away along the cloth
    i=np.floor(x); f_=x-i; k=.62+.38*np.sin(i*2.4+seed+F[None]*(1.3+.4*np.sin(i))); return np.sin(np.pi*f_**.8)**1.25*k
x=v*4.3+.42*np.sin(F*1.+.6)[None]*np.sin(np.pi*v)+.22*np.sin(F*2+v*3.1+1); amp=(.0215*(1-near)+.0135*near)[None]*(.75 if SEAT else 1.); H=.0085+amp*fold(x,1.)+.0035*np.sin(x*9.+F*3)*fold(x+.5,4.)*(1-near)[None]; P=SL.at(T,np.broadcast_to(F,T.shape),H); o=grid("shawl",P,wrap=True); mo=mesh("raw mantle",*MT)
for c in(mo,coat,arms): collide(c,.003,14)
pin=np.broadcast_to(sst(al,.86,.95)[None],T.shape); sim(o,34,K.LINEN|dict(mass=.26,bend=.55,tension=18),pin.ravel(),quality=6,dist=.004,shrink=-.012,log=WHO); put(o,relax(co(o),edges(o),5,1.,.5)); clear(o,tree(MT),.005,rounds=3,e=edges(o)); put(o,relax(co(o),edges(o),2,1.,.4)); D.objects.remove(mo)
fin(o,np.stack([np.broadcast_to(F*.30,T.shape),v*width*1.4,v*0+0*T],-1).reshape(-1,3),linen,(np.minimum(v,1-v)*width*1.4-.012,),t=.0024,dust=.12,n=1)
bpy.ops.object.select_all(action="DESELECT"); keep=[D.objects[n] for n in("robe skirt","hooded mantle","hood edge","neck wrapping","sash","belt")+(() if SEAT else ("shawl",))]
for o in keep: o.name="G "+o.name
with D.libraries.load(f"{WD}/{WHO}_hard.blend") as (a,q): q.objects=[n for n in a.objects if n.startswith("G ")]
for o in q.objects: sc.collection.objects.link(o)
D.libraries.write(f"{WD}/{WHO}_dressed.blend",set(keep)|set(q.objects),fake_user=True); print("DRESS",WHO,"pieces",len(keep)+len(q.objects),flush=True)
