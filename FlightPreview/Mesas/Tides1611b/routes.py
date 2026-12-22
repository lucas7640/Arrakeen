import numpy as np,json,sys,math
from pathlib import Path
P=Path(__file__).resolve().parent;C=P.parent/"Caravan1611a"
sys.path.insert(0,str(P.parent/'Roads129/deps'))
import shapely as g
def load(f):return json.loads(f.read_text('utf8'))

def norm(p):return np.linalg.norm(p,axis=-1)
def unit(p):return p/np.maximum(1.e-12,norm(p)[...,None])
def sample(x,curve):
 d=np.r_[0,np.cumsum(norm(np.diff(curve,axis=0)))]
 return np.stack([np.interp(x,d,v)for v in curve.T],-1)
def tang(a):return unit(np.gradient(a,axis=0))
def side(a):return np.stack([a[...,1],-a[...,0]],-1)
def smooth(a):
 h=np.arange(-10,11);k=np.exp(-.5*(h/3.)**2);k/=k.sum()
 return np.stack([np.convolve(np.pad(v,10,mode='edge'),k,mode='valid') for v in a.T],-1)
rr=np.deg2rad(10)
rot=np.array([[np.cos(rr),-np.sin(rr)],[np.sin(rr),np.cos(rr)]])

main=[g.LineString(r['points'])for r in load(C/'network.json')['paths'] if r['type']=='main']
links=g.get_parts(g.line_merge(g.MultiLineString(main)))
road=g.from_wkb((C/'road.wkb').read_bytes());g.prepare(road)
bed=np.load(C/'bed.npy')
notflat=g.STRtree(g.polygons(bed[bed[:,:,2].max(1)>.054,:,:2]))
ob=np.load(C/'static.npz')['xyz']
bounds=np.load(C/'bounds.npy')
bl=g.STRtree(np.r_[g.convex_hull(g.linestrings(ob[:,:,:2])),g.convex_hull(g.linestrings(bounds[:,:,:2]))])
traffic=np.load(C/'evaluated.npz')
tr=[g.Point(4347.,-3933.5)]
for k in traffic.files:
 d=traffic[k][::4]
 front=np.column_stack([np.cos(d[:,5]),np.sin(d[:,5])])
 for length in [-7,-3.5,0,3.5,7]:
  tr.append(g.LineString(d[:,:2]+length*front))
# Short linked pieces keep long vehicle trajectories out of unrelated queries.
lines=[tr[0]]
for line in tr[1:]:
 p=g.get_coordinates(line)
 lines.extend(g.LineString(p[j:j+65]) for j in range(0,len(p)-1,64))
dr=g.STRtree(lines)
out=[];land=[]
def save(name,code,xy,z,limit=1):
 a=np.column_stack([xy,np.broadcast_to(z,len(xy))]);length=float(g.length(g.LineString(xy)))
 land.append(dict(district=name,link=int(code),length=length,halfWidth=limit))
 out.append(a)
print('loaded',len(bl.geometries),len(lines),flush=True)
# Open gaps at the actual 10-degree angle of the resized square.
a=np.load(P/'congregation.npz');court=np.vstack([a[k] for k in a.files if 'Courtyard' in k])
figs=g.STRtree(g.points(court[:,:2]))
pieces=np.load(P/'court.npz')
pave=g.union_all([g.convex_hull(g.MultiPoint(pieces[k][:,:,:2].reshape(-1,2))) for k in pieces if k.endswith('Blue gray') and k.startswith('Court paving')])
for x,back in [(1042.65,0),(1135.06,0),(1138.06,1),(1229.58,0)]:
 y=np.linspace(-742,-208,268)[::(-1 if back else 1)]
 xy=np.stack([x+.12*np.sin(y/24),y],1)@rot.T
 l=g.LineString(xy)
 assert g.covers(pave,l) and not len(dr.query(l,predicate='dwithin',distance=4.25))
 print('aisle',x,figs.query_nearest(l,return_distance=True)[1].min(),bl.query_nearest(l,return_distance=True)[1].min(),flush=True)
 save('Pilgrimage',-1,xy,.249,.53 if x<1100 or x>1200 else .33)
# Screen free pavement for two-way civilian movement on the outside edge of the road.
districts=[('Palace market',[144]),('Southern arrival',[159,160,151,158,157,150,125,152,155,156]),
 ('Concourse approach',[200,201,186,167,183]),('East wards',[212,214,230,218,211,226,225,210,209,228,221]),
 ('North watch',[185,173,184,194,199,180,174,178,193,181,59,71,49,60]),
 ('West wards',[45,28,43,22,61,91,94,82,30,69,67,58,53,62]),
 ('Palace approach',[148,136,94,164,183])]
taken=[]
for name,ids in districts:
 n=0
 for j in ids:
  l=links[j];a=g.get_coordinates(l)
  if l.length<470:continue
  q=np.arange(0,l.length,2.);mid=smooth(sample(q,a));normal=side(tang(mid))
  for sig in [1,-1]:
   v=smooth(mid+sig*10.96*normal)
   good=g.contains_xy(road,*v.T)&(np.abs(v[:,1])<7130)
   good&=norm(np.gradient(tang(v),axis=0))<.089
   pts=g.points(v)
   for tree,r in [(dr,4.38),(bl,1.77),(notflat,1.76),(figs,2.05)]:
    good[tree.query(pts,predicate='dwithin',distance=r)[0]]=False
   for prev in taken:
    if g.distance(prev,l)<50:good &= g.distance(pts,prev)>4.
   patches=np.split(ix:=np.where(good)[0],np.where(np.diff(ix)>1)[0]+1)
   for h in sorted(patches,key=len,reverse=True):
    if len(h)<216:break
    start=int(h[0]+5)
    if j==200:start=int(h[0]+6)
    stop=min(int(h[-1]-5),start+(440 if j==144 else 332))
    xy=v[start:stop:sig] if sig==1 else v[start:stop][::-1]
    trail=g.LineString(xy)
    if not trail.is_simple or trail.length<408 or not g.covers(road,trail.buffer(1.5)):continue
    if len(dr.query(trail,predicate='dwithin',distance=4.35)):continue
    if len(bl.query(trail,predicate='dwithin',distance=1.65)):continue
    if g.distance(g.Point(4347,-3933.5),trail)<12:continue
    save(name,j,xy,.052,.73);n+=1;taken.append(trail)
    break
  if n>=6:break
 print(name,n,[(a['link'],int(a['length']))for a in land if a['district']==name],flush=True)
np.savez(P/'walks.npz',**{str(j):a for j,a in enumerate(out)})
(P/'paths.json').write_text(json.dumps(land,indent=1))
print('lanes',len(out),flush=True)
