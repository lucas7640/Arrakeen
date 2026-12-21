"""Connect the former reserve and grade paths up to the civic entrances. Metres."""
from pathlib import Path
from math import *
import json,sys
def approaches(P,catalog,survey):
 # Isolate the same oriented-footprint tests used by plan123.
 path=Path(__file__).with_name('plan123.py')
 rules=path.read_text(encoding='utf-8-sig').split('def push(')[0]
 mod={'__file__':str(path)}
 exec(rules,mod)
 used=mod['used'];rect=mod['rect'];span=mod['span'];res=mod['res']
 for x,y,a,k,w in P['central']:res.put(rect(x,y,k*w,7,a,1))
 footprints=[]
 for z,n,x,y,a,sx,sy,sz in P['plots']:
  t,w,d,h,_=catalog[n];rec=rect(x,y,w*sx,d*sy,a,1.2)
  used.put(rec);footprints.append(rec)
 def free(p,q,w,ignore=None):
  b=span(p,q,w,1.0)
  if res.occupied(b):return False
  for key in used.cells(b):
   for o in used.grid.get(key,()):
    if o is not ignore and mod['hit'](o,b):return False
  return True
 extras=[]
 targets=[(5920,1610,0),(4810,520,-pi/2),(4810,2790,pi/2),(3930,1966.4,pi+.216),(5890,2397.6,.216),(-188.65,-7651.4,-.30),(379.76,-7733.12,pi-.25)]
 for x,y,a in targets:
  base=(x,y);start=(x-5*cos(a),y-5*sin(a))
  candidates=[]
  for p,w in P['network']:
   for t in p:
    l=dist(t,base)
    if l>360 or l<20:continue
    dot=((t[0]-x)*cos(a)+(t[1]-y)*sin(a))/l
    if dot<.19 or (y<-7400 and (t[0]-x)*cos(a)<50):continue
    candidates.append((l*(1.65-dot),t,dot,l))
  if y<-7400:
   for j in (-7686,-7678,-7670,-7650,-7698,-7640):
    candidates.append((-100+abs(j+7680),[0,j],1.,abs(x)))
  done=False
  for width in [18,13,9,7]:
   for _,pt,dot,l in sorted(candidates):
    for d in [min(l*.54,68),min(l*.21,27),0]:
     mid=(x+d*cos(a),y+d*sin(a))
     if not free(start,mid,width) or not free(mid,pt,width):continue
     extras.append(([start,mid,pt],width));done=True;break
    if done:break
   if done:break
  if not done:print('No direct link',base)
 print('Through connections',extras,flush=True)
 # Find the first road in front of a building. Omit drives crossing a neighbouring parcel.
 index=mod['Grid']();segs=[]
 for p,w in survey['roads']+P['network']+extras:
  for u,v in zip(p,p[1:]):
   if dist(u,v)<.1:continue
   j=len(segs);segs.append((u,v,w))
   for key in index.cells(span(u,v,w)):index.grid[key].append(j)
 drives=[]
 for i,(z,n,x,y,a,sx,sy,sz) in enumerate(P['plots']):
  kind,w,d,h,_=catalog[n]
  if n.startswith(('Court','Cottage','Bazaar','Outpost')):continue
  dx,dy=sin(a),-cos(a)
  x+=dx*d*sy*.5;y+=dy*d*sy*.5
  def at(k):return x+k*dx,y+k*dy
  length=45 if n in ['Water','Fire','Watch','Caravan','Headquarters'] else 26
  long=at(length);t1=length+200.;target=None
  for key in index.cells(span((x,y),long,2)):
   for j in index.grid.get(key,()):
    (u,v),(q,r),width=segs[j]
    f=q-u;g=r-v;denom=dx*g-dy*f
    if abs(denom)<.12*hypot(f,g):continue
    t=((u-x)*g-(v-y)*f)/denom
    eta=((u-x)*dy-(v-y)*dx)/denom
    if not 0<=eta<=1 or t<=0:continue
    near=t-width*.5*hypot(f,g)/abs(denom)
    if 0<near<t1:t1=near;target=at(near+1.2)
  if t1>length or t1<2 or target is None:continue
  width=min(w*sx*.43,15 if n in ['Fire','Water','Caravan','Watch','Headquarters'] else 8.5 if kind!='Home' else 4.2)
  if not free(at(-.15),target,width,footprints[i]):continue
  drives.append([z,n,at(-.15),target,width,sz])
 return extras,drives
if __name__=='__main__' and Path(__file__).name=='links123.py':
 W=Path(__file__).parent/'Wards123'
 def read(n):return json.loads((W/(n+'.json')).read_text())
 print([len(a) for a in approaches(*map(read,('plan','library','survey')))])
