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
S=path([(0,0),(11,9),(26,27),(35,37.7),(49,56),(59,65),(71,76),(85,88),(94,94),(98,97.5),(103,103.5),(113,115),(118,121),(139,151),(163,181),(191,201),(207,211),(221,221),(225,225),(T[-1],T[-1])])[:,0]
assert np.min(np.diff(S))>0
data=np.load(P.parent/'Homecoming17'/'tracks.npz')
def warp(tr):return np.array([np.array([np.interp(S,T,z) for z in x.T]).T for x in tr])
old=warp(data['p']);att=warp(data['a']);Q=old[0];A=att[0]
def settle(angles):
 u=T-238.41;d=np.maximum(0,u)
 angles[:,0]+=np.radians(1.65)*(tween(234,236.7)-tween(236.7,237.86))-.016*np.sin(d*17)*np.exp(-d*3.65)
 angles[:,1]+=.011*np.sin(d*14.5)*np.exp(-d*3.5)
 return angles
A=settle(A)
p=[Q];a=[A]
def ease(a,b):return tween(a,b,S)
def relative(q,angles,x,up,forward):
 pitch=(angles[:,0]-pi/2)*.87;bank=angles[:,1]*.77;yaw=angles[:,2]
 right=np.c_[np.cos(yaw),np.sin(yaw),yaw*0];head=np.c_[-np.sin(yaw),np.cos(yaw),yaw*0]
 h=forward*np.cos(pitch)-up*np.sin(pitch);e=up*np.cos(pitch)+forward*np.sin(pitch)
 r=x*np.cos(bank)+e*np.sin(bank);z=-x*np.sin(bank)+e*np.cos(bank)
 return q+right*r[:,None]+head*h[:,None]+np.c_[z*0,z*0,z]
def align(u,v):return u+np.round((v-u)/tau)*tau

# Time in seconds and coordinates in metres relative to the city center.
def spline(keys):
 keys=np.array(keys,dtype=float)
 t=keys[:,0];x=keys[:,1:]
 h=np.diff(t);m=np.eye(len(keys));rhs=x*0
 for j in range(1,len(keys)-1):
  m[j,j-1:j+2]=[h[j-1],2*(h[j-1]+h[j]),h[j]]
  rhs[j]=6*((x[j+1]-x[j])/h[j]-(x[j]-x[j-1])/h[j-1])
 w=np.linalg.solve(m,rhs)
 j=np.clip(np.searchsorted(t,T)-1,0,len(t)-2)
 u=np.clip((T-t[j])/h[j],0,1)[:,None]
 return (1-u)*x[j]+u*x[j+1]+(h[j,None]**2/6)*(((1-u)**3-1+u)*w[j]+(u**3-u)*w[j+1])
def soften(x,off):
 return np.column_stack([smooth(smooth(c,off),off) for c in x.T])
south=spline([(0,-10800,-21400,215),(5,-8950,-19950,270),(11,-6100,-17300,510),(16,-3480,-16150,527),
(21,-380,-15360,388),(24,1640,-14610,351),(26,3010,-13770,266),(28,3830,-13660,156),
(30,4210,-13961,138),(31,4350,-14099,150),(32,4510,-14214,195),(33,4690,-14245,258),
(34.5,4900,-14085,346),(36,4870,-13580,397),(40,3130,-11840,480),(44,1160,-10100,413),(47,220,-8940,319),(50,0,-8120,271),(54,126,-7240,284),(58,510,-6560,323),(64,1740,-5610,407),
(70,3140,-4590,463),(76,4460,-3050,512),(81,5270,-1710,519),(87,5650,960,541),(92,4890,3140,524),(96,3990,4670,515),(99,3410,5400,502),(101,2940,5930,495),(103,2140,6720,502),(106,890,7670,481),(109,130,8090,449),(112,-540,8155,453),(115,-1170,7960,456),
(118,-1950,7400,460),(123,-3340,5760,449),(129,-4620,3220,450),(133,-5010,1340,415),
(137,-4840,275,386),(141,-4330,-447,384),(145,-3370,-914,364),(150,-1760,-922,324),
(154,-1120,-805,271),(159,-702,-704,233),(164,-311,-656,213),(169,92,-604,214),(174,505,-537,230),
(179,974,-500,275),(184,1412,-452,329),(189,1792,-238,371),(194,2010,120,406),(199,2015,553,428),
(204,1820,968,423),(209,1410,1302,396),(214,945,1475,338),(218,535,1542,272),
(223,90,1502,198),(227,-132,1394,143),(230,-222,1274,102),
(232,-245,1176,68),(234,-236,1104,43),(236,-211,1054,30),
(237.1,-205.6,1029.9,28),(238.3,-205.1,1031,25.1),(239,-205.1,1031,25.1),(240,-205.1,1031,25.1)])
Q=soften(south,6)
# Settle directly on each original touchdown reference.
def royalFinal(i):
 loc=old[i,-1].copy()
 z=Q[:,2]*0;t=T
 ahead=spline([(0,-600),(229,-220),(231,-139),(233,-67),(235,-21),(236.5,-3.5),(237.38,1.75),(237.96,.27),(238.36,0),(238.85,0),(240,0)])[:,0]
 ahead*=1-tween(238.25,238.48)
 h=spline([(0,90),(230,77),(232,40),(234,16),(235.8,5),(236.9,2.05),(237.75,1.13),(238.23,.32),(238.42,0),(238.57,.056),(238.81,0),(239.1,0),(240,0)])[:,0]
 h=np.maximum(0,h)*(1-tween(238.56,238.94))
 return loc+np.c_[sin(pi/18)*ahead,-cos(pi/18)*ahead,h]
