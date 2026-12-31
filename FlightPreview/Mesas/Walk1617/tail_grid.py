# rows and columns of the two green tails: work/tail_grid.npz
import numpy as np
from pathlib import Path
W=Path(__file__).resolve().parent/'work';A=np.load(W/'uni_new.npz');N=list(map(str,A['names']));out={}
for sd in(-1,1):
    i=N.index('Field | Side tail %d'%sd);v=A['v%d'%i];t=A['t%d'%i];n=len(v)
    # edges that belong to the quads: a diagonal of a split quad is the edge shared by two triangles that come one after the other
    E={}
    for a in range(0,len(t),2):
        q=set(t[a])&set(t[a+1]);
        for tr in(t[a],t[a+1]):
            for x,y in((0,1),(1,2),(2,0)):
                e=tuple(sorted((int(tr[x]),int(tr[y]))))
                if set(e)!=q:E[e]=E.get(e,0)+1
    adj=[[] for _ in range(n)]
    for x,y in E:adj[x].append(y);adj[y].append(x)
    deg=np.array([len(q) for q in adj]);co=np.where(deg==2)[0];print(sd,'points',n,'corners',[(int(c),(v[c]*1000).round().tolist()) for c in co])
    def along(a,b):
        p=[a,b]
        while deg[p[-1]]!=2:p.append(next(q for q in adj[p[-1]] if q!=p[-2] and deg[q]<4 and q not in p))
        return p
    c0=co[np.argmax(v[co,2])];X,Y=[along(c0,q) for q in adj[c0]];top,sidecol=(X,Y) if v[X,2].mean()>v[Y,2].mean() else (Y,X);nc,nr=len(top),len(sidecol);G=np.full((nr,nc),-1);G[0]=top;G[:,0]=sidecol
    for r in range(1,nr):
        for c in range(1,nc):G[r,c]=next(q for q in set(adj[G[r-1,c]])&set(adj[G[r,c-1]]) if q!=G[r-1,c-1])
    assert len(np.unique(G))==n;P=v[G];print('  rows',nr,'columns',nc,'spacing mm down',np.median(np.linalg.norm(np.diff(P,axis=0),axis=2)).round(4)*1000,'across',np.median(np.linalg.norm(np.diff(P,axis=1),axis=2)).round(4)*1000)
    for r in(0,3,6,12,nr-1):print('  row',r,[(P[r,c]*1000).round().astype(int).tolist() for c in(0,nc//4,nc//2,3*nc//4,nc-1)])
    out['G%d'%sd]=G;out['P%d'%sd]=P
np.savez(W/'tail_grid.npz',**out)
i=[N.index(n) for n in N if n.startswith('09g')];s=np.concatenate([A['v%d'%k] for k in i]);u,sv,vt=np.linalg.svd(s-s.mean(0),full_matrices=False);p=(s-s.mean(0))@vt[0];print('sheath axis ends',(s.mean(0)+vt[0]*p.min()).round(3),(s.mean(0)+vt[0]*p.max()).round(3),'radius',np.percentile(np.linalg.norm((s-s.mean(0))-p[:,None]*vt[0],axis=1),[50,95,100]).round(3))
b=A['v%d'%N.index('Hayt | sash.001')];print('belt z',b[:,2].min().round(3),b[:,2].max().round(3));k=A['v%d'%N.index('Hayt | trousers.001')];print('trousers z',k[:,2].min().round(3),k[:,2].max().round(3))
