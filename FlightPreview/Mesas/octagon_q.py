# Preserve all four full landing discs. The rectangular flight deck becomes a chamfered runway field.
def island(b,m,x,y,w,d,cut,z,h):
 a=w/2;c=d/2
 loop=[(x+u,y+v) for u,v in [(-a+cut,-c),(a-cut,-c),(a,-c+cut),(a,c-cut),(a-cut,c),(-a+cut,c),(-a,c-cut),(-a,-c+cut)]]
 b.rings(m,[[(u,v,Z) for u,v in loop] for Z in [z,z+h]])
 return loop
def crop(o,select,n,c,ma=None):
 # all original pieces in the specified source meshes are independent eight-vertex cuboids
 v=np.empty(len(o.data.vertices)*3,np.float32);o.data.vertices.foreach_get('co',v)
 v=(v.reshape(-1,3)@np.array(o.matrix_world.to_3x3()).T+o.matrix_world.translation[:]-np.array(pos(0,0,0)))*U
 batch=Batch(c,n);p=v.reshape(-1,8,3)
 for box in p:
  if select(*box.mean(0)):batch.rings(ma or o.data.materials[0],[list(box[:4]),list(box[4:])])
 batch.flush()
# Old aprons, markings, immigration structures, garrison and parked vessels keep their positions.
b=Batch(portc,'Octagonal apron')
hide(D.objects['Flight pavement | Umber'])
island(b,pitch,4705,1660,2590,2520,105,-.08,.40)
old=D.objects['Flight pavement | Slate'];hide(old)
v=[unit(old.matrix_world@p.co) for p in old.data.vertices]
m=old.data.materials[0]
mesh(portc,'Prior pad stripes',v[8:],[tuple(i-8 for i in f.vertices) for f in old.data.polygons if min(f.vertices)>=8],m)
# Replace only the exchange hall strip at the two new satellite sites with a shorter hall.
for o in list(layer(52).objects):
 if o.name.endswith((' | Ivory',' | Red plaster',' | Amber lamps',' | Promenade')):
  if o.name.endswith((' | Ivory',' | Red plaster')):
   # Existing tapered towers share these two meshes. Select just the original hall cubes.
   import bmesh
   bm=bmesh.new();bm.from_mesh(o.data)
   drop=[v for v in bm.verts if 3780<unit(v.co)[0]<5690 and 1565<unit(v.co)[1]<1710]
   if drop:
    d=o.data.copy();new=obj(portc,'Perimeter services '+o.name,d);new.matrix_world=o.matrix_world
    bmesh.ops.delete(bm,geom=drop,context='VERTS');bm.to_mesh(d);d.update();hide(o)
   bm.free()
  else:hide(o)
cx,cy=4755,1655
poly=island(b,m,cx,cy,2050,2340,410,.32,.42)
# The main deck needs to support the complete circle at its diagonals.
for x,y in [(4250,1070),(5260,1070),(4250,2240),(5260,2240)]:
 assert abs(x-cx)+abs(y-cy)+450*sqrt(2)<1025+1170-410
for cut,w,d,ma,ht in [(411,2040,2330,guide,.78),(402,1995,2285,wood,.785)]:
 pts=[(cx+(u-cx)*w/2050,cy+(v-cy)*d/2340) for u,v in poly]
 b.line(ma,pts+[pts[0]],12,ht)
for xx in range(-3,4):
 x=cx+xx*124;b.box(wheat,x,cy,.74,116,127,19)
 b.box(salt,x,cy,19.74,117,129,1.56)
 b.box(honey,x,cy,21.3,80,85,7);b.box(guide,x,cy-64,8.6,93,1,3.45)
for j,(x,y) in enumerate([(cx,783),(5553,cy),(cx,2527),(3957,cy)]):
 r=138 if j%2 else 113
 for u,v in [(4250,1070),(5260,1070),(4250,2240),(5260,2240)]:
  assert hypot(x-u,y-v)>r+450
 b.drum(D.materials['Basin | Basalt'],x,y,.74,r,1,48)
 for f,ma in [(.93,guide),(.75,way),(.47,amber)]:b.tor(ma,x,y,1.765,f*r,5,48)
 for k in range(8):b.box(light,x+r*.86*cos(k*pi/4),y+r*.86*sin(k*pi/4),1.77,9,2,.32,k*pi/4)
loop=[(cx+u,cy+v) for u,v in [(-118,-176),(118,-176),(510,-92),(510,92),(118,176),(-118,176),(-510,92),(-510,-92)]]
for p,q in zip(loop,loop[1:]+loop[:1]):
 for i in range(101):
  x,y=np.array(p)+np.subtract(q,p)*i/100
  assert min(hypot(x-u,y-v) for u in (4250,5260) for v in (1070,2240))>473
for ma,width,z in [(pitch,46,.77),(way,32,.80),(guide,4,.814)]:b.line(ma,loop+[loop[0]],width,z)
b.flush()
b=Batch(portm,'Handcart exchange')
for y in [1458,1790]:
 market(b,3530,y,pi if y==1458 else 0,.51,5)
for x in [4455,4755,5055]:
 for side in [-1,1]:market(b,x,cy+side*85,pi if side<0 else 0,.74,5)
b.flush()