Q=blend(Q,royalFinal(0),tween(230,235))
# The aircraft points along local -Z. With XYZ Euler rotation, positive Y lowers the starboard side.
def banked(a,stop):
 rate=np.gradient(np.unwrap(a[:,2]))*24
 rate=smooth(smooth(rate,14),14)
 a[:,1]=-np.tanh(rate*2.7)*.455*(1-tween(stop-4,stop))
 return a
A=banked(heading(Q,pi+pi/18,235.2),235)
p=[Q];a=[A]
stations=[(0,-10,174),(-68,0,0),(-34,-6,87),(34,-6,87),(68,0,0)]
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
 x=filled(x);u=filled(u);f=filled(f)
 u+=.55*np.sin(T*.71+k*1.6)
 x+=.47*np.sin(T*.31+1.2*k)
 if k==0:
  # Only move Duncan off the tip once the escort flight leaves the triangle.
  free=tween(102.5,109)
  x+=free*(-22+7*np.cos(T*.239)+5*np.sin(T*.487))
  u+=free*(1+3.7*np.sin(T*.35))
  f+=free*(-88+16*np.cos(.183*T)+5*np.sin(T*.48))
  x=x+(-58-x)*ease(225.1,231)
  f=f+(6-f)*ease(226,231.8);u=u+(3-u)*ease(225.2,230.6)
  q=relative(Q,A,x,u,f)
  mix=tween(230,235)
  q=blend(q,royalFinal(1),mix)
  at=235.2
 else:
  # The first offset is identical to the tip's heading basis. Move the entire escort element down to the fort.
  b=ease(97,104)
  newA=blend(A,np.c_[pi/2+np.arctan2(np.gradient(sp[:,2]),np.linalg.norm(np.gradient(sp[:,:2],axis=0),axis=1)+.001)*.65,-att[k+1,:,1],align(az,A[:,2])],b)
  q=relative(blend(Q,sp,b),newA,x,u-83*tween(96,101.5)*(1-tween(102,106)),f+75*tween(97,101)*(1-tween(101,106)))
  mix=ease(103.5,111)
  q=blend(q,old[k+1],mix)
  at=113.6
 oldatt=att[k+1].copy()
 ang=heading(q,0,float(np.interp(at,S,T)))
 oldatt[:,2]=align(oldatt[:,2],ang[:,2])
 ang=blend(ang,oldatt,mix)
 ang[:,2]=np.unwrap(ang[:,2])
 ang=banked(ang,float(np.interp(at,S,T)))
 if k==0:ang=settle(ang)
 p.append(q);a.append(ang)
p=np.array(p);a=np.array(a)
# Glance gestures measured in playback time. Positive azimuth looks to starboard.
def glance(start,peak,finish):
 return tween(start,peak)*(1-tween(peak,finish))
alive=1-tween(237,239.7)
lean=np.interp(T+1.4,T,A[:,2])-A[:,2]
anticipation=np.clip(-np.degrees(smooth(lean,10))*.78,-12,12)
yaw=(.8*np.sin(T*.57)+.41*np.sin(T*1.31)+anticipation)*alive
pitch=-9.1+(.52*np.cos(.94*T)+.18*np.sin(2.05*T))*alive
for start,peak,end,dy,dp in [
 (4.2,5.55,7.3,-9,-2),(12.8,14.1,16.1,16,1.4),
 (24.6,26,27.5,-5,0),(27.1,30.2,31.9,1,-7),(30.6,33.2,35.7,31,-8),(41,42.5,44.3,-12,-3),
 (50,51.7,54,-8,-4),(65,69.5,73,27,-7),
 (79,81.1,84,-16,-4),(90,92,94.5,12,0),
 (98,100.1,103,18,-7),(104,105.5,108,-24,-9),
 (117,119,122,20,2),(126,129,133,-28,-7),
 (139,142,146,-13,-4),(149,152,155,-16,-2),
 (157,161.8,166.7,-54,-4),(169,172.4,175.25,-22,3),
 (177.8,181.3,185.3,-67,14),(191,195.7,201,-68,5),
 (204,207,211,-17,-4),(215,218.1,221,-38,-5),
 (223,225,228,-15,-2),(230.5,232.5,234.9,-6,-5)]:
 g=glance(start,peak,end);yaw+=dy*g;pitch+=dp*g
pitch-=1.25*np.sin(np.maximum(0,T-238.42)*19)*np.exp(-np.maximum(0,T-238.42)*4)
roll=.3*A[:,1]-.024*np.radians(yaw)+np.radians(.23*np.sin(.79*T))*alive
# Track the lowering frame briefly through the central pane, then follow the new heading.
bearing=-np.arctan2(4680-Q[:,0],-14350-Q[:,1])
horizontal=np.hypot(4680-Q[:,0],-14350-Q[:,1])
lookdown=np.degrees(np.arctan2(100-Q[:,2],horizontal)-(A[:,0]-pi/2))
track=tween(26.3,28.35)*(1-tween(31.1,32.9))
yaw+=track*(np.clip(np.degrees(np.angle(np.exp(1j*(A[:,2]-bearing)))),-22,52)-yaw)
pitch+=track*(np.clip(lookdown-6,-26,-6)-pitch)
yaw=smooth(smooth(yaw,6),6);pitch=smooth(pitch,4)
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
metrics=dict(minDistances_metres=checks,minForward_m=minimum.tolist(),stations=stations,cruise_mps=float(np.mean(speed[12*24:27*24])),tower_mps=float(np.mean(speed[190*24:215*24])),samples=N)
(P/'spacing.json').write_text(json.dumps(metrics,indent=2))
