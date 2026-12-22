from lanes import *
paved=g.from_wkb((P/'road.wkb').read_bytes());g.prepare(paved)
a=np.load(P/'static.npz');q=a['xyz'];tags=a['tags']
oa=read('obstacles');bound=np.load(P/'bounds.npy')
# The passenger deck and apron are support surfaces. Keep all above-road solids.
good=np.array([not oa[i][1].startswith(('Octagon • passenger field | Slate','Grand berth | Single deck')) for i in tags])
static=np.r_[g.convex_hull(g.linestrings(q[good,:,:2])),g.convex_hull(g.linestrings(bound[:,:,:2]))]
st=g.STRtree(static)
cp=np.load(P/'pilot.npz')
frames=cp['frames']-1
cam=cp['matrix'];eye=cam[:,:3,3]*1.5-origin;rot=cam[:,:3,:3]
def screen(a):
 p=a['xy'][frames];v=np.column_stack([p,np.full(len(p),2.55)])-eye
 x,y,z=np.einsum('ij,ijk->ik',v,rot).T
 z=-z;r=cp['lens']/np.maximum(z,1.)/36.
 x=x*r-cp['shift'][:,0];y=(y*r-cp['shift'][:,1])*16/9
 w=np.abs(x);h=np.abs(y)
 # Broadside reads longer than nose-on, and the panel hides the very bottom.
 forward=np.column_stack([np.cos(a['yaw'][frames]),np.sin(a['yaw'][frames])])
 size=norm(np.array([14.,14.])*np.stack([np.sum(forward*rot[:,:2,0],axis=1),np.sum(forward*rot[:,:2,1],axis=1)],axis=1))+2.8
 pix=size*r*1920
 useful=(z>1)&(z<3400)&(w<.46)&(h<.42)&(y>-.31)&(frames<5759)
 a['projection']=np.where(useful,pix,0.)
 return a['projection']
def heading(yaw):return np.column_stack((np.cos(yaw),np.sin(yaw)))
def passes(i,a):
 xy=a['xy'];h=a['yaw'];v=a['speed']
 if np.max(np.abs(xy[:,1]))>7650:return 'edge'
 if np.min(norm(xy-np.array(fleet[1]['start'][:2])))<22:return 'concourse'
 rate=np.gradient(h)*fps
 if np.max(abs(rate)/np.maximum(v,.12))>.185 or np.max(abs(np.gradient(rate)*fps))>.42:return "tight"
 if max(np.max(np.abs(v*rate))/2.2,np.max(np.abs(rate))/.55,np.max(np.abs(np.gradient(v)*fps))/2.4)>1:return 'agility'
 # Pre-screen three longitudinal stations at every ~2.5 m.
 p=xy[::4];u=heading(h[::4]);n=right(u)
 profile=np.array([p+dx*u+dy*n for dx in (-7.75,0,7.75) for dy in (-2.42,2.42)])
 if not g.contains_xy(paved,*profile.reshape(-1,2).T).all():return 'edge'
 center=g.LineString(p)
 if len(st.query(center,predicate='dwithin',distance=4.95)):return 'solid'
 return ''
def clearance(a,b):
 # Inflated pair of capsules on every frame. Also reserve distance fore/aft
 # against closing traffic and prevent delayed releases into a crossing.
 d=a['xy']-b['xy'];cent=np.sum(d*d,axis=-1)
 if cent.min()>45**2:return True
 ids=np.where(cent<45**2)[0];d=d[ids];f=heading(a['yaw'][ids]);u=heading(b['yaw'][ids])
 par=np.sum(f*u,1)
 same=par>.96
 back=np.abs(np.sum(d*right(f),1));side=np.abs(np.sum(d*right(u),1))
 keep=same&(np.minimum(back,side)<5.1)&(cent[ids]<(20+np.maximum(a['speed'][ids],b['speed'][ids])*1.3)**2)
 if keep.any():return False
 if ((np.abs(par)<.92)&(cent[ids]<22**2)).any():return False
 gap=[]
 for e in (f,u):
  l=np.abs(np.sum(d*e,1))-(7.9+7.9*np.abs(par)+2.85*np.abs(np.sum(f*right(u),1)))
  t=np.abs(np.sum(d*right(e),1))-(2.85+2.85*np.abs(par)+7.9*np.abs(np.sum(f*right(u),1)))
  gap.extend([l,t])
 return np.min(np.max(gap,0))>0
def run():
 result={};coverage=np.zeros(len(frames));usage=collections.Counter();stats=collections.Counter()
 # Hardest / most localised starts first. Prefer an unobstructed staggered pass
 # through previously unseen parts of the camera frustum, close to home districts.
 for i in [2,3,4,5,40,37,39,32,34,27,8,10,12,21,22,23,9,11,6,7]+[j for j in range(6,41) if j not in (40,37,39,32,34,27,8,10,12,21,22,23,9,11,6,7)]:
  r=random.Random(161100+i)
  top=-1e9;winner=None;count=0;tries=collections.Counter()
  for j in range(32 if i<6 else 192):
   if count>=(2 if i<6 else 19):break
   a=route(i,r,j)
   if a is None:continue
   reason=passes(i,a)
   if reason:tries[reason]+=1;continue
   if not all(clearance(a,b) for b in result.values()):tries['pair']+=1;continue
   pix=screen(a);count+=1
   density=np.minimum(pix/13,2.25)**1.4/(1.+coverage*.65)
   score=min(4.,density.sum()/25.)+1.55*min(pix.max()/18.,1.6)-a['home']/670. - .47*sum(usage[k] for k in a['ids'][:3])+.2*min(2,len(a['waits']))+.075*min(6,len(a['crossings']))
   if score>top:top=score;winner=a
  stats.update(tries)
  if not winner:
   print('FAILED',i,tries,flush=True);continue
  a=result[i]=winner
  pix=a['projection'];coverage+=(pix>6)
  usage.update(a['ids'][:3])
  print('%02d %4dm shift %4dm journey %.1fm/s %d junctions %d stops %.1fpx @%.2fs'%(i,a['home'],a['dist'][-1],max(a['speed']),len(a['crossings']),len(a['waits']),pix.max(),pix.argmax()/4),tries,flush=True)
 print('selection',len(result),coverage.max(),np.sum(coverage>0)*.25,stats,flush=True)
 np.savez(P/'selected.npz',**{str(i):np.column_stack((a['xy'],a['yaw'],a['speed'],a['dist']))for i,a in result.items()})
 dump('routes',{i:{k:v for k,v in a.items() if k not in ['xy','yaw','speed','dist','projection']}|{'peak_px':a['projection'].max(),'frame':int(frames[a['projection'].argmax()]+1)} for i,a in result.items()})
 assert len(result)==39
if __name__=='__main__':run()
