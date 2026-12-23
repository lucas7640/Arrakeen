# Linen strips wound round a limb: one long ribbon with its own clean edges, every turn lies over the one before.
import bpy, math, numpy as np
from kit import *; from boots import ridge
def strip(name,L,t0,t1,pitch,over,h0,lift,seed,mat,g=1,R=.05,wob=.0024,crease=.0011,nu=16,step=.0042):
    """L: Limb; t0..t1: covered length; pitch: advance per turn; over: ribbon width in pitches; h0, lift: height over the limb"""
    width=pitch*over; turns=(t1-t0)/pitch+1; n=int(turns*2*math.pi*R/step); s=np.linspace(0,turns*2*math.pi,n); u=np.linspace(0,1,nu); U,Sx=np.meshgrid(u,s); w=wob*np.sin(Sx*.83+seed)+wob*.6*np.sin(Sx*1.71+seed*2.1); T0=t0+pitch*(Sx/(2*math.pi)-1)+U*width+w*np.minimum(1,np.minimum(Sx,s[-1]-Sx)/2.); T=np.clip(T0,t0,t1)
    fold=ridge(np.stack([U.ravel()*2.6,Sx.ravel()*.62*(R/.05),np.full(U.size,seed*1.3)],1),seed).reshape(U.shape); lip=np.exp(-(U/.07)**2)*.0007+np.exp(-((1-U)/.07)**2)*.0004; H=h0+lift*(1-U)**.9+crease*fold*np.sin(np.pi*U)**.5+lip+.0005*np.sin(Sx*.37+seed)
    o=grid(name,L.at(T,g*Sx,H),mat,flip=g>0); setrest(o,np.stack([Sx*R,U*width,U*0],-1).reshape(-1,3)); attr(o,"dust",np.full(U.size,.5)); attr(o,"seam",(np.minimum(U,1-U)*width+.02).ravel())
    b=bmesh.new(); b.from_mesh(o.data); bmesh.ops.delete(b,geom=[f for f in b.faces if f.calc_area()<2e-8],context="FACES"); bmesh.ops.delete(b,geom=[v for v in b.verts if not v.link_faces],context="VERTS"); b.to_mesh(o.data); b.free(); o.data.polygons.foreach_set("use_smooth",np.ones(len(o.data.polygons),bool)); return o
