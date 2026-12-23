# Loose cloth for everybody: cloaks, hooded mantles, cowls and skirts are laid out over the dressed body and then hang by a real cloth simulation; wraps and veils are wound on. Metres.
from wear import *
TH=np.array((0,45,90,135,180.))
CLOSE=dict(E=(.093,.113,-.041,(-.022,.002,.014,-.012,-.040)),K1=((0,-.040,-.186),(.100,-.004,-.140),(.121,.050,-.030),(.101,.040,.104),(0,.050,.166)),K2=((0,-.060,-.215),(.122,.000,-.190),(.136,.080,-.135),(.110,.180,-.030),(0,.228,.045)))          # Paul's approved hood
SNUG=dict(E=(.0850,.105,-.038,(-.016,.002,.018,-.004,-.022)),K1=((0,-.036,-.180),(.092,-.002,-.132),(.110,.056,-.028),(.090,.046,.096),(0,.055,.146)),K2=((0,-.054,-.212),(.108,.004,-.184),(.118,.090,-.126),(.096,.174,-.030),(0,.212,.040)))      # a headcloth close to the skull
SNUGT=dict(SNUG,E=(.0850,.122,-.022,(-.016,.002,.018,-.002,-.018)))      # the same under a turban: the front edge disappears under the winding
SUN=dict(E=(.150,.180,-.030,(-.110,-.080,-.060,-.100,-.150)),K1=((0,-.075,-.232),(.146,-.030,-.172),(.166,.030,-.020),(.140,.030,.140),(0,.030,.214)),K2=((0,-.075,-.262),(.142,.010,-.222),(.160,.100,-.140),(.140,.200,-.010),(0,.250,.090)))       # deep sun hood of the water keeper
TALLH=dict(E=(.112,.200,.052,(-.104,-.092,-.080,-.090,-.104)),K1=((0,-.075,-.196),(.122,-.020,-.120),(.150,.040,.040),(.122,.040,.216),(0,.040,.306)),K2=((0,-.070,-.236),(.130,.010,-.190),(.152,.110,-.090),(.128,.190,.080),(0,.230,.190)))       # tall hood of the silent pilgrims
def cape(B,name,obs,hood=None,opened=None,hem=(.9,.9,.9),front=0.,start=(.082,.012),flare=5.,back_flare=8.,ripple=(11,.026),rolls=None,nc=150,n1=36,n2=78,frames=45,stuff=None,shape_only=None,only=None,shrink=-.010,ground=.03,hold_=.012,extra=(),head=None,grav=1.,start_z=None,lift=.014,fric=8,relaxed=0,free=False):
    """hood: table of rings round the face; opened: half angles in degrees left free in front (left hand, right hand); hem: height of the lower edge in front, at the side, behind (metres)
    rolls: (number, height, slant) of soft rolls running round the neck, for cowls; shape_only: obstacles the cloth is laid over (the rest only push while it falls)"""
    HT=of(*(shape_only or obs)); mid,RZ=B.mid,B.RZ; nk=B.BP("neck_01"); c0=np.array((nk[0],nk[1]+.004)); hd=B.BP("head"); ex=np.exp
    if opened: o1,o2=[math.radians(q) for q in opened]; th=np.linspace(o1,2*math.pi-o2,nc)
    else: th=np.arange(nc)/nc*2*math.pi
    wrap=not opened; a=np.degrees(np.where(th>math.pi,2*math.pi-th,th)); sg=np.where(th>math.pi,-1.,1.); soft=lambda q,n:blur(q,n,0,wrap)
    top=mid[2]-.10 if hood is not None else hd[2]-.005
    if hood is not None:
        def ring(tab): q=np.stack([np.interp(a,TH,np.array(tab)[:,k]) for k in range(3)],1); q[:,0]*=sg; return soft(q,6)
        wx,wz,cz,yy=hood["E"]; E0=np.stack([sg*wx*np.sin(np.radians(a)),np.interp(a,TH,yy),cz-wz*np.cos(np.radians(a))],1); E0=soft(E0,4); E0+=np.stack([sg*.0030*np.sin(th*5+1),.0045*np.sin(th*7+2)+.003*np.sin(th*3),.0025*np.sin(th*4+.5)],1); K1,K2=ring(hood["K1"]),ring(hood["K2"]); ph=np.radians(np.interp(a,TH,(0,46,90,136,180)))*sg; rn=np.full(nc,.128); zn=np.interp(a,TH,(-.205,-.190,-.175,-.165,-.160))+mid[2]
    else: ph=np.radians(a)*sg; rn=np.full(nc,start[0]); cs=np.cos(np.radians(a)); zn=np.full(nc,(start_z if start_z is not None else nk[2]+.055+start[1]))-.012*cs-.018*np.clip(cs,0,1)**1.5
    dr=np.stack([np.sin(ph),-np.cos(ph)],1); UT=of(*obs)
    if hood is None:          # the neck line lies outside whatever is worn at the neck already
        for j in range(nc):
            for z_ in(-.012,0,.012):
                h=UT.ray_cast(Vector((c0[0]+dr[j,0]*.34,c0[1]+dr[j,1]*.34,zn[j]+z_)),Vector((-dr[j,0],-dr[j,1],0)),.34); rn[j]=max(rn[j],min(.34-h[3]+.010,.190)) if h[0] is not None and h[3]>.012 else rn[j]
        rn=soft(np.maximum(rn,soft(rn,3)),5)
    r0=float(np.median(rn))+.012; rs=np.arange(r0,.62,.006); zo=np.linspace(top,.02,70); prof=[]; outl=np.zeros((nc,70))
    for j in range(nc):
        d=dr[j]; hs=[]
        for r in rs: h=HT.ray_cast(Vector((c0[0]+d[0]*r,c0[1]+d[1]*r,top)),Vector((0,0,-1)),.50); hs.append(h[0][2] if h[0] is not None else np.nan)
        prof.append(np.array(hs))
        for k,z_ in enumerate(zo): h=HT.ray_cast(Vector((c0[0]+d[0]*.95,c0[1]+d[1]*.95,float(z_))),Vector((-d[0],-d[1],0)),.93); outl[j,k]=.95-h[3] if h[0] is not None else 0
    outl=np.maximum.reduce([outl]+[(np.roll(outl,k,0) if wrap else outl[np.clip(np.arange(nc)+k,0,nc-1)]) for k in(-2,-1,1,2)]); outl=soft(np.maximum.accumulate(outl,1),6)
    ns=380; smax=2.7; sgr=np.linspace(0,smax,ns); tab=np.empty((nc,ns,3)); LL=np.empty(nc); S0=np.empty(nc); cs=np.cos(np.radians(a)); hz=hem[1]+np.where(cs>0,hem[0]-hem[1],hem[2]-hem[1])*np.abs(cs)**1.6; w=lambda q:q@RZ.T+mid; nb,amp=ripple; ROL=np.zeros((nc,ns))
    for j in range(nc):
        d=dr[j]; hs=prof[j].copy(); ok=~np.isnan(hs); n_=int(np.argmin(ok)) if not ok.all() else len(rs); n_=max(n_,6); hs=np.where(np.isnan(hs),np.interp(rs,rs[ok],hs[ok]) if ok.any() else top-.3,hs); r1=rs[:n_]; z1=np.maximum.accumulate(hs[:n_][::-1])[::-1]+lift; z1=blur(z1,3); z0=max(zn[j],z1[0]+.010); ze=z1[-1]; bk=float(sst(abs(math.degrees(ph[j])),50,110)); fr=float(sst(abs(math.degrees(ph[j])),4,40)) if opened is None else 1.; zz=np.linspace(ze-.02,-1.2,280); fall=ze-zz
        r2=np.interp(-zz,-zo,outl[j])+lift+.004; r2=np.maximum.accumulate(np.maximum(r2,r1[-1]+.010+fall*math.tan(math.radians(flare))+np.clip(fall-.45,0,2)*math.tan(math.radians(back_flare))*bk)); r2=r2+amp*np.sin(ph[j]*nb+.7)*(1+.35*np.sin(ph[j]*5+2))*sst(fall,.06,.75)*fr
        Q=np.concatenate([np.stack([c0[0]+d[0]*r1,c0[1]+d[1]*r1,z1],1),np.stack([c0[0]+d[0]*r2,c0[1]+d[1]*r2,zz],1)]); N0=np.array((c0[0]+d[0]*rn[j],c0[1]+d[1]*rn[j],z0)); seg=lambda p,q,r,s_,t:.5*((2*q)+(-p+r)*t+(2*p-5*q+4*r-s_)*t*t+(-p+3*q-3*r+s_)*t**3); t=np.linspace(0,1,50)[:,None]
        if hood is not None: q0,q1,q2,q3=w(E0[j]),w(K1[j]),w(K2[j]),N0; hp=np.concatenate([seg(2*q0-q1,q0,q1,q2,t),seg(q0,q1,q2,q3,t[1:]),seg(q1,q2,q3,Q[2],t[1:])])
        else: hp=np.linspace(0,1,8)[:-1,None]*(Q[0]-N0)*.98+N0
        Q=np.concatenate([hp,Q[1:]]); l=np.r_[0,np.cumsum(np.linalg.norm(np.diff(Q,axis=0),axis=1))]; lh=l[len(hp)-1]; Q=np.stack([np.interp(sgr,l,Q[:,k]) for k in range(3)],1); Q[1:-1]=blur(Q,8)[1:-1]; tab[j]=Q; S0[j]=lh; zc=Q[:,2]; big=np.nonzero(zc>hz[j])[0]; LL[j]=max(sgr[big[-1]] if len(big) else lh,lh+.05)
    LL=soft(LL,3); S0=soft(S0,6); m1=n1 if hood is not None else 5; t=np.r_[np.linspace(0,1,m1,endpoint=False),np.linspace(0,1,n2)]; nr=m1+n2; Sg=np.where((np.arange(nr)<m1)[:,None],t[:,None]*S0[None],S0[None]+t[:,None]*(LL-S0)[None]); jj=np.broadcast_to(np.arange(nc),(nr,nc)).astype(float); G=look(tab,jj.clip(0,nc-1.002),Sg/smax*(ns-1)); G[:,nc-1]=look(tab[[nc-1,nc-1]],np.zeros(nr),Sg[:,nc-1]/smax*(ns-1)); G=blur(G,2,1,wrap)
    rest_w=G.copy()
    if rolls:          # soft rolls round the neck: extra cloth that settles into folds
        cnt,hgt,sl=rolls; u=t[:,None]*np.ones((1,nc)); x=u*cnt+sl*np.sin(ph[None]+.7)+.35*np.sin(ph[None]*2+u*3+1.); i=np.floor(x); f_=x-i; k_=.60+.40*np.sin(i*2.4+ph[None]*(1.2+.4*np.sin(i))); hgt_=hgt*np.sin(np.pi*f_**.85)**1.2*k_*sst(u,0,.10)*(1-sst(u,.93,1.)); m=grid("t",G,wrap=wrap); n=normals(m).reshape(nr,nc,3); D.objects.remove(m); n*=np.sign((n*np.array((0,0,1.))+n*np.stack([dr[:,0],dr[:,1],dr[:,0]*0],1)[None]).sum(2,keepdims=True)); G=G+n*hgt_[...,None]
    m=grid(name,G,wrap=wrap); p=co(m); q=p-np.array((c0[0],c0[1],0)); q[:,2]=0
    if (normals(m)*q).sum(1).mean()<0: m.data.flip_normals(); m.data.update()
    row=np.repeat(np.arange(nr),nc); e=edges(m)
    if hood is not None and head is not None: side_=np.tile(np.abs(np.degrees(ph))>38,nr); clear(m,of(head),.013,only=(row>0)&(row<m1*.62)&side_,rounds=4,e=e); G=co(m).reshape(nr,nc,3)
    lifted=clear(m,UT,.008,only=row>(m1*.7 if hood is not None else 2),rounds=4,e=e); P=co(m).reshape(nr,nc,3); wd=np.linalg.norm(P-np.roll(P,-1,1),axis=2); W=np.cumsum(wd,1)-wd
    cl_=[*obs,*extra]+([head] if head is not None else []); [collide(c_,.004,fric) for c_ in cl_]
    pin=np.zeros(nr*nc); pin[row<2]=.55 if hood is not None else 1.; 
    if hood is not None: pin=np.maximum(pin,(row<m1*.55)*hold_)
    else: pin=np.maximum(pin,(1-sst(row,2,m1+3))*.6)
    if rolls: pin=np.maximum(pin,.006)
    sim(m,frames,(stuff or K.LINEN)|dict(mass=.30,bend=.75,tension=16),pin,quality=6,dist=.005,shrink=np.repeat(np.where(np.arange(nr)<m1,-.022,shrink),nc),gravity=grav,log=B.S["name"]); clear(m,UT,.0060,only=row>(m1*.7 if hood is not None else 2),rounds=3,e=e)
    for mt in getattr(B,"mitts",[]):          # the cloth hangs over a covered hand like a tent
        TM=of(mt); p=co(m); q=co(mt); mc=q.mean(0); bx=np.array(B.BP("spine_03")[:2]); ha=math.atan2(mc[0]-bx[0],-(mc[1]-bx[1])); u=p[:,:2]-bx; r=np.linalg.norm(u,axis=1); u=u/r[:,None]; da=np.abs((np.arctan2(u[:,0],-u[:,1])-ha+math.pi)%(2*math.pi)-math.pi); push=np.zeros(len(p))
        for i in np.nonzero((p[:,2]>q[:,2].min()-.01)&(p[:,2]<q[:,2].max()+.01)&(da<.8))[0]:
            h=TM.ray_cast(Vector((*(bx+u[i]*.95),p[i,2])),Vector((-u[i,0],-u[i,1],0)),.95)
            if h[0] is not None: push[i]=max(0,.95-h[3]+.009-r[i])
        if push.max()>0:
            print("MITT",B.S["name"],int((push>0).sum()),"points up to mm",round(push.max()*1000),flush=True); base=push.copy(); dg=np.maximum(np.bincount(e.ravel(),minlength=len(p)),1)
            for _ in range(60): av=(np.bincount(e[:,0],push[e[:,1]],len(p))+np.bincount(e[:,1],push[e[:,0]],len(p)))/dg; push=np.maximum(base,av*.985)
            p[:,:2]+=u*push[:,None]; put(m,p)
    p=co(m); p[:,2]=np.maximum(p[:,2],B.lo+ground); put(m,p); [collide(c_,on=False) for c_ in cl_]
    if hood is not None: e0=np.ones(nr*nc); put(m,relax(co(m),e,6,((row>3)&(row<m1*.75))*e0,.5)); put(m,relax(co(m),e,7,((row>=m1*.70)&(row<m1*1.16))*e0,.5)); clear(m,UT,.007,only=row>m1*.6,rounds=3,e=e); clear(m,of(head),.005,only=(row>0)&(row<m1*.62)&side_,rounds=3,e=e)
    if relaxed: put(m,relax(co(m),e,relaxed,1.,.5)); clear(m,UT,.0060,only=row>2,rounds=2,e=e)
    if rolls:          # the cowl keeps soft folds of its own on top of the way it fell
        q=relax(co(m),e,6,1.,.5); put(m,q); n=normals(m); u=np.clip((row-2)/(nr-3),0,1); P_=np.tile(ph,nr); x=u*4.4+.55*np.sin(P_+.8)+.30*np.sin(P_*2+u*2.6+1.); i=np.floor(x); f_=x-i; k_=.55+.45*np.sin(i*2.4+P_*(1.+.4*np.sin(i))); h_=rolls[1]*.42*np.sin(np.pi*f_**.8)**1.25*k_*sst(u,.0,.10)*(1-sst(u,.90,1.)); d_=q-np.array((c0[0],c0[1],nk[2]-.10)); n*=np.sign((n*d_).sum(1,keepdims=True)); put(m,relax(q+n*h_[:,None],e,1,1.,.4))
    m["nr"],m["nc"],m["wrap"],m["m1"]=nr,nc,wrap,m1; m["lifted"]=lifted; setrest(m,np.c_[W.ravel(),Sg.ravel(),np.zeros(nr*nc)]); h=(LL[None]-Sg); edg=h if wrap else np.minimum(h,np.minimum(W-W[:,:1],W[:,-1:]-W)); attr(m,"hem",h); attr(m,"edge",edg); return m
