from mathutils import Matrix
from pathlib import Path
exec((Path(__file__).parent/'base.py').read_text(encoding='utf-8-sig'))
exec((out/'bz_map.py').read_text(encoding='utf-8-sig'))
def layer(k):return next(c for c in D.collections if c.name.startswith(str(k)+' |'))
import bmesh
dest=out/'Arrakis_1_2_1_Spice_Gate.blend'
assert not dest.exists() and hashlib.sha256(Path(D.filepath).read_bytes()).hexdigest().startswith("8e9636e7b507")
root=group('220 | Northworks • 1.2')
gate=group('221 | North gate and transport road',root)
spice=group('222 | Spice halls and loading docks',root)
water=group('223 | Water recycling plant',root)
research=group('224 | Two research institutes',root)
towers=group('225 | Shield Wall cannon towers',root)
shield=group('226 | Shield generator',root)
barracks=group('227 | Two garrisons',root)
hotels=group('228 | Port visitor quarter',root)
keep=group('229 | Keep expansion',root)
moving=group('230 | Collector • inbound demonstration',root)
parked=group('231 | Collector • waiting',root)
sand,lime,earth,wood,cream,red,dark,awn,amber,road,guide,lamp,brown,slate,rock=[D.materials['Basin | '+x] for x in ['Pale dune plaster','Dust limestone','Warm adobe','Palm lattice','Chalk coping','Red plaster','Door shadow','Flax screens','Saffron lining','Waystone','Sun path','Niche lamp','Umber paving','Slate','Basalt']]
gold=D.materials['Basin | Gold inlay'];green=D.materials['Palette | 03 Atreides racing green']
blue=next(a for a in D.materials if a.name.startswith('Palette | 01'))
ice=mat('Distillate',(.10,.63,.82),.35,.22)
copper=mat('Spice copper',(.72,.19,.053),0,.25)
def conflict(x,y):
 return (abs(x)<1180 and 6880<y<8400) or (4050<x<5420 and -3110<y<-2640) or (3880<x<4150 and -3060<y<-2970)
count=0
for k in [111,112]:
 for o in layer(k).objects:
  bm=bmesh.new();bm.from_mesh(o.data)
  drop=[v for v in bm.verts if conflict(*unit(v.co)[:2])]
  if drop:
   count+=len(drop);bmesh.ops.delete(bm,geom=drop,context='VERTS');bm.to_mesh(o.data);o.data.update()
  bm.free()
print('vacated sites',count)
for k in [81,82,83,84,85,114,115,117,120,121,131,133,162]:
 for o in layer(k).objects:
  if o.type!='MESH' or o.hide_render:continue
  bm=bmesh.new();bm.from_mesh(o.data)
  drop=set(v for v in bm.verts if conflict(*unit(o.matrix_world@v.co)[:2]))
  if drop:
   if k not in (114,115,131):
    stack=list(drop)
    while stack:
     v=stack.pop()
     for e in v.link_edges:
      b=e.other_vert(v)
      if b not in drop:drop.add(b);stack.append(b)
   bmesh.ops.delete(bm,geom=list(drop),context='VERTS');bm.to_mesh(o.data);o.data.update()
  bm.free()

for o in layer(203).objects:hide(o)
def rampart(c,n,p,H):
 b=Batch(c,n)
 for j,((x,y),(X1,Y1)) in enumerate(zip(p,p[1:])):
  t=atan2(Y1-y,X1-x);L=hypot(X1-x,Y1-y)
  def box(m,u,v,z,a,d,h):b.box(m,x+cos(t)*u-sin(t)*v,y+sin(t)*u+cos(t)*v,z,a,d,h,t)
  for mat,z,d,h in [(earth,-5,72,25),(lime,20,54,H-27),(wood,H-7,56,4),(cream,H-3,61,6)]:
   box(mat,L/2,0,z,L+2,d,h)
  for a in np.linspace(0,L,max(2,round(L/175)+1)):
   b.rings(earth,[[(x+cos(t)*(a+i*l)-sin(t)*k*w,y+sin(t)*(a+i*l)+cos(t)*k*w,z) for i,k in [(-1,-1),(1,-1),(1,1),(-1,1)]] for z,l,w in [(-2,16,60),(H+5,9,32)]])
   box(sand,a,0,H+5,22,68,4)
 b.flush()

