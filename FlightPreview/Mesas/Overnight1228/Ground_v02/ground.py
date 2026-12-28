# Rear palace ground: foot terraces, service lanes, drains, sand walls. Metres, palace frame (x along the rear wall, y away from the palace, z up; open sand lies at z -0.07).
# Used by look.py: ground.build(collection, root, mats, height) -> report. Block kit comes from RoyalPads\kit.py (only read).
import sys,math
sys.dont_write_bytecode=True
from pathlib import Path
sys.path.insert(0,str(Path(__file__).parents[2]/'RoyalPads'))
import numpy as np
from kit import Stone
SAND=-.07;LOW=-.40                    # everything on the ground starts below the sand, so nothing floats
BAY=48.;PAIRS=[-451.5+BAY*k for k in range(8)]     # middles of the wall's paired pillars, west half
X0,X1=104.,486.                       # terraces run from beside the deck to the palace corner
A1,A2,A3=8.,30.,62.                   # foot terrace, lower terrace, court
H1,H2=2.6,1.3
L0,L1=106.,120.;LANE=.24              # main service lane
T=math.tan(math.pi/8)

def clip(P,Q):
    """convex polygon P cut by convex polygon Q (both counter-clockwise)"""
    for a,b in zip(Q,np.roll(Q,-1,0)):
        if len(P)<3:return P
        n=np.array([a[1]-b[1],b[0]-a[0]]);d=(P-a)@n;R=[]
        for i in range(len(P)):
            j=(i+1)%len(P)
            if d[i]>=-1e-9:R.append(P[i])
            if (d[i]>1e-9)!=(d[j]>1e-9) and abs(d[i]-d[j])>1e-12:R.append(P[i]+(P[j]-P[i])*d[i]/(d[i]-d[j]))
        P=np.array(R).reshape(-1,2)
    return P
def area(P):x,y=P[:,0],P[:,1];return .5*float(np.sum(x*np.roll(y,-1)-y*np.roll(x,-1)))
def ccw(P):P=np.asarray(P,float);return P if area(P)>0 else P[::-1]
def shrink(P,g):
    n=len(P);e=np.roll(P,-1,0)-P;L=np.linalg.norm(e,axis=1)
    if L.min()<.12:return None
    nn=np.c_[-e[:,1],e[:,0]]/L[:,None];m=nn+np.roll(nn,1,0);m/=np.maximum((m*nn).sum(1),.35)[:,None];Q=P+m*g;return Q if area(Q)>.25 else None
def pave(s,poly,u,mat,top,size=(3.4,2.1),gap=.05,depth=.35,jit=.018,skip=None):
    """slabs in running bond along u, cut to a convex outline"""
    Q=ccw(poly);u=np.array(u,float);u/=np.linalg.norm(u);v=np.array([-u[1],u[0]]);a=Q@u;b=Q@v;rg=s.rg;y=b.min();k=0
    rows=max(1,round((b.max()-y)/size[1]));h=(b.max()-y)/rows
    for r in range(rows):
        x=a.min()-rg.uniform(0,size[0])
        while x<a.max():
            w=size[0]*rg.uniform(.72,1.28);c=np.array([[x,y],[x+w,y],[x+w,y+h],[x,y+h]]);x+=w;P=clip(c[:,:1]*u+c[:,1:]*v,Q)
            if len(P)<3 or area(P)<.5:continue
            q=np.linalg.norm(np.roll(P,-1,0)-P,axis=1);P=P[q>.12] if (q>.12).sum()>=3 else P
            if skip is not None and skip(P.mean(0)):continue
            P=shrink(P,gap/2)
            if P is None:continue
            n=len(P);z=top+rg.uniform(-jit,jit);I=shrink(P,.05);I=P if I is None or len(I)!=n else I
            V=np.r_[np.c_[P,np.full(n,top-depth)],np.c_[P,np.full(n,z-.04)],np.c_[I,np.full(n,z)]]
            F=[tuple(range(2*n,3*n))]+[(j*n+i,j*n+(i+1)%n,(j+1)*n+(i+1)%n,(j+1)*n+i) for j in range(2) for i in range(n)];s.faces(V,F,mat,rg.random(),[0.]*(n+1)+[1.]*n);k+=1
        y+=h
    return k
