# Hayt's new walk, worked out from how people walk: footprints first, then the feet roll over them, then the body rides on the legs.
# Plain numpy, no Blender. Reads work/rest.npz, work/gait0.npz (old walk) and the soles; writes work/walk.npz.
# All sizes in metres. Figure space: x to his left, y to his back, z up. World = deck space of the palace landing decks.
import numpy as np,json,sys,os
from pathlib import Path
H=Path(__file__).resolve().parent;W=H/'work';U=1.5;tau=2*np.pi;rad=np.radians
Q=np.load(os.environ.get('REST') or W/'rest.npz');names=[str(x) for x in Q['names']];par={n:(str(p) or None) for n,p in zip(names,Q['par'])};B0={n:m for n,m in zip(names,Q['B0'])}
head=lambda n:B0[n][:3,3]*U
OLD=np.load(W/'gait0.npz');STONE=23.3635
F0,F1=6150,6672;fr=np.arange(F0,F1+1);n=len(fr)
# ---------------------------------------------------------------- small maths, all over frames
def rot(ax,deg):
    """rotation matrices about a fixed or moving axis; deg may be an array"""
    a=rad(np.atleast_1d(np.asarray(deg,float)));v=np.broadcast_to(np.asarray(ax,float),(len(a),3));v=v/np.linalg.norm(v,axis=1,keepdims=True)
    K=np.zeros((len(a),3,3));K[:,0,1],K[:,0,2],K[:,1,0],K[:,1,2],K[:,2,0],K[:,2,1]=-v[:,2],v[:,1],v[:,2],-v[:,0],-v[:,1],v[:,0]
    return np.eye(3)+np.sin(a)[:,None,None]*K+(1-np.cos(a))[:,None,None]*(K@K)
def ease(x,a,b):
    t=np.clip((np.asarray(x,float)-a)/(b-a),0,1);return t*t*(3-2*t)
def ease5(x,a,b):
    t=np.clip((np.asarray(x,float)-a)/(b-a),0,1);return t*t*t*(t*(6*t-15)+10)
def hermite(x,X,Y,M):
    X,Y,M=map(lambda q:np.asarray(q,float),(X,Y,M));x=np.clip(x,X[0],X[-1]);i=np.clip(np.searchsorted(X,x,'right')-1,0,len(X)-2);h=X[i+1]-X[i];t=(x-X[i])/h
    return (2*t**3-3*t*t+1)*Y[i]+(t**3-2*t*t+t)*h*M[i]+(-2*t**3+3*t*t)*Y[i+1]+(t**3-t*t)*h*M[i+1]
def slopes(X,Y):
    X,Y=np.asarray(X,float),np.asarray(Y,float);d=np.diff(Y)/np.diff(X);h=np.diff(X);m=np.zeros(len(X));m[0],m[-1]=d[0],d[-1]
    for i in range(1,len(X)-1):
        if d[i-1]*d[i]>0:w1,w2=2*h[i]+h[i-1],h[i]+2*h[i-1];m[i]=(w1+w2)/(w1/d[i-1]+w2/d[i])
    return m
def T4(R,p0,p1):
    """movement that turns by R and brings rest point p0 to p1 (arrays over frames)"""
    M=np.zeros((len(R),4,4));M[:,3,3]=1;M[:,:3,:3]=R;M[:,:3,3]=p1-np.einsum('nij,...j->ni',R,p0);return M
