"""Deck-space gait solve. Run using Blender 5.3 -b --factory-startup -P strideC.py."""
from pathlib import Path
import numpy as np, math
from mathutils import Matrix, Vector
P=Path(__file__).resolve().parent
q=np.load(P.parent/'Hayt_Gait_192a'/'baseline.npz')
s=dict(np.load(P/'audit.npz'));s.update(np.load(P/'Review_08'/'verifiedb.npz'));out=P/'Review_08c'
a=np.load(out/'anchors.npz')
N=list(q['names']);parent=dict(zip(N,q['parents']));rest=dict(zip(N,s['rest']));H={j:m[:3,3] for j,m in rest.items()}
st=6469; pose=s['pose'];basis=s['basis']
F=np.diag([-1.,-1.,1.,1.]);F[:3,3]=[0,67.72,-23.3635]
old=F@a['mx']; inv=np.linalg.inv; length=np.linalg.norm;pi=math.pi
sides={'l':1,'r':-1}
def R(k,d):return np.array(Matrix.Rotation(math.radians(float(d)),3,k))
def T(r,p):
 a=np.eye(4);a[:3,:3]=r;a[:3,3]=p;return a
def unit(v):return v/length(v)
def mix(a,b,w):return a+(b-a)*w
def ease(u):
 u=min(1,max(0,u));return u*u*(3-2*u)
def turn(a,b):return np.array(Vector(a).rotation_difference(Vector(b)).to_matrix())
def blend(a,b,w):
 if w>=1:return b
 if w<=0:return a
 return np.array(Matrix(a).to_quaternion().slerp(Matrix(b).to_quaternion(),w).to_matrix())
def base(f,j):
 v=old[f-6390]@pose[f-6480,N.index(j)]@inv(rest[j])
 return v[:3,:3]/1.5, v[:3,:3]@H[j]+v[:3,3]
def child(pose,k,j):return pose[k][1]+pose[k][0]@((H[j]-H[k])*1.5)
# Contact positions in metres, not attached to a moving image or sky.
def time(f):
 return f+18*ease((f-6150)/318)*(1-ease((f-6474)/96))
def parent_m(f):
 t=time(f);i=int(t)-6390;h=t-int(t)
 return mix(old[i],old[i+1],h) if h else old[i]
M=np.load(out/'retimed.npy')
steps={'r':[(6466,2.638,-.119,93.5),(6488,4.023,-.104,93.6),(6513,5.542,-.102,94.0),(6538,7.068,-.106,93.0),(6562,8.529,-.117,81.0)],
       'l':[(6451,1.75,.10,83.),(6477,3.36,.100,83.),(6500,4.757,.105,83.),(6525,6.276,.103,83.8),(6550,7.805,.107,83.7),(6574,8.405,.111,81.0)]}
# Rigid boot with raised fore sole. Fit a plane through the heel and ball.
def shoe(sd):
 v=q['sole_'+sd]*1.5
 a=v-H['foot_'+sd]*1.5
 r=R('Z',90-11.9*sides[sd]);z=a@r.T
 toe=z[:,0]>.08;lo=-5.;hi=0.
 for i in range(25):
  angle=(lo+hi)/2; p=z@R('Y',-angle).T
  if p[toe,2].min()>p[~toe,2].min():hi=angle
  else:lo=angle
 return a,angle
shoes={sd:shoe(sd) for sd in sides}
def off(t):return 13.2 if t==6550 else (12.55 if t==6466 else 14.0 if t==6538 else 14.4)
def station(sd,k,f):
 t,x,y,yaw=steps[sd][k];dt=f-t
 end=k==len(steps[sd])-1
 # Hold midstance exactly. Rock onto outside contact and finish over the toe.
 u=ease(dt/3.5); release=min(1,max(0,(dt-off(t)+5.7)/5.7))**1.60 if not end else 0.
 pitch=(1-u)*(11.5 if not end else 2.75)-release*(38 if t<6550 else 21)
 tilt=-sides[sd]*1.95*(1-u)
 a,flat=shoes[sd];r=R('Y',-flat)@R('Z',yaw)
 p=a@r.T
 ori=R('X',tilt)@R('Y',-pitch)@r
 w=a@ori.T
 idx=np.argmin(w[:,2])
 pos=np.array([x,y,.00025])-np.r_[p.mean(0)[:2],w[:,2].min()]
 pos[:2]+=(p[idx]-w[idx])[:2]
 return ori,pos
