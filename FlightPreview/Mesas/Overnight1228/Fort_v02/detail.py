# Second pass on the North Fort: blown sand, lamp bases, the cistern court, kerbs round the depot, and a service lane along the north wall. Called at the end of fort.build.
# Metres, fort frame. h = things that already stand there are kept clear by position (measured from prep\fort\height.npy).
import math,numpy as np
import ground as G,kit
LAMPS=(-500.1,-425.9,-351.6,-203.9,-129.6,-56.1,18.1,92.4,165.9,240.1,314.4,387.9,462.1)
DOMES=[(-337.5,-427.5),(-186.75,-427.5),(-337.5,-592.5),(-186.75,-592.5)]
def oct_(x0,x1,y0,y1,c):return np.array([(x0+c,y0),(x1-c,y0),(x1,y0+c),(x1,y1-c),(x1-c,y1),(x0+c,y1),(x0,y1-c),(x0,y0+c)],float)
CISTERN=oct_(-561.,-86.,-691.,-329.,21.5);DEPOT=oct_(99.,552.,-708.,-348.,18.)
def drift(s,mat,x,y,d,a,b,A,z0,rg,nu=25,nv=13,keep=None):
    """a low tongue of sand on a floor at height z0; d = its long direction, a and b half lengths, A height. keep = outline (counter-clockwise) it never crosses: what would lie outside is pushed back to the line"""
    d=np.array(d,float);d/=np.linalg.norm(d);n=np.array([-d[1],d[0]]);U=np.linspace(-1.75,1.75,nu);V=np.linspace(-1.75,1.75,nv);f=rg.uniform(0,6.28,4);P,Q=np.meshgrid(U,V,indexing='ij')
    q=Q+.32*np.sin(P*2.1+f[0])+.13*np.sin(P*5.3+f[1]);h=A*np.exp(-P*P*1.15-q*q*1.15)*(1+.13*np.sin(P*4.4+Q*3+f[2]));X=x+d[0]*P*a+n[0]*Q*b;Y=y+d[1]*P*a+n[1]*Q*b
    for u,w in zip(keep,np.roll(keep,-1,0)) if keep is not None else ():
        m=np.array([w[1]-u[1],u[0]-w[0]]);m/=np.linalg.norm(m);c=np.maximum((X-u[0])*m[0]+(Y-u[1])*m[1],0);X=X-c*m[0];Y=Y-c*m[1]
    k=np.arange(nu*nv).reshape(nu,nv);F=np.stack([k[:-1,:-1],k[1:,:-1],k[1:,1:],k[:-1,1:]],-1).reshape(-1,4);s.raw(np.stack([X,Y,z0-.06-A*.05+h],-1).reshape(-1,3),F.ravel(),np.full(len(F),4),mat,.5,0.,True)
