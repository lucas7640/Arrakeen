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


sc=read('../Surfaces19/Foundry154/districts')
fr=np.load(W/'frames.npy');areas=[];gaps=[];bads=[];n=0
for u in sc:
 r=g.Polygon(u['shape']);p=r.buffer(.71)
 i=u['plots']
 assert not rt.query(p,predicate='intersects').size
 assert not set(ht.query(p,predicate='intersects'))-set(i)
 assert g.covers(g.Polygon(u['cap']).buffer(-.32),H[i]).all()
 assert not len(ot.query(p,predicate='intersects'))
 gaps.append(float(rt.query_nearest(r,return_distance=True)[1].min()))
 if areas:assert g.distance(r,areas).min()>3.59
 areas.append(r)
 z=u['top'];x,y,e,f=p.bounds
 a=motion[(motion[:,:,0]<e+2)&(motion[:,:,1]<f+2)&(motion[:,:,3]>x-2)&(motion[:,:,4]>y-2)&(motion[:,:,2]<z+2)&(motion[:,:,5]>0)]
 if len(a) and g.intersects(p.buffer(2),g.box(a[:,0],a[:,1],a[:,3],a[:,4])).any():bads.append(u['id'])
 assert not g.intersects(p.buffer(2),g.points(fr[fr[:,4]<z+2,2:4])).any()
 n+=len(i)
out=dict(count=len(sc),raised=n,baseArea=sum(p.area for p in areas),minimumRoadClearance=min(gaps),motionFlags=bads,cameraSamples=len(fr),maxWidth=max(g.length(p) for p in areas),height=[min(q['h'] for q in sc),max(q['h'] for q in sc)])
say(out);dump('groundchecks',out)
