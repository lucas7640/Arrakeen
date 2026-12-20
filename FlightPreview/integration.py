from pathlib import Path
import sys,bpy,math,random
from math import sin,cos,pi,tau
from mathutils import Vector
from itertools import pairwise
sys.path.insert(0,str(Path(__file__).parent))
import baseline,audit
D=bpy.data;s=bpy.context.scene;out=Path(__file__).parent/'Review'
target=Path.home()/'Blender'/'Preview'/'Arrakis_Integration_Test.blend'
def guard():
 p=Path(D.filepath)
 assert p.resolve(strict=True)==target.resolve(strict=True) and not p.samefile(target.parents[1]/'Arrakis.blend')
 assert D.is_saved and bpy.context.mode=='OBJECT' and not s.library and s.frame_start==1 and s.frame_end==288
 assert not any(x.name.startswith(('ARRAKIS_WALL_PREVIEW','ARRAKIS_LOOK_PREVIEW','ARRAKIS_DUNE_PREVIEW','Arrakeen |')) for a in [D.collections,D.objects,D.materials,D.meshes] for x in a)
 baseline.check()
class Stage:
 def __init__(self):self.ids=[];self.edits=[];self.roots=[]
 def new(self,api,*args):
  x=api.new(*args);self.ids.append((api,x));return x
 def group(self,n,parent=None):
  c=self.new(D.collections,n)
  if parent:parent.children.link(c)
  else:self.roots.append(c)
  return c
 def mesh(self,c,name,v,f,m):
  data=self.new(D.meshes,name);data.from_pydata(v,[],f);assert not data.validate(),name
  data.update();data.materials.append(m)
  o=self.new(D.objects,name,data);c.objects.link(o);return o
 def rollback(self):
  for fn in reversed(self.edits):fn()
  for api,x in reversed(self.ids):api.remove(x,do_unlink=True)
 def hide(self,o):
  a,b=o.hide_get(),o.hide_render
  self.edits.append(lambda:(o.hide_set(a),setattr(o,'hide_render',b)))
  o.hide_render=True;o.hide_set(True)
 def link(self):
  for c in self.roots:s.collection.children.link(c)
  self.roots.clear();bpy.context.view_layer.update()
def look(t):
 n='ARRAKIS_LOOK_PREVIEW_v1';c=t.group(n);e=t.new(D.objects,n+'_WindDatum',None);c.objects.link(e);e.location=(0,-50,0)
 result={}
 for role in ['SandNear','SandFar','WallRock']:
  rock=role=='WallRock';src=D.materials['Ridge | ironstone' if rock else 'Erg | windblown gold']
  m=src.copy();t.ids.append((D.materials,m));m.name=n+'_'+role;result[role]=m
  nt=m.node_tree;N=nt.nodes.new;L=nt.links.new
  tex=N('ShaderNodeTexCoord');tex.object=e
  stretch=N('ShaderNodeVectorMath');stretch.operation='MULTIPLY';stretch.inputs[1].default_value=(.22,.22,2.3) if rock else (1,1,1)
  L(tex.outputs['Object'],stretch.inputs[0]);b=next(a for a in nt.nodes if a.type=='TEX_NOISE');L(stretch.outputs[0],b.inputs[0]);b.inputs['Scale'].default_value=.55 if rock else .17
  p=nt.nodes['Principled BSDF'];p.inputs['Roughness'].default_value=.84 if rock else .79
  if role=='SandNear':
   fine=N('ShaderNodeTexNoise');fine.inputs['Scale'].default_value=5;fine.inputs['Detail'].default_value=2;L(tex.outputs['Object'],fine.inputs[0])
   bump=N('ShaderNodeBump');bump.inputs['Distance'].default_value=.012;bump.inputs['Strength'].default_value=.105;L(fine.outputs[0],bump.inputs['Height']);L(bump.outputs[0],p.inputs['Normal'])
 return result
def terrain(t,m):
 dg=bpy.context.evaluated_depsgraph_get()
 for area in ['Near','Far']:
  ev=D.objects[area+' Desert'].evaluated_get(dg)
  for j in range(1,4):
   o=D.objects[area+f' | Barchan {j:02}'];assert len(o.data.vertices)==113*85
   contact=[]
   for k,v in enumerate(o.data.vertices):
    p=o.matrix_world@v.co;hit,q,_,_=ev.ray_cast((p.x,p.y-ev.location.y,30),(0,0,-1));assert hit
    dz=p.z-q.z;contact.append(dz)
    if k%85 in (0,84) or k//85 in (0,112):assert dz<0
   assert min(contact)<0<max(contact)
   old=o.data.materials[0];t.edits.append(lambda o=o,old=old:o.data.materials.__setitem__(0,old));o.data.materials[0]=m['Sand'+area]
   print(o.name,'contact',min(contact),max(contact))
 for i in (1,2):
  o=D.objects[f'Dike | Spire {i:02}'];old=o.data.materials[0];t.edits.append(lambda o=o,old=old:o.data.materials.__setitem__(0,old));o.data.materials[0]=m['WallRock']
  dz=[]
  for v in o.data.vertices:
   p=o.matrix_world@v.co;hit,q,_,_=ev.ray_cast((p.x,p.y-ev.location.y,30),(0,0,-1));assert hit;dz.append(p.z-q.z)
  assert min(dz)<0<max(dz)
