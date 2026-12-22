from pathlib import Path
import sys,json,numpy as np,collections,math
W=Path('Efficiency132Route')
def read(n):return json.loads((W/(n+'.json')).read_text('utf8'))
A=np.load(W/'inventory.npz')
B=A['bounds']; O=read('inventory');o=O['objects'];m=O['meshes'];j,k=A['refs'].T;M=A['transforms']
C=np.array([q['c'].split(' |')[0] for q in o])

sys.path.insert(0,str(Path('Roads129/deps').resolve()))
import shapely as g
V=Path('Surfaces19/Foundry154')
def dump(n,q):(V/(n+'.json')).write_text(json.dumps(q,ensure_ascii=False,indent=1),encoding='utf8')
def say(*a):print(*a,flush=True)
P=np.load('Surveyor1314/plots.npy')[:,:4]
poly=g.polygons(P);mid=P.mean(1);pt=g.points(mid)
N=read('../Surveyor1314/network')['paths'];spec=read('../Surveyor1314/profiles')
L=np.array([g.LineString(r['points']) for r in N]);width=np.array([spec[r['type']]['width']/2 for r in N])
lt=g.STRtree(L);tree=g.STRtree(poly)
tri=np.array([u['tri'] for u in m])[k]
idx=np.where((tri>0)&np.isin(C[j],['383','384','385','386','387']))[0]
xy=(M[idx,:,3]-[5,52+8046.72/1.5,0])*1.5
ii,dd=g.STRtree(g.points(xy[:,:2])).query_nearest(pt,return_distance=True)
say('matches',ii.shape,dd.max(),(dd>.005).sum())
pick=idx[ii[1,np.argsort(ii[0])]]

assert len(set(pick))==31653 and dd.max()<.004
cells=g.get_parts(g.polygonize(g.get_parts(g.node(g.multilinestrings(L)))))
ptree=g.STRtree(pt)
# Exclude active vehicles, the new market, dynamic footprints, spaceport and major compounds.
other=np.isin(C[j],['442','411','412','413','446','427','403','394','362'])
obstacles=g.box(B[other,0]-1,B[other,1]-1,B[other,3]+1,B[other,4]+1)
ot=g.STRtree(obstacles)
motion=np.load(W/'moving.npy')
low=motion[(motion[:,:,2]<115)&(motion[:,:,5]>1)]
air=g.STRtree(g.box(low[:,0]-28,low[:,1]-28,low[:,3]+28,low[:,4]+28))
def free(q,ids):
 if len(ot.query(q,predicate='intersects')) or len(air.query(q,predicate='intersects')):return False
 if set(tree.query(q,predicate='intersects'))-ids:return False
 l=lt.query(q,predicate='dwithin',distance=20)
 return not (g.distance(q,L[l])<width[l]+1.25).any()

data=read('../Underworks133/candidates')
surf=np.load('Surveyor1314/surface.npz')
road=np.concatenate([g.polygons(surf[key+'xy'][surf[key+'tri']]) for key in ['industrial','main','trail']])
rt=g.STRtree(road)
# Use the actual module transforms, including asymmetric houses, to confirm the top deck supports them.
box=np.array([u['corners'] for u in m])[k[pick]]@M[pick,:,:3].transpose(0,2,1)+M[pick,:,3][:,None,:]
box=(box-[5,52+8046.72/1.5,0])*1.5
H=g.convex_hull(g.multipoints(box[:,:,:2]));ht=g.STRtree(H)