def bed(s,poly,mat,z,low=LOW):
    """flat bed under slabs or a level of packed ground"""
    P=ccw(poly);n=len(P);s.faces(np.r_[np.c_[P,np.full(n,low)],np.c_[P,np.full(n,z)]],[tuple(range(n,2*n))]+[(i,(i+1)%n,n+(i+1)%n,n+i) for i in range(n)],mat,.5)
def curb(s,pts,mat,w=.7,top=.52,lens=(2.2,3.6),side=0.):
    """kerb stones along a line; side shifts them to the left of the line"""
    pts=np.asarray(pts,float)
    for a,b in zip(pts,pts[1:]):
        d=b-a;L=np.linalg.norm(d)
        if L<.8:continue
        d/=L;n=np.array([-d[1],d[0]]);i=next(j for j in range(len(pts)-1) if pts[j] is a or np.array_equal(pts[j],a));tr=[0.,0.]
        for e,(p,q) in enumerate(((pts[i]-pts[i-1],d) if i else (d,d),(d,pts[i+2]-pts[i+1]) if i<len(pts)-2 else (d,d))):tr[e]=max(0.,math.tan(math.atan2(p[0]*q[1]-p[1]*q[0],p@q)/2)*np.sign(side))*(abs(side)+w/2)
        a=a+d*tr[0];L-=sum(tr);x=s.cuts(0,L,*lens);m=(x[1:]+x[:-1])/2;C=a+m[:,None]*d+n*side;k=len(m)
        s.blocks(np.c_[C,np.full(k,(top+LOW)/2)+s.rg.uniform(-.012,.012,k)],np.c_[(x[1:]-x[:-1])/2-.02,np.full(k,w/2),np.full(k,(top-LOW)/2)],mat,X=np.r_[d,0],c=.05,chip=.10,big=.2)
def edge(s,pts,mat,cop,low,top,open_=()):
    """sloped retaining wall with a coping along a line; the outside is to the left. open_ = stretches (from, to) in x left free for steps"""
    pts=np.asarray(pts,float);n=len(pts);D=[(b-a)/np.linalg.norm(b-a) for a,b in zip(pts,pts[1:])]
    turn=lambda p,q:math.tan(math.atan2(p[0]*q[1]-p[1]*q[0],p@q)/2)
    for i,(a,b) in enumerate(zip(pts,pts[1:])):
        d=D[i];o=np.array([-d[1],d[0]]);m0=turn(D[i-1],d) if i else 0.;m1=turn(d,D[i+1]) if i<n-2 else 0.;iv=[(a,b,m0,m1)]
        if abs(d[1])<1e-6:
            for e,f in open_:
                R=[]
                for p,q,j,k in iv:
                    lo,hi=sorted((p[0],q[0]))
                    if lo<e and f<hi:g=(e,f) if d[0]>0 else (f,e);R+=[(p,np.array([g[0],p[1]]),j,0.),(np.array([g[1],p[1]]),q,0.,k)]
                    else:R.append((p,q,j,k))
                iv=R
        for p,q,j,k in iv:
            h=top-.26;s.course((*p,0),(*q,0),(*o,0),[(-1.3,low),(.95,low),(.42,h),(-1.3,h)],mat,lens=(2.4,4.2),gap=.05,c=.06,m0=j,m1=k,jit=.02)
            s.course((*p,0),(*q,0),(*o,0),[(-1.3,h+.005),(.70,h+.005),(.70,top-.05),(.62,top),(-1.3,top)],cop,lens=(3.2,5.2),gap=.045,c=.04,m0=j,m1=k,jit=.012)
def steps(s,x,y,w,z0,z1,mat,n):
    """a straight flight going down away from the palace, between two low cheeks"""
    r=(z1-z0)/n;t=.42
    for i in range(n):
        top=z1-r*i;y1=y+t*(i+1);k=3;xs=np.linspace(x-w/2,x+w/2,k+1)
        for a,b in zip(xs,xs[1:]):s.box((a+.02,y-.70 if i==0 else y1-t,LOW),(b-.02,y1,top),mat,c=.03,chip=.05)
    for q in(-1,1):s.box((x+q*(w/2+.45)-.42,y-.70,LOW),(x+q*(w/2+.45)+.42,y+t*n+.25,z1+.16),mat,c=.06,chip=.12)
