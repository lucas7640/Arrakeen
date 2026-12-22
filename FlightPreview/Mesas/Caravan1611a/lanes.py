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

# Road measurements use Surveyor's city-local metres. GL world transformation at bake.
total=6672;fps=24
main=roads('main')
pieces=g.get_parts(g.line_merge(g.MultiLineString(list(main))))
segments=[np.array(l.coords) for l in pieces]
junctions=collections.defaultdict(list)
for i,l in enumerate(segments):
 for sign in (1,-1):junctions[tuple(l[::sign][0])].append((i,sign))
def smooth(z,sig):
 n=int(np.ceil(3.7*sig));w=np.exp(-.5*(np.arange(-n,n+1)/sig)**2);w/=sum(w)
 return np.convolve(np.pad(z,(n,n),mode='edge'),w,mode='valid')
def between(t,s,v):return np.stack([np.interp(t,s,a) for a in v.T],-1)
def chain(a):return np.r_[0,np.cumsum(norm(np.diff(a,axis=0)))]
def dedup(v):return v[np.r_[True,norm(np.diff(v,axis=0))>1e-6]]
def extend(ids,signs,start,amount,r):
 # Travel along connected edges, preferring moderate turns over hairpins.
 i=ids[0];a=segments[i][::signs[0]]
 c=chain(a);j=np.searchsorted(c,start,side='right')
 a=dedup(np.vstack([between(start,c,a),a[j:]]))
 if len(a)<2:return None
 markers=[]
 for _ in range(40):
  s=chain(a);p=tuple(a[-1])
  if s[-1]>amount:break
  candidates=[];weights=[]
  u=unit(a[-1]-between(s[-1]-35,s,a))
  for k,sig in junctions[p]:
   if k in ids:continue
   b=segments[k][::sig]
   dot=u@unit(between(35,chain(b),b)-a[-1])
   if dot<-.34:continue
   candidates.append((k,sig,b));weights.append((.78+.65*dot)*min(1,pieces[k].length/80+.05))
  if not candidates:break
  k,sig,b=r.choices(candidates,weights)[0]
  markers.append(float(s[-1]))
  ids.append(k);signs.append(sig)
  a=np.vstack([a,b[1:]])
 return a,markers
def bend(v,marks,off):
 # Average right-hand lane samples before reparameterizing by distance.
 # Enough curvature for a 14 m hull, and no instantaneous yaw at polyline knots.
 t=chain(v);q=np.arange(0,t[-1],1.)
 if len(q)<420:return
 a=between(q,t,v)
 d=unit(np.gradient(a,axis=0))
 a+=off*right(d)
 b=np.stack([smooth(x,12.7) for x in a.T],-1)
 s=chain(b)
 if np.min(np.diff(s))<.06:return
 stations=np.arange(20,s[-1]-19,.5)
 b=between(stations,s,b)
 # Fair the lane itself rather than filtering yaw independently. Re-station
 # the corrected arc and derive its tangents to avoid sideways drift.
 b=np.column_stack([smooth(x,8.0) for x in b.T])
 r=chain(b);arc=np.arange(6.,r[-1]-6.,.5)
 b=between(arc,r,b)
 heading=np.unwrap(np.arctan2(*np.gradient(b,axis=0).T[::-1]))
 markers=np.interp(np.interp(marks,q,s),stations,r)-arc[0]
 return b,arc-arc[0],heading,markers
def travel(d,p,h,run):
 j=np.clip((run*2).astype(int),0,len(d)-2);t=(run*2-j)[:,None]
 u=.5*np.column_stack([np.cos(h),np.sin(h)])
 return p[j]+t*t*(3.-2*t)*(p[j+1]-p[j])+t*(1.-t)*((1.-t)*u[j]-t*u[j+1])
