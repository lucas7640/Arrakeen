from pathlib import Path
import sys
exec((Path(__file__).parent/'base.py').read_text(encoding='utf-8-sig'))
from mathutils.bvhtree import BVHTree
assert s.frame_end==7200 and s.camera.name=='Passage | Pilot' and s.render.fps==24 and s.unit_settings.scale_length==1.5
assert dunehash()==json.loads((out/'six.json').read_text())
bpy.ops.file.report_missing_files()
# The crowd is instanced. Cover its complete volume in the check instead of copying millions of triangles.
crowd=D.collections['102 | Pilgrim gatherings']
count=sum(len(o.data.vertices) for o in crowd.objects)
print('Instanced crowd',count);assert count==378467
for o in crowd.objects:
 arr=np.empty(len(o.data.vertices)*3,np.float32);o.data.vertices.foreach_get('co',arr)
 p=(arr.reshape(-1,3)-np.array([X,Y,0]))*U
 assert (p.min(0)>[1610,-1680,.4]).all() and (p.max(0)<[2585,-380,10.43]).all()
 o.hide_viewport=True
track=(np.loadtxt(out/'formation.csv',delimiter=',',skiprows=1)[:,1:].reshape(-1,3)-np.array([X,Y,0]))*U
print("moving yard distance",np.linalg.norm(np.maximum(np.maximum(np.array([0,7520,0])-track,track-[50,9350,35]),0),axis=1).min())
g=np.linalg.norm(np.maximum(np.maximum(np.array([1609,-1681,0])-track,track-[2586,-379,13]),0),axis=1).min()
print('Margin to entire gathering volume after 16 m padding',g-16,flush=True);assert g>60
# Evaluate every editable placement, including instances absent from static mesh triangulation.
cells1=[];peak=0
for c in D.collections:
 if not c.name.startswith(('111 |','112 |')):continue
 for o in list(c.objects):
  assert not o.hide_render
  mo=next(nd for nd in o.modifiers[0].node_group.nodes if nd.bl_idname=='GeometryNodeObjectInfo').inputs['Object'].default_value
  arr=np.empty(len(o.data.vertices)*3,np.float32);o.data.vertices.foreach_get('co',arr)
  scales=np.empty_like(arr);o.data.attributes['Scale'].data.foreach_get('vector',scales);assert (scales==1).all()
  angles=np.empty_like(arr);o.data.attributes['Rotation'].data.foreach_get('vector',angles)
  assert (angles.reshape(-1,3)[:,:2]==0).all()
  rootxy=(arr.reshape(-1,3)-[X,Y,0])*U;assert (rootxy[:,2]==0).all()
  t=angles.reshape(-1,3)[:,2];C=np.cos(t);S=np.sin(t)
  vtx=np.array([v.co[:] for v in mo.data.vertices])*U
  assert np.max(abs(vtx[:,:2]),axis=0)[0]<21.1 and np.max(abs(vtx[:,1]))<17.1
  peak=max(peak,vtx[:,2].max())
  for u,v in [(-21,-17),(21,-17),(21,17),(-21,17)]:
   cells1.append(rootxy[:,:2]+np.column_stack([u*C-v*S,u*S+v*C]))
  o.hide_viewport=True
