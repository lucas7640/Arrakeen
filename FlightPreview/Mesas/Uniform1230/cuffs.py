# real shirt cuffs: a band with a turned edge, a slit, an overlap that a button holds shut, a placket up the sleeve
import bpy,numpy as np
import sharp as U
from sharp import S,D,unit,smooth
R2D=180/np.pi;T0,T1=.004,.068;SLIT=np.radians(62);OV=.017;TH=.0024
def frame(s_):
    B=S['rig'].data.bones;h=lambda n:np.array(B[n+s_].matrix_local)[:3,3]*1.5;w,e=h('hand_'),h('lowerarm_');ax=unit(e-w);ac=h('index_01_')-h('pinky_01_');ac=unit(ac-ax*(ac@ax));n=np.cross(ax,ac)*(1 if s_=='l' else -1);return w,ax,ac,n      # ac to the thumb, n to the back of the hand
def cyl(v,F):w,ax,ac,n=F;d=v-w;x,y=d@ac,d@n;return d@ax,np.arctan2(y,x),np.hypot(x,y)
def pt(t,a,r,F):w,ax,ac,n=F;t,a,r=[np.asarray(x,float)[...,None] for x in(t,a,r)];return w+ax*t+(ac*np.cos(a)+n*np.sin(a))*r
def ringfit(t,a,r,k,q=.9,h=4):
    """smooth outline r(angle) from points"""
    A=[];b=[]
    for x in np.radians(np.arange(-180,180,10)):
        m=k&(np.abs((a-x+np.pi)%(2*np.pi)-np.pi)<.12)
        if m.any():b.append(np.quantile(r[m],q));A.append(x)
    A=np.array(A);X=lambda g:np.stack([np.ones_like(g)]+[f(i*g) for i in range(1,h) for f in(np.cos,np.sin)],-1);c=np.linalg.lstsq(X(A),np.array(b),rcond=None)[0];return lambda g:X(np.asarray(g,float))@c
