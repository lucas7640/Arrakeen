# The robe skirt as real cloth: hung from the belt, pushed by the moving legs, with weight and a little air. Plain numpy.
# Reads work/walk.npz, work/skirt_grid.npz and the trousers and boots; writes work/robe.npz (cage positions per frame, in his own space, metres)
import numpy as np,time,sys,os
NA=''
if os.environ.get('NARROW')=='1':import shoulders;NA=shoulders.TAG            # NARROW=1: the narrower Hayt (narrow_rest.py): writes work/robe_raw_<width>.npz
from pathlib import Path
H=Path(__file__).resolve().parent;W=H/'work';T0=time.time();U=1.5
Q=np.load(W/('walk%s.npz'%NA));R=np.load(W/('rest%s.npz'%NA));names=[str(x) for x in R['names']];hd={k:R['B0'][i][:3,3]*U for i,k in enumerate(names)};fr=Q['fr']
g=np.load(W/('skirt_grid%s.npz'%NA));P0=g['mid'][::3,::2].copy();nr,nc=P0.shape[:2]
SUB=int(sys.argv[1]) if len(sys.argv)>1 else 18;IT=2;START,END=(int(sys.argv[2]),int(sys.argv[3])) if len(sys.argv)>3 else (6296,6672);KEEP=6336 if START<6336 else START+30;GAP=.0062
root=Q['root'].copy();RW=root[:,:3,:3]/U;TW=root[:,:3,3]-root[-1,:3,3]
def world(b):
    G=Q['G|'+b];return RW@G[:,:3,:3],np.einsum('nij,nj->ni',RW,G[:,:3,3])+TW
BN=('pelvis','spine_01','thigh_l','calf_l','thigh_r','calf_r');WM={b:world(b) for b in BN}
# ---------------------------------------------------------------- the body under the cloth: how far it reaches out, by height and direction
load=lambda n:np.load(W/(n+'_v.npy')).astype(float)*U
TR=load('trousers'+NA);BO={'l':load('bootL'),'r':load('bootR')}
class Table:
    def __init__(k,a,b,pts,t0,t1,add=0.,nt=30,nq=48,soft=0):
        k.a=a;k.L=np.linalg.norm(b-a);k.ax=(b-a)/k.L;k.u=np.cross(k.ax,[0,1,0]);k.u/=np.linalg.norm(k.u);k.v=np.cross(k.ax,k.u);k.t0,k.t1,k.nt,k.nq=t0,t1,nt,nq
        t,r,q=k.polar(pts);m=(t>t0-.01)&(t<t1+.01);i=np.clip(np.round((t[m]-t0)/(t1-t0)*(nt-1)).astype(int),0,nt-1);j=np.round(q[m]/(2*np.pi)*nq).astype(int)%nq;T=np.zeros((nt,nq));np.maximum.at(T,(i,j),r[m])
        for _ in range(80):
            z=T<=0
            if not z.any():break
            S=np.stack([np.roll(T,1,1),np.roll(T,-1,1),np.vstack([T[:1],T[:-1]]),np.vstack([T[1:],T[-1:]])]);c=(S>0).sum(0);T=np.where(z&(c>0),S.sum(0)/np.maximum(c,1),T)
        if soft:                                              # no sharp ledges (boot tops, trims): the cloth slides over the knee instead of hanging on it
            P_=np.pad(T,((3,3),(0,0)),'edge');T=np.max([P_[3+j:3+j+nt] for j in range(-2,3)],0);P_=np.pad(T,((3,3),(0,0)),'edge');T=sum(P_[3+j:3+j+nt]*w_ for j,w_ in zip(range(-3,4),(.05,.12,.2,.26,.2,.12,.05)));T=np.maximum.reduce([T,np.roll(T,1,1)*.97,np.roll(T,-1,1)*.97])
        k.T=(T*2+np.roll(T,1,1)+np.roll(T,-1,1))/4+add
    def polar(k,p):
        d=p-k.a;t=d@k.ax;x,y=d@k.u,d@k.v;return t,np.sqrt(x*x+y*y),np.arctan2(y,x)%(2*np.pi)
    def push(k,p,margin):
        if not hasattr(k,'f4'):k.f4=1;[setattr(k,q_,np.asarray(getattr(k,q_),F4)) for q_ in('a','ax','u','v','T')]
        """for points inside: how far to move them and which way (rest space of the bone)"""
        d=p-k.a;t=d@k.ax;ok=np.nonzero((t>k.t0)&(t<k.t1))[0];d=d[ok];t=t[ok];x,y=d@k.u,d@k.v;r=np.sqrt(x*x+y*y);near=r<.26;ok,t,x,y,r=ok[near],t[near],x[near],y[near],r[near]
        q=np.arctan2(y,x)%(2*np.pi);a=(t-k.t0)/(k.t1-k.t0)*(k.nt-1);i=np.minimum(a.astype(int),k.nt-2);a=a-i;b=q/(2*np.pi)*k.nq;j=b.astype(int);b=b-j;j%=k.nq;j2=(j+1)%k.nq;Tm=(k.T[i,j]*(1-a)+k.T[i+1,j]*a)*(1-b)+(k.T[i,j2]*(1-a)+k.T[i+1,j2]*a)*b
        e=Tm+margin-r;h=e>0;ok,e,x,y,r=ok[h],e[h],x[h],y[h],np.maximum(r[h],1e-5);return ok,e,(x/r)[:,None]*k.u+(y/r)[:,None]*k.v
