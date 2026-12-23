# Continuity over all 6,672 frames: pops, turns, idle crowds, crossings. Uses flow0..3.npz and craft.npz.
import numpy as np,collections,sys
from pathlib import Path
P=Path(__file__).resolve().parent;q=[np.load(P/f'flow{i}.npz') for i in range(4)];ref=list(zip(q[0]['a'],q[0]['b']))
A=np.empty((6672,len(ref),4),'f4');n=0
for z in q:
    w={k:i for i,k in enumerate(zip(z['a'],z['b']))};assert set(w)==set(ref);ix=[w[k] for k in ref];A[n:n+len(z['frames'])]=z['A'][:,ix];n+=len(z['frames'])
own=np.array([k[0] for k in ref]);part=np.array([k[1] for k in ref]);print('missing samples',int(np.isnan(A).sum()),'(a part that appears or vanishes would show here)')
cr=np.load(P/'craft.npz');cam=cr['A'][:,list(cr['n']).index('167 | Paul • Home at dusk')];O=np.array([7.5,8124.72,0]);cp=cam[:,:3,3]*1.5-O;cf=cr['fr']
def near(track):                                                           # distance to the pilot at each stored camera frame
    return np.linalg.norm(A[cf-1][:,track,:3]-cp[:,None],axis=2)
kind=collections.OrderedDict()
for i,o in enumerate(own):kind.setdefault('Dray (1.6.11a)' if o.startswith('Dray') else o,[]).append(i)
V=np.linalg.norm(np.diff(A[:,:,:2],axis=0),axis=2)*24;Z=np.abs(np.diff(A[:,:,2],axis=0))*24;Y=np.abs((np.diff(A[:,:,3],axis=0)+np.pi)%(2*np.pi)-np.pi)*24;AC=np.abs(np.diff(V,axis=0))*24
for k,ix in kind.items():
    v=V[:,ix];print('%-44s parts %4d  speed max %.2f typical %.2f m/s  accel max %.1f  climb max %.2f  turn max %.0f deg/s  idle share %.2f  never moves %d'%(k[:44],len(ix),v.max(),np.median(v[v>.05]) if (v>.05).any() else 0,AC[:,ix].max(),Z[:,ix].max(),np.degrees(Y[:,ix].max()),(v<.02).mean(),(v.max(0)<.05).sum()))
# pops: more than three times the 99.9th percentile step
for k,ix in kind.items():
    v=V[:,ix];lim=max(3*np.percentile(v,99.9),1.);b=np.argwhere(v>lim)
    if len(b):print('POP',k,len(b),[(int(f)+1,part[ix[j]][-30:],round(float(v[f,j]),1),round(float(np.linalg.norm(A[f,ix[j],:3]-cp[np.argmin(abs(cf-f-1))])),0)) for f,j in b[:6]])
# drays, trains and Rooks as oriented boxes against each other; people as circles
def size(i):
    o,p=own[i],part[i]
    if o.startswith('Dray') or 'Hull' in p:return 7.1,1.6
    if 'Sled' in p:return 9.,3.1
    if 'Rook' in p or 'Rook' in o or 'Garrison' in o:return 18.2,11.7
    return None
