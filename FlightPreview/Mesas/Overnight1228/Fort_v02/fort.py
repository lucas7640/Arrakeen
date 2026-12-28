# North Fort: flight roofs, their walls and the yard. Metres, fort frame (x across the yard, y north, z up; both roofs mirror each other about x = 0).
# Heights that already exist: open ground 0.17, roads 0.38, roof 44.56, flight markings on the roof from 44.60 up. The layout, pads, lights and markings stay as they are.
# Used by look.py: fort.build(collection, root, mats) -> objects, log. Small helpers come from Ground_v02\ground.py, blocks from RoyalPads\kit.py (both only read).
import sys,math
sys.dont_write_bytecode=True
from pathlib import Path
H=Path(__file__).parent;sys.path[:0]=[str(H),str(H.parent/'Ground_v02'),str(H.parents[1]/'RoyalPads')]
import numpy as np
import ground as G,kit,detail
from kit import Stone
clip,area,ccw,shrink,pave,lane=G.clip,G.area,G.ccw,G.shrink,G.pave,G.lane
YARD=.38;ROOF=44.588;STEP,OFF=74.2/3,18.1      # yard slabs lie level with the roads; pale bands keep time with the lamps
T=np.array([(120.4,-152.5),(479.6,-152.5),(513.8,-128.1),(513.8,128.1),(479.6,152.5),(120.4,152.5),(86.2,128.1),(86.2,-128.1)])     # upper edge of the east roof
PADS=((155.,-10.),(305.,-10.));SERVICE=(230.,367.);OUT_X=(-96.,-48.,0.,48.,96.);OUT_N=tuple(156.+48*k for k in range(7))
R=lambda x0,x1,y0,y1:np.array([(x0,y0),(x1,y0),(x1,y1),(x0,y1)],float)

from moulding import run

