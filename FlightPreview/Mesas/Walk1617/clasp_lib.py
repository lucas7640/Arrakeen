# The forearm clasp: solves the pose of both right arms. Loaded with exec by pose_test.py and build.py.
from pathlib import Path
HERE=Path(__file__).resolve().parent;exec((HERE/'lib.py').read_text('utf8'));exec((HERE/'rigging.py').read_text('utf8'))
root=D.objects['167 | Hayt']
def step_vec(cfg):
    """how far Hayt stands to the side (mm in his own space: x, y), as a shift of his root"""
    return np.array(root.matrix_basis.to_3x3().normalized())@np.array([*cfg.get('hayt_step',[0,0]),0.])/1500
def stand(cfg):s.frame_set(6672);root.delta_location=step_vec(cfg).tolist();root.delta_rotation_euler=(0,0,math.radians(cfg.get('hayt_turn',0)));bpy.context.view_layer.update()
class Rig:
    """an existing rig in the file, with the few things the arm functions need"""
    def __init__(k,arm):k.arm=arm;k.names=[b.name for b in arm.data.bones];k.B0={b.name:np.array(b.matrix_local) for b in arm.data.bones}
    def head(k,n):return k.B0[n][:3,3]
    def now(k,b):return np.array(k.arm.pose.bones[b].matrix)@inv(k.B0[b])      # movement in the rig's own space
