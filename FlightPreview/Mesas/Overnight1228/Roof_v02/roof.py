# Temple beside the palace: long hall roof with air shells, green temple roof round the big dome, side wings and the sand court. Metres, own frame: x = 0 on the dome's axis, y towards the city, z up. Everything mirrors about x = 0.
# Heights that already exist: open court 0.2, hall roof 51.8 (|x| < 554.24, y -19.8 to 100), temple roof 55.4 (|x| < 329.55, y -625.9 to -84.8), wing roofs 38.0 (|x| 539.3 to 599.2, y -1098.3 to 100). Dome, towers, stairs and walls stay as they are.
# Used by look.py: roof.build(collection, root, mats) -> objects, log. Helpers come from Ground_v02\ground.py, Ground_v02\moulding.py and RoyalPads\kit.py (all only read).
import sys,math
sys.dont_write_bytecode=True
from pathlib import Path
H=Path(__file__).parent;sys.path[:0]=[str(H),str(H.parent/'Ground_v02'),str(H.parents[1]/'RoyalPads')]
import numpy as np
import ground as G,kit,detail
from kit import Stone
from moulding import run
clip,area,ccw,shrink,pave,lane=G.clip,G.area,G.ccw,G.shrink,G.pave,G.lane
R=lambda x0,x1,y0,y1:np.array([(x0,y0),(x1,y0),(x1,y1),(x0,y1)],float)
HX,HY0,HY1,HZ=554.24,-19.8,100.,51.8;BAY=153.7;MY=40.1
TX,TY0,TY1,TZ=329.55,-625.9,-84.8,55.4;DY,DR=-313.45,191.8;TOW=[(q*275.,y) for q in(-1,1) for y in(-127.7,-535.)]
TYS=-590.            # another building stands on the temple roof south of this line
WI,WO,WY0,WY1,WZ=539.3,599.2,-1098.3,100.,38.;WT=569.35;WTY=[53.85-65.27*k for k in range(18)]

