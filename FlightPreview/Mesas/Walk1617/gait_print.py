import numpy as np
Q=np.load(r'C:\Users\Lucas\ChatGPT\Arrakis\FlightPreview\Mesas\Walk1617\work\gait0.npz');fr=Q['fr'];U=1.5
np.set_printoptions(linewidth=220,suppress=True,precision=3)
R=Q['R'];print('scale of rig matrix',np.linalg.norm(R[0][:3,0]));P=R[:,:3,3]
x=P[:,0];v=np.gradient(x)*24;i0=np.where(fr==6340)[0][0]
print('speed m/s at',[(int(f),round(float(v[f-6040]),2)) for f in range(6100,6673,20)])
print('speed 6540..6600',[(int(f),round(float(v[f-6040]),2)) for f in range(6540,6600,3)])
STONE=23.3635
for sd in 'lr':
    S=Q['S'+sd];zmin=S[:,:,2].min(1)-STONE;c=S.mean(1)
    # contact points: lowest vertex
    heel=np.array([s[np.argmax(s0)] for s,s0 in zip(S,S[:,:,0])]);toe=np.array([s[np.argmin(s0)] for s,s0 in zip(S,S[:,:,0])])
    print('FOOT',sd,'lowest mm range',(zmin.min()*1000).round(1),(zmin.max()*1000).round(1))
    con=zmin<.012;vx=np.gradient(c[:,0])*24
    # stance intervals
    st=[];k=300
    while k<len(fr):
        if con[k]:
            a=k
            while k<len(fr) and con[k]:k+=1
            st.append((a,k-1))
        k+=1
    for a,e in st:
        print('  contact',fr[a],fr[e],'frames',e-a+1,'centre slides mm',((c[e,0]-c[a,0])*1000).round(),'side mm',((c[e,1]-c[a,1])*1000).round(),'max speed while touching m/s',np.abs(vx[a:e+1]).max().round(2),'median',np.median(np.abs(vx[a:e+1])).round(2))
pz=(Q['pelvis'][:,2,3]-STONE);hz=Q['head'][:,2,3]-STONE
print('pelvis z',pz[360:384].round(3));print('head z',hz[360:384].round(3))
print('pelvis minus root x range',np.ptp((Q['pelvis'][:,0,3]-x)[300:500]),'side',np.ptp(Q['pelvis'][300:500,1,3]))
def ang(a,b,c):
    u=Q[a][:,:3,3]-Q[b][:,:3,3];w=Q[c][:,:3,3]-Q[b][:,:3,3];return 180-np.degrees(np.arccos((u*w).sum(1)/np.linalg.norm(u,axis=1)/np.linalg.norm(w,axis=1)))
for s in 'lr':
    k=ang('thigh_'+s,'calf_'+s,'foot_'+s);print('knee',s,k[360:396].round())
    t=Q['calf_'+s][:,:3,3]-Q['thigh_'+s][:,:3,3];print('hip fwd',s,np.degrees(np.arctan2(-t[360:396,0],-t[360:396,2])).round())
    e=ang('upperarm_'+s,'lowerarm_'+s,'hand_'+s);print('elbow',s,e[360:396].round());t=Q['lowerarm_'+s][:,:3,3]-Q['upperarm_'+s][:,:3,3];print('arm fwd',s,np.degrees(np.arctan2(-t[360:396,0],-t[360:396,2])).round())
print('leg length',np.linalg.norm(Q['thigh_l'][0,:3,3]-Q['calf_l'][0,:3,3]),np.linalg.norm(Q['foot_l'][0,:3,3]-Q['calf_l'][0,:3,3]),'hip width',np.linalg.norm(Q['thigh_l'][0,:3,3]-Q['thigh_r'][0,:3,3]),'foot joint z',Q['foot_l'][-1,2,3]-STONE)
for j in('pelvis','spine_03','head'):
    m=Q[j][:,:3,:3]@np.linalg.inv(Q[j][-1,:3,:3]);print(j,'yaw amp',np.ptp(np.degrees(np.arctan2(m[320:480,1,0],m[320:480,0,0]))).round(1),'roll',np.ptp(np.degrees(m[320:480,2,1])).round(1),'pitch',np.ptp(np.degrees(m[320:480,2,0])).round(1))
