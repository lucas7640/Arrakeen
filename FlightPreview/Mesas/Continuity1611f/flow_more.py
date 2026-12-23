# Follow-ups: turning squads and columns while in view, idle walkers near the pilot, other moving objects beside the Drays.
import numpy as np,collections
from pathlib import Path
P=Path(__file__).resolve().parent;q=[np.load(P/f'flow{i}.npz') for i in range(4)];ref=list(zip(q[0]['a'],q[0]['b']));A=np.empty((6672,len(ref),4),'f4');n=0
for z in q:
    w={k:i for i,k in enumerate(zip(z['a'],z['b']))};ix=[w[k] for k in ref];A[n:n+len(z['frames'])]=z['A'][:,ix];n+=len(z['frames'])
own=np.array([k[0] for k in ref]);part=np.array([k[1] for k in ref]);cr=np.load(P/'craft.npz');cf=cr['fr'];cam=cr['A'][:,list(cr['n']).index('167 | Paul • Home at dusk')][:,:3,3]*1.5-[7.5,8124.72,0]
V=np.linalg.norm(np.diff(A[:,:,:2],axis=0),axis=2)*24;Y=np.degrees(np.abs((np.diff(A[:,:,3],axis=0)+np.pi)%(2*np.pi)-np.pi))*24
for k in ('Fort | Patrols','Fort | Rook columns','Fort | Garrison column'):
    ix=np.where(own==k)[0]
    for a in range(2560,2900,40):
        v=V[a:a+40][:,ix];y=Y[a:a+40][:,ix];d=np.linalg.norm(A[a+20,ix,:3]-cam[np.argmin(abs(cf-a-20))],axis=1);print(k,a,'near %d m'%d.min(),'speed %.2f..%.2f'%(v.min(),v.max()),'turn max %.1f'%y.max(),'standing share %.2f'%(v<.03).mean())
for k in ('Tides | Street and court walkers','Bazaar | Stallholders'):
    ix=np.where(own==k)[0]
    for a in range(3700,4700,50):
        d=np.linalg.norm(A[a+25][ix,:3]-cam[np.argmin(abs(cf-a-25))],axis=1)
        for R in (250,600):
            m=d<R
            if m.sum()>4:mv=V[a:a+50][:,ix[m]]>.05;print(k[:22],a,'within',R,'m:',int(m.sum()),'moving share %.2f'%mv.mean(),'never moves in these 2 s %.2f'%(~mv.any(0)).mean())
st=np.where((np.char.startswith(own.astype(str),'Dray')))[0];z=[i for i in st if V[:,i].max()<.05];print('Dray that never moves',[own[i] for i in z],A[0,z])
t=[np.load(P/f'trace_before.npz')] if (P/'trace_before.npz').exists() else []
if t:
    t=t[0];nm=t['names'];fr=t['frames'];X=t['A'][:,:,:3,3]*1.5-[7.5,8124.72,0];mvd=np.ptp(X,axis=0).max(1)>1.
    top=[i for i in np.where(mvd)[0] if not str(nm[i]).startswith('Dray')];c=collections.Counter(str(nm[i]).split('|')[0].split('•')[0][:26] for i in top);print('other moving objects',len(top),c.most_common(25))
    dr=[i for i in range(len(nm)) if str(nm[i]) in set(own[st])]
    for f in (1633,2353,2665,2953):
        if f not in fr:continue
        j=list(fr).index(f);d=np.linalg.norm(X[j][top][:,None]-X[j][dr][None],axis=2);b=np.argsort(d.ravel())[:4];print('frame',f,[(str(nm[top[k//len(dr)]])[:34],str(nm[dr[k%len(dr)]])[:26],round(float(d.ravel()[k]),1)) for k in b])