wrap=lambda x:(x+np.pi)%(2*np.pi)-np.pi
def cuffs():
    wool=S['coat'].data.materials[0];gold=D.materials['Hayt | old gold.001'];thread=U.plain('Hayt | cuff topstitch',(.50,.44,.34));dark=U.plain('Hayt | buttonhole thread',(.40,.32,.21));coat=S['coat'];p=S['p'];hands=D.objects['Hayt | hands'];hp=U.getP(hands);G,W=S['WG'];pn=p.copy()
    for s_,num,sg in(('l','1',1),('r','-1',-1)):
        F=frame(s_);old=S['part']('Hayt | cuff '+num);op=U.getP(old);t,a,r=cyl(hp,F);side=np.sign(hp[:,0])==sg;skin=ringfit(t,a,r,side&(t>.002)&(t<.056)&(r<.045),.98);ct,ca,cr=cyl(op,F);cone=ringfit(ct,ca,cr,(ct>.08)&(ct<.108),.95)
        base=lambda g,t_:skin(g)+.0062+.0030*smooth(t_,0,.07)                    # inner face of the band, nearly straight
        rm=float(np.mean(base(np.linspace(-np.pi,np.pi,90),.035)));per=2*np.pi*rm;print('CUFF',s_,'mean radius mm',round(rm*1000,1),'skin',(skin(np.radians([0,90,180,-90]))*1000).round(1))
        # the band: s runs once round and overlaps itself; the end with the buttonhole lies on top
        LEN=per+OV;ns,nt=150,26;ss=np.r_[np.linspace(0,.03,24,endpoint=False),np.linspace(.03,LEN-.034,ns-60,endpoint=False),np.linspace(LEN-.034,LEN,37)];ns=len(ss);tt=np.linspace(0,1,nt)
        def surf(s,t_):
            g=SLIT-(s-OV*.5)/rm;up=smooth(s,LEN-.034,LEN-.019)*(TH+.0007);fl=.0011*smooth(s,LEN-.012,LEN)*(1-smooth(t_,.0,.03));return g,base(g,t_)+up+fl
        rc=.007;low=T0+rc*(1-np.sqrt(np.clip(1-(np.clip(ss-(LEN-rc),0,rc)/rc)**2,0,1)));low=np.maximum(low,T0+rc*(1-np.sqrt(np.clip(1-(np.clip(rc-ss,0,rc)/rc)**2,0,1))))
        TT=low[:,None]+(T1-low)[:,None]*tt[None];SS=np.repeat(ss[:,None],nt,1);g,ri=surf(SS,TT)
        e=np.minimum(np.minimum(SS,LEN-SS),np.minimum(TT-low[:,None],T1-TT));roll=.0007*np.exp(-((e-.0012)/.0016)**2)-.00055*np.exp(-((e-.0050)/.0009)**2)                       # turned edge, and the line where it is sewn down
        outer=pt(TT,g,ri+TH+roll,F);inner=pt(TT,g,ri,F);n0=ns*nt;v=np.concatenate([outer.reshape(-1,3),inner.reshape(-1,3)]);f=[];ID=lambda i,j:i*nt+j
        for i in range(ns-1):
            for j in range(nt-1):q=(ID(i,j),ID(i+1,j),ID(i+1,j+1),ID(i,j+1));f+=[q,tuple(x+n0 for x in q[::-1])]
        rim=[ID(i,0) for i in range(ns)]+[ID(ns-1,j) for j in range(1,nt)]+[ID(i,nt-1) for i in range(ns-2,-1,-1)]+[ID(0,j) for j in range(nt-2,0,-1)];m=len(rim);V=[v];mid=(v[rim]+v[[x+n0 for x in rim]])/2;cen=np.roll(mid,1,0)+np.roll(mid,-1,0)
        out=np.zeros((m,3));Iq=[(x//nt,x%nt) for x in rim];Pg=lambda i,j:(outer[i,j]+inner[i,j])/2
        for k,(i,j) in enumerate(Iq):
            d=np.zeros(3)
            if j==0:d+=unit(Pg(i,0)-Pg(i,1))
            if j==nt-1:d+=unit(Pg(i,nt-1)-Pg(i,nt-2))
            if i==0:d+=unit(Pg(0,j)-Pg(1,j))
            if i==ns-1:d+=unit(Pg(ns-1,j)-Pg(ns-2,j))
            out[k]=unit(d)
        a_,b_=v[rim],v[[x+n0 for x in rim]];e1=.8*a_+.2*b_+out*.0008;e2=.2*a_+.8*b_+out*.0008;st=len(v);v=np.concatenate([v,e1,e2])
        for k in range(m):
            q=(k+1)%m;f+=[(rim[q],rim[k],st+k,st+q),(st+q,st+k,st+m+k,st+m+q),(st+m+q,st+m+k,rim[k]+n0,rim[q]+n0)]
        band=U.make('Hayt | shirt cuff '+num,v,f,[wool]);fix(band)
        # sewing: along the wrist edge, the overlap and the top
        def on(s,t_,h=0.):gg,rr=surf(np.asarray(s,float),np.asarray(t_,float));q=pt(t_,gg,rr+TH+h,F);return q,unit(pt(t_,gg,rr+1,F)-pt(t_,gg,rr,F))
        k=60;e=.0050;s1=np.linspace(.004,LEN-e-.004,240);L=[];
        path=np.r_[np.c_[s1,np.full(len(s1),T0+e)],np.c_[np.linspace(LEN-e-.004,LEN-e,8)[1:],T0+e+.004*(1-np.sqrt(np.clip(1-np.linspace(0,1,8)[1:]**2,0,1)))],np.c_[np.full(40,LEN-e),np.linspace(T0+e+.004,T1-e,41)[1:]],np.c_[s1[::-1],np.full(len(s1),T1-e)]]
        q,nn=on(path[:,0],path[:,1],-.0003);L+=U.stitches(q,nn)
        # button and buttonhole
        bs,bt=LEN-.0135,(T0+T1)/2;c,n_=on(np.array([bs]),np.array([bt]));c,n_=c[0],n_[0];ux=unit(on(np.array([bs+.002]),np.array([bt]))[0][0]-on(np.array([bs-.002]),np.array([bt]))[0][0]);uy=np.cross(n_,ux)
        H=[];hx=np.r_[np.linspace(-.0095,.0095,30),np.full(3,.0095),np.linspace(.0095,-.0095,30),np.full(3,-.0095)];hy=np.r_[np.full(30,.0010),np.linspace(.0010,-.0010,3),np.full(30,-.0010),np.linspace(-.0010,.0010,3)];hp_=c+ux*hx[:,None]+uy*hy[:,None]-ux*.0015;q,nn=on(bs+hx-.0015,bt+hy*1.,.0001);H.append(U.tube(q,.00085,6,closed=True,N=nn))
        import buttons as BU;H=[];BT=[]                                                        # two gold dress buttons on the outside of the wrist, one above the other
        for bt in(.0205,.0520):q,nn=on(np.array([bs-.004,bs,bs+.004,bs,bs]),np.array([bt,bt-.004,bt,bt+.004,bt]));BT.append(BU.dress(q[4]+nn[4]*.0004,nn[4],F[1],.0064)+([],))
        # sleeve: gathered into the band, a little full above it, never wider than the old cuff was where Paul holds it
        t,a,r=cyl(p,F);arm=(np.sign(p[:,0])==sg)&(S['arm2']>.6)&(t<.20)&(r<.09)
        rin=base(a,t)-.0011;held=np.minimum(cone(a)-.0010,r+.0110);full=np.minimum(cone(a)-.0010,r);w1=smooth(t,T1-.004,T1+.050);w2=1-smooth(t,.112,.165);tgt=rin*(1-w1)+full*w1;pl=np.cos(a*15+.8*np.sin(a*3))*.0013*np.exp(-((t-T1-.006)/.026)**2)*(t>T1-.002);d=np.abs(wrap(a-SLIT))*np.maximum(r,.03);pl*=smooth(d,.010,.020);new=np.where(t<T1,rin,r*(1-w2)+tgt*w2)+pl;m=arm&(np.abs(new-r)>1e-6);pn[m]=pt(t[m],a[m],new[m],F)
        if s_=='r':                                                                # the cloth under Paul's hand keeps the shape he grips; away from the slit, and only during the clasp
            z_=np.degrees(np.abs(wrap(a+np.radians(150))));hv=np.where(t<T1,rin,r*(1-w2)+(rin*(1-smooth(t,T1-.002,T1+.016))+held*smooth(t,T1-.002,T1+.016))*w2);hold=new+(np.maximum(hv,new)-new)*(1-smooth(z_,42,68));pk=pn.copy();pk[m]=pt(t[m],a[m],hold[m],F);S['held']=pk-pn;print('CUFF held shape mm, most',((hold-new)[m]*1000).max().round(1))
        k_=arm*smooth(t,T1-.003,T1+.004)*(1-smooth(t,T1+.030,T1+.060));q_=U.ease(coat,pn,k_,18);pn=q_                                                    # little creases in the cloth right above the cuff
        me=coat.data;at=me.attributes['rn'].data;rn=np.empty(len(p)*3,'f');at.foreach_get('vector',rn);rn=rn.reshape(-1,3);E=np.array([e.vertices[:] for e in me.edges]);z=arm&(t<.15);E=E[z[E].all(1)];n2=rn.copy()
        for _ in range(60):q=n2.copy();np.add.at(q,E[:,0],n2[E[:,1]]);np.add.at(q,E[:,1],n2[E[:,0]]);n2=unit(q)
        rn[z]=n2[z];at.foreach_set('vector',rn.astype('f').ravel())
        print('CUFF sleeve moved mm',np.percentile((new-r)[m]*1000,[0,50,100]).round(1));S.setdefault('cuffinfo',{})[s_]=dict(F=F)
        # placket: the slit goes on up the sleeve, with its own strip and small button
        from mathutils.kdtree import KDTree
        idx=np.where(arm&(t>.05))[0];Tn,An,Rn=t[idx],a[idx],new[idx]
        def slv(t_,g):
            t_,g=np.broadcast_arrays(np.asarray(t_,float),np.asarray(g,float));o=np.empty(t_.shape)
            for i in np.ndindex(t_.shape):
                d2=(Tn-t_[i])**2+(wrap(An-g[i])*.045)**2;w=np.exp(-d2/(2*.0032**2));o[i]=(w*Rn).sum()/w.sum()
            return o
        PL,PW=.062,.0085;pi,pj=np.linspace(T1-.0015,T1+PL,34),np.linspace(-1,1,13);TP,XP=np.meshgrid(pi,pj,indexing='ij');gp=SLIT+XP*PW/.046;rr=slv(TP,gp);tipd=np.minimum(T1+PL-TP,PW*(1-np.abs(XP)));h=.0016*smooth(tipd,-.0004,.0012)-.0004+.0004*np.exp(-((tipd-.001)/.001)**2);O=pt(TP,gp,rr+h+.0006,F);ni,nj=TP.shape;fv=O.reshape(-1,3);ff=[(i*nj+j,(i+1)*nj+j,(i+1)*nj+j+1,i*nj+j+1) for i in range(ni-1) for j in range(nj-1)]
        lo=pt(TP,gp,rr-.0012,F).reshape(-1,3);bd=[(i,0) for i in range(ni)]+[(ni-1,j) for j in range(1,nj)]+[(i,nj-1) for i in range(ni-2,-1,-1)]+[(0,j) for j in range(nj-2,0,-1)];bi=[i*nj+j for i,j in bd];k0=len(fv);fv=np.concatenate([fv,lo[bi]]);mm=len(bi);ff+=[(bi[k],bi[(k+1)%mm],k0+(k+1)%mm,k0+k) for k in range(mm)]
        plk=U.make('Hayt | sleeve placket '+num,fv,ff,[wool]);fix(plk)
        e=.0024/PW;pp=np.r_[np.c_[np.linspace(T1+.002,T1+PL-.0024,50),np.full(50,-1+e)],np.c_[np.full(12,T1+PL-.0024),np.linspace(-1+e,1-e,13)[1:]],np.c_[np.linspace(T1+PL-.0024,T1+.002,50)[1:],np.full(49,1-e)]];gg=SLIT+pp[:,1]*PW/.046;q0=slv(pp[:,0],gg);q=pt(pp[:,0],gg,q0+.0018,F);nn=unit(pt(pp[:,0],gg,q0+1,F)-pt(pp[:,0],gg,q0,F));L+=U.stitches(q,nn)
        tb=T1+.030;g0=np.array([SLIT]);r0=slv(np.array([tb]),g0);c=pt(np.array([tb]),g0,r0+.0019,F)[0];n_=unit(pt(np.array([tb]),g0,r0+1,F)[0]-c);ux=unit(np.cross(F[1],n_))
        v,f=U.join(L);sew=U.make('Hayt | cuff stitching '+num,v,f,[thread]);v,f,mi=[],[],[];nv=0
        for bv,bf,bm_ in BT:v.append(bv);f+=[tuple(i+nv for i in q) for q in bf];nv+=len(bv)
        bt_=U.make('Hayt | cuff buttons '+num,np.concatenate(v),f,[gold]);fix(bt_);bt_.data.set_sharp_from_angle(angle=np.radians(40));bt_['parts']=[len(b[0]) for b in BT]
        WG=U.weights(old)
        for o in(band,sew,bt_):U.finish(o,old,op,WG)
        near=arm&(t>.05)
        U.finish(plk,coat,pn[near],(G,W[near]))
        q=U.getP(sew);tq=cyl(q,F)[0];up=tq>T1
        for o in(sew,bt_):lift(o,F,coat,pn,near,G,W)
        stiff(bt_);U.rest(band);U.rest(plk);U.retire('Hayt | cuff '+num)
    U.own(coat,' | sharper cut, sleeves');U.setP(coat,pn);S['p']=pn;clasp(coat)
def lift(o,F,coat,pn,near,G,W):
    """what is sewn to the sleeve moves with the sleeve, not with the cuff"""
    from mathutils.kdtree import KDTree
    q=U.getP(o);t=cyl(q,F)[0];idx=np.where(t>T1)[0];p=pn[near];Wn=W[near];K=KDTree(len(p))
    for i,x in enumerate(p):K.insert(x,i)
    K.balance();g2,w2=U.weights(o);names=list(dict.fromkeys(g2+G));w=np.zeros((len(q),len(names)));w[:,[names.index(g) for g in g2]]=w2
    for i in idx:
        x=np.zeros(len(G));s=0
        for c,j,d in K.find_n(q[i],4):x+=Wn[j]/(d+.0005);s+=1/(d+.0005)
        w[i]=0;w[i,[names.index(g) for g in G]]=x/s
    U.setw(o,names,w)
def stiff(o):
    g,w=U.weights(o);n=0
    for k in o['parts']:w[n:n+k]=w[n:n+k].mean(0);n+=k
    U.setw(o,g,w)
def fix(o):
    import bmesh
    b=bmesh.new();b.from_mesh(o.data);bmesh.ops.recalc_face_normals(b,faces=b.faces);b.to_mesh(o.data);b.free()
def button(c,n,ux,r):
    """a turned metal shirt button: raised rim, sunk middle, four holes with thread"""
    uy=np.cross(n,ux);prof=[(0,.00055),(.45,.00055),(.62,.0007),(.72,.0014),(.84,.0017),(.95,.0014),(1.,.0008),(.97,.0001),(.80,-.0004),(0,-.0004)];k=28;a=np.linspace(0,2*np.pi,k,endpoint=False);v=[];f=[];P=lambda x,y,h:c+ux*x+uy*y+n*h
    for q,h in prof[1:-1]:v+=[P(np.cos(t)*q*r,np.sin(t)*q*r,h) for t in a]
    m=len(prof)-2
    for i in range(m-1):f+=[(i*k+j,(i+1)*k+j,(i+1)*k+(j+1)%k,i*k+(j+1)%k) for j in range(k)]
    f+=[tuple(range(k)),tuple((m-1)*k+j for j in range(k-1,-1,-1))];mi=[0]*len(f);d=.21*r
    for sx in(-1,1):
        w,g=U.tube(np.array([P(sx*d,-d*1.1,.00045),P(sx*d,-d*.6,.0011),P(sx*d,0,.0013),P(sx*d,d*.6,.0011),P(sx*d,d*1.1,.00045)]),.00045,6,N=np.tile(n,(5,1)));k0=len(v);v+=list(w);f+=[tuple(i+k0 for i in q) for q in g];mi+=[1]*len(g)
    return np.array(v),f,mi

def clasp(coat):
    """a shape for the handshake, in and out together with Paul's own sleeve"""
    n=len(coat.data.vertices);co=np.empty(n*3,'f');coat.data.vertices.foreach_get('co',co);coat.shape_key_add(name='Basis',from_mix=False);k=coat.shape_key_add(name='Held in the clasp',from_mix=False);U_=U.mtx(coat);k.data.foreach_set('co',(co.reshape(-1,3)+(S['held']/1.5)@np.linalg.inv(U_)[:3,:3].T).astype('f').ravel());k.value=0
    for f in range(6566,6594,3):u=min(1,max(0,(f-6570)/20));k.value=u*u*(3-2*u);k.keyframe_insert('value',frame=f)