def finish_cloth(B,m,mat,t=.0026,lining=None,dust=(.42,.85,.10),crease=.0011,edge=None,rim_r=.0026,seam=.020,levels=1,rim=True):
    """fine creases, hems, thickness, rolled edges, sand near the ground"""
    nr,nc,wr,m1=m["nr"],m["nc"],m["wrap"],m["m1"]; rd=lambda n,k=1:(lambda a:(m.data.attributes[n].data.foreach_get("vector" if k==3 else "value",a),a.reshape(-1,3) if k==3 else a)[1].astype(float))(np.empty(nr*nc*k,"f")); R=rd("rest",3); ed=rd("edge"); p=co(m)
    if wrap_fix(wr):          # the cloth coordinates must not run backwards over the join: double the join
        dup=lambda a:np.concatenate([a.reshape(nr,nc,-1),a.reshape(nr,nc,-1)[:,:1]],1); q=dup(p); r=dup(R); r[:,-1,0]=r[:,-2,0]+np.linalg.norm(q[:,-1]-q[:,-2],axis=1); o=grid(m.name+"_",q); q0=q.reshape(-1,3); a=q0-np.array((p[:,0].mean(),p[:,1].mean(),0)); a[:,2]=0
        if (normals(o)*a).sum(1).mean()<0: o.data.flip_normals(); o.data.update()
        ed=dup(ed).ravel(); R=r.reshape(-1,3); n=m.name; D.objects.remove(m); o.name=n; m=o; N_=normals(m).reshape(nr,nc+1,3); N_[:,0]=N_[:,-1]=unit(N_[:,0]+N_[:,-1]); N_=N_.reshape(-1,3); p=q0; nc+=1
    else: N_=normals(m)
    rg=ridge(p*np.array((8.,8.,3.5)),3)+.5*ridge(p*np.array((17.,17.,8.)),5)
    if wr: rg=rg.reshape(nr,nc); rg[:,-1]=rg[:,0]; rg=rg.ravel()
    p=p+N_*(rg*crease)[:,None]; put(m,p); setrest(m,R); attr(m,"seam",ed-seam); lo_,top_,base=dust; attr(m,"dust",np.clip(base+top_*(1-sst(p[:,2]-B.lo,.03,lo_)),0,1)); m.data.materials.append(mat); L=p.reshape(nr,nc,3); out=[m]
    if rim:
        lines=[("hem",L[-1],wr),("rim",L[0],wr)]+([] if wr else [("edge l",L[:,0],False),("edge r",L[:,-1],False)])
        for n,q,cl in lines:
            q=q[:-1] if wr else q; o=tube(f"{m.name} {n}",resample(blur(q,2,0,cl),.006,cl),rim_r if n!="rim" else rim_r*1.15,edge or mat,closed=cl,seg=8); setrest(o,co(o)); attr(o,"dust",np.full(len(o.data.vertices),base+(top_*.8 if n=="hem" and q[:,2].mean()<.4 else 0.))); out.append(o)
    sub(m,levels); thick(m,t,lining=lining); return out
