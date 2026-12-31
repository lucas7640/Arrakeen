# The two green tails of the new uniform as real cloth: sewn in under the belt, pushed by legs, hands and the sheath, with weight and air. Plain numpy, metres.
# Reads work/pose_n.npz (all joints), work/tail_grid.npz, work/uni_new.npz; writes work/tails.npz (points per frame, in his own space). -- [substeps]
import numpy as np,sys,time
from pathlib import Path
H=Path(__file__).resolve().parent;W=H/'work';T0=time.time();F4=np.float32;SUB=int(sys.argv[1]) if len(sys.argv)>1 else 24;IT=5;GAP=.0065;START,KEEP,END=6296,6336,6672
import shoulders;Q=np.load(W/('pose%s.npz'%shoulders.TAG));fr=Q['fr'];nm=list(map(str,Q['names']));B0={n:b for n,b in zip(nm,Q['B0'])};R=Q['root'];RW=R[:,:3,:3]/1.5;TW=R[:,:3,3]-R[-1,:3,3];hd=lambda b:B0[b][:3,3]
def world(b):g=Q['G'][:,nm.index(b)];return (RW@g[:,:3,:3]).astype(F4),(np.einsum('nij,nj->ni',RW,g[:,:3,3])+TW).astype(F4)
WM={b:world(b) for b in nm}
def skin(a,i,b):R_,t=WM[b];a=F4(a);j=min(i+1,len(R_)-1);return R_[i]*(1-a)+R_[j]*a,t[i]*(1-a)+t[j]*a
src=(H/'skirt_sim.py').read_text('utf8');exec(src[src.index('class Table'):src.index('BODY=[')])
A=np.load(W/'uni_new.npz');N=list(map(str,A['names']));part=lambda n:A['v%d'%N.index(n)].astype(float)
TR=part('Hayt | trousers.001');SH=part('Hayt | coat');SH=SH[(np.abs(SH[:,0])<.19)&(SH[:,2]<1.2)];import os;HIP=float(os.environ.get('HIP','.028'));ss_=lambda t:(lambda q:q*q*(3-2*q))(np.clip(t,0,1));BODY=[('pelvis',Table(np.array([0,.0,1.20]),np.array([0,.0,.90]),np.concatenate([TR[TR[:,2]>.905],SH[SH[:,2]>1.09]]),.0,.27,nt=26,nq=64))]
for s_,sg in(('l',1),('r',-1)):
    hp,kn,an=hd('thigh_'+s_),hd('calf_'+s_),hd('foot_'+s_);BODY.append(('thigh_'+s_,Table(hp,kn,TR[(TR[:,0]*sg>-.012)&(TR[:,2]<1.03)&(TR[:,2]>.50)],.0,.47,soft=1)));BODY.append(('calf_'+s_,Table(kn,an,TR[(TR[:,0]*sg>0)&(TR[:,2]<.66)],-.06,.36,soft=1)))
for b_,T_ in BODY:
    if b_.startswith('thigh'):t_=np.linspace(T_.t0,T_.t1,T_.nt);T_.T=np.maximum(T_.T-(HIP*(1-ss_(t_/.17)))[:,None],.03)      # near the hip the seat of the trousers follows only partly
