# the narrowing in numbers: nothing folds over, layers keep their order, how wide he is before and after
import numpy as np,sys
from pathlib import Path
H=Path(__file__).resolve().parent;sys.path.insert(0,str(H));import shoulders as S
for kind in('new','old'):
    z=np.linspace(.8,1.75,400);x=np.linspace(0,.45,1800);X,Z=np.meshgrid(x,z);Y=X-S.shift(X,Z,kind);d=np.diff(Y,axis=1)/np.diff(x)[None];i=np.unravel_index(d.argmin(),d.shape);print(kind,'narrowest squeeze',d.min().round(3),'at z',z[i[0]].round(3),'x',x[i[1]].round(3),'one to one',bool((d>0).all()))
    A=np.load(H/'work'/('uni_%s.npz'%kind));N=list(map(str,A['names']));B={n:b for n,b in zip(map(str,A['bones']),A['B0'])};k=S.KIND[kind]['d']
    print('  joint',(B['upperarm_l'][0,3]*1.5-k).round(4),(B['upperarm_r'][0,3]*1.5+k).round(4))
    ax={s:[B[b+q][:3,3]*1.5-np.array([s*k,0,0]) for b in('upperarm_','lowerarm_','hand_')] for s,q in((1,'l'),(-1,'r'))};j=N.index('Hayt | coat');v=A['v%d'%j];G=list(map(str,A['g%d'%j]));w=A['w%d'%j];arm=np.zeros(len(v));q=np.array([g.startswith(S.ARMB[:3]) for g in G]);m=q[w[:,1].astype(int)];np.add.at(arm,w[m,0].astype(int),w[m,2]);n=S.warp(v,kind,arm,None,ax);t=A['t%d'%j]
    nr=lambda p:np.cross(p[t[:,1]]-p[t[:,0]],p[t[:,2]]-p[t[:,0]]);a,b=nr(v),nr(n);la,lb=np.linalg.norm(a,axis=1),np.linalg.norm(b,axis=1);c=(a*b).sum(1)/np.maximum(la*lb,1e-20);ok=la>np.percentile(la,2);print('  coat faces turned over',int((c[ok]<0).sum()),'of',int(ok.sum()),'smallest area ratio',np.percentile((lb/np.maximum(la,1e-20))[ok],[0,1,50]).round(2))
    r=(lb/np.maximum(la,1e-20));i=np.where(ok&(r<.4))[0];print('  strongly squeezed faces',len(i),'around',v[t[i]].mean(1)[:3].round(3).tolist() if len(i) else '',(np.percentile(np.abs(v[t[i]].mean(1)),[5,95],axis=0).round(3).tolist() if len(i) else ''))
    for h in(1.22,1.28,1.34,1.40,1.46,1.52,1.56):
        f=lambda p,s:(abs(p[abs(p[:,2]-h)<.006,0]).max()*200).round(1) if s else 0
        g=lambda p:(abs(p[(abs(p[:,2]-h)<.006)&(arm<.25),0]).max()*200).round(1);e=lambda p:(abs(p[(abs(p[:,2]-h)<.006)&(arm>.75),0]).min()*200).round(1) if ((abs(p[:,2]-h)<.006)&(arm>.75)).any() else None
        print('   height %.2f'%h,'wide cm',f(v,1),'to',f(n,1),'| chest',g(v),'to',g(n),'| arms start',e(v),'to',e(n))
