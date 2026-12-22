from pathlib import Path
import numpy as np, json
from math import *
P=Path(__file__).resolve().parent
N=5760
T=np.arange(N)/24.
def smooth(v,d):return np.convolve(np.pad(v,d,mode='edge'),np.ones(d*2+1)/(d*2+1),mode='valid')

def tween(a,b,t=T):
 v=np.clip((t-a)/(b-a),0,1)
 return v*v*(3-2*v)
def path(nodes,tt=T,rest=False):
 a=np.array(nodes,float);t=a[:,0];p=a[:,1:];m=np.gradient(p,t,axis=0)
 m[1:-1]=(p[2:]-p[:-2])/(t[2:]-t[:-2])[:,None]
 # Avoid overshoot at stops
 if rest:
  m[-1]=0
  m[-2]=np.sign(p[-1]-p[-2])*np.minimum(abs(m[-2]),2*abs(p[-1]-p[-2])/(t[-1]-t[-2]))
 j=np.clip(np.searchsorted(t,tt)-1,0,len(t)-2)
 h=(t[j+1]-t[j])[:,None];u=np.clip((tt-t[j])[:,None]/h,0,1)
 return (1-u)**2*((1+2*u)*p[j]+u*h*m[j])+u**2*((3-2*u)*p[j+1]-(1-u)*h*m[j+1])
def filled(a):return np.zeros(N)+a
def blend(a,b,k):return a+(b-a)*k[:,None]
def offset(q,yaw,x,a,z):
 return q+np.c_[np.cos(yaw)*x+np.sin(yaw)*a,np.sin(yaw)*x-np.cos(yaw)*a,filled(z)]
def heading(p,end,at):
 dx,dy,dz=np.gradient(p,axis=0).T
 v=np.hypot(dx,dy)
 i=int(at*24)
 y=np.unwrap(np.arctan2(-dx,dy));y[i:]=y[i-1]
 y=smooth(y,10);y+=(end+tau*round((y[i-1]-end)/tau)-y)*tween(at-2,at+1)
 roll=np.clip(smooth(np.gradient(y)*96,20),-.32,.32)*(1-tween(at-4,at))
 pitch=pi/2+np.clip(smooth(np.arctan2(dz,v+.012),14)*.64,-.32,.30)*(1-tween(at-5,at-.5))
 return np.c_[pitch,roll,y]

# Reparameterize the existing six paths, preserving landing timing.
S=path([(0,0),(11,9),(26,27),(35,37.7),(52,58),(69,78),(85,97.5),(105,121),(132,151),(149,169),(160,180),(175,191),(191,201),(207,211),(221,221),(225,225),(T[-1],T[-1])])[:,0]
assert np.min(np.diff(S))>0
data=np.load(P.parent/'Homecoming17'/'tracks.npz')
def warp(tr):return np.array([np.array([np.interp(S,T,z) for z in x.T]).T for x in tr])
old=warp(data['p']);att=warp(data['a']);Q=old[0];A=att[0]
p=[Q];a=[A]
def ease(a,b):return tween(a,b,S)
def relative(q,angles,x,up,forward):
 pitch=(angles[:,0]-pi/2)*.87;bank=angles[:,1]*.77;yaw=angles[:,2]
 right=np.c_[np.cos(yaw),np.sin(yaw),yaw*0];head=np.c_[-np.sin(yaw),np.cos(yaw),yaw*0]
 h=forward*np.cos(pitch)-up*np.sin(pitch);e=up*np.cos(pitch)+forward*np.sin(pitch)
 r=x*np.cos(bank)+e*np.sin(bank);z=-x*np.sin(bank)+e*np.cos(bank)
 return q+right*r[:,None]+head*h[:,None]+np.c_[z*0,z*0,z]