fr=np.load(W/'frames.npy')
old=read('../Underworks133/choices')
used=set(u for e in old for u in e['plots'])
lots=[g.Polygon(v['shape']).union(g.Polygon(v['pad'])) for v in old]
preserve=g.STRtree(lots)
people=read('../Habitation134/placement')
protected=g.STRtree([g.Point(v['p'][:2]).buffer(4) for v in people])
# Reject parcels whose protected neighbours or features would collide with the new footprint.
names=C[j[pick]]
def proposal(ids,seed):
 i=np.array([int(q) for q in ids if q not in used and names[q] in ('384','385','386') and not o[j[pick[q]]]['module'].startswith('Caravan')],int)
 if len(i)<3 or len(i)>64:return
 c=mid[i].mean(0)
 if max(abs(c[0]),abs(c[1]))>7600 or (abs(c[0])<1530 and abs(c[1])<1700) or (c[0]>3220 and c[1]<-2660) or (abs(c[0])<350 and c[1]<-3400):return
 if np.max(np.abs(box[i,:,2].min(1)))>1.2:return
 hull=g.convex_hull(g.multipoints(box[i,:,:2].reshape(-1,2)))
 if not 3150<hull.area<117000:return
 rng=np.random.default_rng(seed)
 angle=g.orient_polygons(hull)
 # Vertical access cores let the mass keep its edge on narrow streets.
 for margin in [11,8,6,4.6,3.6,2.65]:
  r=g.orient_polygons(angle.buffer(margin,quad_segs=3,join_style='round').simplify(.24))
  f=r.buffer(.77)
  if len(rt.query(f,predicate='intersects')) or len(preserve.query(f,predicate='dwithin',distance=3)):continue
  if set(ht.query(f,predicate='dwithin',distance=1.4))-set(i):continue
  if len(ot.query(f,predicate='intersects')) or len(air.query(f,predicate='intersects')) or len(protected.query(f,predicate='intersects')):continue
  depth=margin*.64
  cap=r.buffer(-depth,join_style='mitre')
  if not g.covers(cap.buffer(-.32),H[i]).all():continue
  v=np.array(r.exterior.coords[:-1]);length=np.linalg.norm(v-np.roll(v,1,axis=0),axis=1)
  if max(length)<26:continue
  h=int(min((depth*9+18),hull.area**.5*.62,80)*rng.uniform(.77,1.1))
  h=max(16,round(h/4)*4)
  top=max(B[pick[i],5])+h+4
  lo,bt,hi,up=f.bounds
  if g.intersects(f.buffer(8),g.points(fr[fr[:,4]<top+10,2:4])).any():continue
  return dict(id=seed,h=h,center=c.tolist(),plots=i.tolist(),area=hull.area,shape=v.tolist(),cap=list(cap.exterior.coords[:-1]),inset=depth,top=float(top),roadGap=float(rt.query_nearest(f,return_distance=True)[1].min()))
sites=[];regions=[]
def add(i,seed):
 u=proposal(i,seed)
 if not u:return False
 p=g.Polygon(u['shape'])
 if len(regions)>0 and g.distance(p,regions).min()<3.6:return False
 sites.append(u);regions.append(p);used.update(u['plots']);return True
order=sorted(enumerate(cells),key=lambda u:-u[1].area)
for ci,cell in order:
 if not 4000<cell.area<330000:continue
 ids=ptree.query(cell,predicate='contains')
 add(ids,ci)
say('whole',len(sites),sum(len(u['plots']) for u in sites))
for ci,cell in order:
 if not 10000<cell.area<450000:continue
 ids=ptree.query(cell,predicate='contains')
 if sum(x not in used for x in ids)<6:continue
 for off in [0,1]:
  d=mid[ids]
  axis=np.linalg.svd(d-d.mean(0),full_matrices=False)[2][off]
  cut=d@axis
  for j0,z0 in enumerate([ids[cut<=np.median(cut)],ids[cut>np.median(cut)]]):
   if len(z0)>=4:add(z0,10000*(1+off*2+j0)+ci)
 if len(sites)>475:break
inds={};counter=collections.Counter()
for ix,q in enumerate(j):
 if tri[ix]>0:inds[ix]=counter[q];counter[q]+=1
for u in sites:
 u['raise']=[[o[j[pick[q]]]['name'],inds[pick[q]],M[pick[q],:,3].tolist()] for q in u['plots']]
say('candidates',len(sites),sum(len(u['plots']) for u in sites),collections.Counter(u['h'] for u in sites),max(u['area'] for u in sites))
say('regions',collections.Counter(tuple(np.floor(np.array(u['center'])/2500).astype(int).tolist()) for u in sites))
dump('options',sites)