BODY=[('pelvis',Table(np.array([0,.0,1.20]),np.array([0,.0,.90]),TR[(TR[:,2]>.905)],.0,.27,nt=26,nq=64))]
for s,sg in(('l',1),('r',-1)):
    hp,kn,an=hd['thigh_'+s],hd['calf_'+s],hd['foot_'+s];th=TR[(TR[:,0]*sg>-.012)&(TR[:,2]<1.03)&(TR[:,2]>.50)];top=TR[(TR[:,0]*sg>.0)&(TR[:,2]>.9)&(TR[:,2]<1.03)]
    BODY.append(('thigh_'+s,Table(hp,kn,np.concatenate([th,BO[s][BO[s][:,2]>.45]]),.0,.50,soft=1)));lo=np.concatenate([BO[s][(BO[s][:,2]>.13)],TR[(TR[:,0]*sg>0)&(TR[:,2]<.66)]]);BODY.append(('calf_'+s,Table(kn,an,lo,-.06,.36,add=.002,soft=1)))
# ---------------------------------------------------------------- the cloth
F4=np.float32;C=[]
def add(di,dj,stiff):
    """springs between point (i,j) and (i+di,j+dj). Stiff ones go in two sets that share no point, soft ones all at once."""
    a,b=di,abs(dj);jA=slice(max(0,-dj),nc-max(0,dj));jB=slice(max(0,dj),nc-max(0,-dj))
    if a==1:sets=[((slice(q,nr-1,2),jA),(slice(q+1,nr,2),jB)) for q in(0,1)]
    elif a==0 and b==1:sets=[((slice(None),slice(q,nc-1,2)),(slice(None),slice(q+1,nc,2))) for q in(0,1)]
    else:sets=[((slice(0,nr-a),jA),(slice(a,nr),jB))]
    for A,B in sets:C.append((A,B,np.linalg.norm(P0[A]-P0[B],axis=2).astype(F4),F4(stiff)))
add(1,0,1.);add(0,1,1.);add(1,1,.35);add(1,-1,.35);add(0,2,.30);add(2,0,.30);add(0,5,.07);add(4,0,.22);add(8,0,.12);add(0,10,.02)
X0=P0.reshape(-1,3);n=len(X0);z=X0[:,2];ss=lambda x,a,b:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
pin=ss(z,1.075,1.125);hold=1-(1-pin)**1.;w=1-pin;w[pin>.999]=0
edge=np.ones((nr,nc));edge[:, [0,1,-2,-1]]=1.25;edge[-2:]=1.35;m=edge.ravel();iw=w/m                                                        # gold hem: a little heavier
IWG=iw.reshape(nr,nc).astype(F4);w=w.astype(F4);hold=hold.astype(F4);rp=int(np.nonzero(z.reshape(nr,nc).mean(1)>1.10)[0][-1]);TOPI=np.tile(rp*nc+np.arange(nc),nr);arc=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P0,axis=0),axis=2).mean(1))];REACH=np.repeat(np.maximum(arc-arc[rp],.02)*1.012+.004,nc).astype(F4)
# cloth does not pass through itself: points of nearby pleats keep a small distance
SELF=[];SP=np.linalg.norm(np.diff(P0,axis=1),axis=2);SP=np.maximum(np.c_[SP[:,:1],SP],np.c_[SP,SP[:,-1:]])*1.03+.0005
for k_ in range(2,17):
    for dr in((0,) if k_<3 else(-1,0,1)):
        A=(slice(max(0,-dr),nr-max(0,dr)),slice(0,nc-k_));B=(slice(max(0,dr),nr-max(0,-dr)),slice(k_,nc));SELF.append((A,B,np.minimum(np.maximum(.0085,np.maximum(SP[A],SP[B])),np.linalg.norm(P0[A]-P0[B],axis=2)*(.75 if k_<3 else .97)).astype(F4)))