ap=lambda M,p:np.einsum('nij,...j->ni',M[:,:3,:3],p)+M[:,:3,3]
unit=lambda v:v/np.maximum(np.linalg.norm(v,axis=-1,keepdims=True),1e-12)
# ---------------------------------------------------------------- the way he goes
END=OLD['R'][-1];pend=END[:3,3].copy();yaw_end=np.degrees(np.arctan2(END[1,0],END[0,0]))          # where he stands for the clasp: unchanged
pend[:2]+=float(os.environ.get('SHIFT') or 0)*np.array([np.cos(np.radians(yaw_end)),np.sin(np.radians(yaw_end))])   # with narrower shoulders he stops a little further to his right, so the clasp stays as it is
GZ=STONE+.0015-pend[2]                                                                               # the stone in his own space
i0=int(np.where(OLD['fr']==F0)[0][0]);start=OLD['R'][i0,:2,3];V=1.45;fps=24.
line=pend[:2]-start;DIST=np.linalg.norm(line);dirw=line/DIST;yaw_path=np.degrees(np.arctan2(dirw[1],dirw[0]))+90
A1,A2=6537.,6581.                                                                                     # he slows down between these
sub=20;tt=np.arange(F0*sub,F1*sub+1)/sub
def speed(v0):return v0+(V-v0)*ease(tt,6300,6346)-V*ease(tt,A1,A2)
lo,hi=1.,4.
for _ in range(60):
    v0=(lo+hi)/2;d=np.trapezoid(speed(v0),tt)/fps
    if d<DIST:lo=v0
    else:hi=v0
vv=speed(v0);ss=np.concatenate([[0],np.cumsum((vv[1:]+vv[:-1])/2)])/sub/fps-DIST
S=lambda t:np.interp(t,tt,ss)
print('unseen speed before 6300',round(v0,2),'m/s; seen speed',V,'; way left at 6361',round(-float(S(6361)),2),'m, old',round(float(np.linalg.norm(OLD['R'][6361-6040,:2,3]-pend[:2])),2))
# ---------------------------------------------------------------- footprints, planned backwards from where he ends up
SIDE={'l':1,'r':-1};AN={k:head('foot_'+k) for k in SIDE};BA={k:head('ball_'+k) for k in SIDE}
steplen=lambda v:.80*(max(v,.3)/1.45)**.55
P=[('l',-AN['l'][1]),('r',-AN['r'][1])];P.append(('l',P[-1][1]-.60));P.append(('r',P[-1][1]-.74))
while P[-1][1]>-DIST-1.5:
    k='r' if P[-1][0]=='l' else 'l';v=float(np.interp(P[-1][1],ss,vv));P.append((k,P[-1][1]-steplen(v)))
P=P[::-1];ps=np.array([p[1] for p in P]);sd=[p[0] for p in P];m=len(P);stp=np.r_[steplen(v0),np.diff(ps)]
aim_s=ps-.462*stp;t_of=lambda s:np.interp(s,ss+np.arange(len(ss))*1e-12,tt)
HS=np.where(aim_s<ss[0],F0+(aim_s-ss[0])/v0*fps,t_of(aim_s));HS[-1]=max(HS[-1],HS[-2]+16.5)
ST=np.r_[np.diff(HS),26.];k_last=m-1
print('last heel strikes',[(k,round(float(t),1),round(float(p),2)) for k,t,p in zip(sd[-7:],HS[-7:],ps[-7:])],'frames per step',round(float(ST[-8]),2),'steps a minute',round(60*24/ST[-8]))
WID=lambda i:.078+(abs(AN[sd[i]][0])-.078)*(1. if i>=m-2 else .35 if i==m-3 else 0.)                  # how far from the middle line the ankle lands
TOE={'l':-8.,'r':4.}                                                                                    # turns the feet in from the wide standing pose
YAW=lambda i:TOE[sd[i]]*(0. if i>=m-2 else .6 if i==m-3 else 1.)
# sole geometry
SO={};OUT={}
for k,f in(('l','soleL'),('r','soleR')):
    v=np.load(W/(f+'_v.npy'))*U;d=unit(np.r_[(BA[k]-AN[k])[:2],0.]);lat=np.cross(d,[0,0,1.]);lat=lat if lat[0]>0 else -lat                    # lat: to his left
    y=(v-AN[k])@d;low=v[v[:,2]<.016];yl=(low-AN[k])@d;tip=low[yl>yl.max()-.012].mean(0);heel=low[yl<yl.min()+.012].mean(0);tip[2]=heel[2]=0
    yb=(BA[k]-AN[k])@d;wb=ease(y,yb-.022,yb+.026);SO[k]=dict(v=v[::3],w=wb[::3],d=d,lat=lat,tip=tip,heel=heel,yb=yb)
    print('foot',k,'toe out in rest',round(float(np.degrees(np.arctan2(d[0]*SIDE[k],-d[1]))),1),'heel',round(float((heel-AN[k])@d),3),'ball',round(float(yb),3),'tip',round(float((tip-AN[k])@d),3))
