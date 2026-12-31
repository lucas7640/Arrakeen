# Does the new head go through the collars? Compares the approved Hayt with the new one. Saves nothing.
# blender -b --factory-startup APPROVED.blend --python collar_check.py -- NEW.blend
import bpy, sys, numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
D=bpy.data; U=1.5; names=("inner collar","standing collar","collar edge")
def co(o): a=np.empty(len(o.data.vertices)*3,"f"); o.data.vertices.foreach_get("co",a); return a.reshape(-1,3).astype(float)*U
def deep(h,tag):
    T=BVHTree.FromPolygons(co(h).tolist(),[tuple(p.vertices) for p in h.data.polygons])
    for n in names:
        r=[]
        for p in co(D.objects["Hayt | "+n])[::3]:
            q,nn,_,d=T.find_nearest(Vector(p.tolist()),.03)
            if q is not None: r.append((Vector(p.tolist())-q).dot(nn)*1000)
        r=np.array(r) if r else np.array([99.]); print("COLLAR",tag,n,"closest mm",r.min().round(2),"points inside the skin",int((r<0).sum()),"of",len(r))
deep(D.objects["Hayt | head"],"approved")
with D.libraries.load(sys.argv[sys.argv.index("--")+1]) as (a,b): b.objects=["Hayt | head"]
deep(b.objects[0],"new")