CAP=[]                                                       # round bars: forearm with cuff, palm, fingers, thumb; and the sheath on the belt
for s_ in 'lr':CAP+=[('lowerarm_'+s_,hd('lowerarm_'+s_),hd('hand_'+s_),.056,'arm'),('hand_'+s_,hd('hand_'+s_),hd('middle_01_'+s_),.040,'arm'),('hand_'+s_,hd('hand_'+s_),hd('index_01_'+s_),.032,'arm'),('hand_'+s_,hd('hand_'+s_),hd('pinky_01_'+s_),.030,'arm')]+[(f'{f}_0{j}_{s_}',hd(f'{f}_0{j}_{s_}'),hd(f'{f}_0{j+1}_{s_}'),.0155,'arm') for f in('index','middle','ring','pinky','thumb') for j in(1,2)]+[(f'{f}_03_{s_}',hd(f'{f}_03_{s_}'),hd(f'{f}_03_{s_}')*1.7-hd(f'{f}_02_{s_}')*.7,.0145,'arm') for f in('index','middle','ring','pinky','thumb')]
g9=np.concatenate([part(n) for n in N if n.startswith('09g')]);u_,_,vt=np.linalg.svd(g9-g9.mean(0),full_matrices=False);pr=(g9-g9.mean(0))@vt[0];ends=[g9.mean(0)+vt[0]*x for x in(pr.min(),pr.max())];gi=N.index('Hayt | sash.001');belt=str(A['g%d'%gi][0]);print('belt hangs on',list(map(str,A['g%d'%gi])),'sheath',np.round(ends,3).tolist())
CAP.append((belt,ends[0],ends[1],.016,'sheath'))
import os;OM=2*np.pi*float(os.environ.get('HZ','1.9'));DA=float(os.environ.get('DA','24'));LIGHT=float(os.environ.get('LIGHT','.25'))    # the cut already hangs under its own weight, only part of it is felt
OFF=os.environ.get('OFF','').split(',');CAP=[c for c in CAP if c[4] not in OFF and c[0][-2:] not in OFF];END=int(os.environ.get('END',END));OUT=os.environ.get('OUT','tails%s.npz'%shoulders.TAG)
Z=np.load(W/'tail_grid.npz');P0=np.stack([Z['P-1'],Z['P1']]);nr,nc=P0.shape[1:3];X0=P0.reshape(-1,3).astype(F4);n=len(X0);ss=lambda x,a,b:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1));pin=ss(X0[:,2],1.085,1.118).astype(F4);w=np.where(pin>.999,0,1-pin).astype(F4)
mass=np.ones((2,nr,nc));mass[:,-2:]=1.35;mass[:,:,[0,1,-2,-1]]=1.25;IW=(w.reshape(2,nr,nc)/mass).astype(F4);iw=IW.ravel();C=[]
def add(di,dj,st):
    jA=slice(max(0,-dj),nc-max(0,dj));jB=slice(max(0,dj),nc-max(0,-dj))
    if (di,dj)==(1,0):S=[((slice(None),slice(q,nr-1,2),jA),(slice(None),slice(q+1,nr,2),jB)) for q in(0,1)]
    elif (di,dj)==(0,1):S=[((slice(None),slice(None),slice(q,nc-1,2)),(slice(None),slice(None),slice(q+1,nc,2))) for q in(0,1)]
    else:S=[((slice(None),slice(0,nr-di),jA),(slice(None),slice(di,nr),jB))]
    for a,b in S:C.append((a,b,np.linalg.norm(P0[a]-P0[b],axis=3).astype(F4),F4(st)))
add(1,0,1.);add(0,1,1.);add(1,2,.4);add(1,-2,.4);add(2,0,.3);add(0,3,.35);add(0,8,.12);add(4,0,.15);add(8,0,.06);add(0,20,.02)
tm=np.linalg.norm(np.diff(P0,axis=1),axis=3).mean(2);arc=np.concatenate([np.zeros((2,1)),np.cumsum(tm,1)],1);rp=int(np.nonzero(P0[0,:,0,2]>1.10)[0][-1]);top=np.arange(n).reshape(2,nr,nc)[:,rp:rp+1].repeat(nr,1).ravel();REACH=(np.repeat(np.maximum(arc-arc[:,rp:rp+1],.018).ravel(),nc)*1.012+.004).astype(F4)
LW=[]                                                       # the cut follows hips and thighs a little, as the tailor's version does; sewn edge: the belt
for sd in(-1,1):
    i_=N.index('Field | Side tail %d'%sd);wt=A['w%d'%i_];wn=list(map(str,A['g%d'%i_]));m_=np.zeros((nr*nc,len(wn)));m_[wt[:,0].astype(int),wt[:,1].astype(int)]=wt[:,2];LW.append(dict(zip(wn,m_[Z['G%d'%sd].ravel()].T)))
LW={b:np.concatenate([q[b] for q in LW]).astype(F4) for b in LW[0]};s_=sum(LW.values());LW={b:(q/s_)[:,None] for b,q in LW.items()}
def lay(i,a):
    o=0
    for b,q in LW.items():R_,t=skin(a,i,b);o=o+(X0@R_.T+t)*q
    return o
i0=START-fr[0];x=lay(i0,0.);v=(lay(i0,1.)-x)*24;h=F4(1/24/SUB);grav=np.array([0,0,-9.81],F4);old=lay(i0,0.)[0].copy();out=[];late=0
VE=np.arange(n).reshape(2,nr,nc);EA,EB=VE[0][:,-7:].ravel(),VE[1][:,-7:].ravel()
TK=[(VE[0][r,-1],VE[1][r,-1],np.linalg.norm(P0[0,r,-1]-P0[1,r,-1])+(.003 if r<=TACK-2 else .012)) for r in range(rp+1,TACK+1)] if (TACK:=int(os.environ.get('TACK','9'))) else [];TKa,TKb=np.array([q[0] for q in TK],int),np.array([q[1] for q in TK],int);TKl=np.array([q[2] for q in TK],F4)
SIDE=float(os.environ.get('SIDE','.045'));BEND=float(os.environ.get('BEND','.012'))
def stiff(p,tgt):                                            # lining and hem: the cloth may swing and turn as a whole, but a corner cannot snap over like a hat brim
    e=(p-tgt).reshape(2,nr,nc,3);c=np.zeros_like(e)
    for ax,k in((1,4),(2,6),(2,12)):
        q=np.moveaxis(e,ax,0);o=np.moveaxis(c,ax,0);o[k:-k]+=(q[2*k:]+q[:-2*k])*F4(.5)-q[k:-k];o[-k:]+=2*q[-2*k:-k]-q[-3*k:-2*k]-q[-k:] if 3*k<=len(q) else 0
        if ax==2:o[:k]+=2*q[k:2*k]-q[2*k:3*k]-q[:k]
    return (c.reshape(-1,3)*F4(BEND)*w[:,None]).astype(F4)
