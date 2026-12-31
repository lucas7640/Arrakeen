# The forearm clasp as part of the walk: both right arms swing out of the last step into the reach, close, give one firm shake and hold. -- [OUT.npz]
# Runs on work/light.blend with the new walk put in first. Same grip design as 1.6.16b (pose.json); new is how the arms get there and what they do while they hold.
from pathlib import Path
import sys
HERE_=Path(__file__).resolve().parent;exec((HERE_/'clasp_lib.py').read_text('utf8'));sys.path.insert(0,str(HERE_));import walk_apply
cfg=json.loads((HERE.parent/'Clasp1616'/'pose.json').read_text('utf8'))
F0,F1=6540,6672;fr=np.arange(F0,F1+1);ARM=('upperarm_r','lowerarm_r','hand_r');FB=[f'{f}_0{j}_r' for f in FN+('thumb',) for j in(1,2,3)]
SH={'H':(6556.,6587.),'P':(6551.,6585.)}                 # start of the reach (Hayt's arm is furthest back in its swing) and arrival
SIDE_OFF={'H':185.,'P':60.};LAND=(6574.,6590.)             # the hands pass each other with room between them, then the palms come in
# the grip itself is taken over from 1.6.16b exactly as it stands at the end of that film
s.frame_set(6672);T_G=np.array(root.matrix_world.inverted()@PR.arm.matrix_world);GR={r:{b:r.now(b) for b in ARM+tuple(FB)} for r in(HR,PR)};walk_apply.apply(only_walk=True)
import os
if os.environ.get('WEAR'):                               # narrower shoulders: the same grip, seen from a man who stands a little further to his right; the forearm he now wears
    import shoulders,wardrobe
    d_=np.eye(4);d_[0,3]=shoulders.KIND['old']['d']/1.5;g_=GR.pop(HR);HR=Rig(D.objects['Hayt 1.6.2 rig']);GR[HR]={q:d_@m@inv(d_) for q,m in g_.items()};T_G=d_@T_G;HS={k:v+d_[:3,3] for k,v in HS.items()}
    HF=Forearm(HR,[o for o in D.collections[wardrobe.NEW if os.environ['WEAR']=='new' else wardrobe.OLD].objects if o.name.startswith(('Hayt | cuff -1','Hayt | cuff ring -1','Hayt | cuff strap -1','Hayt | coat.')) or o.name=='Hayt | coat']+O('Hayt | hands'))
def curve(t,K):
    X=[k[0] for k in K];i=int(np.clip(np.searchsorted(X,t,'right')-1,0,len(X)-2));u=np.clip((t-X[i])/(X[i+1]-X[i]),0,1);u=u*u*(3-2*u);return K[i][1]*(1-u)+K[i+1][1]*u
UP=[(6585,0),(6591,6),(6598,-21),(6606,10),(6614,-5),(6622,1.5),(6630,0)]      # mm: up and down of the joined hands: one firm shake that dies away
AL=[(6586,0),(6594,5),(6602,-3),(6612,1),(6622,0)]                               # mm: along the arms, towards Paul +
SI=[(6590,0),(6602,3),(6611,-2),(6622,0)]                                         # mm: sideways, a little late
old={r:[] for r in(HR,PR)};TT=[]
for f in fr:
    s.frame_set(int(f));TT.append(np.array(root.matrix_world.inverted()@PR.arm.matrix_world))
    for r in(HR,PR):old[r].append({b:r.now(b) for b in('clavicle_r',)+ARM+tuple(FB)})