def shape(k,th,be):
    """foot turned by th (toes up +) about the ankle, toes bent up by be: rotation, and all sole points relative to the ankle"""
    s=SO[k];R=rot(s['lat'],-np.asarray(th,float)) ;Rt=rot(s['lat'],-np.asarray(be,float));v=s['v'];b=BA[k];t=np.einsum('nij,vj->nvi',Rt,v-b)+b;q=v[None]*(1-s['w'])[None,:,None]+t*s['w'][None,:,None]
    pts=np.einsum('nij,nvj->nvi',R,q-AN[k]);tp=np.einsum('nij,nj->ni',R,np.einsum('nij,j->ni',Rt,s['tip']-b)+b-AN[k]);hl=np.einsum('nij,j->ni',R,s['heel']-AN[k]);return R,Rt,pts[:,:,2].min(1),tp,hl
TH0=17.;THT=50.;BMAX=30.
def scale(i):return np.clip(stp[i]/.80,.15,1.25)
def events(i):
    """heel strike, foot flat, heel off, toe off of footprint i (the last two never lift)"""
    a=HS[i];b=a+.17*min(ST[i],15)
    if i>=m-2:return a,b,1e9,1e9
    return a,b,HS[i+1]-.34*ST[i],HS[i+1]+.24*min(ST[i+1],15.)
def plant(i,t):
    """ankle position (forward, to his left, up) and foot angles while footprint i is on the ground"""
    k=sd[i];a,b,c,d=events(i);t=np.atleast_1d(np.asarray(t,float));x=np.clip((t-a)/(b-a),0,1);th=TH0*scale(i)**1.3*(1-x)**1.7
    if c<1e8:
        z=np.clip((t-c)/(d-c),0,1.2);lift=THT*np.clip(stp[i+1]/.80,.45,1.1)**.7*z**2.1;th=th-lift
    be=np.clip(-th,0,None);be=np.where(be<BMAX*.6,be,BMAX*.6+(BMAX*.4)*np.tanh((be-BMAX*.6)/(BMAX*.4)))
    R,Rt,lowz,tp,hl=shape(k,th,be);sp=SO[k];anchor=np.where((th>0)[:,None],hl-(sp['heel']-AN[k]),tp-(sp['tip']-AN[k]))         # the touching point does not move
    ya=rot([0,0,1],YAW(i))[0];off=(ya@anchor.T).T;fwd=ps[i]+off[:,1];side=SIDE[k]*WID(i)-off[:,0];return np.stack([fwd,side,GZ-lowz],1),th,be
