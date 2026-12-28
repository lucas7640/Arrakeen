from pathlib import Path
import numpy as np
P=Path(__file__).resolve().parent
D=np.load(P/'audit.npz');don=np.load(P/'donor.npy');names=list(D['names']);idx=names.index
def piece(n):
 k='Hayt | '+n;return D[k]*1500.,D[k+'w'],list(D[k+'g'])
def sat(a):return np.clip(a,0,1)
def fit(n):
 a,w,g=piece(n);x,y,z=a.T
 if n=='trousers.001':
  k=sat((z-615)/390)
  x*=1-.069*k;y[:]=-20+(y+20)*(1-.09*k)
  power=np.abs(np.sin(np.pi*sat((z-555)/512)))**1.25
  x[:]+=(x-106*np.sign(x))*.055*power
  y[:]+=(y+15)*.155*power
 elif n=='coat':
  arm=sum(w[:,j]for j,b in enumerate(g)if b.startswith(('upperarm','lowerarm','hand')))
  k=sat(1-arm*2.4)*sat((1500-z)/200)
  x*=1-.064*k;y[:]=-35+(y+35)*(1-.108*k)
  # Follow each bone locally, with a smooth blend through the shoulder and elbow.
  u=np.clip((z-1220)/150,0,1)*np.clip((1610-z)/112,0,1)*sat(1-arm*1.8)
  x[:]*=1+.058*u
  y[:]=-29+(y+29)*(1+.155*u)
  for sd in ('l','r'):
   aw=w[:,g.index('upperarm_'+sd)]+w[:,g.index('lowerarm_'+sd)]
   for bone,amp in [('upperarm_',.175),('lowerarm_',.117)]:
    j=idx(bone+sd);p0,p1=[D['rest'][i,:3,3]*1500 for i in [j,j+1]]
    vec=p1-p0;alpha=((a-p0)@vec)/(vec@vec)
    power=np.abs(np.sin(np.pi*np.clip((alpha-.012)/(.965 if bone=='upperarm_' else .533),0,1)))**1.35
    if bone=='lowerarm_':power*=sat((z-1154)/29)
    rad=a-(p0+vec*alpha[:,None])
    a[:]+=rad*(power*amp*sat(aw*1.4)*sat(2.6-np.linalg.norm(rad,axis=1)/65))[:,None]
 return a,w,g
pants,w,g=fit('trousers.001')
coat,cw,cg=fit('coat')
# Sample local silhouette from the original GLB. Keep the upper waist fitted to the current anatomy.
nt=64;theta=np.arange(nt)*2*np.pi/nt;normal=np.array([np.sin(theta),-np.cos(theta)]).T
z0=563;z1=1163;z=np.arange(z0,z1+1,20);nz=len(z)
front=[];widths=[];deep=[]
for h in z:
 band=don[np.abs(don[:,2]-np.interp(h,[z0,z1],[640,1155]))<12]
 band=band[np.abs(band[:,0])<272]
 widths.append(np.ptp(band[:,0])/2);deep.append(np.ptp(band[:,1])/2)
widths=np.array(widths);deep=np.array(deep)
cent=np.interp(z,[563,880,1060,1163],[-4,-18,-20,-35])
width=np.maximum(np.interp(z,[563,800,940,1163],[237,205,190,151]),widths*.95)
depth=np.maximum(deep*.92,np.interp(z,[563,1050,1163],[151,134,110]))
base=np.hypot(width[:,None]*normal[:,0],depth[:,None]*normal[:,1])+cent[:,None]*normal[:,1]
trans=np.load(P/'Review_08c'/'walk.npz')['pose']@np.linalg.inv(D['rest'])
M=np.linalg.inv(trans[:,idx('pelvis')])[:,None]@trans
M[:,:,:3,3]*=1500
M=np.concatenate([np.tile(np.eye(4),(1,len(names),1,1)),M],0)
# Track the actual moving undersuit and the tucked coat tail.
samples=[]
for v,weights,bns,mask in [(pants,w,g,pants[:,2]>440),(coat,cw,cg,(coat[:,2]<1150)&(abs(coat[:,0])<192))]:
 ids=np.flatnonzero(mask)[::7]
 weights=weights[ids];weights/=np.maximum(weights.sum(1)[:,None],1e-8)
 samples.append((v[ids],weights,[idx(b) for b in bns]))
for side in ['-1','1']:
 for name in ['boot '+side+'.001','boot trim '+side]:
  a,b,g=piece(name);ix=np.flatnonzero(a[:,2]>310)[::8]
  samples.append((a[ix],b[ix],[idx(nm)for nm in g]))
def support(mat):
 ans=base.copy()
 for pts,weights,j in samples:
  posed=np.zeros_like(pts)
  for a,b in enumerate(j):
   valid=weights[:,a]>0
   if not valid.any():continue
   posed[valid]+=(pts[valid]@mat[b,:3,:3].T+mat[b,:3,3])*weights[valid,a,None]
  layer=np.rint((posed[:,2]-z0)/20).astype(int)
  mask=(layer>=-2)&(layer<nz)
  layer=np.maximum(0,layer[mask]);xy=posed[mask,:2]
  ii=np.argsort(layer);u,first=np.unique(layer[ii],return_index=True)
  block=np.maximum.reduceat(xy[ii]@normal.T,first,axis=0)
  ans[u]=np.maximum(ans[u],block+np.interp(z[u],[563,950,1100,1163],[28,21,12,4])[:,None])
 return np.maximum(ans,np.vstack([ans[1:]-9,ans[-1:]]))
supports=np.stack([support(m) for m in M])
def smooth(v,k):
 t=np.take(v,np.maximum(np.arange(len(v))-1,0),axis=0)
 return v*.5+t*.25+np.take(v,np.minimum(np.arange(len(v))+1,len(v)-1),axis=0)*.25
for _ in range(3):
 t=supports[1:];supports[1:]=.4*t+.6*np.maximum(t,smooth(t,0))
for _ in range(5):
 vv=supports.swapaxes(0,1);supports=np.maximum(vv-1.1,smooth(vv,0)).swapaxes(0,1)
for _ in range(4):
 supports=(np.roll(supports,1,2)+np.roll(supports,-1,2)+supports*2)/4
# Radii via support planes from the pelvis center. A moving center follows the lead knee.
xoff=(supports[:,:,nt//4]-supports[:,:,nt*3//4])/2
yoff=(supports[:,:,nt//2]-supports[:,:,0])/2
centers=np.stack([xoff,yoff],-1)
src=supports-centers@normal.T
polar=np.empty_like(src)
for j in range(nt):
 mul=normal@normal[j]
 sel=mul>.12
 polar[:,:,j]=(src[:,:,sel]/mul[sel]).min(2)
for _ in range(2):polar=(np.roll(polar,1,2)+np.roll(polar,-1,2)+polar*2)/4
print('donor',widths.round(1),'radii',polar.min(),polar.max())
assert np.isfinite(coat).all() and np.isfinite(pants).all() and np.isfinite(polar).all()
np.savez(P/'Review_08c'/'envelope.npz',centers=centers,polar=polar,z=z,coat=coat,pants=pants,widths=widths,deep=deep)
