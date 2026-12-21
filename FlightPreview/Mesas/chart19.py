# Draw the in-world chart from the Blender meshes, in linear RGB. North up, 12 metres per pixel.
import bpy, numpy as np, json
from pathlib import Path
from math import *
from mathutils import Vector, Matrix
D=bpy.data;s=bpy.context.scene;U=s.unit_settings.scale_length
assert U==1.5 and s.frame_end==5760
out=Path(__file__).parent/'Zenith19';out.mkdir(exist_ok=True)
res=4096;step=12;side=res*step
O=np.array([5.,52.+8046.72/U,0.])
def meshes(*keys):
 for c in D.collections:
  if c.name.split(' |')[0] in [str(i) for i in keys]:
   for o in c.objects:
    if o.type!='MESH' or o.hide_render:continue
    a=np.empty(len(o.data.vertices)*3,dtype='f');o.data.vertices.foreach_get('co',a)
    mat=np.array(o.matrix_world);a=(a.reshape(-1,3)@mat[:3,:3].T+mat[:3,3]-O)*U
    a[:,:2]=a[:,:2]/step+res/2
    yield o,a
terrain=np.zeros((res,res),np.float32)
def blur(a,steps):
 for k in steps:
  for dim in (0,1):a=(2*a+np.roll(a,k,dim)+np.roll(a,-k,dim))*.25
 return a
def relief(*keys):
 height=np.zeros_like(terrain);weight=height.copy()
 for o,a in meshes(*keys):
  x,y=np.rint(a[:,:2]).astype(int).T;z=a[:,2]
  np.add.at(height,(y,x),np.maximum(0,z));np.add.at(weight,(y,x),1)
 h=blur(height,[1,2,4,2,1]);w=blur(weight,[1,2,4,2,1]);return blur(h/(w+.0016),[1,2])
terrain=relief(201,202,302)
terrain=np.maximum(terrain,relief(23,24)*1.32)
ink=np.empty((res,res,3),np.float32)
ink[:]=(.004,.023,.03)
dy,dx=np.gradient(terrain)
shade=np.clip(terrain*.00024+(.0033*dx-.002*dy)*(terrain>4),0,.38)
ink+=shade[:,:,None]*np.array([.08,.59,.533],np.float32)
levels=np.where(terrain<119,np.floor(terrain/29),4+np.floor((terrain-119)/108))
iso=(levels!=np.roll(levels,1,0)) | (levels!=np.roll(levels,1,1))
ink[iso]+=np.array([.023,.211,.157],np.float32)
ink[iso & (levels%4==0)]=(.11,.53,.375)
del terrain,dx,dy,levels,shade
# Apartment and village blocks, walked avenues, district roads.
def dots(x,y,w,col):
 for j in range(-w,w+1):
  for i in range(-w,w+1):
   if i*i+j*j<=w*w+.25:ink[y+j,x+i]=col
def edges(p,q,w,col):
 n=np.ceil(np.max(abs(q-p),axis=1)).astype(int)
 for j in range(0,max(n.max(),1)):
  ok=n>j
  x,y=np.rint(p[ok]+(q[ok]-p[ok])*(j/n[ok])[:,None]).astype(int).T
  dots(x,y,w,col)
def stroke(p,w,col):
 a=np.asarray(p)/step+res/2;edges(a[:-1],a[1:],w,col)
def spots(p,w,col):
 a=np.rint(np.asarray(p)/step+res/2).astype(int);dots(a[:,0],a[:,1],w,col)
for o,a in meshes(111,112,333,81,82,83,84):
 x,y=np.rint(a[:,:2]).astype(int).T
 dots(x,y,3,(.011,.09,.093));dots(x,y,2,(.022,.132,.121))
for o,a in meshes(115,114,131,161,334,205,116):
 k=int(o.users_collection[0].name.split()[0])
 if k==115 and 'Palm lattice' not in o.name:continue
 if k==114 and 'Umber' not in o.name:continue
 e=np.empty(len(o.data.edges)*2,np.int32);o.data.edges.foreach_get('vertices',e)
 p,q=a[e.reshape(-1,2).T,:2];ok=(np.linalg.norm(p-q,axis=1)>1)&(np.linalg.norm(p-q,axis=1)<133)
 if not ok.any():continue
 edges(p[ok],q[ok],0 if k==115 else 1,(.015,.151,.161) if k==115 else (.035,.267,.253))
