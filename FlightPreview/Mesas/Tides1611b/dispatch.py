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

rng=np.random.default_rng(1161102);uniform=rng.uniform
routes=load(P/'paths.json')
def ramp(v):return np.maximum(v,0)+np.maximum(.55-np.abs(v),0)**3/(6*.55**2)
def progress(t,pause,wait):return t-ramp(t-pause)+ramp(t-pause-wait)
def station(t,x):return x['Start']+x['Pace']*progress(t,x['Rest'],x['Wait'])
actors=[];count=0;ts=np.arange(0,278.1,.25)
for lane,m in enumerate(routes):
 label=m['district'];market=label=='Palace market';court=label=='Pilgrimage';watch=label=='North watch'
 prior=None
 length=m['length']
 lead=uniform(.83,.99) if court else uniform(.94,1.13) if market else uniform(1.04,1.30)
 gap=uniform(3,13)
 while True:
  guard=(watch and count%2==0) or (label=='Palace approach' and count%5==0) or (market and count%9==0)
  kind='patrol' if guard else 'pilgrim' if court else 'shopper' if market else 'resident'
  size=int(rng.integers(5,11) if court else rng.integers(3,7) if guard else rng.integers(3,8) if market else rng.integers(2,6))
  t0=uniform(34,240);w=0. if guard else uniform(7.,24.) if market else uniform(1.6,5.5) if uniform()<.43 else 0.
  pace=lead+uniform(-.073,.073)
  t=progress(ts,t0,w)*pace
  start=gap if prior is None else max(prior-t)+gap
  if start+t[-1]+size*1.80+2>length:break
  for j in range(size):
   if j:start+=1.83 if guard else uniform(1.15,1.88)
   # Keep a little gap between the silhouettes of families. A guard file
   # has tighter alignment and recognisable dark green clothing.
   tone=9 if guard else int(rng.choice([0,1,2,3,4,5,6,7,8],p=[.18,.14,.07,.13,.15,.08,.09,.06,.1]))
   drift=m['halfWidth']-(.1 if court else .15)
   bias=uniform(-drift,drift) if not guard else uniform(-.06,.06)
   actors.append(dict(Lane=lane,Start=start,Pace=pace,Rest=t0,Wait=w,
     Offset=bias,Step=uniform(4.25,5.4),Seed=uniform(-3,3),Robe=tone,Size=uniform(.95,1.05) if guard else uniform(.872,1.063),
     Action=kind,Group=count))
  prior=t+start;count+=1
  gap=uniform(3.5,13.5) if court else uniform(5,18) if market else uniform(14,43) if watch else uniform(9,37)
print(len(actors),count)
from collections import Counter
print(Counter(a['Action'] for a in actors))
print(Counter(routes[a['Lane']]['district'] for a in actors))
(P/'walkers.json').write_text(json.dumps(actors,indent=1))
