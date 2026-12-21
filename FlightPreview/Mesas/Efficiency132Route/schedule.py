from pathlib import Path
import sys,json,numpy as np,collections,math
W=Path('Efficiency132Route')
def read(n):return json.loads((W/(n+'.json')).read_text('utf8'))
A=np.load(W/'inventory.npz')
B=A['bounds']; O=read('inventory');o=O['objects'];m=O['meshes'];j,k=A['refs'].T;M=A['transforms']
C=np.array([q['c'].split(' |')[0] for q in o])

import time,csv
F=np.load(W/'frames.npy')
cuts=read('cuts')
assert len(F)==5760 and len(cuts)==38
tri=np.array([v['tri'] for v in m])[k]
empty=(tri==0)&np.isin(C[j],['102','383','384','385','386','387','442'])
indices=np.flatnonzero(~empty)
center=(B[indices,:3]+B[indices,3:])/2
rad=np.linalg.norm(B[indices,3:]-B[indices,:3],axis=1)/2
cl=C[j[indices]]
crowd=cl=='102'
homes=np.isin(cl,['383','384','385','386','387'])
markets=cl=='442'
# One conservative bounding ball per 14m crowd cell. Other placements are individually measured.
grid=np.floor(center/14)
grid[~crowd,2]=1000000+np.arange(sum(~crowd))
keys,rev=np.unique(grid,axis=0,return_inverse=True)
count=np.bincount(rev)
mean=np.array([np.bincount(rev,weights=u)/count for u in center.T]).T.copy(order='C')
r=np.zeros(len(count));sr=r.copy();high=r.copy()
np.maximum.at(r,rev,rad+np.linalg.norm(center-mean[rev],axis=1));np.maximum.at(sr,rev,rad)
np.maximum.at(high,rev,B[indices,5]-B[indices,2])
dyn=O["dynamic"];mov=np.load(W/'moving.npy',mmap_mode='r')
di=np.isin(j[indices],dyn);dlook=np.array([dyn.index(u) for u in j[indices][di]])
dr=rev[di];assert np.all(count[dr]==1)
eligible=(crowd|homes|markets)&~di
flags=np.zeros((38,len(count)),'?');peak=np.zeros((38,len(count)),'f');visible=np.zeros((38,len(count)),np.uint16)
lead=np.full((38,len(count)),65535,np.uint16);last=np.zeros_like(lead)
frames=[];t=time.time()
with (W/'frame_masks.bin').open('wb') as masks:
 for row in F:
  f,g=map(int,row[:2]);lo=mov[f-1,dlook,:3];hi=mov[f-1,dlook,3:]
  mean[dr]=(lo+hi)*.5;r[dr]=sr[dr]=np.linalg.norm(hi-lo,axis=1)/2
  L,R,D,T,nr,far=row[14:20];mat=row[5:14].reshape(3,3)
  x,y,z=mat@mean.T-(mat@row[2:5])[:,None];z=-z
  slack=np.minimum(np.minimum((x-L*z)/math.hypot(1,L),(R*z-x)/math.hypot(1,R)),np.minimum((y-D*z)/math.hypot(1,D),(T*z-y)/math.hypot(1,T)))
  slack=np.minimum(slack,np.minimum(z-nr,far-z))+r
  v=slack>=0
  # Protect nearby geometry, potential shadow casters and edge-of-frame reflections.
  keep=(slack>=-(155+3*high+.09*abs(z)))|((x*x+y*y+z*z)<(750+r)**2)
  p=2*sr*(1920/(R-L))*math.hypot(1,max(abs(L),abs(R),abs(D),abs(T)))/np.maximum(z-r,nr)
  flags[g]|=keep
  visible[g]+=v
  np.minimum(lead[g],f,where=v,out=lead[g]);np.maximum(last[g],f,where=v,out=last[g])
  np.maximum(peak[g],np.minimum(p,1920),where=v,out=peak[g])
  masks.write(np.packbits(v,bitorder='little').tobytes())
  frames.append((f,g+1,int(count[v].sum()),int(count[keep].sum()),round(float(max(p[rev[crowd]]*v[rev[crowd]])),4) if f%12==0 else ''))
  if f%720==0:print('scan',f,time.time()-t,flush=True)
# Shade and LOD stay stable throughout each shot. No changes during head turns.
peak=peak[:,rev];visible=visible[:,rev];flags=flags[:,rev];lead=lead[:,rev];last=last[:,rev]
limits=np.where(crowd,1.65,np.where(markets,14.,24.))
state=np.where(flags,np.where(peak<limits,1,2),0).astype('u1')
# Keep full figures when they resolve above the threshold and retain the full market if close.
state[:,~eligible]=2
assert not np.any((state==0)&(visible>0))
assert not np.any((state==1)&(peak>=limits))
np.savez_compressed(W/'schedule.npz',idx=indices,rev=rev,frame_bits=len(count),eligible=eligible,state=state,projected_px=peak,visible_frames=visible,first=lead,last=last)
with (W/'frames.csv').open('w',newline='') as out:
 w=csv.writer(out);w.writerow(['frame','cut','inside_bound','with_margin','pilgrim_px_every12']);w.writerows(frames)
report=[]
for g,c in enumerate(cuts):
 stop=cuts[g+1]['first']-1 if g<37 else 5760
 stat=dict(cut=g+1,name=c['name'],start=c['first'],end=stop,controller=c['cockpit'],in_view=int((visible[g]>0).sum()),off=int(np.sum(state[g]==0)),reduced=int(np.sum(state[g]==1)),full=int(np.sum(state[g]==2)),crowd_in_view=int(np.sum((visible[g]>0)&crowd)),crowd_active=int(np.sum((state[g]>0)&crowd)),crowd_px=round(float(peak[g,crowd].max()),3),homes_active=int(np.sum((state[g]>0)&homes)),traders_active=int(np.sum((state[g]>0)&markets)))
 report.append(stat)
print(len(indices),eligible.sum(),len(rev),len(count),report[0],report[27])
(W/'cuts_report.json').write_text(json.dumps(report,indent=1,ensure_ascii=False),encoding='utf8')
