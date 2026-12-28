# Passenger cabin, detail pass 01, v02 with colors and materials. Reads Ornithopter 3.1 (never saved over), builds new seats, wall lining, ribs, ceiling and floor.
# blender -b --factory-startup ..\Ornithopter31\Ornithopter_v31.blend --python-exit-code 1 -P cabin_v02.py -- OUT.blend|- STILLS_DIR|- [view ...]
# All shapes are computed in ship local units (x forward, y to port, z up; 1 unit = 1.5 m) and conform to the measured inside of the hull.
import bpy,sys,math,numpy as np
from pathlib import Path
from mathutils import Vector,Matrix
from mathutils.bvhtree import BVHTree
a_=sys.argv[sys.argv.index('--')+1:];OUT,ST=a_[0],a_[1];VIEWS=a_[2:]
REF=bpy.data.objects['C Ornithopter 2.3 | Cabin floor'].matrix_world.copy();INV=REF.inverted()
COL=bpy.data.collections.new('Cabin detail 01');bpy.context.scene.collection.children.link(COL)
REPL=[o for o in bpy.data.objects if 'Cabin seat' in o.name and o.name.startswith('C Ornithopter 2.3')]
def mat(n,c,r=.6,m=0):
    k=bpy.data.materials.new('Cabin 01 | '+n);k.use_nodes=True;b=next(x for x in k.node_tree.nodes if x.type=='BSDF_PRINCIPLED');b.inputs['Base Color'].default_value=(*c,1);b.inputs['Roughness'].default_value=r;b.inputs['Metallic'].default_value=m;return k
def M24(n,dust=.12,tint=None):              # copy of a 2.4 material; dust: how much of its blown sand stays
    k=bpy.data.materials['2.4 '+n].copy();k.name='Cabin 01 | '+n;hit=0
    for x in k.node_tree.nodes:
        if x.type!='MIX' or x.data_type!='RGBA':continue
        c=[i for i in x.inputs if i.type=='RGBA'];f=next(i for i in x.inputs if i.enabled and i.type=='VALUE')
        if any(not i.links and abs(i.default_value[0]-.53)<.002 and abs(i.default_value[1]-.345)<.002 for i in c):
            m=f.links[0].from_node;assert m.type=='MATH' and m.operation=='MULTIPLY';j=next(i for i in m.inputs[:2] if not i.links);j.default_value*=dust;hit+=1
        elif tint:
            for i in c:
                if not i.links:i.default_value=(*[max(0,a*b) for a,b in zip(i.default_value[:3],tint)],1)
    print('CABIN material',k.name,'sand spots',hit);return k
PAD=M24('sand leather',.35,(.66,.60,.54));GRN=M24('green leather',.3,(1.25,.50,.62));SHELL=M24('dark bronze');GUN=M24('worn gunmetal');RIB=M24('panel paint',.3);MET=M24('bare steel',.04);WEB=M24('harness web');SAD=M24('saddle leather');GCORD=M24('gold cord');GOLD=M24('Atreides gold');CANV=M24('sand canvas',.4);LIN=LOCK=M24('weathered gray',.3,(.80,.80,.80));RUB=M24('hard rubber',.03);BRZ=M24('handled bronze');ENAM=M24('Atreides green enamel');THR=M24('sand thread')
ALL=[]
class Bag:
    def __init__(s):s.v=[];s.f=[];s.m=[];s.k=[];s.a={}
    def add(s,V,F,m,at=None):
        b=len(s.v)
        for k,x in (at or {}).items():s.a.setdefault(k,[]).append((b,np.asarray(x,'f').ravel()))
        s.v+=[tuple(p) for p in V];s.f+=[tuple(b+i for i in f) for f in F]
        for q in (m if isinstance(m,list) else [m]):
            if q not in s.m:s.m.append(q)
        s.k+=[s.m.index(q) for q in m] if isinstance(m,list) else [s.m.index(m)]*len(F)
    def make(s,name,flip=False,at=(0,0,0),data=None):
        if data is None:
            V=(np.array([(x,-y if flip else y,z) for x,y,z in s.v])@np.array(REF.to_3x3()).T).tolist();F=[f[::-1] for f in s.f] if flip else s.f
            data=bpy.data.meshes.new('Cabin 01 | '+name);data.from_pydata(V,[],F)
            for m in s.m:data.materials.append(m)
            data.polygons.foreach_set('material_index',s.k);data.polygons.foreach_set('use_smooth',[True]*len(F));data.update()
            for k,x in s.a.items():
                w=np.zeros(len(V),'f')
                for b,q in x:w[b:b+len(q)]=q
                data.attributes.new(k,'FLOAT','POINT').data.foreach_set('value',w)
            data.set_sharp_from_angle(angle=math.radians(42))
        o=bpy.data.objects.new('Cabin 01 | '+name,data);o.matrix_world=Matrix.Translation(REF@Vector(at));COL.objects.link(o);ALL.append(o);return data