def foot(k,t):
    """the whole path of one foot over the frames t: ankle in path space, foot angle, toe bend, turn"""
    idx=[i for i in range(m) if sd[i]==k];n=len(t);A=np.zeros((n,3));th=np.zeros(n);be=np.zeros(n);yw=np.zeros(n);on=np.zeros(n,bool);h=.02
    for j,i in enumerate(idx):
        a,b,c,d=events(i);q=(t>=a)&(t<=d)
        if q.any():A[q],th[q],be[q]=plant(i,t[q]);yw[q]=YAW(i);on|=q
        if j+1<len(idx):
            i2=idx[j+1];e=HS[i2];q=(t>d)&(t<e)
            if not q.any():continue
            D=e-d;p0,t0,b0=plant(i,d);pm,tm,_=plant(i,d-h);v0_=(p0-pm)[0]/h;w0=(t0-tm)[0]/h;p1,t1,_=plant(i2,e);x=(t[q]-d)/D;L_=ps[i2]-ps[i]
            g=np.clip(L_/1.6,.2,1.2);fw=hermite(x,[0,1],[p0[0,0],p1[0,0]],[v0_[0]*D*1.15,.16*L_]);sw=.010*np.sin(np.pi*x)*SIDE[k]
            sdw=p0[0,1]+(p1[0,1]-p0[0,1])*ease(x,.05,.95)+sw
            X=[0,.10,.34,.60,.84,1];Y=[t0[0],t0[0]-6*g,-30*g,-3*g,t1[0]+1.,t1[0]];M=slopes(X,Y);M[0]=w0*D*.8;M[-1]=-6*g;an=hermite(x,X,Y,M);bb=b0[0]*(1-ease(x,0,.34))
            clear=hermite(x,[0,.18,.5,.78,1],[0,.034*g+.004,.024*g+.004,.024*g,0],[.18*g,.02,0,-.02,-.16*g]);_,_,lowz,_,_=shape(k,an,bb)
            A[q]=np.stack([fw,sdw,GZ-lowz+np.maximum(clear,0)],1);th[q],be[q]=an,bb;yw[q]=YAW(i)+(YAW(i2)-YAW(i))*ease(x,.1,.9)
    return dict(A=A,th=th,be=be,yaw=yw,on=on)