def bars(p,x,i,a,a0,last):
    for b,e0,e1,r,k in CAP:
        R_,t=skin(a,i,b);A_=R_@e0.astype(F4)+t;B_=R_@e1.astype(F4)+t;u=B_-A_;L=u@u;d=p-A_;q=np.clip(d@u/L,0,1);c=A_+q[:,None]*u;e=p-c;l=np.sqrt(np.einsum('ij,ij->i',e,e));m=np.nonzero((l<r+GAP*.6)&(w>0))[0]
        if not len(m):continue
        if k=='arm':                                         # a hand always stays outside the tail: the cloth gives way toward the leg, never around the fingers
            s_=b[-2:];Rt,tt=skin(a,i,'thigh'+s_);h0=Rt@hd('thigh'+s_).astype(F4)+tt;h1=Rt@hd('calf'+s_).astype(F4)+tt;U=h1-h0;cm=c[m];nn=h0+np.clip((cm-h0)@U/(U@U),0,1)[:,None]*U-cm;ln_=np.sqrt((nn*nn).sum(1));nn/=np.maximum(ln_,F4(1e-5))[:,None];em=e[m];al=(em*nn).sum(1);pe=em-nn*al[:,None];pl=(pe*pe).sum(1);want=np.sqrt(np.maximum((r+GAP*.6)**2-pl,0));mv=nn*np.clip(want-al,0,.02)[:,None];mv=mv.astype(F4);p[m]+=mv;x[m]+=mv*F4(.7);continue
        dirv=e[m]/np.maximum(l[m],F4(1e-5))[:,None];mv=dirv*(np.minimum(r+GAP*.6-l[m],.012))[:,None];p[m]+=mv;x[m]+=mv*F4(.7)          # the cloth gives way without being thrown
