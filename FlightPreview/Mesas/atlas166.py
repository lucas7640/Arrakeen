# Run this first on a disposable 1.6.5 Flight Deck copy in Blender 5.3.1.
# Draw the fictional shot path from saved animation curves. No external inputs.
# Draw the in-world chart from the Blender meshes, in linear RGB. North up, 12 metres per pixel.
import bpy, numpy as np
from pathlib import Path
from math import *
D=bpy.data;s=bpy.context.scene;U=s.unit_settings.scale_length
assert U==1.5 and s.frame_end==7200
out=Path(__file__).parent/'Deck166';out.mkdir(exist_ok=True)
if (out/'Arrakeen.png').exists(): raise FileExistsError('Use an empty Deck166 directory')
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
carrier=D.objects['Passage | Airframe']
ad=carrier.animation_data
curves=ad.action.layers[0].strips[0].channelbag(ad.action_slot).fcurves
def read(path,j):
 f=curves.find(path,index=j);return np.array([f.evaluate(i) for i in range(1,7201)])
positions=(np.stack([read('location',j) for j in range(3)],axis=1)-O)*U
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
terrain=relief(201,202)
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
for o,a in meshes(111,112,81,82,83,84):
 x,y=np.rint(a[:,:2]).astype(int).T
 dots(x,y,3,(.011,.09,.093));dots(x,y,2,(.022,.132,.121))
for o,a in meshes(115,114,131,161,205,116):
 k=int(o.users_collection[0].name.split()[0])
 if k==115 and 'Palm lattice' not in o.name:continue
 if k==114 and 'Umber' not in o.name:continue
 e=np.empty(len(o.data.edges)*2,np.int32);o.data.edges.foreach_get('vertices',e)
 p,q=a[e.reshape(-1,2).T,:2];ok=(np.linalg.norm(p-q,axis=1)>1)&(np.linalg.norm(p-q,axis=1)<133)
 if not ok.any():continue
 edges(p[ok],q[ok],0 if k==115 else 1,(.015,.151,.161) if k==115 else (.035,.267,.253))
# 1.2 km grid and heavier intersections.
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
for x,y,r in [(-9850,-2010,158),(-4930,11440,158),(-6830,9150,256),(0,7490,424),(-182,1032,109),(4680,-5080,345),(5680,-5080,345),(5184,-3908,716)]:
 for rad,w,col in [(r,6,black),(r,3,mint),(r*.74,1,mint)]:poly(x,y,rad,8,col,w,pi/8)
 spots([[x,y]],6,black);spots([[x,y]],4,ice)
def outline(p):
 stroke(p,6,black);stroke(p,3,mint)
for x,y,a,b in [(0,-70,950,918),(1980,134,927,1080),(0,-8059,213,125),(0,8314,224,118)]:
 outline([(x-a,y+b),(x+a,y+b),(x+a,y-b),(x-a,y-b),(x-a,y+b)])
for x,y in [(0,0),(1980,0)]:
 poly(x,y,412,4,mint,3);poly(x,y,233,28,ice,2);spots([[x,y]],6,ice)
p=positions[::3,:2];p=np.vstack([p,positions[-1,:2]])
for w,col in [(6,black),(3,gold),(1,(1,.69,.221))]:stroke(p,w,col)
for x,y in positions[[0,1139,2339,3049,3559,3939,4379,4849,5279,5819,6389,6849,7199],:2]:
 spots([[x,y]],12,black);poly(x,y,153,4,gold,3);spots([[x,y]],4,ice)
print('chart ready',flush=True)
a=D.images.new('Spearpoint • chart',width=res,height=res,alpha=False,float_buffer=True)
p=np.ones((res,res,4),dtype=np.float32);p[:,:,:3]=ink.clip(0,1)
a.pixels.foreach_set(p.ravel());a.update()
a.filepath_raw=str(out/'Arrakeen.png');a.file_format='PNG';a.save()
