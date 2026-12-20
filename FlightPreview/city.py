from pathlib import Path
import sys,bpy,math,random,bmesh
from math import cos,sin,pi,tau
sys.path.insert(0,str(Path(__file__).parent))
from integration import D,s,out,Stage,baseline
def city(t):
 assert (out.parents[1]/'Arrakeen with Alia - Paolo Puggioni.webp').is_file()
 top=t.group('Arrakeen | Messiah')
 rng=random.Random(208)
 def material(name,c):
  m=t.new(D.materials,'City | '+name);m.use_nodes=True;m.diffuse_color=(*c,1)
  bs=m.node_tree.nodes['Principled BSDF'];bs.inputs[0].default_value=(*c,1);bs.inputs['Roughness'].default_value=.79
  return m
 ivory,rose,sand,dark,brass,blue,red,white=[material(n,c) for n,c in [('Ivory',(.88,.71,.49)),('Rose',(.62,.29,.19)),('Stone',(.57,.396,.25)),('Shade',(.074,.041,.029)),('Gold',(.76,.401,.096)),('Indigo',(.04,.085,.124)),('Rust',(.5,.091,.025)),('Silk',(.93,.862,.673))]]
 def start(label):
  nonlocal col,batches
  col=t.group(label,top);batches={}
 def flush():
  for m,(v,f) in batches.items():
   o=t.mesh(col,col.name+' | '+m.name[7:],v,f,m)
 def solid(m,rings):
  v,f=batches.setdefault(m,([],[]));b=len(v);n=len(rings[0]);v.extend(sum(rings,[]))
  f.append(tuple(reversed(range(b,b+n))));f.append(tuple(range(len(v)-n,len(v))))
  for j in range(b,len(v)-n,n):
   for k in range(n):
    a=j+k;r=j+(k+1)%n;f.append((a,r,r+n,a+n))
 def box(m,x,y,z,w,d,h):
  solid(m,[[(x+w*i/2,y+d*j/2,z+l) for i,j in [(-1,-1),(1,-1),(1,1),(-1,1)]] for l in (0,h)])
 def roundform(m,x,y,z,r,h,cap=False,n=24):
  solid(m,[[(x+r*q*cos(k*tau/n),y+r*q*sin(k*tau/n),z+h*u) for k in range(n)] for q,u in ([(cos(i*1.55/9),sin(i*1.55/9)) for i in range(10)] if cap else [(1,0),(.97,1)])])
 def tower(x,y,z,r,h):
  roundform(ivory,x,y,z,r,h)
  for a in (.17,.78,.88,.98):roundform(brass,x,y,z+h*a,r*1.015,.17)
  for j in range(12):
   a=tau*j/12;box(dark,x+.94*r*cos(a),y+.94*r*sin(a),z+h*.8,.13,.14,h*.064)
  roundform(rose,x,y,z+h,r*.9,.43)
  roundform(ivory,x,y,z+h+.42,r*.81,r*.61,True)
  roundform(brass,x,y,z+h+.41+r*.58,.047,.88)
 col=None;batches={}
 start('01 | Sheltered terraces')
 box(sand,5,87,-.25,87,70,7.25);box(rose,5,89,7,86,68,.28)
 for j in range(25):box(ivory,5,47.8+j*.32,-.12,9,.37,.32+j*.295)
 box(ivory,5,73,7.28,11,35,.04)
 for x in (1,9):box(brass,x,73,7.32,.12,35,.01)
 flush()
 start('02 | Imperial Keep')
 box(rose,1,100,7.28,39,21,5);box(ivory,1,100,12.28,37,20,2.5)
 for x in [-12,14]:
  box(sand,x,100,14.78,9,17,6.5);box(ivory,x,100,21.28,9.3,17.3,.6)
  for j in range(7):box(rose,x-3.6+j*1.2,91.47,15,.42,.62,6)
 box(ivory,1,103,14.78,19,14,9);box(brass,1,103,23.78,19.5,14.4,.48)
 box(rose,1,103,24.26,17,11,2.4)
 for j in range(11):box(dark,-6.5+1.5*j,95.97,16,.54,.25,6.8)
 for x in [-7,9]:
  box(ivory,x,95,14.78,2,4,13);box(brass,x,95,27.78,1.9,3.8,.63)
 for j in range(21):box(ivory,1,82+j*.5,7.32,11,.51,.36+j*.354)
 for i in range(25):
  x=-17+i*1.5
  if abs(x-1)>5.6:box(sand,x,89.45,7.28,.65,1.2,5)
 flush()
 start('03 | Alia and the Fane')
 roundform(rose,17,73,7.28,7.6,5);roundform(ivory,17,73,12.28,6,3)
 roundform(brass,17,73,15.28,6.2,.56);roundform(white,17,73,15.84,5.62,5.38,True,44)
 for x,y,h in [(11,68,13),(23,68,16),(23,79,20),(11,79,12)]:tower(x,y,7.28,1.16,h)
 for j in range(24):
  a=tau*j/24;box(ivory,17+7.44*cos(a),73+7.44*sin(a),7.28,.45,.45,5)
 flush()
 start('04 | Rooftops and bazaars')
 for i in range(-9,10):
  for j in range(14):
   x=5+i*4.3;y=58+j*4.5
   if abs(i)<=1 or (y>85 and -21<x<23) or (7<x<27 and 62<y<84) or (-12<=x<15 and y<66):continue
   h=rng.uniform(2,8);w=rng.uniform(2.7,4);d=rng.uniform(3,4.1)
   box(rng.choice([ivory,sand,rose]),x,y,7.28,w,d,h)
   box(ivory,x,y,7.28+h,w+.14,d+.14,.19)
   for a in (-1,0,1):box(dark,x+a*.85,y-d/2,6+h,.29,.079,.72)
   if rng.random()<.32:roundform(ivory,x,y,7.46+h,1.13,1,True,12)
   elif rng.random()<.1:tower(x,y,7.46+h,.86,rng.uniform(4,11))
   else:box(sand,x,y,7.46+h,w*.61,d*.52,.85)
   box(rng.choice([red,brass,blue]),x,y-d/2-.24,8.47,w*.83,.6,.07)
 flush()
 start('05 | Arrival court and travelers')
 for j in range(6):
  x=-10+3.6*j;y=58+2*(j%2);cloth=[rose,blue,brass,white,red,sand][j]
  for a in (-1,1):
   for b in (-1,1):box(dark,x+a*1.26,y+3+b*.84,7.28,.036,.036,1.62)
  box(cloth,x,y+3,8.89,2.8,1.94,.075)
  for k in range(13):
   X=x+(k%4)*.56-.94+rng.uniform(-.1,.1);Y=y+(k//4)*.72-.84+rng.uniform(-.1,.1);z=7.32 if 0<X<10 else 7.28
   h=rng.uniform(.39,.66)
   solid(rng.choice([cloth,blue,white,rose]),[[(X+r*cos(a*tau/8),Y+r*sin(a*tau/8),z+Z) for a in range(8)] for r,Z in [(.135,0),(.092,h*.6),(.13,h*.91),(.08,h)]])
   roundform(rng.choice([sand,white,dark]),X,Y,z+h,.077,.11,False,8)
   if k%3==0:box(dark,X+.17,Y,z,.14,.18,.186)
  box(brass,x-1.45,y,7.28,.024,.024,2.25);box(cloth,x-1.1,y,9,.7,.04,.53)
 flush()
if __name__=='__main__':
 assert Path(D.filepath).resolve()==(out/'Approach.blend').resolve()
 baseline.check();stage=Stage();city(stage);stage.link()
 bpy.ops.wm.save_as_mainfile(filepath=str(out/'Arrakeen.blend'),copy=True,relative_remap=True)