wrap_fix=lambda w:bool(w)
def headband(B,name,T,mat,t0,t1,pitch,over=1.6,h0=.003,lift=.0040,seed=2,tilt=14.,R=.095,crease=.0020,turns_g=1):
    """cloth strip wound round the head, higher in front; heights are metres above the eyes along the leaning axis"""
    a=math.radians(tilt); ax=B.RZ@np.array((0,math.sin(a),math.cos(a))); c=B.world((0,.092,0)); L=Limb(T,[c+ax*(t0-.02),c+ax*(t0+t1)/2,c+ax*(t1+.02)],.24,nt=60,nf=110,ref=B.RZ@np.array((0,1.,0)),smooth=6,hull=2); o=strip(name,L,.02,.02+t1-t0,pitch,over,h0,lift,seed,mat,g=turns_g,R=R,wob=.004,crease=crease); r=[thick(o,.0016)]
    if t1-t0>.02:          # rolled lower and upper edge of the winding
        F=np.arange(260)/260*2*math.pi
        for k_,(t_,h_,rr) in enumerate(((.0205,h0+lift*.45,.0036+lift*.22),(.0195+t1-t0,h0+lift*.30,.0030+lift*.12))): q=tube(f"{name} roll {k_}",L.at(t_+.0012*np.sin(F*3+seed),F,h_+.0008*np.sin(F*5+seed)),rr*(1+.10*np.sin(F*4+seed)),mat,closed=True,seg=14); setrest(q,co(q)); attr(q,"dust",np.full(len(q.data.vertices),.3)); r.append(q)
    return r
