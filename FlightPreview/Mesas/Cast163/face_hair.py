# Brows and lashes as single strands for people whose head hair is covered (the brow and lash part of Cast162/strands2.py, unchanged in method).
import math, numpy as np
from mathutils import Vector
def build(K,root,col,cf,H,part,get,loc,W,U,gd,st,D):
    c=dict(flyaways=0,baby_hairs=0)|cf["strand"]; sst,unit=gd.sst,gd.unit; curves,hair_material=st.curves,st.hair_material; rng=np.random.default_rng(cf["seed"]); tag=lambda s:f"{K} | {s}"
    # brows
    old=D.collections["HAIR_OLD"]
    for k_ in [q for q in("brows","lashes") if q in part]: o=part[k_]; col.objects.unlink(o); old.objects.link(o); o.hide_render=True; o.name="HAIR_OLD "+o.name.replace(" | "," ")
    def face(x,z):
        h=H.hb.ray_cast(Vector((x,-.2,z)),Vector((0,1,0)),.3); return (np.array(h[0]),np.array(h[1])) if h[0] is not None else (np.array((x,-.03,z)),np.array((0,-1.,0)))
    M3=hair_material(f"{K} brows",{**c,"melanin":c["brow_melanin"],"tip_lighter":.05,"redness":c["redness"]-.12,"dust":0.,"roughness":.36}); BX=(.0100,.0220,.0400,.0535); BZ=cf["brow_height"]; nb=c["brow_hairs"]; Q=[]; RR=[]
    for g in(1,-1):
        for _ in range(nb):
            a=rng.random()**.92; bt=c.get("brow_thick",1.); x=.0100+.0435*a; hw=np.interp(a,(0,.12,.35,.7,1),(.0026,.0042,.0040,.0025,.0008)); v=np.clip(rng.normal(0,.52),-1.15,1.15); z=np.interp(x,BX,BZ)+v*hw*bt; p,nn=face(g*x,z); up=np.interp(a,(0,.10,.30,.65,1),(1.5,1.05,.42,.02,-.35))-v*np.interp(a,(0,.15,.5,1),(.05,.45,.55,.25)); d=np.array((g*np.interp(a,(0,.1,.3,1),(.28,.65,1,1)),0,up))+rng.normal(0,.11,3); d=unit(d-nn*(d@nn)); L_=rng.uniform(.0060,.0098)*np.interp(a,(0,.12,.6,1),(.72,1,.95,.62)); s_=np.linspace(0,1,8)[:,None]; bend=unit(np.array((g*1.,0,-.10))-nn*(np.array((g*1.,0,-.10))@nn)); q_=p-nn*.0003+L_*(d*(s_-.22*s_**2)+bend*.22*s_**2)+nn*L_*(.16*s_-.13*s_**2)
            for e in range(1,8):
                f_=H.hb.find_nearest(Vector(q_[e].tolist()),.01)
                if f_[0] is not None: sd=(Vector(q_[e].tolist())-f_[0]).dot(f_[1]); q_[e]+=np.array(f_[1])*max(0,.00022*min(e,3)-sd)
            Q.append(q_)
    curves(tag("brow hairs"),root,col,np.array(Q),(c.get("brow_radius",.036)*np.linspace(1,.25,8))[None]*rng.uniform(.75,1.1,(len(Q),1)),M3,W,U)
    # lashes, rooted on the edge of the lids and gathered in small groups
    lm=loc(get(part["lashes"])); par=np.arange(len(lm))
    def find(a):
        while par[a]!=a: a=par[a]
        return a
    for e in part["lashes"].data.edges: par[find(e.vertices[0])]=find(e.vertices[1])
    ids=np.array([find(a) for a in range(len(lm))]); A=[]; ra=[]
    isl=[lm[ids==k_] for k_ in np.unique(ids)]; print("LASH islands",[(len(q),*(q.mean(0)*1000).round(1)) for q in isl],flush=True)
    for q in isl:          # the upper lid is the higher island of each eye, whatever the shape of the lids
        g=np.sign(q[:,0].mean()); up=q[:,2].mean()>=max(o_[:,2].mean() for o_ in isl if np.sign(o_[:,0].mean())==g)-1e-6; ax=np.abs(q[:,0]); w_=np.ptp(ax); lim=(ax.min()+w_*(.05 if up else .10),ax.max()-w_*(.10 if up else .14)); xs=np.linspace(*lim,13); edge=[]
        for x in xs: near=q[np.abs(ax-x)<.0016]; near=near if len(near) else q[np.argsort(np.abs(ax-x))[:3]]; edge.append(near[np.argmax(near[:,1])])
        edge=gd.blur(np.array(edge),1); num=c["upper_lashes"] if up else c["lower_lashes"]; al=np.sort(np.clip((np.arange(num)+rng.uniform(-.45,.45,num))/num,0,1)) if up else np.sort(rng.uniform(.12,1,num)); grp=np.floor(al*num/rng.choice((3.4,4.2))); 
        for z_,b_ in enumerate(al):
            rt_=np.array([np.interp(b_,np.linspace(0,1,13),edge[:,q_]) for q_ in range(3)])+rng.normal(0,.00018,3); gc=al[grp==grp[z_]].mean(); fan=(b_*.35+gc*.65-.38)*1.15+rng.normal(0,.05); s_=np.linspace(0,1,10)[:,None]
            if up: L_=rng.uniform(.0078,.0112)*np.interp(b_,(0,.2,.75,1),(.62,.88,1.02,.86)); v_=rt_+L_*(np.array((0,-1.,0))*(.86*s_-.22*s_**2)+np.array((0,0,1.))*(-.10*s_+.72*s_**2)+np.array((g*fan,0,0))*(.55*s_+.35*s_**2))
            else: L_=rng.uniform(.0042,.0068)*np.interp(b_,(0,.3,.8,1),(.6,.9,1,.8)); v_=rt_+L_*(np.array((0,-1.,0))*(.72*s_-.10*s_**2)+np.array((0,0,-1.))*(.62*s_-.22*s_**2)+np.array((g*fan,0,0))*(.55*s_+.25*s_**2))
            v_=rt_+(v_-rt_)*c.get("lash_scale",1.)
            for q_ in range(1,10):          # no lash runs under the skin of the lid
                h_=H.hb.find_nearest(Vector(v_[q_].tolist())); d_=(Vector(v_[q_].tolist())-h_[0]).dot(h_[1]) if h_[0] is not None else 1.; v_[q_]+=np.array(h_[1])*max(.00012+.00004*q_-d_,0) if h_[0] is not None else 0
            A.append(v_); ra.append(.050 if up else .032)
    M4=hair_material(f"{K} lashes",{**c,"melanin":c["lash_melanin"],"tip_lighter":0.,"redness":.12,"random_color":.02,"dust":0.,"roughness":.34}); curves(tag("lash hairs"),root,col,np.array(A),np.array(ra)[:,None]*np.linspace(1,.18,10)[None]**.8,M4,W,U); print("FINE flyaways",c["flyaways"],"baby hairs",c["baby_hairs"],"brow hairs",len(Q),"lashes",len(A),flush=True)
