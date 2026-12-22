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

import collections
src=np.load(P/'saved.npz');mx=src['matrix'];f=src['frames']
saved=mx[:,:,:3,3]*1.5-[7.5,8124.72,0]
actors=load(P/'walkers.json')
walks=np.load(P/'walks.npz');meta=load(P/'paths.json')
data=np.load(C/'evaluated.npz')
def ramp(v):return np.maximum(v,0)+np.maximum(.55-np.abs(v),0)**3/(6*.55**2)
def station(t,a):
 z=t-a['Rest'];return a['Start']+a['Pace']*(t-ramp(z)+ramp(z-a['Wait']))
ts=np.arange(6672)/24.
errors=[];gaps=[];dray=[];end=[];align=[]
for lane,route in enumerate(meta):
 rows=[(i,a)for i,a in enumerate(actors) if a['Lane']==lane]
 if not rows:continue
 c=walks[str(lane)]
 d=np.r_[0,np.cumsum(norm(np.diff(c,axis=0)))]
 walk=np.array([station(ts,a)for i,a in rows])
 gaps.append(np.diff(walk,axis=0).min())
 end.append(d[-1]-walk.max())
 assert walk.min()>0 and walk.max()<d[-1]
 x=walk[:,f-1];j=np.clip(d.searchsorted(x,side='right')-1,0,len(d)-2)
 tan=unit(c[j+1]-c[j])
 q=c[j]+(x-d[j])[:,:,None]*tan
 amp=np.array([a['Offset'] for i,a in rows])[:,None]+.075*np.sin(.093*((x-np.array([a['Start']for i,a in rows])[:,None])*np.array([a['Step']for i,a in rows])[:,None]+np.array([a['Seed']for i,a in rows])[:,None]))
 q[:,:,:2]+=side(tan[:,:,:2])*amp[:,:,None]
 ix=[i for i,a in rows]
 errors.append(norm(q-saved[:,ix].transpose(1,0,2)).max())
 align.append(np.sum(unit(mx[:,:,:2,1][:,ix].transpose(1,0,2))*tan[:,:,:2],axis=-1).min())
 # Check all half-second positions against the Dray transforms at the same time.
 t=walk[:,::12];j=np.clip(d.searchsorted(t,side='right')-1,0,len(d)-2)
 xy=c[j,:2]+(t-d[j])[:,:,None]*unit(c[j+1,:2]-c[j,:2])
 lo,hi=xy.min((0,1))-22,xy.max((0,1))+22
 for k in data.files:
  a=data[k][::12];ix=np.where(((a[:,:2]>lo)&(a[:,:2]<hi)).all(1))[0]
  if len(ix)==0:continue
  forward=np.column_stack([np.cos(a[ix,5]),np.sin(a[ix,5])])
  diff=xy[:,ix,:]-a[ix,:2]
  distances=np.stack([np.sum(diff*forward,axis=-1),np.sum(diff*side(forward),axis=-1)],-1)
  closest=norm(np.maximum(0.,abs(distances)-[7.25,1.78])).min()-route['halfWidth']-.44
  dray.append(closest)
print('travel position error',max(errors),'alignment',min(align),'min in-line spacing',min(gaps),'end',min(end),'nearest transport',min(dray))
assert max(errors)<.03 and min(align)>.995 and min(gaps)>1.08 and min(dray)>1.
assert norm(src['gaze'][0,:,:3,3]-src['gaze'][1,:,:3,3]).max()<.0001
assert np.allclose(src['gaze'][0],src['gaze'][-1])
summary=dict(walkers=len(actors),groups=len(set(a['Group']for a in actors)),lanes=len(meta),movement=collections.Counter(a['Action']for a in actors),districts=collections.Counter(meta[a['Lane']]['district']for a in actors),minLongitudinalSpacingM=float(min(gaps)),estimatedDrayClearanceAt2HzM=float(min(dray)),BlenderFrames=f.tolist(),maxPathErrorM=float(max(errors)),minHeadingAgreement=float(min(align)),verifiedActionCount=load(P/'signature.json')[1])
(P/'verified.json').write_text(json.dumps(summary,indent=2))