def orient(V,F):                       # closed solid: make the faces point outwards (signed volume)
    V=np.asarray(V,float);s=0
    for f in F:
        for i in range(1,len(f)-1):s+=np.dot(V[f[0]],np.cross(V[f[i]],V[f[i+1]]))
    return [f[::-1] for f in F] if s<0 else F
def solid(B,top,bot,m,seam=None,rub=None,mt=None):                # closed skin from two (nv,nu,3) grids
    at={k:x for k,x in(('seam',seam),('rub',rub)) if x is not None};nv,nu=top.shape[:2];V=np.concatenate([top.reshape(-1,3),bot.reshape(-1,3)]);n=nv*nu;F=[]
    for i in range(nv-1):
        for j in range(nu-1):
            q=(i*nu+j,i*nu+j+1,(i+1)*nu+j+1,(i+1)*nu+j);F+=[q,tuple(n+k for k in q[::-1])]
    e=[j for j in range(nu)]+[i*nu+nu-1 for i in range(1,nv)]+[(nv-1)*nu+j for j in range(nu-2,-1,-1)]+[i*nu for i in range(nv-2,0,-1)]
    for x,y in zip(e,e[1:]+e[:1]):F.append((y,x,n+x,n+y))
    
    if mt is not None:q=mt.ravel();m=[q[i//2] if i<2*len(q) else m for i in range(len(F))]
    B.add(V,orient(V,F),m,at)
def loft(B,rings,m,at=None):                   # rings: list of (n,3), closed at both ends
    n=len(rings[0]);V=np.concatenate(rings);F=[]
    for i in range(len(rings)-1):
        for j in range(n):F.append((i*n+j,i*n+(j+1)%n,(i+1)*n+(j+1)%n,(i+1)*n+j))
    F+=[tuple(range(n))[::-1],tuple((len(rings)-1)*n+j for j in range(n))];B.add(V,orient(V,F),m,at)
def sup(c,hx,hy,p=5,n=36):             # flat superellipse ring round a vertical axis
    t=np.arange(n)*2*math.pi/n;C,S=np.cos(t),np.sin(t);return np.stack([c[0]+hx*np.sign(C)*abs(C)**(2/p),c[1]+hy*np.sign(S)*abs(S)**(2/p),np.full(n,c[2])],1)
def frames(P):
    P=np.asarray(P,float);T=np.gradient(P,axis=0);T/=np.linalg.norm(T,axis=1)[:,None];return P,T
def sweep(B,P,ra,rb,up,m,p=2,n=14,taper=True):   # section ra (across) by rb (along up) swept on a path, rounded ends
    P,T=frames(P);R=[];up=np.asarray(up,float);up=np.broadcast_to(up,P.shape);t=np.arange(n)*2*math.pi/n;C,S=np.cos(t),np.sin(t);C=np.sign(C)*abs(C)**(2/p);S=np.sign(S)*abs(S)**(2/p)
    for i in range(len(P)):
        s=np.cross(T[i],up[i]);s/=np.linalg.norm(s);u=np.cross(s,T[i]);R.append((P[i],s,u,1.))
    if taper:
        L=max(ra,rb)*.6;h=[(1,.45),(.6,.8),(.25,.96)]
        R=[(R[0][0]-T[0]*L*q,*R[0][1:3],w) for q,w in h]+R+[(R[-1][0]+T[-1]*L*q,*R[-1][1:3],w) for q,w in h[::-1]]
    c=np.array([q[0] for q in R]);l=np.r_[0,np.cumsum(np.linalg.norm(np.diff(c,axis=0),axis=1))]*1.5
    loft(B,[c+w*(ra*C[:,None]*s+rb*S[:,None]*u) for c,s,u,w in R],m,dict(along=np.repeat(l,n),across=np.tile(ra*C*1.5,len(R))))
def curve(P,n):                        # smooth path through a few points
    P=np.asarray(P,float);d=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))];M=np.gradient(P,d,axis=0);t=np.linspace(0,d[-1],n);i=np.clip(np.searchsorted(d,t,side='right')-1,0,len(P)-2);h=(d[i+1]-d[i])[:,None];u=((t-d[i])/(d[i+1]-d[i]))[:,None]
    return (2*u**3-3*u**2+1)*P[i]+(u**3-2*u**2+u)*h*M[i]+(-2*u**3+3*u**2)*P[i+1]+(u**3-u**2)*h*M[i+1]
