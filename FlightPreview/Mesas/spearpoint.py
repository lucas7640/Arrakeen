from pathlib import Path
exec((Path(__file__).parent/'base.py').read_text(encoding='utf-8-sig'))
exec((out/'bz_map.py').read_text(encoding='utf-8-sig'))
def layer(k):return next(c for c in D.collections if c.name.startswith(str(k)+' |'))
if not bpy.app.background: raise RuntimeError('Run in background mode on a disposable copy')
dest=out/'Arrakis_1_6_3_Spearpoint_C1.blend'
assert not dest.exists() and Path(D.filepath).name=='Arrakis_1_6_2_Twin_Tail.blend'
root=D.collections['270 | NIGHTJAR   •   04 + 06']
r=D.objects['Kestrel | Camera follower'];pilot=r
import bmesh
from mathutils import Vector as V
pilotCam=pilot;pilot=r
shell,carbon,edge,steel,glassmat,panel=[D.materials['NJ • '+a] for a in ['Storm grey','Graphite','Smoked nickel','Brushed titanium','Visor','Ceramic armour']]
for k in [272,273]:
 for o in layer(k).objects:
  if 'raked canopy' in o.name or 'panoramic brow' in o.name:o.hide_render=True;o.hide_set(True)
for o in layer(278).objects:
 if o.type=='MESH':o.scale.x=1.18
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

# half shell stations: sill XY, brow XYZ
sides=[(1.45,-1.2),(1.547,.389),(1.599,1.67)]
variants=[
[(0,-2,0,-2.66,.58),(1.108,-2,1.18,-2.54,.52),(1.45,-1.2,1.26,-1.52,.68),(1.547,.389,1.34,.45,.865)],
[(0,-2,0,-2.51,.715),(.83,-2,1.12,-2.51,.715),(1.108,-2,1.49,-2.15,.671),(1.45,-1.2,1.51,-1.26,.731),(1.547,.389,1.47,.583,.858)],
[(0,-2,0,-3.024,.48),(1.108,-2,1.057,-2.294,.35),(1.45,-1.2,1.26,-1.57,.517),(1.547,.389,1.37,.75,.865)],
[(0,-2,0,-2.76,.554),(.55,-2,.663,-2.705,.56),(.9,-2,1.05,-2.55,.588),(1.108,-2,1.26,-2.32,.615),(1.45,-1.2,1.406,-1.24,.806),(1.547,.389,1.41,.48,.873)]]
groups=[]
for idx,rows in enumerate(variants):
 if idx!=2:continue
 tag='C';c=group('283 | Spearpoint C1',root);groups.append(c)
 rows=rows+[(1.599,1.67,1.403,1.69,.895)]
 bars=[]
 start(c,'Window '+tag)
 for i in (-1,1):
  bottom=[(i*x,y,-.528) for x,y,*_ in rows]
  rim=[(i*a,b,h) for x,y,a,b,h in rows]
  center=(0,.32,.973 if idx==3 else .882)
  for j in range(1,len(rows)):
   u,v=bottom[j-1:j+1];a,b=rim[j-1:j+1]
   quad(glassmat,[u,v,b,a])
   quad(glassmat,[a,b,center])
   bars.extend([(a,b,.076 if idx!=3 else .047),(u,v,.08)])
   if j in [[1,3,4],[2,4,5],[1,2,3,4],[5,6]][idx]:bars.append((v,b,.082 if j<len(rows)-1 else .135))
  quad(glassmat,[center,rim[-1],(0,1.69,.895)])
  if idx in (0,2):bars.append((rim[1],(i*.59,1.69,.895),.045))
 end(0)
 start(c,'Structure '+tag)
 if idx!=1:bars.append((bottom[0],rim[0],.047 if idx!=2 else .081))
 if idx!=3:bars.extend([(rim[0],center,.064),(center,(0,1.69,.895),.08)])
 bars.append(((-1.403,1.69,.895),(1.403,1.69,.895),.127))
 for a,b,d in bars:beam(shell if d>.07 else carbon,a,b,d)
 end(.007)

s.frame_set(4250)
note=D.texts['START HERE.txt'];note.from_string('C1 • Storm graphite. 282 paired outlets, 283 canopy, 278 extended wings. Earlier canopy and fan hidden.\n'+note.as_string())
s['arrakeen_15_stage'] = 'spearpoint'
bpy.ops.wm.save_as_mainfile(filepath=str(dest),compress=True,copy=True)