def build(col,root,M):
    done=[];S=lambda n,seed:done.append(Stone('North Fort | '+n,col,seed)) or done[-1];log={}
    rf=S('roof paving',1);rj=S('roof joints',2);pr=S('roof parapet',3);sv=S('roof service strips',4);vt=S('roof vents',5);wl=S('wall ribs and foot',6);yp=S('yard paving',7);yj=S('yard joints',8);yk=S('yard kerbs and channels',9)
    # ================= roofs
    F=shrink(T,5.05);G.LOW=44.3
    for q in(-1,1):
        m=lambda P:ccw(np.asarray(P,float)*(q,1.))
        def zone(P,mat,size,u=(0,1),top=ROOF,gap=.16,skip=None):
            P=clip(ccw(P),F)
            if len(P)<3:return 0
            G.bed(rj,m(P),M['joint'],44.573,low=44.3);k=skip and (lambda c:skip(c[0]*q,c[1]));return pave(rf,m(P),u,mat,top,size,gap,.25,0.,k)
        inpad=lambda x,y:any(math.hypot(x-a,y-b)<30 for a,b in PADS);n=0;SY,NY=-150.,31.
        for a,b in((84,118),(192,221.5),(238.5,268),(342,358.5),(375.5,392),(472,516)):n+=zone(R(a,b,SY,NY),M['paving'],(12.4,7.4 if b-a!=16.5 else 8.25))
        n+=zone(R(392,472,SY,NY),M['paving'],(12.4,8.))
        for a,b in PADS:
            for e in(-37,35):n+=zone(R(a+e,a+e+2,SY,NY),M['pale'],(8.,2.))
            n+=zone(R(a-35,a+35,SY,NY),M['landing'],(15.5,8.75),skip=inpad)
        n+=zone(R(84,516,NY,42),M['floor'],(9.6,5.5),(1,0))+zone(R(84,94.4,42,119.4),M['paving'],(9.,5.))+zone(R(505.8,516,42,119.4),M['paving'],(9.,5.))+zone(R(84,516,119.4,150),M['paving'],(12.4,7.),(1,0));log['roof slabs']=log.get('roof slabs',0)+n
        # blast ring round each landing pad: a low step of wedge stones and a pale rim
        for a,b in PADS:
            kit.ring(rf,q*a,b,39.75,46.6,44.35,44.74,M['landing'],36,gap=.16,jit=0,c=.06);kit.ring(rf,q*a,b,46.7,50.2,44.35,44.72,M['floor'],48,gap=.14,jit=0,c=.06);kit.ring(rf,q*a,b,50.3,51.4,44.35,44.67,M['pale'],48,gap=.10,jit=0,c=.05)
        # parapet, a channel for blown sand behind it, outlets to the wall; open where the ramp road comes up
        A=[(q*x,y) for x,y in T];A=A[::-1] if q>0 else A;w=1.7;outs=[(q*86.2,y,w) for y in OUT_X]+[(q*513.8,y,w) for y in OUT_X]+[(q*x,152.5,w) for x in OUT_N];ramp=[(q*499.9,-138.,15.8),(q*513.8,-124.,4.0)]
        for prof,mat,ln in(([(-.45,44.3),(-.70,45.55),(-2.30,45.55),(-2.50,44.3)],M['stone'],(3.,4.6)),([(-.52,45.56),(-.52,45.82),(-2.48,45.82),(-2.48,45.56)],M['pale'],(4.,6.))):run(pr,A,prof,mat,ln,True,outs+ramp)
        run(pr,A,[(-4.15,44.3),(-4.15,44.90),(-5.00,44.90),(-5.00,44.3)],M['pale'],(3.,4.6),True,ramp)
        for x,y in((482.6,-147.4),(511.4,-117.2)):pr.box((q*x-1.35,y-1.35,44.3),(q*x+1.35,y+1.35,46.0),M['stone'],c=.10);pr.box((q*x-1.5,y-1.5,46.01),(q*x+1.5,y+1.5,46.35),M['pale'],c=.08)     # end posts where the ramp road comes in
        o0,o1=shrink(T,2.3),shrink(T,4.3)
        for i in range(8):
            j=(i+1)%8
            G.bed(rj,m([o0[i],o0[j],o1[j],o1[i]]),M['dark'],44.576,low=44.3)
        # service strips: a covered channel between two pale lines, flush double hatches down to the halls
        for cx in SERVICE:
            n=zone(R(cx-8.5,cx-1.55,SY,NY),M['floor'],(9.6,6.95))+zone(R(cx+1.55,cx+8.5,SY,NY),M['floor'],(9.6,6.95));P=clip(R(cx-1.6,cx+1.6,SY,NY),F);G.bed(rj,m(P),M['dark'],44.576,low=44.3)
            for e in(-1.15,1.15):G.curb(sv,[(q*(cx+e),-147.2),(q*(cx+e),NY)],M['pale'],w=.8,top=44.80,lens=(3.,4.6))
            for y in np.arange(-141.,NY-2,12.):sv.box((q*cx-.73,y-1.5,44.4),(q*cx+.73,y+1.5,44.74),M['bronze'],c=.05,chip=0)
            for y in(-118.,-69.,-29.,11.):
                for e in(-1,1):
                    X=q*(cx+e*5.05)
                    for f in(-1,1):
                        G.curb(sv,[(X-2.95,y+f*3.6),(X+2.95,y+f*3.6)],M['pale'],w=.7,top=44.95);sv.box((X+f*2.6-.35,y-3.23,44.3),(X+f*2.6+.35,y+3.23,44.95),M['pale'],c=.05);sv.box((X-2.2,y+min(0,f*3.2)+.03,44.3),(X+2.2,y+max(0,f*3.2)-.03,44.88),M['hatch'],c=.05,chip=0)
                        for g in(-1.2,1.2):sv.box((X+g-.14,y+f*1.6-1.35,44.80),(X+g+.14,y+f*1.6+1.35,44.99),M['bronze'],c=.03,chip=0)
        # north strip: long low air hoods over the halls, open to the shady side
        for cx in(133.,196.,268.,330.,403.,466.):
            X,Y,W=q*cx,135.,9.
            for f in(-1,1):
                G.curb(vt,[(X-W-.9,Y+f*4.3),(X+W+.9,Y+f*4.3)],M['pale'],w=1.,top=44.95);vt.box((X+f*(W+.4)-.5,Y-3.78,44.3),(X+f*(W+.4)+.5,Y+3.78,44.95),M['pale'],c=.05)
                vt.course((X+f*(W-.45)-.5,Y,0),(X+f*(W-.45)+.5,Y,0),(0,1,0),[(-3.4,44.3),(-3.4,47.1),(-1.7,47.1),(3.4,45.35),(3.4,44.3)],M['stone'],lens=(1,1.2),c=.08,gap=0)
            vt.course((X-W+1.07,Y,0),(X+W-1.07,Y,0),(0,1,0),[(-3.4,44.3),(-3.4,47.1),(-1.7,47.1),(-1.7,44.3)],M['stone'],lens=(3.6,4.4),c=.08);vt.course((X-W+1.07,Y,0),(X+W-1.07,Y,0),(0,1,0),[(-1.68,44.3),(-1.68,46.25),(3.1,44.65),(3.1,44.3)],M['dark'],lens=(30,40),c=.02)
            k=6;yy=np.linspace(-1.1,2.75,k);vt.blocks(np.c_[np.full(k,X),Y+yy,46.72-(yy+1.7)*.335],[(W-1.05,.07,.42)],M['bronze'],Z=(0,math.sin(.35),math.cos(.35)),c=.02,chip=0)
        # ============= walls: outlets, ribs that carry them, a catch basin and a foot course
        def outlet(p,o,slope,w0):
            """p = point on the wall line at z 42, o = outwards, slope = metres out per metre down, w0 = where the roof surface begins"""
            p=np.array(p,float);o=np.array(o,float);d=np.array([o[1],-o[0]]);wo=lambda z:(42-z)*slope;lv=[-.4,8.,16.4,24.8,33.2,41.93];rib=lambda z:3.3+(42-z)/42.4*(wo(-.4)+2.1-3.3)
            for f in(-1,1):
                a,b=p+d*(f*2.35-.95),p+d*(f*2.35+.95)
                for z0,z1 in zip(lv,lv[1:]):wl.course((*a,0),(*b,0),(*o,0),[(wo(z0)-.8,z0+.03),(rib(z0),z0+.03),(rib(z1),z1-.03),(wo(z1)-.8 if z1<41 else -.4,z1-.03)],M['stone'],lens=(3,4),gap=0,c=.10,jit=0)
                wl.course((*a,0),(*b,0),(*o,0),[(w0-2.0,43.6),(.4,43.6),(1.06,41.96),(3.3,41.96),(3.45,42.9),(3.45,45.02),(w0-2.0,45.02)],M['pale'],lens=(3,4),gap=0,c=.08,jit=0)
            wl.course((*(p-d*1.38),0),(*(p+d*1.38),0),(*o,0),[(w0-1.4,44.3),(w0-1.4,44.57),(3.1,44.0),(3.1,43.2),(.6,43.2)],M['dark'],lens=(3,4),gap=0,c=.02,jit=0)
            c=p+o*(wo(-.1)+3.8)
            for x0,x1,y0,y1 in((-3.6,-2.7,-1.2,3.),(2.7,3.6,-1.2,3.),(-3.6,3.6,3.03,3.9)):yk.blocks([(*(c+d*(x0+x1)/2+o*(y0+y1)/2),.5)],[((x1-x0)/2,(y1-y0)/2,.75)],M['pale'],X=(*d,0),c=.08)
            yk.blocks([(*(c+o*.9),.05)],[(2.68,2.08,.55)],M['sand'],X=(*d,0),c=.02,chip=0)
        for y in OUT_X:outlet((q*85.,y),(-q,0),9/44,-1.2);outlet((q*515.,y),(q,0),9/44,-1.2)
        for x in OUT_N:outlet((q*x,158.4),(0,1),6.6/44,-5.9)
        z0,z1=-.4,2.6
        for a,b,o,sl,cut in(((q*85.,-133.1),(q*85.,133.1),(-q,0),9/44,[y+133.1 for y in OUT_X]),((q*515.,-116.),(q*515.,133.1),(q,0),9/44,[y+116. for y in OUT_X]),((q*119.4,158.4),(q*480.6,158.4),(0,1),6.6/44,[x-119.4 for x in OUT_N])):
            a,b,o=(np.array(v,float) for v in(a,b,o));L=np.linalg.norm(b-a);d=(b-a)/L;lo,hi=(42-z0)*sl,(42-z1)*sl;e=0.
            for u,v in [(c-3.4,c+3.4) for c in cut]+[(L,L)]:
                if u-e>2:
                    p0,p1=(*(a+d*e),0),(*(a+d*u),0);wl.course(p0,p1,(*o,0),[(lo-.8,z0),(lo+1.1,z0),(hi+1.0,z1-.5),(hi-.6,z1-.5)],M['stone'],lens=(3.4,5.),c=.08,gap=.05);wl.course(p0,p1,(*o,0),[(hi-.6,z1-.48),(hi+1.2,z1-.48),(hi+1.2,z1-.12),(hi+.9,z1),(hi-.6,z1)],M['pale'],lens=(4.,6.),c=.06,gap=.05)
                e=v
    # ================= yard
    M={**M,**{k[5:]:v for k,v in M.items() if k.startswith('yard ')}};M.setdefault('path',M['pale']);G.LOW=-.1;n=0
    def strip(x0,x1,y0,y1,mat,size,u=(0,1),bands=False,off=OFF,gap=.12,sides=(-1,1)):
        k=0
        for q in sides:
            P=ccw(R(x0,x1,y0,y1)*(q,1.));G.bed(yj,P,M['joint'],.30,low=-.1)
            k+=lane(yp,P,u,mat,M['pave_pale'],YARD-.008,STEP,off,size,1.7) if bands else pave(yp,P,u,mat,YARD,size,gap,.3,.004)
        return k
    def avenue(y0,y1,x1,kerb,sides=(-1,1),inner=True,outer=True):
        """road edge, standing lane for the transports, marching path, sand channel, lamp walk"""
        k=0;Q=dict(sides=sides)
        if inner:k+=strip(12.1,13.9,y0,y1,M['pave_pale'],(6.2,1.8),**Q)+strip(13.9,33.7,y0,y1,M['paving'],(12.4,9.9),bands=True,**Q)+strip(33.7,35.5,y0,y1,M['pave_pale'],(6.2,1.8),**Q)+strip(35.5,41.4,y0,y1,M['floor'],(9.,5.9),**Q)+strip(41.4,51.4,y0,y1,M['path'],(7.6,5.),**Q)
        if not outer:return k
        k+=strip(51.4,56.4,y0,y1,M['floor'],(9.,5.),**Q)+strip(59.4,x1,y0,y1,M['floor'],(8.3,5.4),bands=True,**Q)
        for q in sides:
            G.bed(yj,ccw(R(56.4,59.4,y0,y1)*(q,1.)),M['dark'],.24,low=-.1)
            for e in(56.8,59.):G.curb(yk,[(q*e,y0),(q*e,y1)],M['pale'],w=.8,top=.62,lens=(3.,4.6))
            for y in np.arange(math.ceil((y0-OFF)/STEP)*STEP+OFF,y1,STEP):
                if y0+3<y<y1-3:yk.box((q*57.9-.68,y-1.6,.0),(q*57.9+.68,y+1.6,.52),M['bronze'],c=.05,chip=0)
            for u,v in(((y0,174.95),(187.05,y1)) if y0<175<y1 else ((y0,y1),)) if kerb else ():G.curb(yk,[(q*(x1+.6),u),(q*(x1+.6),v)],M['pale'],w=1.2,top=.80,lens=(3.,4.6))     # open where the north lane comes in
        return k
    # on the east side the depot's drive (y -674 to -638) comes in over the outer part of the avenue
    n+=avenue(-206.6,-139.,79.,False)+avenue(-139.,139.,74.6,False)+avenue(139.,505.,69.,True)+avenue(-744.9,-327.,69.,True,(-1,))+avenue(-744.9,-327.,69.,True,(1,),True,False)+avenue(-744.9,-675.5,69.,True,(1,),False)+avenue(-636.5,-327.,69.,True,(1,),False)    # the parade strip south of the cross street, where the garrison's transports stand, and the narrow strip up to the ramp road
    X=558.;ew=lambda y0,y1,mat,size,b=False:strip(12.1,X,y0,y1,M[mat],size,(1,0),b,0.,sides=(-1,))+sum(strip(x0,x1,y0,y1,M[mat],size,(1,0),b,0.,sides=(1,)) for x0,x1 in(((12.1,313.),(339.,X)) if y0<-270 else ((12.1,X),)))     # the depot road (x 313.5 to 338.5) stays open
    n+=ew(-279.2,-277.4,'pave_pale',(6.2,1.8))+ew(-287.6,-279.2,'floor',(9.,4.2))+ew(-289.4,-287.6,'pave_pale',(6.2,1.8))+ew(-310.8,-289.4,'paving',(12.4,10.7),True)+ew(-312.6,-310.8,'pave_pale',(6.2,1.8))+ew(-326.4,-312.6,'floor',(9.,6.9),True)+ew(-252.6,-250.8,'pave_pale',(6.2,1.8))+ew(-250.8,-233.6,'floor',(9.,5.7),True)
    for a,b in((-558.,-501.),(-479.,-71.),(71.,312.),(340.,558.)):G.curb(yk,[(a,-327.),(b,-327.)],M['pale'],w=1.2,top=.80,lens=(3.,4.6))
    n+=0;P=ccw(R(-498.2,-481.8,-330.,-326.4));G.bed(yj,P,M['joint'],.22,low=-.1);n+=pave(yp,P,(1,0),M['pave_pale'],YARD,(4.1,1.8),.12,.3,.004)     # threshold of the cistern court
    log['yard slabs']=n;detail.add(S,strip,run,F,M,log)
    return [o for o in (s.done(root) for s in done) if o],log
