# Second pass on the temple roof: sand channels with bronze grates, doors in the towers, stair houses, shielded lamps, blown sand. Called from roof.py. Metres, own frame (x = 0 on the dome's axis).
import math,numpy as np
from pathlib import Path
import importlib.util as U_
import ground as G
sp=U_.spec_from_file_location('fort_detail',Path(__file__).parent.parent/'Fort_v02'/'detail.py');FD=U_.module_from_spec(sp);sp.loader.exec_module(FD);drift=FD.drift

def channel(j,s,P,z,M,step,closed=True):
    """a shallow channel behind the parapet kerb (5.4 to 7.1 m from the edge), with a bronze grate where the wall piers stand. P = outline, counter-clockwise"""
    P=np.asarray(P,float);n=len(P);m=n if closed else n-1;D=[(P[(i+1)%n]-P[i])/np.linalg.norm(P[(i+1)%n]-P[i]) for i in range(m)]
    for i in range(m):
        a,b,d=P[i],P[(i+1)%n],D[i];o=np.array([-d[1],d[0]]);L=np.linalg.norm(b-a);e0=1. if closed or i else 0.;e1=1. if closed or i<m-1 else 0.
        G.bed(j,np.array([a+o*5.4+d*5.4*e0,b+o*5.4-d*5.4*e1,b+o*7.1-d*7.1*e1,a+o*7.1+d*7.1*e0]),M['dark'],z+.07,low=z-.4)
        c=(a+b)/2 if abs(d[0])>.5 else np.array([a[0],-98.]);t0=(c-a)@d
        for t in np.arange(t0-math.floor((t0-12)/step)*step,L-12,step):
            p=a+d*t+o*6.27;q=abs(d)*1.75+abs(o)*.68;s.box((*(p-q),z-.3),(*(p+q),z+.29),M['bronze'],c=.05,chip=0)

def door(s,cx,cy,r,ang,z,w,h,M):
    """a door in a round tower: two jambs, a lintel, a bronze leaf set back, all rooted in the tower"""
    u=np.array([math.cos(ang),math.sin(ang)]);v=np.array([-u[1],u[0]]);C=lambda a,b,zz:(cx+u[0]*a+v[0]*b,cy+u[1]*a+v[1]*b,zz);k=w*.2
    for f in(-1,1):s.blocks([C(r+.1,f*(w/2+k/2),z+h/2)],[(1.0,k/2,h/2)],M['pale'],X=(*u,0),c=.08)
    s.blocks([C(r+.18,0,z+h+k*.45)],[(1.12,w/2+k*1.25,k*.45)],M['pale'],X=(*u,0),c=.10);s.blocks([C(r-.25,0,z+h/2)],[(.7,w/2-.02,h/2-.02)],M['bronze'],X=(*u,0),c=.04,chip=0)

def stairs(s,x,y,z,M):
    """two low stair houses for the gathering place; their doors face the seats"""
    for q in(-1,1):
        X=x+q*46.5;P=lambda a,b:tuple(sorted((X-q*a,X-q*b)))
        s.course((X,y-6.2,0),(X,y+6.2,0),(-q,0,0),[(-5.6,z-.3),(-5.6,z+1.3),(3.3,z+4.7),(4.4,z+4.7),(4.4,z-.3)],M['stone'],lens=(3.,4.2),gap=.08,c=.12)
        for f in(-1,1):s.course((X,y+f*6.75-.5,0),(X,y+f*6.75+.5,0),(-q,0,0),[(-6.1,z-.3),(-6.1,z+1.75),(3.2,z+5.3),(4.9,z+5.3),(4.9,z-.3)],M['pale'],lens=(1,1.2),gap=0,c=.10)
        a,b=P(4.2,4.75)
        for f in(-1,1):s.box((a,y+f*2.3-.45,z-.2),(b,y+f*2.3+.45,z+3.7),M['pale'],c=.06)
        s.box((a,y-2.75,z+3.72),(b,y+2.75,z+4.4),M['pale'],c=.06);a,b=P(4.2,4.52);s.box((a,y-1.83,z-.2),(b,y+1.83,z+3.7),M['bronze'],c=.04,chip=0)

def lamp(s,x,y,z,M,h=4.6):
    """a stone post with a wide cap; the light sits under the cap and shines down only, so it never blinds a pilot"""
    s.box((x-.62,y-.62,z-.3),(x+.62,y+.62,z+.55),M['pale'],c=.07);s.box((x-.26,y-.26,z+.5),(x+.26,y+.26,z+h),M['stone'],c=.05,chip=0);s.box((x-.95,y-.95,z+h-.18),(x+.95,y+.95,z+h-.07),M['lamp'],c=.01,chip=0)
    s.box((x-1.35,y-1.35,z+h-.08),(x+1.35,y+1.35,z+h+.16),M['bronze'],c=.06,chip=0);s.box((x-.8,y-.8,z+h+.15),(x+.8,y+.8,z+h+.42),M['bronze'],c=.12,chip=0)