def add(S,strip,run,F,M,log):
    rg=np.random.default_rng(28);sd=S('blown sand',11);lb=S('lamp bases',12);cp=S('cistern paving',13);ck=S('cistern and depot kerbs',14);nl=S('north lane kerbs',15);n=0;G.LOW=-.1
    # ---- lamp bases: a square of kerb stones round every lamp of the avenue
    for q in(-1,1):
        for y in LAMPS:
            if q>0 and -676<y<-634:continue
            x=q*62.
            for f in(-1,1):lb.box((x-1.95,y+f*1.55-.4,-.1),(x+1.95,y+f*1.55+.4,.86),M['pale'],c=.06);lb.box((x+f*1.55-.4,y-1.12,-.1),(x+f*1.55+.4,y+1.12,.86),M['pale'],c=.06)
    # ---- cistern court: large slabs under the domes, a pale ring round each, a kerb with one gate to the parade strip
    P=G.shrink(CISTERN,1.);G.bed(cp,P,M['joint'],.22,low=-.1);log['cistern slabs']=G.pave(cp,P,(1,0),M['paving'],.30,(12.4,9.),.14,.25,.004,lambda c:any(math.hypot(c[0]-a,c[1]-b)<62 for a,b in DOMES))
    for a,b in DOMES:kit.ring(cp,a,b,68.6,72.4,.10,.44,M['floor'],64,gap=.12,jit=.004,c=.05);kit.ring(cp,a,b,72.5,73.6,.10,.38,M['pale'],64,gap=.10,jit=.004,c=.05)
    prof=[(-.6,-.1),(-.6,.80),(.6,.80),(.6,-.1)];K=lambda P,g:run(ck,P[::-1],prof,M['pale'],(3.,4.6),True,g)
    K(CISTERN,[(-490.,-329.,9.),(-86.,-640.,8.)])     # the second gap is where a scanner mast stands;K(DEPOT,[(326.,-348.,13.4),(99.,-655.,19.8)])
    for x in(-499.6,-480.4):     # gate posts, in line with the door of the pump hall
        ck.box((x-1.3,-329.6,-.1),(x+1.3,-326.45,1.5),M['stone'],c=.10);ck.box((x-1.45,-329.75,1.51),(x+1.45,-326.35,1.85),M['pale'],c=.08)
    # ---- service lane along the north wall, so floating transports can empty the sand basins; it ends in a turning court
    one=lambda x0,x1,y0,y1,m,size,b=False:strip(x0,x1,y0,y1,M[m],size,(1,0),b,0.)
    n+=one(69.05,540.,175.,176.6,'pave_pale',(6.2,1.6))+one(69.05,540.,176.6,185.4,'paving',(9.,4.4),True)+one(69.05,515.,185.4,187.,'pave_pale',(6.2,1.6))+one(515.,540.,185.4,199.,'paving',(8.3,6.8))
    for q in(-1,1):
        for a,b in(((70.3,174.4),(540.6,174.4)),((540.6,175.05),(540.6,199.0)),((515.,199.6),(541.2,199.6)),((70.3,187.6),(513.8,187.6)),((514.4,187.05),(514.4,199.)) ):G.curb(nl,[(q*a[0],a[1]),(q*b[0],b[1])],M['pale'],w=1.2,top=.80,lens=(3.,4.6))
    log['north lane slabs']=n
    # ================= blown sand
    U=rg.uniform
    for q in(-1,1):
        # roofs: in the corners behind the parapet kerb and along the back of the galleries
        IN=G.ccw(G.shrink(F,-.35)*(q,1.));BK=G.ccw(np.array([(95.5,118.7),(504.5,118.7),(504.5,147.),(95.5,147.)])*(q,1.))
        for i,(x,y) in enumerate(F):
            if x>500 and y<0:continue
            a,b=F[i-1]-F[i],F[(i+1)%8]-F[i];a,b=a/np.linalg.norm(a),b/np.linalg.norm(b);d=a-b;m=(a+b)/np.linalg.norm(a+b)
            drift(sd,M['sand'],q*(x+m[0]*.6),y+m[1]*.6,(q*d[0],d[1]),U(10,15),U(3.4,5.2),U(.25,.30),44.588,rg,keep=IN)
        for x in np.arange(108,500,23.):
            if rg.random()<.75:drift(sd,M['sand'],q*(x+U(-7,7)),119.4,(1,0),U(7,14),U(1.8,3.6),U(.45,.95),44.588,rg,keep=BK)
        for y in(-108.,-72.,-24.,24.,72.,108.):
            if rg.random()<.6:drift(sd,M['sand'],q*91.4,y+U(-8,8),(0,1),U(6,11),U(1.6,2.8),U(.24,.30),44.588,rg,keep=IN)
        # walls: heaps in the basins below the outlets, drifts against the foot between the ribs
        for y in(-96.,-48.,0.,48.,96.):
            for x0,o in((85.,-1),(515.,1)):drift(sd,M['sand'],q*(x0+o*(42.1*9/44+3.8+.6)),y,(0,1),1.25,1.0,U(.55,.95),.58,rg,13,13)
        for x in range(156,445,48):drift(sd,M['sand'],q*x,158.4+42.1*.15+3.8+.6,(1,0),1.25,1.0,U(.55,.95),.58,rg,13,13)
        for y in(-118.,-72.,-24.,24.,72.,118.):
            if rg.random()<.8:drift(sd,M['sand'],q*75.0,y+U(-5,5),(0,1),U(6,11),U(1.6,2.8),U(.6,1.0),.38,rg)
            drift(sd,M['sand'],q*525.1,y+U(-4,4),(0,1),U(7,12),U(2.2,4.2),U(.8,1.5),.17,rg)
        for x in range(132,475,48):drift(sd,M['sand'],q*(x+U(-4,4)),166.2,(1,0),U(8,13),U(2.4,4.2),U(.8,1.5),.17,rg)
        # outer side of the kerbs: avenue, north lane, parade strip
        for y in list(np.arange(205,500,31.))+list(np.arange(-600,-335,31.)):
            if rg.random()<.75 and not(q>0 and y<-560):drift(sd,M['sand'],q*70.9,y+U(-9,9),(U(-.06,.06),1),U(7,15),U(1.8,3.8),U(.65,1.05),.17,rg)
        for x in np.arange(95,505,29.):
            if rg.random()<.7:drift(sd,M['sand'],q*(x+U(-8,8)),188.6,(1,U(-.06,.06)),U(8,16),U(2.2,4.4),U(.75,1.2),.17,rg)
    # round the outside of the cistern and depot kerbs
    for P,gates in((CISTERN,[(-490,-329),(-86,-640)]),(DEPOT,[(326,-348),(99,-655)])):
        for a,b in zip(P,np.roll(P,-1,0)):
            L=np.linalg.norm(b-a);d=(b-a)/L;o=np.array([d[1],-d[0]])
            for t in np.arange(18,L-10,34.):
                p=a+d*(t+U(-8,8))+o*1.1
                if rg.random()<.62 and all(np.hypot(*(p-g))>32 for g in gates):drift(sd,M['sand'],*p,d,U(7,15),U(1.8,3.6),U(.6,1.05),.17,rg)
    return log
