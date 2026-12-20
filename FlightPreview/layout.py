from pathlib import Path
import bpy,sys,math,random,hashlib
from math import sin,cos,pi,tau
from mathutils import Vector
sys.path.insert(0,str(Path(__file__).parent))
from integration import D,s,Stage,baseline,audit,bounds
out=Path(__file__).parent/'World'
C=Vector((5,87,-.04));R=270
def dune_hash():
 return [hashlib.sha256(str(([v.co[:] for v in o.data.vertices],o.matrix_world[:])).encode()).hexdigest() for o in sorted(s.objects,key=lambda o:o.name) if 'Barchan' in o.name]
def layout():
 assert Path(D.filepath).resolve()==(out/'Layout_Source.blend').resolve()
 baseline.check();hashes=dune_hash();assert len(hashes)==6
 (out/'dunes.txt').write_text(str(hashes))
 t=Stage();world=t.group('World | Arrakeen Basin')
 disk=t.group('01 | Ground and outer dome',world);rock=t.group('02 | Encircling Shield Wall',world);wild=t.group('03 | Outer canyons and ridges',world)
 for o in [D.objects['Desert | horizon'],D.objects['Ridge | retained flanks'],*D.collections['Distant basin | rim'].objects]:t.hide(o)
 stone=D.materials['ARRAKIS_LOOK_PREVIEW_v1_WallRock'];sand=D.materials['Erg | windblown gold']
 n=256
 def point(i,r,h):return tuple(C+Vector((r*cos(i*tau/n),r*sin(i*tau/n),h)))
 t.mesh(disk,'Ground | flat basin',[point(i,R,0) for i in range(n)],[tuple(range(n))],sand)
 m=t.new(D.materials,'Outer dome | transparent sky');m.use_nodes=True
 nt=m.node_tree;nt.links.new(nt.nodes.new('ShaderNodeBsdfTransparent').outputs[0],nt.nodes['Material Output'].inputs[0])
 v=[];f=[]
 for j in range(64):
  a=j*pi/128
  for i in range(n):
   v.append(point(i,R*cos(a),R*sin(a)));k=j*n+i;l=j*n+(i+1)%n
   if j:f.append((k-n,l-n,l,k))
 v.append(point(0,0,R))
 for i in range(n):f.append((63*n+i,63*n+(i+1)%n,len(v)-1))
 dome=t.mesh(disk,'World | Outer dome R270',v,f,m);dome.display_type='BOUNDS';dome.hide_select=True
 dome['Boundary']='Transparent hemisphere. No controller or collision enforcement.'
 rng=random.Random(671)
 def ridge(col,name,curve,steps,closed=False):
  v=[];f=[];profile=[(-1,-.08),(-.75,.26),(-.53,.56),(-.32,.84),(0,1),(.23,.81),(.62,.47),(.78,.24),(1,-.08)]
  for i in range(steps):
   x,y,dx,dy,w,h=curve(i/steps)
   for j,(u,z) in enumerate(profile):
    q=w*(u+rng.uniform(-.064,.064));k=len(v)
    v.append((x+dx*q,y+dy*q,z*h*rng.uniform(.9,1.09)-.1))
    if j and (i or closed):
     a=(k-9)%(steps*9)
     f.extend([(a-1,k-1,k),(a-1,k,a)])
  obj=t.mesh(col,name,v,f,stone)
  import bmesh
  bm=bmesh.new();bm.from_mesh(obj.data)
  if sum(p.normal.z for p in bm.faces)<0:bmesh.ops.reverse_faces(bm,faces=list(bm.faces))
  bm.to_mesh(obj.data);bm.free()
  return obj
 def ring(t):
  a=tau*t;dx=cos(a);dy=sin(a);r=(abs(dx/76)**4+abs(dy/52)**4)**(-.25)
  x=5+dx*r;y=87+dy*r
  g=min(1,max(0,(abs(x-6)-8)/13)) if y<60 else 1
  h=1.05+g*(17+3*sin(13*a)+4*cos(27*a)+rng.uniform(-2,3))
  return x,y,dx,dy,1.7+7*g,h
 ridge(rock,'Shield Wall | continuous caldera and low pass',ring,700,True)
 for i in range(3):
  def rim(t):
   a=tau*t;r=174+30*i+9*sin(8*a+i)+6*sin(19*a+i)
   return 5+r*cos(a),87+r*sin(a),cos(a),sin(a),8,12+5*sin(13*a)+rng.uniform(-2,4)
  # Keep southern flight corridor free. Use the same rim in the north and on both flanks.
  ridge(wild,'Outer | weathered ridge',lambda u:rim(-.158+.816*u),490)
 for side in (-1,1):
  for j in range(3):
   def canyon(t):
    y=-112+180*t;x=5+side*(74+22*j+14*sin(6*t+.2*j)+5*sin(16*t))
    return x,y,1,0,7+2*cos(17*t),2+(15+4*sin(t*34+j)+rng.uniform(-3,3))*sin(t*pi)**.6
   ridge(wild,'Canyon | parallel scarps',canyon,196)
 t.link()
 # Open on an elevated overview, with the pilot camera still active.
 for area in bpy.context.screen.areas:
  if area.type=='VIEW_3D':
   space=area.spaces.active;space.clip_end=1600;space.overlay.show_overlays=False;space.shading.color_type='MATERIAL'
   region=space.region_3d;region.view_location=(4,9,0);region.view_distance=326;region.view_rotation=Vector((.2,1,-1.3)).to_track_quat('-Z','Y');region.view_perspective='PERSP'
 assert hashes==dune_hash()
 verify()
 bpy.ops.wm.save_as_mainfile(filepath=str(out/'Arrakis_World_Review.blend'),copy=True,relative_remap=True)
def verify():
 assert str(dune_hash())==(out/'dunes.txt').read_text()
 dome=D.objects['World | Outer dome R270'];assert len(dome.data.vertices)==16385
 # Exclude the transparent overhead shell from downward terrain rays.
 dome.hide_render=True
 tracks=audit.audit();bounds(D.collections['ARRAKIS_WALL_PREVIEW_v1'],tracks)
 dome.hide_render=False
 # Existing flight envelope and conservative interpolation pad fit well inside the inscribed dome.
 for path in tracks:
  r=max((p-C).length for p in path)
  print('maximum radius',r,'conservative remaining dome margin',269.9-r-7.84)
  assert r+7.84<269.9
 for c in ['02 | Encircling Shield Wall','03 | Outer canyons and ridges']:
  for o in D.collections[c].objects:
   assert max((o.matrix_world@v.co-C).length for v in o.data.vertices)<269.9
 s.frame_set(1);print('Dunes unchanged. Camera, wings and formation verified.')
if __name__=='__main__':layout()