def last(r,i):return tuple(old[r][i][q] for q in ARM)
iB=6630-F0;a,b,(wh,wp,Rh,Rp,d,side)=solve(cfg,TT[iB],*last(HR,iB));z_=np.array([0,0,1.])
print('grip against a fresh solve: Paul stands the same mm',round(float(np.abs(TT[iB][:3,3]-T_G[:3,3]).max()*1500),2),'wrists mm',round(float(np.linalg.norm(ap(GR[HR]['hand_r'],HR.head('hand_r'))-wh)*1500),2),round(float(np.linalg.norm(ap(T_G@GR[PR]['hand_r'],PR.head('hand_r'))-wp)*1500),2))
a=tuple(GR[HR][q] for q in ARM);b=tuple(inv(TT[iB])@T_G@GR[PR][q] for q in ARM);wh=ap(a[2],HR.head('hand_r'));wp=ap(TT[iB]@b[2],PR.head('hand_r'));Rh=a[2][:3,:3];Rp=b[2][:3,:3];grip={}
for r,S,Hm,fo,F4,c in((HR,HS,a[2],PF,TT[iB]@b[1],cfg['hayt']),(PR,PS,TT[iB]@b[2],HF,a[1],cfg['paul'])):
    o,v,ch,k=close(r,S,Hm,fo,F4,c);grip[r]=(o,v,ch,c['spread'])
def elbow(rig,M):return np.degrees(np.arccos(np.clip(unit(ap(M[0],rig.head('lowerarm_r'))-ap(M[0],rig.head('upperarm_r')))@unit(ap(M[1],rig.head('hand_r'))-ap(M[1],rig.head('lowerarm_r'))),-1,1)))
print('elbow bend Hayt',elbow(HR,a).round(1),'Paul',elbow(PR,b).round(1),'reach shoulder to wrist mm',(np.linalg.norm(ap(a[0],HR.head('upperarm_r'))-wh)*1500).round(),(np.linalg.norm(ap(TT[iB]@b[0],PR.head('upperarm_r'))-wp)*1500).round())
Q=lambda R:Matrix(np.asarray(R)[:3,:3].tolist()).to_quaternion()
def local(r,Z,b):p=r.arm.data.bones[b].parent.name;return inv(r.B0[b])@inv(Z[p])@Z[b]@r.B0[b]
fdir=lambda M4,rig:unit(ap(M4,rig.head('hand_r'))-ap(M4,rig.head('lowerarm_r')))          # direction of a forearm
dH0,dP0=fdir(a[1],HR),fdir(TT[iB]@b[1],PR);RpH=TT[iB][:3,:3]@Rp;FA0,FB0=a[1],TT[iB]@b[1];HA0,HB0=a[2],TT[iB]@b[2]
eP0=ap(FB0,PR.head('lowerarm_r'));eH0=ap(FA0,HR.head('lowerarm_r'))
def frame_on(M4,rig,F0_,d0):
    """how a forearm has moved since the grip was set, without its own twist"""
    R_=between(d0,fdir(M4,rig));X=np.eye(4);X[:3,:3]=R_;X[:3,3]=ap(M4,rig.head('lowerarm_r'))-R_@ap(F0_,rig.head('lowerarm_r'));return X
out={'frames':fr};K_={r:{q:[] for q in ARM+tuple(FB)} for r in(HR,PR)};lay={};lastq={};rep=[]
for r in(HR,PR):
    o,v,ch,sp=grip[r];E=np.eye(4);closed=GR[r];opened={'hand_r':E,**hand_moves(r,E,o,sp,(np.array([-50,-5,10,12,-8.]) if r is HR else np.array([-12,-6,0,-4,-2.])),ch,0.,1.,(14,10,6))};opened.update({f'thumb_0{j+1}_r':M4 for j,M4 in enumerate(ch(np.array([-62,-10,10,8,-8.] if r is HR else [-44,48,-14,8,0.])))});lay[r]={q:(Q(local(r,closed,q)),Q(local(r,opened,q))) for q in FB}
