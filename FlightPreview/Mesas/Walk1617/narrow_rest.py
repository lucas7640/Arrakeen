# skeleton, old robe's skirt and trousers as they are for the narrower Hayt: work/rest_X.npz, work/trousers_X_v.npy, work/skirt_grid_X.npz, X = shoulders.TAG (same change as shoulders.py makes in the city file)
import numpy as np
from pathlib import Path
import shoulders
W=Path(__file__).resolve().parent/'work';U=1.5
Q=dict(np.load(W/'rest.npz'));B=Q['B0'].copy();d=shoulders.KIND['old']['d']/U
for i,n in enumerate(map(str,Q['names'])):
    if n.startswith(shoulders.ARMB):B[i,0,3]-=d*(1 if n.endswith('_l') else -1)
Q['B0']=B;np.savez(W/('rest%s.npz'%shoulders.TAG),**Q);print('shoulder joints mm',[round(float(B[i,0,3])*1500,1) for i,n in enumerate(map(str,Q['names'])) if n.startswith('upperarm')])
t=np.load(W/'trousers_v.npy').astype(float)*U;n=shoulders.warp(t,'old');np.save(W/('trousers%s_v.npy'%shoulders.TAG),(n/U).astype('f'));print('trousers half width',np.abs(t[:,0]).max().round(3),'to',np.abs(n[:,0]).max().round(3))
g=np.load(W/'skirt_grid.npz');v=np.load(W/'skirt_v.npy').astype(float)*U;m=shoulders.warp(v,'old');G,h=g['G'],int(g['h']);P=(m[G]+m[G+h])/2;P0=g['mid'];assert np.abs((v[G]+v[G+h])/2-P0).max()<1e-6;np.savez(W/('skirt_grid%s.npz'%shoulders.TAG),G=G,h=h,mid=P)
print('robe waist half width',np.abs(P0[0,:,0]).max().round(3),'to',np.abs(P[0,:,0]).max().round(3),'hem moved mm',np.abs(P[-1]-P0[-1]).max()*1000);d=lambda q:np.linalg.norm(np.diff(q,axis=1),axis=2);r=d(P)/d(P0);print('across, share of the old length',np.percentile(r,[0,1,50,99,100]).round(3))
