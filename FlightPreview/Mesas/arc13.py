from pathlib import Path
exec((Path(__file__).parent/'base.py').read_text(encoding='utf-8-sig'))
exec((out/'bz_map.py').read_text(encoding='utf-8-sig'))
def layer(k):return next(c for c in D.collections if c.name.startswith(str(k)+' |'))
sand,lime,earth,wood,cream,red,dark,awn,amber,road,guide,lamp,brown,slate,rock=[D.materials['Basin | '+x] for x in ['Pale dune plaster','Dust limestone','Warm adobe','Palm lattice','Chalk coping','Red plaster','Door shadow','Flax screens','Saffron lining','Waystone','Sun path','Niche lamp','Umber paving','Slate','Basalt']]
def slab(m,x,y,z,w,d,h,ratio=.87,ch=.12,ang=0):
 p=[];C=cos(ang);S=sin(ang)
 for a,Z in [(1,z),(ratio,z+h)]:
  l=w*a/2;k=d*a/2;r=min(l,k)*ch
  p.append([(x+i*C-j*S,y+i*S+j*C,Z) for i,j in [(-l+r,-k),(l-r,-k),(l,-k+r),(l,k-r),(l-r,k),(-l+r,k),(-l,k-r),(-l,-k+r)]])
 b.rings(m,p)
def pipe(m,p,q,r,r2=None):
 a=Vector(p);d=Vector(q)-a;u=d.normalized().orthogonal().normalized();v=d.normalized().cross(u)
 b.rings(m,[[tuple(o+R*(u*cos(tau*i/16)+v*sin(tau*i/16))) for i in range(16)] for o,R in [(a,r),(a+d,r if r2==None else r2)]])

dest=out/'Arrakis_1_3_Arcade.blend'
assert not dest.exists() and hashlib.sha256(Path(D.filepath).read_bytes()).hexdigest().startswith('b1a7eef9')
green=D.materials['Palette | 03 Atreides racing green'];gold=D.materials['Basin | Gold inlay']
for n in (171,172,173):
 for o in layer(n).objects:hide(o)
front=group('240 | South approach - shaded apartments')
vent=group('241 | Apartment cooling - sealed street faces')
st=Street(segments[1][0])
for j,sg,i,u,v,k in lots:
 if j!=1 or i>=6:continue
 def box(m,l,d,z,w,dep,h):
  ax,ay=st.pt(l-23);cx,cy=st.pt(l+23)
  b.box(m,*st.loc(l,sg*d),z,w,dep,h,atan2(cy-ay,cx-ax))
 b=Batch(front,('West' if sg==1 else 'East')+' gallery '+str(i+1))
 levels=3+(i+j+sg)%3
 pitch=(v-u)/5
 for l in range(levels-1):
  z=4.74+3.48*l;d=9.13+1.65*l
  for h in range(5):
   a=u+(h+.5)*pitch
   if (i+l+h+sg)%4==0:continue
   box(lime,a,d-.82,z-.19,pitch-.04,1.86,.22)
   box(earth,a,d-1.66,z,pitch-.05,.16,.47)
   box(cream,a,d-1.66,z+.94,pitch-.04,.19,.11)
   for r in range(-7,8):box(wood,a+r*.36,d-1.66,z+.47,.07,.085,.47)
   for r in [-1,1]:
    box(sand,a+r*(pitch/2-.14),d-1.55,z,.21,.29,2.93)
   box(wood,a,d-1.6,z+2.88,pitch-.03,.26,.19)
   for r in range(-9,10):box(awn,a+r*.29,d-.86,z+3.07,.18,1.97,.095)
   if (h+i+l)%3==1:
    for r in range(10):box(wood,a-2.32+r*.2,d-1.6,z+1.04,.095,.14,1.84)
  if l==0:
   for r in range(4):
    a=u+(r+.5)*(v-u)/4
    box(wood,a,8.15,3.81,6.9,.34,.29)
    box(amber if (i+r)%3==0 else awn,a,7.78,3.73,6.81,1.23,.09)
    box(earth,a,7.19,3.45,6.82,.08,.31)
    box(lamp,a,8.13,3.73,2.2,.09,.08)
 b.flush()
 if sg!=1 or i>=3:continue
 b=Batch(vent,'Residence '+str(i+1)+' | thermal shaft')
 z=4.77+3.48*(levels-1);H=[3.6,5,4.2][i];a=u+4;d=15.65
 box(sand,a,d,3.9,2.5,2.5,z+H-6.3)
 box(lime,a,d,z+H-2.4,2.8,2.8,.19)
 box(dark,a,d,z+H-2.21,1.48,1.48,1.99)
 for r in [-1,1]:
  for t in [-1.09,-.36,.36,1.09]:
   w=.32 if abs(t)>1 else .105
   box(sand,a+t,d+r*.99,z+H-2.22,w,.53,2.01)
   box(sand,a+r*.99,d+t,z+H-2.22,.53,w,2.01)
  box(wood,a+r*.94,d,z+H-.53,.13,3.24,.13)
 box(earth,a,d,z+H-.24,2.73,2.73,.14)
 box(cream,a,d,z+H-.1,2.95,2.95,.1)
 box(lime,a+9.5,d,z-.07,19,1.06,.78)
 for r in [8,18.9]:
  box(earth,a+r,d,4.3,1.36,1.34,z-3.47)
  box(cream,a+r,d,z+.83,1.48,1.46,.1)
 b.flush()