ss=lambda x,a,b:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
groove=lambda x,c,w:np.exp(-((x-c)/w)**2)
# ---------------------------------------------------------------- seats
class Sheet:                           # a cushion lying on a line P0-P1 in the y,z plane (bowed), x across
    def __init__(s,P0,P1,n,wid,bow=0):s.p=np.array(P0,float);s.q=np.array(P1,float);s.n=np.array(n,float)/np.linalg.norm(n);s.w=wid;s.bow=bow;s.L=np.linalg.norm(s.q-s.p)
    def at(s,a,b,h):
        a,b,h=np.broadcast_arrays(np.asarray(a,float),b,h);y=s.p[0]+(s.q[0]-s.p[0])*b;z=s.p[1]+(s.q[1]-s.p[1])*b;k=h+s.bow*4*b*(1-b);return np.stack([a*s.w(b),y+s.n[0]*k,z+s.n[1]*k],-1)
def pad(B,S,T,ch=(),bol=.0,seam=.70,nu=57,nv=81,inset=0,cord=None):
    a,b=np.meshgrid(np.sin(np.linspace(-1,1,nu)*math.pi/2),(1-np.cos(np.linspace(0,1,nv)*math.pi))/2);e=((1-abs(a)**5)*(1-abs(2*b-1)**(5*max(1,S.L/.3)))).clip(0)**.38
    W=S.w(b);mid=1-ss(abs(a),seam-.06,seam);q=np.r_[0,ch,1];i=np.clip(np.searchsorted(q,b,side='right')-1,0,len(q)-2);f=abs(2*(b-q[i])/(q[i+1]-q[i])-1);f=np.where(((i==0)&(b<q[1]/2))|((i==len(q)-2)&(b>(1+q[-2])/2)),0,f);g=.34*f**5*mid+groove(abs(a)*W,seam*W,.005)*.42*(bol>0)
    H=T*e*(1+bol*ss(abs(a),seam,seam+.16)-np.minimum(g,.6));sm=np.clip(.8*f**7*mid+groove(abs(a)*W,seam*W,.004),0,1);am=abs((a[:-1,:-1]+a[1:,1:])/2);mt=np.empty(am.shape,object);mt[:]=PAD;mt[am>seam]=GRN
    solid(B,S.at(a,b,H),S.at(a,b,-.004*np.ones_like(H)),PAD,sm,ss(e,.75,1.)*(1-sm),mt)
    bb=np.linspace(.035,.965,90);eb=((1-seam**5)*(1-abs(2*bb-1)**(5*max(1,S.L/.3)))).clip(0)**.38
    for t in(-seam,seam):sweep(B,S.at(np.full(90,t),bb,T*eb*.70),.0028,.0028,(1,0,0),cord or SAD,2,10)
    return lambda A,D:S.at(A,D,T*np.interp(abs(A),[0,seam,seam+.16,1],[1,1,1+bol,.6+bol*.5]))
def shell(B,S,back,wrap,m,g=1.07,nu=41,nv=73):
    a,b=np.meshgrid(np.sin(np.linspace(-1,1,nu)*math.pi/2),(1-np.cos(np.linspace(0,1,nv)*math.pi))/2);e=(1-abs(a)**8*.5)*(1-abs(2*b-1)**10*.4)
    solid(B,S.at(a*g,b,wrap*abs(a)**4-.003),S.at(a*g,b,-back*e),m)