def tuck(B,h,over,gap=.006):
    """what is worn under a cowl stays under it"""
    nr,nc=over["nr"],over["nc"]; row=np.repeat(np.arange(nr),nc); put(over,relax(co(over),edges(over),6,(row>2)*1.,.5)); nk=B.BP("neck_01"); T=of(over); p=co(h); ax=np.array((nk[0],nk[1]+.004)); d=p[:,:2]-ax; r=np.linalg.norm(d,axis=1); z1=co(over)[:,2].max(); k=0
    for i in np.nonzero((p[:,2]<z1)&(r>.03))[0]:
        u=d[i]/r[i]; q=T.ray_cast(Vector((*(ax+u*.02),p[i,2])),Vector((u[0],u[1],0)),.5)
        if q[0] is not None and q[3]+.02<r[i]+gap: r_=max(q[3]+.02-gap,.03); p[i,:2]=ax+u*r_; k+=1
    put(h,p); print("TUCK",B.S["name"],k,flush=True)
def veil(B,name,T,mat,z0=-.150,z1=-.020,half=112.,h0=.0045,sag=.004,seed=4,folds=.0022):
    """thin cloth over nose and mouth, bridging the hollows of the face"""
    c=B.world((0,.080,0)); ax=np.array((0,0,1.)); L=Limb(T,[c+ax*(z0-.01),c+ax*(z0+z1)/2,c+ax*(z1+.01)],.20,nt=60,nf=140,ref=B.RZ@np.array((0,-1.,0)),smooth=5,hull=3); m_,n_=70,190; F=np.radians(np.linspace(-half,half,n_)); u=np.linspace(0,1,m_)[:,None]; TT=.01+u*(z1-z0)-(.022*np.abs(F/F[-1])**2)[None]*(u-.15); FF=np.broadcast_to(F,TT.shape); x=u*5.5+.55*np.cos(F*1.2)[None]+.25*np.sin(F*3+u*4); H_=h0+sag*np.sin(np.pi*u)+folds*(np.abs(np.sin(np.pi*x))**.8)*(1-.4*np.cos(FF)); P=L.at(TT,FF,H_); o=grid(name,P,mat); setrest(o,np.stack([FF*.095,TT,TT*0],-1).reshape(-1,3)); attr(o,"seam",(np.minimum(u,1-u)*(z1-z0)*np.ones((1,n_))-.006).ravel()); attr(o,"dust",np.full(m_*n_,.15)); sub(o,1); return thick(o,.0016)