def add(S,shell,_,g,M,log):
    HX,HY0,HY1,HZ,BAY,MY,TX,TY1,TZ,TYS,DY,TOW,WI,WO,WT,WTY,WZ=(g[k] for k in('HX','HY0','HY1','HZ','BAY','MY','TX','TY1','TZ','TYS','DY','TOW','WI','WO','WT','WTY','WZ'));R=g['R'];rg=np.random.default_rng(41);U=rg.uniform;dr=S('tower doors',13);lp=S('lamps',14);sd=S('blown sand',15);n=0
    for q in(-1,1):
        for y in WTY:door(dr,q*WT,y,12.45,0. if q>0 else math.pi,WZ+(1.2 if y>HY0-16 else 1.9),3.3,5.,M)
    for a,b in TOW:door(dr,a,b,23.9,math.atan2(DY-b,-a),TZ+2.2,5.,8.,M)
    # ---- lamps: along the court's sand, by the stairs, on the hall roof
    st=BAY/6;P=[]
    for q in(-1,1):
        P+=[(q*x,y,.5) for y,e in((-37.6,0),(-69.4,st)) for x in np.arange(BAY/3+st/2+e,520,2*st)]+[(q*x,y,.5) for x,e in((345.6,0),(523.6,st)) for y in np.arange(-98.-st/2-e,-540,-2*st)]+[(q*13.6,-43.,.5),(q*13.6,-64.,.5),(q*43.,-27.,.5)]
        P+=[(q*(BAY*(k+.5)+f*0),MY+f*27.,HZ+.25) for k in(0,1,2) for f in(-1,1)]+[(q*34.5,MY+f*20.,HZ+3.0) for f in(-1,1)]
    for p in P:lamp(lp,*((p[0],p[1],1.2) if p[2]==.5 and abs(p[0])>48 else p),M,*((6.,) if p[2]==.5 else ()))          # the court's lamps stand on the inner kerb and are taller, so half of their light falls on the sand
    log['lamps']=len(P)
    # ---- blown sand. keep = the outline a drift never crosses
    ccw=G.ccw
    for q in(-1,1):
        N=R(-HX+5.6,HX-5.6,82.2,HY1-5.6);Q=R(-HX+5.6,HX-5.6,HY0+5.6,-2.)
        for k in range(0,4):       # against the long steps of the platforms and in the walk's corners
            for keep,y,s_ in((N,82.4,1),(Q,HY0+6.2,1)):
                x=q*(BAY*k+U(-38,38));drift(sd,M['sand'],x,y,(1,U(-.03,.03)),U(12,22),U(2.4,4.4),U(.5,.95),HZ+.25,rg,keep=keep)
        for x,y in((HX-6.4,HY1-6.4),(HX-6.4,HY0+6.4)):drift(sd,M['sand'],q*x,y,(q,1 if y>0 else -1)[::-1] if 0 else (q*(-1 if y>0 else 1),1),U(9,13),U(3.6,5.),U(.6,.9),HZ+.25,rg,keep=R(-HX+5.6,HX-5.6,HY0+5.6,HY1-5.6))
        for k in(0,1,2):           # gaps between the platforms: a tongue against one step
            x0,x1=BAY*k+63.1,BAY*(k+1)-63.1;K=ccw(R(x0,x1,-2.,82.2)*(q,1.));drift(sd,M['sand'],q*(x0+.6 if rg.random()<.5 else x1-.6),MY+U(-22,22),(U(-.04,.04),1),U(8,15),U(2.2,3.8),U(.5,.95),HZ+.25,rg,keep=K)
        W=ccw(R(WI+2.3,WO-2.3,-1096.,-20.5)*(q,1.))
        for y in WTY[2:]:
            for x in(WI+2.8,WO-2.8):
                if rg.random()<.62:drift(sd,M['sand'],q*x,y+32.6+U(-9,9),(0,1),U(7,13),U(1.8,3.2),U(.4,.8),WZ+.25,rg,keep=W)
        T=ccw(R(TX-90,TX-5.6,TYS+1,TY1-5.6)*(q,1.));drift(sd,M['sand'],q*(TX-6.4),TY1-6.4,(-q,1),U(11,15),U(4,6),.9,TZ+.25,rg,keep=T)
        for y in np.arange(-180,-560,-46.):
            if rg.random()<.8:drift(sd,M['sand'],q*(TX-6.2),y+U(-9,9),(0,1),U(9,17),U(2.2,4.),U(.5,.9),TZ+.25,rg,keep=T)
        for x in np.arange(60,320,52.):
            if rg.random()<.75:drift(sd,M['sand'],q*(x+U(-9,9)),TY1-6.2,(1,0),U(9,17),U(2.,3.6),U(.5,.85),TZ+.25,rg,keep=ccw(R(4,TX-5.6,TYS+1,TY1-5.6)*(q,1.)))
        for a,b,d,K in((526.2+4,-330.,(0,1),R(526.4,537.,-547,-24)),(526.2+4,-170.,(0,1),R(526.4,537.,-547,-24)),(337.,-420.,(0,1),R(332.,342.8,-547,-83)),(337.,-250.,(0,1),R(332.,342.8,-547,-83)),(480.,-24.6,(1,0),R(49,526,-34.8,-23.3)),(300.,-24.6,(1,0),R(49,526,-34.8,-23.3)),(120.,-24.6,(1,0),R(49,526,-34.8,-23.3)),(505.,-81.,(1,0),R(49,526,-82.2,-72.2)),(220.,-81.,(1,0),R(49,526,-82.2,-72.2))):
            K=ccw(K*(q,1.));e=1 if d[0]==0 else 0;x=(537. if a>500 else 331.9) if e else a;drift(sd,M['sand'],q*(x+U(-.5,.5)),b+(U(-20,20) if e else 0),d,U(8,16),U(2.2,3.6),U(.6,1.1),.55,rg,keep=K)