def foot(sd,f):
 ss=steps[sd];k=max([i for i,row in enumerate(ss) if row[0]<=f] or [0])
 t=ss[k][0];sg=sides[sd];a,flat=shoes[sd]
 if k==len(ss)-1 or f<=t+off(t):return station(sd,k,f)
 b=ss[k+1][0];u=(f-t-off(t))/(b-t-off(t))
 r0,p0=station(sd,k,t+off(t));r1,p1=station(sd,k+1,b)
 # Toe trails through early swing, then clear under the hip before heel contact.
 short=t==6550
 r=R('Y',(16 if short else 38)*math.sin(pi*u)*(1-u)**2-.85*math.sin(pi*u)**2)@blend(r0,r1,ease(u))
 v=mix(p0,p1,ease(u)-.033*math.sin(pi*u)**2);v[1]+=sg*.006*math.sin(u*pi)**2
 v[2]=.00025+(.017 if short else .033)*math.sin(u*pi)**1.45-(a@r.T)[:,2].min()
 return r,v
def byphase(f):
 contact=sorted(t for stepsd in steps.values() for t,*_ in stepsd)
 return np.interp(f,contact,(np.arange(len(contact))-1)*pi)
def ik(g,sd,r,ank):
 thigh='thigh_'+sd;calf='calf_'+sd;ft='foot_'+sd;sg=sides[sd]
 hip=child(g,'pelvis',thigh);a=H[calf]-H[thigh];b=H[ft]-H[calf]
 v=ank-hip;ll=length(v);d=v/ll
 h=(ll*ll+2.25*(a@a-b@b))/(2*ll);rad=math.sqrt(max(0,2.25*(a@a)-h*h))
 pole=np.array([1,sg*.09,0]);knee=hip+d*h+rad*unit(pole-d*(d@pole))
 ta=R('Z',90-sg*4)
 g[thigh]=turn(ta@a,knee-hip)@ta,hip
 g[calf]=turn(ta@b,ank-knee)@ta,knee
 g[ft]=r,ank