# ---------------------------------------------------------------- the body
def build(t):
    n=len(t);one=np.ones(n);s=S(t);k0=next(i for i in range(m) if sd[i]=='l');X=HS;Y=np.arange(m)-k0;ph=hermite(np.clip(t,X[0],X[-1]),X,Y,slopes(X,Y));late=np.clip(t-X[-1],0,None);ph=ph+1.*(1-np.exp(-late/14.))*.55
    act=1-ease(t,6550,6590);g=np.clip(np.interp(t,X,stp)/.80,.3,1.25)*act;c1=lambda q:np.cos(np.pi*(ph-q));s1=lambda q:np.sin(np.pi*(ph-q));c2=lambda q:np.cos(tau*(ph-q))
    F={k:foot(k,t) for k in 'lr'}
    # pelvis
    settle=ease(t,6560,6590);dip=.020*np.exp(-((t-(HS[-2]+4.5))/4.2)**2)+.011*np.exp(-((t-(HS[-1]+4.5))/5.)**2)                       # the brake steps are taken up by the knees
    pz=GZ-g*(.0265+.0205*c2(.13))-dip-.007*settle;px=.021*g*s1(.10)+.012*settle*(1-np.exp(-np.clip(t-6588,0,None)/20))*0;pf=.006*g*np.sin(tau*(ph-.15))
    pyaw=-5.*g*c1(-.05);plist=-3.6*g*s1(-.12);ppit=2.5*g+.9*g*c2(.2)
    yawr=yaw_path+(yaw_end-yaw_path)*ease(t,6520,6572)
    pos=pend[:2]+dirw*s[:,None];lat=np.array([-dirw[1],dirw[0]])*-1;left=np.array([dirw[1]*-1,dirw[0]])                              # his left, seen from above
    RW=rot([0,0,1],yawr);root=np.zeros((n,4,4));root[:,3,3]=1;root[:,:3,:3]=RW*U;root[:,:2,3]=pos;root[:,2,3]=pend[2]
    def tofig(p):
        """path space (forward, left, up in his space) to figure space"""
        w=np.c_[pend[:2]+dirw*p[:,:1]+left*p[:,1:2],np.zeros(len(p))]-np.c_[pos,np.zeros(n)];q=np.einsum('nji,nj->ni',RW,w);q[:,2]=p[:,2];return q
    hp=head('pelvis');Rp=rot([0,0,1],pyaw)@rot([0,1,0],plist)@rot([1,0,0],ppit);ctr=np.stack([px,-pf,pz],1)
    An={k:tofig(F[k]['A']) for k in F};LM=.9552;need=np.zeros(n)
    def pel(dz):return T4(Rp,hp,hp+ctr+np.c_[np.zeros((n,2)),dz])
    for _ in range(4):                                                                                 # never pull a leg straighter than it can be
        Gp=pel(-need);ex=np.zeros(n)
        for k in F:
            hj=ap(Gp,head('thigh_'+k));d=An[k]-hj;hz=np.hypot(d[:,0],d[:,1]);room=np.sqrt(np.maximum(LM**2-hz**2,1e-6));ex=np.maximum(ex,-d[:,2]-room)
        need=need+np.maximum(ex,0)
    if n>30:
        K=np.exp(-.5*(np.arange(-9,10)/2.6)**2);K/=K.sum();mx=np.max([np.pad(need,2,'edge')[2+j:2+j+n] for j in range(-2,3)],0);need=np.convolve(np.pad(mx,9,'edge'),K,'valid')
    G={'pelvis':pel(-need)};G['Root']=np.tile(np.eye(4),(n,1,1))
    rep={'drop':need,'ph':ph,'g':g}
    # legs
    for k in F:
        f=F[k];hj=ap(G['pelvis'],head('thigh_'+k));a=An[k];L1=np.linalg.norm(head('calf_'+k)-head('thigh_'+k));L2=np.linalg.norm(head('foot_'+k)-head('calf_'+k));d=a-hj;l=np.minimum(np.linalg.norm(d,axis=1),(L1+L2)*.9995);u=unit(d)
        yw=(f['yaw']+yaw_path-yawr);pole=np.einsum('nij,j->ni',rot([0,0,1],yw*.55+pyaw*.3),unit(np.array([SIDE[k]*.09,-1,0.])))
        x=(L1*L1-L2*L2+l*l)/(2*l);h=np.sqrt(np.maximum(L1*L1-x*x,0));v=unit(pole-u*(pole*u).sum(1,keepdims=True));kn=hj+u*x[:,None]+v*h[:,None];rep['knee_'+k]=180-np.degrees(np.arccos(np.clip((L1**2+L2**2-l**2)/(2*L1*L2),-1,1)))
        nrm=unit(np.cross(u,v));fr0=unit(np.array([SIDE[k]*.09,-1,0.]))
        def seg(p0,p1,q0,q1,b):
            z0=unit(p1-p0);x0=unit(np.cross(z0,fr0));F0_=np.stack([x0,np.cross(z0,x0),z0],1);z1=unit(q1-q0);x1=unit(nrm-z1*(nrm*z1).sum(1,keepdims=True));F1_=np.stack([x1,np.cross(z1,x1),z1],2);return T4(F1_@F0_.T,p0,q0)
        G['thigh_'+k]=seg(head('thigh_'+k),head('calf_'+k),hj,kn,k);G['calf_'+k]=seg(head('calf_'+k),head('foot_'+k),kn,a,k)
        Rf=rot([0,0,1],yw)@rot(SO[k]['lat'],-f['th']);G['foot_'+k]=T4(Rf,AN[k],a);G['ball_'+k]=T4(Rf@rot(SO[k]['lat'],-f['be']),BA[k],ap(G['foot_'+k],BA[k]));rep['ank_'+k]=a;rep['on_'+k]=f['on'];rep['th_'+k]=f['th'];rep['thigh_'+k]=np.degrees(np.arctan2(-(kn-hj)[:,1],-(kn-hj)[:,2]))
    # trunk: the chest turns against the hips, leans a little into the walk, rocks back when he brakes and then into the clasp
    brake=np.exp(-((t-6559)/7.)**2);into=ease5(t,6562,6590);br=np.sin(tau*(t-6600)/24/3.9)*ease(t,6585,6610)
    tyaw=5.2*g*c1(.02);tlist=.9*g*s1(.05);tpit=3.0*act*np.clip(g,.0,1.1)+.9*g*c2(.24)-3.0*brake+2.6*into+.35*br
    last=G['pelvis'];Ra=Rp
    for b,w in(('spine_01',.30),('spine_02',.65),('spine_03',1.)):
        R=rot([0,0,1],pyaw*(1-w)+tyaw*w)@rot([0,1,0],plist*(1-w)+tlist*w)@rot([1,0,0],ppit*(1-w)+tpit*w);G[b]=T4(R,head(b),ap(last,head(b)));last=G[b];Ra=R
    # arms hang from the shoulders and swing late, the forearm later than the upper arm, the hand last
    rch=-(6.5*ease(t,6562,6586)-2.*ease(t,6588,6612))                                                      # the right shoulder goes forward with the reach
    for k in SIDE:
        q=SIDE[k];e=-q;sw=e*c1(.07);g_=g if k=='l' else g
        cl=G['spine_03']@T4(rot([0,0,1],q*1.8*g*sw*-1-(0. if k=='l' else 1.)*rch)@rot([0,1,0],q*(.8*g*c2(.2))),head('clavicle_'+k),np.tile(head('clavicle_'+k),(n,1)));G['clavicle_'+k]=cl
        al=1.+17.5*g*sw;ab=-3.0*q;R=rot([1,0,0],-al)@rot([0,1,0],ab*one)@rot([0,0,1],q*3.*g*sw);G['upperarm_'+k]=cl@T4(R,head('upperarm_'+k),np.tile(head('upperarm_'+k),(n,1)))
        el=5.*g+12.*g*e*c1(.17);G['lowerarm_'+k]=G['upperarm_'+k]@T4(rot([1,0,0],-el),head('lowerarm_'+k),np.tile(head('lowerarm_'+k),(n,1)))
        wr=-2.-6.*g*e*c1(.34);G['hand_'+k]=G['lowerarm_'+k]@T4(rot([1,0,0],-wr),head('hand_'+k),np.tile(head('hand_'+k),(n,1)));rep['arm_'+k]=al;rep['elb_'+k]=el
    # fingers hang relaxed, half open; they trail a little behind the swing and settle when he stands
    from relax import relax,TRIES;L={}
    for k in SIDE:
        e=-SIDE[k];c=4.*g*e*c1(.42)+5.*ease(t,6575,6600)
        for i in range(n):
            tr=TRIES[0];q={'add':[(a+c[i]*(.6+.2*j),b+c[i]*(1.+.15*j),d+c[i]*.5) for j,(a,b,d) in enumerate(tr['add'])],'spread':tr['spread'],'thumb':[(a-c[i]*.3,b,d) for a,b,d in tr['thumb']]}
            for b_,M_ in relax(B0,k,q).items():
                M_=M_.copy();M_[:3,3]*=U;L.setdefault(b_,np.zeros((n,4,4)))[i]=M_
    rep['L']=L
    # head: held steady on Paul, a small nod of the impact, a short bow of respect when he arrives
    C=CAM(t);inv=np.linalg.inv(root);cam=np.einsum('nij,nj->ni',inv[:,:3,:3],C)*U+inv[:,:3,3]*U
    e0=(head('eye_l')+head('eye_r'))/2;hj=ap(G['spine_03'],head('neck_01'));to=cam-(hj+(e0-head('neck_01')));dist=np.linalg.norm(to,axis=1);yw_=np.degrees(np.arctan2(to[:,0],-to[:,1]));pt=np.degrees(np.arctan2(to[:,2],np.hypot(to[:,0],to[:,1])))
    near=ease(t,6556,6572);yw_=np.clip(yw_,-9,9);pt=np.clip(pt,-7,7);bow=5.5*np.exp(-((t-6573)/9.)**2)+2.2*ease(t,6606,6618)*(1-ease(t,6622,6642))
    Rh=rot([0,0,1],yw_*.92+tyaw*.12+FACE)@rot([0,1,0],tlist*.3+.6*g*s1(.2))@rot([1,0,0],-pt*.9+.7*g*c2(.33)+bow+.3*br)
    A=rot([0,0,1],yw_*.4+tyaw*.55+FACE*.45)@rot([0,1,0],tlist*.65)@rot([1,0,0],-pt*.4+tpit*.55+bow*.45);G['neck_01']=T4(A,head('neck_01'),hj);G['head']=T4(Rh,head('head'),ap(G['neck_01'],head('head')))
    for e in 'lr':
        b='eye_'+e;p=ap(G['head'],head(b));d=np.einsum('nji,nj->ni',Rh,cam-p);ya=np.clip(np.degrees(np.arctan2(d[:,0],-d[:,1])),-20,20);pi_=np.clip(np.degrees(np.arctan2(d[:,2],np.hypot(d[:,0],d[:,1]))),-9,9);G[b]=G['head']@T4(rot([0,0,1],ya+EYES)@rot([1,0,0],-pi_),head(b),np.tile(head(b),(n,1)))
    return root,G,F,rep
