# Close-up detail for bare hands: knuckle creases, tendons, veins, palm lines, nails. Real surface relief, placed by the bones of the relaxed hand,
# so it stays in the right place in every pose. Metres. detail(object with attribute "rest", rig) -> moves the points and writes "warm", "vein", "nail".
import numpy as np
from kit import sst, unit, blur, attr, co, put, normals
G=lambda x,w: np.exp(-(x/w)**2)
FI=("index","middle","ring","pinky")
def get(o,n,k=3): a=np.empty(len(o.data.vertices)*k,"f"); o.data.attributes[n].data.foreach_get("vector" if k==3 else "value",a); return a.reshape(-1,3).astype(float) if k==3 else a.astype(float)
def seg(p,a,b): d=b-a; L=np.linalg.norm(d); d=d/L; t=(p-a)@d; q=p-a-np.outer(np.clip(t,0,L),d); return t,q,np.linalg.norm(q,axis=1),L,d
def line(p,pts):
    """distance to a bent line and how far along it (0 to 1)"""
    pts=np.asarray(pts,float); best=np.full(len(p),9.); at=np.zeros(len(p)); l=np.r_[0,np.cumsum(np.linalg.norm(np.diff(pts,axis=0),axis=1))]
    for i in range(len(pts)-1): t,q,r,L,d=seg(p,pts[i],pts[i+1]); m=r<best; best[m]=r[m]; at[m]=((l[i]+np.clip(t,0,L))/l[-1])[m]
    return best,at