def rnd(w,L,r0,r1):                    # round the corners at the start (r0) and the end (r1) of a sheet
    c=lambda d,q:q-np.sqrt((q*q-(q-np.minimum(d,q))**2).clip(0))
    return lambda b:w(b)-c(np.clip(b,0,1)*L,r0)-c((1-np.clip(b,0,1))*L,r1)
def seat():
    B=Bag();cw=lambda b:.150+.012*np.sin(np.clip(b,0,1)*math.pi);bw=lambda b:.150-.022*ss(b,.45,1.);hw=lambda b:.088+.012*np.sin(np.clip(b,0,1)*math.pi)
    C=Sheet((.318,.664),(.615,.640),(.08,1),rnd(cw,.298,.035,.012),.004);K=Sheet((.632,.690),(.735,1.050),(-1,.286),rnd(bw,.374,.012,.030),.004);H=Sheet((.738,1.066),(.774,1.196),(-1,.277),rnd(hw,.135,.022,.030),.003)
    top=pad(B,C,.046,(.25,.5,.75),.30);bk=pad(B,K,.040,(.17,.34,.51,.68,.85),.45);pad(B,H,.036,(.5,),.55,.62,41,41,cord=GCORD)
    shell(B,C,.032,.002,SHELL);sb=Sheet((.625,.664),(.782,1.212),(-1,.286),rnd(lambda b:.158-.045*ss(b,.55,.86),.570,.015,.045),.004);shell(B,sb,.024,.010,SHELL,1.05)
    # stiffening spine and a carry handle behind the head
    sweep(B,[sb.at(0,b,-.030) for b in np.linspace(.04,.93,20)],.028,.012,(0,-1,.286),RIB,4)
    # arm rests: one bent beam each side with a soft pad on top
    for s in(-1,1):
        x=s*.178;sweep(B,curve([(x,.640,.690),(x,.632,.735),(x,.590,.752),(x,.420,.752)],26),.011,.013,(1,0,0),GUN,3.5);sweep(B,curve([(x,.585,.768),(x,.500,.770),(x,.412,.767)],16),.017,.009,(0,0,1),GRN,3)
        sweep(B,curve([(s*.160,.655,.650),(s*.172,.650,.662),(x,.642,.684)],10),.014,.014,(0,1,0),MET,3)
    # belts lying in the seat
    def strap(P,w=.0125):sweep(B,curve(P,60),w,.0022,UP(P),WEB,6,12,False)
    def UP(P):
        n=np.linspace(0,1,60)[:,None];n=ss(n,.55,.78);u=(1-n)*np.array((0,-.96,.28))+n*np.array((0,.05,1.));return u/np.linalg.norm(u,axis=1)[:,None]
    q=lambda f,A,D,l=.004:np.asarray(f(np.float64(A),np.float64(D)))+(np.array((0,-l,0)) if f is bk else np.array((0,0,l)))
    for s in(-1,1):
        strap([q(bk,s*.40,.965,.002),q(bk,s*.40,.80),q(bk,s*.37,.55),q(bk,s*.30,.30),q(bk,s*.22,.13),(s*.024,.560,.694),q(top,s*.10,.62)])
        P=[q(top,s*1.0,.93,-.002),q(top,s*.86,.85,.005),q(top,s*.55,.74),q(top,s*.12,.60)];sweep(B,curve(P,30),.0125,.0022,(0,.05,1),WEB,6,12,False)
    c=q(top,0,.60,.007);loft(B,[sup(c+np.array((0,0,z)),.026*k,.021*k,4) for z,k in((-.006,.9),(-.004,1),(.003,1),(.006,.9))],GOLD);loft(B,[sup(c+np.array((0,0,z)),.010*k,.010*k,2) for z,k in((.005,1),(.009,1),(.0105,.8))],GUN)
    # foot: one cast column that spreads onto the two floor rails
    y=.505;loft(B,[sup((0,y+dy,z),hx,hy,p) for z,hx,hy,p,dy in((.396,.112,.185,7,0),(.408,.112,.185,7,0),(.414,.106,.178,6,0),(.430,.070,.110,4,.004),(.465,.052,.070,3.5,.008),(.540,.048,.062,3.5,.010),(.585,.060,.085,4,.004),(.618,.098,.130,5,-.012),(.634,.104,.140,5,-.014))],RIB)
    for r in(.36,.65):
        for s in(-1,1):loft(B,[sup((s*.085,r,z),k,k,2,20) for z,k in((.412,.012),(.421,.012),(.424,.009))],MET)
    return B