def shell(s,x,y,z,W,D_,h,M):
    """a low stone shell like a dune: closed and smooth towards the evening sun, open to the shaded side (-y). y = plane of the opening"""
    X=lambda a,b:-math.cos(a)*W/2*math.cos(b)**.9;Zf=lambda a,b:math.sin(a)**.78*h*math.cos(b)**.95;P=lambda a,b,k=0.:np.array([x+X(a,b)*(1-k/(W/2)),y+D_*math.sin(b)*(1-k/D_),z+Zf(a,b)*(1-k/h)])
    na,nb=9,4;A=np.linspace(0,math.pi,na+1);B=np.linspace(0,math.radians(89.6),nb+1);nu,nv=36,14;V=[P(a,b,.55) for b in np.linspace(0,math.pi/2,nv) for a in np.linspace(0,math.pi,nu)]
    Q=np.arange(nu*nv).reshape(nv,nu);F=np.stack([Q[:-1,:-1],Q[:-1,1:],Q[1:,1:],Q[1:,:-1]],-1).reshape(-1,4);s.raw(np.array(V),F[:,::-1].ravel(),np.full(len(F),4),M['joint'],.5,0.,True)
    for j in range(nb):
        for i in range(na):
            ga=.22/(W/2*max(.25,math.cos((B[j]+B[j+1])/2)));gb=.22/D_;a=np.linspace(A[i]+ga*(i>0),A[i+1]-ga*(i<na-1),5);b=np.linspace(B[j]+gb*(j>0),B[j+1]-gb,4);T=[P(p,q) for q in b for p in a];S=[P(p,q,.75) for q in b for p in a];K=np.arange(20).reshape(4,5)
            f=[(K[r,c],K[r+1,c],K[r+1,c+1],K[r,c+1]) for r in range(3) for c in range(4)];tone=s.rg.random();rim=[*K[0],*K[1:,4],*K[3,:4][::-1],*K[1:3,0][::-1]];s.faces(np.array(T),f,M['pale'],tone,0.,True);s.faces(np.array(T+S),[(rim[t],rim[(t+1)%len(rim)],rim[(t+1)%len(rim)]+20,rim[t]+20) for t in range(len(rim))],M['pale'],tone,1.)
    w=np.linspace(0,math.pi/2,400);e_=np.r_[[(-(W/2+1.1)*math.cos(b)**.9,(D_+1.1)*math.sin(b)) for b in w],[((W/2+1.1)*math.cos(b)**.9,(D_+1.1)*math.sin(b)) for b in w[::-1][1:]]];L=np.r_[0,np.cumsum(np.linalg.norm(np.diff(e_,axis=0),axis=1))];k=20;c=np.linspace(1.6,L[-1]-1.6,k+1);at=lambda q:np.c_[np.interp(q,L,e_[:,0]),np.interp(q,L,e_[:,1])];d=at(c[1:])-at(c[:-1]);l=np.linalg.norm(d,axis=1);p=(at(c[1:])+at(c[:-1]))/2;s.blocks(np.c_[x+p[:,0],y+p[:,1],np.full(k,z+.45)],np.c_[l/2-.05,np.full(k,1.25),np.full(k,.75)],M['stone'],X=np.c_[d/l[:,None],np.zeros(k)],c=.10,chip=.05)
    # arch of wedge stones round the opening, bronze fins and a dark room behind them
    t=np.linspace(0,math.pi,241);C=np.array([(X(a,0),Zf(a,0)) for a in t]);L=np.r_[0,np.cumsum(np.linalg.norm(np.diff(C,axis=0),axis=1))];n=23;e=np.linspace(0,L[-1],n+1);m=(e[1:]+e[:-1])/2;at=lambda q:np.c_[np.interp(q,L,C[:,0]),np.interp(q,L,C[:,1])];c=at(m);d=at(e[1:])-at(e[:-1]);l=np.linalg.norm(d,axis=1);d/=l[:,None];o=np.c_[-d[:,1],d[:,0]];o*=np.sign((o*c).sum(1)+.01)[:,None]
    s.blocks(np.c_[x+c[:,0]+o[:,0]*.3,np.full(n,y-.55),z+c[:,1]+o[:,1]*.3],np.c_[l/2-.06,np.full(n,1.7),np.full(n,1.35)],M['stone'],X=np.c_[d[:,0],np.zeros(n),d[:,1]],Z=np.c_[o[:,0],np.zeros(n),o[:,1]],c=.12,chip=.04)
    a=np.linspace(0.02,math.pi-.02,25);poly=[(X(p,0)*.985,Zf(p,0)*.96) for p in a];s.prism(poly,(x,y+4.4,z),(1,0,0),(0,0,1),.5,M['lit'],c=.02)
    for f in np.arange(-W/2+3.6,W/2-3.,3.05):
        top=np.interp(f,C[:,0],C[:,1])-.75
        if top>1.4:s.box((x+f-.26,y+.9,z-.2),(x+f+.26,y+3.6,z+top),M['bronze'],c=.05,chip=0)
    s.course((x-W/2+2.4,y,0),(x+W/2-2.4,y,0),(0,-1,0),[(-3.9,z-.3),(-3.9,z+1.0),(1.15,z+1.0),(1.15,z-.3)],M['stone'],lens=(6,9),gap=.08,c=.10)

def rings(s,x,y,z,steps,M,seg,skip=None):
    for r0,r1,h,m in steps:kit.ring(s,x,y,r0,r1,z-.4,z+h,M[m],max(12,round(2*math.pi*r1/seg)),gap=.16,jit=0,c=.09,skip=skip)