def gy(x):return 8240+(x+1930)*120/3070
rampart(gate,'West | curtain',[(-5070,9600),(-3960,8510),(-1930,8240),(-105,gy(-105))],125)
rampart(gate,'East | curtain',[(105,gy(105)),(1140,8360),(3240,8610)],125)
def slab(m,x,y,z,w,d,h,ratio=.87,ch=.12,ang=0):
 p=[];C=cos(ang);S=sin(ang)
 for a,Z in [(1,z),(ratio,z+h)]:
  l=w*a/2;k=d*a/2;r=min(l,k)*ch
  p.append([(x+i*C-j*S,y+i*S+j*C,Z) for i,j in [(-l+r,-k),(l-r,-k),(l,-k+r),(l,k-r),(l-r,k),(-l+r,k),(-l,k-r),(-l,-k+r)]])
 b.rings(m,p)
def pipe(m,p,q,r,r2=None):
 a=Vector(p);d=Vector(q)-a;u=d.normalized().orthogonal().normalized();v=d.normalized().cross(u)
 b.rings(m,[[tuple(o+R*(u*cos(tau*i/16)+v*sin(tau*i/16))) for i in range(16)] for o,R in [(a,r),(a+d,r if r2==None else r2)]])
def court(x,y,w,d):
 slab(road,x,y,-.16,w,d,.34,1)
def hall(x,y,w,d,h,m):
 slab(earth,x,y,0,w,d,h*.72,.91)
 slab(wood,x,y,h*.72,w*.92,d*.92,h*.12,1)
 slab(m,x,y,h*.84,w*.97,d*.97,h*.16,.96)
 for j in range(7):
  b.box(lime,x+(j-3)*w*.13,y,h,w*.066,d*.87,2)
 for side in [-1,1]:b.box(dark,x,y+side*(d/2-1),.2,w*.32,3,h*.52)
b=Batch(gate,'Saffron Way')
b.box(road,0,7620,-.15,2280,1360,.32)
b.box(lime,0,8290,-.15,133,2210,.38)
b.box(brown,0,8290,.23,103,2210,.04)
for x in [-51,0,51]:b.box(amber,x,8290,.27,1.5,2210,.02)
for y in (7010,7470,8010):b.box(lime,0,y,.165,2260,43,.04)
for j in [-1,1]:
 x=127*j;slab(earth,x,gy(x),-3,112,146,148,.81)
 slab(cream,x,gy(x),145,104,126,11)
 for f in [-1,1]:
  b.box(green,x,gy(x)+f*66,47,52,9,85)
  b.box(gold,x,gy(x)+f*71,60,6,3,67)
for m,z,h,w in [(dark,99,9,192),(green,108,26,202),(cream,134,8,207)]:
 b.box(m,0,gy(0),z,w,81,h)
for x in [-62,62]:
 for y in range(7230,9250,74):
  b.box(wood,x,y,.2,2,2,7);b.box(lamp,x,y,7,3,3,3)
b.flush()
for sign in [-1,1]:
 b=Batch(towers,'Bastion '+str(sign));x=sign*403;y=8160
 slab(earth,x,y,-1,198,170,112,.74,.55)
 slab(red,x,y,111,162,145,64,.75,.44)
 for m,z,r,h in [(dark,175,69,11),(gold,186,68,3),(slate,189,66,14),(wood,203,58,25)]:
  b.drum(m,x,y,z,r,h,16)
 slab(earth,x,y,218,114,96,34,.75,.43)
 for u in [-24,24]:
  def pt(d):return x+u+sign*d*.19,y+d,225+d*.27
  for m,a,l,r,R in [(rock,25,85,15,12),(slate,84,189,10,8),(gold,171,177,10,10),(wood,185,211,13,13),(dark,211,211.5,9,9)]:pipe(m,pt(a),pt(l),r,R)
 for j in [-1,1]:
  b.box(red,x+j*72,y,94,9,49,75);b.box(lamp,x+j*72,y,169,6,36,2)
 b.flush()