def apart(pg):
    for A,B,l in SELF:
        pa,pb=pg[A],pg[B];d=pa-pb;q=np.einsum('ijk,ijk->ij',d,d);m=q<l*l
        if not m.any():continue
        r_,c_i=np.nonzero(m);ln=np.sqrt(q[m]);wa,wb=IWG[A][m],IWG[B][m];d=d[m]*(F4(.8)*(l[m]-ln)/np.maximum(ln*(wa+wb),F4(1e-6)))[:,None];pa[r_,c_i]+=d*wa[:,None];pb[r_,c_i]-=d*wb[:,None]
import selfcross,os
AP_=int(os.environ.get('AP','1'));UN=int(os.environ.get('UN','3'));MONO=int(os.environ.get('MONO','0'));DM=float(os.environ.get('DM','.0018'));OV=float(os.environ.get('OV','.6'))
# going round the robe, every strip lies beside its neighbour. A pleat may hang over only as far as the pleats of the design do, so it can not fold through itself
def step(g):
    c=g[:,:,:2]-g[:,:,:2].mean(1,keepdims=True);r=np.sqrt((c*c).sum(2));u=c/np.maximum(r,F4(1e-6))[:,:,None];um=u[:,1:]+u[:,:-1];um/=np.maximum(np.sqrt((um*um).sum(2)),F4(1e-6))[:,:,None];tn=np.stack([-um[:,:,1],um[:,:,0]],2);return ((g[:,1:,:2]-g[:,:-1,:2])*tn).sum(2),tn
s0_,_=step(P0.astype(F4));SG=F4(np.sign(np.median(s0_)));s0_=s0_*SG;LIM=np.where(s0_>0,np.minimum(DM,s0_*.8),s0_*OV).astype(F4);LIM[:,:5]=-1;LIM[:,-5:]=-1
def beside(g,x):
    for q_ in(0,1):
        s_,tn=step(g);e=np.maximum(LIM-s_*SG,0)[:,q_::2];wa,wb=IWG[:,:-1][:,q_::2],IWG[:,1:][:,q_::2];e=e*F4(.6)*SG/np.maximum(wa+wb,F4(1e-6));d=tn[:,q_::2]*e[:,:,None];A=(slice(None),slice(q_,nc-1,2),slice(0,2));B=(slice(None),slice(q_+1,nc,2),slice(0,2));xg=x.reshape(nr,nc,3);da=d*wa[:,:,None];db=d*wb[:,:,None];g[A]-=da;xg[A]-=da*F4(.8);g[B]+=db;xg[B]+=db*F4(.8)
def uncross(p,x):
    """where a pleat has folded through itself after all, it is let out a little until it lies free again"""
    c=selfcross.crosses(p.reshape(1,nr,nc,3),16)
    if not len(c):return 0
    M=np.zeros((nr,nc),F4)
    for r,a,k_ in c[:,1:].tolist():M[max(0,r-3):r+4,max(1,a-2):min(nc-1,a+k_+4)]=1
    M[:,[0,-1]]=0;M*=(IWG>0)
    g=p.reshape(nr,nc,3)
    for _ in range(UN):
        d=np.zeros_like(g);d[:,1:-1]=(g[:,2:]+g[:,:-2])*F4(.5)-g[:,1:-1];d*=F4(.45)*M[:,:,None];g+=d;x.reshape(nr,nc,3)[...]+=d*F4(.9)
    return len(c)
