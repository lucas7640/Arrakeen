# The new face in the new uniform, standing still: takes the old uniform off a finished figure and puts the pieces of uniform_out.py on.
# blender -b --factory-startup FIGURE.blend --python-exit-code 1 --python dress_face.py -- PARTS.blend OUT.blend
import bpy, sys, os, numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
A=sys.argv[sys.argv.index("--")+1:]; assert not os.path.exists(A[1]),"never overwrite"
D=bpy.data; root=D.objects["Hayt"]; col=D.collections["Hayt"]; U=1.5
keep=("| head","| eyes","| teeth","| scalp","| guides","| hair","| beard hairs","| brow hairs","| lash hairs")
for o in list(col.objects):
    if o!=root and not any(k in o.name for k in keep): D.objects.remove(o)
print("KEPT",[o.name for o in col.objects])
with D.libraries.load(A[0]) as (a,b): b.collections=["NU"]
for o in list(b.collections[0].objects): o.name=o.name.replace("NU ",""); col.objects.link(o); b.collections[0].objects.unlink(o); o.parent=root
D.collections.remove(b.collections[0])
# checks, in millimetres
def co(o): a=np.empty(len(o.data.vertices)*3,"f"); o.data.vertices.foreach_get("co",a); return a.reshape(-1,3).astype(float)*U
def tree(o): return BVHTree.FromPolygons(co(o).tolist(),[tuple(p.vertices) for p in o.data.polygons])
def pts(o): a=np.empty(len(o.data.points)*3,"f"); o.data.points.foreach_get("position",a); return a.reshape(-1,3).astype(float)*U
def depth(P,T,far=.03):
    r=[]
    for p in P.tolist():
        q,n,_,d=T.find_nearest(Vector(p),far)
        if q is not None: r.append((Vector(p)-q).dot(n)*1000)
    return np.array(r) if r else np.array([99.])
H=tree(D.objects["Hayt | head"])
for o in col.objects:
    if o.type=="MESH" and o.name.startswith(("Hayt | original collar","Hayt | neck lining")):
        r=depth(co(o)[::3],H); print("COLLAR",o.name,"closest mm",r.min().round(2),"points inside the skin",int((r<0).sum()),"of",len(r))
cloth=[o for o in col.objects if o.type=="MESH" and not any(k in o.name for k in keep) and co(o)[:,2].max()>1.25 and "hands" not in o.name]
hair=[o for o in col.objects if o.type=="CURVES" and o.name!="Hayt | hair"]; dg=bpy.context.evaluated_depsgraph_get()
g=D.objects["Hayt | hair"].evaluated_get(dg).data; full=np.empty(len(g.points)*3,"f"); g.points.foreach_get("position",full); full=full.reshape(-1,3).astype(float)*U; print("STRANDS",len(g.curves),"points",len(full),"lowest",full[:,2].min().round(3))
low={"hair":full[full[:,2]<1.72][::23],**{o.name.split("| ")[1]:pts(o)[pts(o)[:,2]<1.72][::7] for o in hair if "guides" not in o.name and "brow" not in o.name and "lash" not in o.name}}
for n,P in low.items():
    for o in cloth:
        r=depth(P,tree(o),.02)
        if (r<-.5).sum()>3: print("THROUGH",n,"in",o.name,"points",int((r<-.5).sum()),"of",len(P),"deepest mm",r.min().round(1),"typical",np.median(r[r<-.5]).round(1))
bpy.context.preferences.filepaths.save_version=0; D.orphans_purge(do_recursive=True); bpy.ops.wm.save_as_mainfile(filepath=A[1],compress=True,copy=True); print("SAVED",os.path.getsize(A[1])>>20,"MB")
