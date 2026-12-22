from select_routes import *
import itertools
from drive import elevation
post='--reopen' in sys.argv
d=np.load(P/('evaluated.npz' if post else 'poses.npz'))
grades=np.load(P/'grades.npz');keys=sorted(map(int,d.files))
assert keys==list(range(2,41))
active={i:d[str(i)] for i in keys}
stats={};pairs=[];near=[]
# 14.116 x 3.194 m including fittings. Allow for all tilt and subframe motion.
for i,a in active.items():
 x,y,z,roll,pitch,h=a.T
 assert a.shape==(6672,6) and np.isfinite(a).all()
 xy=a[:,:2];u=heading(h);n=right(u)
 corners=np.stack([xy+u*dx+n*dy for dx,dy in [(-7.70,-2.25),(7.70,-2.25),(7.70,2.25),(-7.70,2.25)]],1)
 vehicles=g.polygons(corners)
 bad=np.where(~g.covers(paved,vehicles))[0]
 hit,idx=st.query(vehicles,predicate='intersects')
 # Probe the road under centre and all four corners. A conservative whole
 # chassis minimum includes its entire roll and pitch envelope.
 pavement=grades[str(i)]
 probe=np.full(len(z),.051)
 # Only ramps / plazas differ from the common grade, checked from actual triangles.
 changed=(pavement>.05101)|((y>6700)&(abs(x)<2280))|((x>3710)&(y<-2780))
 if changed.any():probe[changed]=elevation(corners[changed].reshape(-1,2)).reshape(-1,4).max(1)
 ground=z+.8759*np.cos(roll)*np.cos(pitch)-7.061*abs(np.sin(pitch))-1.598*abs(np.sin(roll))-np.maximum(probe,pavement)
 delta=np.diff(xy,axis=0);sp=norm(delta)*fps
 f=(u[1:]+u[:-1])*.5
 slip=np.arccos(np.clip(np.sum(unit(delta)*unit(f),1),-1,1))
 away=norm(xy-fleet[1]['start'][:2])
 assert np.max(sp)<17.5 and np.min(ground)>.56 and np.min(away)>19
 assert abs(roll).max()<.043 and abs(pitch).max()<.026
 assert abs(np.diff(h)).max()*fps<.45
 stats[i]=dict(metres=round(float(sum(sp)/fps),1),speedMax=round(float(sp.max()),3),maxSlipDegAbove3ms=round(float(np.rad2deg(slip[sp>3.].max())),3),roadMiss=len(bad),staticIntersections=len(hit),groundMin=round(float(ground.min()),4))
 if len(bad) or len(hit):print('ERR',i,'edges',bad[:4],len(bad),'solids',np.unique(idx)[:5],len(hit),flush=True)
 if i%10==0:print('tested',i,flush=True)
# SAT on inflated rectangles with margin for bank and pitch. No centre-only test.
for i,j in itertools.combinations(keys,2):
 a,b=active[i],active[j];v=a[:,:2]-b[:,:2];l=norm(v)
 if l.min()>50:continue
 k=np.where(l<=50)[0];p=v[k];u=heading(a[k,5]);w=heading(b[k,5]);pro=[]
 co=np.abs(np.sum(u*w,1));si=np.abs(np.sum(right(u)*w,1))
 for e in (u,w):
  pro.append(np.abs(np.sum(p*e,1))-7.25*(1+co)-1.78*si)
  pro.append(np.abs(np.sum(p*right(e),1))-1.78*(1+co)-7.25*si)
 gap=np.max(pro,0);t=gap.argmin()
 pairs.append([round(float(gap.min()),3),i,j,int(k[t]+1)])
 if np.min(gap)<=0:print('CLASH',pairs[-1])
print('closest',sorted(pairs)[:5],flush=True)
report=dict(reopened=post,frames=total,fps=fps,vehicles=len(active),staticConcourse=1,pairsChecked=math.comb(len(active),2),minProjectionSeparation=sorted(pairs)[:8],motion=stats)
print('road misses',sum(k['roadMiss'] for k in stats.values()),'solid hits',sum(k['staticIntersections'] for k in stats.values()),'min road clearance',min(k['groundMin'] for k in stats.values()),'max slip',max(k['maxSlipDegAbove3ms'] for k in stats.values()))
dump('verified' if post else 'precheck',report)
assert not any(k['roadMiss']+k['staticIntersections'] for k in stats.values())
assert min(pairs)[0]>1.
