# Reads a saved temple roof file and looks for slabs lying in each other, kerbs standing in slabs, and parts that hang in the air. Reads only.
import bpy,numpy as np
O={o.name.split(' | ')[1]:o for o in bpy.data.objects if o.type=='MESH'}
def isl(o):
    me=o.data;n=len(me.vertices);P=np.empty(n*3,'f');me.vertices.foreach_get('co',P);P=P.reshape(-1,3);e=np.empty(len(me.edges)*2,'i');me.edges.foreach_get('vertices',e);e=e.reshape(-1,2);L=np.arange(n)
    while True:
        M=L.copy();np.minimum.at(M,e[:,0],L[e[:,1]]);np.minimum.at(M,e[:,1],L[e[:,0]]);M=M[M]
        if (M==L).all():break
        L=M
    u,i=np.unique(L,return_inverse=True);lo=np.full((len(u),3),1e9);hi=-lo;np.minimum.at(lo,i,P);np.maximum.at(hi,i,P);ln=[P[i==k] for k in range(0)];return lo,hi,P,i
B={n:isl(o) for n,o in O.items()}
from collections import defaultdict
def rect(P,i,n):
    """true footprints: the outline points of every part, for the exact test between turned slabs"""
    o=np.argsort(i,kind='stable');c=np.r_[0,np.cumsum(np.bincount(i,minlength=n))];return [P[o[c[k]:c[k+1]],:2] for k in range(n)]
def sat(a,b,m=.05):
    """do two convex outlines overlap by more than m?"""
    for A in(a,b):
        k=max(3,len(A)//3) if len(A)%3==0 else len(A);Q=A[:k];E=np.roll(Q,-1,0)-Q;l=np.linalg.norm(E,axis=1);E=E[l>.05]/l[l>.05][:,None];N=np.c_[-E[:,1],E[:,0]];p,q=a@N.T,b@N.T
        if (np.minimum(p.max(0),q.max(0))-np.maximum(p.min(0),q.min(0))<m).any():return False
    return True
def slabs(n):
    lo,hi,P,i=B[n];S=rect(P,i,len(lo));order=np.argsort(lo[:,0]);order=order[(hi-lo)[order].max(1)<34];r=[]          # the flat beds under the slabs are left out
    for a in range(len(order)):
        x=order[a]
        for y in order[a+1:]:
            if lo[y,0]>hi[x,0]-.05:break
            if (lo[y,1:]<hi[x,1:]-.04).all() and (hi[y,1:]>lo[x,1:]+.04).all() and sat(S[x],S[y]):r.append(x)
    print('PARTS',n,'slabs in each other',len(r),'of',len(lo),[lo[x].round(1).tolist() for x in r[:6]])
for n in O:
    if 'paving' in n:slabs(n)
# what stands there already: hall, temple, wings, ground (own frame)
E=[((-554.24,-19.8,-1),(554.24,100,51.8)),((-329.55,-625.9,-1),(329.55,-84.8,55.4)),((539.3,-1098.3,-1),(599.2,100,38.)),((-599.2,-1098.3,-1),(-539.3,100,38.)),((-600,-1100,-9),(600,100,.2))]
lo=np.concatenate([b[0] for b in B.values()]);hi=np.concatenate([b[1] for b in B.values()]);N=np.concatenate([[n]*len(b[0]) for n,b in B.items()]);ok=np.zeros(len(lo),bool)
for a,b in E:ok|=((lo<np.array(b)+.05)&(hi>np.array(a)-.05)).all(1)
bad=[]
for i in np.where(~ok)[0]:
    t=(lo[:,:2]<hi[i,:2]+.05).all(1)&(hi[:,:2]>lo[i,:2]-.05).all(1)&(lo[:,2]<lo[i,2]-.02)&(hi[:,2]>lo[i,2]-.12)
    if not t.any():bad.append(i)
print('PARTS hanging in the air',len(bad),'of',len(lo),[(N[i],lo[i].round(1).tolist(),hi[i].round(1).tolist()) for i in bad[:8]])