b=Batch(shield,'Shield • field rings')
x,y=890,8110
slab(slate,x,y,0,220,143,24,.92)
for z,r,h,m in [(24,61,14,rock),(38,34,84,green),(122,46,8,gold),(130,29,25,ice)]:b.drum(m,x,y,z,r,h,32, z==130)
for z in [48,74,100]:
 b.drum(wood,x,y,z,57,7,32);b.drum(ice,x,y,z+7,54,3,32)
for j in [-1,1]:slab(lime,x+j*81,y,24,29,76,114,.5)
b.flush()
for sgn in [-1,1]:
 b=Batch(spice,'Spice • '+('Receiving' if sgn==1 else 'Packing'))
 x=sgn*330;y=7750
 court(x,y,472,425)
 hall(x,y,210,360,55,copper)
 for j in range(4):
  site_y=y+(j-1.5)*84
  slab(amber,sgn*175,site_y,28,116,67,6,.94)
  for f in [-1,1]:b.box(wood,sgn*125,site_y+f*26,0,4,4,28)
  b.box(dark,sgn*224,site_y,0,6,44,26)
  for i in range(4):b.box(copper if i%2 else amber,sgn*167,site_y-16+i*11,.18,41,9,9)
  site_x=sgn*493
  b.drum(earth,site_x,site_y,0,35,73,24)
  for z in (14,56,71):b.drum(gold,site_x,site_y,z,36,3,24)
  b.drum(copper,site_x,site_y,74,35,13,24,True)
  pipe(slate,(sgn*370,site_y,51),(site_x,site_y,66),5)
 pipe(wood,(sgn*493,7624,59),(sgn*493,7876,59),4)
 b.flush()
 b=Batch(barracks,'Red guard '+str(sgn))
 x=sgn*857;court(x,7750,470,415)
 for q in [-1,1]:
  hall(x+q*126,7800,170,192,41,red)
  for i in range(5):b.box(red,x+q*126-60+i*30,7703,0,8,10,31)
  for i in range(3):
   a=x+q*(55+i*40)
   b.drum(wood,a,7614,0,1.4,38,10)
   b.box(green,a+10,7614,24,20,1,14);b.box(gold,a+10,7613,30,18,.5,2)
 b.flush()
 b=Batch(research,'Research • '+('materials' if sgn==1 else 'water'))
 x=sgn*841;y=7227;court(x,y,496,330)
 slab(cream,x,y,0,408,225,28,.94,.43)
 slab(blue,x,y,28,378,203,14,1,.41)
 slab(lime,x,y,42,402,214,9,.98,.4)
 for j in [-1,1]:
  site_x=x+j*100
  b.drum(rock,site_x,y,51,72,8,32)
  b.drum(cream if j==sgn else ice,site_x,y,59,68,44,40,True)
 for j in range(-4,5):b.box(gold,x+j*31,y-103,27,3,6,22)
 b.flush()
b=Batch(water,'Reclamation • covered cisterns')
court(-323,7220,475,362);hall(-490,7220,105,281,45,blue)
for x in [-337,-186]:
 for y in [7138,7302]:
  b.drum(earth,x,y,0,67,18,40)
  b.drum(ice,x,y,18,62,3,40)
  b.drum(blue,x,y,21,63,13,40,True)
  b.tor(cream,x,y,21,64,4,40)
  b.drum(slate,x,y,33,11,5,16)
  pipe(cream,(x,y,37),(x-61,y,20),2)
  pipe(slate,(-480,y,16),(x,y,16),4)
b.flush()
b=Batch(spice,'Spice • export vaults')
court(325,7220,467,362);hall(380,7220,300,256,62,copper)
for j in range(8):
 for k in range(3):b.box([amber,wood,earth][(j+k)%3],130+34*k,7096+j*34,.18,28,23,11)