# Kilometre grid and heavier intersections.
ink[:,48::100,:]+=np.array([.006,.049,.047],np.float32)
ink[48::100,:,:]+=np.array([.006,.049,.047],np.float32)
for i in range(-3,4):
 ink[48+i::100,48::100]=(.064,.217,.198);ink[48::100,48+i::100]=(.064,.217,.198)
mint=(.088,.574,.406);black=(.001,.009,.015);ice=(.53,.87,.75);gold=(1.,.389,.037)
for pts in [[(-3850,-8580),(-2470,-8330),(-1150,-8170),(-91,-8059)],[(91,-8059),(1980,-8150),(4290,-8360),(6000,-8170),(7490,-8200)],[(-5070,9600),(-3960,8510),(-1930,8240),(-105,8311)],[(105,8320),(1140,8360),(3240,8610)]]:
 stroke(pts,6,black);stroke(pts,4,mint);stroke(pts,2,black)
 for p,q in zip(pts,pts[1:]):spots(np.linspace(p,q,round(dist(p,q)/230)+1),4,ice)
def poly(x,y,r,n,col,w,t=0):
 pts=[(x+r*cos(t+tau*i/n),y+r*sin(t+tau*i/n)) for i in range(n+1)]
 stroke(pts,w,col)
for x,y,r in [(-9850,-2010,158),(-4930,11440,158),(-6830,9150,256),(0,7720,385),(5500,-14600,600),(4481,-5060,338),(5185,-5060,338),(5889,-5060,338),(5185,-3910,698)]:
 for rad,w,col in [(r,6,black),(r,3,mint),(r*.74,1,mint)]:poly(x,y,rad,8,col,w,pi/8)
 spots([[x,y]],6,black);spots([[x,y]],4,ice)
for j in range(6):
 x=5185+422*cos(pi/6+tau*j/6);y=-3910+422*sin(pi/6+tau*j/6)
 poly(x,y,147,20,mint,1)
stroke([(4010,-3910),(6360,-3910)],2,ice)
def outline(p):
 stroke(p,6,black);stroke(p,3,mint)
for x,y,a,b in [(0,-8059,213,125),(0,8314,224,118)]:
 outline([(x-a,y+b),(x+a,y+b),(x+a,y-b),(x-a,y-b),(x-a,y+b)])
def royal(x,y):
 t=pi/18
 return (x*cos(t)-y*sin(t),x*sin(t)+y*cos(t))
def palace(a,b):
 k=600/1001.4
 return royal(a*k,1000+k*(b-1000))
for lo,hi in [(-820,820),(896.75,2896.75)]:
 outline([palace(x,y) for x,y in [(lo,1000),(hi,1000),(hi,-1000),(lo,-1000),(lo,1000)]])
outline([palace(x,y) for x,y in [(1433,-1000),(1433,-2080),(2361,-2080),(2361,-1000)]])
for x,y in [palace(0,420),palace(1896.75,-361)]:
 poly(x,y,247,4,mint,3);poly(x,y,138,28,ice,2);spots([[x,y]],6,ice)
x,y=royal(0,1056)
poly(x,y,95,8,black,5,pi/8);poly(x,y,95,8,mint,2,pi/8);spots([[x,y]],3,ice)
outline([(4470,-15230),(6180,-15230),(6180,-13970),(4470,-13970),(4470,-15230)])
p=positions[::3,:2];p=np.vstack([p,positions[-1,:2]])
for w,col in [(6,black),(3,gold),(1,(1,.69,.221))]:stroke(p,w,col)
for x,y in positions[[0,240,624,792,1056,1368,1824,2100,2400,2592,-1],:2]:
 spots([[x,y]],12,black);poly(x,y,153,4,gold,3);spots([[x,y]],4,ice)
print('chart ready',flush=True)
a=D.images.new('Homecoming • source',width=res,height=res,alpha=False,float_buffer=True)
p=np.ones((res,res,4),dtype=np.float32);p[:,:,:3]=ink.clip(0,1)
a.pixels.foreach_set(p.ravel());a.update()
a.filepath_raw=str(out/'Arrakeen.png');a.file_format='PNG';a.save()
# Diagnostic view, chart only
a.scale(896,896);a.filepath_raw=str(out/'survey.png');a.save()
