from pathlib import Path
import bpy,sys,math,random
from math import sin,cos,exp
sys.path.insert(0,str(Path(__file__).parent))
from integration import D,s,out,Stage,baseline,audit,bounds
assert Path(D.filepath).resolve()==(out/'Arrakis_R2_Flight.blend').resolve()
baseline.check()
dg=bpy.context.evaluated_depsgraph_get()
plate=D.objects['Desert | horizon'].evaluated_get(dg)
foundation=next(o for o in D.collections['01 | Sheltered terraces'].objects if o.name.endswith('Stone'))
print(foundation.name,foundation.bound_box[0][:],foundation.bound_box[6][:])
for x in range(-38,49,2):
 for y in range(52,123,2):
  hit,p,*_=plate.ray_cast((x,y,12),(0,0,-1));assert hit and foundation.bound_box[0][2]<p.z
print('Foundation embedded',p.z-foundation.bound_box[0][2])
t=Stage();c=t.group('Arrakeen | Piedmont')
def ease(u):
 u=max(0,min(1,u));return u*u*(3-2*u)
v=[];f=[];rng=random.Random(513)
for i in range(301):
 x=-55+i*.4
 for j in range(105):
  y=28+j*.25
  d=x-5
  foot=32+2.2*sin(.36*x)+1.3*sin(x*.93)+.64*cos(x*1.61)
  blend=ease((y-foot)/(52-foot));sides=ease((54-abs(d))/10)
  terraces=.46*sin(1.22*x+.21*y)+.35*sin(.6*x-.25*y)+.24*sin(2.26*x+.37*y)+rng.uniform(-.047,.047)
  trail=ease((abs(d)-3.2)/3.9)
  crest=6.96+trail*(.22+.34*sin(.61*x))
  z=-.39+(crest+.39)*blend*sides+terraces*trail*blend*(1.1-blend)*3*sides
  if y>=51:z=min(7.21,z)
  v.append((x,y,z))
  if i and j:
   k=i*105+j;f.append((k-106,k-1,k,k-105))
apron=t.mesh(c,'Piedmont | eroded fan',v,f,D.materials['ARRAKIS_LOOK_PREVIEW_v1_SandNear'])
apron.data.materials.append(D.materials['ARRAKIS_LOOK_PREVIEW_v1_WallRock'])
for p in apron.data.polygons:
 p.use_smooth=True
 x,y,z=p.center
 p.material_index=0
t.link();apron=apron.evaluated_get(bpy.context.evaluated_depsgraph_get())
# Regrade the central walk so that it connects directly from the fan to the arrival court.
v=[];f=[]
for j in range(103):
 y=31+j*.25
 for a in range(23):
  x=5+(a-11)*.165+2.9*sin((y-31)*.285)*ease((51-y)/6)
  k=len(v);q=apron.ray_cast((x,y,15),(0,0,-1))[1]
  z=q.z+.034 if y<51 else 6.92+(y-51)*.068
  v.append((x,y,z))
  if a and j:f.append((k-24,k-23,k,k-1))
p=t.mesh(c,'Arrival | processional way',v,f,D.materials['City | Ivory'])
p.data.materials.append(D.materials['City | Gold'])
for face in p.data.polygons:
 face.use_smooth=True
 if face.index%22 in (0,21):face.material_index=1
v=[];f=[]
for j in range(37,53,2):
 for side in [-1,1]:
  x=5+side*2.2+2.9*sin((j-31)*.285)*ease((51-j)/6);z=apron.ray_cast((x,j,15),(0,0,-1))[1].z
  k=len(v)
  for h,r in [(-.34,.25),(1.22,.142),(1.39,.19)]:
   v.extend([(x+a*r,j+b*r,z+h) for a,b in [(-1,-1),(1,-1),(1,1),(-1,1)]])
  for a in range(8):
   b=(a//4)*4+(a+1)%4;f.append((k+a,k+b,k+b+4,k+a+4))
  f.append(tuple(range(k+8,k+12)))
t.mesh(c,'Waymarkers',v,f,D.materials['City | Rose'])
apron=D.objects["Piedmont | eroded fan"].evaluated_get(bpy.context.evaluated_depsgraph_get())
for x in range(-38,49):
 hit,p,*_=apron.ray_cast((x,52,15),(0,0,-1));assert hit and p.z>5.8,(x,p)
 hit,p,*_=apron.ray_cast((x,28.5,10),(0,0,-1));assert hit and p.z<-.04
print('87 cross sections seated')
tracks=audit.audit();bounds(D.collections['ARRAKIS_WALL_PREVIEW_v1'],tracks)
bpy.ops.wm.save_as_mainfile(filepath=str(out/'Arrakis_R2_Approach.blend'),copy=True,relative_remap=True)
