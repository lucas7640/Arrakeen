# Roofs for the 286 big flat city blocks ("Old city | number . height"): old concrete giants, now stores, cisterns and workshops of the city. Everything lies on top of the old lids, the blocks themselves stay as they are.
# Edge wall, sunken walk behind it, raised decks of large concrete plates parted by service lanes, and on every deck one job: wind scoops, light saws, a dew basin, a sunken court or light shafts. No houses.
# Metres on "1.6.12 | World slide" (mesh units are metres / 1.5). Outlines come from prep\blocks.json (all convex).
import bpy,json,math,numpy as np
from pathlib import Path
D=bpy.data;NAMES=dict(wall='163 | Old foundations',silt='163 | Silt',dark='Basin | Citadel • Milled graphite',tung='Basin | Citadel • Tungsten',bronze='Basin | Citadel • Sand bronze',sand='ARR19 • Dune sand');KEYS=list(NAMES);K={k:i for i,k in enumerate(KEYS)}
WIND=np.array([math.cos(math.radians(-22)),math.sin(math.radians(-22))]);DECK=2.4;PLATE=.5
area=lambda P:.5*float(np.sum(P[:,0]*np.roll(P[:,1],-1)-P[:,1]*np.roll(P[:,0],-1)))
def cut(P,n,c):
    """keeps the part of a convex outline where n.p <= c"""
    if P is None or len(P)<3:return None
    d=P@n-c;Q=[]
    for i in range(len(P)):
        j=(i+1)%len(P)
        if d[i]<=0:Q.append(P[i])
        if (d[i]<0)!=(d[j]<0) and abs(d[i]-d[j])>1e-12:Q.append(P[i]+(P[j]-P[i])*d[i]/(d[i]-d[j]))
    if len(Q)<3:return None
    Q=np.array(Q);k=np.linalg.norm(Q-np.roll(Q,1,0),axis=1)>.02;Q=Q[k];return Q if len(Q)>2 and area(Q)>.5 else None
def inset(P,g):
    if P is None:return None
    Q=P if g>=0 else np.array([P.min(0)-9,[P[:,0].max()+9,P[:,1].min()-9],P.max(0)+9,[P[:,0].min()-9,P[:,1].max()+9]])
    for i in range(len(P)):
        e=P[(i+1)%len(P)]-P[i];l=np.linalg.norm(e)
        if l>1e-6:n=np.array([e[1],-e[0]])/l;Q=cut(Q,n,n@P[i]-g)
    return Q
def rect(P,x0,x1,y0,y1):
    for n,c in(((-1,0),-x0),((1,0),x1),((0,-1),-y0),((0,1),y1)):P=cut(P,np.array(n,float),c)
    return P
def simple(P):
    """long sides, and one bevel for every round corner; lies at most a hand outside the real outline"""
    e=np.roll(P,-1,0)-P;l=np.linalg.norm(e,axis=1);k=[i for i in range(len(P)) if l[i]>6.];N=[np.array([e[i][1],-e[i][0]])/l[i] for i in k];A=[]
    for a,b in zip(N,N[1:]+N[:1]):
        A.append((a,0));m=a+b
        if a@b<.985:A.append((m/np.linalg.norm(m),1))
    while True:
        h=[(P@n).max() for n,_ in A];Q=[]
        for i in range(len(A)):j=(i+1)%len(A);Q.append(np.linalg.solve(np.array([A[i][0],A[j][0]]),[h[i],h[j]]))          # Q[i] lies between side i and side i+1
        Q=np.array(Q);l=np.linalg.norm(Q-np.roll(Q,1,0),axis=1);bad=[i for i in range(len(A)) if A[i][1] and l[i]<2.6]
        if not bad:return Q
        A.pop(min(bad,key=lambda i:l[i]))
def mitre(P,g):
    Q=[];n=len(P)
    for i in range(n):
        a=P[i]-P[i-1];b=P[(i+1)%n]-P[i];na=np.array([a[1],-a[0]])/np.linalg.norm(a);nb=np.array([b[1],-b[0]])/np.linalg.norm(b);Q.append(np.linalg.solve(np.array([na,nb]),[na@P[i]-g,nb@P[i]-g]))
    return np.array(Q)
