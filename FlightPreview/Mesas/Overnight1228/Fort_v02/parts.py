# Reads a saved fort file and looks for slabs lying in each other, kerbs standing in slabs, and parts that hang in the air. Reads only.
import bpy,sys,numpy as np
O={o.name.split(' | ')[1]:o for o in bpy.data.objects if o.type=='MESH'}
def isl(o):
    me=o.data;n=len(me.vertices);P=np.empty(n*3,'f');me.vertices.foreach_get('co',P);P=P.reshape(-1,3);e=np.empty(len(me.edges)*2,'i');me.edges.foreach_get('vertices',e);e=e.reshape(-1,2);L=np.arange(n)
    while True:
        M=L.copy();np.minimum.at(M,e[:,0],L[e[:,1]]);np.minimum.at(M,e[:,1],L[e[:,0]]);M=M[M]
        if (M==L).all():break
        L=M
    u,i=np.unique(L,return_inverse=True);lo=np.full((len(u),3),1e9);hi=-lo;np.minimum.at(lo,i,P);np.maximum.at(hi,i,P);return lo,hi
B={n:isl(o) for n,o in O.items()}
def hits(A,C,m,same=False):
    """pairs of boxes that share space, after taking m off every side"""
    la,ha=A[0]+m,A[1]-m;lc,hc=C[0]+m,C[1]-m;r=[];order=np.argsort(lc[:,0]);lx=lc[order,0];w=(hc[:,0]-lc[:,0]).max()
    for i in range(len(la)):
        k=order[np.searchsorted(lx,la[i,0]-w):np.searchsorted(lx,ha[i,0])];k=k[(lc[k]<ha[i]).all(1)&(hc[k]>la[i]).all(1)]
        if same:k=k[k>i]
        r+=[(i,j) for j in k]
    return r
def say(t,r,A):print('PARTS',t,len(r),[A[0][i].round(1).tolist() for i,_ in r[:6]])
Y=B['yard paving'];say('yard slabs in each other',hits(Y,Y,.03,True),Y);K=B['yard kerbs and channels'];h=K[1][:,2]-K[0][:,2]<.9;K=(K[0][h],K[1][h]);say('yard kerbs standing in slabs',hits(K,Y,.03),K)
R=B['roof paving'];f=R[1][:,2]<44.6;R=(R[0][f],R[1][f]);say('roof slabs in each other (cut corners count as false hits)',hits(R,R,.03,True),R);S=B['roof service strips'];say('service strip parts in each other',hits(S,S,.04,True),S)
C=B['cistern paving'];f=(C[1][:,2]<.33)&((C[1]-C[0]).max(1)<30);C=(C[0][f],C[1][f]);say('cistern slabs in each other (cut corners count as false hits)',hits(C,C,.03,True),C);A=B['yard kerbs and channels'];h=A[1][:,2]-A[0][:,2]<1.2;A=(A[0][h],A[1][h]);say('lane and court kerbs in yard slabs',hits(B['north lane kerbs'],Y,.03),B['north lane kerbs']);say('lamp bases in yard kerbs',hits(B['lamp bases'],A,.03),B['lamp bases'])
lo=np.concatenate([b[0] for b in B.values()]);hi=np.concatenate([b[1] for b in B.values()]);N=np.concatenate([[n]*len(b[0]) for n,b in B.items()])
up=np.where(((lo[:,2]>.35)&(lo[:,2]<41))|(lo[:,2]>44.6))[0];bad=[]
for i in up:
    t=(lo[:,:2]<hi[i,:2]+.05).all(1)&(hi[:,:2]>lo[i,:2]-.05).all(1)&(lo[:,2]<lo[i,2]-.02)&(hi[:,2]>lo[i,2]-.12)
    if not t.any():bad.append(i)
print('PARTS hanging in the air',len(bad),'of',len(up),[(N[i],lo[i].round(1).tolist()) for i in bad[:6]])
