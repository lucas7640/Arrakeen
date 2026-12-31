# Beard, moustache or stubble as real strands: rooted on the skin, combed along the face, gathered in small tufts, thin at the edges.
import bpy, math, numpy as np
from mathutils import Vector
def build(K,root,col,c,H,part,get,loc,W,U,gd,st):
    """c: settings. Eye metres: x to the figure's left, y backwards, z up"""
    rng=np.random.default_rng(c.get("seed",11)); sst,unit=gd.sst,gd.unit; hd=part["head"]; P=loc(get(hd)); T=np.array([(q.vertices[0],q.vertices[k],q.vertices[k+1]) for q in hd.data.polygons for k in range(1,len(q.vertices)-1)]); s=c["scale"]
    def mask(l):
        """0 none .. 1 full, with soft irregular edges"""
        x,y,z=np.abs(l[:,0])/s,l[:,1]/s,l[:,2]/s; rag=.0022*np.sin(l[:,0]*210+1)+.0018*np.sin(l[:,1]*330+l[:,0]*90)+.0012*np.sin(l[:,2]*510)
        top=np.interp(x,(0,.010,.022,.030,.040,.052,.064,.074,.082),c["top"])-c.get("cheek_round",0.)*(1-sst(y,.004,.040))*sst(x,.050,.062); ch=sst(top-z+rag*np.where(x<.03,.4,1.),0,np.where(x<.030,.0045,c["fade"])); mouth=((x/c.get("lip_side",.0315))**2+((z-c["mouth"])/np.where(z>c["mouth"],c.get("lip_up",.0034),c.get("lip_low",.0108)))**2); ch*=sst(mouth,.95,1.25); ch*=1-(1-sst(x,.0035,.0075))*sst(z,c["mouth"]+.010,c["mouth"]+.014)*c.get("philtrum",.75); low=c["bottom"]+.35*np.clip(y-.0,0,.09)*1.0; ch*=sst(z+rag,low,low+.012); ch*=1-sst(y,.066,.078); gap=np.exp(-((x-.026)/.0075)**2-((z-c["mouth"]+.016)/.006)**2)*.30; soul=1-.45*np.exp(-((x-.013)/.005)**2-((z-c["mouth"]+.017)/.005)**2); return np.clip(ch*(1-gap)*soul,0,1)
    ce=P[T].mean(1); m0=mask(ce); ok=(m0>.02)&(ce[:,1]<.09); T,m0=T[ok],m0[ok]; ar=np.linalg.norm(np.cross(P[T[:,1]]-P[T[:,0]],P[T[:,2]]-P[T[:,0]]),axis=1)/2; ar=ar*np.where((ce[ok][:,2]/s>c["mouth"]+.003)&(np.abs(ce[ok][:,0])/s<.036),c.get("moustache_dense",1.),1.); k=rng.choice(len(T),int(c["hairs"]*2.2),p=ar/ar.sum()); b=rng.dirichlet((1,1,1),len(k)); X=(P[T[k]]*b[...,None]).sum(1); N=unit(np.cross(P[T[k,1]]-P[T[k,0]],P[T[k,2]]-P[T[k,0]])); N*=np.sign((N*(X-gd.C)).sum(1,keepdims=True)); m=mask(X); keep=rng.random(len(X))<m**1.3; X,N,m=X[keep][:c["hairs"]],N[keep][:c["hairs"]],m[keep][:c["hairs"]]
    x,y,z=np.abs(X[:,0])/s,X[:,1]/s,X[:,2]/s; g=np.sign(X[:,0]); mus=(z>c["mouth"]+.003)&(x<.036); chin=np.exp(-(x/.024)**2)*sst(-z,-c["mouth"]+.012,-c["mouth"]+.034)*(~mus)
    d=np.stack([g*np.where(mus,1.05,.10-.25*chin*x/.02),np.where(mus,.28,.34-.75*chin),np.where(mus,-.85,-1.)],1); tone=np.sin(np.floor(X[:,0]*300)*12.9898+np.floor(X[:,2]*260)*78.233)*43758.5453; tone=tone-np.floor(tone); d=unit(d+rng.normal(0,.16,X.shape)+((tone-.5)*.55)[:,None]*np.array((1.,0,.15))); d=unit(d-N*(d*N).sum(1,keepdims=True))
    L=np.where(mus,rng.uniform(.75,1.05,len(X))*c["moustache"],rng.uniform(.70,1.1,len(X))*c["length"]*np.interp(z,(-.13,-.095,-.055,-.02,.02),(1.05,1.15,.80,.45,.25)))*(.45+.55*m); n=c.get("points",12); t=np.linspace(0,1,n)[None,:,None]; lift=np.where(mus,.30,.42+.25*chin)[:,None,None]
    V=X[:,None]-N[:,None]*.0004+L[:,None,None]*(d[:,None]*(t-.10*t*t)+N[:,None]*lift*(t-.62*t*t)+np.array((0,0,-1.))*.16*t*t)
    # tufts: hairs lean towards a neighbour, more at the tip
    q=rng.permutation(len(X))[:max(8,len(X)//c.get("tuft",11))]; from mathutils.kdtree import KDTree; kd=KDTree(len(q)); [kd.insert(Vector(X[i].tolist()),int(i)) for i in q]; kd.balance(); par=np.array([kd.find(Vector(a.tolist()))[1] for a in X]); w=(sst(np.linspace(0,1,n),.15,1.)*c.get("clump",.55))[None,:,None]; V=V*(1-w)+(V[par]+rng.normal(0,.00035,(len(X),1,3)))*w
    cu=c.get("curl",.0009); V+=cu*np.stack([np.sin(t[...,0]*7+X[:,:1]*900+tone[:,None]*6),np.cos(t[...,0]*6+X[:,2:3]*800),np.sin(t[...,0]*8+X[:,1:2]*700)],2)*sst(t,.1,1.)*L[:,None,None]/.010
    for r in range(2):
        for i in range(len(V)):
            for j in range(1,n,1 if r else 2):
                f=H.hb.find_nearest(Vector(V[i,j].tolist()),.012)
                if f[0] is not None:
                    sd=(Vector(V[i,j].tolist())-f[0]).dot(f[1]); w_=.00025*min(j,4)
                    if sd<w_: V[i,j]+=np.array(f[1])*(w_-sd)
    M=st.hair_material(f"{K} beard",{**c["look"]}); st.curves(f"{K} | beard hairs",root,col,V,(c["radius_mm"]*np.linspace(1,.30,n)**.8)[None]*rng.uniform(.8,1.15,(len(V),1)),M,W,U)
    return mask(P)*(P[:,1]<.085)*c["skin_shadow"],len(V)


