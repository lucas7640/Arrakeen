from pathlib import Path
import bpy
out=Path(__file__).parent/'Watch141'
for p in out.glob('*.png'):
 if p.stem.startswith('check'):continue
 a=bpy.data.images.load(str(p));w,h=a.size;a.scale(425,int(h*425/w));a.filepath_raw=str(out/('check'+p.name));a.save()


from pathlib import Path
exec((Path(__file__).parent/'base.py').read_text(encoding='utf-8-sig'))
exec((out/'bz_map.py').read_text(encoding='utf-8-sig'))
def layer(k):return next(c for c in D.collections if c.name.startswith(str(k)+' |'))

C=cos(pi/18);S=sin(pi/18)
def rot(x,y):return C*x-S*y,S*x+C*y
def top(x,y,ns):
 return max([unit(p)[2] for n in ns for o in layer(n).objects if o.type=='MESH' and not o.hide_render for h,p,_,idx in [o.ray_cast(Vector(pos(x,y,9000)),Vector((0,0,-1)))] if h],default=0)

track=(np.loadtxt(out/'Arcade13/formation.csv',delimiter=',',skiprows=1)[:,1:].reshape(-1,3)-[X,Y,0])*U
assert s.camera.name=='Passage | Pilot' and s.frame_end==7200 and s.render.fps==24
for k in range(250,255):
 gap=1e8
 for o in layer(k).objects:
  pts=np.array([unit(o.matrix_world@Vector(v)) for v in o.bound_box])
  gap=min(gap,np.linalg.norm(np.maximum(np.maximum(pts.min(0)-track,track-pts.max(0)),0),axis=1).min())
 print(k,gap-16)
for f in [3860,4250,4500,4800,6600]:
 s.frame_set(f)
 for j,name in enumerate(['Kestrel | Camera follower','L1 | Formation','L2 | Formation']):
  assert dist(unit(D.objects[name].matrix_world.translation),track[(f-1)*3+j])<.01
print('camera samples PASS')
for sign in [-1,1]:
 print('bases',top(*rot(sign*748,-790),[41]),top(*rot(sign*649,735),[41,103]))

