from pathlib import Path
exec((Path(__file__).parent/'base.py').read_text(encoding='utf-8-sig'))
r0=json.loads((out/'Procession/sites.json').read_text());hubs=json.loads((out/'districts.json').read_text())['hubs'];edges=r0['edges']
import heapq
graph=defaultdict(list)
for ix,(i,j) in enumerate(edges):
 d=math.dist(hubs[i],hubs[j]);graph[i].append((d,j,ix));graph[j].append((d,i,ix))
for tax in [0,100,300,500,700,850]:
 dist={};to={};corridors={}
 pq=[(0,1,1,-1,-1),(tax,0,0,-1,-1)]
 while pq:
  d,k,dest,pre,idx=heapq.heappop(pq)
  if k in dist:continue
  dist[k]=d;to[k]=dest
  if pre>=0:corridors[k]=[dest,pre,idx]
  for w,j,e in graph[k]:heapq.heappush(pq,(d+w,j,dest,k,e))
 print('Network',len(corridors),sum(to.values()))
 