S=seat();pd=S.make('Seat 1 port',at=(-2.2335,0,0));sd=S.make('Seat 1 starboard',True,at=(-2.2335,0,0))
for i,(x,dy) in enumerate(((-2.7335,0),(-3.2335,-.033)),2):S.make(f'Seat {i} port',at=(x,dy,0),data=pd);S.make(f'Seat {i} starboard',at=(x,-dy,0),data=sd)
# ---------------------------------------------------------------- the inside of the hull, measured
V=[];Fc=[];skip=('Cabin seat','seat','Seat','arness','elt','amp','practical','Paul','ead pad','Arm rest','Cabin 01','Cabin light','rossmember','luminaire')
for o in bpy.data.objects:
    if o.type!='MESH' or o.hide_render or any(c.name.startswith('Replaced') for c in o.users_collection) or any(k in o.name for k in skip):continue
    M=INV@o.matrix_world;b=len(V);V+=[M@v.co for v in o.data.vertices];Fc+=[[b+i for i in p.vertices] for p in o.data.polygons]
T=BVHTree.FromPolygons(V,Fc);X=np.linspace(-1.50,-3.735,150);A=np.radians(np.linspace(-34,90,125));Z0=.95
def gauss(R,k,ax):
    w=np.exp(-.5*(np.arange(-3*k,3*k+1)/k)**2);w/=w.sum();P=np.pad(R,[(3*k,3*k) if i==ax else (0,0) for i in(0,1)],mode='edge');return np.apply_along_axis(lambda r:np.convolve(r,w,'valid'),ax,P)
RR={}
for s in(1,-1):
    R=np.array([[(lambda h:h[3] if h[0] else np.nan)(T.ray_cast(Vector((x,0,Z0)),Vector((0,s*math.cos(a),math.sin(a))))) for a in A] for x in X]);bad=np.isnan(R)
    if bad.any():print('CABIN no wall at',bad.sum(),'of',R.size);R[bad]=np.nanmax(R)
    Q=np.pad(R,3,mode='edge');Q=np.min([Q[3+i:3+i+len(X),3+j:3+j+len(A)] for i in(-3,-2,-1,0,1,2,3) for j in(-1,0,1)],0);RR[s]=gauss(gauss(Q,3,0),1,1)
RH=np.minimum(RR[1],RR[-1]);k=(X<=-1.88)&(X>=-3.50);FIT=np.stack([(lambda c:np.polyval(c,X)+min(0,(q[k]-np.polyval(c,X[k])).min()))(np.polyfit(X[k],q[k],2)) for q in RH.T],1)
FIT=gauss(FIT,3,1);RR=gauss(np.minimum(FIT,RH),2,0);print('CABIN lining stands off the hull by at most %.0f mm'%((RH-RR)[k].max()*1500))
def r_hull(x,a):return r_at(x,a,RH)
def r_at(x,a,RR=None):
    RR=globals()['RR'] if RR is None else RR
    i=np.interp(x,X[::-1],np.arange(len(X))[::-1]);j=np.interp(a,A,np.arange(len(A)));i0=np.clip(i.astype(int),0,len(X)-2);j0=np.clip(j.astype(int),0,len(A)-2);u,v=i-i0,j-j0;return RR[i0,j0]*(1-u)*(1-v)+RR[i0+1,j0]*u*(1-v)+RR[i0,j0+1]*(1-u)*v+RR[i0+1,j0+1]*u*v
def wall(x,a,d):
    x,a,d=np.broadcast_arrays(np.asarray(x,float),a,d);r=r_at(x,a)-d;return np.stack([x,r*np.cos(a),Z0+r*np.sin(a)],-1)
