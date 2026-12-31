# measurement only: do chin, beard and hair go into the collar when he nods and turns in the film? Saves nothing.
# blender -b --factory-startup FIGURE.blend --python-exit-code 1 --python nod_check.py -- NOD.npz
import bpy, sys, numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
D=bpy.data; U=1.5; z=np.load(sys.argv[-1]); rng=np.random.default_rng(1)
def co(o): a=np.empty(len(o.data.vertices)*3,"f"); o.data.vertices.foreach_get("co",a); return a.reshape(-1,3).astype(float)
def pts(o): a=np.empty(len(o.data.points)*3,"f"); o.data.points.foreach_get("position",a); return a.reshape(-1,3).astype(float)
def some(P,n): return P[rng.choice(len(P),min(n,len(P)),replace=False)]
def tree(o): return BVHTree.FromPolygons((co(o)*U).tolist(),[tuple(p.vertices) for p in o.data.polygons])
get=lambda *n:next(D.objects[k] for k in n if k in D.objects)
T={"inner collar":tree(get("Hayt | original collar, inner","Hayt | inner collar")),"collar":tree(get("Hayt | original collar","Hayt | standing collar")),"coat":tree(get("Hayt | coat.001","Hayt | coat"))}
h=co(get("Hayt | head")); e=co(get("Hayt | eyes")); em=(e.min(0)+e.max(0))/2; q=(h-em)*U; chin=h[(q[:,2]<-.085)&(q[:,2]>-.150)&(q[:,1]<.06)]
S={"chin and jaw":some(chin,900)}
b=pts(get("Hayt | beard hairs")); S["beard"]=some(b[(b[:,2]-em[2])*U<-.080],1500)
dg=bpy.context.evaluated_depsgraph_get(); g=get("Hayt | hair").evaluated_get(dg).data; f=np.empty(len(g.points)*3,"f"); g.points.foreach_get("position",f); f=f.reshape(-1,3).astype(float); S["hair"]=some(f[f[:,2]*U<1.72],1500)
print("NODFILE",bpy.path.basename(D.filepath))
for n,P in S.items():
    for t,B in T.items():
        r=[]
        for m in z["m"]:
            p=(P@m[:3,:3].T+m[:3,3])*U; k=0; deep=0.
            for x in p.tolist():
                a,nn,_,d=B.find_nearest(Vector(x),.03)
                if a is not None:
                    s=(Vector(x)-a).dot(nn)*1000
                    if s<-.5: k+=1; deep=min(deep,s)
            r.append((k,deep))
        r=np.array(r); i=int(r[:,0].argmax()); print("NOD",n,"in",t,"| most points",int(r[i,0]),"of",len(P),"at frame",int(z["f"][i]),"| deepest mm",r[:,1].min().round(1),"at",int(z["f"][r[:,1].argmin()]),"| frames with any",int((r[:,0]>0).sum()),"of",len(r))
