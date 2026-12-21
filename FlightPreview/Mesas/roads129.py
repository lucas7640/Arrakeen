"""Crossroads road compiler. Run with the bundled Python from the Mesas folder.
Edit Roads129/profiles.json or network.json, run this file and then install129.py in Blender.
Only the output cache and validation reports are regenerated here."""
from pathlib import Path
import sys,numpy as np,json,math
from math import *
from collections import Counter,defaultdict
W=Path(__file__).resolve().parent/'Roads129';sys.path.insert(0,str((W/'deps').resolve()))
import shapely as g
from shapely import LineString,Point,Polygon,box
def read(n):return json.loads((W/(n+'.json')).read_text())


def analyse(edges):
 nodes=defaultdict(list)
 for i,line in enumerate(edges):
  for p in [line.coords[0],line.coords[-1]]:nodes[p].append(i)
 cc=[]; unseen=set(range(len(edges)))
 while unseen:
  c=set();q=[unseen.pop()]
  while q:
   i=q.pop();c.add(i)
   for p in (edges[i].coords[0],edges[i].coords[-1]):
    for j in nodes[p]:
     if j in unseen:unseen.remove(j);q.append(j)
  cc.append(c)
 return nodes,sorted(cc,key=len,reverse=True)
def normalize(lines):return g.get_parts(g.union_all(lines,grid_size=.01))

PROFILES=read('profiles')
def place(path,road_type):
 """Only road constructor. Path in metres, no per-reach profile overrides."""
 assert road_type in PROFILES
 line=LineString(path)
 assert line.is_simple and line.length>.001 and line.is_valid
 return road_type,line
def check(net):
 assert set(PROFILES)=={'industrial','main','trail'}
 roads=[place(p['points'],p['type']) for p in net['paths']]
 tags,edges=map(np.asarray,zip(*roads))
 nodes,cc=analyse(edges)
 destinations={tuple(r['point']):r['site'] for r in net['destinations']}
 # Check terminal coordinates against the surveyed destination register and actual facade positions.
 sites={tuple(r['point']):r['site'] for r in read('sites')}
 bad_sites=[p for p,k in destinations.items() if sites.get(p)!=k or len(nodes.get(p,[]))!=1]
 loose=[p for p in nodes if len(nodes[p])==1 and p not in destinations]
 split=normalize(edges)
 missed=len(split)!=len(edges) or abs(sum(g.length(edges))-sum(g.length(split)))>.01
 issues={'dangling':loose,'bad_sites':bad_sites,'disconnected':[[list(edges[min(group)].coords[0]),len(group)] for group in cc[1:]],'duplicate_or_unregistered_intersection':bool(missed)}
 summary={'paths':len(edges),'nodes':len(nodes),'components':len(cc),'destinations':len(destinations),'km':{k:round(g.length(edges[tags==k]).sum()/1000,3) for k in PROFILES},**issues,'errors':sum(len(v) if isinstance(v,list) else int(v) for v in issues.values())}
 (W/'graph.json').write_text(json.dumps(summary,indent=2))
 print('Graph',str(summary)[:550],flush=True)
 if summary['errors']: raise ValueError('Graph failed. See graph.json')
 return tags,edges,summary
def surface(tags,edges,report):
 paths={};out={};masks={};skins={};stock=None
 # Buffer each centreline only once. The higher-duty class owns the actual shared junction.
 for k in ['industrial','main','trail']:
  spec=PROFILES[k];ls=edges[tags==k]
  skin=g.buffer(ls,spec['width']/2,cap_style='round',join_style='bevel',quad_segs=3)
  sheet=g.union_all(skin,grid_size=.01)
  sheet=g.set_precision(sheet,0)
  # Trim at entry thresholds and property lines, never extrude through a home.
  if k!='industrial':
   lots=g.polygons(np.load(W/'plots.npy'))
   ids=np.unique(g.STRtree(lots).query(ls,predicate='dwithin',distance=spec['width']/2)[1])
   if len(ids): sheet=g.difference(sheet,g.union_all(lots[ids]))
  sheet=g.set_precision(g.set_precision(sheet,.01),0)
  if stock is None:mask=sheet;stock=sheet
  else:mask=sheet.difference(stock);stock=stock.union(sheet)
  masks[k]=mask;skins[k]=sheet
  print(k,round(mask.area),g.get_num_coordinates(mask),flush=True)
 print('road bed',len(g.get_parts(stock)),flush=True)
 assert len(g.get_parts(stock))==1
 overlap=sum(masks[a].intersection(masks[b]).area for a in masks for b in masks if a<b)
 assert overlap<.001,overlap
 report['surface_components']=len(g.get_parts(stock));report['overlap_m2']=round(overlap,6)
 # Generate edge inlays as coplanar partitions. No floating decals or duplicate faces.
 for k,mask in masks.items():
  spec=PROFILES[k]
  inner=g.buffer(skins[k],-spec['edge'],join_style='bevel',quad_segs=2)
  body=mask.intersection(inner);edge=mask.difference(body)
  tiles=[];matid=[];area=0
  for zone,poly in enumerate([body,edge]):
   # Split long facets at ramps for reliable interpolation and contact.
   q=g.segmentize(poly,5 if k=='industrial' else 26)
   tt=g.constrained_delaunay_triangles(g.get_parts(q))
   tri=g.get_coordinates(tt).reshape(-1,4,2)[:,:3]
   d=tri[:,1]-tri[:,0];e=tri[:,2]-tri[:,0];z=d[:,0]*e[:,1]-d[:,1]*e[:,0]
   area+=abs(z).sum()/2;tri[z<0]=tri[z<0,::-1]
   tiles.append(tri);matid.append(np.full(len(tri),zone,np.float32))
  assert abs(area-mask.area)<.01,(k,area,mask.area)
  t=np.vstack(tiles)
  v,idx=np.unique(np.round(t.reshape(-1,2),4),axis=0,return_inverse=True)
  ix=idx.reshape(-1,3);ok=(ix[:,0]!=ix[:,1])&(ix[:,1]!=ix[:,2])&(ix[:,2]!=ix[:,0])
  out[k+'xy']=v;out[k+'tri']=ix[ok].astype(np.int32);out[k+'inlay']=np.concatenate(matid)[ok]
  print(k,len(v),sum(ok),flush=True)
 # Turn the exterior boundary into a foundation without interior partition walls.
 loops=g.get_rings(g.get_parts(stock))
 line=g.segmentize(loops,6)
 a,i=g.get_coordinates(line,return_index=True);pairs=np.stack([a[:-1],a[1:]],axis=1)[i[:-1]==i[1:]]
 ks=tags[g.STRtree(edges).nearest(g.points(pairs.mean(1)))]
 for k in masks:out[k+'side']=pairs[ks==k]
 import hashlib
 out['source']=hashlib.sha256((W/'network.json').read_bytes()+(W/'profiles.json').read_bytes()).hexdigest()
 np.savez(W/'surface.npz',**out)
 (W/'validated.json').write_text(json.dumps(report,indent=2))
 print('Validated',report,flush=True)
if __name__=='__main__':
 tags,edges,report=check(read('network'))
 if '--check' not in sys.argv:surface(tags,edges,report)