def motion(curve,vmax,r,delay,terminal=False,port=False):
 p,d,h,nodes=curve
 curvature=np.gradient(h,.5)
 # Slow through each significant change in direction. On the approach leave
 # a full vehicle length before the crossing, with headway for the next vehicle.
 bendlimit=np.sqrt(r.uniform(1.42,1.8)/np.maximum(np.abs(curvature),1.e-6))
 v=vmax*(.96+.037*np.sin(d/r.uniform(109,202)+r.uniform(0,6))+.019*np.cos(d/75))
 v=np.minimum(np.minimum(v,bendlimit),.35/np.maximum(np.abs(curvature),1e-6))
 if port:v=np.minimum(v,np.where(d<(1450 if port==2 else 553),7.8,30.))
 if terminal:v=np.minimum(v,np.where(d>d[-1]-900,8.7,30.))
 # Comfort limited acceleration envelope from both ends. Discrete full stops
 # use finite arrival times. Each stop contributes one dwell station.
 stops=[];last=-600
 for n in nodes:
  if n<67 or n>d[-1]-60 or n-last<100:continue
  j=int(round(n*2));turn=abs(h[min(len(h)-1,j+92)]-h[max(0,j-92)])
  v[max(0,j-35):j+35]=np.minimum(v[max(0,j-35):j+35],r.uniform(5.9,8.1) if turn>.56 else r.uniform(8.2,11.5))
  if n-last>575 and (r.random()<(.70 if turn>.54 else .36) or port or terminal):
   stop=j-54
   stops.append((stop,r.uniform(1.8,4.3)))
   v[stop]=0.;last=n
 if delay:v[0]=0.
 v[-1]=0.
 def envelope(y,rate):
  z=np.arange(len(y))*rate
  return np.minimum.accumulate(y-z)+z
 v2=envelope(envelope(v*v,r.uniform(1.08,1.54))[::-1],r.uniform(1.36,1.88))[::-1]
 v=np.sqrt(np.maximum(v2,0))
 arr=np.r_[0,np.cumsum(1./np.maximum(.01,v[1:]+v[:-1]))]+delay
 dd=d.copy()
 for j,wait in stops[::-1]:
  dd=np.insert(dd,j+1,d[j]);arr=np.insert(arr,j+1,arr[j]);arr[j+1:]+=wait
 # Smooth in time for gentle starts and braking, including at dwell boundaries.
 t=np.arange(-72,total+72)/fps
 timeline=np.interp(t,arr,dd)
 if not delay:timeline[t<0]=v[0]*t[t<0]
 run=np.maximum(0.,smooth(timeline,.54*fps)[72:-72])
 speed=np.gradient(run)*fps
 yaw=np.interp(run,d,h)
 return dict(xy=travel(d,p,h,run),yaw=yaw,speed=speed,dist=run,time=arr[-1],
             waits=[float(d[i]) for i,w in stops if d[i]<run[-1]-2],
             crossings=[float(x) for x in nodes if 0<x<run[-1]])
# Construct the city and terminal routes from their stored path coordinates.
def selected(i):
 if i in [2,3]:
  # The two terminal runs depart west on the same side. The service Dray
  # loops through the southern service link, then merges behind the royal.
  if i==2:v=[[4370,-3910],[4104,-3910],[4104,-4520],[3830,-4520],[3830,-3910],[3830,-3016]]
  else:v=[[4470,-3910],[4104,-3910],[3830,-3910],[3830,-3016]]
  assert g.LineString(v).difference(g.union_all(np.r_[roads('industrial'),main])).length<.001
  return np.vstack([v,segments[200][1:]]),list(chain(np.asarray(v))[1:]),[199,200]
 if i in [4,5]:
  v=np.vstack([segments[144][::-1],segments[94][1:]])
  return (v if i==4 else v[::-1]),[pieces[144 if i==4 else 94].length],[144,94] if i==4 else [94,144]
def route(i,r,attempt):
 home=np.array(fleet[i]['start'][:2]);off=r.uniform(4.2,5.9)
 base={'civic':12.6,'service':11.0,'royal':14.4}[fleet[i]['name'].split(' | ')[0].split()[-1]]
 vmax=r.uniform(.88,1.12)*base
 delay=r.uniform(1,8) if r.random()<.12 else 0.
 if i<6:
  v,marks,ids=selected(i)
  if i==4:
   v=np.vstack([between(65,chain(v),v),v[chain(v)>65]])
   marks=[pieces[144].length-65]
  if i==5:
   skip=950.;v=np.vstack([between(skip,chain(v),v),v[chain(v)>skip]]);marks=[marks[0]-skip]
   vmax=14.65
  if i==2:delay=0.
  if i==3:delay=3.
  if i==4:vmax=8.1;delay=11.
  signs=[]
 else:
  pt=g.Point(home)
  nearby=np.argsort(g.distance(pieces,pt)+np.maximum(0,250-g.length(pieces))*.65)
  k=nearby[int(min(len(nearby)-1,r.expovariate(1./min(8,1.1+attempt*.092))))]
  l=pieces[k]
  if l.length<45:return
  near=l.project(pt)
  sign=r.choice([1,-1])
  start=np.clip((near if sign>0 else l.length-near)+r.uniform(-400,380),0,l.length-36.)
  ids=[int(k)];signs=[sign]
  raw=extend(ids,signs,start,5400,r)
  if raw is None:return
  v,marks=raw
  if chain(v)[-1]<max(2050,vmax*213):return
 c=bend(v,marks,off)
 if c is None:return

 a=motion(c,vmax,r,delay,terminal=i==5,port=i if i in (2,3) else 0)
 if i>5 and a['time']<279:return
 a.update(ids=ids,signs=signs,offset=off,delay=delay,home=norm(home-a['xy'][0]),vmax=vmax)
 return a
