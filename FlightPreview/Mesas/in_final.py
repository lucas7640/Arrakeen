from pathlib import Path
exec((Path(__file__).parent/'base.py').read_text(encoding='utf-8-sig'))
from mathutils import Matrix
import bmesh
assert Path(D.filepath).resolve()==(out/'Inland/Before.blend').resolve() and s.unit_settings.scale_length==U
assert hashlib.sha256(Path(D.filepath).read_bytes()).hexdigest().startswith('dee1897cf606e9a4')
def layer(i):return next(c for c in D.collections if c.name.startswith(str(i)+' |'))
q=json.loads((out/'Inland/layout.json').read_text())
new=group('130 | Inland approach')
roads=group('131 | Stone avenues',new); fort=group('132 | East gate barracks',new);stalls=group('133 | Approach souks',new)
for key,role in zip('wheat wall clay way pitch salt honey wood linen amber light guide gold green'.split(),['Dust limestone','Pale dune plaster','Ochre','Waystone','Umber paving','Chalk coping','Warm adobe','Palm lattice','Flax screens','Saffron lining','Niche lamp','Sun path','Gold inlay','Fremen green']):globals()[key]=D.materials['Basin | '+role]
shift=Matrix.Translation((750/U,2250/U,0))
for k in [41,42,43,44,46,47,48,101,102,103,105]:
 for o in list(layer(k).objects):
  if o.type!='MESH' or o.hide_render:continue
  if k==105 and (not o.name.startswith('Temple approach') or o.name.endswith('Ivory')):hide(o);continue
  o.data.transform(shift);o.data.update()
for o in list(layer(104).objects):hide(o)
for o in list(layer(116).objects):
 if o.name.startswith('Pilgrim boulevard'):hide(o)
for k in [81,82,83,84,85,114,115,117,120,121]:
 for o in list(layer(k).objects):
  if o.type!='MESH' or o.hide_render or o.name.startswith('Resident'):continue
  bm=bmesh.new();bm.from_mesh(o.data)
  def trim(v):
   x,y,z=unit(v.co)
   return (-1810<x<3190 and -7400<y<-1150) or ((-160<x<828 and -7710<y<-7380) or abs(x)<145 and y<-7720)
  drop=[v for v in bm.verts if trim(v)]
  if drop:bmesh.ops.delete(bm,geom=drop,context='VERTS');bm.to_mesh(o.data);o.data.update()
  bm.free()
# New sites reuse the saved apartment source objects. Rebuild only placement points.
pools=defaultdict(list)
for x,y,t,i in q['lots']:pools[(111 if abs(x-2010)<700 or y<-6100 or abs(x)<440 else 112,i)].append((x,y,t))
for k in [111,112]:
 for o in list(layer(k).objects):
  mo=next(a for a in o.modifiers[0].node_group.nodes if a.bl_idname=='GeometryNodeObjectInfo').inputs['Object'].default_value
  idx=int(mo.name.split(' | ')[-1])-1
  a=o.data;v=np.empty(len(a.vertices)*3,np.float32);a.vertices.foreach_get('co',v);xy=(v.reshape(-1,3)-[X,Y,0])*U
  t=np.empty_like(v);a.attributes['Rotation'].data.foreach_get('vector',t)
  pts=[(x,y,ang) for (x,y,_),ang in zip(xy,t.reshape(-1,3)[:,2]) if not (-1810<x<3190 and -7400<y<-1150 or (-160<x<828 and -7710<y<-7380) or abs(x)<166 and y<-7700)]
  pts+=pools[k,idx]
  d=D.meshes.new('Inland '+o.name);d.from_pydata([pos(x,y,0) for x,y,_ in pts],[],[])
  for key,vals in [('Rotation',[(0,0,t) for _,_,t in pts]),('Scale',[(1,1,1)]*len(pts))]:
   att=d.attributes.new(key,'FLOAT_VECTOR','POINT');att.data.foreach_set('vector',np.array(vals,np.float32).ravel())
  d.update();o.data=d
