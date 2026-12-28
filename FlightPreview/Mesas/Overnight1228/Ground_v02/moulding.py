"""Shared outline course for the North Fort and temple roof."""
import math
import numpy as np


def run(s,pts,prof,mat,lens,closed=False,gaps=(),gap=.05,c=.05,jit=.012):
    """a moulding along an outline; the outside is to the left. gaps = (x, y, half width) left open"""
    P=np.asarray(pts,float);n=len(P);m=n if closed else n-1;D=[(P[(i+1)%n]-P[i])/np.linalg.norm(P[(i+1)%n]-P[i]) for i in range(m)];tn=lambda p,q:math.tan(math.atan2(p[0]*q[1]-p[1]*q[0],p@q)/2)
    for i in range(m):
        a,b,d=P[i],P[(i+1)%n],D[i];L=np.linalg.norm(b-a);o=np.array([-d[1],d[0]]);cut=[]
        for x,y,w in gaps:
            r=np.array([x,y])-a
            if abs(r@o)<4 and 0<r@d<L:cut.append((r@d-w,r@d+w))
        e=0.;seg=[]
        for u,v in sorted(cut)+[(L,L)]:seg.append((e,u));e=v
        for k,(u,v) in enumerate(seg):
            if v-u<1:continue
            j0=tn(D[i-1],d) if k==0 and (closed or i) else 0.;j1=tn(d,D[(i+1)%m]) if k==len(seg)-1 and (closed or i<m-1) else 0.
            s.course((*(a+d*u),0),(*(a+d*v),0),(*o,0),prof,mat,lens=lens,gap=gap,c=c,m0=j0,m1=j1,jit=jit)
