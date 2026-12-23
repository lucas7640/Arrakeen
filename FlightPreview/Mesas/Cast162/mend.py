# Lays one small bad spot of a cloth flat: the spot is picked by a line of sight (camera, target, offset in metres), the points round it are relaxed with a soft edge. Never saves over the input.
# blender -b --factory-startup FIG.blend --python mend.py -- OUT.blend "piece" cx,cy,cz tx,ty,tz right up radius [rounds]
import bpy, sys, numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
a=sys.argv[sys.argv.index("--")+1:]; OUT,PIECE=a[:2]; U=1.5; C=Vector([float(v) for v in a[2].split(",")]); T=Vector([float(v) for v in a[3].split(",")]); R,Up,rad=map(float,a[4:7]); N=int(a[7]) if len(a)>7 else 150
o=next(o for o in bpy.data.objects if o.name.endswith("| "+PIECE)); me=o.data; n=len(me.vertices); p=np.empty(n*3,"f"); me.vertices.foreach_get("co",p); p=p.reshape(-1,3).astype(float)*U
d=(T-C).normalized(); r=d.cross(Vector((0,0,1))).normalized(); u=r.cross(d); aim=T+r*R+u*Up; bv=BVHTree.FromPolygons(p.tolist(),[tuple(f.vertices) for f in me.polygons]); h=bv.ray_cast(C,(aim-C).normalized()); s=np.array(h[0]); print("MEND spot",s.round(3),"normal",np.array(h[1]).round(2))
e=np.empty(len(me.edges)*2,"i"); me.edges.foreach_get("vertices",e); e=e.reshape(-1,2); dist=np.linalg.norm(p-s,axis=1); w=1-np.clip((dist-rad*.55)/(rad*.45),0,1); w=w*w*(3-2*w); on=np.nonzero(w>0)[0]; q=p.copy(); cnt=np.maximum(np.bincount(e.ravel(),minlength=n),1)[:,None]
for k in range(N): ac=np.zeros_like(q); np.add.at(ac,e[:,0],q[e[:,1]]); np.add.at(ac,e[:,1],q[e[:,0]]); q=q+(ac/cnt-q)*(w*.85)[:,None]
print("MEND points",len(on),"moved mm max",(np.linalg.norm(q-p,axis=1).max()*1000).round(1)); me.vertices.foreach_set("co",(q/U).astype("f").ravel()); me.update(); bpy.ops.wm.save_as_mainfile(filepath=OUT); print("MEND saved",flush=True)
