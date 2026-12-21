from pathlib import Path
exec((Path(__file__).parent/'base.py').read_text(encoding='utf-8-sig'))
from mathutils import Matrix
from mathutils.bvhtree import BVHTree
def gid(i):return next(c for c in D.collections if c.name.startswith(str(i)+' |'))
def pts(o):
 a=np.empty(len(o.data.vertices)*3,np.float32);o.data.vertices.foreach_get('co',a)
 M=np.array(o.matrix_world)
 return (a.reshape(-1,3)@M[:3,:3].T+M[:3,3]-[X,Y,0])*U
rot=pi/18;rt=np.array([[cos(rot),-sin(rot),0],[sin(rot),cos(rot),0],[0,0,1]])
def loc(p):return p@rt
def orient(x,y,z):return (x*cos(rot)-y*sin(rot),y*cos(rot)+x*sin(rot),z)

def extent(v):return np.round(np.r_[v.min(0),v.max(0)],2).tolist()

# Shared scene contract and version checks
BASE='Arrakis_1_22_1_East_Quarter'
ROOT=out; W=out/'Wards123'
DEST=out/'Arrakis_1_23_0_Five_Districts.blend'
# Residential rows, street screens and vendor stalls. 54 is the displaced passenger crowd.
CLEAR=(54,81,82,83,84,85,111,112,115,117,120,121,133,141,142,143,144,145,146,147,148,149,154,162,240,241,333,371,372,373,374,375,376,377,378)
def verify_base():
 assert Path(D.filepath).stem==BASE
 expected=(W/'backup.sha256').read_text(encoding='utf-8-sig').strip().lower()
 assert expected==hashlib.sha256(Path(D.filepath).read_bytes()).hexdigest()==hashlib.sha256((W/'Backup_1_22_1_East_Quarter.blend').read_bytes()).hexdigest()
def export_manifest():
 # Recover boulevard centrelines from the built meshes, including historic offsets.
 paths=[]
 def route(p,w):
  if len(p)>1:paths.append([p,float(w)])
 for k in (114,131,161,334):
  o=next(o for o in gid(k).objects if o.name.endswith('Umber paving'));v=pts(o)[:,:2];path=[];width=0
  for face in o.data.polygons:
   if len(face.vertices)!=4:continue
   a,b,c,d=v[list(face.vertices)]
   w=math.dist(a,b)
   if w>130 or w<5 or math.dist(a,d)>1500 or abs(math.dist(c,d)-w)>6:continue
   p,q=((a+b)/2).tolist(),((c+d)/2).tolist()
   if not path or math.dist(path[-1],p)>.15 or abs(width-w)>1.5:
    route(path,width);path=[p];width=w
   path.append(q)
  route(path,width)
 for path in [[(3370,1610),(3830,1610),(5920,1610)],[(4810,520),(4810,2790)],[(3930,1966.4),(5890,2397.6)],[(3830,-4520),(3830,1610)]]:route(path,33)
 print('trunks',len(paths),'metres',round(sum(math.dist(a,b) for p,w in paths for a,b in zip(p,p[1:]))))
 limits=[]
 for i in (41,43,101,103,105,331,328,132,155,228,324,325,326,351,153,118,52,92,221,301):
  sets=[pts(o) for o in gid(i).objects if o.type=='MESH' and not o.hide_render]
  if not sets:continue
  a=np.vstack(sets)
  print('limits',i,extent(loc(a) if i in [41,43,101,103,105,331,328] else a))
 tracks=[]
 for name in ['Passage | Airframe','Return | Duncan']+['Return | Escort '+str(i) for i in range(1,5)]:
  ob=D.objects[name];ad=ob.animation_data;fc=ad.action.layers[0].strips[0].channelbag(ad.action_slot).fcurves
  a=np.array([[f.evaluate(j) for j in range(1,s.frame_end+1)] for f in fc if f.data_path=='location']).T
  p=(a-[X,Y,0])*U;tracks.append(p)
  close=p[(p[:,2]<94)&(np.abs(p[:,0])<8100)&(p[:,1]>-16500)]
  if len(close):print('low',name,extent(close))
 np.save(W/'tracks.npy',np.array(tracks))
 # Terrain triangles above datum, retaining enough perimeter to avoid any edge intersections.
 hazards=[]
 for i in [23,24,201,202,302]:
  high=[]
  for o in gid(i).objects:
   if o.type!='MESH' or o.hide_render:continue
   a=pts(o);x,y,z=a.T
   mask=(z>-.1)&((x*x+y*y<8190**2)|((x>1100)&(x<6200)&(y<-8000)&(y>-16100)))
   if mask.any():high.append(a[mask])
  if high:
   a=np.vstack(high);print('relief',i,len(a),extent(a));hazards.extend(np.unique(np.round(a[:,:2]/40)*40,axis=0).tolist())
 (W/'survey.json').write_text(json.dumps({'roads':paths,'relief':hazards}),encoding='utf8')