class S:
    def __init__(s):s.V=[];s.F=[];s.m=[];s.n=0;s.parts=[];s.W=[];s.tone=1.
    def put(s,V,F,m):s.V.append(np.asarray(V,float));s.F+=[tuple(int(i)+s.n for i in f) for f in F];s.m+=[K[m]]*len(F) if isinstance(m,str) else [K[x] for x in m];s.n+=len(V);V=s.V[-1];s.W.append(np.full(len(V),s.tone));s.parts.append((V.min(0),V.max(0)))
    def loft(s,L,mats,cap=True,foot=False):
        n=len(L[0]);q=len(L);F=[];m=[]
        for i in range(q-1):
            for j in range(n):F.append((i*n+j,i*n+(j+1)%n,(i+1)*n+(j+1)%n,(i+1)*n+j));m.append(mats if isinstance(mats,str) else mats[i])
        if cap:F.append(tuple(range((q-1)*n,q*n)));m.append(mats if isinstance(mats,str) else mats[-1])
        if foot:F.append(tuple(range(n))[::-1]);m.append(mats if isinstance(mats,str) else mats[0])
        s.put(np.concatenate(L),F,m)
z3=lambda P,z:np.c_[P,np.full(len(P),z)]
def box(s,x0,x1,y0,y1,z0,z1,mat,c=.18,bat=0.):
    q=lambda o:np.array([(x0+o,y0+o),(x1-o,y0+o),(x1-o,y1-o),(x0+o,y1-o)]);s.loft([z3(q(0),z0),z3(q(bat),z1-c),z3(q(bat+c),z1)],mat)
def prism(s,P,z0,z1,mat,c=0.):s.loft([z3(P,z0),z3(P,z1)] if not c else [z3(P,z0),z3(P,z1-c),z3(mitre(P,c),z1)],mat)
def pull(s,C,a0,a1,axis,mat):
    """closed profile (u,z), counter-clockwise, pulled along x or y"""
    C=np.asarray(C,float);f=(lambda t:np.c_[np.full(len(C),t),C]) if axis=='x' else (lambda t:np.c_[C[:,0],np.full(len(C),t),C[:,1]]);L=[f(a0),f(a1)]
    if axis=='y':L=L[::-1]
    s.loft(L,mat,True,True)
def strip(s,G,H_):
    """sheet of sand: G = rows of points (x,y), H_ = heights of the same shape"""
    n,m=len(G),len(G[0]);V=np.array([(*G[i][j],H_[i][j]) for i in range(n) for j in range(m)]);F=[]
    for i in range(n-1):
        for j in range(m-1):
            q=(i*m+j,i*m+j+1,(i+1)*m+j+1,(i+1)*m+j)
            if V[list(q),2].max()>q_low(V,q):F.append(q)
    if not F:return
    a=V[F[0][1]]-V[F[0][0]];b=V[F[0][2]]-V[F[0][0]]
    if a[0]*b[1]-a[1]*b[0]<0:F=[f[::-1] for f in F]
    use=np.unique(np.array(F));mp={int(k):i for i,k in enumerate(use)};s.put(V[use],[tuple(mp[i] for i in f) for f in F],'sand')
q_low=lambda V,q:s_floor[0]
s_floor=[0.]
def wav(x,y,k):return .5+.5*math.sin(x*.061+1.9*math.sin(y*.037+k))*math.cos(y*.053+1.3*math.sin(x*.029+k*2.1))
def heap(s,x,y,z,ex,a,b,h,k,nu=7,nv=6):
    """low tail of sand in the lee of something: starts at x,y and runs along ex (unit vector), a long, b half wide"""
    ey=np.array([-ex[1],ex[0]]);G=[];Q=[]
    for u in(0.,.1,.24,.4,.58,.78,1.):          # rises from the deck in front, so no open lip
        g=[];q=[]
        for v in np.linspace(-1,1,nv):
            w=b*(1-.35*u);p=np.array([x,y])+ex*(a*u)+ey*(w*v);t=h*(1-u)**1.5*(1-abs(v)**2.4)*(.75+.5*wav(*(p*3),k));g.append(p);q.append(z+(t if t>.12 and u>0 else -.35))
        G.append(g);Q.append(q)
    s_floor[0]=z;strip(s,G,Q)
