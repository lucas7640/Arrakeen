import bmesh
from mathutils.bvhtree import BVHTree
def clean():
 for ob,ranges in retire.items():
  mesh=ob.data
  assert mesh.users==1
  kill=np.zeros(len(mesh.vertices),bool)
  for start,end in ranges:kill[start:end]=True
  if kill.all():
   D.objects.remove(ob,do_unlink=True)
   continue
  bm=bmesh.new();bm.from_mesh(mesh)
  bm.verts.ensure_lookup_table()
  bmesh.ops.delete(bm,geom=[bm.verts[int(i)] for i in np.where(kill)[0]],context='VERTS')
  bm.to_mesh(mesh);bm.free();mesh.update()
  assert len(mesh.vertices)==(~kill).sum()
  assert not mesh.validate()
def group(name,parent=None):
 c=D.collections.new(name);(parent or s.collection).children.link(c);return c
new=[]
def emit(b):
 points=[];faces=[];mi=[];mats=[]
 for m,(vs,fs) in b.b.items():
  if not vs:continue
  k=len(points);points.extend(vs);faces.extend([tuple(i+k for i in f) for f in fs])
  mi.extend([len(mats)]*len(fs));mats.append(m)
 if not points:return
 me=D.meshes.new(b.n);me.from_pydata([pos(*p) for p in points],[],faces)
 for m in mats:me.materials.append(m)
 me.polygons.foreach_set('material_index',np.asarray(mi,dtype=np.int32))
 assert not me.validate(verbose=True),b.n
 me.update()
 ob=D.objects.new(b.n,me);b.c.objects.link(ob);new.append(ob);return ob
def tree(ob):
 return BVHTree.FromPolygons(verts(ob),[p.vertices[:] for p in ob.data.polygons])
def foundry():
 global clay,red,umber
 clay=D.materials['ARR19 • Foundry | Pale casting'];umber=D.materials['ARR19 • Foundry | Silt'];red=D.materials['ARR19 • Foundry | Fired aggregate']