def rake(s,x0,x1,y0,y1,z,isl,M,lam=10.,A=1.0,along=0,da=1.2,dl=3.2):
    """raked sand whose lines flow round the stone islands like water round a pile. isl = (x, y, r)"""
    nx,ny=(max(2,round((x1-x0)/(dl if along==0 else da)))+1,max(2,round((y1-y0)/(da if along==0 else dl)))+1);x=np.linspace(x0,x1,nx);y=np.linspace(y0,y1,ny);X_,Y_=np.meshgrid(x,y);psi=(Y_-(y0+y1)/2) if along==0 else (X_-(x0+x1)/2);v0=psi.copy();E=np.zeros_like(psi)
    for a,b,r in isl:
        dx,dy=X_-a,Y_-b;q=np.maximum(dx*dx+dy*dy,(r*.9)**2);psi=psi-(r*1.25)**2*(dy if along==0 else dx)/q
    rim=np.minimum.reduce([X_-x0,x1-X_,Y_-y0,y1-Y_]);w=np.clip(rim/3.,0,1);t=(psi/lam)%1;h=np.where(t<.62,t/.62,(1-t)/.38);h=h*h*(3-2*h);Z_=z+(h-.30)*A*w;q=np.arange(nx*ny).reshape(ny,nx);F=np.stack([q[:-1,:-1],q[:-1,1:],q[1:,1:],q[1:,:-1]],-1).reshape(-1,4);s.raw(np.c_[X_.ravel(),Y_.ravel(),Z_.ravel()],F.ravel(),np.full(len(F),4),M.get('raked',M['sand']),(h*w+.5*(1-w)).ravel(),0.,True)          # tone: dark in the furrows, pale on the ridges

