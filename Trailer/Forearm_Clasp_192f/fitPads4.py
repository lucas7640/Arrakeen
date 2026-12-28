from pathlib import Path
import numpy as np
P=Path(__file__).resolve().parent;C=P.parent/'Forearm_Clasp_192c'
q=np.load(C/'clasp_in.npz');p=np.load(P/'patch.npz');out={}
def smooth(x):
 x=np.clip(x,0.,1.);return x*x*(3.-2.*x)
for k in ('H2','P5'):
 sel=p[k+'sel'];dg=p[k+'dig'];base=p[k+'6584v']
 ed=q[k+'e'];ix=np.full(len(q[k+'v']),-1,int);ix[sel]=np.arange(len(sel));ij=ix[ed]
 ij=ij[np.all(ij>=0,axis=1)];ij=ij[dg[ij[:,0]]==dg[ij[:,1]]]
 a,b=np.vstack([ij,ij[:,::-1]]).T
 dc=np.maximum(1,np.bincount(a,minlength=len(sel)))[:,None]
 taper=smooth((24.-np.linalg.norm(base-p[k+'centers'][dg],axis=1))/10)
 def blur(d):
  return np.column_stack([np.bincount(a,weights=d[b,j],minlength=len(sel)) for j in range(3)])/dc
 offsets=[]
 for f in p['frames']:
  key=k+str(f)
  vec=p[key+'vec'].astype(float);gap=np.maximum(1.e-6,np.linalg.norm(vec,axis=1))
  direction=vec/gap[:,None]
  # Translate the end pad and round the bearing area with local compression. Fade through the unsupported sides.
  dn=np.zeros_like(vec)
  for j in range(5):
   mask=dg==j;g=gap[mask];m=g.min()
   if m>3.6:continue
   band=np.exp(-np.minimum(40.,(g-m)*1.5))
   n=np.average(direction[mask],axis=0,weights=band);n/=np.linalg.norm(n)
   amount=min(2.5,m-.18)
   dn[mask]=n*amount
  dn*=taper[:,None]
  dd=np.minimum(gap-.24,3.0)
  desired=dn+direction*(dd-np.sum(direction*dn,axis=1))[:,None]
  weight=smooth((4.75-gap)/2.4)*taper
  # Smoothly close over the pad, preserving the outer knuckles.
  d=dn+(desired-dn)*weight[:,None]
  for j in range(8):
   d=d*.26+blur(d)*.74
   upd=np.sum(d*direction,1)
   d+=direction*((dd-upd)*np.maximum(weight,.8*(upd>dd)*taper)*.40)[:,None]
  d*=smooth((25.-np.linalg.norm(base-p[k+'centers'][dg],axis=1))/3)[:,None]
  # Bound local strain, particularly where the little finger crosses the raised hem.
  points=p[key+'v'].astype(float)
  edge=.39*np.linalg.norm(points[a]-points[b],axis=1)
  for _ in range(12 if k=="H2" else 0):
   length=np.linalg.norm(d[a]-d[b],axis=1)
   u=np.where(length>edge)[0]
   if not len(u):break
   z1,z2=a[u],b[u];dcnt=np.bincount(z1,minlength=len(d))
   shift=(d[z2]-d[z1])*((length[u]-edge[u])/np.maximum(.0001,length[u]))[:,None]
   d+=np.column_stack([np.bincount(z1,weights=shift[:,j],minlength=len(d))for j in range(3)])*(.61/np.maximum(1,dcnt))[:,None]
   outlier=np.sum(direction*d,axis=1)-(gap-.24)
   d-=direction*np.maximum(outlier,0.)[:,None]
  d*=np.minimum(1.,(gap-.205)/np.maximum(.001,np.linalg.norm(d,axis=1)))[:,None]
  J=p[key+'jac'].astype(float)
  offsets.append(np.linalg.solve(J,d[:,:,None])[:,:,0])
 # Factor the 22 poses into a compact basis with time-varying weights.
 x=np.array(offsets).reshape(len(offsets),-1);cov=x@x.T
 val,axes=np.linalg.eigh(cov);ax=axes[:,::-1]
 for num in range(3,len(x)+1):
  coeff=ax[:,:num];shapes=coeff.T@x
  err=np.linalg.norm((x-coeff@shapes).reshape(-1,3),axis=1).max()
  if err<.02:break
 mx=np.abs(coeff).max(0)
 out[k+'ctrl']=coeff/mx
 out[k+'data']=(shapes*mx[:,None]).reshape(num,-1,3).astype('f')
 print(k,'peak pad shift',np.linalg.norm(x.reshape(-1,3),axis=1).max(),'shapes',num,'residual',err)
np.savez(P/'pads4.npz',**out)