# ---- things on the decks. All in the frame of the block, z = top of the deck body
def scoop(s,x,y,z,ax,h=8.2,l=25.,w=12.5):
    """wind scoop: a tall mouth into the wind, the back runs down to the deck in one curve. ax = 0..3, the side of the mouth (+x,+y,-x,-y)"""
    t=np.linspace(0,1,9);top=np.c_[l/2-l*t,h*(1-t)**1.55*(1-.0*t)+1.0];C=np.r_[[[l/2-1.6,0]],[[l/2,h+1.]],top[1:],[[-l/2-1.5,0]]];T=S()
    for q in(-1,1):pull(T,C,q*w/2-.8,q*w/2+.8,'y','wall')
    low=top-[0,1.1];low[0]=[l/2-1.,h-.1];pull(T,np.r_[top[::-1],low][::-1] if area(np.r_[top[::-1],low])<0 else np.r_[top[::-1],low],-w/2,w/2,'y','wall')
    box(T,l/2-9.5,l/2-8.5,-w/2+.3,w/2-.3,-.1,h*.54,'dark',.05)
    fin=np.r_[[[l/2-8.8,-.1],[l/2-2.2,-.1]],[p-[0,.75] for p in top if l/2-9<p[0]<l/2-2]];fin[2:,1]=np.minimum(fin[2:,1],h*.8)          # fins reach into the shell, never through it
    for q in(-1,0,1):pull(T,fin,q*w*.235-.3,q*w*.235+.3,'y','wall')
    box(T,l/2-2.4,l/2+1.2,-w/2-1.6,w/2+1.6,-.1,1.15,'silt',.2);turn(s,T,x,y,z,ax)
def turn(s,T,x,y,z,ax):
    c,n=[(1,0),(0,1),(-1,0),(0,-1)][ax%4]
    for V in T.V:X=V[:,0].copy();V[:,0],V[:,1]=x+c*X-n*V[:,1],y+n*X+c*V[:,1];V[:,2]+=z
    V=np.concatenate(T.V);s.F+=[tuple(i+s.n for i in f) for f in T.F];s.m+=T.m;s.V.append(V);s.W.append(np.concatenate(T.W));s.n+=len(V);s.parts+=[(np.array([v.min(0),v.max(0)])[0],v.max(0)) for v in T.V]
def saw(s,x0,x1,y,z,d):
    """light saw: a long low shell, closed towards the sun, open slots between fins on the shaded side. d = +1/-1, side of the slots in y"""
    T=S();C=np.array([(-5.2,0),(5.2,0),(5.2,1.0),(3.6,1.4),(-2.2,5.2),(-4.4,5.6),(-4.6,4.9),(-3.0,4.4),(-3.6,1.2),(-5.2,1.0)])[:];pull(T,C,x0,x1,'x','wall');n=max(3,round((x1-x0)/6.5))
    pull(T,[(-3.75,1.1),(-3.3,1.1),(-2.75,4.6),(-3.2,4.6)],x0+.9,x1-.9,'x','dark')
    for i in range(n+1):a=x0+.7+(x1-x0-1.4)*i/n;pull(T,[(-4.9,.9),(-3.0,.9),(-2.6,4.9),(-4.35,5.1)],a-.45,a+.45,'x','wall')
    m=max(1,round((x1-x0)/15.))          # ribs over the closed back
    for i in range(m+1):a=x0+.9+(x1-x0-1.8)*i/m;pull(T,[(5.5,0),(5.5,1.25),(3.7,1.75),(-2.1,5.55),(-4.0,5.9),(-4.0,5.2),(3.,.8),(3.,0)],a-.55,a+.55,'x','wall')
    for V in T.V:
        V[:,2]*=1.38
        if d<0:V[:,0]=x0+x1-V[:,0];V[:,1]*=-1
        V[:,1]+=y;V[:,2]+=z
    s.V+=T.V;s.W+=T.W;s.F+=[tuple(i+s.n for i in f) for f in T.F];s.m+=T.m;s.n+=T.n;s.parts+=[(V.min(0),V.max(0)) for V in T.V]
def basin(s,x,y,z,R,n=40):
    """dew basin: a wide shallow bowl of concrete; the night dew runs along the ribs to the grate in the middle and down into the cistern"""
    a=np.arange(n)*2*math.pi/n;L=lambda r,h:np.c_[x+r*np.cos(a),y+r*np.sin(a),np.full(n,z+h)];s.loft([L(R+3.4,0),L(R+2.,3.9),L(R+1.2,4.3),L(R-.6,4.3),L(R-1.2,3.7),L(R*.55,1.65),L(5.6,.95)],['wall']*4+['silt','silt','silt'])
    s.loft([L(6.4,.3),L(6.2,1.5),L(5.4,1.5),L(5.1,1.2)],['bronze','bronze','bronze','dark'])
    for i in range(16):
        b=2*math.pi*(i+.5)/16;d=np.array([math.cos(b),math.sin(b)]);t=np.array([-d[1],d[0]]);P=[]
        for r,h in((6.,1.2),(R*.55,1.95),(R-1.3,4.0)):
            for q,o in((-1,-.9),(-.7,.0),(.7,.0),(1,-.9)):P.append((*(np.array([x,y])+d*r+t*q*.55),z+h+o))
        F=[(i_*4+j,i_*4+j+1,(i_+1)*4+j+1,(i_+1)*4+j) for i_ in(0,1) for j in range(3)];P=np.array(P);N=np.cross(P[F[1][1]]-P[F[1][0]],P[F[1][2]]-P[F[1][0]])[2];s.put(P,[f if N>0 else f[::-1] for f in F],'wall')