def build(col,root,M):
    M.setdefault('lit',M['dark']);M.setdefault('lamp',M['pale']);M.setdefault('slot',M['pale'])
    done=[];S=lambda n,seed:done.append(Stone('Temple roof | '+n,col,seed)) or done[-1];log={}
    hp=S('hall paving',1);he=S('hall edge and steps',2);sh=S('hall air shells',3);hw=S('hall wall piers',4);hj=S('joints',5);tp=S('temple paving',6);te=S('temple edge and rings',7);wp=S('wing paving',8);we=S('wing edge and rings',9);cp=S('court paving',10);ck=S('court kerbs and stairs',11);cs=S('court raked sand',12)
    CW=lambda P:[tuple(p) for p in (P if area(np.array(P,float))<0 else P[::-1])]
    # ================= hall roof: a stepped edge, a walk, seven stepped platforms
    E=CW([(-HX,HY0),(HX,HY0),(HX,HY1),(-HX,HY1)]);z=HZ
    run(he,E,[(-.8,46.2),(.2,46.2),(1.25,47.9),(1.25,51.0),(-.8,51.0)],M['stone'],(8.,12.),True,gap=.10,c=.12);run(he,E,[(.85,51.04),(.85,54.0),(-2.9,54.0),(-2.9,51.5)],M['stone'],(7.,10.),True,gap=.10,c=.12);run(he,E,[(1.25,54.02),(1.25,54.75),(-3.25,54.75),(-3.25,54.02)],M['pale'],(9.,13.),True,gap=.10,c=.10);run(he,E,[(-2.95,51.5),(-2.95,52.95),(-5.5,52.95),(-5.5,51.5)],M['pale'],(7.,10.),True,gap=.10,c=.10)
    G.LOW=HZ-.4;top=HZ+.25;n=0;I=R(-HX+7.1,HX-7.1,HY0+7.1,HY1-7.1);detail.channel(hj,he,[(-HX,HY0),(HX,HY0),(HX,HY1),(-HX,HY1)],HZ,M,BAY/6);G.bed(hj,I,M['joint'],HZ+.06);PX,PY=57.,36.;OX,OY=PX+6.,PY+6.
    n+=lane(hp,R(I[0][0],I[1][0],I[0][1],MY-OY),(1,0),M['floor'],M['pale'],top,BAY/6,BAY/12,(11.,6.1),2.2)+lane(hp,R(I[0][0],I[1][0],MY+OY,I[2][1]),(1,0),M['floor'],M['pale'],top,BAY/6,BAY/12,(11.,6.1),2.2)
    for k in range(-4,4):
        a,b=max(I[0][0],BAY*k+OX),min(I[1][0],BAY*(k+1)-OX);c=(a+b)/2;mid=abs(k+.5)<3.6 and b-a>20 and -3<=k<=2
        for x0,x1,y0,y1 in((a,a+2.4,MY-OY,MY+OY),(b-2.4,b,MY-OY,MY+OY)):n+=pave(hp,R(x0,x1,y0,y1),(0,1),M['pale'],top,(8.,2.4),.12,.3,.004)
        n+=pave(hp,R(a+2.4,b-2.4,MY-OY,MY+OY),(0,1),M['paving'],top,(10.,5.7),.14,.3,.006,(lambda p,c=c:math.hypot(p[0]-c,p[1]-MY)<5.) if mid else None)
        if mid:rings(he,c,MY,HZ+.25,[(8.,9.9,1.15,'pale'),(9.95,11.6,.5,'stone')],M,4.6);cs.lathe((c,MY,HZ+.2),[(-.3,8.05),(.62,8.05),(.72,6.),(.95,3.),(1.05,.4)],M['sand'],n=32,tone=.5)
    for k in range(-3,4):
        x=BAY*k;Q=lambda e:CW([(x-PX-e,MY-PY-e),(x+PX+e,MY-PY-e),(x+PX+e,MY+PY+e),(x-PX-e,MY+PY+e)])
        run(he,Q(6),[(0,HZ-.3),(0,HZ+1.55),(-3.1,HZ+1.55),(-3.1,HZ-.3)],M['stone'],(7.,10.),True,gap=.10,c=.12);run(he,Q(3),[(0,HZ-.3),(0,HZ+3.0),(-3.1,HZ+3.0),(-3.1,HZ-.3)],M['pale'],(7.,10.),True,gap=.10,c=.12)
        J=R(x-PX+.15,x+PX-.15,MY-PY+.15,MY+PY-.15);G.bed(hj,J,M['joint'],HZ+2.80,low=HZ-.3);f=HZ+3.0
        if k:
            yo=MY-15.;n+=pave(hp,clip(J,R(x-99,x+99,-99,yo-2.3)),(1,0),M['floor'],f,(9.,5.4),.14,.3,.006)+pave(hp,clip(J,R(x-99,x+99,yo-2.3,199)),(1,0),M['floor'],f,(9.,5.4),.14,.3,.006,lambda p,x=x,yo=yo:((p[0]-x)/41)**2+((p[1]-yo)/40)**2<.80);shell(sh,x,yo,f-.05,86.,42.,11.5,M)
        else:
            detail.stairs(he,x,MY,f,M)
            # on the dome's axis: a round gathering place with rising seats, open to four sides
            n+=pave(hp,J,(1,0),M['floor'],f,(9.,5.4),.14,.3,.006,lambda p,x=x:math.hypot(p[0]-x,p[1]-MY)<9);op=lambda px,py,x=x:np.minimum(abs(px-x),abs(py-MY))<4.2
            rings(he,x,MY,f,[(21.,24.4,.9,'pale'),(24.5,27.9,1.8,'stone'),(28.,31.4,2.7,'pale')],M,5.4,op);rings(he,x,MY,f,[(11.2,13.4,1.0,'pale')],M,4.6);cs.lathe((x,MY,f),[(-.3,11.3),(.45,11.3),(.6,8.),(.95,4.),(1.1,.4)],M['sand'],n=36,tone=.5)
    log['hall slabs']=n
    # piers on the two long walls, a band between them
    pier=[BAY/6*i for i in range(-20,21)];K=[]
    for q,y,z0,b0 in((1,HY1,9.,2.7),(-1,HY0,.1,3.1)):
        o=lambda z:1.05+(46.2-z)/37*(b0-1.05);lv=[z0,.5*(z0+30),29.,37.6,46.17]
        for x in pier:
            for a,b in zip(lv,lv[1:]):hw.course((x-2.7,y,0),(x+2.7,y,0),(0,q,0),[(-.6,a+.04),(o(a),a+.04),(o(b),b-.04),(-.6,b-.04)],M['pale'],lens=(5.3,6),gap=0,c=.14,jit=.02)
        for a,b in zip([-HX+1.]+[x+2.75 for x in pier],[x-2.75 for x in pier]+[HX-1.]):
            hw.course((a,y,0),(b,y,0),(0,q,0),[(-.5,28.4),(.55,28.4),(.8,29.),(.8,30.4),(-.5,30.4)],M['stone'],lens=(9,12),gap=.1,c=.10)
            for w0,w1 in((z0+.1,28.38),(30.42,46.15)):hw.ashlar((0,y+q*.34,0),(1,0,0),(0,0,1),(0,q,0),(a+.05,b-.05),(w0,w1),M['floor'],course=(5.4,4.6,6.2),lens=(7.,12.),depth=.7,gap=.12,c=.10,jit=.03)
    def piers(s,p,d,o,ts,z0,z1,b0,w):
        """tapered piers on an existing wall; p = a point on it, d along it, o outwards, ts = places along d"""
        p,d,o=(np.array(v,float) for v in(p,d,o));f=lambda z:.95+(z1-z)/(z1-z0)*(b0-.95);lv=np.linspace(z0,z1,max(3,round((z1-z0)/9))+1)
        for t in ts:
            for a,b in zip(lv,lv[1:]):s.course((*(p+d*(t-w/2)),0),(*(p+d*(t+w/2)),0),(*o,0),[(-.6,a+.04),(f(a),a+.04),(f(b),b-.04),(-.6,b-.04)],M['pale'],lens=(w,w+1),gap=0,c=.13,jit=.02)
    for q in(-1,1):
        piers(hw,(0,TY1),(1,0),(0,1),[q*BAY/6*(i+.5) for i in range(1,13)],.1,49.55,2.0,5.);piers(hw,(q*TX,0),(0,1),(q,0),[-98.-BAY/6*i for i in range(18)],.1,49.55,2.0,5.)
        piers(hw,(q*WI,0),(0,1),(-q,0),[y+32.635 for y in WTY if -545<y+32.6<-30],.1,33.35,1.9,5.);piers(hw,(q*WO,0),(0,1),(q,0),[y+e for y in WTY for e in(0,32.635) if WY0+4<y+e<WY1-4],9.,33.35,2.0,5.)
    # ================= temple roof
    G.LOW=TZ-.4;top=TZ+.25;n=0;T=[(-TX,TYS),(-TX,TY1),(TX,TY1),(TX,TYS)]
    for prof,m,l in(([(-.8,49.6),(.2,49.6),(1.35,51.4),(1.35,54.6),(-.8,54.6)],'stone',(8.,12.)),([(.95,54.64),(.95,57.8),(-2.9,57.8),(-2.9,55.1)],'stone',(7.,10.)),([(1.35,57.82),(1.35,58.6),(-3.25,58.6),(-3.25,57.82)],'pale',(9.,13.)),([(-2.95,55.1),(-2.95,56.6),(-5.5,56.6),(-5.5,55.1)],'pale',(7.,10.))):run(te,T,prof,M[m],l,False,gap=.10,c=.12)
    rings(te,0,DY,TZ,[(186.7,192.2,3.2,'pale'),(192.3,197.2,2.15,'stone'),(197.3,202.2,1.1,'pale')],M,9.5)
    for a,b in TOW:rings(te,a,b,TZ,[(23.7,28.4,2.2,'pale'),(28.5,33.,1.1,'stone')],M,7.5)
    Z3=[R(-TX+7.1,TX-7.1,-551.,TY1-7.1),R(-TX+7.1,-193.,TYS,-551.),R(193.,TX-7.1,TYS,-551.)];detail.channel(hj,te,[(TX,TYS),(TX,TY1),(-TX,TY1),(-TX,TYS)],TZ,M,BAY/6,False)
    for P in Z3:G.bed(hj,P,M['joint'],TZ+.06)
    near=lambda p:any(math.hypot(p[0]-a,p[1]-b)<27 for a,b in TOW)
    for i in range(18):
        a0,a1=math.radians(20*i),math.radians(20*(i+1));u=np.array([math.cos(a0),math.sin(a0)]);v=np.array([-u[1],u[0]]);O=np.array([0,DY])
        for P in Z3:
            B=clip(ccw(np.array([O+u*202.4-v*1.25,O+u*470-v*1.25,O+u*470+v*1.25,O+u*202.4+v*1.25])),P)
            if len(B)>2 and area(B)>3:n+=pave(tp,B,u,M['green'],top+.01,(8.,2.5),.12,.3,.004,near)
        r=202.4;w=0
        while r<470:
            r1=r+9.2;g=1.32/((r+r1)/2);A0,A1=a0+g,a1-g;m=max(2,round((A1-A0)*(r+4.6)/12.5));t=np.linspace(A0,A1,m+1) if w%2 else np.r_[A0,np.linspace(A0,A1,m+1)[:-1]+(A1-A0)/m/2,A1];w+=1
            for p,q in zip(t,t[1:]):
                W4=ccw(np.array([(r*math.cos(p),DY+r*math.sin(p)),(r1*math.cos(p),DY+r1*math.sin(p)),(r1*math.cos(q),DY+r1*math.sin(q)),(r*math.cos(q),DY+r*math.sin(q))]))
                if abs(W4[:,0]).min()>TX or W4[:,1].min()>TY1 or W4[:,1].max()<TY0:continue
                for P in Z3:
                    c=clip(W4,P)
                    if len(c)<3 or area(c)<1.5 or near(c.mean(0)):continue
                    e=np.linalg.norm(np.roll(c,-1,0)-c,axis=1);c=c[e>.2];c=shrink(c,.08) if len(c)>2 else None;k_=None if c is None else shrink(c,.08)
                    if k_ is None or len(k_)!=len(c):continue
                    l=len(c);z=top+tp.rg.uniform(-.006,.006);tp.faces(np.r_[np.c_[c,np.full(l,top-.3)],np.c_[c,np.full(l,z-.07)],np.c_[k_,np.full(l,z)]],[tuple(range(2*l,3*l))]+[(j*l+i_,j*l+(i_+1)%l,(j+1)*l+(i_+1)%l,(j+1)*l+i_) for j in range(2) for i_ in range(l)],M['paving'] if w%4 else M['floor'],tp.rg.random(),[0.]*(l+1)+[1.]*l);n+=1
            r=r1
    log['temple slabs']=n
    # ================= wings with the small towers
    G.LOW=WZ-.4;top=WZ+.25;n=0
    for q in(-1,1):
        m=lambda P:[(q*x,y) for x,y in P][::1 if q>0 else -1]
        outer=m([(HX+.1,WY1),(WO,WY1),(WO,WY0),(WI,WY0),(WI,HY0-.1)])
        for prof,mt,l in(([(-.6,33.4),(.2,33.4),(1.0,34.8),(1.0,37.3),(-.6,37.3)],'stone',(8.,12.)),([(.7,37.34),(.7,39.7),(-2.1,39.7),(-2.1,37.7)],'stone',(7.,10.)),([(1.0,39.72),(1.0,40.35),(-2.4,40.35),(-2.4,39.72)],'pale',(9.,13.))):run(we,outer,prof,M[mt],l,False,gap=.10,c=.10)
        for P in(R(WI+2.2,WO-2.2,WY0+2.2,HY0-.1),R(HX+.1,WO-2.2,HY0-.1,WY1-2.2)):
            P=ccw(P*(q,1.));G.bed(hj,P,M['joint'],WZ+.06);n+=lane(wp,P,(0,1),M['paving'],M['pale'],top,65.27,(53.85+32.635)%65.27,(9.6,6.9),2.4)
        for y in WTY:rings(we,q*WT,y,WZ+.2,[(12.45,14.85,1.0,'pale')] if y>HY0-16 else [(12.45,15.9,1.7,'pale'),(16.,19.2,.8,'stone')],M,5.2)
    log['wing slabs']=n
    # ================= the court: stone walks, stepped kerbs, raked sand round low stone islands, side walls for the stairs
    G.LOW=-.1;top=.55;n=0
    for q in(-1,1):
        m=lambda P:ccw(np.asarray(P,float)*(q,1.))
        for P,u,mt,sz in((R(48,526.2,-35,-23.3),(1,0),'floor',(9.,5.8)),(R(48,526.2,-82.3,-72),(1,0),'floor',(9.,5.1)),(R(331.9,343,-548,-82.3),(0,1),'floor',(9.,5.5)),(R(526.2,537.2,-548,-23.3),(0,1),'floor',(9.,5.5)),(R(331.9,537.2,-559,-548),(1,0),'floor',(9.,5.5)),(R(10.2,48,-82.3,-41.2),(0,1),'pale',(7.,5.4)),(R(0,48,-41.2,-23.3),(1,0),'pale',(7.,4.5))):
            G.bed(cp,m(np.array([P[0]+(-min(1.5,P[0][0]),-1.5),P[1]+(1.5,-1.5),P[2]+(1.5,1.5),P[3]+(-min(1.5,P[3][0]),1.5)])),M['joint'],.30);n+=lane(cp,m(P),u,M[mt],M['paving'],top,BAY/6,BAY/12,sz,2.2) if mt=='floor' else pave(cp,m(P),u,M[mt],top,sz,.12,.3,.004)
        for a,b,c,d,isl,al in((48,526.2,-72,-35,[(q*BAY*k,-53.5,6.2) for k in(1,2,3)],0),(343,526.2,-548,-82.3,[(q*434.6,y,15.) for y in(-160.,-315.,-470.)],1)):
            for w,h,e in((1.7,1.75,.85),(1.7,1.25,2.6)):
                Q=[(q*x,y) for x,y in((a+e,c+e),(b-e,c+e),(b-e,d-e),(a+e,d-e),(a+e,c+e))]
                for p0,p1 in zip(Q,Q[1:]):
                    p0,p1=np.array(p0),np.array(p1);t=(p1-p0)/np.linalg.norm(p1-p0);hx=abs(t[0])>.5;G.curb(ck,[p0-t*(w/2 if hx else -w/2),p1+t*(w/2 if hx else -w/2)],M['pale'] if h>1 else M['stone'],w=w,top=h,lens=(6.,9.))
            x0,x1=sorted((q*(a+3.4),q*(b-3.4)));rake(cs,x0,x1,c+3.4,d-3.4,.74,isl,M,along=al)
            for x,y,r in isl:      # a stone drum with a light slot under its lip: the light grazes the raked sand
                k=48 if r>9 else 32;ck.lathe((x,y,0),[(-.1,r-.6),(1.62,r-.6)],M['stone'],n=k,smooth=False);ck.lathe((x,y,0),[(1.18,r-.57),(1.58,r-.57)],M['slot'],n=k,smooth=False);ck.lathe((x,y,0),[(1.6,r),(1.95,r),(2.35,r-.4),(2.4,r*.62),(1.95,r*.56),(1.9,.3)],M['stone'],n=k,smooth=False)
        ck.prism([(-84.75,-.1),(-84.75,21.2),(-80.5,21.2),(-44.6,3.6),(-41.4,3.6),(-41.4,-.1)],(q*8.65,0,0),(0,1,0),(0,0,1),2.86,M['pale'],c=.12)
        foot=[(-.5,-.1),(2.1,-.1),(2.1,1.9),(1.7,2.3),(-.5,2.3)]
        F=[((10.2,TY1),(TX+2.1,TY1),(0,1)),((TX,TY1),(TX,-559.),(1,0)),((WI,-559.),(WI,-23.3),(-1,0))]
        for p0,p1,o in F:ck.course((q*p0[0],p0[1],0),(q*p1[0],p1[1],0),(q*o[0],o[1],0),foot,M['stone'],lens=(8,11),gap=.1,c=.12)
    ck.course((-WI,HY0,0),(WI,HY0,0),(0,-1,0),[(-.5,-.1),(3.4,-.1),(3.4,1.9),(3.1,2.3),(-.5,2.3)],M['stone'],lens=(8,11),gap=.1,c=.12)
    log['court slabs']=n
    detail.add(S,shell,sys.modules[__name__] if __name__ in sys.modules else None,globals(),M,log)
    return [o for o in (s.done(root) for s in done) if o],log
