from pathlib import Path
exec((Path(__file__).parent/'base.py').read_text(encoding='utf-8-sig'))
from mathutils import Euler,Matrix,Quaternion
dest=out/'Arrakis_1_7_0_Homecoming.blend'
assert Path(D.filepath).stem=='Arrakis_1_6_6_Spearpoint_Atlas' and not dest.exists()
folder=out/'Homecoming17';folder.mkdir(exist_ok=True)
N=5760;s.frame_start=1;s.frame_end=N;s.render.fps=24;s.render.fps_base=1;s.frame_step=1
s.use_preview_range=False
T=np.arange(N)/24.
def gid(i):return next(c for c in D.collections if c.name.startswith(str(i)+' |'))
def release(o):
 if o.animation_data and o.animation_data.action:o.animation_data.action.use_fake_user=True
 o.animation_data_clear()
def curve(o,prop,j,vals,step=1,loop=False):
 frames=list(range(1,len(vals)+1,step))
 if frames[-1]!=len(vals):frames.append(len(vals))
 o.keyframe_insert(prop,index=-1 if prop=='lens' else j,frame=1)
 ad=o.animation_data;bag=ad.action.layers[0].strips[0].channelbag(ad.action_slot);fc=bag.fcurves.find(prop,index=j);k=fc.keyframe_points
 k.add(len(frames)-1);k.foreach_set('co',np.column_stack([frames,np.asarray(vals)[np.array(frames)-1]]).flatten())
 for pt in k:pt.interpolation='LINEAR'
 fc.update()
 if loop:fc.modifiers.new('CYCLES')
def smooth(v,d):return np.convolve(np.pad(v,d,mode='edge'),np.ones(d*2+1)/(d*2+1),mode='valid')

def tween(a,b,t=T):
 v=np.clip((t-a)/(b-a),0,1)
 return v*v*(3-2*v)
def path(nodes,tt=T,rest=False):
 a=np.array(nodes,float);t=a[:,0];p=a[:,1:];m=np.gradient(p,t,axis=0)
 m[1:-1]=(p[2:]-p[:-2])/(t[2:]-t[:-2])[:,None]
 # Avoid overshoot at stops
 if rest:m[-1]=0
 j=np.clip(np.searchsorted(t,tt)-1,0,len(t)-2)
 h=(t[j+1]-t[j])[:,None];u=np.clip((tt-t[j])[:,None]/h,0,1)
 return (1-u)**2*((1+2*u)*p[j]+u*h*m[j])+u**2*((3-2*u)*p[j+1]-(1-u)*h*m[j+1])
def xyz(o,p,step=3):
 for j,a in enumerate((p/U+np.array([X,Y,0])).T):curve(o,'location',j,a,step)
def rotations(o,p,step=3):
 o.rotation_mode='XYZ'
 for j,a in enumerate(p.T):curve(o,'rotation_euler',j,a,step)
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
rot=pi/18
def royal(x,y):return (x*cos(rot)-y*sin(rot),x*sin(rot)+y*cos(rot))
def land(x):return (*royal(x+.78,1051),25.05802)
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
Q=path(way,rest=True);A=heading(Q,pi+rot,235.2);YAW=A[:,2]
wing=offset(Q,YAW,42,19,6)
wing=blend(wing,path([(229,80,1700,266),(231,-104,1475,180),(233,*royal(24.78,1280),107),(235,*royal(24.78,1123),55),(237,*royal(24.78,1060),30),(238.7,*land(24))],rest=True),tween(229,233))
paths=[Q,wing];angles=[A,heading(wing,pi+rot,235.5)];ends=[238.4,238.7]
# Escort fan. All four enter the fort from the south and settle at staggered times.
spine=path(way[:way.index((100,3250,5950,600))+1]+[(104,1780,6810,468),(108,478,7090,281),(111,65,7360,143),(114,0,7590,82),(116,0,7692,55),(118,0,7725,46.70802)],rest=True)
spine=blend(Q,spine,tween(96,100))
az=heading(spine,0,114)[:,2]
for k,(l,a,z) in enumerate([(-84,100,20),(-41,45,9),(82,63,12),(123,121,21)]):
 target=-225+150*k
 p=offset(spine,az,l,a,z)
 d=.48*[2,0,1,3][k]
 q=path([(104,1780+target,6810,468),(108,478+target,7090,281),(111,65+target,7360,143),(114,target-.78,7590,82),(116+d,target-.78,7692,55),(118+d,target-.78,7725,46.70802)],rest=True)
 p=blend(p,q,tween(104,112))
 paths.append(p);angles.append(heading(p,0,114));ends.append(118+d)
for i,q in enumerate(paths):
 print('path',i,'maximum deg/frame',np.degrees(np.abs(np.diff(angles[i],axis=0)).max(0)),'end',q[-1])
 for j,w in enumerate(paths[:i]):
  delta=np.linalg.norm(q-w,axis=1)
  print(i,j,'spacing',round(delta.min(),2),'at',delta.argmin()/24)
np.savez_compressed(folder/'tracks.npz',p=paths,a=angles)

print("rig",[(c.name,c.hide_render,len(c.all_objects)) for c in gid(270).children])
print("parents",set((o.parent.name if o.parent else None) for o in gid(270).all_objects if not o.hide_render and o.type=='MESH'))
print('followers',[(o.name,o.parent.name if o.parent else '-',o.location[:],o.rotation_euler[:]) for o in [D.objects['Passage | Pilot'],D.objects['Kestrel | Camera follower'],D.objects['Passage | Airframe']]])
print('deck',[(o.name) for o in gid(285).all_objects if o.animation_data])
print('links',[(o.name,o.name in gid(270).all_objects,o.hide_render) for o in D.objects if o.name.startswith('NJ |') and o.parent and o.parent.name.startswith('Kestrel')][-8:])
print('markers',len(s.timeline_markers))
