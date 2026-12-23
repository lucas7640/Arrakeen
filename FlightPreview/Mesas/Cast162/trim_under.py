# Takes away the hidden back part of one cloth where it comes too close to the cloth above it, so nothing pokes through. Metres. Never saves over the input.
# blender -b --factory-startup FIG.blend --python trim_under.py -- OUT.blend "piece below" "piece above" gap front_y
import bpy, sys, bmesh, numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
OUT,LOWN,UPN,GAP,FY=(lambda a:(*a[:3],float(a[3]),float(a[4])))(sys.argv[sys.argv.index("--")+1:]); U=1.5; ob=lambda n:next(o for o in bpy.data.objects if o.name.endswith("| "+n)); get=lambda o:(lambda a:(o.data.vertices.foreach_get("co",a),a.reshape(-1,3).astype(float)*U)[1])(np.empty(len(o.data.vertices)*3,"f"))
a,c=ob(LOWN),ob(UPN); p=get(a); bv=BVHTree.FromPolygons(get(c).tolist(),[tuple(f.vertices) for f in c.data.polygons]); d=np.array([(lambda h:h[3] if h[0] is not None else 9.)(bv.find_nearest(Vector(x.tolist()),.05)) for x in p]); cut=(d<GAP)&(p[:,1]>FY)
bm=bmesh.new(); bm.from_mesh(a.data); bm.verts.ensure_lookup_table(); bmesh.ops.delete(bm,geom=[bm.verts[i] for i in np.nonzero(cut)[0]],context="VERTS"); bm.to_mesh(a.data); bm.free(); a.data.update(); print("TRIM",LOWN,"removed",int(cut.sum()),"of",len(p),"range y",p[:,1].min().round(3),p[:,1].max().round(3)); bpy.ops.wm.save_as_mainfile(filepath=OUT)
