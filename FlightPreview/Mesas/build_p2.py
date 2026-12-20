from pathlib import Path
exec((Path(__file__).parent/'base.py').read_text(encoding='utf-8-sig'))
import bmesh
assert Path(D.filepath).resolve()==(out/'Procession/Before.blend').resolve()
assert hashlib.sha256(Path(D.filepath).read_bytes()).hexdigest().upper()=='7F507869FBFEA5F8076DD9F13A84047D6DD970D855659132A4AEDA59701E2AF5'
output_blend=out/'Arrakis_Procession_Courts.blend'
assert not output_blend.exists()
def use(n):exec((out/(n+'.py')).read_text(encoding='utf-8-sig'),globals())
def layer(k):return next(c for c in D.collections if c.name.startswith(str(k)+' |'))
sky,ice,royal,emerald,gold,red,grey,silver,slate=sorted([m for m in D.materials if m.name.startswith('Palette |')],key=lambda m:m.name)
ivory,clay,black,lit,cyan,cedar,linen,earth,rose=[D.materials['Basin | '+q] for q in ['Ivory','Ochre','Basalt','Amber lamps','Port beacons','Cedar','Lime wash','Sun-dried earth','Red plaster']]
review=group('100 | Procession study')
square=group('101 | Long court and gates',review)
people=group('102 | Pilgrim gatherings',review)
paul=group('103 | Castle flights and angled piers',review)
homes=group('104 | Neighbourhood infill',review)
ways=group('105 | Processional paths',review)
def remove_area(o,match):
 bm=bmesh.new();bm.from_mesh(o.data)
 cut=[v for v in bm.verts if match(*unit(v.co))]
 if cut:bmesh.ops.delete(bm,geom=cut,context='VERTS')
 bm.to_mesh(o.data);bm.free();o.data.update()
 return len(cut)
for o in list(layer(45).objects):D.objects.remove(o,do_unlink=True)
layer(45).name='45 | Court replaced in 101'
for o in list(layer(46).objects):remove_area(o,lambda x,y,z:y<-5550)
# Keep the porch and walkout, lightly taper the tower above the lower floors.
for o in layer(44).objects:
 if o.type!='MESH':continue
 for v in o.data.vertices:
  x,y,z=unit(v.co)
  if z>115:v.co.x=pos(1300+(x-1300)*(1-.065*min(1,(z-115)/126)),y,z)[0]
 o.data.update()
def taper(b,m,x,y,z,w,d,h,shave,dx=0,dy=0,ratio=.68):
 rings=[]
 for a,c,e,Z,W,H in [(x,y,shave,z,w/2,d/2),(x+dx,y+dy,shave*ratio,z+h,w*ratio/2,d*ratio/2)]:
  rings.append([(a+i,c+j,Z) for i,j in [(-W+e,-H),(W-e,-H),(W,-H+e),(W,H-e),(W-e,H),(-W+e,H),(-W,H-e),(-W,-H+e)]])
 b.rings(m,rings)
# Keep the 40 by 80 opening centered and move the leaves with its floor.
K=-520
def trim(x):return x+max(0,-856-x)*.25
for o in list(layer(41).objects)+list(layer(42).objects):
 if o.type!='MESH':continue
 if o.name=='Audience Keep | Ivory':
  n=remove_area(o,lambda x,y,z:y<-5569 and abs(x-K)<79 and z<4);assert n==176,n
 for v in o.data.vertices:
  x,y,z=unit(v.co)
  z=z+18*max(0,min(1,z/3.8))+.32*max(0,z-90)
  v.co=pos(trim(x),y,z)
 o.data.update()
# The original hall floor starts at y=-5200. A raised axial pavement reaches it.
b=Batch(paul,'Gate approach')
b.box(silver,K,-5385,21.84,171,370,.16)
for side in [-1,1]:
 b.box(gold,K+side*21,-5385,22,1.3,369,.025)
 for i in range(9):
  b.box(royal,K+side*73,-5539+i*29,22,10,16,2.7)
  b.box(gold,K+side*73,-5539+i*29,24.7,10,16,.36)
b.box(silver,K,-5571.8,0,144,3.61,22)
for j in range(3):
 for k in range(41):
  y=-5637.2+j*23.6+(k+.5)*.4;h=(j*41+k+1)*22/123
  b.box(ivory,K,y,0,176-j*16,.405,h)
 if j<2:b.box(silver,K,-5637.2+j*23.6+20,0,176-j*16,7.21,(j+1)*22/3)
for sign in [-1,1]:
 for j in range(3):
  x=K+sign*(99-7*j);y=-5637.2+j*23.6
  b.rings(royal,[[(x+u,y+v,z) for u,v in [(-7,0),(7,0),(7,23.6),(-7,23.6)]] for z in [0]]+ [[(x+u,y+v,3.4+(j+v/23.6)*22/3) for u,v in [(-7,0),(7,0),(7,23.6),(-7,23.6)]]])
 for i in range(4):
  x=K+sign*(146+46*i)
  taper(b,royal,x,-5260,21.87,43,176,176-i*17,7,sign*32,69,.36)
  taper(b,gold,x,-5328,21.87,6,35,176-i*17,1,sign*32,115,.36)
 for i in range(4):
  x=trim((-1590+i*88) if sign<0 else (-74+i*88))
  taper(b,grey,x,-5515,21.86,58,169,137+i*10,9,20*sign,110,.48)
for x,w in [(trim(-1450),269),(62,334)]:
 taper(b,royal,x,-4760,186,w,571,46,47,0,0,.69)
 taper(b,gold,x,-4760,232,w*.69,394,5,28,0,0,.96)
taper(b,royal,K,-4740,221.25,479,575,48.75,75,0,30,.72)
taper(b,gold,K,-4710,270,345,414,4,53,0,0,.96)
b.flush()
use('longcourt')
use('congregation_v2')
use('terrace2')
D.texts['START HERE.txt'].write('\nPROCESSION STUDY\nCollection 100 contains the revisions. 101 court, 102 crowd, 103 castle stairs and buttresses, 104 housing, 105 routes. Toggle 102 off while editing on slower hardware. 106 contains hidden model sources shared by the crowd. Changing a robe changes all its instances. Existing 41, 42, 44, 46 also include adjustments. The old court is preserved in Arrakis_Pilgrim_Court.blend.\n')
s.frame_set(1)
bpy.ops.wm.save_as_mainfile(filepath=str(output_blend),copy=True,relative_remap=True,compress=True)