def skirt(B,name,obs,lay,z0,z1,mat=None,flare=9.,ripple=(13,.03),opened=None,nc=190,nr=70,frames=40,stuff=None,room=.010,center=None,top_extra=0.,self_=0.):
    """cloth that hangs from a line round the body at height z0 down to z1 (numbers, or front/side/back)"""
    T=of(*lay); c0=np.array(center if center is not None else (B.BP("spine_02")[:2]*.5+B.BP("pelvis")[:2]*.5)); th=np.linspace(math.radians(opened[0]),2*math.pi-math.radians(opened[1]),nc) if opened else np.arange(nc)/nc*2*math.pi; wrap=not opened; cs=np.cos(th); tri=lambda z:np.full(nc,float(z)) if np.isscalar(z) else z[1]+np.where(cs>0,z[0]-z[1],z[2]-z[1])*np.abs(cs)**1.6; za,zb=tri(z0),tri(z1); dr=np.stack([np.sin(th),-np.cos(th)],1); u=np.linspace(0,1,nr); R=np.zeros((nr,nc)); ZZ=za[None]+(zb-za)[None]*u[:,None]
    for j in range(nc):
        for i in range(nr):
            h=T.ray_cast(Vector((c0[0]+dr[j,0]*.8,c0[1]+dr[j,1]*.8,ZZ[i,j])),Vector((-dr[j,0],-dr[j,1],0)),.78); R[i,j]=.8-h[3] if h[0] is not None else 0
    R=np.maximum.reduce([R]+[np.roll(R,k,1) if wrap else R[:,np.clip(np.arange(nc)+k,0,nc-1)] for k in(-2,-1,1,2)]); R=np.maximum.accumulate(R,0)+room; R=blur(R,6,1,wrap); fall=za[None]-ZZ; R=np.maximum(R,R[:1]+top_extra+fall*math.tan(math.radians(flare))); R=np.maximum.accumulate(R,0)+ripple[1]*np.sin(th*ripple[0]+.6)[None]*(1+.35*np.sin(th*4+2))[None]*sst(fall,.02,.45); G=np.stack([c0[0]+dr[None,:,0]*R,c0[1]+dr[None,:,1]*R,ZZ],2); m=grid(name,G,wrap=wrap); p=co(m); q=p-np.array((c0[0],c0[1],0)); q[:,2]=0
    if (normals(m)*q).sum(1).mean()<0: m.data.flip_normals(); m.data.update()
    e=edges(m); UT=of(*obs); row=np.repeat(np.arange(nr),nc); clear(m,UT,.007,only=row>1,rounds=3,e=e); P=co(m).reshape(nr,nc,3); wd=np.linalg.norm(P-np.roll(P,-1,1),axis=2); W=np.cumsum(wd,1)-wd; Sg=np.concatenate([np.zeros((1,nc)),np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=2),0)],0); [collide(c_,.004,8) for c_ in obs]; pin=(row<2)*1.; sim(m,frames,(stuff or K.LINEN|dict(mass=.32,bend=.8)),pin,quality=6,dist=.005,shrink=-.004,log=B.S["name"]); clear(m,UT,.0055,only=row>1,rounds=2,e=e); p=co(m); p[:,2]=np.maximum(p[:,2],B.lo+.016); put(m,p); [collide(c_,on=False) for c_ in obs]
    m["nr"],m["nc"],m["wrap"],m["m1"]=nr,nc,wrap,2; setrest(m,np.c_[W.ravel(),Sg.ravel(),np.zeros(nr*nc)]); h=Sg[-1:]-Sg; attr(m,"hem",h); attr(m,"edge",h if wrap else np.minimum(h,np.minimum(W-W[:,:1],W[:,-1:]-W))); return m
