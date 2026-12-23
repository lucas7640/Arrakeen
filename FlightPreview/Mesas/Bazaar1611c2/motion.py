# Constants and canopy weights for 1.6.11c, shared by build.py and check.py. Metres and seconds.
import numpy as np
HEADING=np.deg2rad(50)                       # wind blows toward the northeast, as at Alia's tower and in the storm
WIND=(float(np.cos(HEADING)),float(np.sin(HEADING)))
GUST_A=(7.5,90.);GUST_B=(11.3,150.)          # period s, wavelength m
GUST_LO,GUST_HI,CALM=-.15,.85,.12
BILLOW_HZ,BILLOW_M=1.15,5.5
FLAP_HZ,FLAP_M=1.7,3.2
RISE=.9                                      # hanging edge rises as it swings out
LIFT={1:.26,2:.65,4:1.10}
SWING={1:.20,2:.38,4:.50}
DEPTH={1:3.02,2:3.78,4:4.5};BAY={1:1,2:1,4:2}
QUADS={1:48,2:216,4:432}
WARD_LIFT=.85;WARD_SHIFTS=(0.,2.1,4.7,7.3)
SEG=18;STREAM_M=9.;STREAM_WAVE=5.;STREAM_HZ=1.1;HOIST=1.5;FLARE=-.5;ROD=1.75;MAST=2.65;DROOP=(.28,.04);STREAM_A=(.25,.75)
VENDOR_Y=.05;VENDOR_MAX=160;SIGHT=(3913,3929,3945,3961,3977,3993)
def width(a):return HOIST+FLARE*np.sin(2.1*a)
def ease(x,a,b):
    q=np.clip((x-a)/(b-a),0,1);return q*q*(3-2*q)
def canopy_weights(v,pattern):
    """Movement limits for canopy cloth: roof lift, signed outward swing, phase. Zero at every post and peak."""
    lift,swing,phase=np.zeros((3,len(v)));used=0;done=np.zeros(len(v),bool)
    for n,c in enumerate(pattern):
        xc=(used+c/2-3)*5.5;a=c*2.75-.115;used+=c
        m=abs(v[:,0]-xc)<a+.02;assert not (m&done).any();done|=m
        t=np.clip((v[m,0]-xc)/a,-1,1);u=np.clip(v[m,1]/DEPTH[c],-1,1);z=v[m,2]
        t=np.where(abs(abs(t)-1)<2e-3,np.sign(t),t);u=np.where(abs(abs(u)-1)<1e-3,np.sign(u),u)
        q=((t+1)*BAY[c]/2)%1;q=np.where((q<2e-3)|(q>1-2e-3),0,q);sag=np.sin(np.pi*q)**2
        if c==1:w=.35*sag*u*u+(1-u*u)*(.35+.65*sag)
        else:
            mast=[0.] if c==2 else [-.5,.5]
            near=np.min([np.hypot((t-k)*a,u*DEPTH[c]) for k in mast],0);near=np.where(near<.02,0,near)
            w=(.35*sag*u*u+(1-u*u)*(.55+.45*sag))*(1-np.exp(-(near/1.6)**2))
        lift[m]=LIFT[c]*w
        # Hanging edge: distance below the roof line at the same station.
        edge=abs(u)==1;hang=np.zeros(m.sum());key=np.round(v[m,0]*200).astype(int)*np.where(u>0,1,-1)*1.
        code=np.round(v[m,0]*200).astype(int)*2+(u>0)
        for k in np.unique(code[edge]):
            j=edge&(code==k);hang[j]=z[j].max()-z[j]
        posts=np.array([-1,1] if BAY[c]==1 else [-1,0,1])*a
        gap=np.min([abs(t*a-p) for p in posts],0)
        swing[m]=np.sign(u)*SWING[c]*np.clip(hang/hang.max(),0,1)*ease(gap,.09,1.5)
        phase[m]=n*1.9
    assert done.all()
    return lift,swing,phase
def gust(xy,t):
    al=xy@np.array(WIND)
    e=.55*np.sin(2*np.pi*(t/GUST_A[0]-al/GUST_A[1]))+.45*np.sin(2*np.pi*(t/GUST_B[0]-al/GUST_B[1])+1.1)
    return CALM+(1-CALM)*ease(e,GUST_LO,GUST_HI),al
