# Last touch on the cloth run: where a pleat still cuts through itself it is opened a little, softly fading out along the robe and over time.
# mend.py IN.npz OUT.npz
import numpy as np,sys,time
from pathlib import Path
import selfcross
T0=time.time();Z=np.load(sys.argv[1]);nr,nc,f0=int(Z['nr']),int(Z['nc']),int(Z['f0']);G0=Z['P'].reshape(-1,nr,nc,3).astype(np.float32);nf=len(G0)
def blur(A,ax,sig):
    n=int(np.ceil(sig*2.5));k=np.exp(-.5*(np.arange(-n,n+1)/sig)**2);k/=k.sum();pad=[(0,0)]*A.ndim;pad[ax]=(n,n);B=np.pad(A,pad,'edge');o=0
    for i,w in enumerate(k):
        s=[slice(None)]*A.ndim;s[ax]=slice(i,i+A.shape[ax]);o=o+B[tuple(s)]*np.float32(w)
    return o
def cloth_smooth(G,n):
    """n rounds of evening out along the rows; the two free front edges stay"""
    for _ in range(n):
        d=np.zeros_like(G);d[:,:,1:-1]=(G[:,:,2:]+G[:,:,:-2])*.5-G[:,:,1:-1];G=G+d*np.float32(.5)
    return G
LV=[G0];                                                         # the same robe, evened out more and more
for n in(4,8,16,32):LV.append(cloth_smooth(LV[-1],n))
A=np.zeros((nf,nr,nc),np.float32);last=None                      # how much, 0 .. 4
def put(A):
    i=np.clip(np.floor(A).astype(int),0,len(LV)-2);w=(A-i)[...,None];o=np.empty_like(G0)
    for k in range(len(LV)-1):
        m=i==k;o[m]=LV[k][m]*(1-w[m])+LV[k+1][m]*w[m]
    return o
look=np.arange(nf);hist=[]
for it in range(16):
    G=put(A);C=[]
    for q_ in np.array_split(look,max(1,len(look)//48)):          # only frames that can have changed for the better
        c=selfcross.faces(G[q_],band=16);c[:,0]=q_[c[:,0]];C.append(c)
    C=np.concatenate(C);bad=np.unique(C[:,0]);hist.append(len(C));print(it,'crossings',len(C),'frames',len(bad),'touched share',round(float((A>.05).mean()),4),round(time.time()-T0,1),flush=True)
    if not len(C) or (len(hist)>3 and hist[-1]>=hist[-4]):break
    look=np.unique(np.clip((bad[:,None]+np.arange(-1,2)[None]).ravel(),0,nf-1))
    S=np.zeros((nf,nr,nc),np.float32)
    for f,r,c,k in C.tolist():S[f,max(0,r-1):r+2,max(0,c-1):c+k+3]=1
    q=np.maximum.reduce([np.roll(S,j,0) if j else S for j in range(-3,4)]);q=np.maximum.reduce([q]+[np.pad(q,((0,0),(j,0),(0,0)))[:,:nr] for j in(1,2)]+[np.pad(q,((0,0),(0,j),(0,0)))[:,j:] for j in(1,2)]);q=blur(blur(blur(q,0,2.5),1,2.),2,2.5);A=np.minimum(A+q*.45,4)
print('left over (frame, row, column, distance)',[(int(a+f0),int(b),int(c),int(d)) for a,b,c,d in C[:14]]);G=put(A);d=np.linalg.norm(G-G0,axis=3)*1000;print('moved mm 99/99.9/max',np.percentile(d,[99,99.9,100]).round(1));j=np.linalg.norm(np.diff(G-G0,axis=0),axis=3)*1000;print('extra movement per frame mm 99.9/max',np.percentile(j,[99.9,100]).round(2))
np.savez(sys.argv[2],P=G.reshape(nf,-1,3).astype('f'),f0=f0,nr=nr,nc=nc);print('saved',sys.argv[2],round(time.time()-T0,1))