B=[i for i in range(len(ref)) if size(i)];S=np.array([size(i) for i in B]);C=A[:,B];worst=[]
off=np.array([-.4 if own[i].startswith('Dray') else 0. for i in B])
for f in range(0,6672,3):
    c=C[f];d=np.linalg.norm(c[:,None,:2]-c[None,:,:2],axis=2);r=np.hypot(S[:,0],S[:,1]);I,J=np.where(np.triu((d<r[:,None]+r[None]+1)&(abs(c[:,None,2]-c[None,:,2])<8),1))
    for i,j in zip(I,J):
        g=-9e9
        for a,b in((i,j),(j,i)):
            u=np.array([np.cos(c[a,3]),np.sin(c[a,3])]);w=np.array([-u[1],u[0]]);h=c[b,:2]-c[a,:2];t=c[b,3]-c[a,3]
            if 'Rook' in part[B[a]] or 'Garrison' in own[B[a]]:pass
            ea=S[a];eb=S[b];g=max(g,abs(h@u)-ea[0]-eb[0]*abs(np.cos(t))-eb[1]*abs(np.sin(t)),abs(h@w)-ea[1]-eb[0]*abs(np.sin(t))-eb[1]*abs(np.cos(t)))
        if own[B[i]]==own[B[j]] and abs(d[i,j]-20)<2.5:continue             # coupled cars of one train
        worst.append((g,f+1,own[B[i]][:34],part[B[i]][-16:],own[B[j]][:34],part[B[j]][-16:],round(float(np.linalg.norm(c[i,:3]-cp[np.argmin(abs(cf-f-1))])))))
T={}
for w in worst:
    k=(w[2],w[4],w[3] if 'Dray' not in w[2] else '',w[5] if 'Dray' not in w[4] else '')
    if k not in T or w[0]<T[k][0]:T[k]=w+(0,)
for w in sorted(T.values())[:16]:print('VEHICLE GAP %.2f m frame %d %s / %s, %s m from pilot'%(w[0],w[1],w[2]+w[3],w[4]+w[5],w[6]))
# people against vehicles and against each other
W=[i for i in range(len(ref)) if size(i) is None and ('Pilgrim' in part[i] or 'esident' in own[i] or 'Tides' in own[i] or 'walk' in own[i].lower() or 'Stallholder' in own[i])];print('people tracks',len(W),collections.Counter(own[W]).most_common(12))
pw=[]
pp=collections.Counter();pm=9e9
for f in range(0,6672,6):
    c=A[f,W];v=C[f]
    d=c[:,None,:2]-v[None,:,:2];u=np.stack([np.cos(v[:,3]),np.sin(v[:,3])],1);a=np.abs((d*u[None]).sum(2))-S[:,0];b=np.abs(d[...,0]*-u[None,:,1]+d[...,1]*u[None,:,0])-S[:,1];g=np.where((abs(c[:,None,2]-v[None,:,2])<6),np.maximum(a,b),9e9);m=np.unravel_index(g.argmin(),g.shape);pw.append((float(g[m]),f+1,own[W[m[0]]][:30],own[B[m[1]]][:30]))
    o=np.argsort(c[:,0]);cs=c[o]
    for s_ in range(1,25):
        e=np.linalg.norm(cs[s_:,:3]-cs[:-s_,:3],axis=1);k=np.where(e<.45)[0]
        for h in k:
            if 'Fort' in own[W[o[h]]]:continue
            pp[tuple(sorted((W[o[h]],W[o[h+s_]])))]+=1;pm=min(pm,e[h])
pw.sort();print('PERSON TO VEHICLE closest',pw[:3]);print('PEOPLE CLOSER THAN 0.45 m: pairs',len(pp),'closest %.2f'%pm if pp else '','samples',sum(pp.values()),[(own[a][:22],own[b][:22],n) for (a,b),n in pp.most_common(5)])
# crowds in view: share of walkers moving while the pilot is within 700 m
wk=[i for i in W if V[:,i].max()>.05];D=near(wk);act=V[np.minimum(cf-1,6670)][:,wk]>.05
for lo,hi in((3400,3700),(3700,4000),(4000,4250),(4250,4700),(5300,5800)):
    m=(cf>=lo)&(cf<hi);z=D[m]<900
    if z.any():
        r=[act[m][i][z[i]].mean() for i in range(m.sum()) if z[i].sum()>5] or [np.nan];print('CROWD frames %d-%d: %d walkers within 900 m, moving share %.2f to %.2f'%(lo,hi,z.any(0).sum(),min(r),max(r)))
# all pauses at once?