nO,nI=34,34;rows=np.arange(6,nr,1);OUT=(rows[:,None]*nc+np.arange(0,nO)[None]).ravel();INN=(rows[:,None]*nc+np.arange(nc-nI,nc)[None]).ravel()   # the two layers that lie over each other in front
X4=X0.astype(F4);FRI=F4(.05);c_=X0-np.array([0,-.01,0]);AZ=(c_[:,:2]/np.linalg.norm(c_[:,:2],axis=1,keepdims=True)).astype(F4);IN=F4(.022);RWf=RW.astype(F4)
def between(p,i,a):
    """a robe lies round both legs together; it is not sucked in between them"""
    J=[]
    for s in 'lr':
        A,ta=skin(a,i,'thigh_'+s,0);B,tb=skin(a,i,'calf_'+s,0);J.append((A@hd['thigh_'+s].astype(F4)+ta,A@hd['calf_'+s].astype(F4)+ta,B@hd['foot_'+s].astype(F4)+tb))
    zz=p[:,2];ax=[]
    for hp,kn,an in J:
        t1=np.clip((hp[2]-zz)/(hp[2]-kn[2]),0,1)[:,None];t2=np.clip((kn[2]-zz)/(kn[2]-an[2]),0,1)[:,None];ax.append(hp[:2]+(kn-hp)[:2]*t1+(an-kn)[:2]*t2)
    d=ax[1]-ax[0];l2=np.maximum((d*d).sum(1),1e-6);e=p[:,:2]-ax[0];sp=(e*d).sum(1)/l2;n2=np.stack([-d[:,1],d[:,0]],1)/np.sqrt(l2)[:,None];dist=(e*n2).sum(1);az=AZ@RWf[i][:2,:2].T;sg=(az*n2).sum(1);rho=np.clip(.074+.10*(zz-J[0][1][2]),.055,.100)-IN;ok=(sp>.05)&(sp<.95)&(np.abs(sg)>.25)&(w>0)&(dist*np.sign(sg)<rho)&(dist*np.sign(sg)>-.09);k_=np.nonzero(ok)[0]
    if len(k_):mv=n2[k_]*(np.sign(sg[k_])*np.minimum((rho[k_]-dist[k_]*np.sign(sg[k_]))*F4(.12),F4(.0025)))[:,None];p[k_,:2]+=mv;x[k_,:2]+=mv*F4(.85)
def skin(f,i,b,X):
    f=F4(f)
    R_,t=WM[b];R_=R_[i]*(1-f)+R_[i+1]*f;t=t[i]*(1-f)+t[i+1]*f;return R_,t
def lay(i,f):
    a,ta=skin(f,i,'pelvis',0);b,tb=skin(f,i,'spine_01',0);return (X4@(a.T*F4(.5)+b.T*F4(.5))+(ta+tb)*F4(.5)).astype(F4)