CL=json.loads((H.parent/'Models1611g'/'clasp.json').read_text('utf8'));FACE=EYES=0.
cf=OLD['fr'].astype(float);CAM=lambda t:np.stack([np.interp(t,cf,OLD['C'][:,j,3]) for j in range(3)],1)
def hair(root,G):
    # how the hair ends swing against the chest: a soft, strongly damped pendulum driven by the chest. x: to his left, y: front locks (only away from the chest), z: back hair (only away from the back)
    c=np.array([0,-.12,1.38]);p=np.einsum('nij,nj->ni',root[:,:3,:3]/U,ap(G['spine_03'],c))+root[:,:3,3];sm=lambda x:np.apply_along_axis(lambda q:np.convolve(np.pad(q,3,'edge'),np.array([1,3,6,7,6,3,1])/27,'valid'),0,x)
    a=np.zeros_like(p);a[1:-1]=(p[2:]+p[:-2]-2*p[1:-1])*576;a=np.einsum('nji,nj->ni',root[:,:3,:3]/U,sm(a));w0,ze=2*np.pi*1.25,.42;x=np.zeros(2);v=np.zeros(2);o=[]
    for i in range(len(p)):
        for _ in range(8):v=v+(-a[i,:2]*.62-w0*w0*x-2*ze*w0*v)/192;x=x+v/192
        o.append(x.copy())
    o=np.array(o);soft=lambda q:np.log1p(np.exp(np.clip(q/.004,-40,40)))*.004-np.log(2)*.004
    return np.c_[np.clip(o[:,0],-.04,.04),-np.clip(soft(-o[:,1]),0,.06),np.clip(soft(o[:,1]),0,.05)]
