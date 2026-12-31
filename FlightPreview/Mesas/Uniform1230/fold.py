# white coat over a tan stillsuit (Lucas, 2026-12-31): no zipper, a flap that overlaps, green at the seam with a little gold, an opening under the collar.
# Layers from the inside: shirt mesh, tan stillsuit, the coat's right side ('under panel'), the coat's left side (the flap). fold_zipper.py is the version with the magnetic zipper.
import bpy,bmesh,numpy as np
import sharp as U
from sharp import S,D,smooth,unit
FLAP=[(.0445,1.580),(.0410,1.556),(-.090,1.452),(-.038,1.140)];UNDER=[(-.0465,1.580),(-.0425,1.556),(-.022,1.440)]        # edges (x,z)
HF,HU,HT=.0050,.0028,.0010;DEEP=.0036;GREEN=(.0066,.0585,.0365,1.)
def soft(P,w=41):
    q=U.resample(np.array([(x,0,z) for x,z in P]),500);k=np.hanning(w)[1:-1];k/=k.sum();return np.stack([np.convolve(np.pad(q[:,i],w//2-1,'reflect',reflect_type='odd'),k,'valid') for i in(0,2)],1)
PF,PU=soft(FLAP),soft(UNDER,31)
edge_x=lambda z:np.interp(z,PF[::-1,1],PF[::-1,0]);under_x=lambda z:np.interp(z,PU[::-1,1],PU[::-1,0])
def field(cast,xs,zs,clamp=True):
    """smooth height field y(x,z) of what cast() hits, gaps closed"""
    Y=np.array([[cast(x,z) for z in zs] for x in xs],float);ok=~np.isnan(Y);V=np.where(ok,Y,0.);W=ok.astype(float);k=np.exp(-(np.arange(-6,7)*.002)**2/(2*.004**2))
    c=lambda a:np.apply_along_axis(lambda q:np.convolve(np.pad(q,6,'edge'),k,'valid'),1,np.apply_along_axis(lambda q:np.convolve(np.pad(q,6,'edge'),k,'valid'),0,a))
    for _ in range(12):cw=c(W);f=c(V)/np.maximum(cw,1e-9);new=cw>1e-3;W=np.where(ok,1.,np.where(new,.2,0.));V=np.where(ok,np.nan_to_num(Y),f*W)
    assert (W>0).all(),'gap left open';G=c(V)/c(W);q_=(1-smooth(np.hypot(np.abs(xs)[:,None]-.090,zs[None]-1.545),.034,.048))*smooth(np.abs(xs),.080,.096)[:,None];G=G+np.minimum(0,c(np.where(ok,np.minimum(Y-G,0),0))*1.5)*q_ if clamp else G      # not over the shirt's crease beside the collar
    def F(x,z):
        a=np.clip((np.asarray(x)-xs[0])/.002,0,len(xs)-1.001);b=np.clip((np.asarray(z)-zs[0])/.002,0,len(zs)-1.001);i=a.astype(int);j=b.astype(int);u=a-i;v=b-j
        return G[i,j]*(1-u)*(1-v)+G[i+1,j]*u*(1-v)+G[i,j+1]*(1-u)*v+G[i+1,j+1]*u*v
    return F
foot=lambda x:1.560+.55*np.maximum(0,np.abs(x)-.052)                                          # about where the collar covers the coat
tuck=lambda x,z:1-.6*smooth(z,foot(x)-.014,foot(x)-.002)
thin=lambda x,z:1.+0*np.abs(x)*z                       # runs out softly beside the collar
sunk=lambda x,z:.0007*(1-thin(x,z))
hflap=lambda x,z:HF*thin(x,z)*(1-smooth(x,.040,.112))*(1-.55*smooth(z,foot(x)-.005,foot(x)+.004)*(1-smooth(x,.050,.064))-.85*smooth(z,foot(x)-.016,foot(x)-.003)*smooth(x,.050,.064))-.0009*smooth(x,.040,.112)-sunk(x,z)
hunder=lambda x,z:HU*thin(x,z)*(1-smooth(-x,.080,.110))*tuck(x,z)-.0009*smooth(-x,.080,.110)-sunk(x,z)
def on(F,x,z,h):
    x=np.asarray(x,float);z=np.asarray(z,float);e=.002;n=unit(np.stack([(F(x+e,z)-F(x-e,z))/(2*e),-np.ones_like(x),(F(x,z+e)-F(x,z-e))/(2*e)],-1));return np.stack([x,F(x,z),z],-1)+n*np.asarray(h)[...,None],n
def sweep(q,A,N,prof):
    m=len(prof);v=np.stack([q+A*a+N*h for a,h in prof],1).reshape(-1,3);return v,[(i*m+j,i*m+j+1,(i+1)*m+j+1,(i+1)*m+j) for i in range(len(q)-1) for j in range(m-1)]
def cloth(name,col=None):
    m=D.materials.get(name)
    if not m:
        m=D.materials['Hayt | white Guild wool'].copy();m.name=name
        if col:
            for i in m.node_tree.nodes['Mix'].inputs:
                if i.type=='RGBA' and not i.is_linked:i.default_value=col
    return m
def fix(o):
    bm=bmesh.new();bm.from_mesh(o.data);bmesh.ops.recalc_face_normals(bm,faces=bm.faces[:]);bm.to_mesh(o.data);bm.free()
def sheet(name,X,Z,F,h,keep,mat):
    P,_=on(F,X,Z,h(X,Z));n=X.shape[1];f=[(i*n+j,i*n+j+1,(i+1)*n+j+1,(i+1)*n+j) for i in range(X.shape[0]-1) for j in range(n-1) if keep((X[i,j]+X[i+1,j+1])/2,(Z[i,j]+Z[i+1,j+1])/2)];o=U.make(name,P.reshape(-1,3),f,[mat]);bm=bmesh.new();bm.from_mesh(o.data);bmesh.ops.delete(bm,geom=[v for v in bm.verts if not v.link_faces],context='VERTS');bmesh.ops.recalc_face_normals(bm,faces=bm.faces[:]);bm.to_mesh(o.data);bm.free();me=o.data;me.update()
    if me.polygons[len(me.polygons)//2].normal[1]>0:me.flip_normals()
    U.rest(o);return o
def limit(F):
    """how far the coat may stand off where it runs under the collar: always below the collar's surface at the gold line"""
    c=S['cord'];f=c[(c[:,1]<-.085)];L={}
    for sg in(1,-1):
        q=f[f[:,0]*sg>0];q=q[np.argsort(q[:,0]*sg)];L[sg]=(q[:,0]*sg,q[:,2],F(q[:,0],q[:,2])-q[:,1]);print('FOLD room under the collar mm',sg,[(round(a*1000),round(z*1000),round(h*1000,1)) for a,z,h in zip(*[v[::12] for v in L[sg]])])
    pick=lambda x,k:np.where(np.asarray(x)>0,np.interp(np.abs(x),L[1][0],L[1][k]),np.interp(np.abs(x),L[-1][0],L[-1][k]))
    return (lambda x:pick(x,1)),(lambda x:pick(x,2))
def opening(m=0.):
    """what the coat leaves open: x range for a height z"""
    return (lambda x,z:np.maximum(under_x(z)-x,x-edge_x(z))-m)
def fold():
    U.retire('Hybrid | Gold chest seam 1','Hybrid | Gold chest seam -1','Hayt | chest disc 1','Hayt | chest disc -1');coat=S['coat'];wool=coat.data.materials[0];gold=D.materials['Hayt | old gold'];T=S['full']=U.outer(S['p'],coat);past=opening()
    def shirt(x,z):r=T.ray_cast((x,-1,z),(0,1,0));return r[0][1] if r[0] and r[0][1]<-.05 else np.nan
    F0=field(shirt,np.arange(-.132,.1261,.002),np.arange(1.124,1.5841,.002),False);F=S['front']=lambda x,z:F0(x,z)+.0024*smooth(z,1.512,1.548)*(1-smooth(np.abs(x),.048,.074));zc,room=limit(F);g_=np.arange(-.130,.1301,.001);k_=np.exp(-(np.arange(-24,25)/8.)**2/2);z_l=np.convolve(np.pad(np.minimum(zc(g_),1.572),24,'edge'),k_/k_.sum(),'valid');zl=lambda x:np.interp(x,g_,z_l)
    def even(extra,top):
        """that room as a calm curve over x, so the coat slopes under the collar without lumps"""
        g=np.arange(-.130,.1301,.001);v=np.clip(room(g)-extra,-.0012,top);v=np.minimum(v,np.array([v[max(0,i-6):i+7].min() for i in range(len(g))])+.0006);k=np.exp(-(np.arange(-24,25)/8.)**2/2);v=np.convolve(np.pad(v,24,'edge'),k/k.sum(),'valid');print('FOLD under the collar, height mm',(v[::13]*1000).round(1).tolist());return lambda x:np.interp(x,g,v)
    def tucked(h,extra):
        lim=even(extra,HF)
        def g(x,z):
            a=h(x,z);k=smooth(z,zl(x)-.040,zl(x)-.002)*(1-smooth(np.abs(x),.096,.108));return a*(1-k)+np.minimum(a,lim(x))*k
        return g
    up=lambda z:smooth(z,1.385,1.420)                                  # above the vents the fronts run out further towards the arms
    ff=lambda x,z:smooth((x-.040-.045*up(z))/(.066-.027*up(z)),0,1);fu=lambda x,z:smooth((-x-.078-.014*up(z))/(.028+.004*up(z)),0,1)
    base_f=lambda x,z:HF*thin(x,z)*(1-ff(x,z))-.0009*ff(x,z)-sunk(x,z);base_u=lambda x,z:HU*thin(x,z)*(1-fu(x,z))-.0009*fu(x,z)-sunk(x,z)
    hf,hu=tucked(base_f,.0024),tucked(base_u,.0014);G0,W0=S['WG'];p0=S['p'].copy()
    # the plain shirt under the two coat fronts goes, so the stillsuit really lies behind the coat
    bm=bmesh.new();bm.from_mesh(coat.data);bm.verts.ensure_lookup_table();k=(np.abs(p0[:,0])<.078)&(p0[:,1]<-.055)&(p0[:,2]>1.165)&(p0[:,2]<zc(p0[:,0])+.012);k|=(np.abs(p0[:,0])<.106)&(p0[:,1]<-.055)&(p0[:,2]>1.500)&(p0[:,2]<zc(p0[:,0])+.012);k|=(np.abs(p0[:,0])<.034)&(p0[:,1]<-.085)&(p0[:,2]>1.50);bmesh.ops.delete(bm,geom=[bm.verts[int(i)] for i in np.where(k)[0]],context='VERTS');bm.to_mesh(coat.data);bm.free();coat.data.update();S['p']=U.getP(coat);S['WG']=U.weights(coat);print('FOLD shirt taken out under the fronts',int(k.sum()))
    # ---- the stillsuit: from the neck band down behind the coat
    ic=S['part']('Hayt | original collar, inner');U.own(ic);I=U.tree(U.getP(ic),ic);tan=ic.data.materials[0];Zt=lambda x:1.6000+1.6*np.asarray(x)**2
    def inner(x,z):r=I.ray_cast((x,-1,z),(0,1,0));return r[0][1] if r[0] and r[0][1]<-.05 else np.nan
    FI=field(inner,np.arange(-.066,.0661,.002),np.arange(1.540,1.6401,.002),False)
    def FS(x,z):
        x=np.asarray(x,float);z=np.asarray(z,float);w=smooth(z,1.560,1.592);return F(x,np.minimum(z,1.580))*(1-w)+(FI(x,np.maximum(z,1.545))-.0006)*w+DEEP*(1-w)
    lines=lambda z:[k*(.0125+.085*np.maximum(0,z-1.49)) for k in(-1,0,1)]
    def hs(x,z):
        d=np.min([np.abs(x-l) for l in lines(z)],0);return -.0010*np.exp(-(d/.0011)**2)+.0005*(1-np.exp(-(d/.0055)**2))*(1-smooth(z,1.585,1.598))-.0022*smooth(z,Zt(x)+.0005,Zt(x)+.0030)
    x,z=np.meshgrid(np.linspace(-.062,.062,221),np.linspace(1.446,1.606,270));s=sheet('Hayt | stillsuit front',x,z,FS,hs,lambda x,z:past(x,z)<.016 and abs(x)<.060,tan)
    pi0=U.getP(ic);k=(pi0[:,2]<1.594)&(pi0[:,1]<-.080)&(np.abs(pi0[:,0])<.075);bm=bmesh.new();bm.from_mesh(ic.data);bm.verts.ensure_lookup_table();bmesh.ops.delete(bm,geom=[bm.verts[int(i)] for i in np.where(k)[0]],context='VERTS');bm.to_mesh(ic.data);bm.free();ic.data.update()
    thread=U.plain('Hayt | stillsuit thread',(.42,.285,.165),.8,.2);st=[]
    zz=np.linspace(1.470,1.5965,170)
    for l in lines(zz):
        for e in(-.0029,.0029):q,n=on(FS,l+e,zz,hs(l+e,zz)+.00005);st+=U.stitches(q,n,.0021,.0013,.00026)
    # the band where the neck piece is sewn on
    xx=np.linspace(-.047,.047,180);q,n=on(FS,xx,Zt(xx),np.full(180,.0004));q=np.stack([np.convolve(np.pad(q[:,i],10,'reflect',reflect_type='odd'),np.full(21,1/21),'valid') for i in range(3)],1);A=unit(np.cross(n,unit(np.gradient(q,axis=0))));A*=np.sign(A[90,2]);v,f=sweep(q,A,n,[(-.0034,-.0012),(-.0031,.0002),(-.0024,.0007),(0,.0009),(.0024,.0007),(.0031,.0002),(.0034,-.0012)]);nb=U.make('Hayt | stillsuit neck seam',v,f,[tan]);fix(nb);U.rest(nb)
    for e in(-.0019,.0019):st+=U.stitches(q+A*e+n*.00085,n,.0021,.0013,.00026)
    v,f=U.join(st);rb=U.make('Hayt | stillsuit front, seams',v,f,[thread])
    # ---- the coat's right side
    keep=lambda x,z:z<zc(x)+.007
    zs=np.linspace(1.140,1.580,300);t=np.linspace(0,1,90);a=np.where(zs>1.485,under_x(zs),np.minimum(under_x(zs),edge_x(zs)+.014));X=a[:,None]+(-.1085-.0155*up(zs)[:,None]-a[:,None])*t;Z=np.repeat(zs[:,None],90,1);u=sheet('Hayt | folded front, under panel',X,Z,F,hu,keep,wool)
    # ---- the flap, his left side over the right
    t=np.r_[np.linspace(0,.03,6)[:-1],np.linspace(.03,1,110)];a=edge_x(zs);X=a[:,None]+(.1085+.0155*up(zs)[:,None]-a[:,None])*t;Z=np.repeat(zs[:,None],len(t),1);o=sheet('Hayt | folded front',X,Z,F,hf,keep,wool)
    smp=lambda q,w:np.stack([np.convolve(np.pad(q[:,i],w//2,'reflect',reflect_type='odd'),np.full(w,1/w),'valid') for i in range(3)],1)
    def path(P,z0,h,side,n):
        P=P[(P[:,1]<=1.5665)&(P[:,1]>=z0)];q,N=on(F,P[:,0],P[:,1],h(P[:,0],P[:,1]));L=U.arc(q);s_=np.linspace(0,L[-1],n);g=lambda v:np.stack([np.interp(s_,L,v[:,i]) for i in range(3)],1);q=g(q);N=unit(g(N));A=np.cross(N,unit(np.gradient(q,axis=0)));A*=np.sign(A[n//2,0])*side;return q,unit(A),N
    def lay(q,A,e,h,lift):
        """a line e metres in from the edge, lying on the cloth itself"""
        w=q+A*e;r,n=on(F,w[:,0],w[:,2],h(w[:,0],w[:,2])+lift);return r,n
    def band(q,A,N,turn,flat,h):
        """a sewn-on band: 'turn' wraps the edge, 'flat' lies on the cloth"""
        C=[q+A*a+N*b_ for a,b_ in turn]+[lay(q,A,a,h,b_)[0] for a,b_ in flat];m=len(C);return np.stack(C,1).reshape(-1,3),[(i*m+j,i*m+j+1,(i+1)*m+j+1,(i+1)*m+j) for i in range(len(q)-1) for j in range(m-1)]
    q,A,N=path(PU,1.470,hu,-1,200);v,f=band(q,A,N,[(.0030,-.0052),(.0004,-.0050),(-.0008,-.0036),(-.0013,-.0010),(-.0010,.0005),(.0000,.0013)],[(.0014,.0015),(.0035,.0014),(.0062,.0011),(.0080,.0013),(.0089,.0009),(.0093,-.0004)],hu);ue=U.make('Hayt | folded front, under edge',v,f,[wool]);fix(ue);U.rest(ue)
    r,n=lay(q,A,.0062,hu,.0012);v,f=U.join(U.stitches(r[8:],n[8:],.0024,.0014,.00028));us=U.make('Hayt | folded front, topstitch',v,f,[U.plain('Hayt | coat thread',(.60,.56,.49),.8,.2)])
    q,A,N=path(PF,1.141,hf,1,560);q,A=smp(q,15),unit(smp(A,31));v,f=band(q,A,N,[(.0030,-.0062),(.0004,-.0060),(-.0009,-.0042),(-.0013,-.0010),(-.0006,.0007)],[(.0008,.0013),(.0028,.0012),(.0050,.0013),(.0072,.0012),(.0086,.0011),(.0093,-.0004)],hf);b=U.make('Hayt | folded front, green edge',v,f,[cloth('Hayt | pine emerald wool',GREEN)]);fix(b);U.rest(b)
    v,f=U.join(U.stitches(*lay(q,A,.0024,hf,.0013),.0024,.0014,.00026));bs=U.make('Hayt | folded front, green stitches',v,f,[U.plain('Hayt | pine emerald thread',(.018,.105,.068),.7,.25)])
    r,n=lay(q,A,.0098,hf,.0006);r=smp(r,7);v,f=U.tube(r[4:],.0010,10,N=n[4:]);g=U.make('Hayt | folded front, gold line',v,f,[gold]);fix(g)
    G,W=G0,W0;p=p0;nr=(p[:,1]<-.04)&(np.abs(p[:,0])<.15)&(p[:,2]>1.1)&(p[:,2]<1.6);arm=W[:,[i for i,g_ in enumerate(G) if g_.startswith(('lowerarm','hand'))]].sum(1)<.05;src=(p[nr&arm],(G,W[nr&arm]))
    for y in(s,rb,nb,u,o,ue,b,g,us,bs):U.finish(y,coat,*src)
    for y in(u,o):                                                     # calm in the middle, exactly like the shirt where they run out into it
        g0,w0=U.weights(y);U.relaxw(y,40);g1,w1=U.weights(y);k=smooth(np.abs(U.getP(y)[:,0]),.058,.080)[:,None];a_=np.zeros((len(w0),len(g0)));a_[:,[g0.index(x_) for x_ in g1]]=w1;U.setw(y,g0,a_*(1-k)+w0*k)
    for y,m in((ue,u),(us,u),(b,o),(g,o),(bs,o)):U.finish(y,m)
    for y in(ue,b):U.relaxw(y,80)
    for y,m in((g,b),(bs,b),(us,ue)):U.finish(y,m)
    # at the neck the stillsuit moves with the neck piece; behind the coat it moves with the coat
    from mathutils.kdtree import KDTree
    gi,wi=U.weights(ic);pi=U.getP(ic);K=KDTree(len(pi));[K.insert(x_,i) for i,x_ in enumerate(pi)];K.balance()
    for y in(s,rb,nb):
        g0,w0=U.weights(y);q=U.getP(y);nm=list(dict.fromkeys(g0+gi));w=np.zeros((len(q),len(nm)));w[:,[nm.index(k) for k in g0]]=w0;c=np.zeros_like(w);c[:,[nm.index(k) for k in gi]]=wi[[K.find(x_)[1] for x_ in q]];k=smooth(q[:,2],1.530,1.566)[:,None];U.setw(y,nm,w*(1-k)+c*k)
    # where the coat runs under the collar it moves with the collar
    for y in(u,o,ue,b,g,us,bs):
        g0,w0=U.weights(y);q=U.getP(y);nm=list(dict.fromkeys(g0+['spine_03']));w=np.zeros((len(q),len(nm)));w[:,[nm.index(k) for k in g0]]=w0;w/=np.maximum(w.sum(1,keepdims=True),1e-9);z_=zc(q[:,0]);k=smooth(q[:,2],z_-.034,z_-.004)[:,None]*(1-smooth(np.abs(q[:,0]),.062,.080))[:,None];w*=1-k;w[:,nm.index('spine_03')]+=k[:,0];U.setw(y,nm,w)
    print('FOLD layers done')