def shaft(s,x,y,z,a=4.6,b=4.6):
    """light shaft: thick kerb, dark opening with three beams over it"""
    q=lambda o:np.array([(x-a-o,y-b-o),(x+a+o,y-b-o),(x+a+o,y+b+o),(x-a-o,y+b+o)]);s.loft([z3(q(1.9),z),z3(q(1.5),z+2.1),z3(q(1.1),z+2.4),z3(q(.0),z+2.4),z3(q(-.05),z+1.05)],['wall']*4+['dark'])
    for i in(-1,0,1):box(s,x+i*a*.5-.35,x+i*a*.5+.35,y-b-.2,y+b+.2,z+1.3,z+2.15,'wall',.08)
def head(s,x,y,z,ax):
    """top of a stair: thick little house for the door, two steps in front"""
    T=S();box(T,-3.1,1.4,-2.3,2.3,-.1,3.5,'wall',.35,.25);box(T,1.2,2.5,-2.3,-1.15,-.1,3.3,'wall',.2);box(T,1.2,2.5,1.15,2.3,-.1,3.3,'wall',.2);box(T,1.1,2.8,-2.5,2.5,2.75,3.45,'wall',.2);box(T,1.15,1.6,-1.2,1.2,.1,2.8,'dark',.03);box(T,1.2,3.1,-1.5,1.5,-.1,.32,'silt',.05);turn(s,T,x,y,z,ax)
