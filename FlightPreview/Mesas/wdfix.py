from pathlib import Path
exec((Path(__file__).parent/'base.py').read_text(encoding='utf-8-sig'))
exec((out/'bz_map.py').read_text(encoding='utf-8-sig'))
def layer(k):return next(c for c in D.collections if c.name.startswith(str(k)+' |'))
dest=out/'Arrakis_West_Divide.blend'
assert not dest.exists() and Path(D.filepath).resolve()==(out/'WestRange/Before.blend').resolve()
o=D.objects['Shield Wall | terraced rim']
N=2048;theta=atan2(2220,4755)+pi;lo=round(theta*N/tau-341.5);hi=lo+683
print(lo,hi,lo*360/N,hi*360/N,degrees(theta))
root=group('190 | West Range • terrain alternative')
c=group('191 | Shield Wall • low two thirds',root);r=group('192 | Shield Wall • mountain arc',root)
ps=[p for p in o.data.polygons if not lo<p.index//14<=hi]
used=sorted(set(i for p in ps for i in p.vertices));ix={v:k for k,v in enumerate(used)}
low=mesh(c,'Sand side | original terraces',[o.data.vertices[i].co[:] for i in used],[tuple(ix[i] for i in p.vertices) for p in ps],o.data.materials[0],True)
low.data.materials.append(o.data.materials[1])
for a,b in zip(low.data.polygons,ps):a.material_index=b.material_index
hide(o)
ori=np.array([unit(p.co) for p in o.data.vertices]).reshape(N,15,3)[lo:hi+1]
A=np.arange(lo,hi+1)[:,None]*tau/N
e=easearr(np.minimum(A-A.min(),A.max()-A)/.247)
inner=np.linalg.norm(ori[:,0,:2],axis=1)[:,None]
rng=np.random.default_rng(4837)
def noise(x,y,n):
 a=x/n+55;b=y/n+55
 i=np.floor(a).astype(int);j=np.floor(b).astype(int);u=easearr(a-i);v=easearr(b-j)
 g=rng.uniform(-1,1,(int(i.max())+2,int(j.max())+2))
 return (1-v)*((1-u)*g[i,j]+u*g[i+1,j])+v*((1-u)*g[i,j+1]+u*g[i+1,j+1])
S=(A-A.min())*10200
extend=8800+1250*np.cos(A*8)+1030*np.sin(A*13)+810*noise(S,0,1100)
M=254
rr=np.hstack([np.linalg.norm(ori[:,:,:2],axis=2),np.linalg.norm(ori[:,-1,:2],axis=1)[:,None]+extend*np.arange(1,M+1)[None,:]/M])
d=rr-inner
x=rr*np.cos(A);y=rr*np.sin(A)
warp=S+440*noise(x,y,1050)+135*noise(x,y,370)
t=d+522*noise(x+500,y-300,1450)+142*noise(x,y,400)
ridge=2020+720*np.sin(warp/1960)+420*np.cos(warp/753)
broad=1+.24*np.sin(warp/1360)+.23*np.cos(warp/690)+.18*noise(warp,t,1470)
H=1350*np.exp(-((t-ridge)/1770)**2)*broad
H+=920*np.exp(-((t-5350-960*np.sin(warp/1240))/1530)**2)*(.78+.38*np.cos(warp/1000))
H+=520*np.exp(-((t-7500)/1600)**2)*(.69+.34*np.sin(warp/480))
detail=sum((abs(noise(warp,t*0.79,n))-.35)*w for n,w in [(1340,.53),(630,.34),(290,.21),(133,.104),(60,.047)])
H*=np.clip(1-detail,.32,1.49)
H*=easearr(d/(1210+500*np.sin(warp/640))) * easearr((d.max(1)[:,None]-d)/1700)
# Dissect the foothills with irregular sand tongues and protect the recorded approach.
from mathutils.kdtree import KDTree
path=np.loadtxt(out/'Axis/formation.csv',skiprows=1,delimiter=',')[:4100:3,1:3]
tree=KDTree(len(path))
for i,(a,b) in enumerate(path):tree.insert(((a-X)*U,(b-Y)*U,0),i)
tree.balance()
gap=np.array([tree.find((a,b,0))[2] for a,b in zip(x.flat,y.flat)]).reshape(x.shape)
taper=easearr((gap-520+115*noise(x,y,1150))/1750)
outer=4800+2800*e+1220*noise(warp,t,1710)+740*noise(warp,t,620)
H*=easearr((outer-d)/2350)
H*=.91
for i in range(3):
 H[1:-1,1:-1]=.5*H[1:-1,1:-1]+.125*(H[2:,1:-1]+H[:-2,1:-1]+H[1:-1,2:]+H[1:-1,:-2])
H=H*(.97+.042*noise(x,y,240))+8*np.sin(H/17)
H-=easearr(d/2100)*(110+125*noise(warp,t,1750))
e=e*taper
# Keep a continuous inner escarpment and fold the existing profile into the ridge.
old=np.pad(ori[:,:,2],((0,0),(0,M)),constant_values=-9)
z=old+e*(np.maximum(old*(1.1+.28*noise(x,y,320)),H-9)+.29*np.maximum(old,0)-old)
z[:,0]=ori[:,0,2]
v=np.stack((x,y,z),axis=2);v[:,:15,:2]=ori[:,:,:2];v[[0,-1],:15]=ori[[0,-1]]
print('Peak and extent',z.max(),np.sqrt(rr*rr+z*z).max(),v[np.unravel_index(z.argmax(),z.shape)])
assert np.max(np.sqrt(rr*rr+z*z))<R and np.max(z[:,-1])<-.1
w=15+M;k=np.arange((hi-lo)*w).reshape(-1,w)[:,:-1].ravel()
f=np.stack([k,k+1,k+w+1,k+w],axis=1)
rock=mesh(r,'Western divide | folded sandstone',v.reshape(-1,3),f.tolist(),o.data.materials[0])
rock.data.materials.append(o.data.materials[1]);rock.data.materials.append(D.materials['Basin | Drifting sand'])
h=z[:-1,:-1].ravel()
mids=np.where(h<47+34*noise(x,y,360)[:-1,:-1].ravel(),2,0)
rock.data.polygons.foreach_set('material_index',mids.astype(np.int32))
rock.data.polygons.foreach_set('use_smooth',np.ones(len(f),dtype=bool))
rock.data.update()
for i in [lo,hi]:
 for j in range(15):assert (rock.data.vertices[(i-lo)*w+j].co-low.data.vertices[ix[i*15+j]].co).length<.001
D.texts['START HERE.txt'].from_string('WEST RANGE • 190 contains both sections. To revert, disable 190 and unhide Shield Wall | terraced rim in 22 for viewport and render. Southern gate is unchanged.\n'+D.texts['START HERE.txt'].as_string())
bpy.ops.wm.save_as_mainfile(filepath=str(dest),copy=True,compress=True)