wall=group('242 | Wall batteries - four outposts')
royal=group('243 | Paul - paired palace guard')
def gun(c,label,x,y,z,side,f):
 global b
 b=Batch(c,label)
 for m,r,h,l in [(lime,33,-7,10),(green,29,3,5),(gold,30,8,1),(rock,24,9,4),(slate,20,13,6)]:
  b.drum(m,x,y,z+h*f,r*f,l*f,16)
 slab(green,x,y,z+18*f,35*f,32*f,13*f,.66,.38)
 for sign in [-1,1]:
  slab(gold,x+sign*13*f,y,z+18*f,3*f,26*f,9*f)
 def tip(d):return (x,y+side*d*f,z+(25+.22*d)*f)
 for m,a,b1,r,t in [(rock,6,34,8,6),(slate,34,65,5,4),(gold,29,32,7,7),(rock,60,68,5,5),(dark,68,68.4,3.5,3.5)]:pipe(m,tip(a),tip(b1),r*f,t*f)
 b.flush()
for x,a,y1,e,y2,z,side in [(-2270,-2470,-8330,-1150,-8170,110,-1),(3600,1980,-8150,4290,-8360,110,-1),(-2810,-3960,8510,-1930,8240,128,1),(1840,1140,8360,3240,8610,128,1)]:
 gun(wall,'Parapet '+str(x),x,y1+(y2-y1)*(x-a)/(e-a),z,side,1.53)
for sign in [-1,1]:
 x=sign*582*cos(pi/18)+280*sin(pi/18);y=sign*582*sin(pi/18)-280*cos(pi/18)
 z=max(p.z*U for n in [41,103] for o in layer(n).objects if o.type=='MESH' and not o.hide_render for h,p,_,idx in [o.ray_cast(Vector(pos(x,y,500)),Vector((0,0,-1)))] if h)
 print('Paul roof',x,y,z)
 gun(royal,'Flank '+str(sign),x,y,z,-1,.91)
s.frame_set(1)
note=D.texts['START HERE.txt'];note.from_string('1.3 | South approach. Toggle collections 240-243. Earlier towers 171-173 hidden. Apartment ducts and cannons are visual models.\n'+note.as_string())
bpy.ops.wm.save_as_mainfile(filepath=str(dest),copy=True,compress=True)
