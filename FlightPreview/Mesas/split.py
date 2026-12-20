from pathlib import Path
exec((Path(__file__).parent/'base.py').read_text(encoding='utf-8-sig'))
exec((out/'bz_map.py').read_text(encoding='utf-8-sig'))
def layer(k):return next(c for c in D.collections if c.name.startswith(str(k)+' |'))
from mathutils import Matrix
import bmesh
assert Path(D.filepath).resolve()==(out/'Crown/Before.blend').resolve()
root=group('150 | Split Octagon')
deck=group('151 | Opposing arc pads',root);axis=group('152 | Passenger crossing',root);cargo=group('153 | Outer freight',root);shops=group('154 | Customs arcade',root)
sand,lime,earth,wood,cream,red,dark,awn,amber,road,guide,lamp,brown,slate,rock=[D.materials['Basin | '+x] for x in ['Pale dune plaster','Dust limestone','Warm adobe','Palm lattice','Chalk coping','Red plaster','Door shadow','Flax screens','Saffron lining','Waystone','Sun path','Niche lamp','Umber paving','Slate','Basalt']]
for o in list(layer(118).objects):
 if o.name.startswith('Octagonal apron'):hide(o)
for o in list(layer(119).objects):hide(o)
# retain both large berths on the south apron, including the animated landing
for o in list(layer(51).objects)+[D.objects['Prior pad stripes']]:
 if o.hide_render:continue
 bm=bmesh.new();bm.from_mesh(o.data)
 bmesh.ops.delete(bm,geom=[v for v in bm.verts if unit(v.co)[1]>1540],context='VERTS')
 bm.to_mesh(o.data);o.data.update();bm.free()
b=Batch(cargo,'Freight')
b.box(brown,4705,1660,-.08,2590,2520,.4)
b.box(slate,4755,1040,.32,2050,1030,.42)
for y in (550,1544):b.box(amber,4755,y,.74,2040,8,.04)
for x in (3750,5760):b.box(amber,x,1040,.74,9,984,.04)
b.line(wood,[(5800,1510),(5890,1580),(5890,2770),(5690,2820)],49,.35)
for j in range(24):b.box(cream,5890,1590+j*50,.35,4,24,.05)
b.flush()
b=Batch(deck,'Concourse')
cx,cy=4755,2180
def octa(w,d,c):return [(cx+u,cy+v) for u,v in [(-w+c,-d),(w-c,-d),(w,-d+c),(w,d-c),(w-c,d),(-w+c,d),(-w,d-c),(-w,-d+c)]]
poly=octa(967,665,319)
b.rings(slate,[[(x,y,z) for x,y in poly] for z in (.32,.74)])
for size,ma,wid in [(11,cream,13),(39,amber,6)]:
 p=octa(967-size,665-size,319-size*.6);b.line(ma,p+[p[0]],wid,.76)
pads=[(4165,1830,163),(4755,1760,181),(5345,1830,163),(4165,2398,210),(4755,2490,345),(5345,2398,210)]
for j,(x,y,r) in enumerate(pads):
 for X1,Y1,R1 in pads[:j]+[(4250,1070,450),(5260,1070,450)]:assert hypot(x-X1,y-Y1)>r+R1+10
 assert abs(x-cx)+abs(y-cy)+r*sqrt(2)<967+665-319 and abs(y-cy)+r<=665
 assert abs(y-2070)>r+60
 b.drum(rock,x,y,.74,r,1,64)
 for f,m in [(.97,cream),(.91,amber),(.58,slate)]:b.tor(m,x,y,1.77,r*f,6.5,64)
 a=atan2(2070-y,cx-x)
 b.box(guide,x+.53*r*cos(a),y+.53*r*sin(a),1.77,.83*r,10,.05,a)
 for i in range(16):
  t=i*tau/16;b.box(lamp,x+r*.86*cos(t),y+r*.86*sin(t),1.755,7,3,.12,t)
b.flush()
for o in list(layer(53).objects):
 if o.name.startswith('Guild | 3'):
  o.data.transform(Matrix.Translation(Vector(pos(4755,2490,0)))@Matrix.Rotation(pi/2,4,'Z')@Matrix.Translation(-Vector(pos(5260,2240,0))))
  o.data.update()
b=Batch(axis,'Customs spine')
for m,w,z in [(brown,111,.816),(sand,86,.834),(amber,24,.848),(cream,10,.856)]:b.line(m,[(3792,2070),(5717,2070)],w,z)
for side in (-1,1):
 b.box(earth,4755,2070+side*52,.743,1900,4,4)
 for j in range(30):
  b.box(cream,3840+j*63,2070+side*44,.834,7,6,12)
  b.box(guide,3840+j*63,2070+side*44,12.83,7,6,1.2)
 for j in range(6):
  b.box(wood,3970+308*j,2070+side*33,14,244,23,2)
  for dx in (-111,111):b.box(sand,3970+308*j+dx,2070+side*31,.83,5,6,13.2)
# Piecewise graded path from the public customs square
for m,w,dz in [(sand,33,0),(amber,9,.014)]:
 for x,y,z,X1,Y1,Z in [(3410,1610,.545,3753,1610,.55),(3753,1610,.55,3753,2070,.6),(3753,2070,.60,3792,2070,.852)]:
  dx,dy=(0,w/2) if x!=X1 else (-w/2,0)
  vv,ff=b.b[m];k=len(vv);vv.extend([(x-dx,y-dy,z+dz),(X1-dx,Y1-dy,Z+dz),(X1+dx,Y1+dy,Z+dz),(x+dx,y+dy,z+dz)]);ff.append((k,k+1,k+2,k+3))
b.flush()
b=Batch(shops,'Customs bazaar')
for y,sg in [(1452,1),(1772,-1)]:
 for i in range(9):
  x=3439+i*22
  b.box(earth,x,y,.51,21.95,16,5);b.box([cream,amber,red][i%3],x,y+sg*6,5.5,22,27,.67)
  b.box(lime,x,y+sg*11,.51,17,2,1.25)
  for dx in (-9,9):b.box(wood,x+dx,y+sg*16,.51,.64,.64,5)
  if i%3:b.box(sand,x,y,6.17,21,15,5.5)
b.flush()
# A second, shorter west compound under the same gate axis
west=group('155 | West gate barracks',root)
for o in list(layer(132).objects):
 cp=o.copy();cp.data=o.data.copy();west.objects.link(cp)
 bm=bmesh.new();bm.from_mesh(cp.data);bmesh.ops.delete(bm,geom=[v for v in bm.verts if unit(v.co)[0]<29],context='VERTS')
 for v in bm.verts:
  x,y,z=unit(v.co);v.co=pos(-x, -7909+(y+7909)*.88,z*.92)
 bmesh.ops.reverse_faces(bm,faces=list(bm.faces));bm.to_mesh(cp.data);cp.data.update();bm.free()
dest=out/'Arrakis_Split_Octagon.blend';assert not dest.exists()
s.frame_set(1);bpy.ops.wm.save_as_mainfile(filepath=str(dest),copy=True,compress=True)