def post(s,x,y,z,M,h=1.15):
    """small stone post with a lamp under its cap"""
    s.box((x-.42,y-.42,LOW),(x+.42,y+.42,z+h-.52),M['stone'],c=.05);s.box((x-.27,y-.27,z+h-.53),(x+.27,y+.27,z+h-.17),M['lamp'],c=.02,chip=0);s.box((x-.46,y-.46,z+h-.18),(x+.46,y+.46,z+h),M['stone'],c=.06)

def lane(s,poly,u,mat,band,top,step,off,size,bw=1.3):
    """slabs with a pale stone band across every step metres, in line with the lamps"""
    Q=ccw(poly);u=np.array(u,float);u/=np.linalg.norm(u);v=np.array([-u[1],u[0]]);a=Q@u;b=Q@v;lo,hi=b.min()-1,b.max()+1;n=0
    X=[x for x in np.arange(math.ceil((a.min()-off)/step)*step+off,a.max(),step) if a.min()+2.5<x<a.max()-2.5];c=[a.min()-1]+[y for x in X for y in(x-bw/2,x+bw/2)]+[a.max()+1]
    for i,(p,q) in enumerate(zip(c,c[1:])):
        R=np.array([[p,lo],[q,lo],[q,hi],[p,hi]]);P=clip(R[:,:1]*u+R[:,1:]*v,Q)
        if len(P)>2 and area(P)>.4:n+=pave(s,P,v if i%2 else u,band if i%2 else mat,top+(.012 if i%2 else 0),(3.0,bw) if i%2 else size)
    return n
def ring(s,P,w0,w1,mat,top,size):
    """a band inside a convex outline, laid along each side"""
    P=ccw(P);A=shrink(P,w0) if w0 else P;B=shrink(P,w1);n=0
    for i in range(len(P)):
        j=(i+1)%len(P);n+=pave(s,np.array([A[i],A[j],B[j],B[i]]),A[j]-A[i],mat,top,(size,w1-w0))
    return n
def heap(s,mat,x,y,d,a,b,A,rg,nu=23,nv=13):
    """a low tongue of blown sand; d = its long direction, a and b its half lengths, A its height. Where it is lower than the stone, the stone shows"""
    d=np.array(d,float);d/=np.linalg.norm(d);n=np.array([-d[1],d[0]]);U=np.linspace(-1.7,1.7,nu);V=np.linspace(-1.7,1.7,nv);f=rg.uniform(0,6.28,4);G=[]
    for p in U:
        for q in V:
            qq=q+.35*math.sin(p*2.1+f[0])+.14*math.sin(p*5.3+f[1]);h=A*math.exp(-p*p*1.15-qq*qq*1.15)*(1+.13*math.sin(p*4.4+q*3+f[2]))
            G.append((*(np.array([x,y])+d*p*a+n*q*b),SAND-.10+h))
    Q=np.arange(nu*nv).reshape(nu,nv);F=np.stack([Q[:-1,:-1],Q[1:,:-1],Q[1:,1:],Q[:-1,1:]],-1).reshape(-1,4);s.raw(np.array(G),F.ravel(),np.full(len(F),4),mat,.5,0.,True)
def near(P,runs):
    """distance to the nearest kerb"""
    D=np.full(len(P),1e9)
    for r in runs:
        r=np.asarray(r,float)
        for a,b in zip(r,r[1:]):
            d=b-a;t=np.clip(((P-a)@d)/(d@d),0,1);D=np.minimum(D,np.linalg.norm(P-a-t[:,None]*d,axis=1))
    return D