HR,PR=Rig(D.objects['Hayt 1.6.2 rig']),Rig(D.objects['Paul 1.6.2 rig'])
ap=lambda M4,p:np.asarray(p)@M4[:3,:3].T+M4[:3,3]
O=lambda *k:[o for o in D.objects if o.type=='MESH' and any(o.name.startswith(q) for q in k)]
class Forearm:
    """outer surface of a forearm as radius over length and angle; dist() is negative inside"""
    def __init__(k,rig,objs,skinny=0.):
        e,w=rig.head('lowerarm_r'),rig.head('hand_r');k.e=e;k.L=np.linalg.norm(w-e);k.ax=unit(w-e);k.u=unit(np.cross(k.ax,[0,1,0]));k.v=np.cross(k.ax,k.u)
        a=np.concatenate([coords(o.data) for o in objs]);t,r,q=k.polar(a);ok=(r<.075)&(t>-.02)&(t<k.L+.02);t,r,q=t[ok],r[ok],q[ok];k.nt,k.nq=26,36;R=np.full((k.nt,k.nq),np.nan)
        i=np.clip((t/k.L*(k.nt-1)).round().astype(int),0,k.nt-1);j=((q/tau*k.nq).round().astype(int))%k.nq
        for c in range(k.nt*k.nq):
            m=(i==c//k.nq)&(j==c%k.nq)
            if m.sum()>1:R[c//k.nq,c%k.nq]=np.percentile(r[m],90)
        for _ in range(60):
            m=np.isnan(R)
            if not m.any():break
            S=np.stack([np.roll(R,1,1),np.roll(R,-1,1),np.vstack([R[:1],R[:-1]]),np.vstack([R[1:],R[-1:]])]);c=(~np.isnan(S)).sum(0);v=np.nansum(S,0)/np.maximum(c,1);R[m&(c>0)]=v[m&(c>0)]
        k.R=(R+np.roll(R,1,1)+np.roll(R,-1,1))/3+skinny
    def polar(k,p):
        d=np.asarray(p)-k.e;t=d@k.ax;x,y=d@k.u,d@k.v;return t,np.hypot(x,y),np.arctan2(y,x)%tau
    def radius(k,t,q):
        a=np.clip(t/k.L*(k.nt-1),0,k.nt-1.001);b=(q/tau*k.nq)%k.nq;i=a.astype(int);j=b.astype(int)%k.nq;x,y=a-i,b-np.floor(b);j2=(j+1)%k.nq;R=k.R;return (R[i,j]*(1-x)+R[i+1,j]*x)*(1-y)+(R[i,j2]*(1-x)+R[i+1,j2]*x)*y
    def dist(k,p):t,r,q=k.polar(p);return np.maximum(r-k.radius(t,q),np.maximum(t-k.L-.01,-t-.01))
HF=Forearm(HR,O('Hayt | cuff -1.','Hayt | cuff ring -1','Hayt | cuff strap -1','Hayt | coat.','Hayt | hands'));PF=Forearm(PR,O('Paul | forearm wrapping','Paul | hands','Paul | palm wrapping'),.003/U)
PF.R[:int(.64*PF.nt)]+=.002/U
def segments(rig,obj):
    """points of the right hand's skin per bone"""
    o=O(obj)[0];a=coords(o.data);nm=[g.name for g in o.vertex_groups];best=np.full(len(a),-1);bw=np.zeros(len(a))
    for v in o.data.vertices:
        for g in v.groups:
            if g.weight>bw[v.index]:bw[v.index]=g.weight;best[v.index]=g.group
    out={}
    for i,b in enumerate(nm):
        if b.endswith('_r') and b.split('_')[0] in FN+('thumb','hand'):
            q=a[best==i]
            if len(q):out[b]=q[::max(1,len(q)//120)]
    return out
def cached(n,*a):
    p=HERE/'work'/(n+'_120.npz')
    if not p.exists():np.savez(p,**segments(*a))
    return dict(np.load(p))
HS,PS=cached('segH',HR,'Hayt | hands'),cached('segP',PR,'Paul | hands')
def close(rig,S,Hm,fore,F4,cfg,thumb=True):
    """Hm hand movement, F4 movement of the other man's forearm, both in Hayt's space. Fingers close joint by joint until the skin touches."""
    fr_=handframe(rig,'_r');Wi=inv(F4);D_=lambda M4,p:fore.dist(ap(Wi@Hm@M4,p));out=[];gap=cfg.get('gap',.0008)/U
    REL=cfg.get('relax',[(16,24,14),(20,28,16),(24,32,18),(28,36,20)])          # how a finger lies when it meets nothing
    for i,f in enumerate(FN):
        M4=np.eye(4);ang=[];B_=[f'{f}_0{j}_r' for j in(1,2,3)];hd=[rig.head(b) for b in B_];st_=cfg.get('step',1.5)
        for j in(0,1,2):                                                          # the rest of the finger comes along half bent; it stops when any part of it touches
            sp=rotv(fr_[:,2],cfg['spread'][i]) if j==0 else np.eye(3);AA=np.arange(cfg['start'][j],cfg['cap'][i][j]+1e-6,st_);mn=np.full(len(AA),9.)
            TT=np.stack([Wi@Hm@M4@about(rotv(fr_[:,0],-x)@sp,hd[j]) for x in AA]);C_=np.eye(4)
            for k in range(j,3):
                if k>j:C_=C_@about(rotv(fr_[:,0],-REL[i][k]*.7),hd[k])
                pts=S[B_[k]];G=TT@C_;q=pts@np.swapaxes(G[:,:3,:3],1,2)+G[:,None,:3,3];mn=np.minimum(mn,np.sort(fore.dist(q.reshape(-1,3)).reshape(len(AA),-1),1)[:,int(.04*len(pts))])
            hit=np.nonzero(mn[1:]<gap)[0];a=float(AA[hit[0]]) if len(hit) else float(REL[i][j])
            M4=M4@about(rotv(fr_[:,0],-a)@sp,hd[j]);ang.append(a)
        out.append(ang)
    if not thumb:return out
    J_=[rig.head(f'thumb_0{j}_r') for j in(1,2,3)];FL=unit(np.cross(J_[1]-J_[0],J_[2]-J_[1]))
    def chain(v):
        A=about(rotv(fr_[:,0],v[0])@rotv(fr_[:,1],v[1])@rotv(fr_[:,2],v[2]),J_[0]);B=A@about(rotv(fr_[:,0],v[3]),J_[1]);return A,B,B@about(rotv(fr_[:,0],v[4]),J_[2])
    tip=S['thumb_03_r'];tip=tip[np.argsort(np.linalg.norm(tip-J_[2],axis=1))[-40:]].mean(0);aim=np.array(cfg['taim'],float)
    def cost(v):
        A,B,C=chain(v);c=0
        for M4,b,w in((A,'thumb_01_r',2.),(B,'thumb_02_r',4.),(C,'thumb_03_r',6.)):
            d=D_(M4,S[b]);m=np.percentile(d,4);c+=w*max(0,gap-m)
            if b!='thumb_01_r':c+=(1.,2.)[b=='thumb_03_r']*abs(m-gap)
        x=unit(ap(Hm@C,tip)-ap(Hm@A,J_[1]));return c+cfg.get('aimw',.006)*(1-float(x@unit(aim)))+4e-5*float(np.abs(v)@np.array([.5,.5,.8,.4,.4]))
    rg=np.random.default_rng(5);lo,hi=np.array(cfg['tlo'],float),np.array(cfg['thi'],float);C_=[np.zeros(5)]+[rg.uniform(lo,hi) for _ in range(400)];C_.sort(key=cost);best=None
    for v0 in C_[:6]:
        v=v0.copy();c=cost(v);st=8.
        while st>.7:
            im=False
            for i in range(5):
                for g in(1,-1):
                    t=v.copy();t[i]=np.clip(t[i]+g*st,lo[i],hi[i]);q=cost(t)
                    if q<c-1e-7:v,c,im=t,q,True
            if not im:st/=2
        if best is None or c<best[0]:best=(c,v)
    return out,best[1],chain,best[0]
def hand_moves(rig,Hm,ang,spread,v,chain,q=1.,op=0.,opened=(10,12,8)):
    fr_=handframe(rig,'_r');Z_={}
    for i,f in enumerate(FN):
        M4=np.eye(4)
        for j in(1,2,3):
            b=f'{f}_0{j}_r';R=rotv(fr_[:,0],-(ang[i][j-1]*q-opened[j-1]*op))
            if j==1:R=R@rotv(fr_[:,2],spread[i]*q)
            M4=M4@about(R,rig.head(b));Z_[b]=Hm@M4
    for j,M4 in enumerate(chain(np.asarray(v)*q)):Z_[f'thumb_0{j+1}_r']=Hm@M4
    return Z_
def frame(across,forward):
    f=unit(forward);a=np.asarray(across,float);a=unit(a-f*(a@f));return np.stack([a,f,np.cross(a,f)],1)
def solve(cfg,T,U0,F0,H0):
    """T: Paul's rig in Hayt's space. Gives movements in each rig's own space at full grip."""
    z=np.array([0,0,1.]);an=math.radians(cfg['axis']);d=np.array([math.sin(an),-math.cos(an),0]);side=np.cross(z,d)          # d: from Hayt to Paul, side: Hayt's palm looks this way
    C=np.array(cfg['centre'],float);ov,sep=cfg['overlap']/1500,cfg['apart']/1500;wh=C+d*ov/2-side*sep/2+z*cfg['lift']/1500;wp=C-d*ov/2+side*sep/2-z*cfg['lift']/1500
    def tgt(fw,pal,dev,flex,roll):                      # dev: fingers tip down, flex: fingers bend towards the palm side, roll: palm turns down
        R=rotv(np.cross(fw,-z),dev);f=R@fw;a=R@(-z);f=rotv(a,flex*(1 if (np.cross(a,f)@pal)>0 else -1))@f;R2=rotv(f,roll);return frame(R2@a,f)
    th=tgt(d,side,*cfg['hayt_hand']);tp=tgt(-d,-side,*cfg['paul_hand'])
    Rh=th@handframe(HR,'_r').T;Ti=inv(T);Rp=Ti[:3,:3]@tp@handframe(PR,'_r').T
    b=arm_to(PR,'_r',np.eye(4),np.eye(4),np.eye(4),ap(Ti,wp),Rp,1.,Ti[:3,:3]@np.array(cfg['paul_pole'],float))
    mv=cfg.get('hayt_move')                      # extra slide (mm: index to pinky, along the fingers, palm normal) and turn (degrees) of Hayt's hand
    if mv:
        X=Rh@handframe(HR,'_r');wh=wh+X@np.array(mv[:3],float)/1500;Rh=rotv(X[:,0],mv[3])@rotv(X[:,1],mv[4])@rotv(X[:,2],mv[5])@Rh
    a=arm_to(HR,'_r',U0,F0,H0,wh,Rh,1.,cfg['hayt_pole'])
    return a,b,(wh,wp,Rh,Rp,d,side)
