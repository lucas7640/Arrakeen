# measurement only: head, beard and hair against the uniform while he walks and shakes hands. Saves nothing.
# blender -b --factory-startup FILM.blend --python-exit-code 1 --python face_check.py -- frame,frame,...
# Skin and cloth: points of the collar under the skin, points of chin and beard in the inner collar. Hair: how deep it is in the closed white collar, the coat's back and the green shoulders.
import bpy, sys, numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
D=bpy.data; s=bpy.context.scene; F=[int(x) for x in sys.argv[-1].split(",")]; rig=D.objects["Hayt 1.6.2 rig"]; new="Hayt | new face" in D.collections
rng=np.random.default_rng(2); pick={}
def get(o,dg,tri=False):
    e=o.evaluated_get(dg); d=e.data; M=np.array(rig.matrix_world.inverted()@o.evaluated_get(dg).matrix_world)
    if o.type=="CURVES": a=np.empty(len(d.points)*3,"f"); d.points.foreach_get("position",a)
    else: a=np.empty(len(d.vertices)*3,"f"); d.vertices.foreach_get("co",a)
    a=(a.reshape(-1,3).astype(float)@M[:3,:3].T+M[:3,3])*1.5
    return (a,BVHTree.FromPolygons(a.tolist(),[tuple(p.vertices) for p in d.polygons])) if tri else a
def some(k,P,n):
    if k not in pick: pick[k]=rng.choice(len(P),min(n,len(P)),replace=False)
    return P[pick[k]]
def deep(P,T,far=.03,lim=-.5):
    r=[]
    for x in P.tolist():
        q,n,_,d=T.find_nearest(Vector(x),far)
        if q is not None: r.append((Vector(x)-q).dot(n)*1000)
    r=np.array(r) if r else np.array([99.]); return int((r<lim).sum()),round(float(r.min()),1)
N="Hayt | new face, " if new else "Hayt | "; f1=lambda n:next(o for o in D.objects if o.name.startswith(n) and not any(c.name.endswith(("old uniform","first cut")) for c in o.users_collection))
head,eyes=f1(N+"head"),f1(N+"eyes"); cloth={"white collar":f1("Hayt | original collar"),"inner collar":f1("Hayt | original collar, inner"),"coat":D.objects["Hayt | coat.001"],"green left":f1("Hayt | green shoulder 1"),"green right":f1("Hayt | green shoulder -1")}
cloth["white collar"]=D.objects["Hayt | original collar"]; W={}
r=np.empty(len(head.data.vertices)*3,"f"); head.data.vertices.foreach_get("co",r); r=r.reshape(-1,3)*1.5; chin=np.where((r[:,2]<1.69)&(r[:,2]>1.62)&(r[:,1]<-.05))[0][::12]
for f in F:
    s.frame_set(f); dg=bpy.context.evaluated_depsgraph_get(); hp,HT=get(head,dg,True); C={k:get(o,dg,True) for k,o in cloth.items()}; L=[]
    for k in("white collar","inner collar"): L.append((k+" under the skin",)+deep(C[k][0][::4],HT,.03,0))
    L.append(("chin in inner collar",)+deep(hp[chin],C["inner collar"][1]))
    if new:
        b=get(D.objects[N+"beard hairs"],dg);
        if "low" not in pick: pick["low"]=np.where(b[:,2]<np.percentile(b[:,2],35))[0][::90]
        for k in("inner collar","white collar"): L.append(("beard in "+k,)+deep(b[pick["low"]],C[k][1]))
        h=get(D.objects[N+"hair"],dg)
        if "back" not in pick: pick["back"]=np.where(h[:,2]<1.74)[0]; pick["back"]=pick["back"][rng.choice(len(pick["back"]),4000,replace=False)]
        for k in("white collar","coat","green left","green right"): L.append(("hair in "+k,)+deep(h[pick["back"]],C[k][1],.03,-1.))
        T=C["coat"][1]; q=h[pick["back"]]; q=q[q[:,2]<1.52]; g=[T.ray_cast(Vector(x),Vector((0,-1,0)),.2)[3] for x in q[:600].tolist()]; g=[x*1000 for x in g if x]; L.append(("tips off the back, median mm",len(g),round(float(np.median(g)),1) if g else None))
    print("FC",f,L,flush=True)
    for n,k,d in L:
        if d is not None and (n not in W or d<W[n][1]): W[n]=(k,d,f)
print("FC worst",{n:v for n,v in W.items()})