def build(col,root,M,height):
    """height(x, y) = what already stands there, metres"""
    done=[];S=lambda n,seed:done.append(Stone('Palace ground | '+n,col,seed)) or done[-1];rg=np.random.default_rng(11)
    free=lambda P,m=2.:all(height(x+a,y+b)<.05 for x,y in P for a in(-m,0,m) for b in(-m,0,m));log={}
    t=S('terrace walls',1);f=S('terrace paving',2);g=S('packed ground',3);st=S('steps',4);lp=S('lamps',5);k=S('kerbs',6);p=S('lane paving',7);dr=S('drains',8);w=S('sand walls',9);sd=S('blown sand',10)
    ALL=[-q*x for q in(-1,1) for x in PAIRS]
    # ---- terraces against the palace, one each side of the deck
    for q in(-1,1):
        F=lambda P:[(q*x,y) for x,y in P];fly=[-427.5+2*BAY*i for i in range(4)];op=sorted((q*-x-5.9,q*-x+5.9) for x in fly);L=lambda P:F(P) if q>0 else F(P)[::-1]
        edge(t,L([(X0,A1),(X0,A2-9),(X0+9,A2),(X1-9,A2),(X1,A2-9),(X1,A1)]),M['stone'],M['pale'],LOW,H1,op)
        edge(t,L([(X0+6,A2-3.6),(X0+6,A3-14),(X0+20,A3),(X1-14,A3),(X1,A3-14),(X1,A2-9.0)]),M['stone'],M['pale'],LOW,H2,op)
        bed(g,F([(X0+.6,A1),(X0+.6,A2-9.2),(X0+9.2,A2-.6),(X1-9.2,A2-.6),(X1-.6,A2-9.2),(X1-.6,A1)]),M['joint'],H1-.10)
        T1=[(X0+1.35,A1),(X0+1.35,A2-9.56),(X0+9.56,A2-1.35),(X1-9.56,A2-1.35),(X1-1.35,A2-9.56),(X1-1.35,A1)]
        # upper walk: large slabs, with a darker field in every bay so the walk keeps time with the wall
        c=[X0]+[y for x in PAIRS[::-1] for y in(-x-3.2,-x+3.2)]+[X1]
        for i,(a,b) in enumerate(zip(c,c[1:])):
            P=clip(np.array([[a,A1],[b,A1],[b,A2],[a,A2]]),ccw(T1))
            if len(P)>2 and area(P)>1:pave(f,F(P),(0,1) if i%2 else (1,0),M['pale'] if i%2 else M['floor'],H1-.02,(3.6,3.2) if i%2 else (5.6,3.3),depth=.30)
        bed(g,F([(X0+6.6,A2-3.),(X0+6.6,A3-14.2),(X0+20.2,A3-.6),(X1-14.2,A3-.6),(X1-.6,A3-14.2),(X1-.6,A2-8.4)]),M['packed'],H2-.10)
        pave(f,F([(X0+20.6,A3-4.2),(X0+20.6,A3-1.35),(X1-14.6,A3-1.35),(X1-14.6,A3-4.2)]),(1,0),M['floor'],H2-.02,(4.2,1.4),depth=.28)
        for x in PAIRS:
            X=-q*x
            for e in(-5.5,5.5):pave(f,F([(-x+e-.8,A2+.8),(-x+e-.8,A3-4.25),(-x+e+.8,A3-4.25),(-x+e+.8,A2+.8)]),(0,1),M['pale'],H2-.02,(3.2,1.6),depth=.28)
            # drain: two rows of stone, a dark channel, and a sand trap under a bronze grate before the long channel
            for e in(-.95,.95):curb(dr,[(X+e,A3+1.02),(X+e,98.55)],M['pale'],w=.6,top=.16,lens=(2.4,3.8))
            bed(dr,[(X-.62,A3+1.02),(X+.62,A3+1.02),(X+.62,98.55),(X-.62,98.55)],M['dark'],-.02);bed(dr,[(X-1.3,99.2),(X+1.3,99.2),(X+1.3,101.8),(X-1.3,101.8)],M['dark'],-.03)
            for a,b in(((X-1.93,98.58),(X-1.31,102.38)),((X+1.31,98.58),(X+1.93,102.38)),((X-1.29,98.58),(X+1.29,99.18)),((X-1.29,101.82),(X+1.29,102.38))):dr.box((*a,LOW),(*b,.34),M['pale'],c=.05,chip=.12)
            for i in range(7):dr.box((X-1.36+i*.42,99.12,.12),(X-1.20+i*.42,101.88,.27),M['bronze'],c=.02,chip=0)
            for e in(-5.5,5.5):
                t.box((X+e-1.1,A2-.5,LOW),(X+e+1.1,A2+1.25,H1+.16),M['stone'],c=.08,chip=.12);t.box((X+e-1.2,A2-.6,H1+.165),(X+e+1.2,A2+1.35,H1+.42),M['green'],c=.05,chip=.05)
                t.box((X+e-1.1,A3-.5,LOW),(X+e+1.1,A3+1.25,H2+.16),M['stone'],c=.08,chip=.12);t.box((X+e-1.2,A3-.6,H2+.165),(X+e+1.2,A3+1.35,H2+.42),M['green'],c=.05,chip=.05)
                z=H1+.42;y=A2+.38;lp.box((X+e-.34,y-.34,z),(X+e+.34,y+.34,z+.14),M['bronze'],c=.02,chip=0);lp.box((X+e-.25,y-.25,z+.13),(X+e+.25,y+.25,z+.62),M['lamp'],c=.02,chip=0);lp.box((X+e-.38,y-.38,z+.61),(X+e+.38,y+.38,z+.74),M['bronze'],c=.02,chip=0)
        for x in fly:steps(st,q*-x,A2,10.,H2-.1,H1,M['pale'],8);steps(st,q*-x,A3,10.,SAND,H2,M['pale'],8)
        curb(dr,[(q*X0,A1-.4),(q*X1,A1-.4)],M['pale'],w=.8,top=H1+.02,lens=(3.,4.6))
        # the long channel beside the lane takes the water to the cisterns under the deck
        curb(dr,L([(X0-6,102.7),(X1,102.7)]),M['pale'],w=.6,top=.16,lens=(2.6,4.));bed(dr,F([(X0-6,103.02),(X1,103.02),(X1,104.85),(X0-6,104.85)]),M['dark'],-.02)
        # sand that has blown against the lower wall, between drains and steps
        for x in fly:
            for a,b in((-24+8.2,-7.6),(7.6,24-8.2),(24+8.2,48-8.2)):
                if rg.random()<.72 and -x+b<X1-16 and -x+a>X0+22:m=(a+b)/2;heap(sd,M['sand'],q*(-x)+m,A3+1.1,(1,0),(b-a)/2*rg.uniform(.6,.8),rg.uniform(1.6,3.0),rg.uniform(.55,1.05),rg)
    # ---- lanes. Outlines share their edges, so slabs never lie on each other
    W=(L1-L0)/2;mid=(L0+L1)/2;E=486.
    p1=np.array([(-(E+T*W),L0),(E+T*W,L0),(E-T*W,L1),(-(E-T*W),L1)]);Lw,Le=111.,72.
    west=np.array([p1[0],p1[3],p1[3]+Lw*np.array([-.7071,-.7071]),p1[0]+Lw*np.array([-.7071,-.7071])]);east=np.array([p1[1],p1[2],p1[2]+Le*np.array([.7071,-.7071]),p1[1]+Le*np.array([.7071,-.7071])])
    court=np.array([(-62,L1),(62,L1),(62,138),(44,156),(-44,156),(-62,138)]);ax,bend,V6=6.,292.,np.array([-.7071,.7071])
    axis=np.array([(-ax,156),(ax,156),(ax,bend+T*ax),(-ax,bend-T*ax)]);diag=np.array([axis[3],axis[2],axis[2]+V6*138,axis[3]+V6*138])
    north=[(128,L1),(140,L1),(140,183),(128,183)];nw=[(-337,L1),(-325,L1),(-325,151),(-337,151)];front=[(-90,97.4),(90,97.4),(90,L0),(-90,L0)]
    for P in(p1,west,east,court,axis,diag,north,nw,front):bed(p,P,M['joint'],LANE-.10)
    sz=(4.4,2.8);log['slabs main']=lane(p,p1,(1,0),M['paving'],M['pave_pale'],LANE,24.,12.,sz)
    for n,P,u,o in(('west',west,(1,1),0.),('east',east,(1,-1),0.),('axis',axis,(0,1),0.),('diag',diag,(-1,1),12.),('north',north,(0,1),0.),('nw',nw,(0,1),0.)):log['slabs '+n]=lane(p,P,u,M['paving'],M['pave_pale'],LANE,24.,o,sz)
    log['slabs front']=pave(p,front,(1,0),M['paving'],LANE,(4.4,2.85))
    # court before the deck: a pale border, a thin green line, and four loading bays for the floating transports
    c=ring(p,court,0,2.4,M['pave_pale'],LANE+.01,4.2)+ring(p,court,2.4,3.2,M['green'],LANE+.01,3.2);I=shrink(ccw(court),3.2);BX=[-38.,-16.,16.,38.];hw,y0,y1=4.4,129.6,148.2
    xs=[-70]+[v for x in BX for v in(x-hw,x+hw)]+[70]
    for a,b in((y0-20,y0),(y1,y1+20)):c+=pave(p,clip(np.array([[-70,a],[70,a],[70,b],[-70,b]],float),I),(1,0),M['paving'],LANE,(6.0,3.4))
    for i,(a,b) in enumerate(zip(xs,xs[1:])):
        R=np.array([[a,y0],[b,y0],[b,y1],[a,y1]],float)
        if i%2:c+=ring(p,R,0,.9,M['pave_pale'],LANE+.03,3.0)+pave(p,shrink(R,.9),(0,1),M['landing'],LANE-.03,(3.4,2.4))
        else:c+=pave(p,clip(R,I),(1,0),M['paving'],LANE,(5.4,3.1))
    log['slabs court']=c
    runs=[[west[3],p1[0],(-92,L0)],[(92,L0),p1[1],east[3]],[west[2],p1[3],(-337,L1)],[(-325,L1),(-62,L1),(-62,138),(-44,156),(-ax,156),axis[3],diag[3]],[diag[2],axis[2],(ax,156),(44,156),(62,138),(62,L1),(128,L1),(128,183)],[(140,183),(140,L1),p1[2],east[2]],[(-337,L1),(-337,151)],[(-325,151),(-325,L1)]]
    for i,r in enumerate(runs):curb(k,r,M['pale'],w=1.1,top=LANE+.22,side=-.57 if i<2 else .57)
    P=[(x,L1+1.75) for x in range(-468,481,24) if not(-64<x<64 or -342<x<-320 or 124<x<144)]+[(x,101.7) for x in range(-444,481,24) if abs(x)>108]+[(s_*(ax+1.75),y) for s_ in(-1,1) for y in range(168,288,24)]+[(s_*63.75,130) for s_ in(-1,1)]+[(s_*20,157.75) for s_ in(-1,1)]
    P=[a for a in P if height(*a)<.05 and (a[1]>L0 or min(abs(a[0]-x) for x in ALL)>2.6)]
    for a in P:post(lp,*a,SAND,M)
    log['lamp posts']=len(P)
    # sand that creeps over the kerbs from the open side, never across a whole lane
    n=0
    for x in np.arange(-470,475,17.):
        x=x+rg.uniform(-6,6);inn=(-70<x<70) or (-350<x<-312) or (116<x<152)
        if rg.random()<.62 and not inn:heap(sd,M['sand'],x,L1+rg.uniform(.4,1.6),(1,rg.uniform(-.10,.10)),rg.uniform(6,14),rg.uniform(2.6,4.6),rg.uniform(.72,.98),rg);n+=1
    for y in np.arange(172,286,16.):
        for e in(-1,1):
            if rg.random()<(.62 if e<0 else .3):heap(sd,M['sand'],e*(ax+rg.uniform(.6,1.4)),y+rg.uniform(-5,5),(rg.uniform(-.1,.1),1),rg.uniform(5,10),rg.uniform(1.8,3.0),rg.uniform(.66,.9),rg);n+=1
    for x,y,d in((-57,146,(1,1)),(55,149,(-1,1)),(-30,157,(1,0)),(33,157,(1,0))):heap(sd,M['sand'],x,y,d,rg.uniform(6,9),rg.uniform(2.4,3.6),rg.uniform(.75,.95),rg);n+=1
    log['sand over kerbs']=n
    # ---- low curved walls that stop blown sand, in rings around the deck; stepped ends, a drift on the outer side
    n=0;O=np.array([0.,50.])
    for i,r in enumerate(np.arange(140.,330.,43.)):
        span=80./r;gap=15./r;A=np.arange(-9,10)*(span+gap)+(0 if i%2 else (span+gap)/2)
        for m in A:
            if abs(m)>1.0 or not -205<r*math.sin(m)<150:continue
            th=np.linspace(m-span/2,m+span/2,25);pt=lambda rr:np.c_[O[0]+rr*np.sin(th),O[1]+rr*np.cos(th)];foot=np.r_[pt(r-2.),pt(r+2.),pt(r+11.)]
            onlane=lambda x,y:abs(x)<ax+5 and y<310 or y<L1+7 or abs(x)<70 and y<163 or 120<x<148 and y<190 or abs(x+y-bend)<16 and x<8 and y>280
            ok=np.array([free([(x,y)],2.5) and not onlane(x,y) for x,y in foot]).reshape(3,-1).all(0);best=(0,0);j=0
            while j<25:
                if ok[j]:
                    q=j
                    while q<25 and ok[q]:q+=1
                    best=max(best,(q-j,-j));j=q
                j+=1
            c,j=best[0],-best[1]
            if (th[1]-th[0])*r*(c-1)<34:continue
            a0,a1=th[j],th[j+c-1];Ls=(a1-a0)*r;xs=w.cuts(0,Ls,2.4,3.4);N=len(xs)-1;n+=1
            for z,(u0,u1) in enumerate(zip(xs,xs[1:])):
                h=3.0-[1.9,1.2,.55,0][min(z,N-1-z,3)];jit=w.rg.uniform(-.03,.03);zm=LOW+(h-.34-LOW)*.52
                for (lo,hi,wo0,wo1,wi0,wi1,mt) in((LOW,zm-.01,1.75,1.42,1.45,1.16,M['stone']),(zm+.01,h-.34,1.40,1.05,1.14,.85,M['stone']),(h-.335,h,1.22,1.18,1.02,.98,M['pale'])):
                    V=[];sh=0. if lo!=zm+.01 else .0
                    for zz,ro,ri in((lo,wo0,wi0),(hi,wo1,wi1)):
                        for uu in(u0+.03,u1-.03):an=a0+uu/r;V+=[(O[0]+(r-ri+jit)*math.sin(an),O[1]+(r-ri+jit)*math.cos(an),zz),(O[0]+(r+ro+jit)*math.sin(an),O[1]+(r+ro+jit)*math.cos(an),zz)]
                    w.faces(V,[(0,1,3,2)[::-1],(4,5,7,6),(0,2,6,4)[::-1],(1,3,7,5),(0,1,5,4),(2,3,7,6)[::-1]],mt,w.rg.random())
            nu,nv=41,9;U=np.linspace(0,1,nu);V=np.linspace(0,1,nv);ph=rg.uniform(0,6,3);wd=(5.6+1.6*np.sin(U*7+ph[0])+.8*np.sin(U*17+ph[1]))*np.sin(np.pi*np.clip(U*.94+.03,0,1))**.45;hh=(.62+.42*np.sin(U*9+ph[2]))*np.sin(np.pi*np.clip(U*.96+.02,0,1))**.7;G=[]
            for a,ww,h in zip(U,wd,hh):
                an=a0+a*(a1-a0)
                for v in V:rr=r+.95+v*ww;G.append((O[0]+rr*math.sin(an),O[1]+rr*math.cos(an),(h+.12)*(1-v)**1.7-.12+SAND))
            Q=np.arange(nu*nv).reshape(nu,nv);Fq=np.stack([Q[:-1,:-1],Q[:-1,1:],Q[1:,1:],Q[1:,:-1]],-1).reshape(-1,4);sd.raw(np.array(G),Fq[:,::-1].ravel(),np.full(len(Fq),4),M['sand'],.5,0.,True)
    log['sand walls']=n
    obs=[o for o in (s.done(root) for s in done) if o]
    # how much sand lies on the slabs: most beside kerbs and walls, least where the transports float
    for o in obs:
        if 'paving' not in o.name:continue
        me=o.data;P=np.empty(len(me.vertices)*3,'f');me.vertices.foreach_get('co',P);P=P.reshape(-1,3)[:,:2].astype(float)
        if 'lane' in o.name:d=near(P,runs);v=1-np.clip((d-.5)/5.5,0,1)
        else:v=np.where(P[:,1]<A2,.75*(1-np.clip((P[:,1]-A1)/9,0,1))+.18,.45)
        me.attributes.new('sandy','FLOAT','POINT').data.foreach_set('value',v.astype('f'))
    return obs,log
