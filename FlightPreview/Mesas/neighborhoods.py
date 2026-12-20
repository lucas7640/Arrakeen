from pathlib import Path
exec((Path(__file__).parent/'base.py').read_text(encoding='utf-8-sig'))
assert Path(D.filepath).resolve()==(out/'Arrakis_Sunset.blend').resolve()
assert hashlib.sha256(Path(D.filepath).read_bytes()).hexdigest().upper()=='E4415D2A1B5A1998E0B4A19074198520B3182900C199FC9BE0EB00507BAD9CA0'
# Reconstruct the deterministic reservation table, without adding a second road or house.
class NullBatch:
 def __init__(self,*a):self.b=defaultdict(lambda:([],[]))
 def __getattr__(self,n):return lambda *a,**k:None
for key,label in [('ivory','Ivory'),('rose','Red plaster'),('clay','Ochre'),('umber','Umber'),('bronze','Bronze'),('black','Basalt'),('blue','Slate'),('lit','Amber lamps'),('cyan','Port beacons'),('road','Promenade'),('jade','Fremen green'),('cedar','Cedar'),('gilt','Gold inlay')]:globals()[key]=D.materials['Basin | '+label]
source=(out/'city.py').read_text(encoding='utf-8-sig')
scope={**globals(),'Batch':NullBatch,'hg':0,'local':0,'hub':0,'glow':0,'res':0}
exec('r=random.Random(228)\n'+source[source.index('blocks='):source.index('allocation=')],scope)
assert scope['count']==21168 and np.allclose(scope['points'],json.loads((out/'districts.json').read_text())['hubs'])
inside=scope['inside'];occ=scope['occ'];street=scope['street'];groups=scope['groups']
rng=random.Random(618);master=group('80 | Living city')
stoneware=mat('Sun-dried earth',(.522,.242,.145));linen=mat('Lime wash',(.83,.596,.405));terracotta=mat('Kiln plaster',(.353,.12,.063));gold=mat('Canopy saffron',(.91,.363,.055))
for x,y,d in groups:occ[int(x//70),int(y//70)].append((x,y,60))
def clear(x,y,r):
 if not inside(x,y,r+20):return False
 if abs(x)<141+r and y<-7400:return False
 I=int(x//70);J=int(y//70)
 if any((x-u)**2+(y-w)**2<(radius+r+4)**2 for i in range(I-2,I+3) for j in range(J-2,J+3) for u,w,radius in occ[i,j]):return False
 I=int(x//96);J=int(y//96)
 return not any((x-u)**2+(y-w)**2<(radius+r+4)**2 for i in range(I-2,I+3) for j in range(J-2,J+3) for u,w,radius in street.get((i,j),[]))
def add(x,y,r):occ[int(x//70),int(y//70)].append((x,y,r))
def pt(x,y,a,u,v):return x+cos(a)*u-sin(a)*v,y+sin(a)*u+cos(a)*v
class Site:
 def __init__(self,b,x,y,a):self.b=b;self.x=x;self.y=y;self.a=a
 def box(self,m,u,v,z,w,d,h):
  self.b.box(m,*pt(self.x,self.y,self.a,u,v),z,w,d,h,self.a)
 def drum(self,m,u,v,z,w,h,n=12,cap=False):
  self.b.drum(m,*pt(self.x,self.y,self.a,u,v),z,w,h,n,cap)
def civic(p,k):
 p.box(umber,0,0,-.06,124,100,.28)
 if k==0:
  p.box(rose,0,0,.22,119,96,.25)
  for a in (-1,1):
   for j in range(9):
    x=-48+12*j;col=[gold,rose,jade,ivory,clay][(j+a)%5]
    p.box(cedar,x,31*a,.47,11.6,17,7.1)
    p.box(col,x,25*a,7.57,11.86,27,1.04)
    p.box(lit,x,a*11.5,7.38,10,.6,.47)
    p.box(bronze,x,a*14,.47,.47,.47,7.1)
    p.box(clay,x,a*18,.47,8,2.1,1.35)
  for a in (-1,1):p.drum(ivory,a*55,0,.47,3,19);p.drum(lit,a*55,0,19,4,.74)
 if k==1:
  for j in [-1,0,1]:
   p.box(blue,j*37,5,.22,33,70,13);p.box(terracotta,j*37,3,13.22,31,62,5)
   for l in (-1,1):p.box(bronze,j*37+8*l,3,18.22,5,55,1)
   p.box(black,j*37,-30,.22,22,1,9)
   p.box(lit,j*37,-31,9.18,20,.57,.46)
 if k==2:
  p.box(ivory,0,11,.22,108,57,18);p.drum(rose,0,7,18.22,25,9);p.drum(ivory,0,7,27.22,24,15,20,True)
  for j in range(-4,5):p.box(rose,11*j,-26,.22,4,6,13)
  p.box(terracotta,0,-26,13.22,100,9,2.3)
 if k==3:
  for j in (-1,1):
   p.drum(blue,j*27,5,.22,23,21,16);p.drum(bronze,j*27,5,21.22,24,2,16);p.drum(blue,j*27,5,23.22,22,6,16,True)
   p.box(cyan,27*j,-19,12,21,.65,.54)
 if k==4:
  p.box(linen,0,0,.22,110,85,.4)
  for j in (-1,1):
   p.box(rose,j*41,0,.62,21,78,9)
   p.box(jade,j*39,0,9.62,25,80,.8)
  p.drum(gilt,0,0,.62,14,2)
  p.drum(blue,0,0,2.62,7,19);p.drum(lit,0,0,21.62,7,1)
def houses(p,n,detail=False):
 # Joined dwellings share a street-level terrace and stepped retaining courses.
 w=n*16
 p.box(terracotta,0,0,-.07,w+5,35,1.57)
 p.box(linen,0,1,1.5,w+3,30,1.55)
 p.box(stoneware,0,5,3.05,w+1,21,2.4)
 for j in range(n):
  u=16*(j-(n-1)/2);h=rng.choice([8,10,11,12.5,15]);m=rng.choice([rose,clay,linen,stoneware])
  p.box(m,u,4,5.45,16,18,h)
  p.box(black,u,-5.07,5.45,2.55,.34,3.7)
  p.box(linen,u,4,5.45+h,15.8,18.7,.52)
  if j%3!=2:p.box(rng.choice([ivory,stoneware,clay]),u,6,h+5.97,12.2,11,4.8)
  if detail:
   p.box(bronze,u,-5.5,9.24,5,2,.34)
   for sign in (-1,1):
    p.box(blue,u+sign*4.7,-5.1,8.3,3.3,.28,1.55)
    p.box(lit,u+sign*4.7,-5.26,9.73,3.1,.21,.2)
   p.box(terracotta,u,-4.6,h+6,14,.48,.63)
   p.box(jade,u,9,h+10.76 if j%3!=2 else h+6,10,4,.31)
   for l in range(13):p.box(ivory,u,-10.02+l*.36,3.05,4.6,.365,(l+1)*2.4/13)
 # Open forecourt with two short shaded side galleries. Keep the center accessible.
 for end in (-1,1):
  p.box(clay,end*(w/2-2),-10,3.05,4,9,3.2)
  p.box(linen,end*(w/2-2),-10,6.25,5,10,.48)
 if detail:
  for l in range(17):p.box(clay,0,-20+l*.36,0,10,.37,(l+1)*3.05/17)
 else:p.box(clay,0,-15,.05,8,6,2.04)
names=['Market streets','Workshops and depots','Civic halls','Water storage','Public squares']
layers=[group('8'+str(i+1)+' | '+name,master) for i,name in enumerate(names)]
district=group('86 | Connected terrace homes',master)
sites=[];counters=[0]*5;blocks=0;homes=0
# Favor edges of districts. Fit local uses before smaller residential parcels.
for passNo in range(2):
 for idx,(x,y,w) in enumerate(groups):
  for j in range(56):
   a=j*2.39996+idx*3.17+passNo;radius=rng.uniform(.82,1.64)*w
   u,v=x+radius*cos(a),y+radius*sin(a)
   if not clear(u,v,81):continue
   add(u,v,81)
   k=0 if passNo==0 else 1+idx%4
   sites.append([k,u,v,a]);counters[k]+=1;break
for index in range(5):
 b=Batch(layers[index],names[index])
 for k,x,y,a in sites:
  if k==index:civic(Site(b,x,y,a-pi/2),k)
 b.flush()
# Second ring of mixed uses in unbuilt blocks
for i in range(4):
 b=Batch(layers[i+1],names[i+1]+' annex')
 for j in range(2900):
  x,y,w=rng.choice(groups);a=rng.random()*tau;d=rng.uniform(.55,1.99)*w
  u=x+d*cos(a);v=y+d*sin(a)
  if not clear(u,v,81):continue
  add(u,v,81);civic(Site(b,u,v,a-pi/2),i+1);counters[i+1]+=1
  if counters[i+1]>=276:break
 b.flush()
# Terraces connect laterally, with the detailed rows concentrated on the arrival route.
for k in range(12):
 b=Batch(district,f'Sector {k+1:02}')
 for j in range(10000):
  x,y,w=rng.choice(groups);a=rng.uniform(0,tau);d=w*rng.uniform(.32,1.88)
  u=x+d*cos(a);v=y+d*sin(a)
  n=rng.choice([3,3,4,5,6]);r0=hypot(n*8+3,21)
  if not clear(u,v,r0):continue
  add(u,v,r0);detail=(abs(u)<1100 and v<-5800) or (abs(u-2300)<1050 and abs(v+500)<730) or blocks%37==0
  houses(Site(b,u,v,a-pi/2),n,detail)
  if detail:sites.append([6,u,v,a])
  homes+=n;blocks+=1
  if blocks>=(k+1)*580:break
 b.flush()
stats={'new homes':homes,'joined rows':blocks,'uses':dict(zip(names,counters))}
print(stats,flush=True)
for key,val in stats['uses'].items():master[key]=val
master['Individual homes']=homes
(out/'land_use.json').write_text(json.dumps(dict(stats,locations=sites)))
# Named review markers without camera cuts
for label,f in [('Doors closed',4065),('Doors opening',4190),('Doors open',4320),('Doors close again',5700)]:s.timeline_markers.new(label,frame=f)
kit=group('90 | Starter kit - hidden')
def module(n,items):
 b=Batch(kit,n)
 for m,x,y,z,w,d,h in items:b.box(m,x,y,z,w,d,h)
 # One object per reusable module, with each material on its own editable faces
 vs=[];fs=[];ix=[]
 for idx,(v0,f0) in enumerate(b.b.values()):
  base=len(vs);vs+=v0;fs.extend([tuple(k+base for k in face) for face in f0]);ix+=[idx]*len(f0)
 mats=list(b.b)
 o=mesh(kit,n,[(x/U,y/U,z/U) for x,y,z in vs],fs,mats[0],True)
 for m in mats[1:]:o.data.materials.append(m)
 for p,index in zip(o.data.polygons,ix):p.material_index=index
 o.location=pos(-120+len(kit.objects)*28,0,0)
module('Kit | room',[(stoneware,0,0,0,12,10,5),(linen,0,0,5,12.4,10.4,.38),(black,0,-5.1,0,2,.3,3)])
module('Kit | steps',[(ivory,0,i*.38,0,4,.39,.18*(i+1)) for i in range(10)])
module('Kit | arcade bay',[(ivory,x,0,0,.8,.8,5) for x in [-3,3]]+[(rose,0,0,5,7,3,.7)])
module('Kit | parapet',[(clay,0,0,0,8,.5,1.2),(linen,0,0,1.2,8,.61,.15)])
module('Kit | stall',[(bronze,x,y,0,.11,.11,2.3) for x in [-1,1] for y in [-.7,.7]]+[(jade,0,0,2.3,2.5,2,.17),(cedar,0,-.21,0,1.7,.66,.9)])
kit.hide_viewport=True;kit.hide_render=True
deck=D.objects['Audience Keep | Basalt']
floor_verts=[v for v in deck.data.vertices if abs(unit(v.co)[0]+520)<60 and abs(unit(v.co)[1]+5100)<101 and unit(v.co)[2]<4.3]
assert len(floor_verts)==8,len(floor_verts)
for v in floor_verts:v.co.z-=.2/U
deck.data.update()
s.frame_set(1)
for a in bpy.context.screen.areas:
 if a.type=='VIEW_3D':
  space=a.spaces.active;space.region_3d.view_distance=7200;space.region_3d.view_location=(X,Y-620,0)
text=D.texts.new('START HERE.txt')
text.write('ARRAKIS  /  BASIC CITY\n\nNumpad 0 toggles the pilot camera. Space plays or pauses. Timeline markers have no camera cuts.\n10 Flight   20 Basin   30 City   40 Keep & Fane   50 Port   60 Placement markers   70 Sunset   80 Living city\nToggle eyes to inspect layers. 81 Markets, 82 Workshops, 83 Halls, 84 Storage, 85 Squares, 86 Terrace homes.\nSelect a mesh and use Tab then hover and L to select one linked part. Duplicate the file before edits.\nThe grouped low-detail buildings and people are replaceable study geometry. Keep the rig and animated hinges intact.\n')
bpy.ops.wm.save_as_mainfile(filepath=str(out/'Arrakis_Basic_City.blend'),copy=True,relative_remap=True,compress=True)
