# Shared pieces for dressing: the posed body, fitting the shared suit, cloth simulation of cloaks, hoods and robes, scarves and head wraps. Metres.
import bpy, sys, os, math, numpy as np
import kit as K, cloths as C; from kit import *; from boots import ridge; from wraps import strip; from suit import Sheet, poly, box, pill, rib
class Body:
    def __init__(s,S,WD):
        s.S=S; s.WD=WD; b=s.b=D.objects["body"]; rig=s.rig=D.objects["rig"]; sc.frame_set(S.get("frames",40)); bi=b.vertex_groups["body"].index; vg={g.index:g.name for g in b.vertex_groups}; bones={x.name for x in rig.data.bones}
        s.inb=np.array([any(g.group==bi for g in v.groups) for v in b.data.vertices]); s.dom=np.array([max(((g.weight,vg[g.group]) for g in v.groups if vg[g.group] in bones),default=(0,""))[1] for v in b.data.vertices]); s.rest=co(b); s.v,f=posed(b); s.f=[q for q in f if all(s.inb[i] for i in q)]; s.woman=S["m"]["gender"]<.5; s.lo=float(s.v[s.inb][:,2].min()); s.tall=S["height"]
        E=posed(D.objects["eyes"])[0]; x0=(E[:,0].min()+E[:,0].max())/2; ce=[(q.min(0)+q.max(0))/2 for q in(E[E[:,0]>x0],E[E[:,0]<=x0])]; s.mid=(ce[0]+ce[1])/2; ln=ce[0]-ce[1]; s.yaw=math.atan2(ln[1],ln[0]); cy,sy=math.cos(s.yaw),math.sin(s.yaw); s.RZ=np.array(((cy,-sy,0),(sy,cy,0),(0,0,1.))); s.n=s.normals(s.v)
    def BP(s,n): return np.array(s.rig.pose.bones[n].head)
    def isin(s,*w): return np.array([d.startswith(w) for d in s.dom])&s.inb
    def eye(s,q): return (np.asarray(q,float)-s.mid)@s.RZ          # to eye coordinates: x to the figure's left, y back, z up
    def world(s,q): return np.asarray(q,float)@s.RZ.T+s.mid
    def normals(s,v):
        T=np.array([(q[0],q[i],q[i+1]) for q in s.f for i in range(1,len(q)-1)]); s.T=T; m=np.cross(v[T[:,1]]-v[T[:,0]],v[T[:,2]]-v[T[:,0]]); n=np.zeros_like(v)
        for k in range(3): np.add.at(n,T[:,k],m)
        return unit(n)
    def part(s,name,test,gap):
        """a piece of the posed body, let out by gap, as something the cloth lies on"""
        o=mesh(name,s.v+s.n*(gap if np.isscalar(gap) else gap[:,None]),s.f); drop(o,~(test&s.inb)); return o
class Fit:
    """binds the shared suit to the skin of its own body and carries it over to another body in its stance"""
    def __init__(s,B,npz):
        s.B=B; s.Z=np.load(npz); R=s.R=s.Z["BODY|v"]; T=B.T; ix=s.ix=np.nonzero(s.Z["BODY|in"])[0]; nb=np.full(len(R),-1)
        for a,b_ in((0,1),(1,2),(2,0)): nb[T[:,a]]=T[:,b_]
        def frame(v):
            m=np.cross(v[T[:,1]]-v[T[:,0]],v[T[:,2]]-v[T[:,0]]); n=np.zeros_like(v); [np.add.at(n,T[:,k],m) for k in range(3)]; n=unit(n); t=v[nb]-v; t=unit(t-n*(t*n).sum(1,keepdims=True)); return np.stack([t,np.cross(n,t),n],2),n
        s.M,s.nm=frame(R); s.P,_=frame(B.v); s.k=B.tall/float(np.ptp(R[ix][:,2])); s.kd=KDTree(len(ix)); [s.kd.insert(Vector(R[i].tolist()),int(i)) for i in ix]; s.kd.balance(); s.A=np.einsum("nij,nkj->nik",s.P,s.M)*s.k
    def move(s,p,sig=.020,k=14):
        N=len(p); I=np.empty((N,k),int); Q=np.empty((N,k))
        for i,q in enumerate(p.tolist()): h=s.kd.find_n(Vector(q),k); I[i]=[x[1] for x in h]; Q[i]=[x[2] for x in h]
        w=np.exp(-(Q/sig)**2)+1e-6*np.exp(-(Q/.08)**2)+1e-12; w=w*np.clip(np.einsum("nkj,nj->nk",s.nm[I],s.nm[I[:,0]]),0,1)**.5; w/=w.sum(1,keepdims=True); d=p[:,None]-s.R[I]; return (w[...,None]*(s.B.v[I]+np.einsum("nkij,nkj->nki",s.A[I],d))).sum(1)
    def piece(s,n,mat,name=None,grid_every=3):
        Z=s.Z; v=Z[n+"|v"].astype(float); f=[*map(tuple,Z[n+"|f"].tolist()),*map(tuple,Z[n+"|t"].tolist())]
        if len(v)>60000: u,inv=np.unique(np.floor(v/.0035).astype(int),axis=0,return_inverse=True); inv=inv.ravel(); c=np.stack([np.bincount(inv,v[:,k]) for k in range(3)],1)/np.bincount(inv)[:,None]; m=s.move(c); kd=KDTree(len(c)); [kd.insert(Vector(x),i) for i,x in enumerate(c.tolist())]; kd.balance(); q=v.copy(); I=np.empty((len(v),6),int); W=np.empty((len(v),6)); [(lambda h:(I.__setitem__(i,[x[1] for x in h]),W.__setitem__(i,[x[2] for x in h])))(kd.find_n(Vector(p),6)) for i,p in enumerate(v.tolist())]; W=np.exp(-(W/.0045)**2)+1e-9; W/=W.sum(1,keepdims=True); q=v+((m-c)[I]*W[...,None]).sum(1)
        else: q=s.move(v)
        o=mesh(name or n,q,f,mat)
        for k in[x.split("|")[2] for x in Z.files if x.startswith(n+"|a|")]: a=Z[f"{n}|a|{k}"]; attr(o,k,a,"FLOAT_VECTOR" if a.ndim==2 else "FLOAT")
        if f"{n}|a|rn" not in Z.files: attr(o,"rn",np.tile((0,0,1.),(len(v),1)) if Z[n+"|m"] not in("skin",) else unit(v-np.array((0,v[:,1].mean(),0))*0-np.c_[v[:,0]*0,v[:,1]*0,v[:,2]]),"FLOAT_VECTOR")
        return o
