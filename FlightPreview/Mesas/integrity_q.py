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



print("Touchdown OK",flush=True)
from pathlib import Path
exec((Path(__file__).parent/'base.py').read_text(encoding='utf-8-sig'))
def trace():
 actions={}
 for a in D.actions:
  values=[]
  for l in a.layers:
   for sp in l.strips:
    for b in sp.channelbags:
     for fc in b.fcurves:values.append((fc.data_path,fc.array_index,[(k.co[:],k.interpolation) for k in fc.keyframe_points]))
  actions[a.name]=hashlib.sha256(str(values).encode()).hexdigest()
 return actions
def current():
 sc=bpy.context.scene
 return (sc.camera.name,sc.camera.data.name,sc.camera.parent.name,sc.frame_end,sc.render.fps,sc.unit_settings.scale_length)
def court():
 return {o.name:(len(o.data.vertices),len(o.data.polygons)) for o in bpy.data.collections['45 | Pilgrim court and Great Square'].objects}
def meshcheck():
 bpy.context.scene.frame_set(1)
 result={}
 for col in bpy.data.collections:
  if not col.name.startswith(('41 |','42 |','43 |','44 |','46 |','47 |','48 |','101 |','102 |','103 |','106 |','81 |','86 |','95 |','Flight | Kestrel','92 |','93 |')):continue
  h=hashlib.sha256()
  for o in sorted(col.all_objects,key=lambda o:o.name):
   if o.type!='MESH':continue
   h.update(str((o.name,[tuple(v) for v in o.matrix_world],[x.name if x else None for x in o.data.materials])).encode())
   for items,field,n,kind in [(o.data.vertices,'co',3,np.float32),(o.data.loops,'vertex_index',1,np.int32),(o.data.polygons,'material_index',1,np.int32)]:
    buf=np.empty(len(items)*n,kind);items.foreach_get(field,buf);h.update(buf.tobytes())
  result[col.name]=h.hexdigest()[:20]
 print(len(result))
 return result
a=trace();b=current();m=meshcheck()
bpy.ops.wm.open_mainfile(filepath=str(out/'Arrakis_Procession_Courts.blend'),use_scripts=False)
prev=trace()
print('Changed', [n for n in prev if a.get(n)!=prev[n]])
print('Added',set(a)-set(prev))
assert all(a.get(n)==prev[n] for n in prev)
assert b==current() and m==meshcheck()
print('PASS',len(prev),b,m)