if __name__=='__main__':
    root,G,F,rep=build(fr.astype(float));L=rep.pop('L');HAIR=hair(root,G);print('hair ends swing mm: sideways',(np.abs(HAIR[200:]).max(0)*1000).round(1),'front at 6555..6590',(HAIR[405:441:4,1]*-1000).round());np.savez(os.environ.get('WALKOUT') or W/'walk.npz',sway=HAIR,fr=fr,root=root,plants=np.array([ps,HS]),sd=np.array(sd),**{'G|'+k:v for k,v in G.items()},**{'L|'+k:v for k,v in L.items()},**{'R|'+k:v for k,v in rep.items()})
    j=slice(6400-F0,6428-F0);np.set_printoptions(linewidth=230,suppress=True,precision=2)
    print('face/eyes offsets in clasp.json',CL.get('face'),CL.get('eyes'));print('drop mm max',(rep['drop'][200:].max()*1000).round(1),'in steady walk',(rep['drop'][230:380].max()*1000).round(1))
    for k in 'lr':print('knee',k,rep['knee_'+k][j].round().astype(int));print('thigh',k,rep['thigh_'+k][j].round().astype(int));print('foot',k,rep['th_'+k][j].round().astype(int))
    pz=G['pelvis'];hz=ap(pz,head('pelvis'))[:,2];print('pelvis height mm',(hz[j]*1000).round().astype(int));a=slice(6540-F0,6600-F0);print('pelvis end',(hz[a][::3]*1000).round().astype(int));print('knees end l',rep['knee_l'][a][::3].round().astype(int),'r',rep['knee_r'][a][::3].round().astype(int))