g0=P0.reshape(-1,3);TA=np.array([r*nc+c for r in range(nr) for c in(0,2,4,7,10) if .69<P0[r,0,2]<1.08]);TB=INN[((g0[TA][:,None]-g0[INN][None])**2).sum(2).argmin(1)];TL=(np.linalg.norm(g0[TA]-g0[TB],axis=1)+.004+.05*np.clip((.80-g0[TA][:,2])/.11,0,1)).astype(F4)      # the front is tacked down to mid thigh
i0=START-fr[0];x=lay(i0,0.);WM={b:(r.astype(F4),t.astype(F4)) for b,(r,t) in WM.items()};v=((lay(i0,1.)-x)*24).astype(F4);x=x.astype(F4);x.reshape(nr,nc,3)[46:]=x.reshape(nr,nc,3)[45][None]+(x.reshape(nr,nc,3)[46:].mean(1)-x.reshape(nr,nc,3)[45].mean(0))[:,None];h=F4(1/24/SUB);out=[];grav=np.array([0,0,-9.81],F4);pairs=None;old0=lay(i0,0.)[0].copy()
for f in range(START,END+1):
    i=f-fr[0]
    if f>=KEEP:
        q=np.einsum('ji,nj->ni',RW[i],x-TW[i]);out.append(q.astype('f'))
    if f==END:break
    if START!=6296 and f<START+30 and f%4==0:import selfcross;print(f,'crossings',len(selfcross.crosses(np.einsum('ji,nj->ni',RW[i],x-TW[i]).reshape(1,nr,nc,3))))
    for k in range(SUB):
        a=F4((k+1)/SUB);v=v+grav*h;v*=F4(np.exp(-.75*h));p=x+v*h;tgt=lay(i,a);p=p+(tgt-p)*hold[:,None]
        for _ in range(IT):
            pg=p.reshape(nr,nc,3)
            for A,B,l,st in C:
                pa,pb=pg[A],pg[B];d=pa-pb;ln=np.sqrt(np.einsum('ijk,ijk->ij',d,d));wa,wb=IWG[A],IWG[B];d*=(st*(ln-l)/np.maximum(ln*(wa+wb),F4(1e-9)))[:,:,None];d1=d*wa[:,:,None];d*=wb[:,:,None];pa-=d1;pb+=d
        d=p-tgt[TOPI];ln=np.sqrt(np.einsum('ij,ij->i',d,d));q=np.where((ln>REACH)&(w>0),REACH/np.maximum(ln,F4(1e-6)),F4(1));p=tgt[TOPI]+d*q[:,None]                      # cloth does not stretch: never further from the belt than it is long
        # layers in front keep their order
        if k%4==0:
            po,pi=p[OUT],p[INN];D2=((po[:,None,::1]-pi[None])**2).sum(2) if False else (po**2).sum(1)[:,None]+(pi**2).sum(1)[None]-2*po@pi.T;j=D2.argmin(1);near=D2[np.arange(len(j)),j]<.030**2;g_=p.reshape(nr,nc,3)
            tu=np.zeros_like(g_);tv=np.zeros_like(g_);tu[:,1:-1]=g_[:,2:]-g_[:,:-2];tu[:,0]=g_[:,1]-g_[:,0];tu[:,-1]=g_[:,-1]-g_[:,-2];tv[1:-1]=g_[2:]-g_[:-2];tv[0]=g_[1]-g_[0];tv[-1]=g_[-1]-g_[-2];nn=np.cross(tu,tv).reshape(-1,3);nn/=np.maximum(np.linalg.norm(nn,axis=1,keepdims=True),1e-9);nn*=NS if 'NS' in globals() else 1
            if pairs is None:
                c0=x.mean(0);NS=1. if ((nn*(p-c0))[:,:2].sum(1)).mean()>0 else -1.;nn*=NS
            pairs=(OUT[near],INN[j[near]],nn[INN[j[near]]])
        A,B,nm=pairs;s=((p[A]-p[B])*nm).sum(1);e=np.clip(.0052-s,0,.02)*(w[A]>0);p[A]+=nm*(e*.5)[:,None];np.subtract.at(p,B,nm*(e*.25*(w[B]>0))[:,None])
        d=p[TA]-p[TB];ln=np.sqrt(np.einsum('ij,ij->i',d,d));q=(np.maximum(ln-TL,0)/np.maximum(ln,F4(1e-6))*F4(.25))[:,None];p[TA]-=d*q;np.subtract.at(p,TB,-d*q)
        between(p,i,a)
        if AP_:apart(p.reshape(nr,nc,3))
        # legs and hips
        for b,T in BODY:
            R_,t=skin(a,i,b,0);ql=(p-t)@R_;ok,e,dr=T.push(ql,GAP)
            if len(ok):
                keep=w[ok]>0;ok,e,dr=ok[keep],e[keep],dr[keep];p[ok]+=(dr*np.minimum(e,.02)[:,None])@R_.T
                R1,t1=skin((k)/SUB,i,b,0);body=(ql[ok]@R_.T+t)-(ql[ok]@R1.T+t1);rel=(p[ok]-x[ok])-body;nw=dr@R_.T;tan=rel-nw*(rel*nw).sum(1,keepdims=True);p[ok]-=tan*FRI                       # cloth drags on the leg
        for _ in range(MONO):beside(p.reshape(nr,nc,3),x)
        if AP_:apart(p.reshape(nr,nc,3))
        if UN:uncross(p,x)
        v=(p-x)/h;vg=v.reshape(nr,nc,3);q_=np.zeros_like(vg);q_[1:-1]+=vg[2:]+vg[:-2]-2*vg[1:-1];q_[:,1:-1]+=vg[:,2:]+vg[:,:-2]-2*vg[:,1:-1];v=v+(q_*F4(.10)).reshape(-1,3);vb=(tgt[0]-old0)/h;old0=tgt[0].copy();rv=v-vb;sp=np.sqrt(np.einsum('ij,ij->i',rv,rv));v=vb+rv*np.minimum(1,F4(3.6)/np.maximum(sp,F4(1e-6)))[:,None];x=p
    if (f-START)%60==0:print(f,round(time.time()-T0,1),'s',flush=True)
O=np.array(out);np.savez(W/(('robe_raw%s.npz'%NA if NA else 'robe.npz') if START==6296 else os.environ.get('OUT','robe_test.npz')),P=O,f0=KEEP,nr=nr,nc=nc)
G=O.reshape(len(O),nr,nc,3);st=np.linalg.norm(np.diff(G[:,:,:],axis=1),axis=3)/np.linalg.norm(np.diff(P0,axis=0),axis=2)[None];su=np.linalg.norm(np.diff(G,axis=2),axis=3)/np.linalg.norm(np.diff(P0,axis=1),axis=2)[None]
print('stretch along',np.percentile(st,[1,50,99]).round(3),'across',np.percentile(su,[1,50,99]).round(3));sp=np.linalg.norm(np.diff(G[:,-1],axis=0),axis=2)*24;print('hem speed in his space m/s 50/95/max',np.percentile(sp,[50,95,100]).round(2),'time',round(time.time()-T0,1))
