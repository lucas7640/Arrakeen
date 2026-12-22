import numpy as np, json,sys,math,random,collections
from pathlib import Path
P=Path(__file__).resolve().parent
sys.path.insert(0,str(P.parent/'Roads129/deps'))
import shapely as g
def read(n):return json.loads((P/(n+'.json')).read_text('utf8'))
paths=read('network')['paths']
fleet={int(k):v for k,v in read('fleet').items()}
def roads(kind):return np.array([g.LineString(r['points']) for r in paths if r['type']==kind])

origin=np.array([7.5,8124.72,0])
def norm(v):return np.sqrt(np.sum(v*v,axis=-1))
def unit(v):return v/np.maximum(norm(v)[...,None],1e-10)
def right(v):return np.stack([v[...,1],-v[...,0]],-1)
def field(n,pts):
 d=np.load(P/(n+'.npz'))
 return d['v'][d['t']]
def dump(n,d):(P/(n+'.json')).write_text(json.dumps(d,ensure_ascii=False,indent=1),encoding='utf8')

# Reconstruct the footprint from the actual upward facing triangles, including trimmed setbacks.
aa=[];tt=[]
for k in ('main','industrial'):
 a=field(k,None)
 b=a[:,1,:2]-a[:,0,:2];c=a[:,2,:2]-a[:,0,:2]
 area=b[:,0]*c[:,1]-b[:,1]*c[:,0]
 print(k,len(area),np.sum(area>0),np.sum(area<0),flush=True)
 pos=a[area>1e-6]
 tt.append(pos)
 polys=g.polygons(pos[:,:,:2])
 x=g.union_all(polys,grid_size=.005)
 print(g.is_valid_reason(x),x.area,len(g.get_parts(x)),flush=True)
 if not x.is_valid:x=g.make_valid(x,method='structure',keep_collapsed=False)
 aa.append(x)
road=g.union_all(aa,grid_size=.01)
# Submillimetre cracks at material boundaries aren't physical road edges.
road=road.buffer(.025,quad_segs=2).buffer(-.025,quad_segs=2)
print('road',g.is_valid_reason(road),road.area,len(g.get_parts(road)),flush=True)
(P/'road.wkb').write_bytes(g.to_wkb(road))
t=np.concatenate(tt)
np.save(P/'bed.npy',t)