def align(u,v):return u+np.round((v-u)/tau)*tau
# Rear point, longer port arm. Wind drift small and independent on each station.
stations=[(-14,-7,78),(-85,-22,165),(-40,-11,120),(31,-13,128),(126,-18,179)]
back=[(-84,100,20),(-41,45,9),(82,63,12),(123,121,21)]
# Recover the common escort center and heading before their terminal fan.
src=Path(__file__).parent
rot=pi/18
def royal(x,y):return (x*cos(rot)-y*sin(rot),x*sin(rot)+y*cos(rot))
def land(x):return (*royal(x+.78,1051),25.07602)
way=[
(0,-7120,-19100,439),(10,-3380,-18030,364),(21,1380,-18020,487),(26,3450,-17140,418),(30,4180,-15460,280),
(33,4210,-14350,262),(36,3860,-13280,445),(44,1830,-11370,495),(51,380,-9780,350),(57,0,-8059,274),
(62,462,-6630,348),(70,2660,-5050,498),(76,3810,-3850,545),(82,5390,-1850,573),(89,5730,1330,576),(96,4420,4540,616),
(100,3250,5950,600),(105,1570,7550,625),(110,0,8730,820),(117,-2120,10060,1210),(123,-4200,10800,1630),
(128,-5670,10380,2010),(133,-6180,8770,2090),(142,-6740,5170,1460),(151,-7880,2040,1213),(159,-8840,-640,1490),
(164,-8960,-2240,1590),(170,-7610,-3130,1330),(178,-4340,-2620,884),(185,-1980,-1750,602),
(192,0,-1430,403),(198,1480,-1410,369),(203,2620,-1230,409),(207,3250,-710,471),
(211,3440,40,519),(215,3160,910,540),(219,2420,1560,530),(222,1680,1815,482),
(226,690,1830,354),(229,65,1660,251),(231,-168,1450,172),(233,-239,1260,98),
(235,*royal(-23.22,1116),51),(237,*royal(-23.22,1057),28),(238.4,*land(-24))]
spine=path(way[:way.index((100,3250,5950,600))+1]+[(104,1780,6810,468),(108,478,7090,281),(111,65,7360,143),(114,0,7590,82),(116,0,7692,55),(118,0,7725,46.72602)],rest=True)
spine=blend(data["p"][0],spine,tween(96,100))
az=heading(spine,0,114)[:,2]

sp=warp(np.array([spine]))[0]
az=np.interp(S,T,az)
for k,(x,u,f) in enumerate(stations):
 x=x+np.sin(.68*T+.68*k)*1.22+np.sin(.24*T+2*k)*1.75
 u=u+.94*np.sin(.79*T-1.07*k)+.58*np.sin(1.19*T+k)
 f=f+np.cos(.38*T+k)*3.2
 if k==0:
  free=ease(101,111)*(1-ease(219,225))
  x+=free*(-8+8*np.cos(T*.239)+6*np.sin(T*.487))
  u+=free*(-1.6+4*np.sin(.35*T))
  f+=free*(8+15*np.cos(.183*T)+5*np.sin(.48*T))
  # Slide well to port before drifting abeam of the royal deck.
  x=x+(-58-x)*ease(225.1,231)
  f=f+(6-f)*ease(226,231.8);u=u+(3-u)*ease(225.2,230.6)
  q=relative(Q,A,x,u,f)
  mix=ease(231.2,235.1)
  q=blend(q,old[k+1],mix)
  at=235.2
 else:
  b=ease(96,101)
  newA=blend(A,np.c_[pi/2+np.arctan2(np.gradient(sp[:,2]),np.linalg.norm(np.gradient(sp[:,:2],axis=0),axis=1)+.001)*.65,att[k+1,:,1],align(az,A[:,2])],b)
  q=relative(sp,newA,x,u,f)
  mix=ease(101,110.5)
  q=blend(q,old[k+1],mix)
  at=113.6
 ang=heading(q,0,float(np.interp(at,S,T)))
 ang[:,2]=align(ang[:,2],att[k+1,:,2])
 ang[:,2]=np.unwrap(ang[:,2])
 base=att[k+1].copy()
 base[:,2]=align(base[:,2],ang[:,2])
 ang=blend(ang,base,mix)
 ang[:,2]=np.unwrap(ang[:,2])
 p.append(q);a.append(ang)
