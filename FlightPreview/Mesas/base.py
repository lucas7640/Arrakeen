import bpy,math,random,sys,json,hashlib
import numpy as np
from pathlib import Path
from math import *
from mathutils import Vector
from collections import defaultdict
D=bpy.data;s=bpy.context.scene;out=Path(__file__).parent
U=1.5;R=1609.344*15;CITY=R/3;X=5.;Y=52+CITY/U
N=7200;port=(4550,1550)
def pos(x,y,z):return X+x/U,Y+y/U,z/U
def unit(p):return ((p[0]-X)*U,(p[1]-Y)*U,p[2]*U)
def group(n,par=None):
 c=D.collections.new(n);(par or s.collection).children.link(c);return c
def obj(c,n,d=None):
 o=D.objects.new(n,d);c.objects.link(o);return o
def hide(o):o.hide_render=True;o.hide_set(True)
def mesh(c,n,v,f,m,local=False):
 d=D.meshes.new(n);d.from_pydata(v if local else [pos(*p) for p in v],[],f);d.update();d.materials.append(m)
 return obj(c,n,d)
def mat(n,color,em=0,metal=0):
 m=D.materials.new('Basin | '+n);m.diffuse_color=(*color,1);m.use_nodes=True
 bs=m.node_tree.nodes['Principled BSDF'];bs.inputs['Base Color'].default_value=(*color,1);bs.inputs['Roughness'].default_value=.63;bs.inputs['Metallic'].default_value=metal
 if em:bs.inputs['Emission Color'].default_value=(*color,1);bs.inputs['Emission Strength'].default_value=em
 return m
def palette():
 global ivory,rose,clay,umber,bronze,black,blue,lit,cyan,stone,sand,road,foothill
 ivory=mat('Ivory',(.89,.712,.502));rose=mat('Red plaster',(.53,.194,.119));clay=mat('Ochre',(.604,.367,.207));umber=mat('Umber',(.248,.108,.058));bronze=mat('Bronze',(.69,.34,.095),0,.65);black=mat('Basalt',(.055,.048,.056));blue=mat('Slate',(.119,.146,.163));lit=mat('Amber lamps',(1,.355,.054),4);cyan=mat('Port beacons',(.19,.75,1),4);road=mat('Promenade',(.95,.685,.346),.24)
 stone=mat('Red strata',(.35,.141,.072));sand=mat('Drifting sand',(.78,.43,.188));foothill=mat('Oxidized rock',(.455,.222,.128))
 for m,scale in [(sand,.013),(stone,.018),(foothill,.012)]:
  nt=m.node_tree;L=nt.links.new;node=nt.nodes.new;g=node('ShaderNodeNewGeometry');t=node('ShaderNodeTexNoise');t.inputs['Scale'].default_value=scale;t.inputs['Detail'].default_value=4
  vec=node('ShaderNodeVectorMath');vec.operation='MULTIPLY';vec.inputs[1].default_value=(1,1,1 if m==sand else 6);L(g.outputs['Position'],vec.inputs[0]);L(vec.outputs[0],t.inputs[0])
  ramp=node('ShaderNodeValToRGB')
  for el,f in zip(ramp.color_ramp.elements,[.58,1.28]):el.color=(*(x*f for x in m.diffuse_color[:3]),1)
  L(t.outputs[0],ramp.inputs[0]);L(ramp.outputs[0],nt.nodes['Principled BSDF'].inputs[0])
class Batch:
 def __init__(self,c,n):self.c=c;self.n=n;self.b=defaultdict(lambda:([],[]))
 def flush(self):
  for m,(v,f) in self.b.items():
   if v:mesh(self.c,self.n+' | '+m.name.split('| ')[-1],v,f,m)
  self.b.clear()
 def rings(self,m,rs,cap=True):
  v,f=self.b[m];n=len(rs[0]);k=len(v)
  for r in rs:v.extend(r)
  for j in range(k,len(v)-n,n):
   for i in range(n):
    a=j+i;b=j+(i+1)%n;f.append((a,b,b+n,a+n))
  if cap:f.extend([tuple(reversed(range(k,k+n))),tuple(range(len(v)-n,len(v)))])
 def box(self,m,x,y,z,w,d,h,a=0):
  c=cos(a);l=sin(a);p=[(x+c*i*w-l*j*d,y+l*i*w+c*j*d) for i,j in [(-.5,-.5),(.5,-.5),(.5,.5),(-.5,.5)]]
  self.rings(m,[[(u,v,Z) for u,v in p] for Z in (z,z+h)])
 def tor(self,m,x,y,z,r,w,n=40):
  self.rings(m,[[(x+d*cos(i*tau/n),y+d*sin(i*tau/n),z) for i in range(n)] for d in (r+w/2,r-w/2)],False)
 def drum(self,m,x,y,z,r,h,n=16,cap=False):
  levels=[(cos(j*1.565/8),sin(j*1.565/8)) for j in range(9)] if cap else [(1,0),(.99,1)]
  self.rings(m,[[(x+r*f*cos(i*tau/n),y+r*f*sin(i*tau/n),z+h*q) for i in range(n)] for f,q in levels])
 def line(self,m,pts,w,z):
  v,f=self.b[m]
  for i,(x,y) in enumerate(pts):
   a=pts[max(0,i-1)];b=pts[min(len(pts)-1,i+1)];t=atan2(b[1]-a[1],b[0]-a[0]);k=len(v)
   v.extend([(x+j*w*sin(t),y-j*w*cos(t),z) for j in (-.5,.5)])
   if i:f.append((k-2,k-1,k+1,k))