def wall(t,m):
 root=t.group('ARRAKIS_WALL_PREVIEW_v1');cl=t.group('Cliffs',root);tal=t.group('Talus',root);dr=t.group('Wall-foot drifts',root)
 for n in ['Shield Wall','Shield Wall | volcanic buttresses']:t.hide(D.objects[n])
 src=D.objects['Shield Wall | volcanic buttresses'].data
 ids=[v.index for v in src.vertices if abs((v.index//90-100)*1.16)>49]
 remap={v:i for i,v in enumerate(ids)}
 t.mesh(cl,'Ridge | retained flanks',[src.vertices[i].co[:] for i in ids],[[remap[i] for i in f.vertices] for f in src.polygons if f.vertices[0] in remap],m['WallRock'])
 rng=random.Random(79)
 ground=D.objects['Near Desert'].evaluated_get(bpy.context.evaluated_depsgraph_get())
 def z(x,y):
  hit,p,_,_=ground.ray_cast((x,y,35),(0,0,-1));return p.z if hit else -.04
 def rock(group,name,x,y,w,d,h):
  profile=[(0,1,.95),(.22,.96,.94),(.25,1,1.04),(.47,.87,.84),(.51,.89,.95),(.76,.80,.73),(1,.64,.67)] if group==cl else [(0,1,1),(.38,.88,.92),(1,.37,.42)]
  pts=[(-.72,-1),(.72,-1),(1,-.65),(1,.65),(.72,1),(-.72,1),(-1,.65),(-1,-.65)]
  v=[];f=[];flute=[rng.uniform(.88,1.02) for _ in pts]
  for j,(a,b,c) in enumerate(profile):
   for k,(u,l) in enumerate(pts):
    X=x+w*b*u*flute[k];Y=y+d*c*l*flute[k]
    Z=z(X,Y)-.64 if not j else h*(a+rng.uniform(-.011,.011) if a<1 else rng.uniform(.87,1.09))
    v.append((X,Y,Z));q=j*8+k;r=j*8+(k+1)%8
    if j:f.extend([(q-8,r-8,r),(q-8,r,q)])
  assert all(abs(p[0]-6)>10 for p in v),name
  f.extend([tuple(reversed(range(8))),tuple(range(len(v)-8,len(v)))])
  return t.mesh(group,name,v,f,m['WallRock'])
 for side in [-1,1]:
  for i in range(7):
   x=6+side*(15.8+i*6.6)
   rock(cl,'Cliff',x,39+rng.uniform(-1,1),4.9,5.1,[12,19,27,25,23,17,15][i]+rng.random()*3)
   rock(cl,'Backing',x,46,5,3,10+rng.random()*7)
   for j in range(3):rock(cl,'Fin',x+rng.uniform(-1.9,1.9),32+rng.random()*2,1.25,1.65,rng.uniform(4,13))
  for j in range(60):
   x=6+side*rng.uniform(13,48);y=rng.uniform(21,29)
   rock(tal,'Talus',x,y,rng.uniform(.3,1.7),rng.uniform(.29,1.1),rng.uniform(.52,2.12))
  for j in range(6):
   x=6+side*(16+j*5);y=24+rng.random()*2;v=[];f=[]
   for a in range(29):
    for b in range(25):
     u=a/14-1;l=b/12-1;X=x+4.8*u;Y=y+5*l
     v.append((X,Y,z(X,Y)+2.6*(1-u*u)**2*(1-l*l)**1.5-.39))
     k=25*a+b
     if a<28 and b<24:f.append((k,k+25,k+26,k+1))
   o=t.mesh(dr,'Wind drift',v,f,m['SandNear'])
   for p in o.data.polygons:p.use_smooth=True
 return root
def bounds(w,tracks):
 import numpy as np
 # Bound any two positions within one frame via the Bezier control hull.
 def spans(o):
  cs=o.animation_data.action.layers[0].strips[0].channelbags[0].fcurves
  result=[]
  for c in cs:
   pts=c.keyframe_points;assert len(pts)==288 and not c.modifiers
   vals=[]
   for p,q in pairwise(pts):
    assert p.interpolation=='BEZIER' and p.co.x<=p.handle_right.x<=q.handle_left.x<=q.co.x
    ys=[p.co.y,p.handle_right.y,q.handle_left.y,q.co.y];vals.append(max(ys)-min(ys))
   result.append(max(vals))
  return result
 b=spans(D.objects['Flight | Airframe motion'])
 err=math.dist(b[:3],[0,0,0])+19*sum(b[3:])+max(spans(D.objects[n+' | Formation'])[0] for n in ['L1','L2'])
 assert err<2
 # Unit scale, rotated 180 degrees. Equivalent world-space segment slabs.
 pad=6.5+.25+err
 for path in tracks:
  a=np.array(path[:-1]);d=np.diff(np.array(path),axis=0)
  for o in w.all_objects:
   v=np.array(o.bound_box);lo=v.min(0)-pad;hi=v.max(0)+pad
   active=np.all((d!=0)|((a>=lo)&(a<=hi)),axis=1)
   q=np.where(d==0,1,d);t0=(lo-a)/q;t1=(hi-a)/q
   entry=np.maximum(0,np.max(np.where(d==0,-np.inf,np.minimum(t0,t1)),axis=1))
   exit=np.minimum(1,np.min(np.where(d==0,np.inf,np.maximum(t0,t1)),axis=1))
   assert not np.any(active&(entry<=exit)),(o.name,np.where(active&(entry<=exit))[0][0]/4+1)
 print('Wall pad',pad,'curve allowance',err)
def run():
 guard();t=Stage()
 try:
  m=look(t);terrain(t,m);w=wall(t,m);t.link()
  tracks=audit.audit();bounds(w,tracks)
  return t
 except BaseException:
  t.rollback();raise
