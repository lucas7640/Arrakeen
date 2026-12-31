# gold dress uniform buttons (Lucas, 2026-12-31, his marks): one on each collar corner, four down the flap, two on the outside of each cuff (cuffs.py places those). Each is a dome with a rolled rim and the house falcon on it.
import numpy as np
import sharp as U
from sharp import S,D,unit,smooth
PROF=[(.80,-.05),(.95,-.01),(1.,.10),(.99,.20),(.945,.265),(.89,.265),(.855,.225),(.83,.215)]
dome=lambda q:.215+.235*(1-np.clip(q/.83,0,1)**2)
def falcon():
    """the chest badge as flat coordinates, one unit wide"""
    if 'falcon' not in S:
        o=S['part']('09i | Atreides hawk');p=U.getP(o);c=p.mean(0);n=np.linalg.svd(p-c,full_matrices=False)[2][2];n=n*(-1 if n[1]>0 else 1);x=unit(np.array([1,0,0])-n*n[0]);z=np.cross(x,n);z*=np.sign(z[2]);d=p-c;a,b,h=d@x,d@z,d@n;w=np.ptp(a);a=(a-(a.max()+a.min())/2)/w;b=(b-(b.max()+b.min())/2)/w;S['falcon']=(a,b,(h-h.min())/w,[tuple(q.vertices) for q in o.data.polygons]);print('BUTTON falcon',len(p),'width mm',round(w*1000,1),'relief',round(np.ptp(h)/w,3))
    return S['falcon']
def dress(c,n,up,r):
    """one button: middle c on the cloth, n outward, up where the falcon's head points"""
    n=unit(n);up=unit(up-n*(up@n));ux=np.cross(up,n);k=48;a=np.linspace(0,2*np.pi,k,endpoint=False);pr=PROF+[(q,float(dome(q))) for q in(.76,.66,.54,.40,.24,.10)];v=[c+(ux*np.cos(t)+up*np.sin(t))*q*r+n*h*r for q,h in pr for t in a];m=len(pr);f=[(i*k+j,i*k+(j+1)%k,(i+1)*k+(j+1)%k,(i+1)*k+j) for i in range(m-1) for j in range(k)]+[tuple(range(k))[::-1],tuple((m-1)*k+j for j in range(k))]
    A,B,H,F=falcon();s=1.12;a_,b_=A*s,B*s-.02;h=dome(np.hypot(a_,b_))-.02+np.minimum(H*s*.8,.15);w=c+(a_[:,None]*ux+b_[:,None]*up+h[:,None]*n)*r;n0=len(v);return np.r_[np.array(v),w],f+[tuple(i+n0 for i in q) for q in F]
def seat(T,at,d,r):
    """middle and direction for a button of radius r that lies on the surface T, looked at along d"""
    d=unit(d);x=unit(np.cross(d,[0,0,1.]));y=np.cross(x,d);P=[]
    for q in(0,.6,1.):
        for t in np.linspace(0,2*np.pi,1 if q==0 else 14,endpoint=False):
            h=T.ray_cast(tuple(at-d*.05+(x*np.cos(t)+y*np.sin(t))*q*r),tuple(d),.12)
            if h[0]:P.append(np.array(h[0]))
    P=np.array(P);m=P.mean(0);n=np.linalg.svd(P-m)[2][2];n=n*(-1 if n@d>0 else 1);res=(P-m)@n;c=P[0]-n*((P[0]-m)@n);print('BUTTON seat mm',(c*1000).round(1),'points',len(P),'cloth under it uneven by mm',round(float(np.ptp(res))*1000,2));return c+n*float(np.quantile(res,.85)),n
def part(name,L,src):
    gold=D.materials['Hayt | old gold.001'];v,f=U.join(L);o=U.make(name,v,f,[gold]);o['parts']=[len(x[0]) for x in L];import cuffs;cuffs.fix(o);o.data.set_sharp_from_angle(angle=np.radians(40));U.finish(o,src);cuffs.stiff(o);return o
OFF,FIRST,BELT,COUNT=.0245,1.432,1.187,4                   # middle of a button to the outer edge of the green fold; height of the first one, just below the rounded corner so the row is straight; top of the belt; how many (Lucas, 2026-12-31: one distance for all of them, even spacing)
def row(T):
    """middles for the buttons down the flap: all exactly OFF from the edge of the fold, equal steps that end at the belt"""
    E=U.getP(S['part']('Hayt | folded front, green edge')).reshape(-1,11,3)[:,3]
    on=lambda x,z:np.array(T.ray_cast((x,-.5,z),(0,1,0),1.)[0]);gap=lambda p,A:np.linalg.norm(A-p,axis=1).min()
    def at(z):
        e=float(np.interp(z,E[::-1,2],E[::-1,0]));a,b=e+.010,e+.050
        for _ in range(26):x=(a+b)/2;a,b=(x,b) if gap(on(x,z),E)<OFF else (a,x)
        return on((a+b)/2,z)
    g=np.arange(FIRST,BELT-.0005,-.0005);P=np.array([at(z) for z in g])
    def walk(s):
        L=[0]
        while len(L)<COUNT:
            d=np.linalg.norm(P[L[-1]:]-P[L[-1]],axis=1);j=int(np.argmax(d>=s))
            if d[j]<s:return L,-1.
            L.append(L[-1]+j)
        return L,float(np.linalg.norm(P[-1]-P[L[-1]])-s)
    a,b=.03,.12
    for _ in range(30):s=(a+b)/2;a,b=(s,b) if walk(s)[1]>0 else (a,s)
    L,_=walk(a);print('BUTTON row: step mm',round(a*1000,1),'x,z',P[L][:,[0,2]].round(4).tolist());return P[L]
def buttons():
    c=S['part']('Hayt | original collar');T=U.tree(U.getP(c),c);L=[];up=np.array([0,0,1.])
    for sg in(1,-1):
        t=S['tip'][sg];r=.0054;m,n=seat(T,np.array([t[0]+.0092*sg,t[1],t[2]+.0165]),np.array([-.25*sg,1,0]),r);L.append(dress(m,n,up,r))
    part('Hayt | original collar, buttons',L,c)
    y=S['part']('Hayt | folded front');T=U.tree(U.getP(y),y);L=[];r=.0076
    for q in row(T):m,n=seat(T,np.array([q[0],-.20,q[2]]),np.array([0,1.,0]),r);L.append(dress(m,n,up,r))
    part('Hayt | folded front, buttons',L,y)