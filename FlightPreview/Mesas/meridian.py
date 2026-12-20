from pathlib import Path
exec((Path(__file__).parent/'base.py').read_text(encoding='utf-8-sig'))
exec((out/'bz_map.py').read_text(encoding='utf-8-sig'))
def layer(k):return next(c for c in D.collections if c.name.startswith(str(k)+' |'))
import bmesh
from mathutils import Matrix
dest=out/'Arrakis_Meridian.blend'
assert not dest.exists() and Path(D.filepath).resolve()==(out/'Meridian/Before.blend').resolve()
root=group('180 | Meridian • regular port and centred Keep')
deck=group('181 | Six berth regular octagon',root)
sand,lime,earth,wood,cream,red,dark,awn,amber,road,guide,lamp,brown,slate,rock=[D.materials['Basin | '+x] for x in ['Pale dune plaster','Dust limestone','Warm adobe','Palm lattice','Chalk coping','Red plaster','Door shadow','Flax screens','Saffron lining','Waystone','Sun path','Niche lamp','Umber paving','Slate','Basalt']]
for o in layer(151).objects:hide(o)
for o in layer(153).objects:
 if o.name.endswith(('Umber paving','Slate')):o.data.materials[0]=D.materials['Basin | Drifting sand']
b=Batch(deck,'Walk foundations')
for x in [3930,5580]:b.box(lime,x,2070,.32,341,112,.481)
b.flush()
b=Batch(deck,'Concourse')
cx,cy=4755,2220
def octa(w,d,c):return [(cx+u,cy+v) for u,v in [(-w+c,-d),(w-c,-d),(w,-d+c),(w,d-c),(w-c,d),(-w+c,d),(-w,d-c),(-w,-d+c)]]
poly=octa(675,675,675*(2-sqrt(2)))
b.rings(slate,[[(x,y,z) for x,y in poly] for z in (.32,.751)])
for size,ma,wid in [(11,cream,13),(39,amber,6)]:
 p=octa(675-size,675-size,(675-size)*(2-sqrt(2)));b.line(ma,p+[p[0]],wid,.76)
pads=[(4360,1880,119),(4755,1805,192),(5150,1880,119),(4265,2340,132),(4755,2490,345),(5245,2340,132)]
for j,(x,y,r) in enumerate(pads):
 for X1,Y1,R1 in pads[:j]+[(4250,1070,450),(5260,1070,450)]:assert hypot(x-X1,y-Y1)>r+R1+10
 assert abs(x-cx)+abs(y-cy)+r*sqrt(2)<675*sqrt(2) and max(abs(y-cy),abs(x-cx))+r<=675
 assert abs(y-2070)>r+49
 b.drum(rock,x,y,.74,r,1,64)
 for f,m in [(.97,cream),(.91,amber),(.58,slate)]:b.tor(m,x,y,1.77,r*f,6.5,64)
 a=atan2(2070-y,cx-x)
 b.box(guide,x+.53*r*cos(a),y+.53*r*sin(a),1.77,.83*r,10,.05,a)
 for i in range(16):
  t=i*tau/16;b.box(lamp,x+r*.86*cos(t),y+r*.86*sin(t),1.755,7,3,.12,t)
b.flush()

for o in layer(114).objects:
 bm=bmesh.new();bm.from_mesh(o.data)
 drop=[v for v in bm.verts if v.co.z*U>.078 or v.co.z<0]
 print('Dropped hub verts',o.name,len(drop))
 if drop:bmesh.ops.delete(bm,geom=drop,context='VERTS')
 bm.to_mesh(o.data);o.data.update();bm.free()
C=cos(pi/18);S=sin(pi/18)
def uv(x,y):return C*x+S*y,-S*x+C*y
def xy(x,y):return C*x-S*y,S*x+C*y
A=Matrix.Rotation(-pi/18,4,'Z')@Matrix.Translation(-Vector(pos(0,0,0)))
for k in [41,103,165]:
 for o in layer(k).objects:
  if o.type!='MESH' or o.hide_render:continue
  bm=bmesh.new();bm.from_mesh(o.data)
  bm.transform(Matrix.Translation((-76.75/U,0,0))@A)
  for v in bm.verts:
   if abs(v.co.x)<.003:v.co.x=0
  bmesh.ops.bisect_plane(bm,geom=list(bm.verts)+list(bm.edges)+list(bm.faces),dist=.001,plane_co=(0,0,0),plane_no=(1,0,0),clear_inner=True)
  for v in bm.verts:
   if abs(v.co.x)<.003:v.co.x=0
  bmesh.ops.mirror(bm,geom=list(bm.verts)+list(bm.edges)+list(bm.faces),matrix=Matrix.Identity(4),axis='X',merge_dist=.0003)
  bm.transform(A.inverted());bm.normal_update();bm.to_mesh(o.data);bm.free();o.data.update()
D.objects['Keep door axis'].location-=Vector((C*76.75/U,S*76.75/U,0))
def shift(x,y):
 u,v=uv(x,y);return xy(u-76.75*max(0,min(1,(v+1520)/230))*max(0,min(1,(380-abs(u-76.75))/235)),v)
for o in layer(161).objects:
 for v in o.data.vertices:
  x,y,z=unit(v.co);v.co=pos(*shift(x,y),z)
 o.data.update()
a=json.loads((out/'Crown/layout.json').read_text())
for path,w in a['roads']:
 for i,(x,y) in enumerate(path):path[i]=shift(x,y)
(out/'Meridian/layout.json').write_text(json.dumps(a))
D.texts['START HERE.txt'].write('\nMeridian. 181 replaces hidden layer 151. Paired Keep wings in 41, 103 and 165. Re-aligned approach 161. Open junctions 114. Original preserved in Meridian/Before.blend.\n')
s.frame_set(1)
bpy.ops.wm.save_as_mainfile(filepath=str(dest),copy=True,compress=True)