for f in range(START,END+1):
    i=f-fr[0]
    if f>=KEEP:out.append(((x-TW[i])@RW[i]).astype('f'))
    if f==END:break
    for k in range(SUB):
        a=F4((k+1)/SUB);tgt=lay(i,a).astype(F4);vt_=(tgt-lay(i,F4(k/SUB)).astype(F4))/h;v=v+(grav*F4(LIGHT)+(tgt-x)*F4(OM*OM))*h;v=vt_+(v-vt_)*F4(np.exp(-DA*h));p=(x+v*h).astype(F4);p+=(tgt-p)*pin[:,None]          # lined wool: it wants to keep its cut, and air slows it
        p+=stiff(p,tgt);Rb=skin(a,i,belt)[0];sx=(p-tgt)@Rb[:,0];p-=((np.sign(sx)*np.maximum(np.abs(sx)-F4(SIDE),0)*F4(.12)*w)[:,None]*Rb[:,0]).astype(F4)      # sideways the tails swing only so far, the lining holds them
        for it in range(IT):
            g=p.reshape(2,nr,nc,3)
            for A_,B_,l,st in C:
                d=g[A_]-g[B_];ln=np.sqrt(np.einsum('...k,...k->...',d,d));wa,wb=IW[A_],IW[B_];d*=(st*(ln-l)/np.maximum(ln*(wa+wb),F4(1e-9)))[...,None];g[A_]-=d*wa[...,None];g[B_]+=d*wb[...,None]
        d=p-tgt[top];ln=np.sqrt(np.einsum('ij,ij->i',d,d));q=np.where((ln>REACH)&(w>0),REACH/np.maximum(ln,F4(1e-6)),F4(1));p=tgt[top]+d*q[:,None]
        d=p[EA][:,None]-p[EB][None];l=np.sqrt((d*d).sum(2));m=l<.0085                                        # the two panels keep apart at the back
        if m.any():
            r_,c_=np.nonzero(m);dv=d[m]*(F4(.4)*(F4(.0085)-l[m])/np.maximum(l[m],F4(1e-5)))[:,None];np.add.at(p,EA[r_],dv*(w[EA[r_]]>0)[:,None]*.5);np.add.at(p,EB[c_],-dv*(w[EB[c_]]>0)[:,None]*.5)
        if len(TKa):
            for _ in range(3):d=p[TKa]-p[TKb];l=np.sqrt((d*d).sum(1));q=(np.maximum(l-TKl,0)/np.maximum(l,F4(1e-6))*F4(.3))[:,None];p[TKa]-=d*q;p[TKb]+=d*q          # the slit is sewn shut for its upper part
        bars(p,x,i,a,0,0)
        for b,T in BODY:
            R_,t=skin(a,i,b);ql=(p-t)@R_;ok,e,dr=T.push(ql,GAP)
            if len(ok):
                kp=w[ok]>0;ok,e,dr=ok[kp],e[kp],dr[kp];nw=(dr@R_.T).astype(F4);p[ok]+=nw*np.minimum(e,.02)[:,None];R1,t1=skin(k/SUB,i,b);mvb=(ql[ok]@R_.T+t)-(ql[ok]@R1.T+t1);rel=(p[ok]-x[ok])-mvb;tan=rel-nw*(rel*nw).sum(1,keepdims=True);p[ok]-=tan*F4(.05)
        v=(p-x)/h;g=v.reshape(2,nr,nc,3);q_=np.zeros_like(g);q_[:,1:-1]+=g[:,2:]+g[:,:-2]-2*g[:,1:-1];q_[:,:,1:-1]+=g[:,:,2:]+g[:,:,:-2]-2*g[:,:,1:-1];v=v+(q_*F4(.10)).reshape(-1,3);vb=(tgt[0]-old)/h;old=tgt[0].copy();rv=v-vb;sp=np.sqrt(np.einsum('ij,ij->i',rv,rv));v=vb+rv*np.minimum(1,F4(3.6)/np.maximum(sp,F4(1e-6)))[:,None];x=p
    if (f-START)%80==0:print(f,round(time.time()-T0,1),'s',flush=True)
O=np.array(out);SG=float(os.environ.get('SG','1.0'))
if SG>0:                                                     # calm the last small flicks over about two frames, then lay the cloth on the legs again
    kk=np.arange(-4,5);gk=np.exp(-.5*(kk/SG)**2);gk/=gk.sum();idx=np.clip(np.arange(len(O))[:,None]+kk,0,len(O)-1);S=np.zeros_like(O)
    for q,g_ in enumerate(gk):S+=O[idx[:,q]]*F4(g_)
    for m in range(len(S)):
        i=KEEP+m-fr[0];p=(S[m]@RW[i].T+TW[i]).astype(F4);z=p.copy()
        for _ in range(3):
            bars(p,z,i,F4(0),0,0)
            for b,T in BODY:
                R_,t=skin(0.,i,b);ok,e,dr=T.push((p-t)@R_,GAP)
                if len(ok):q=w[ok]>0;ok,e,dr=ok[q],e[q],dr[q];p[ok]+=(dr@R_.T).astype(F4)*np.minimum(e,.02)[:,None]
        S[m]=(p-TW[i])@RW[i]
    O=S.astype('f')
np.savez(W/OUT,P=O,f0=KEEP,nr=nr,nc=nc);g=O.reshape(len(O),2,nr,nc,3)
st=np.linalg.norm(np.diff(g,axis=2),axis=4)/np.linalg.norm(np.diff(P0,axis=1),axis=3)[None];su=np.linalg.norm(np.diff(g,axis=3),axis=4)/np.linalg.norm(np.diff(P0,axis=2),axis=3)[None];sp=np.linalg.norm(np.diff(g[:,:,-1],axis=0),axis=3)*24;j=np.linalg.norm(np.diff(O,3,axis=0),axis=2)*1000
m_=j.max(1);k_=max(0,6380-KEEP);o_=np.argsort(-m_[k_:])[:6]+k_;print('after 6380: jumps mm 99/max',np.percentile(j[k_:],[99,100]).round(1),[(int(KEEP+q),int(m_[q]),tuple(int(z) for z in np.unravel_index(j[q].argmax(),(2,nr,nc)))) for q in o_],'hem max m/s',sp[k_:].max().round(2));print('stretch down',np.percentile(st,[1,50,99]).round(3),'across',np.percentile(su,[1,50,99]).round(3),'| hem speed m/s 50/95/max',np.percentile(sp,[50,95,100]).round(2),'| jumps mm 99/max',np.percentile(j,[99,100]).round(1),'at frame',KEEP+int(j.max(1).argmax()),'| time',round(time.time()-T0,1))
