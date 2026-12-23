# Step 2 of the survey: how large every drawn item gets on screen, per spell on screen. Runs with Blender's own Python, without Blender.
# python -I score.py DATADIR CONFIG.json    writes DATADIR/scores.json and prints a summary
import json,sys,numpy as np,collections,time
from pathlib import Path
D=Path(sys.argv[1]);cfg=json.loads(Path(sys.argv[2]).read_text('utf8'));T0=time.time()
J=json.loads((D/'items.json').read_text());A=np.load(D/'items.npy').reshape(-1,3,4).astype('f8');P=sorted(D.glob('trace_*.npz'),key=lambda p:int(p.stem[6:]));Z=[np.load(p) for p in P]
cam=np.concatenate([z['cam'] for z in Z]);mats=np.concatenate([z['mats'] for z in Z]).reshape(len(cam),-1,3,4).astype('f8');hide=np.concatenate([z['hide'] for z in Z]);names=[str(n) for n in Z[0]['names']];ni={n:i for i,n in enumerate(names)}
W,H=cfg['resolution'];margin=cfg['survey']['frame_margin'];near=cfg['survey']['near_limit_units'];lv=[v*H/1080 for v in cfg['levels_px_at_1080']]
ML=J['meshes'];bb=np.array([[np.min(m['bb'],0),np.max(m['bb'],0)] for m in ML]);mesh=np.array(J['mesh']);inst=np.array(J['inst']);top=np.array([ni.get(t,-1) for t in J['tops']])
ok=top>=0
def inv(M):
    R=M[...,:3];t=M[...,3];Q=np.linalg.pinv(R);return Q,-(Q@t[...,None])[...,0]
# item placement relative to its parent object (rigid all through the film: motion comes from the parent)
Q,q=inv(mats[0][top]);L=np.empty_like(A);L[:,:,:3]=Q@A[:,:,:3];L[:,:,3]=(Q@A[:,:,3,None])[...,0]+q
moving=(np.abs(mats-mats[:1]).max((2,3))>1e-3).any(0)
c0=bb.mean(1);h0=(bb[:,1]-bb[:,0])/2
n=len(mesh);F=len(cam);best=np.zeros(n,'f4');first=np.full(n,-1);last=np.full(n,-1);spells=np.zeros(n,'i2');was=np.zeros(n,bool);mind=np.full(n,1e9,'f4')
fixed_c=(A[:,:,:3]@c0[mesh][:,:,None])[...,0]+A[:,:,3];fixed_e=np.abs(A[:,:,:3])@h0[mesh][:,:,None]
fixed_e=fixed_e[...,0];mv=np.flatnonzero(moving[top]&ok)
size=np.zeros((F,n),'f2') if n*F<4e8 else None
for i in range(F):
    c=fixed_c;e=fixed_e
    if len(mv):
        c=c.copy();e=e.copy();M=mats[i][top[mv]];l=L[mv];R=M[:,:,:3]@l[:,:,:3];t=(M[:,:,:3]@l[:,:,3,None])[...,0]+M[:,:,3];c[mv]=(R@c0[mesh[mv]][:,:,None])[...,0]+t;e[mv]=(np.abs(R)@h0[mesh[mv]][:,:,None])[...,0]
    C=cam[i,1:13].reshape(3,4);R=C[:,:3]/np.linalg.norm(C[:,:3],axis=0);d=c-C[:,3];dist=np.linalg.norm(np.maximum(np.abs(d)-e,0),axis=1);k=cam[i,13]/cam[i,14]*W   # nearest point of the box, lens in pixels
    v=d@R;ex=e@np.abs(R);z=-v[:,2]+ex[:,2];zz=np.maximum(z,1e-6);half=np.array([.5+margin,.5*H/W+margin])*W/k                              # box against the widened frame
    x=v[:,0]-cam[i,15]*cam[i,14]/cam[i,13]*zz;y=v[:,1]-cam[i,16]*cam[i,14]/cam[i,13]*zz
    see=(z>0)&(np.abs(x)-ex[:,0]<half[0]*zz)&(np.abs(y)-ex[:,1]<half[1]*zz)&~hide[i][top]&ok
    px=np.where(see,np.minimum(2*np.linalg.norm(ex[:,:2],axis=1)*k/np.maximum(dist,near),30000),0);size[i]=px
    best=np.maximum(best,px);mind=np.where(see,np.minimum(mind,dist),mind);first=np.where(see&(first<0),i,first);last=np.where(see,i,last);spells+=(see&~was);was=see
hr=hide.all(0)[top]|~ok
np.savez(D/'scores.npz',best=best,near=mind,first=np.where(first>=0,cam[first,0],-1),last=np.where(last>=0,cam[last,0],-1),spells=spells,size=size,frames=cam[:,0],mesh=mesh,top=top,never_drawn=hr,moving=moving[top],inst=inst)
lev=np.select([best>=lv[0],best>=lv[1],best>=lv[2],best>0],['hero','mid','far','tiny'],'unseen');lev[hr]='not rendered'
tris=np.array([m['tris'] for m in ML]);print('SCORE items',n,'frames',F,'moving',len(mv))
for l in ('hero','mid','far','tiny','unseen','not rendered'):
    m=lev==l;u=np.unique(mesh[m]);print('SCORE %-13s %7d items %5d meshes, unique triangles %6.2f M, drawn %7.2f M'%(l,m.sum(),len(u),tris[u].sum()/1e6,tris[mesh[m]].sum()/1e6))
# heaviest meshes against the largest size any copy reaches
mb=np.zeros(len(ML));np.maximum.at(mb,mesh[~hr],best[~hr]);cnt=np.bincount(mesh[~hr],minlength=len(ML));o=np.argsort(-tris*(cnt>0))
print('SCORE heaviest rendered meshes: triangles, copies, largest px, name, type');[print('SCORE  %9d x%-6d %7.0f px  %s [%s]'%(tris[i],cnt[i],mb[i],ML[i]['object'],ML[i]['type'])) for i in o[:cfg['survey'].get('list',45)]]
json.dump({ML[i]['object']:dict(px=round(float(mb[i]),1),copies=int(cnt[i]),tris=int(tris[i]),type=ML[i]['type']) for i in range(len(ML)) if cnt[i]},open(D/'scores.json','w'),indent=0);print('SCORE',round(time.time()-T0,1),'s')
