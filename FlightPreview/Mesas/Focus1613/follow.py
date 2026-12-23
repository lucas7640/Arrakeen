# Popping check that follows the picture motion: every block is found again in the next frame, then its light is compared.
import sys,numpy as np,OpenImageIO as oi
from concurrent.futures import ThreadPoolExecutor as T
F=sys.argv[1:]
def rd(f):return (oi.ImageBuf(f).get_pixels(oi.FLOAT)[:,:,:3].mean(2)*255).reshape(540,2,960,2).mean((1,3))
with T(6) as p:V=np.stack(list(p.map(rd,F))).astype('f')
n=60;w=np.outer(np.hanning(n),np.hanning(n));H,W=540//n*n,960//n*n;R=[]
def blocks(a):return a.reshape(H//n,n,W//n,n).transpose(0,2,1,3)
for i in range(len(V)-1):
    A,B=blocks(V[i,:H,:W]),blocks(V[i+1,:H,:W]);a=(A-A.mean((2,3),keepdims=True))*w;b=(B-B.mean((2,3),keepdims=True))*w
    f=np.fft.fft2(a).conj()*np.fft.fft2(b);c=np.fft.ifft2(f/(np.abs(f)+1e-3*np.abs(f).max((2,3),keepdims=True))).real;k=c.reshape(*c.shape[:2],-1).argmax(2);dy,dx=(k//n+n//2)%n-n//2,(k%n+n//2)%n-n//2
    o=np.full(k.shape,np.nan)
    for y in range(H//n):
        for x in range(W//n):
            v,u=dy[y,x],dx[y,x]
            if max(abs(v),abs(u))>22 or c[y,x].max()<.12:continue
            q0=V[i,y*n+max(0,-v):y*n+n-max(0,v),x*n+max(0,-u):x*n+n-max(0,u)];q1=V[i+1,y*n+max(0,v):y*n+n-max(0,-v),x*n+max(0,u):x*n+n-max(0,-u)];o[y,x]=(q1-q0).mean()
    R.append(o)
R=np.array(R);ok=~np.isnan(R);x=np.abs(R[ok]);print('blocks followed %.0f%%'%(ok.mean()*100),'light change of 255: median %.2f 95th %.2f 99th %.2f max %.1f'%(np.median(x),*np.percentile(x,[95,99]),x.max()))
Q=np.where(ok,R,0);J=np.where(ok[1:]&ok[:-1],np.minimum(np.abs(Q[1:]),np.abs(Q[:-1]))*(Q[1:]*Q[:-1]<0),0)
print('flicker (up then down) blocks over 2 of 255: %d of %d'%((J>2).sum(),(ok[1:]&ok[:-1]).sum()));
for i in np.argsort(-J.ravel())[:8]:f,y,x=np.unravel_index(i,J.shape);print(F[f+1].split('\\')[-1],'x',x*n*2,'y',y*n*2,'%.1f'%J[f,y,x])
