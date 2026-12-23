# Alia's stillsuit: the breathing tube runs under the nose, just below the nostrils, and never touches or enters the skin.
# blender -b --factory-startup ALIA.blend --python-exit-code 1 --python nosetube.py -- OUT.blend
import bpy, sys, os, math, numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); OUT=sys.argv[sys.argv.index("--")+1]; D=bpy.data; U=1.5; R=.0021; GAP=.0009
assert os.path.abspath(OUT)!=os.path.abspath(D.filepath) and not os.path.exists(OUT),"never save over an existing file"
def co(o): a=np.empty(len(o.data.vertices)*3,"f"); o.data.vertices.foreach_get("co",a); return a.reshape(-1,3).astype(float)*U
unit=lambda v: v/np.maximum(np.linalg.norm(v,axis=-1,keepdims=True),1e-9)
K="Alia, desert suit"; root=D.objects[K]; old=D.objects[f"{K} | breath return"]; head=D.objects[f"{K} | head"]; H=co(head); T=BVHTree.FromPolygons(H.tolist(),[tuple(p.vertices) for p in head.data.polygons]); e=co(D.objects[f"{K} | eyes"])
x0=(e[:,0].min()+e[:,0].max())/2; c=[(q.min(0)+q.max(0))/2 for q in(e[e[:,0]>x0],e[e[:,0]<=x0])]; mid=(c[0]+c[1])/2; ln=c[0]-c[1]; yaw=math.atan2(ln[1],ln[0]); cy,sy=math.cos(yaw),math.sin(yaw); RZ=np.array(((cy,-sy,0),(sy,cy,0),(0,0,1.)))
def skin(x,z):
    """the skin seen from the front, at x to the figure's left and height z from the eyes"""
    h=None
    if z>-.12: h=T.ray_cast(Vector((RZ@np.array((x,-.3,z))+mid).tolist()),Vector((RZ@np.array((0,1.,0))).tolist()))
    if h is None or h[0] is None: h=T.find_nearest(Vector((RZ@np.array((x,0.,z))+mid).tolist()))
    return np.array(h[0]),np.array(h[1])
# where the nostrils end: the lowest place under the nose on each side, then the tube goes just below it
low=[]
for x in np.linspace(-.013,.013,27):
    z=np.arange(-.030,-.052,-.0003); y=np.array([(RZ.T@(skin(x,q)[0]-mid))[1] for q in z]); k=int(np.argmax(np.diff(y))); step=np.nonzero(np.diff(y)>.0010)[0]; low.append(z[(step[-1] if len(step) else k)+1])
zn=float(np.min(low)); zb=zn-R-GAP-.0004; print("NOSE underside at",round(zn*1000,1),"mm, tube centre at",round(zb*1000,1),"mm below the eyes",flush=True)
way=np.array([(-.0150,zb+.0004),(-.0080,zb),(0,zb-.0002),(.0080,zb),(.0160,zb+.0003),(.0260,zb-.0018),(.0350,-.0535),(.0415,-.0660),(.0440,-.0800)])
d=np.r_[0,np.cumsum(np.linalg.norm(np.diff(way,axis=0),axis=1))]; from mathutils.geometry import interpolate_bezier
def smooth(P,n):
    for _ in range(n): P=np.concatenate([P[:1],(P[:-2]+2*P[1:-1]+P[2:])/4,P[-1:]])
    return P
t=np.linspace(0,d[-1],420); q=smooth(np.stack([np.interp(t,d,way[:,k]) for k in(0,1)],1),220); P=[]
for x,z in q: p,n=skin(x,z); P.append(p+n*(R+GAP))
P=smooth(np.array(P),160); l5=RZ.T@(P[-1]-mid); free=np.array([l5+np.array(a) for a in((0,0,0),(-.0004,.0005,-.012),(-.0012,.0040,-.026),(-.0020,.0110,-.045),(-.0020,.0190,-.070),(-.0010,.0260,-.105))]); f_=np.r_[0,np.cumsum(np.linalg.norm(np.diff(free,axis=0),axis=1))]; w_=np.linspace(0,f_[-1],200)[1:]; P=np.concatenate([P,np.stack([np.interp(w_,f_,free[:,k]) for k in range(3)],1)@RZ.T+mid]); P=smooth(P,260)
for r in range(40):          # away from the skin where it is too close, then smooth again
    mv=0
    for i in range(len(P)):
        h=T.find_nearest(Vector(P[i].tolist()),.03)
        if h[0] is None: continue
        s=(Vector(P[i].tolist())-h[0]).dot(h[1]); w=R+GAP
        if s<w: P[i]+=np.array(h[1])*(w-s)*1.02; mv+=1
    if not mv: break
    if r<36: P=smooth(P,14)
g=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))]; n=460; s=np.linspace(0,g[-1],n); P=np.stack([np.interp(s,g,P[:,k]) for k in range(3)],1); P=smooth(P,4); Tn=unit(np.gradient(P,axis=0)); v=np.array((0,0,1.)); N=np.zeros_like(P)
for i in range(n): v=unit(v-Tn[i]*(v@Tn[i])); N[i]=v
B=np.cross(Tn,N); l=np.array([(RZ.T@(p-mid))[0] for p in P]); r=np.full(n,R); r=r*np.sqrt(np.clip(1-(1-np.clip(s/R,0,1))**2,0,1)); r[0]=1e-5          # rounded end
for a in(-.0098,.0098,.0245): r+=.00042*np.exp(-((l-a)/.0008)**4)*(s<.06)          # three fine moulded rings
m=28; th=np.arange(m)/m*2*math.pi; Q=P[:,None]+r[:,None,None]*(np.cos(th)[None,:,None]*N[:,None]+np.sin(th)[None,:,None]*B[:,None]); j=np.arange(m); F=[]
for i in range(n-1): F+=np.stack([i*m+j,i*m+(j+1)%m,(i+1)*m+(j+1)%m,(i+1)*m+j],1).tolist()
me=D.meshes.new(f"{K} | breath return"); me.from_pydata((Q.reshape(-1,3)/U).tolist(),[],F); me.polygons.foreach_set("use_smooth",np.ones(len(me.polygons),bool)); me.materials.append(old.data.materials[0]); cols=list(old.users_collection); nm=old.name; D.objects.remove(old); o=D.objects.new(nm,me); o.parent=root; o.matrix_parent_inverse.identity(); [c_.objects.link(o) for c_ in cols]
dist=[]
for p in Q.reshape(-1,3):
    h=T.find_nearest(Vector(p.tolist()),.05)
    if h[0] is not None: dist.append((Vector(p.tolist())-h[0]).dot(h[1]))
dist=np.array(dist)*1000; print("TUBE length",round(float(g[-1]),3),"m | gap to the skin in mm: smallest",dist.min().round(2),"typical",np.median(dist).round(2),"| points inside the skin",int((dist<0).sum()),"of",len(dist),flush=True)
bpy.ops.wm.save_as_mainfile(filepath=OUT); print("SAVED",OUT,flush=True)