def back_wall(x,a):                    # hidden rear face, tucked against the hull
    x,a=np.broadcast_arrays(np.asarray(x,float),a);r=np.maximum(r_hull(x,a),r_at(x,a))+.003;return np.stack([x,r*np.cos(a),Z0+r*np.sin(a)],-1)
def patch(B,x0,x1,a0,a1,h,m,step=.0055,back=-.004):
    xm=(x0+x1)/2;t=np.radians(np.linspace(a0,a1,90));P=wall(xm,t,0.);s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))];L=s[-1];nv=int(L/step)+2;nu=int(abs(x1-x0)/step)+2
    sv=np.linspace(0,L,nv);ang=np.interp(sv,s,t);x=np.linspace(x0,x1,nu);u,v=np.meshgrid((np.linspace(0,1,nu)-.5)*abs(x1-x0),sv-L/2);D=h(u,v,abs(x1-x0)/2,L/2);D,sm=D if isinstance(D,tuple) else (D,None);solid(B,wall(x[None],ang[:,None],D),back_wall(x[None],ang[:,None]) if back else wall(x[None],ang[:,None],np.full_like(D,back)),m,sm)
def rr(u,v,hx,hy,r):                   # distance inside a rounded rectangle, positive inwards
    qx,qy=abs(u)-hx+r,abs(v)-hy+r;return -(np.hypot(qx.clip(0),qy.clip(0))+np.minimum(np.maximum(qx,qy),0)-r)
BASE=.010
def padded(u,v,hx,hy):                 # frame, shadow step, soft panel with upright channels
    d=rr(u,v,hx-.002,hy-.002,.045);k=-.002+(BASE+.020)*ss(d,0,.012);i=ss(d,.034,.042);p=(rr(u,v,hx-.040,hy-.040,.030)/.05).clip(0,1);n=max(3,round(2*hx/.085));c=sum(groove(u,(q/n-.5)*2*(hx-.04),.0055) for q in range(1,n));return k-i*.016+i*.018*p**.45*(1-.5*np.minimum(c,1)),np.clip(i*np.minimum(c,1)+groove(d,.038,.006),0,1)
def locker(u,v,hx,hy):                 # overhead stowage door with a recessed pull and air slots
    d=rr(u,v,hx-.002,hy-.002,.035);k=-.002+(BASE+.012)*ss(d,0,.010);k=k-.010*ss(d,.020,.024)+.020*ss(d,.027,.037);q=rr(u,v+hy*.62,hx*.36,.018,.017);k=k-.014*ss(q,0,.009)
    for j in range(4):k=k-.009*ss(rr(u,v-hy*.60+j*.017,hx*.62,.0042,.004),0,.0032)
    return k
def ceiling(u,v,hx,hy):
    d=rr(u,v,hx-.002,hy-.002,.02);return -.002+.014*ss(d,0,.008)-.006*groove(v,hy*.35,.004)
RIBX=(-1.905,-2.447,-2.947,-3.447);END=-3.725
W=Bag();LK=Bag();CE=Bag();RB=Bag();flat=lambda u,v,hx,hy:np.full_like(u,BASE)
patch(W,-1.890,END,-32.5,63.5,flat,LIN,.012)
bays=[(RIBX[i]-.030,RIBX[i+1]+.030) for i in range(3)]
for x0,x1 in bays:patch(W,x0,x1,-31.5,15,padded,CANV);patch(LK,x0,x1,27,57,locker,LOCK)

def plain(u,v,hx,hy):
    d=rr(u,v,hx-.002,hy-.002,.04);return -.002+(BASE+.008)*ss(d,0,.010)-.005*groove(d,.030,.004)

for x0,x1 in bays:patch(CE,x0-.012,x1+.012,63,89.6,ceiling,LOCK,.007,0.)
def line(u,v,hx,hy):return -.002+(BASE+.0045)*ss(rr(u,v,hx-.002,hy-.002,.004),0,.004)
patch(W,-1.900,-3.560,23.6,24.7,line,ENAM,.0025)
# ribs: cast frames that grow out of the wall and thin out towards the roof beam
def rib(x):
    t=np.radians(np.linspace(-32.5,64,110));u=np.linspace(-1,1,17);f=np.linspace(0,1,110)[:,None];w=.026-.004*f;h=BASE+(.040-.012*f)*(1-abs(u[None])**4)**.5*ss(f,-.02,.02);h=h-.010*(1-ss(abs(u[None]),.38,.52))*ss(f,.05,.08)*(1-ss(f,.93,.96));solid(RB,wall(x+u[None]*w,t[:,None],h),back_wall(x+u[None]*w,t[:,None]),RIB)