p=np.array(p);a=np.array(a)
# Glance gestures measured in playback time. Positive azimuth looks to starboard.
def glance(start,peak,finish):
 return tween(start,peak)*(1-tween(peak,finish))
alive=1-tween(237,239.7)
lean=np.interp(T+1.4,T,A[:,2])-A[:,2]
anticipation=np.clip(-np.degrees(smooth(lean,10))*.78,-12,12)
yaw=(.8*np.sin(T*.57)+.41*np.sin(T*1.31)+anticipation)*alive
pitch=-10.4+(.52*np.cos(.94*T)+.18*np.sin(2.05*T))*alive
for start,peak,end,dy,dp in [
 (4.2,5.55,7.3,-9,-2),(12.8,14.1,16.1,16,1.4),
 (25.7,29.9,32.3,40,-7),(40.7,42,44.4,-12,-3),
 (53.6,55,57.3,-8,-4),(61.4,64.9,68.1,24,-8),
 (74,76.1,78.4,-16,-4),(84,85.6,87.5,-6,1.3),
 (86.6,88.6,91.2,-32,-5),(104,106.6,110,-17,-4.5),
 (115.9,118.2,120.5,20,-7),(126,128,131,-22,-4),
 (137.1,138.8,141,11,1.5),(148,150.8,154,-26,-6),
 (161,162.6,164.5,-9,-3),(170.7,175.4,179.6,-46,-7.6),
 (188.4,191.8,195.7,-24,-4),(201.8,206.1,210.5,-48,-17.5),
 (214.3,216.1,218.9,-14,-5),(224,226.7,229.4,-18,-1.2),
 (231.2,232.7,234.9,-7,-5),(237.9,239.2,241,-5,-1)]:
 g=glance(start,peak,end);yaw+=dy*g;pitch+=dp*g
roll=.56*A[:,1]-.024*np.radians(yaw)+np.radians(.23*np.sin(.79*T))*alive
eyeRot=np.c_[np.radians(pitch),-np.radians(yaw),roll]
eyeLoc=np.c_[.038*np.sin(np.radians(yaw))+.002*np.cos(1.3*T)*alive,.0024*np.sin(T*1.76)*alive+.0009*np.sin(5*T)*alive,-.007*(1-np.cos(np.radians(yaw)))]
np.savez_compressed(P/'flight.npz',p=p,a=a,eyeRot=eyeRot,eyeLoc=eyeLoc,S=S)
checks={}
for j,q in enumerate(p):
 for i,other in enumerate(p[:j]):
  d=np.linalg.norm(q-other,axis=1);checks[f'{i}-{j}']=[float(d.min()),float(T[d.argmin()])]
  print(i,j,round(d.min(),2),round(T[d.argmin()],2))
print('max angular step',np.degrees(abs(np.diff(a,axis=1))).max((1,2)),np.degrees(abs(np.diff(eyeRot,axis=0))).max(0))
forward=np.c_[-np.sin(A[:,2])*np.sin(A[:,0]),np.cos(A[:,2])*np.sin(A[:,0]),-np.cos(A[:,0])]
z=np.sum((p[1:]-Q)*forward,axis=2)
minimum=np.min(z[:,S<=96],axis=1)
print('minimum lead',minimum, 'Duncan to final',np.min(z[0,S<225]))
speed=np.linalg.norm(np.gradient(Q,axis=0),axis=1)*24
print('speeds',[int(np.mean(speed[i*24:i*24+240])) for i in range(0,240,10)])
metrics=dict(minDistances_metres=checks,minForward_m=minimum.tolist(),stations=stations,cruise_mps=float(np.mean(speed[12*24:89*24])),tower_mps=float(np.mean(speed[190*24:215*24])),samples=N)
(P/'spacing.json').write_text(json.dumps(metrics,indent=2))
assert min(i[0] for i in checks.values())>33 and min(minimum)>60
