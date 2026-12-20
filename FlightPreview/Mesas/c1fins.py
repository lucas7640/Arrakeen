from pathlib import Path
import bpy,bmesh
from mathutils import Vector as V,Matrix
from math import *
D=bpy.data;s=bpy.context.scene;U=s.unit_settings.scale_length
import hashlib
src=Path(D.filepath)
if not bpy.app.background: raise RuntimeError('Run in background mode on a disposable copy')
dest=src.with_name('Arrakis_1_6_4_Spearpoint_Twin_Fins.blend')
# Accept the archived checkpoint or the corresponding output of this release.
assert src.name == 'Arrakis_1_6_3_Spearpoint_C1.blend' and not dest.exists()
assert s.get('arrakeen_15_stage') == 'spearpoint' or hashlib.sha256(src.read_bytes()).hexdigest().startswith('27ee49a61caf')
if 'arrakeen_15_stage' in s:
 del s['arrakeen_15_stage']
pilot=D.objects['Kestrel | Camera follower']
root=D.collections['270 | NIGHTJAR   •   04 + 06']
tail=D.collections.new('284 | Twin vertical fins');root.children.link(tail)
shell,carbon,edge,steel,panel,jade=[D.materials['NJ • '+a] for a in ['Storm grey','Graphite','Smoked nickel','Brushed titanium','Ceramic armour','Deep Atreides']]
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


# Mirror the two vertical, rear-swept airfoils about the aircraft centerline.
# Each fin is an editable continuous loft, with a recessed rudder line.
for side,label in [(-1,'Port'),(1,'Starboard')]:
 x=.94*side
 start(tail,label+' | vertical stabilizer',(x,14.03,.8365))
 # z above skin, leading edge, trailing edge, half thickness, band above
 rows=[(-.018,13.312,14.772,.234,carbon),
       (.033,13.312,14.772,.234,edge),
       (.045,13.343,14.753,.22,shell),
       (.089,13.374,14.749,.162,shell),
       (.163,13.439,14.735,.112,shell),
       (.268,13.528,14.733,.087,shell),
       (1.112,14.004,14.826,.054,shell),
       (1.165,14.034,14.832,.052,steel),
       (1.187,14.046,14.834,.051,jade),
       (1.302,14.111,14.847,.047,carbon),
       (1.421,14.178,14.86,.043,carbon),
       (1.503,14.295,14.82,.037,carbon)]
 prof=[(0,.06),(.014,.39),(.045,.64),(.136,.91),(.29,1),(.51,.878),(.712,.664),(.72,.464),(.742,.442),(.75,.619),(.94,.248),(1,.135)]
 coords=prof+[(p,-w) for p,w in reversed(prof)]
 n=len(coords)
 for k,(h,a,b,w,m) in enumerate(rows):
  for u,d in coords:
   if k<5 and .71<u<.76:d=copysign(.664-.9*(u-.712),d)
   vs.append((x+d*w,a+(b-a)*u,.8365+h))
  if k==0:continue
  for j in range(n):
   t=(j+1)%n;u=(coords[j][0]+coords[t][0])/2
   paint=rows[k-1][4]
   if k>=6:
    if .713<u<.75:paint=carbon
    elif u>.75 and paint==shell:paint=panel
    elif u<.045 and paint==shell:paint=edge
   face(paint,[(k-1)*n+j,(k-1)*n+t,k*n+t,k*n+j])
 face(carbon,list(range(n)));face(carbon,list(range(len(vs)-n,len(vs))))
 o=end(.003)
 o['role']='Fixed vertical fin with inset rudder seam • visual only'
note=D.texts['START HERE.txt']
note.from_string('C1 • 1.6.4 | 284 • Two vertical fins on the booster roofs. Toggle together or edit independently.\n'+note.as_string())
bpy.ops.wm.save_as_mainfile(filepath=str(dest),compress=True,copy=True)