def roof(r):
    """one block: returns name, origin and mesh data in metres"""
    num=int(r['n'].split('|')[1].split('•')[0]);rg=np.random.default_rng(num);P=np.array(r['roof'])[:,:2];P=P if area(P)>0 else P[::-1];H=r['top'];c0=P.mean(0);P=P-c0
    r2=np.random.default_rng(num+77000);best=None          # block frame: smallest box round the outline, x along the long side
    for i in range(len(P)):
        e=P[(i+1)%len(P)]-P[i]
        if np.linalg.norm(e)<6:continue
        e/=np.linalg.norm(e);M=np.array([e,[-e[1],e[0]]]);q=P@M.T;d=np.ptp(q,axis=0)
        if best is None or d.prod()<best[0]:best=(d.prod(),M,d)
    M=best[1]
    if best[2][0]<best[2][1]:M=np.array([M[1],-M[0]])
    Q=simple(P@M.T);s=S();w=M@WIND;mouth=max(range(4),key=lambda k:-(np.array([(1,0),(0,1),(-1,0),(0,-1)][k])@w))
    # edge wall
    L=[z3(mitre(Q,g),z) for g,z in((1.,-.15),(1.,1.9),(1.45,2.35),(3.2,2.35),(3.6,2.0),(4.0,-.15))];s.loft(L,'wall',False)
    A=inset(Q,11.5 if best[2].min()>120 else 9.5);lo,hi=A.min(0),A.max(0);nx=int(np.clip(round((hi[0]-lo[0])/118),1,4));ny=2 if hi[1]-lo[1]>215 else 1;G=8.;cx=[lo[0]-1]+[lo[0]+(hi[0]-lo[0])*(i/nx+rg.uniform(-.035,.035)) for i in range(1,nx)]+[hi[0]+1];cy=[lo[1]-1]+([(lo[1]+hi[1])/2] if ny==2 else [])+[hi[1]+1];job=rg.choice(['wind','wind','light','light','water','court']);first=int(rg.integers(2));cnt={};isl=0;lee=[];front=[];wet=[];decks=[]
    for i in range(nx):
        for j in range(ny):
            I=rect(A,cx[i]+(G/2 if i else 0),cx[i+1]-(G/2 if i<nx-1 else 0),cy[j]+(G/2 if j else 0),cy[j+1]-(G/2 if j<ny-1 else 0))
            if I is None or area(I)<1100:continue
            isl+=1;decks.append(I);a,b=I.min(0),I.max(0);inn=inset(I,7.);C=I.mean(0);cxy=np.array([(I[:,0]*1).mean(),(I[:,1]*1).mean()]);x_,y_=I[:,0],I[:,1];cr=x_*np.roll(y_,-1)-np.roll(x_,-1)*y_;C=np.array([((x_+np.roll(x_,-1))*cr).sum(),((y_+np.roll(y_,-1))*cr).sum()])/(3*cr.sum());fits=lambda x0,x1,y0,y1,g=0:inn is not None and all(all(np.cross(np.roll(inn,-1,0)-inn,np.array([x,y])-inn)>=0) for x in(x0-g,x1+g) for y in(y0-g,y1+g))
            kind=job if (i+j+first)%2==0 or nx*ny==1 else 'shaft' if rg.random()<.75 else 'plain';hole=None
            if kind=='court':
                for f in(1.,.85,.7,.55):
                    hx,hy=min(34.,(b[0]-a[0])*.30)*f,min(24.,(b[1]-a[1])*.28)*f
                    if fits(C[0]-hx,C[0]+hx,C[1]-hy,C[1]+hy,6) and min(hx,hy)>9:hole=(C[0]-hx,C[0]+hx,C[1]-hy,C[1]+hy);break
                if hole is None:kind='shaft'
            pcs=[I] if hole is None else [rect(I,a[0]-1,hole[0],a[1]-1,b[1]+1),rect(I,hole[1],b[0]+1,a[1]-1,b[1]+1),rect(I,hole[0],hole[1],a[1]-1,hole[2]),rect(I,hole[0],hole[1],hole[3],b[1]+1)]
            s.tone=.66          # the bed under the plates is dark, so the joints read
            for p in pcs:
                if p is not None:prism(s,p,-.15,DECK,'wall')
            s.tone=1.
            # plates with open joints, every second row shifted by half a plate; they reach a little over the edge
            O=inset(I,-.4);a2,b2=O.min(0),O.max(0);nu,nv=max(2,round((b2[0]-a2[0])/21)),max(2,round((b2[1]-a2[1])/15));du,dv=(b2-a2)/[nu,nv]
            for v in range(nv):
                for u in range(-(v%2),nu):
                    x0=a2[0]+du*(u+.5*(v%2));p=rect(O,max(x0,a2[0])+.35,min(x0+du,b2[0])-.35,a2[1]+dv*v+.35,a2[1]+dv*(v+1)-.35);
                    for q in([p] if hole is None else [rect(p,a2[0]-1,hole[0]+.4,a2[1]-1,b2[1]+1),rect(p,hole[1]-.4,b2[0]+1,a2[1]-1,b2[1]+1),rect(p,hole[0]+.4,hole[1]-.4,a2[1]-1,hole[2]+.4),rect(p,hole[0]+.4,hole[1]-.4,hole[3]-.4,b2[1]+1)]):
                        if q is not None and area(q)>6:
                            hp=DECK+PLATE+rg.uniform(-.14,.14);old=rg.random()>=.91;s.tone=(.70 if old else 1.)*float(np.clip(r2.normal(.97,.085),.76,1.13))
                            if r2.random()<.045 and area(q)>120:          # a broken corner
                                k=int(r2.integers(len(q)));e1=q[k-1]-q[k];e2=q[(k+1)%len(q)]-q[k];l1,l2=np.linalg.norm(e1),np.linalg.norm(e2)
                                if min(l1,l2)>8:
                                    A_=q[k]+e1/l1*r2.uniform(2.5,6.5);B_=q[k]+e2/l2*r2.uniform(2.5,6.5);M_=(A_+B_)/2+(q[k]-(A_+B_)/2)*r2.uniform(.05,.3);q=np.array([*q[:k],A_,M_,B_,*q[k+1:]])
                                    C2=q.mean(0);nn=len(q);s.put(np.r_[z3(q,DECK-.1),z3(q,hp),[[*C2,hp]]],[(j,(j+1)%nn,nn+(j+1)%nn,nn+j) for j in range(nn)]+[(nn+j,nn+(j+1)%nn,2*nn) for j in range(nn)],'wall');s.tone=1.;continue
                            prism(s,q,DECK-.1,hp,'wall');s.tone=1.
            z=DECK-.1
            if kind=='wind':
                run=0 if mouth%2 else 1;Lr=(b-a)[run];n=int(Lr//21);rows=[0.] if (b-a)[1-run]<95 else [-24.,24.];k=0          # the row stands across the wind
                for rw in rows:
                    for q in range(n):
                        t=(q-(n-1)/2)*21.;x,y=(C[0]+t,C[1]+rw) if run==0 else (C[0]+rw,C[1]+t);hx,hy=(8.4,14.6) if run==0 else (14.6,8.4)
                        if fits(x-hx,x+hx,y-hy,y+hy):scoop(s,x,y,z,mouth);k+=1;lee.append((x,y))
                cnt['scoops']=cnt.get('scoops',0)+k
            elif kind=='light':
                n=int(np.clip((b[1]-a[1]-22)//19,1,5));d=1 if (M@np.array([-.55,-.7]))[1]>0 else -1;SW=[]
                for q in range(n):
                    y=C[1]+(q-(n-1)/2)*19.;xs=np.arange(a[0],b[0],2.);ok=[x for x in xs if fits(x,x,y-6.5,y+6.5)]
                    if len(ok)*2>26:m_=(ok[0]+ok[-1])/2;hl=min((ok[-1]-ok[0])/2,37.);saw(s,m_-hl,m_+hl,y,z,d);SW.append((m_-hl,m_+hl,y));cnt['saws']=cnt.get('saws',0)+1
                if SW:front.append((max if w[1]<0 else min)(SW,key=lambda q:q[2]))
            elif kind=='water':
                for R in(27.,23.,19.,15.,12.):
                    if fits(C[0]-R*.72-2,C[0]+R*.72+2,C[1]-R*.72-2,C[1]+R*.72+2) and all(fits(C[0]+(R+4)*u,C[0]+(R+4)*u,C[1]+(R+4)*v,C[1]+(R+4)*v) for u,v in((1,0),(0,1),(-1,0),(0,-1))):basin(s,*C,z,R);wet.append((*C,R+3.));cnt['basins']=cnt.get('basins',0)+1;break
            elif kind=='court':
                x0,x1,y0,y1=hole;box(s,x0-.1,x1+.1,y0-.1,y0+3.4,-.1,1.25,'silt',.12);box(s,x0-.1,x1+.1,y1-3.4,y1+.1,-.1,1.25,'silt',.12);box(s,x0-.1,x0+3.4,y0+3.3,y1-3.3,-.1,1.25,'silt',.12);box(s,x1-3.4,x1+.1,y0+3.3,y1-3.3,-.1,1.25,'silt',.12);n=max(1,int((x1-x0-16)//17))
                for q in range(n):shaft(s,(x0+x1)/2+(q-(n-1)/2)*17.,(y0+y1)/2,-.05)
                cnt['courts']=cnt.get('courts',0)+1
            elif kind=='shaft':
                n=int(np.clip((b[0]-a[0])//38,1,3))
                for q in range(n):
                    x=C[0]+(q-(n-1)/2)*30.
                    if fits(x-6.6,x+6.6,C[1]-6.6,C[1]+6.6):shaft(s,x,C[1],z);wet.append((x,C[1],6.));cnt['shafts']=cnt.get('shafts',0)+1
    # one or two stair heads on the walk behind the wall, in the middle of a long side
    # blown sand: behind the edge wall, most on the sides the wind blows over; in the service lanes; behind every scoop and in front of the first skylight
    s_floor[0]=0.;wx=w/np.linalg.norm(w);gs=(3.55,4.5,5.7,7.2,9.);Lp=[mitre(Q,g) for g in gs];nq=len(Q);pts=[]
    for i in range(nq):
        n_=max(1,round(np.linalg.norm(Q[(i+1)%nq]-Q[i])/9.));pts+=[(i,t/n_) for t in range(n_)]
    pts.append((0,0.));en=np.roll(Q,-1,0)-Q;en=np.c_[en[:,1],-en[:,0]]/np.linalg.norm(en,axis=1)[:,None];G=[];Hh=[]
    for i,t in pts:
        a_=en[i]@wx;b_=en[i-1]@wx if t<.5 else en[(i+1)%nq]@wx;c_=a_*(.5+min(t,1-t))+b_*(.5-min(t,1-t));p0=Lp[0][i]*(1-t)+Lp[0][(i+1)%nq]*t;amp=(.25+1.35*max(-c_,0)+1.0*max(c_,0))*(.35+.95*wav(*p0,num%17));G.append([L_[i]*(1-t)+L_[(i+1)%nq]*t for L_ in Lp]);Hh.append([(v if v>.1 else -.3) for v in(amp*f for f in(1.,.74,.42,.17,0.))])
    strip(s,G,Hh)
    on=lambda p:any(all(np.cross(np.roll(I_,-1,0)-I_,p-I_)>=0) for I_ in decks)
    def lane(p,q,sd):
        L_=np.linalg.norm(q-p);n_=max(2,round(L_/5.));d_=(q-p)/L_;o_=np.array([-d_[1],d_[0]]);o_=o_ if o_@wx>0 else -o_;G=[];Hh=[]
        for i in range(n_+1):
            c_=p+d_*L_*i/n_;f=(.3+1.3*abs(o_@wx))*(.2+1.1*wav(*c_,num%13+sd))*(i not in(0,n_));G.append([c_+o_*v for v in(-4.1,-2.2,0.,2.2,4.1)]);l_,r_=[all(on(c_+o_*g_+d_*k_) for k_ in(-L_/n_,0.,L_/n_)) for g_ in(-4.25,4.25)];Hh.append([(v if v>.1 else -.3) for v in(f*.38*l_,f*.12,f*.22,f*.62*(1. if r_ else .45),f*1.15*r_)])
        strip(s,G,Hh)
    for c_ in cx[1:-1]:
        ln=rect(A,c_-.5,c_+.5,-9e3,9e3)
        if ln is not None:lane(np.array([c_,ln[:,1].min()-1.]),np.array([c_,ln[:,1].max()+1.]),1)
    for c_ in cy[1:-1]:
        ln=rect(A,-9e3,9e3,c_-.5,c_+.5)
        if ln is not None:lane(np.array([ln[:,0].min()-1.,c_]),np.array([ln[:,0].max()+1.,c_]),5)
    zt=DECK+PLATE
    for x,y in lee:
        ex=-np.array([(1,0),(0,1),(-1,0),(0,-1)][mouth],float);p=np.array([x,y])+ex*14.15;heap(s,*p,zt,ex,7.6,7.4,1.15,x*.1+num);q=np.array([x,y])-ex*13.8;heap(s,*q,zt,-ex,4.4,7.,.7,y*.1+num)
    for x0,x1,y in front:
        sg=1 if wx[1]<0 else -1;n_=max(3,round((x1-x0)/9));G=[];Hh=[]
        for i in range(n_+1):
            x=x0+(x1-x0)*i/n_;f=.62*abs(wx[1])**.5*(.55+.45*wav(x,y,num%11))*(i not in(0,n_));G.append([np.array([x,y+sg*v]) for v in(5.1,6.8,8.8,11.4)]);Hh.append([zt+(v if v>.12 else -.35) for v in(f,f*.8,f*.36,0.)])
        s_floor[0]=zt;strip(s,G,Hh);s_floor[0]=0.
    # caps on the edge wall, about every 36 m
    for i in range(nq):
        d=Q[(i+1)%nq]-Q[i];L_=np.linalg.norm(d);d/=L_;nrm=np.array([-d[1],d[0]]);k_=int((L_-14)//36)+1 if L_>22 else 0
        for q in range(k_):
            p=Q[i]+d*(L_/2+(q-(k_-1)/2)*36.)+nrm*2.32;T=S();T.tone=.94;box(T,-1.7,1.7,-1.62,1.62,1.55,2.95,'wall',.22,.1);Rm=np.array([[d[0],nrm[0]],[d[1],nrm[1]]])
            for V in T.V:V[:,:2]=V[:,:2]@Rm.T+p
            s.V+=T.V;s.W+=T.W;s.F+=[tuple(k+s.n for k in f) for f in T.F];s.m+=T.m;s.n+=T.n;s.parts+=[(V.min(0),V.max(0)) for V in T.V]
    e=np.roll(Q,-1,0)-Q;l=np.linalg.norm(e,axis=1)
    for i in np.argsort(-l)[:1 if area(Q)<26000 else 2]:
        d=e[i]/l[i];nrm=np.array([-d[1],d[0]]);p=Q[i]+e[i]*.38+nrm*6.2;T=S();head(T,0,0,-.05,0);Rm=np.array([[nrm[0],-nrm[1]],[nrm[1],nrm[0]]])
        for V in T.V:V[:,:2]=V[:,:2]@Rm.T+p
        s.V+=T.V;s.W+=T.W;s.F+=[tuple(k+s.n for k in f) for f in T.F];s.m+=T.m;s.n+=T.n;s.parts+=[(V.min(0),V.max(0)) for V in T.V]
    V=np.concatenate(s.V);T=np.concatenate(s.W);X=V[:,:2];up=[(en[i],float((Q@en[i]).max())) for i in range(nq) if en[i]@wx<-.25];d_=np.min(np.stack([h_-X@n_ for n_,h_ in up]),axis=0) if up else np.full(len(X),99.);nz=.5+.5*np.sin(X[:,0]*.043+1.7*np.sin(X[:,1]*.031+num))*np.cos(X[:,1]*.047+num*1.3);dust=np.clip(.78*np.exp(-np.maximum(d_-9,0)/26.)+.62*np.clip(nz-.42,0,1),0,1)*np.where(V[:,2]>DECK+PLATE+.6,.45,1.);st=np.zeros(len(X))
    for x,y,R in wet:dw=np.hypot(X[:,0]-x-wx[0]*R*.4,X[:,1]-y-wx[1]*R*.4);st=np.maximum(st,np.clip(1-(dw-R)/(R*1.1),0,1)*.9)
    V[:,:2]=V[:,:2]@M;return num,np.array([*c0,H]),V,s.F,s.m,np.c_[T,dust,st],cnt,(job,isl)
def worn():
    """copy of the blocks' own concrete that also reads tone, dust and stain from the mesh ("wear")"""
    m=D.materials[NAMES['wall']].copy();m.name='Block roofs | worn concrete';t=m.node_tree;N=t.nodes;L=t.links;b=next(n for n in N if n.type=='BSDF_PRINCIPLED');s=b.inputs['Base Color'];src=s.links[0].from_socket if s.links else None;new=lambda k,**v:[n:=N.new(k),[setattr(n,a,c) for a,c in v.items()]][0]
    at=new('ShaderNodeAttribute',attribute_name='wear');sp=new('ShaderNodeSeparateColor');L.new(at.outputs['Color'],sp.inputs[0]);co=new('ShaderNodeTexCoord')
    def noise(sc,det,r=.6):n=new('ShaderNodeTexNoise');n.inputs['Scale'].default_value=sc;n.inputs['Detail'].default_value=det;n.inputs['Roughness'].default_value=r;L.new(co.outputs['Object'],n.inputs['Vector']);return n.outputs[0]
    def ma(op,a,b_,c=None):
        n=new('ShaderNodeMath',operation=op)
        for i,v in enumerate((a,b_,c)):
            if v is None:continue
            if isinstance(v,(int,float)):n.inputs[i].default_value=v
            else:L.new(v,n.inputs[i])
        return n.outputs[0]
    def mix(f,a,b_,kind='MIX'):
        n=new('ShaderNodeMixRGB',blend_type=kind)
        for i,v in enumerate((f,a,b_)):
            if hasattr(v,'node'):L.new(v,n.inputs[i])
            else:n.inputs[i].default_value=v
        return n.outputs[0]
    def ramp(v,a,b_):n=new('ShaderNodeMapRange',interpolation_type='SMOOTHSTEP');L.new(v,n.inputs[0]);n.inputs[1].default_value=a;n.inputs[2].default_value=b_;return n.outputs[0]
    if src is None:c=tuple(s.default_value)
    else:c=src
    tone=ma('MULTIPLY',sp.outputs[0],ma('MULTIPLY_ADD',noise(.09,4.),.42,.80));g=new('ShaderNodeCombineColor');[L.new(tone,g.inputs[i]) for i in range(3)];c=mix(1.,c,g.outputs[0],'MULTIPLY')
    st=ma('MULTIPLY',sp.outputs[2],ramp(noise(.22,5.,.68),.36,.60));c=mix(ma('MULTIPLY',st,.62),c,(.17,.115,.08,1))
    du=ramp(ma('ADD',sp.outputs[1],ma('MULTIPLY_ADD',noise(.14,6.,.66),1.5,-1.15)),.05,.55);c=mix(ma('MULTIPLY',du,.80),c,(.56,.395,.25,1));L.new(c,s);return m
LOG=[]
def build(col,root,only=None):
    WM=worn();R=json.load(open(Path(__file__).resolve().parents[1]/'prep'/'blocks.json'));T={};nf=0;J={};out=[]
    for r in R:
        if only and int(r['n'].split('|')[1].split('•')[0]) not in only:continue
        num,o,V,F,m,wear,cnt,(job,isl)=roof(r);use=sorted(set(m));me=D.meshes.new('Block roof | %05d'%num);me.from_pydata((V/1.5).tolist(),[],F);[me.materials.append(WM if k==0 else D.materials[NAMES[KEYS[k]]]) for k in use];at=me.attributes.new('wear','FLOAT_COLOR','POINT');at.data.foreach_set('color',np.c_[wear,np.ones(len(wear))].astype('f').ravel());me.polygons.foreach_set('material_index',[use.index(k) for k in m]);me.polygons.foreach_set('use_smooth',[True]*len(F));me.update();me.set_sharp_from_angle(angle=math.radians(24));q=D.objects.new(me.name,me);col.objects.link(q);q.parent=root;q.location=o/1.5;nf+=len(F);out.append(q);J[job]=J.get(job,0)+1
        for k,v in cnt.items():T[k]=T.get(k,0)+v
        LOG.append((r['near'],r['frame'],'%05d'%num,cnt))
    print('ROOF blocks',len(out),'faces',nf,'main job',J,'pieces',T);return out