def sewn(B,npz,name,mat,t=.0024,folds=(("lowerarm",.105,.0060),("upperarm",.10,.0030)),hem_r=.0034,dust=.30,smooth=0):
    """a garment made by cut.py on the relaxed body, with creases at the joints and rolled hems"""
    N=np.load(npz); o=mesh(name,N["v"],[*map(tuple,N["f"]),*map(tuple,N["f3"])],mat); RC=N["rest"]; setrest(o,RC); raw=mesh("raw "+name,N["v"],[*map(tuple,N["f"]),*map(tuple,N["f3"])]); p=co(o); fo=np.zeros(len(p))
    for sf in("_l","_r"):
        for n,r,a in folds: fo+=np.exp(-(np.linalg.norm(p-B.BP(n+sf),axis=1)/r)**2)*a
    put(o,p+normals(o)*(fo*(ridge(p*np.array((12.,12.,26.)),4)*.8)+.0010*ridge(p*np.array((9.,9.,5.)),7))[:,None]); attr(o,"seam",np.abs(RC[:,0])-(.180+.16*np.clip(.79*B.tall-RC[:,2],-.6,.4))); attr(o,"seam2",RC[:,0]-.4*sst(-RC[:,1],0,.05)); attr(o,"dust",np.full(len(RC),dust)); lp=[co(o)[c].copy() for c in loops(o) if len(c)>12]; sub(o,1); thick(o,t); out=[o]
    for i,c in enumerate(lp):
        if abs(c.mean(0)[0])>.05 or name=="trousers": h=tube(f"{name} hem {i}",resample(blur(c,3,0,True),.005,True),hem_r,mat,closed=True,seg=8); setrest(h,co(h)); attr(h,"dust",np.full(len(h.data.vertices),dust)); out.append(h)
    return out,raw
