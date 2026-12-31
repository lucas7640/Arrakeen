# Where does the robe cross itself? Looks at every row of the cloth cage as a line seen from above and counts places where it cuts its own neighbour (up to 24 columns away).
# selfcross.py [robe.npz] [every]
import numpy as np,sys,time
from pathlib import Path
W=Path(__file__).resolve().parent/'work'
def crosses(G,band=24):
    """G: frames x rows x columns x 3 -> for every pair distance k the crossing segments: frame, row, column, k"""
    X=G[...,:2];a,b=X[:,:,:-1],X[:,:,1:];cr=lambda u,v:u[...,0]*v[...,1]-u[...,1]*v[...,0];out=[];zz=G[:,:,:-1,2]
    for k in range(2,band+1):
        p,q,r,s=a[:,:,:-k],b[:,:,:-k],a[:,:,k:],b[:,:,k:];d1=cr(q-p,r-p);d2=cr(q-p,s-p);d3=cr(s-r,p-r);d4=cr(s-r,q-r);m=(d1*d2<0)&(d3*d4<0)&(np.abs(zz[:,:,:-k]-zz[:,:,k:])<.02)
        f,i,c=np.nonzero(m);out.append(np.c_[f,i,c,np.full(len(f),k)])
    return np.concatenate(out)
def faces(G,half=.0017,band=24):
    """the same for the inner and the outer face of the cloth"""
    t=np.zeros_like(G[...,:2]);t[:,:,1:-1]=G[:,:,2:,:2]-G[:,:,:-2,:2];t[:,:,0]=G[:,:,1,:2]-G[:,:,0,:2];t[:,:,-1]=G[:,:,-1,:2]-G[:,:,-2,:2];t/=np.maximum(np.linalg.norm(t,axis=-1,keepdims=True),1e-9);o=[]
    for s in(-half,half):
        X=G.copy();X[...,0]-=t[...,1]*s;X[...,1]+=t[...,0]*s;o.append(crosses(X,band))
    return np.unique(np.concatenate(o),axis=0)
if __name__=='__main__':
    T0=time.time();Z=np.load(sys.argv[1] if len(sys.argv)>1 else W/'robe.npz');ev=int(sys.argv[2]) if len(sys.argv)>2 else 4;nr,nc,f0=int(Z['nr']),int(Z['nc']),int(Z['f0']);P=Z['P'].reshape(-1,nr,nc,3);P0=np.load(W/'skirt_grid.npz')['mid'][::3,::2]
    r0=crosses(P0[None]);print('rest shape crossings',len(r0));C=crosses(P[::ev]);F_=faces(P[::ev]);print('with thickness',len(F_),'in the rest shape',len(faces(P0[None])));print('frames looked at',len(P[::ev]),'frames with a crossing',len(np.unique(C[:,0])),'crossings',len(C))
    if len(C):
        mid=C[:,2]+C[:,3]//2;h=np.bincount(mid//8,minlength=nc//8+1);print('by column group of 8',[(i*8,int(n)) for i,n in enumerate(h) if n]);h=np.bincount(C[:,1]//5);print('by row group of 5',h.tolist());print('worst frames',[(int(f*ev+f0),int(n)) for f,n in sorted(enumerate(np.bincount(C[:,0])),key=lambda t:-t[1])[:8]]);print('pair distance',np.bincount(C[:,3]).tolist())
    print('time',round(time.time()-T0,1))
