from pathlib import Path
exec((Path(__file__).parent/'base.py').read_text(encoding='utf-8-sig'))
for o in D.collections['102 | Pilgrim gatherings'].objects:o.hide_viewport=True
for c in D.collections:
 if c.name.startswith(('111 |','112 |')):
  for o in list(c.objects):o.hide_viewport=True
root=D.objects['Meridian | Landing controls'];ship=D.collections['95 | Meridian - animated transport']
ad=root.animation_data;curve=ad.action.layers[0].strips[0].channelbag(ad.action_slot).fcurves[0]
touch=int(curve.keyframe_points[-2].co.x);print('Touchdown',touch)
s.frame_set(touch)
dg=bpy.context.evaluated_depsgraph_get()
def points(o):
 a=np.empty(len(o.data.vertices)*3,np.float32);o.data.vertices.foreach_get('co',a)
 return (a.reshape(-1,3)@np.array(o.matrix_world.to_3x3()).T+np.array(o.matrix_world.translation)-np.array(pos(0,0,0)))*U
center=np.array(unit(root.matrix_world.translation))[:2];print('Site',center)
# From above the whole descent column, cull by triangle bounds. Foot boxes clear painted rings.
pts=np.vstack([points(o) for o in ship.all_objects if o.type=='MESH'])
radius=np.max(np.linalg.norm(pts[:,:2]-center,axis=1))
print('Max projected radius',radius,'margin inside inscribed pad',450*cos(pi/80)-radius)
assert radius<300 and abs(pts[:,2].min()-1.74)<.002
# Clear obstacles within the cylinder, excluding the thin coplanar landing markings.
for o in s.objects:
 if o.type!='MESH' or o.hide_render or o.hide_viewport or o.name in ship.all_objects or o.name.startswith(('Kit |','Sky shell')) or o.name in D.collections['Flight | Kestrel'].all_objects:continue
 v=points(o)
 if not len(v) or v[:,2].max()<1.80:continue
 if np.any(v[:,:2].min(0)>center+radius) or np.any(v[:,:2].max(0)<center-radius):continue
 tri=np.empty(3*len(o.data.loop_triangles),np.int32);o.data.loop_triangles.foreach_get('vertices',tri)
 if len(tri)==0:continue
 t=v[tri.reshape(-1,3)];t=t[t[:,:,2].max(1)>1.80]
 d=np.linalg.norm(np.maximum(np.maximum(t[:,:,:2].min(1)-center,center-t[:,:,:2].max(1)),0),axis=1)
 if np.any(d<radius):print('Investigate',o.name,d.min())
 assert not np.any(d<radius)
# all four soles must be between the 82 and 231 m rings, clear of every painted line
foot=[]
for o in D.collections['98 | Landing feet'].objects:
 v=points(o);v=v[v[:,2]<1.742]
 if len(v):
  assert len(v)==4
  c=v.mean(0);r=np.linalg.norm(c[:2]-center);extent=np.linalg.norm(v-c,axis=1).max()
  assert r-extent>86 and r+extent<226
  foot.extend([c,*v]);print(o.name,r-extent,r+extent)
assert len(foot)==20
for f in [touch-84,touch-24,touch,touch+20]:
 s.frame_set(f)
 z=unit(root.matrix_world.translation)[2]
 for x,y,_ in foot:
  o=D.objects["Flight pavement | Basalt"];h,p,n,i=o.ray_cast(Vector(pos(x,y,1.5)),Vector((0,0,1)),distance=.3/U)
  assert h and o.name=='Flight pavement | Basalt' and abs(p.z*U-1.74)<.002,(o,x,y,p)
 print('feet gap',f,z-p.z*U)
 if f>=touch:assert abs(z-p.z*U)<.002
s.frame_set(1)




for length in [350,500]:
 r=radius*length/500
 print(length,'m proportional envelope, radial clearance',450*cos(pi/80)-r)
print('PASS')

for o in layer42 if False else D.objects:
 if not o.name.startswith('Concealed track') or not o.animation_data:continue
 ad=o.animation_data
 print(o.name,[v.co[:] for c in ad.action.layers[0].strips[0].channelbag(ad.action_slot).fcurves for v in c.keyframe_points])
for f in [1,4400,5200,7200]:
 s.frame_set(f)
 for side in ['West','East']:
  o=D.objects[side+' leaf | Cedar']
  pts=points(o);print(f,side,np.round(np.array([min(pts@np.array([cos(pi/18),sin(pi/18),0])),max(pts@np.array([cos(pi/18),sin(pi/18),0])),min(pts[:,2]),max(pts[:,2])]),2))