for x in RIBX:rib(x)
# one long hand rail at shoulder height, carried by the ribs
HR=Bag();a=math.radians(20.5);px=np.linspace(-1.880,-3.475,120);sweep(HR,wall(px,a,.062),.0105,.0105,(0,0,1),BRZ,2,16)
for x in RIBX:
    p,q=wall(x,a,.020),wall(x,a,.064);sweep(HR,np.linspace(p,q,6),.017,.014,(1,0,0),RIB,3,16)
for n,b in(('Wall lining',W),('Overhead lockers',LK),('Ceiling panels',CE),('Ribs',RB),('Hand rail',HR)):b.make(n+' port');b.make(n+' starboard',True)
# ---------------------------------------------------------------- floor: ribbed walking mat between the guide lights, seat rails
FL=Bag();F0=.3905
for i in range(5):
    x0=-1.60-i*.42;x1=x0-.405;nx=int(.405/.0035);x=np.linspace(x0,x1,nx);y=np.linspace(-.190,.190,47);u,v=np.meshgrid(x-(x0+x1)/2,y);d=rr(u,v,.2025,.190,.02);h=.0045*ss(d,0,.006)-.0025*ss(d,.012,.015)+.0030*ss(d,.016,.02)*(.5+.5*np.cos(u*2*math.pi/.0225))**2
    solid(FL,np.stack([u+(x0+x1)/2,v,F0+h],-1),np.stack([u+(x0+x1)/2,v,np.full_like(h,F0-.002)],-1),RUB)
for s in(-1,1):
    for y in(.36,.65):
        pts=np.stack([np.linspace(-1.99,-3.50,40),np.full(40,s*(y-.0)),np.full(40,.394)],1);sweep(FL,pts,.013,.0045,(0,0,1),MET,5)
FL.make('Floor mat and seat rails')
bpy.context.view_layer.update();n=sum(len(o.data.polygons) for o in ALL);print('CABIN parts',len(ALL),'faces drawn',n,'faces stored',sum(len(m.polygons) for m in {o.data for o in ALL}))
# ---------------------------------------------------------------- checks: walk-out path and parts against each other
from collections import defaultdict
path=[(-.39,1.48),(-.91,1.49),(-1.45,1.49),(-1.99,1.49),(-2.53,1.49),(-3.07,1.48),(-3.61,1.47)];low=9;who=''
for o in ALL:
    M=INV@o.matrix_world
    if 'Floor' in o.name:continue
    if 'Ceiling' in o.name:print('CABIN head room under',o.name[11:],'%.0f mm'%((min((M@v.co).z for v in o.data.vertices)-.3905)*1500));continue
    y=[(abs((M@v.co).y),(M@v.co).z) for v in o.data.vertices];m=min(q[0] for q in y if .4<q[1]<1.70) if any(.4<q[1]<1.70 for q in y) else 9
    print('CABIN nearest to aisle centre %-28s %.0f mm'%(o.name[11:],m*1500));
    if m<low:low,who=m,o.name
print('CABIN clear aisle width %.0f mm at'%(low*3000),who)
tree={}
for o in ALL:
    M=INV@o.matrix_world;tree[o.name]=BVHTree.FromPolygons([M@v.co for v in o.data.vertices],[tuple(p.vertices) for p in o.data.polygons])
for a in ALL:
    if 'Seat' in a.name and 'port' in a.name:
        for b in ALL:
            if b is not a and not('Floor' in b.name) and a.name<b.name:
                k=len(tree[a.name].overlap(tree[b.name]))
                if k:print('CABIN touching',a.name,b.name,k)
out=0
for x in np.linspace(-1.9,-3.6,60):
    for t in np.radians(np.linspace(-30,85,60)):
        for s in(1,-1):
            d=Vector((0,s*math.cos(t),math.sin(t)));P=Vector((x,0,Z0))+d*3;h=T.ray_cast(P,-d);q=min([z[3] for z in(tree[o.name].ray_cast(P,-d) for o in ALL if 'Seat' not in o.name) if z[0]],default=9)
            if q<(h[3] if h[0] else 9)-1e-4:out+=1
