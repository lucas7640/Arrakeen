# Long beards: a few hundred guide locks fall from the chin and cheeks, slide over the cloth below, and the single hairs gather round them.
import math, numpy as np
from mathutils import Vector
from mathutils.kdtree import KDTree
def build(K,root,col,c,mask,H,CB,part,get,loc,W,U,gd,st):
    """c: length, moustache, hairs, guides, radius_mm, look. mask(l) says where hair grows (0..1)"""
    rng=np.random.default_rng(c.get("seed",11)); sst,unit=gd.sst,gd.unit; hd=part["head"]; P=loc(get(hd)); T=np.array([(q.vertices[0],q.vertices[k],q.vertices[k+1]) for q in hd.data.polygons for k in range(1,len(q.vertices)-1)]); ce=P[T].mean(1); m0=mask(ce); ok=(m0>.02)&(ce[:,1]<.09); T=T[ok]; ar=np.linalg.norm(np.cross(P[T[:,1]]-P[T[:,0]],P[T[:,2]]-P[T[:,0]]),axis=1)
    def roots(n):
        k=rng.choice(len(T),int(n*3),p=ar/ar.sum()); b=rng.dirichlet((1,1,1),len(k)); X=(P[T[k]]*b[...,None]).sum(1); N=unit(np.cross(P[T[k,1]]-P[T[k,0]],P[T[k,2]]-P[T[k,0]])); N*=np.sign((N*(X-gd.C)).sum(1,keepdims=True)); m=mask(X); q=np.nonzero(rng.random(len(X))<m**1.2)[0][:n]; return X[q],N[q],m[q]
    G,GN,GM=roots(c.get("guides",620)); n=c.get("points",20); mo=c["mouth"]; mus=(G[:,2]>mo+.003)&(np.abs(G[:,0])<.036); ax=np.abs(G[:,0]); g=np.sign(G[:,0]); L=c["length"]*np.interp(ax,(0,.018,.036,.055,.080),(1.,.93,.66,.42,.20))*np.interp(G[:,2],(-.14,-.10,-.06,-.02,.02),(.80,1.,.80,.45,.25))*rng.uniform(.74,1.06,len(G)); L=np.where(mus,c["moustache"]*rng.uniform(.8,1.1,len(G)),L)*(.5+.5*GM); sub=40; ds=L/sub; A=np.empty((len(G),sub+1,3)); ph=rng.uniform(0,6.28,(len(G),2)); wl=c.get("wave",.055)
    for i in range(len(G)):
        p=G[i].copy(); A[i,0]=p; v=unit(GN[i]*.75+np.array((g[i]*(.95 if mus[i] else 0.),0,-.62))); s_=0.
        for j in range(1,sub+1):
            s_+=ds[i]; e=np.array((g[i]*.10*max(0,1-s_/.02) if mus[i] else -p[0]*c.get("gather",5.)*min(1,s_/.05),-.10+.25*min(1,s_/.06),-1.)); e[0]+=c.get("wavy",.22)*math.sin(s_/wl*6.28+ph[i,0]); e[1]+=c.get("wavy",.22)*.7*math.sin(s_/wl*6.28*1.15+ph[i,1]); k=min(.45,ds[i]/.010); v=unit(v*(1-k)+unit(e)*k); p=p+v*ds[i]
            for tr,gap in((H.hb,.0012+.004*min(1,s_/.03)),(CB,.0045)):
                if tr is None: continue
                f=tr.find_nearest(Vector(p.tolist()),.03)
                if f[0] is not None:
                    sd=(Vector(p.tolist())-f[0]).dot(f[1])
                    if sd<gap and (tr is H.hb or (f[0]-Vector(p.tolist())).length<.02): p=p+np.array(f[1])*(gap-sd)
            A[i,j]=p
    A=gd.blur(A,3,1)*1.; A[:,0]=G; idx=np.linspace(0,sub,n); lo=idx.astype(int).clip(0,sub-1); fr=(idx-lo)[None,:,None]; A=A[:,lo]*(1-fr)+A[:,lo+1]*fr
    X,N,m=roots(c["hairs"]); kd=KDTree(len(G)); [kd.insert(Vector(q.tolist()),i) for i,q in enumerate(G)]; kd.balance(); par=np.array([(lambda r:r[min(len(r)-1,int(rng.random()**2.2*3))][1])(kd.find_n(Vector(q.tolist()),3)) for q in X]); t=np.linspace(0,1,n)[None,:,None]; w=sst(t,.0,.55)*c.get("clump",.80); tr_=rng.uniform(.70,1.06,len(X))[:,None]*t[...,0]; pos=np.clip(tr_*(n-1),0,n-1.001); a=pos.astype(int); f=(pos-a)[...,None]; Q=A[par]; Q=np.take_along_axis(Q,a[...,None],1)*(1-f)+np.take_along_axis(Q,np.minimum(a+1,n-1)[...,None],1)*f; off=(X-G[par])[:,None]; spread=rng.normal(0,1,(len(X),1,3))*c.get("spread",.0030)*(1-.45*t)*sst(t,.05,.5); V=Q+off*(1-w)+spread; fz=rng.uniform(0,6.28,(len(X),1,3)); V=V+c.get("frizz",.0011)*np.sin(t*rng.uniform(9,26,(len(X),1,3))+fz)*sst(t,.1,.7)
    V[:,0]=X-N*.0004
    for i in range(len(V)):
        for j in range(1,min(n,8)):
            h=H.hb.find_nearest(Vector(V[i,j].tolist()),.006)
            if h[0] is not None:
                sd=(Vector(V[i,j].tolist())-h[0]).dot(h[1]); w_=.0003*min(j,4)
                if sd<w_: V[i,j]+=np.array(h[1])*(w_-sd)
    M=st.hair_material(f"{K} beard",{**c["look"]}); st.curves(f"{K} | beard hairs",root,col,V,(c["radius_mm"]*np.linspace(1,.35,n)**.8)[None]*rng.uniform(.8,1.15,(len(V),1)),M,W,U); return len(V)
