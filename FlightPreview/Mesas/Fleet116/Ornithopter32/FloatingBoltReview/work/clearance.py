from pathlib import Path
import bpy,numpy as np, json, math
from mathutils import Vector, Matrix
from mathutils.bvhtree import BVHTree
P=Path(__file__).resolve().parent
S=bpy.context.scene;D=bpy.data
bpy.context.view_layer.update();dg=bpy.context.evaluated_depsgraph_get()
def world(o):
 o=o.evaluated_get(dg)
 mx=np.array(o.matrix_world)
 v=np.empty(len(o.data.vertices)*3,dtype='f');o.data.vertices.foreach_get('co',v)
 return (v.reshape(-1,3)@mx[:3,:3].T+mx[:3,3])*1000.
def bounds(o):
 q=o.evaluated_get(dg)
 v=np.array([q.matrix_world@Vector(p) for p in q.bound_box])*1000.
 return np.stack((v.min(0),v.max(0)))
def tree(o,verts):
 q=o.evaluated_get(dg)
 tris=np.empty(len(q.data.loop_triangles)*3,dtype=np.int32)
 q.data.loop_triangles.foreach_get('vertices',tris)
 return BVHTree.FromPolygons(verts.tolist(),tris.reshape(-1,3).tolist(),all_triangles=True)
def distance(a,b):
 return np.linalg.norm(np.maximum(0,np.maximum(a[0]-b[1],b[0]-a[1])))
def pair(k):return [D.objects[f'C 167 | {name}.{k:03d}'] for name in ('Recess','Hex fastener')]
targets={o for k in range(4,8) for o in pair(k)}
b={o:bounds(o) for o in S.objects if not o.hide_render and not o.hide_viewport and o.type=='MESH' and o.visible_camera}
pieces={o:world(o) for o in b if any(distance(b[x],b[o])<63.0 for x in targets)}
trees={o:tree(o,verts) for o,verts in pieces.items() if len(verts)}
print('Nearby geometry',[(o.name,len(v)) for o,v in pieces.items()])
def segments(o):
 obj=o.evaluated_get(dg)
 faces=np.empty(len(obj.data.loop_triangles)*3,dtype=np.int32)
 obj.data.loop_triangles.foreach_get('vertices',faces)
 f=faces.reshape(-1,3)
 ij=np.vstack([f[:,(0,1)],f[:,(1,2)],f[:,(2,0)]])
 return pieces[o][np.unique(np.sort(ij,axis=1),axis=0)].astype('d')
def shorter(a,best,other):
 # Interiors of edge pairs. Endpoints were tested by both vertex-to-surface passes.
 def prune(edges,box):
  bounds_lo=edges.min(1);bounds_hi=edges.max(1)
  return edges[np.linalg.norm(np.maximum(0,np.maximum(bounds_lo-box[1],box[0]-bounds_hi)),axis=1)<best+.002]
 x=prune(segments(a),b[other]);y=prune(segments(other),b[a])
 if not len(x) or not len(y):return best
 v=y[None,:,1,:]-y[None,:,0,:]
 dot=lambda j,k:np.sum(j*k,axis=-1)
 cc=dot(v,v)
 for start in range(0,len(x),64):
  xx=x[start:start+64,None,:,:]
  u=xx[:,:,1,:]-xx[:,:,0,:];w=xx[:,:,0,:]-y[None,:,0,:]
  aa=dot(u,u);bb=dot(u,v);dd=dot(w,u);ee=dot(w,v)
  den=aa*cc-bb*bb;valid=den>1e-13
  den[~valid]=1
  m=(bb*ee-cc*dd)/den;n=(aa*ee-bb*dd)/den
  ok=valid&(m>0)&(m<1)&(n>0)&(n<1)
  if np.any(ok):best=min(best,np.linalg.norm((w+m[:,:,None]*u-n[:,:,None]*v)[ok],axis=-1).min())
 return best
records=[]
for k in (7,6,5,4):
 cup,cap=pair(k);v=pieces[cup]
 r=(v.min(0)+v.max(0))*.5
 # Determine physical depth axis and rear center from the wide flat back face.
 back=min((f for f in cup.data.polygons if len(f.vertices)>50),key=lambda f:(cup.matrix_world@f.center).y)
 pts=v[list(back.vertices)]
 pt=pts.mean(0);n=pt-r;n/=np.linalg.norm(n)
 assert n[1]<-.999 and np.ptp(pts@n)<.001
 print('unit axis',n.round(5),'rear mm',pt.round(3))
 hit=S.ray_cast(dg,Vector((pt+n*.003)*.001),Vector(n),distance=.2)
 sid=hit[4].name if hit[0] else None
 dist=np.linalg.norm(np.array(hit[1])*1000-pt) if hit[0] else None
 print('Back center ray first hit',sid,dist)
 assert hit[4] not in targets
 contacts=[]; near=[]
 for o,t in trees.items():
  if o in (cup,cap):continue
  for member in (cup,cap):
   lb=distance(b[o],b[member])
   if lb>63:continue
   if trees[member].overlap(t):contacts.append([member.name,o.name])
   # Both vertex-to-surface distances provide an upper bound
   q=pieces[member]
   d=min(t.find_nearest(x)[3] for x in q)
   if d>0:
    mask=np.all((pieces[o]>=b[member][0]-d)&(pieces[o]<=b[member][1]+d),axis=1)
    if np.any(mask):d=min(d,min(trees[member].find_nearest(x)[3] for x in pieces[o][mask]))
   near.append([d,member.name,o.name,lb])
 nearest=min(q for q in near if D.objects[q[2]] not in targets)
 for d,member_name,other_name,low in near:
  if D.objects[other_name] in targets or low>=nearest[0]:continue
  e=shorter(D.objects[member_name],nearest[0],D.objects[other_name])
  if e<nearest[0]:nearest=[e,member_name,other_name,low]
 print('contacts',contacts,'nearest structure',nearest)
 assert not contacts and nearest[0]>20.
 print('pair overlaps',len(trees[cup].overlap(trees[cap])))
 records.append(dict(cup=cup.name,head=cap.name,rear_mm=pt.tolist(),rear_axis=n.tolist(),first_surface=sid,axis_clearance_mm=dist,nearest_structure=nearest[2],nearest_gap_mm=nearest[0],external_intersections=contacts,nearest_vertex_distances_mm=sorted(near)[:12]))
(P/'clearance.json').write_text(json.dumps(records,indent=2,default=float),encoding='utf8')