def detail(o,rig,age=1.,seed=3):
    R=get(o,"rest"); n=len(R); h=np.zeros(n); warm=np.zeros(n); vein=np.zeros(n); nail=np.zeros(n); B=rig.data.bones; rng=np.random.default_rng(seed); H=lambda k:np.array(B[k].head_local); T=lambda k:np.array(B[k].tail_local)
    for g,sf in((1,"_l"),(-1,"_r")):
        me=np.sign(R[:,0])==g; p=R[me]; hh=np.zeros(len(p)); wa=np.zeros(len(p)); ve=np.zeros(len(p)); na=np.zeros(len(p)); w=H("hand"+sf); kn=np.array([H(f"{f}_01{sf}") for f in FI]); ax=unit(kn[3]-kn[0]); fw=unit((kn[1]+kn[2])/2-w); up=-unit(np.cross(ax,fw))*g; el=H("lowerarm"+sf)
        # which finger a point belongs to
        ch={f:[H(f"{f}_0{j}{sf}") for j in(1,2,3)]+[T(f"{f}_03{sf}")] for f in(*FI,"thumb")}; ds=np.stack([np.min([seg(p,c[j],c[j+1])[2] for j in range(3)],0) for c in ch.values()]); own=ds.argmin(0); fing=ds.min(0)<.0165
        for k,(f,c) in enumerate(ch.items()):
            m=(own==k)&fing; q=p[m]; th=f=="thumb"
            if not len(q): continue
            u0=up if not th else unit(up*.45-ax*.55+fw*.15); hf=np.zeros(len(q)); wf=np.zeros(len(q)); nf=np.zeros(len(q)); D_=[seg(q,c[j],c[j+1]) for j in range(3)]; near=np.stack([d[2] for d in D_]).argmin(0); size=1.15 if th else (.80 if f=="pinky" else 1.)
            for j in(1,2):          # the two joints of the finger
                a=unit(unit(c[j]-c[j-1])+unit(c[j+1]-c[j])); x=(q-c[j])@a; r=q-c[j]-np.outer(x,a); dn=unit(u0-a*(u0@a)); sd=np.cross(a,dn); rr=np.maximum(np.linalg.norm(r,axis=1),1e-6); cs=(r@dn)/rr; sn=(r@sd)/rr; back=sst(cs,.25,.80); palm=sst(-cs,.05,.55)
                big=j==1; off=(-.0050,-.0024,.0002,.0027,.0052) if big else (-.0024,.0,.0023); dep=.00030 if big else .00020
                hf+=back*G(x,.0068*size)*(.00055 if big else .0003)
                for i,s_ in enumerate(off): bend=(sn**2)*(.0026*np.sign(s_) if s_ else 0)+.00035*np.sin(sn*7+i*2.1+k); hf-=back*dep*age*G(x-s_*size+bend,.00062)*(.75+.35*np.sin(i*1.7+k))
                for s_,d_ in((-.0009,.00042),(.0011,.00030)): hf-=palm*d_*age*G(x-s_+.0005*np.sin(sn*5+k),.00065)
                wf+=back*G(x,.0095*size)*(.75 if big else .5)
            t,_,_,L,a=D_[2]; x=t/L; r=q-c[2]-np.outer(t,a); dn=unit(u0-a*(u0@a)); sd=np.cross(a,dn); rr=np.maximum(np.linalg.norm(r,axis=1),1e-6); ang=np.degrees(np.arctan2(r@sd,r@dn)); wf+=sst(x,.35,1.)*sst(-(r@dn)/rr,-.2,.5)*.55
            nf=sst(x,.44,.50)*(1-sst(np.abs(ang),46,54))*(near==2)*sst(x,.40,.46); hf-=.00016*G(x-.455,.022)*(1-sst(np.abs(ang),50,64))*(near==2); hf-=.00014*G(np.abs(ang)-52,5.)*sst(x,.46,.54)*(near==2)
            if not th:          # crease where the finger leaves the palm
                t0,_,_,L0,a0=D_[0]; r=q-c[0]-np.outer(t0,a0); dn=unit(u0-a0*(u0@a0)); cs=(r@dn)/np.maximum(np.linalg.norm(r,axis=1),1e-6); hf-=sst(-cs,.05,.5)*.00040*G(t0-.42*L0,.0008)
            hh[m]+=hf; wa[m]+=wf; na[m]=nf
        # back of the hand: tendons that fan out from the wrist, knuckles, veins that wander and join
        r=p-w; v=r@fw; s_=r@ax; z=r@up; pl=np.stack([s_,v,z*0],1); K2=np.stack([(kn-w)@ax,(kn-w)@fw,np.zeros(4)],1); nrm=np.linalg.norm(p-w-np.outer(v,fw)-np.outer(s_,ax),axis=1); dorsal=sst(z,-.004,.006); hand=(~fing|(v<K2[1,1]))*sst(v,-.02,.012); Lh=K2[:,1].mean()
        for i in range(4):
            c0=np.array((K2[i,0]*.22,.006,0)); d,a=line(pl,[c0,c0*.5+K2[i]*.5+np.array((rng.normal(0,.0008),0,0)),K2[i]]); hh+=dorsal*hand*G(d,.0024)*.00095*sst(a,.18,.55)*(1-sst(a,.90,1.)); kd=np.linalg.norm(pl-(K2[i]-np.array((0,.010,0)))*np.array((1,1,0)),axis=1); hh+=dorsal*G(kd,.0085)*.0013; wa+=dorsal*G(kd,.0095)*.65
            if i<3: mid=(K2[i]+K2[i+1])/2; d,a=line(pl,[np.array((mid[0]*.6,Lh*.45,0)),mid-np.array((0,.012,0))]); hh-=dorsal*hand*G(d,.0042)*.0007*sst(a,.1,.6)
        x_=lambda i,f_: K2[i,0]*(1-f_)+K2[min(i+1,3),0]*f_
        ways=[([(x_(0,.45),Lh*.93),(x_(0,.60),Lh*.72),(x_(1,.05),Lh*.52),(x_(0,.70)*.8,Lh*.30),(x_(0,.1)*.6,.0),(x_(0,-.2)*.5,-.05)],.0021,.00085),([(x_(1,.55),Lh*.92),(x_(1,.40),Lh*.74),(x_(1,.55),Lh*.60),(x_(1,.05),Lh*.50)],.0017,.00065),([(x_(2,.50),Lh*.93),(x_(2,.35),Lh*.70),(x_(2,.55),Lh*.48),(x_(2,.10)*.8,Lh*.22),(x_(2,.4)*.6,-.01),(x_(2,.6)*.7,-.06)],.0020,.00080),([(x_(1,.55),Lh*.60),(x_(2,.10),Lh*.52),(x_(2,.48),Lh*.50)],.0014,.00050)]
        for pts,wd,ht in ways:
            q=np.array(pts); u=np.linspace(0,len(q)-1,40); q=np.stack([np.interp(u,np.arange(len(q)),q[:,k]) for k in(0,1)],1); q=blur(q,14); q=np.c_[q+np.stack([np.interp(np.arange(40),np.arange(0,40,5),rng.normal(0,.0009,8)),np.zeros(40)],1),np.zeros(40)]; d,a=line(pl,q); f_=sst(z,-.012,.004)*(~fing)*sst(a,.0,.08)*(1-sst(a,.90,1.)); hh+=f_*G(d,wd)*ht; ve+=f_*G(d,wd*1.35)
        # palm lines and wrist creases
        palm=sst(-z,.0,.008)*(~fing); I=lambda a,b:np.array((K2[0,0]*(1-a)+K2[3,0]*a,Lh*b,0))
        for q,d_ in(([I(-.10,.66),I(.25,.72),I(.60,.80),I(.98,.80)],.00050),([I(-.12,.62),I(.25,.60),I(.60,.50),I(.95,.36)],.00045),([I(-.10,.64),I(.12,.50),I(.26,.30),I(.30,.06)],.00055)):
            q=np.array(q); u=np.linspace(0,3,30); q=blur(np.stack([np.interp(u,np.arange(4),q[:,k]) for k in range(3)],1),10); d,a=line(pl,q); hh-=palm*G(d,.0010)*d_*sst(a,0,.1)*(1-sst(a,.9,1.))
        for v0,d_ in((-.004,.00040),(-.0095,.00030)): hh-=sst(-z,-.004,.010)*G(v-v0+.0008*np.sin(s_*160),.0009)*d_
        h[me]=hh; warm[me]=np.clip(wa,0,1); vein[me]=np.clip(ve,0,1); nail[me]=np.clip(na,0,1)
    q=co(o); put(o,q+normals(o)*h[:,None]); attr(o,"warm",warm); attr(o,"vein",vein); attr(o,"nail",nail); attr(o,"under",np.zeros(n)); e=np.empty(len(o.data.edges)*2,"i"); o.data.edges.foreach_get("vertices",e); e=e.reshape(-1,2); f=nail[e].max(1)>0; print("HANDS",n,"points, spacing mm",round(float(np.median(np.linalg.norm(q[e[:,0]]-q[e[:,1]],axis=1)))*1000,2),"relief mm",(h.min()*1000).round(2),(h.max()*1000).round(2),"nail points",int((nail>.5).sum()),flush=True)