def ease(t):t=min(1,max(0,t));return t*t*(3-2*t)
def dunehash():
 return {o.name:hashlib.sha256(str(([v.co[:] for v in o.data.vertices],o.matrix_world[:])).encode()).hexdigest() for o in s.objects if 'Barchan' in o.name}
def path_points():
 # metres from the city centre
 keys=np.array([(-10200,-18800,218),(-8260,-16500,137),(-5100,-15900,196),(-3020,-14100,130),(-4030,-12110,170),(-2360,-10400,123),(-350,-9320,95),(0,-8480,62),(0,-8150,61),(0,-8050,78),(9,-7900,144),(-75,-7390,310),(-810,-5720,354),(-1860,-3160,288),(-1490,-1310,307),(250,-510,327),(2090,-470,331),(3370,230,303),(4110,1130,258),(4510,1700,185)],float)
 p=np.vstack((2*keys[0]-keys[1],keys,2*keys[-1]-keys[-2]))
 samples=[]
 for i in range(1,len(p)-2):
  a,b,c,d=p[i-1:i+3];t=np.arange(300)[:,None]/300
  m=(c-a)*min(.5,np.linalg.norm(c-b)/np.linalg.norm(c-a));n=(d-b)*min(.5,np.linalg.norm(c-b)/np.linalg.norm(d-b))
  samples.append((1-3*t*t+2*t**3)*b+(3*t*t-2*t**3)*c+t*(1-t)**2*m-t*t*(1-t)*n)
 q=np.vstack([*samples,keys[-1]]);dist=np.r_[0,np.cumsum(np.linalg.norm(np.diff(q,axis=0),axis=1))]
 print('Route metres',dist[-1]);return np.array([np.interp(np.linspace(0,dist[-1],N),dist,v) for v in q.T]).T
def animate(q):
 c=group('10 | Five minute passage');carrier=obj(c,'Passage | Airframe');cam=obj(c,'Passage | Pilot',s.camera.data.copy());cam.data.animation_data_clear();cam.data.clip_end=35000;cam.parent=carrier
 s.camera=cam;s.frame_end=N;s.render.fps=24
 for a in list(s.timeline_markers):s.timeline_markers.remove(a)
 D.objects['Kestrel | Camera follower'].constraints[0].target=carrier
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
 dx,dy,dz=np.gradient(q,axis=0).T
 yaw=smooth(np.unwrap(np.arctan2(-dx,dy)),15)
 bank=np.clip(smooth(np.gradient(yaw)*132,26),-.24,.24)
 pitch=pi/2+smooth(np.arctan2(dz,np.hypot(dx,dy)),34)-.091-.105*easearr(q[:,2]/350)
 for j,v in enumerate(np.array([pos(*p) for p in q]).T):curve(carrier,'location',j,v,3)
 for j,v in enumerate([pitch,bank,yaw]):curve(carrier,'rotation_euler',j,v,3)
 def nearest(x,y):return int(np.argmin(np.hypot(q[:,0]-x,q[:,1]-y)))+1
 glance=nearest(-3020,-14100);gate=nearest(0,-8050);portview=nearest(3370,230)
 frames=np.arange(1,N+1)
 g=np.zeros(N)
 for f in [glance,nearest(-1860,-3160)]:
  g+=easearr((frames-f+96)/49)*easearr((f+96-frames)/49)
 look=easearr((frames-4030)/142)*easearr((4460-frames)/91)
 delta=np.arctan2(520+q[:,0],-5200-q[:,1])-yaw
 delta=np.clip(delta,-1.12,1.12)
 for j,v in enumerate([.028*g-.085*easearr((frames-portview)/250)+look*(np.arctan2(46-q[:,2],np.hypot(q[:,0]+520,q[:,1]+5200))-(pitch-pi/2)),radians(65)*g+look*delta,-.035*g]):curve(cam,'rotation_euler',j,v,3)
 curve(cam.data,'lens',0,36-8*g-5*look,3)
 for o in list(s.objects):
  if 'Hinge' in o.name:
   o.animation_data.action.use_fake_user=True;o.animation_data_clear()
   sign=-1 if 'Port' in o.name else 1;j=int(o.name[-1])-1;offset=1.1 if o.name.startswith('L1') else 2.7 if o.name.startswith('L2') else 0
   a=np.linspace(0,tau,11)+offset-j*.36
   curve(o,'rotation_euler',0,.105*np.cos(a),loop=True);curve(o,'rotation_euler',2,sign*(.115-.069*j+.39*np.sin(a)),loop=True)
  if o.name in ['L1 | Formation','L2 | Formation']:
   o.animation_data.action.use_fake_user=True;o.animation_data_clear()
   j=int(o.name[1]);curve(o,'location',1,[-1,-.23,1.46][j]+.1*np.sin(frames/53+j),6)
 marks={'Desert':1,'Formation':glance,'Saddle':gate,'Imperial approach':nearest(0,-8290),'Capital':nearest(250,-510),'Spaceport':portview,'Landing field':N}
 for n,f in marks.items():s.timeline_markers.new(n,frame=f)
 print(marks);s.frame_set(1)
def easearr(v):
 v=np.clip(v,0,1);return v*v*(3-2*v)

