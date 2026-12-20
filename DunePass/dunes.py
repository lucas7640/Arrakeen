import bpy,math,random
from pathlib import Path
from math import sin,cos,tau
D=bpy.data
s=bpy.context.scene
out=Path(__file__).parent
assert Path(D.filepath).name=='Arrakis_Dune_Test.blend' and len(s.objects)==6 and bpy.context.mode=='OBJECT'
def group(name,parent=s.collection):
 c=D.collections.new(name);parent.children.link(c);return c
root=group('Arrakis | Desert relief')
near=group('Near Desert | Crescents',root)
far=group('Far Desert | Crescents',root)
rock=group('Far Desert | Volcanic fins',root)
def material(name,c):
 a=D.materials.new(name);a.diffuse_color=(*c,1);a.use_nodes=True
 p=a.node_tree.nodes.get('Principled BSDF');p.inputs['Base Color'].default_value=(*c,1);p.inputs['Roughness'].default_value=.87
 return a
sand=material('Dune | Pale ochre',(.72,.50,.31))
stone=material('Fins | Oxidized basalt',(.23,.108,.063))
def mesh(col,name,v,f,mat):
 m=D.meshes.new(name);m.from_pydata(v,[],f);m.update()
 assert not m.validate()
 m.materials.append(mat)
 o=D.objects.new(name,m);col.objects.link(o)
 return o
def dune(col,i,x,y,w,wind,lee,h,sweep,angle):
 distant=col==far
 base=D.objects['Far Desert' if distant else 'Near Desert'].evaluated_get(bpy.context.evaluated_depsgraph_get())
 n,m=112,42
 stride=2*m+1;v=[];f=[]
 for a in range(n+1):
  u=a*2/n-1
  crest=h*(1-u*u)**1.13*(1+.065*sin(6*u+i))
  for b in range(stride):
   t=b/m-1
   dx=u*w/2;dy=sweep*(u*u+.095*sin(5*u+i))+t*(wind if t<0 else lee)*(1-.42*u*u)
   X=x+cos(angle)*dx-sin(angle)*dy;Y=y+sin(angle)*dx+cos(angle)*dy
   hit,p,_,_=base.ray_cast((X,Y-base.location.y,20),(0,0,-1))
   assert hit and abs(X)>3,(X,Y)
   shape=crest*((1+t)**1.6 if t<0 else (1-t)**1.16)
   blend=min(1,shape/(h*.46))
   z=p.z*(1-blend)**3+shape-(.26 if distant else .055)
   if a in (0,n) or b in (0,2*m):z=min(z,-5.6 if distant else -.65)
   v.append((X,Y,z))
   if a<n and b<2*m:
    k=a*stride+b;f.append((k,k+stride,k+stride+1,k+1))
 o=mesh(col,('Far' if distant else 'Near')+f' | Barchan {i:02}',v,f,sand)
 for p in o.data.polygons:p.use_smooth=True
 for e in o.data.edges:
  if all(j%stride==m for j in e.vertices):e.use_edge_sharp=True
for col,specs in [(near,[(-14,7,19,10,4,1.85,4,-.16),(22,-16,31,14,5.5,2.7,7,.14),(-23,-34,32,13,6,2.9,7,-.1)]),(far,[(25,-76,40,20,10,5.9,7,.04),(-25,-96,40,22,12,6.8,9,-.06),(24,-125,39,22,12,6.6,8,.025)])]:
 for i,spec in enumerate(specs,1):dune(col,i,*spec)
rng=random.Random(17)
for idx,(x,y,h) in enumerate([(-26,-65,8),( -20,-132,10)],1):
 v=[];f=[]
 for j in range(-9,10):
  t=j/9;cx=x+j*1.03;cy=y+sin(3*t)+t*3
  H=2+(h-2)*math.exp(-14*t*t)+rng.uniform(-.65,.6)
  r=1.1+2*math.exp(-15*t*t)
  start=len(v);n=9
  for l,(scale,z) in enumerate([(1.55,-6),(1,.36*H),(.69,.84*H),(.48,H)]):
   for k in range(n):
    a=tau*k/n;R=r*scale*rng.uniform(.8,1.13)
    v.append((cx+R*cos(a)+l*.17,cy+R*sin(a)*.74,z+rng.random()*.38))
    q=start+l*n+k;b=start+l*n+(k+1)%n
    if l:f.append((q-n,b-n,b,q))
  f.extend([tuple(reversed(range(start,start+n))),tuple(range(start+3*n,start+4*n))])
 mesh(rock,f'Dike | Spire {idx:02}',v,f,stone)
bpy.context.view_layer.update()
bpy.ops.wm.save_as_mainfile(filepath=str(out/'Dunes.blend'),copy=True,relative_remap=False)