WP=[]
for i,f in enumerate(fr):
    f=float(f);T=TT[i];Ti=inv(T);br=math.sin(tau*(f-6600)/24/3.9)*float(ease(f,6610,6640));sh=(z_*(curve(f,UP)+1.6*br)+d*(curve(f,AL)+.8*br)+side*curve(f,SI))/1500
    w={k:float(ease(f,*SH[k])) for k in SH};g=float(ease(f,*LAND));RH_,RP_=Rh,RpH;tH,tP=wh+sh,wp+sh
    offH=(-side*SIDE_OFF['H']-z_*14)/1500*(1-g);offP=(side*SIDE_OFF['P']-z_*14+d*50)/1500*(1-g);k_=float(ease(f,6586,6592))
    for it in range(4):
        A=arm_to(HR,'_r',*last(HR,i),tH+offH,RH_,w['H'],cfg['hayt_pole']);B=arm_to(PR,'_r',*last(PR,i),ap(Ti,tP+offP),Ti[:3,:3]@RP_,w['P'],Ti[:3,:3]@np.array(cfg['paul_pole'],float))
        if k_==0:break
        XP,XH=frame_on(T@B[1],PR,FB0,dP0),frame_on(A[1],HR,FA0,dH0)                                                    # each hand stays put on the other man's forearm
        RH_=slerp(np.eye(3),XP[:3,:3],k_)@Rh;RP_=slerp(np.eye(3),XH[:3,:3],k_)@RpH;nH,nP=ap(XP,wh),ap(XH,wp);c=(wh+wp)/2+sh-(nH+nP)/2
        tH=(1-k_)*(wh+sh)+k_*(tH+nH+c)/2;tP=(1-k_)*(wp+sh)+k_*(tP+nP+c)/2
    if f>=6592:                                             # how much the grip slips: middle of each palm against the other forearm
        cH=(HR.head('hand_r')+HR.head('middle_01_r'))/2;cP=(PR.head('hand_r')+PR.head('middle_01_r'))/2;XP,XH=frame_on(T@B[1],PR,FB0,dP0),frame_on(A[1],HR,FA0,dH0)
        rep.append((f,np.linalg.norm(ap(inv(XP),ap(A[2],cH))-ap(HA0,cH))*1500,np.linalg.norm(ap(inv(XH),ap(T@B[2],cP))-ap(HB0,cP))*1500))
    WP.append((ap(A[2],HR.head('hand_r')),ap(T@B[2],PR.head('hand_r'))))
    for r,M,k in((HR,A,'H'),(PR,B,'P')):
        Z=dict(old[r][i])
        if w[k]>0:Z.update(zip(ARM,M))
        for q in ARM+tuple(FB):
            if q in ARM:x=local(r,Z,q);qq=Q(x);lo=x[:3,3]
            else:
                st={'pinky':0,'ring':1,'middle':2,'index':3,'thumb':6}[q[:-5]];j=int(q[-3]);cl=float(ease(f,6583+st+(j-1)*1.2,6595+st+(j-1)*1.2));op=float(ease(f,SH[k][0]+6,SH[k][0]+22));x=local(r,old[r][i],q);qq=Q(x).slerp(lay[r][q][1],op).slerp(lay[r][q][0],cl);lo=x[:3,3]*(1-max(op,cl))
            if (r,q) in lastq and qq.dot(lastq[r,q])<0:qq.negate()
            lastq[r,q]=qq.copy();K_[r][q].append([*qq,*lo])
for r in(HR,PR):
    for q,x in K_[r].items():out[('H|' if r is HR else 'P|')+q]=np.array(x)
R_=np.array(rep);print('SLIP mm, Hayt hand on Paul forearm max',R_[:,1].max().round(2),'at',R_[R_[:,1].argmax(),0],' Paul hand on Hayt forearm max',R_[:,2].max().round(2),'at',R_[R_[:,2].argmax(),0])
X=np.array(WP)*1500;v=np.linalg.norm(np.diff(X,axis=0),axis=2)*24/1000;ac=np.linalg.norm(np.diff(X,2,axis=0),axis=2)*576/1e3
for n_,q in(('Hayt',0),('Paul',1)):print(n_,'wrist speed m/s every 4th from 6548',v[8:80:4,q].round(2),'largest change of speed m/s2',ac[8:,q].max().round(1),'at',fr[9+ac[8:,q].argmax()])
np.savez(args[0] if args else HERE/'work/arms.npz',**out);print('ARMS saved',round(time.time()-T0))
