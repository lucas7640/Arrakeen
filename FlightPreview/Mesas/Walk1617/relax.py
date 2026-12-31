# How the fingers of a hanging hand lie. relax(B0, side, try) -> movement of each finger bone relative to its parent, in rest space (rig units in, rig units out).
# add: degrees of extra closing per finger and joint; spread: brings the fingers together; thumb: three joints, turns about (across the palm, along the fingers, palm normal)
import numpy as np
FN=('index','middle','ring','pinky')
def unit(v):v=np.asarray(v,float);return v/np.linalg.norm(v)
def rotv(ax,deg):
    a=np.radians(deg);v=unit(ax);K=np.array([[0,-v[2],v[1]],[v[2],0,-v[0]],[-v[1],v[0],0]]);return np.eye(3)+np.sin(a)*K+(1-np.cos(a))*K@K
def about(R,p):M=np.eye(4);M[:3,:3]=R;M[:3,3]=p-R@p;return M
def relax(B0,sf,t):
    sf='_'+sf;hd=lambda b:B0[b+sf][:3,3];i,p=hd('index_01'),hd('pinky_01');w=hd('hand');ax=unit(p-i);fw=(hd('middle_01')+hd('ring_01'))/2-w;fw=unit(fw-ax*(fw@ax));n=np.cross(ax,fw);sg=-1 if sf=='_r' else 1;out={}
    for k,f in enumerate(FN):
        for j in(1,2,3):
            R=rotv(ax,sg*t['add'][k][j-1])
            if j==1:R=R@rotv(n,t['spread'][k])
            out[f'{f}_0{j}{sf}']=about(R,hd(f'{f}_0{j}'))
    for j,(a,b,c) in enumerate(t['thumb']):out[f'thumb_0{j+1}{sf}']=about(rotv(ax,sg*a)@rotv(fw,sg*b)@rotv(n,c),hd(f'thumb_0{j+1}'))
    return out
S=(-10,-3,4,9)
def P(m,p,d):return [(m+4*k,p+3*k,d+2*k) for k in range(4)]
T1=[(-14,0,-14),(0,0,0),(0,0,0)];T2=[(-20,-8,-16),(6,0,0),(6,0,0)];T3=[(-10,8,-20),(0,0,0),(8,0,0)]
TRIES=[dict(add=P(8,-28,-12),spread=S,thumb=T1),dict(add=P(16,-34,-14),spread=S,thumb=T2),dict(add=P(22,-28,-10),spread=S,thumb=T3),dict(add=P(4,-38,-16),spread=S,thumb=T1),
 dict(add=P(12,-22,-8),spread=(-14,-4,5,12),thumb=T2),dict(add=P(24,-40,-16),spread=(-14,-4,5,12),thumb=T1),dict(add=P(16,-34,-14),spread=(-18,-5,7,16),thumb=T3),dict(add=P(10,-30,-20),spread=(-14,-4,5,12),thumb=[(-24,0,-20),(0,0,0),(0,0,0)])]