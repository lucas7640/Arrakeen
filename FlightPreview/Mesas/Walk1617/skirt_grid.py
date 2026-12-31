# The robe skirt is one sheet of cloth with a thickness. Finds its rows and columns again: work/skirt_grid.npz  (outer and inner layer as grids of point numbers)
import numpy as np
from pathlib import Path
W=Path(__file__).resolve().parent/'work';v=np.load(W/'skirt_v.npy').astype(float)*1.5;f=np.load(W/'skirt_f.npy');n=len(v)
E=np.unique(np.sort(np.concatenate([f[:,[a,(a+1)%4]] for a in range(4)]),axis=1),axis=0);L=np.linalg.norm(v[E[:,0]]-v[E[:,1]],axis=1);h=n//2
print('faces in first half only',(f<h).all(1).sum(),'second half only',(f>=h).all(1).sum(),'mixed',((f<h).any(1)&(f>=h).any(1)).sum(),'edges',len(E),'length mm median',np.median(L)*1000)
fa=f[(f<h).all(1)];deg=np.bincount(fa.ravel(),minlength=h);corner=np.where(deg==1)[0];print('corners',corner,(v[corner]*1000).round().tolist())
adj=[[] for _ in range(h)]
for e in np.unique(np.sort(np.concatenate([fa[:,[a,(a+1)%4]] for a in range(4)]),axis=1),axis=0):adj[e[0]].append(e[1]);adj[e[1]].append(e[0])
bd=deg<4
def walk_edge(a,prefer):
    """along the border from corner a until the next corner"""
    p=[a];c=prefer
    while True:
        p.append(c)
        if deg[c]==1:return p
        c=[q for q in adj[c] if q!=p[-2] and bd[q] and deg[q]<=2 and q not in p[-3:]][0]
c0=corner[np.argmax(v[corner,2])];A=[walk_edge(c0,q) for q in adj[c0]];print('sides from the first corner',[len(x) for x in A],[(v[x[-1]]*1000).round().tolist() for x in A])
top=max(A,key=lambda x:v[x,2].mean());side=min(A,key=lambda x:v[x,2].mean());nc,nr=len(top),len(side);assert nr*nc==h,(nr,nc,h)
G=np.full((nr,nc),-1);G[0]=top;G[:,0]=side;fs={}
for q in fa:
    for a in range(4):fs.setdefault((q[a],q[(a+1)%4]),[]).append(q);fs.setdefault((q[(a+1)%4],q[a]),[]).append(q)
used=set()
for r in range(1,nr):
    for c in range(1,nc):
        a,b,d=G[r-1,c-1],G[r-1,c],G[r,c-1]
        for q in fs[(a,b)]:
            if d in q:G[r,c]=[x for x in q if x not in(a,b,d)][0];break
assert (G>=0).all() and len(np.unique(G))==h
thick=np.linalg.norm(v[G+h]-v[G],axis=2);print('grid rows',nr,'columns',nc,'partner distance mm',thick.min()*1000,np.median(thick)*1000,thick.max()*1000)
P=(v[G]+v[G+h])/2;np.savez(W/'skirt_grid.npz',G=G,h=h,mid=P);print('row spacing mm',np.median(np.linalg.norm(np.diff(P,axis=0),axis=2))*1000,'column spacing',np.median(np.linalg.norm(np.diff(P,axis=1),axis=2))*1000,'hem length',np.linalg.norm(np.diff(P[-1],axis=0),axis=1).sum(),'waist',np.linalg.norm(np.diff(P[0],axis=0),axis=1).sum())
print('waist z',P[0,:,2].min(),P[0,:,2].max(),'hem z',P[-1,:,2].min(),P[-1,:,2].max());print('edges at rows 0,mid,last: first col',(P[[0,nr//2,-1],0]*1000).round().tolist(),'last col',(P[[0,nr//2,-1],-1]*1000).round().tolist())