allq=np.vstack(cells1);radius=np.linalg.norm(allq,axis=1)
print("Apartment count",len(allq)//4,"extrema",allq.min(0),allq.max(0),"diameters",np.ptp(allq,axis=0),"radius",radius.max(),"roof",peak,flush=True)
assert radius.max()<CITY and peak<23
cloudgap=track[:,2].min()-peak-16
print("Minimum vertical allowance against every apartment",cloudgap);assert cloudgap>15
dg=bpy.context.evaluated_depsgraph_get()
fleet=D.collections['Flight | Kestrel'];rigs=[D.objects[n] for n in ['Kestrel | Camera follower','L1 | Formation','L2 | Formation']]
# BVH is assembled from evaluated triangles. A lateral swept mask culls distant geometry only.
flight=D.objects['Passage | Airframe']
def values(o,prop):
 ad=o.animation_data;cs=ad.action.layers[0].strips[0].channelbag(ad.action_slot).fcurves
 cols=[]
 for c in cs:
  if c.data_path!=prop:continue
  assert all(k.interpolation=='LINEAR' for k in c.keyframe_points)
  cols.append(np.array([c.evaluate(f) for f in range(1,N+1)]))
 return np.array(cols).T
centers=values(flight,'location');angles=values(flight,'rotation_euler')
step=np.max(np.linalg.norm(np.diff(centers,axis=0),axis=1));turn=np.max(abs(np.diff(angles,axis=0)).sum(axis=1))
heads=[values(o,'location') for o in rigs[1:]]
side=max(np.max(abs(np.diff(a,axis=0))) for a in heads)
motion=step+turn*19+side+.04
print('Max per frame motion bound BU',motion,step,turn,flush=True)
assert motion<10
def key(a):return tuple(np.floor(a[:2]/200).astype(int))
cells={key(p) for p in centers[::4]}
cells={ (a+x,b+y) for a,b in cells for x in range(-2,3) for y in range(-2,3)}
v=[];tri=[];where=[]
ship=D.collections['95 | Meridian - animated transport']
root=D.objects['Meridian | Landing controls']
allpts=np.array([root.matrix_world.inverted()@o.matrix_world@v.co for o in ship.all_objects if o.type=='MESH' for v in o.data.vertices])
low=allpts.min(0);high=allpts.max(0)
print('Transport dimensions',(high-low)*U,'local min max',low*U,high*U,flush=True)
assert abs((high-low)[1]*U-500)<.01
ad=root.animation_data;curves=ad.action.layers[0].strips[0].channelbag(ad.action_slot).fcurves
assert len(curves)==1 and curves[0].array_index==2 and curves[0].data_path=='location'
assert all(k.interpolation=='LINEAR' for k in curves[0].keyframe_points)
Z=values(root,'location')[:,0];assert np.max(np.diff(Z))<=.0001
dz=max(abs(np.diff(Z)));assert abs(Z[6791]*U-1.74)<.002
print('Ship descent step bound',dz*U,flush=True)
gap=np.full(3,1e8);closest=np.zeros(3);rot=root.rotation_euler.to_matrix().inverted();td=1e8

for o in s.objects:
 if o.users_collection[0].name.startswith(('111 |','112 |')) or o.name in crowd.objects or o.name in ship.all_objects or o.type!='MESH' or o.hide_render or o.name.startswith('Kit |') or o.name in fleet.all_objects or o.name.startswith('Sky shell'):continue
 ev=o.evaluated_get(dg);m=ev.data
 bounds=np.array([o.matrix_world@Vector(x) for x in ev.bound_box])
 lo=key(bounds.min(0));hi=key(bounds.max(0))
 if not any((a,b) in cells for a in range(lo[0],hi[0]+1) for b in range(lo[1],hi[1]+1)):continue
 start=len(v);v.extend([ev.matrix_world@pt.co for pt in m.vertices])
 tri.extend([tuple(start+i for i in t.vertices) for t in m.loop_triangles]);where.extend([o.name]*len(m.loop_triangles))
print('Triangles',len(tri),flush=True)
terrain=BVHTree.FromPolygons(v,tri,all_triangles=True);del v,tri
rad=0
for o in fleet.all_objects:
 if o.type!='MESH' or o.hide_render:continue
 ev=o.evaluated_get(dg);par=o.parent
 if par in rigs:
  T=par.matrix_world.inverted()@ev.matrix_world
  dist=max((T@Vector(v)).length for v in ev.bound_box)
 else:
  assert 'Hinge' in par.name and par.parent in rigs
  T=par.matrix_world.inverted()@ev.matrix_world
  dist=par.location.length+max((T@Vector(v)).length for v in ev.bound_box)
 rad=max(rad,dist)
print('Max enclosing radius',rad,flush=True);assert rad<6.5
clear=[1e9]*3;worst=[None]*3;dome=1e9;floor=1e9;eye=0;sep=1e9;actual_path=[]
# Local all-angle wing extents including pitch and yaw-independent body boxes.
allboxes=[[] for _ in rigs]
for o in fleet.all_objects:
 if o.type!='MESH' or o.hide_render:continue
 par=o.parent;ev=o.evaluated_get(dg)
 if par in rigs:
  allboxes[rigs.index(par)].extend([o.matrix_local@Vector(x) for x in ev.bound_box])
 else:
  for v0 in ev.bound_box:
   p=o.matrix_local@Vector(v0)
   # Euler XYZ, no Y component. Z is unaffected by roll about Z.
   for i in (-1,1):
    for j in (-1,1):
     allboxes[rigs.index(par.parent)].append(par.location+Vector((i*p.length,0,p.z+j*(abs(p.y)*.106+abs(p.z)*.006))))
for i,j in [(0,1),(1,2),(0,2)]:
 gaps=[]
 for a in (0,2):
  def interval(k):
   offset=rigs[k].location[a] if k else 0
   # Local Z roll of escorts transforms y into x. Include y from wings conservatively.
   b=allboxes[k];roll=abs(rigs[k].rotation_euler.z) if k else 0
   return min(p[a] for p in b)+offset-(.38 if roll and a==0 else .006),max(p[a] for p in b)+offset+(.38 if roll and a==0 else .006)
  x,y=interval(i);w,z=interval(j);gaps.append(max(x-z,w-y))
 assert max(gaps)>0
 print('All-pose gaps BU',i,j,gaps,flush=True)
# Check every new occupied site against flight using the same terrain BVH.
for f in range(1,N+1):
 s.frame_set(f);assert s.camera.name=='Passage | Pilot'
 p=[r.matrix_world.translation.copy() for r in rigs]
 base=root.matrix_world.translation.copy()
 assert abs(base.z-Z[f-1])<.001
 for j,a in enumerate(p):
  q=np.array(rot@(a-base))
  d=np.linalg.norm(np.maximum(np.maximum(low-q,q-high),0))
  if d<gap[j]:gap[j]=d;closest[j]=f
 td=min(td,R-(base-Vector((X,Y,-.04))).length*U-350)

 assert (p[0]-Vector(centers[f-1])).length<.016
 eye=max(eye,(s.camera.matrix_world.translation-p[0]).length)
 for j,a in enumerate(p):
  hit,_,idx,dist=terrain.find_nearest(a)
  if dist<clear[j]:clear[j]=dist;worst[j]=(f,where[idx])
  dome=min(dome,R-(a-Vector((X,Y,-.04))).length*U)
  floor=min(floor,a.z*U)
  for b in p[:j]:sep=min(sep,(a-b).length)
 actual_path.append([f,*[round(v,4) for xyz in p for v in xyz]])
 if f%1200==0:print('Frame',f,clear,worst,flush=True)
print('Entire box vs three carrier minima',gap*U,closest,'minus motion and envelope',(gap-motion-6.5-dz)*U,'dome ship',td,flush=True)
assert min(gap)>motion+6.5+dz and td>20
print('Minima metres',np.array(clear)*U,worst,'swept remainder metres',(min(clear)-6.5-motion)*U,'dome',dome,'floor',floor,'separation',sep,'eye',eye,flush=True)
assert min(clear)>6.5+motion and eye<.015 and dome>60 and floor>20
# Two wings can share the same bounding spheres. Test projected separation along carrier axes for all poses.
for i in range(10):
 s.frame_set(1+i);M=rigs[0].matrix_world.inverted()
 boxes=[[] for a in rigs]
 for o in fleet.all_objects:
  if o.type!='MESH' or o.hide_render:continue
  par=o.parent if o.parent in rigs else o.parent.parent
  T=M@o.matrix_world
  boxes[rigs.index(par)].extend([T@Vector(v) for v in o.bound_box])
 for j,k in [(0,1),(0,2),(1,2)]:
  # Local Z rotation and +/- .1 bob leave X and Z gaps invariant.
  diff=max(max(min(a[t] for a in boxes[j])-max(a[t] for a in boxes[k]),min(a[t] for a in boxes[k])-max(a[t] for a in boxes[j])) for t in [0,2])
  assert diff>0,(i,j,k,diff)
s.frame_set(1)
(out/'Spice121/formation.csv').write_text('frame,hero_x,hero_y,hero_z,port1_x,port1_y,port1_z,port2_x,port2_y,port2_z\n'+'\n'.join(','.join(map(str,r)) for r in actual_path))
o=D.objects['R2 | Continuous hull'].evaluated_get(dg)
print('Length', (max(v.co.z for v in o.data.vertices)-min(v.co.z for v in o.data.vertices))*U)
print('Dome radius',max((v.co-Vector((X,Y,-.04))).length for v in D.objects['Sky shell | 15 mi hemisphere'].data.vertices)*U)
print('City survey radius',D.objects['5 miles | 8046.72 m'].dimensions.x*U)
print('PASS')






