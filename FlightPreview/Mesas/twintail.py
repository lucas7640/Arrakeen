from pathlib import Path
import bpy,bmesh
from mathutils import Vector as V,Matrix
from math import *
D=bpy.data;s=bpy.context.scene;U=s.unit_settings.scale_length
if not bpy.app.background: raise RuntimeError('Run in background mode on a disposable copy')
dest=Path(__file__).parent/'Arrakis_1_6_2_Twin_Tail.blend'
assert Path(D.filepath).name=='Arrakis_1_6_1_Nightjar.blend' and not dest.exists()
pilot=D.objects['Kestrel | Camera follower']
root=D.collections['270 | NIGHTJAR   •   04 + 06']
tail=D.collections.new('282 | Twin tail study');root.children.link(tail)
for o in next(c for c in root.children if c.name.startswith('279 |')).objects:
 print(o.name)
 if 'shroud' in o.name or 'ducted fan' in o.name:o.hide_render=True;o.hide_set(True)
shell,carbon,edge,steel,panel,jade=[D.materials['NJ • '+a] for a in ['Storm grey','Graphite','Smoked nickel','Brushed titanium','Ceramic armour','Deep Atreides']]
blue=D.materials['NJ • Legends'].copy();blue.name='Tail • plasma';bs=blue.node_tree.nodes.get('Principled BSDF');bs.inputs['Emission Color'].default_value=(.012,.256,1,1);bs.inputs['Emission Strength'].default_value=6
def local(a):
 x,y,z=a;return V((x+.78,z,y))/U
def start(c,n,center=(0,0,0),par=None):
 global vs,fs,mi,mats,C,N,O,PAR
 vs=[];fs=[];mi=[];mats=[];C=c;N=n;O=V(center);PAR=par
def face(m,idx):
 if m not in mats:mats.append(m)
 fs.append(tuple(idx));mi.append(mats.index(m))
def loft(m,loops,caps=True,loop=False):
 n=len(loops[0]);k=len(vs)
 for l in loops:vs.extend(l)
 for t in range(len(loops)-1+int(loop)):
  a=k+t*n;b=k+((t+1)%len(loops))*n
  for j in range(n):
   h=(j+1)%n;face(m,[a+j,a+h,b+h,b+j])
 if caps:
  face(m,range(k,k+n));face(m,range(len(vs)-n,len(vs)))
def quad(m,p):
 k=len(vs);vs.extend(p);face(m,range(k,k+len(p)))
def box(m,p,size,F=None,cut=.0):
 x,y,z=[q/2 for q in size];a=min(x,y)*cut
 rect=[(-x+a,-y),(x-a,-y),(x,-y+a),(x,y-a),(x-a,y),(-x+a,y),(-x,y-a),(-x,-y+a)] if cut else [(-x,-y),(x,-y),(x,y),(-x,y)]
 loft(m,[[V(p)+(F@V((i,j,h)) if F else V((i,j,h))) for i,j in rect] for h in [-z,z]])
def profile(m,ax,lo,hi,poly):
 def pt(h,x,y):return [(h,x,y),(x,h,y),(x,y,h)][ax]
 loft(m,[[pt(h,x,y) for x,y in poly] for h in (lo,hi)])
def rod(m,a,b,r,r2=None,n=16):
 a=V(a);b=V(b);w=(b-a).normalized();u=w.orthogonal().normalized();v=w.cross(u)
 loft(m,[[p+R*(u*cos(tau*i/n)+v*sin(tau*i/n)) for i in range(n)] for p,R in [(a,r),(b,r if r2==None else r2)]])
def beam(m,a,b,w,h=None):
 d=V(b)-V(a);box(m,(V(a)+V(b))*.5,(w,h or w,d.length),d.to_track_quat('Z','Y').to_matrix())
def ring(m,p,outer,inner,d,axis=1,n=48):
 def co(t,r,i):
  a=r*cos(i*tau/n);b=r*sin(i*tau/n);return V(p)+V([(t,a,b),(a,t,b),(a,b,t)][axis])
 loft(m,[[co(t,r,i) for i in range(n)] for t,r in [(-d/2,outer),(d/2,outer),(d/2,inner),(-d/2,inner)]],False,True)
def end(bev=.009):
 mesh=D.meshes.new('NJ | '+N)
 o=D.objects.new(mesh.name,mesh);C.objects.link(o)
 o.parent=PAR or pilot;o.location=local(O) if not PAR else (0,0,0)
 for m in mats:mesh.materials.append(m)
 mesh.from_pydata([local(p)-local(O) for p in vs],[],fs)
 mesh.polygons.foreach_set('material_index',mi)
 bm=bmesh.new();bm.from_mesh(mesh);bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));bm.to_mesh(mesh);bm.free();mesh.update()
 if bev:
  mod=o.modifiers.new('Edge roll','BEVEL');mod.width=bev/U;mod.segments=3;mod.limit_method='ANGLE';mod.angle_limit=.48;mod.harden_normals=True
  norm=o.modifiers.new('Panel normals','WEIGHTED_NORMAL');norm.keep_sharp=True
 return o

start(tail,'Bridge',(0,13.6,.32))
box(panel,(0,13.63,.325),(1.27,1.667,.539),cut=.3)
box(shell,(0,13.34,.58),(.68,1.97,.106),cut=.28)
end(.048)
for i in [-1,1]:
 x=.94*i
 start(tail,'Cowl '+str(i),(x,13.7,.33))
 box(carbon,(x,13.576,.333),(1.046,2.034,.893),cut=.14)
 box(shell,(x,13.65,.774),(1.064,2.36,.125),cut=.155)
 box(panel,(x,13.71,-.12),(1.039,2.307,.113),cut=.17)
 for k in [-1,1]:
  box(panel,(x+k*.491,13.7,.338),(.102,2.31,.837),cut=.18)
  box(edge,(x+k*.493,14.736,.333),(.118,.289,.916))
  box(edge,(x,14.736,.333+k*.418),(1.084,.289,.103))
  box(steel,(x,14.867,.333+k*.413),(.98,.05,.026))
  box(jade,(x+k*.539,13.589,.593),(.02,1.705,.066))
 for j in range(4):box(carbon,(x,12.85+j*.119,.837),(.708,.056,.025))
 box(carbon,(x,14.601,.333),(.907,.069,.734))
 for j in range(5):
  box(blue,(x,14.642,.097+j*.117),(.786,.036,.063))
  for k in [-1,1]:box(steel,(x+k*.408,14.69,.097+j*.117),(.034,.117,.074))
 end(.016)
 start(tail,'Swept shoulder '+str(i),(i*1.45,13.61,.36))
 def foil(a):
  y=13.51-.907*exp(-3.16*(a-1.411))
  return [(i*a,u,.342+.049*(a-1.411)+h) for u,h in [(y,0),(y+.094,.064),(y+.28,.097),(14.366,.023),(14.366,-.038),(y+.21,-.069)]]
 loft(shell,[foil(1.407+j*.092) for j in range(21)])
 loft(carbon,[foil(3.247),foil(3.262)])
 end(.008)
s.frame_set(4250)
bpy.ops.wm.save_as_mainfile(filepath=str(dest),compress=True,copy=True)