b.flush()
for idx,(x,y,h) in enumerate([(4270,-2870,76),(4720,-2840,112),(5170,-2860,84)]):
 b=Batch(hotels,'Guest house '+str(idx+1));court(x,y,398,340)
 col=[green,amber,blue][idx]
 slab(earth,x,y,0,334,236,18)
 for n in range(int(h/10)):
  w=276-9*n;d=177-4*n;z=18+n*10
  slab(wood,x,y,z,w,d,8,.99,.48)
  slab(cream,x,y,z+8,w+12,d+11,2,.99,.48)
  for f in [-1,1]:
   for j in range(-5,6):b.box(col,x+j*w*.056,y+f*.49*d,z,3,4,8)
 for f in [-1,1]:
  for j in range(7):b.box(lime,x+(j-3)*32,y+f*130,.18,6,6,18)
  b.box(col,x,y+f*126,18,246,39,3)
 b.drum(col,x,y,z+10,50,16,32,True)
 b.flush()
b=Batch(hotels,'Guest promenade')
b.box(road,4620,-3016,-.12,1580,32,.36);b.flush()
b=Batch(keep,'Paul • high citadel')
t=pi/18;S=sin(t);C=cos(t)
def Kbox(m,x,y,z,w,d,h):b.box(m,C*x-S*y,S*x+C*y,z,w,d,h,t)
for z,w,d,h,m,ratio in [(153,1100,649,89,lime,.84),(242,955,572,15,green,.98),(257,908,535,63,earth,.79),(320,729,439,22,green,.97),(342,712,417,9,gold,.99),(351,640,395,70,lime,.66),(421,435,278,16,green,.95),(437,414,262,6,gold,.98)]:
 slab(m,-S*420,C*420,z,w,d,h,ratio,.52,t)
for j in [-1,1]:
 for k in range(6):
  x=j*(164+31*k)
  pipe(green,(x*C-131*S,x*S+131*C,247),(.53*x*C-249*S,.53*x*S+249*C,417),13,7)
b.flush()
for col,name,site_x,site_y in [(moving,'Collector • inbound',26,9300),(parked,'Collector • waiting',-27,7720)]:
 b=Batch(col,name)
 slab(rock,0,0,4,34,77,7,.94,.3)
 slab(amber,0,-1,10,30,68,12,.83,.26)
 slab(copper,0,6,22,26,43,4,.91)
 for j in [-1,1]:
  for k in [-24,0,24]:
   slab(slate,j*15,k,0,9,20,9,.99,.41)
   for l in range(-3,4):b.box(wood,j*15,k+l*2.5,8,10,1,1)
  pipe(earth,(j*11,-16,20),(j*11,26,20),3.8)
 for k in range(6):b.box(rock,0,-7+k*6,26,16,3,1)
 slab(lime,0,-24,20,22,16,8,.82)
 b.box(dark,0,-31.5,23,20,2,4)
 for j in [-1,1]:b.box(lamp,j*9,-35,15,3,2,2)
 b.flush()
 ctrl=obj(col,name+' control')
 ctrl.location=pos(site_x,site_y,.27)
 for o in col.objects:
  if o.type=='MESH':
   o.data.transform(Matrix.Translation(-Vector(pos(0,0,0))));o.parent=ctrl
 if col==moving:
  for frame,site_y in [(1,9300),(3740,9300),(6080,7570),(7200,7570)]:
   ctrl.location.y=pos(site_x,site_y,0)[1];ctrl.keyframe_insert('location',index=1,frame=frame)
  ad=ctrl.animation_data
  for key in ad.action.layers[0].strips[0].channelbag(ad.action_slot).fcurves[0].keyframe_points:key.interpolation='LINEAR'
s.frame_set(1);bpy.context.view_layer.update();assert dist(unit(D.objects['Collector • inbound control'].matrix_world.translation),(26,9300,.27))<.003
D.texts['START HERE.txt'].from_string('SPICE GATE 1.2.1 | North = +Y. 220 Northworks. 221 north road, 222 spice, 223 water, 224 research, 225 towers, 226 shield, 227 barracks, 228 hotels, 229 high keep. 230 arriving collector frames 3740 to 6080. Static industrial and defense models. Previous checkpoints below.\n'+D.texts['START HERE.txt'].as_string())
bpy.ops.wm.save_as_mainfile(filepath=str(dest),copy=True,compress=True)