o=layer(111);o['Inland module count']=len(q['lots'])
b=Batch(roads,'Inland roads')
for i,(p,w) in enumerate(q['roads']+[[[(0,-8031),(0,-7890),(0,-7680)],34]]):
 z=.12 if i in (0,len(q['roads'])) else .066+i*.00048
 b.line(pitch,p,w,z);b.line(way,p,w*.86,z+.006)
 if w>=38 or i==len(q['roads']):
  b.line(wall,p,w*.58,z+.013);b.line(guide,p,w*.105,z+.018)
for x,y in [(0,-7680),q['roads'][0][0][31]]:
 b.drum(way,x,y,-.07,37,.212,24);b.tor(guide,x,y,.15,29,2,24)
b.flush()
def market(b,x,y,t,z=0,n=6):
 def at(u,v):return x+u*cos(t)-v*sin(t),y+u*sin(t)+v*cos(t)
 def box(m,u,v,l,w,d,h):b.box(m,*at(u,v),z+l,w,d,h,t)
 box(pitch,0,0,-.09,n*7+5,20,.21)
 box(wheat,0,0,.12,n*7+3,18,.04)
 for j in range(n):
  u=(j-(n-1)*.5)*7
  box(honey,u,4.5,.16,6.9,7,4.6)
  box(salt,u,4.5,4.76,7,7.8,.36)
  box(wood,u,.9,.16,5.3,.21,3.6)
  box(way,u,-2,.16,5.3,1.65,1.08)
  box(wood,u,-2,1.24,5.58,1.87,.19)
  col=[amber,linen,D.materials['Basin | Red plaster'],linen,wood][j%5]
  box(col,u,-2.72,4.1,6.95,9.6,.26)
  box(col,u,-7.42,3.4,6.95,.16,.76)
  for side in [-1,1]:
   box(wood,u+side*3.19,-6.87,.16,.19,.19,3.95)
   box(light,u+side*2.91,-6.85,3.16,.29,.36,.42)
   box(gold,u+side*1.39,-2,1.43,1.4,.83,.34)

b=Batch(stalls,'Inland traders')
for x,y,t in q['markets']:market(b,x,y,t)
b.flush()
# Low fortified barracks on the right of the approach. Clear the flying lane.
b=Batch(fort,'South watch')
red=D.materials['Basin | Red plaster']
b.box(pitch,89,-7909,-.08,118,236,.28)
for y in [-8008,-7828]:
 b.box(honey,87,y,.2,113,7,9)
 for x in (48,130):
  b.drum(red,x,y,.2,11,16,8);b.drum(wheat,x,y,16.2,12,2,8);b.drum(wood,x,y,18.2,8,3.9,8);b.drum(salt,x,y,22.1,10,1.1,8)
  b.box(gold,x,y,23.2,.36,.36,8);b.box(green,x+3.6,y,27.2,7,.21,4)
for sign in [-1,1]:
 b.box(honey,35,-7918+sign*56,.2,7,68,8)
 for j in range(6):
  b.box(wheat,35,-7918+sign*(26+j*12),8.2,7.3,6,1.4)
for y in (-7976,-7945,-7877,-7849):
 b.box(red,103,y,.2,70,24,9);b.box(salt,103,y,9.2,72,25,1);b.box(honey,108,y,10.2,48,18,4.2)
 for j in range(6):b.box(wood,67.7,y-9+3.5*j,1.3,.9,1.6,5.7)
for x in [-1,1]:
 for j in range(3):
  b.box(red,26*x,-7962+j*55,.01,7,11,12)
  b.box(salt,26*x,-7962+j*55,12,8,12,1)
  b.box(green,26*x,-7967.6+j*55,4,4,.2,7)
b.flush()
D.texts['START HERE.txt'].write('\\nInland study. Collections 130–133 hold new roads, gate barracks and markets. Placement points are in 111 and 112. The temple precinct has moved 750 m east and 2250 m north. Restore the previous arrangement from Sunward Gate.\\n')
dest=out/'Arrakis_Inland_Gate.blend'
assert not dest.exists()
s.frame_set(1);bpy.ops.wm.save_as_mainfile(filepath=str(dest),copy=True,compress=True)

