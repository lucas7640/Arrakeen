import bpy,hashlib,json,sys
from pathlib import Path
from mathutils import Vector
from array import array
D=bpy.data;s=bpy.context.scene;out=Path(__file__).parent
names=['Camera','Light','Near Desert','Far Desert','Shield Wall','Sphere']
def matrix(o):return [round(x,6) for row in o.matrix_world for x in row]
def digest(m):
 h=hashlib.sha256()
 for data,field,n,t in [(m.vertices,'co',3,'f'),(m.edges,'vertices',2,'i'),(m.loops,'vertex_index',1,'i'),(m.polygons,'loop_start',1,'i')]:
  a=array(t,[0])*(len(data)*n);data.foreach_get(field,a);h.update(a)
 return h.hexdigest()
dg=bpy.context.evaluated_depsgraph_get()
def record(o):
 a=[matrix(o),o.data.name,[m.name for m in o.modifiers],o.hide_render,o.hide_get(),[c.name for c in o.users_collection]]
 if o.type=='MESH':a.extend([digest(o.data),digest(o.evaluated_get(dg).data)])
 return a
c=s.camera
base={n:record(D.objects[n]) for n in names}
base['shot']=[s.frame_start,s.frame_end,s.frame_current,c.name,c.data.lens,c.data.clip_start,c.data.clip_end,s.render.engine,s.render.resolution_x,s.render.resolution_y,len(D.actions),[l.filepath for l in D.libraries]]
ref=out/'baseline.json'
if len(s.objects)==6:
 assert not ref.exists();ref.write_text(json.dumps(base))
else:
 old=json.loads(ref.read_text())
 assert old==base,[k for k in base if old[k]!=base[k]]
 print('Original meshes, evaluated surfaces, transforms, shot, paths match')
 for o in s.objects:
  if 'Barchan' in o.name or 'Dike |' in o.name:
   terrain=D.objects['Near Desert' if o.name.startswith('Near') else 'Far Desert'].evaluated_get(dg)
   dz=[]
   for j,v in enumerate(o.data.vertices):
    x,y,z=v.co;hit,p,_,_=terrain.ray_cast((x,y-terrain.location.y,20),(0,0,-1))
    assert hit
    dz.append(z-p.z)
    if 'Barchan' in o.name and (j%85 in [0,84] or j//85 in [0,112]):assert dz[-1]<0
   assert min(dz)<0<max(dz)
   print(o.name,'exposed vertices',sum(d>0 for d in dz),'/',len(dz))
print('objects',len(s.objects))
if len(s.objects)>14:
 import math
 from mathutils import Matrix
 from bpy_extras.object_utils import world_to_camera_view
 rig=D.objects['Kestrel | Camera follower']
 assert not c.constraints and not c.animation_data and len([o for o in s.objects if o.type=='CAMERA'])==1
 glance=D.objects.new('Temporary left',D.cameras.new('Temporary left'));s.collection.objects.link(glance);glance.data.lens=28
 for frame in (1,80,145,240):
  s.frame_set(frame)
  glance.matrix_world=c.matrix_world@Matrix.Rotation(math.radians(65),4,'Y')
  bpy.context.view_layer.update()
  assert matrix(rig)==matrix(c)==old['Camera'][0]
  inv=c.matrix_world.inverted()
  poses=[inv@D.objects[l+' | Formation'].matrix_world.translation for l in ['L1','L2']]
  assert all((a-Vector(b)).length<.0001 for a,b in zip(poses,[(-7.2,-.23,-2.65),(-10.8,1.46,-8.65)]))
  margin=99;front=0
  terrain=D.objects['Near Desert'].evaluated_get(dg)
  for o in D.collections['Flight | Kestrel'].all_objects:
   if o.type!='MESH':continue
   for v in o.data.vertices:
    p=o.matrix_world@v.co
    hit,q,_,_=terrain.ray_cast((p.x,p.y,20),(0,0,-1))
    assert hit; margin=min(margin,p.z-q.z)
    if o.name.startswith(('L1','L2')):
     x,y,z=world_to_camera_view(s,glance,p)
     assert 0<x<1 and 0<y<1 and z>0,(o.name,x,y,z)
     assert (inv@p).x<-.36*abs((inv@p).z)
    else:
     x,y,z=world_to_camera_view(s,c,p)
     if z>0 and 0<x<1 and 0<y<1:
      assert z>c.data.clip_start and o not in list(D.collections['04 | Wing hinges'].objects)
      if not o.name.startswith('Glazing'):assert not (.19<x<.81 and .24<y<.94),(o.name,x,y)
      front+=1
  assert margin>.1
  print(frame,'pilot clear | formation distance',round((poses[0]-poses[1]).length,4),'| min base clearance',round(margin,4),'| forward vertices',front)
 # Isolated motion test. No changes saved.
 if Path(D.filepath).name=='Arrakis.blend':
  print('Read-only project verification complete')
 else:
  c.location.x+=1.2;c.rotation_euler.z+=.1;bpy.context.view_layer.update()
  assert matrix(c)==matrix(rig)
  print('Temporary motion follow passed')