def solve(f):
 ph=byphase(f);walk=1-ease((f-6553)/16)
 pr,pp=base(max(f,6480),'pelvis')
 # Integral of a smooth velocity fade into the old greeting.
 u=np.clip((f-6558)/16,0.,1.);vel=(8.4255-3.6171-.064)/78
 x=3.6171+vel*(f-6488)-(vel-.008)*16*(u**3-.5*u**4)
 pelvis=np.array([x,.004-.026*math.sin(ph-.38)*walk,1.0285-.018*math.cos(2*ph-.52)])
 pelvis[2]+= .016*ease((f-6561)/10)
 pelvis=mix(pelvis,pp,ease((f-6567)/7))
 rp=R('Y',3.75*walk)@R('X',-2.55*math.sin(ph-.32)*walk)@R('Z',90+7.8*math.cos(ph+.14)*walk)
 rp=blend(rp,pr,ease((f-6560)/13))
 shoes_f={sd:foot(sd,f) for sd in sides}

 if f<6477:
  fade=ease((f-6469)/8)
  v,p=base(f+18,'pelvis')
  rp=blend(v,rp,fade)
  pelvis=mix(p,pelvis,fade)
  pelvis[0]=2.2766+.098*(f-6469)-.0156/8*(f-6469)**2
  for sd,(r,ank) in shoes_f.items():
   v,p=base(f+18,'foot_'+sd);r=blend(v,r,fade)
   ankle=mix(p,ank,fade);sole=shoes[sd][0]
   ankle[2]=.00025-(sole@r.T)[:,2].min() + (0 if sd=='r' else mix(max(0.,p[2]+(sole@v.T)[:,2].min()),max(0.,ank[2]+(sole@shoes_f[sd][0].T)[:,2].min()),fade))
   shoes_f[sd]=r,ankle
 # Fit pelvis above the planted ankle, keep leg lengths exact and a soft knee.
 for sd,(_,ank) in shoes_f.items():
  j='thigh_'+sd;k='calf_'+sd;m='foot_'+sd
  lim=1.5*(length(H[k]-H[j])+length(H[m]-H[k]))-.004
  off=rp@((H[j]-H['pelvis'])*1.5)
  cap=ank[2]+math.sqrt(max(.1,lim**2-length((pelvis+off-ank)[:2])**2))-off[2]
  diff=pelvis[2]-cap
  if diff>-.016:pelvis[2]-=max(0,diff) if diff>=.016 else (diff+.016)**2/.064
 g={'pelvis':(rp,pelvis)}
 for sd in sides:ik(g,sd,*shoes_f[sd])

 thor=R('Y',7.8*walk)@R('X',1.05*math.sin(ph-.53)*walk)@R('Z',90-6.8*math.cos(ph-.35)*walk)@R('X',.3*walk)
 thor=blend(thor,base(max(f,6480),'spine_03')[0],ease((f-6551)/14))
 for j,u in zip(['spine_01','spine_02','spine_03'],[.24,.64,1.]):g[j]=blend(rp,thor,u),child(g,parent[j],j)
 for j,amount in [('neck_01',.62),('head',.31)]:
  rot=blend(R('Y',3.4*amount)@R('Z',90-2.1*amount*math.cos(ph-.48)),base(max(f,6480),j)[0],1-walk)
  g[j]=rot,child(g,parent[j],j)
 for sd,sg in sides.items():
  cl='clavicle_'+sd;u='upperarm_'+sd;l='lowerarm_'+sd
  wt=1-ease((f-6552)/(11 if sd=='r' else 15))
  cr=R('X',sg*(-2.7+.6*math.sin(ph-.6))*wt)@thor@base(max(f,6480),'spine_03')[0].T@base(max(f,6480),cl)[0]
  g[cl]=cr,child(g,'spine_03',cl)
  for j,lag,amp in [(u,.38,.18),(l,.72,.21)]:
   t=6505+(f-6488)*10/12.35-lag;lo=int(t)
   r=blend(base(lo,j)[0],base(lo+1,j)[0],t-lo)
   armDir=unit(r@(H[l if j==u else 'hand_'+sd]-H[j]))
   swing=math.cos(ph-.11*lag-.08);lead=sg*swing
   dx=(-.171+.305*lead) if j==u else (.196+.315*sg*math.cos(ph-.42))
   dy=sg*((.210-.017*lead) if j==u else (.201-.025*lead))
   want=unit([dx,dy,-math.sqrt(1-dx*dx-dy*dy)])
   r=turn(armDir,want)@r
   g[j]=blend(base(max(f,6480),j)[0],r,wt),child(g,parent[j],j)
 return g
test=range(st,6575);rows=[];dst=np.concatenate([s['pose'][7:18],s['pose']]);bb=np.concatenate([s['basis'][7:18],s['basis']])
for f in test:
 g=solve(f);z=f-st
 b={j:inv(M[z])@T(1.5*r,p-1.5*r@H[j])@rest[j]for j,(r,p)in g.items()}
 ii=f-6480 if f>=6480 else f+18-6480
 b['Root']=pose[ii,N.index('Root')]
 w=ease((f-6469)/7)*ease((6574-f)/2)
 for j in g:
  k=parent[j];loc=inv(rest[j])@rest[k]@inv(b[k])@b[j]
  a=basis[ii,N.index(j)];val=bb[z,N.index(j)]
  wt=1. if f<6477 and (j.startswith(('calf','thigh','foot','pelvis'))) and f>6469 else w
  val[:3,:3]=blend(a[:3,:3],loc[:3,:3],wt)
  if j=='pelvis':val[:3,3]=mix(a[:3,3],loc[:3,3],wt)
 for i,j in enumerate(N):
  if parent[j]:dst[z,i]=dst[z,N.index(parent[j])]@inv(rest[parent[j]])@rest[j]@bb[z,i]
np.savez(out/'walk.npz',fr=list(test),edit=list(g),names=N,pose=dst[11:],basis=bb,rest=s['rest'],mx=M,shift=[time(f) for f in range(6150,6575)])
for f in range(st,6577):
 m=M[f-st];v=m@dst[f-st];feet=[]
 for sd in 'rl':
  j='foot_'+sd;y=v[N.index(j)]@inv(rest[j])
  co=q['sole_'+sd]@y[:3,:3].T+y[:3,3];feet.extend([co[:,0].mean(),co[:,2].min()])
 if f<6484:print(f,np.round(np.r_[v[N.index('pelvis'),:3,3],feet],4))