print('CABIN spots showing outside the hull',out,'of 7200')
for o in REPL:o.hide_render=True;o.hide_viewport=True
# ---------------------------------------------------------------- stills
if ST!='-':
    s=bpy.context.scene;cp=bpy.context.preferences.addons['cycles'].preferences;cp.compute_device_type='OPTIX';cp.refresh_devices()
    for d in cp.devices:d.use=d.type=='OPTIX'
    s.render.engine='CYCLES';s.cycles.device='GPU';s.cycles.samples=64;s.cycles.use_denoising=True;s.cycles.max_bounces=5;s.render.resolution_x,s.render.resolution_y=1280,720;s.render.resolution_percentage=100;s.render.use_compositing=False;s.view_settings.exposure=0;s.render.use_persistent_data=True
    s.render.image_settings.media_type='IMAGE';s.render.image_settings.file_format='PNG'
    for o in bpy.data.objects:
        if o.type=='LIGHT':o.hide_render=True
    for o in bpy.data.objects:
        if o.type=='LIGHT':o.hide_render=o.data.type=='SUN' or 'roof bounce' in o.name or 'cabin fill' in o.name
    w=bpy.data.worlds.new('dusk');s.world=w;w.use_nodes=True;w.node_tree.nodes['Background'].inputs[0].default_value=(.62,.36,.30,1);w.node_tree.nodes['Background'].inputs[1].default_value=.35
    l=bpy.data.lights.new('film strip light','AREA');l.shape='RECTANGLE';l.size=.5;l.size_y=4.6;l.color=(1.,.87,.72);l.energy=150;o=bpy.data.objects.new('film strip light',l);s.collection.objects.link(o);o.matrix_world=Matrix.Translation((-.78,3.9,.62));o.visible_glossy=False;o.visible_camera=False
    s.view_settings.look='AgX - Medium High Contrast';s.view_settings.exposure=-.29;s.cycles.samples=128
    c=bpy.data.cameras.new('clay');co=bpy.data.objects.new('clay',c);s.collection.objects.link(co);s.camera=co;c.clip_start=.01
    CAM=dict(walk=((-.39,0,1.48),(-.97,0,-.25),19.7),aisle=((-1.45,-.01,1.49),(-.93,-.05,-.36),19.7),seat=((-1.75,-.42,1.30),(-.42,1.0,-.42),30),wall=((-2.1,-.35,1.22),(-.50,1.0,.06),22),row=((-3.55,-.05,1.32),(.75,.62,-.33),24))
    for v in VIEWS or CAM:
        old=v.endswith('_old')
        for o in ALL:o.hide_render=old
        for o in REPL:o.hide_render=not old;o.hide_viewport=not old
        p,d,l=CAM[v.replace('_old','')];c.lens=l;c.sensor_width=36;P=REF@Vector(p);D=(REF.to_3x3()@Vector(d)).normalized();co.matrix_world=Matrix.Translation(P)@D.to_track_quat('-Z','Y').to_matrix().to_4x4();s.render.filepath=str(Path(ST)/f'flythrough_cabin_v02_{v}.png');bpy.ops.render.render(write_still=True);print('CABIN still',v,flush=True)
if OUT!='-':
    assert not Path(OUT).exists(),'file exists'
    for o in list(bpy.data.objects):
        if o not in ALL:bpy.data.objects.remove(o)
    for c in list(bpy.data.collections):
        if c is not COL:bpy.data.collections.remove(c)
    t=bpy.data.texts.new('Cabin 01 | how to place');t.write('Append the collection "Cabin detail 01" into an ornithopter 3.x ship file. Same coordinates, no moving needed.\nThen hide the six old "Cabin seat" objects. Nothing else in the ship changes.\nMaterials are the ship\'s own 2.4 set. After appending, point any material ending in .001 back to the one already in the file.')
    bpy.data.orphans_purge(do_recursive=True);bpy.ops.wm.save_as_mainfile(filepath=OUT,compress=True);print('CABIN saved',OUT)
