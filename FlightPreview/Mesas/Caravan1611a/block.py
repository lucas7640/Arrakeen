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

obs=read('obstacles')
# Cull to the road corridors before spatially indexing the obstacle geometry.
network=np.array([g.LineString(r['points']) for r in paths if r['type']!='trail'])
index=g.STRtree(network)
faces=[];tag=[]
for k,(i,name,parent,m) in enumerate(obs):
 M=np.array(m)
 if np.linalg.norm(M[:2,3]*1.5-origin[:2])>14000:continue
 d=np.load(P/'geo'/(str(i)+'.npz'));v=(d['v']@M[:3,:3].T+M[:3,3])*1.5-origin
 a=v[d['t']];z=a[:,:,2];x,y=a[:,:,:2].mean(1).T
 terminal=(x>3860)&(x<6500)&(y>-5660)&(y<-3730)
 a=a[(z.max(1)>np.where(terminal,1.84,.775))&(z.min(1)<np.where(terminal,5.6,4.8))&(np.abs(x)<8100)&(np.abs(y)<7900)]
 if not len(a):continue
 lo=a[:,:,:2].min(1);hi=a[:,:,:2].max(1)
 mask=g.box(*lo.min(0),*hi.max(0))
 if not len(index.query(mask,predicate='dwithin',distance=13)):continue
 small=norm(hi-lo)<3
 pts=g.points((lo[small]+hi[small])*.5)
 large=g.box(*lo[~small].T,*hi[~small].T)
 ids=[]
 for b,base in [(pts,small),(large,~small)]:
  if len(b):ids.extend(np.where(base)[0][np.unique(index.query(b,predicate='dwithin',distance=13)[0])])
 if len(ids):
  faces.append(a[ids]);tag.append(np.ones(len(ids),'i')*k)
f=np.vstack(faces);tags=np.concatenate(tag)
print('nearby',len(f),len(faces),flush=True)
polys=g.convex_hull(g.linestrings(f[:,:,:2]))
sel=np.unique(index.query(polys,predicate='dwithin',distance=9)[0])
print('near lane',len(sel),flush=True)
print([(obs[i][1],n) for i,n in collections.Counter(tags[sel]).most_common(25)])
np.savez(P/'static.npz',xyz=f,tags=tags)
if (P/'sites.npz').exists():
 d=np.load(P/'sites.npz');a=d['bounds'];po=g.convex_hull(g.linestrings(a[:,:,:2]))
 sub=np.unique(index.query(po,predicate='dwithin',distance=12)[0])
 print('instances',len(sub),collections.Counter(d['names'][d['ids'][sub]].tolist()).most_common(16))
 np.save(P/'bounds.npy',a[sub])
