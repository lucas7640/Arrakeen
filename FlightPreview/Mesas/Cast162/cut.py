# Garments that are cut close to the body: made on the relaxed A-pose, then the body moves into its stance and the cloth follows.
# blender -b --factory-startup BODY.blend --python cut.py -- OUT.npz Who garment
import bpy, sys, os, math, numpy as np
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); import kit as K; from kit import *; from people import PEOPLE
OUT,WHO,G=sys.argv[sys.argv.index("--")+1:][:3]; S=PEOPLE[WHO]; b=D.objects["body"]; rig=D.objects["rig"]; EF=S.get("frames",40); sc.frame_set(1)
bi=b.vertex_groups["body"].index; vg={g.index:g.name for g in b.vertex_groups}; bones={x.name for x in rig.data.bones}; rest=co(b); inb=np.array([any(g.group==bi for g in v.groups) for v in b.data.vertices])
dom=np.array([max(((g.weight,vg[g.group]) for g in v.groups if vg[g.group] in bones),default=(0,""))[1] for v in b.data.vertices])
H=lambda n:np.array(rig.data.bones[n].head_local); Tl=lambda n:np.array(rig.data.bones[n].tail_local)
def along(p,a,c): t=(p-a)@(c-a)/((c-a)@(c-a)); return t,np.linalg.norm(p-a-np.clip(t,0,1)[:,None]*(c-a),axis=1)
def fore(p): g=np.sign(p[:,0]); t=np.zeros(len(p)); r=np.ones(len(p)); [(lambda q,m:(t.__setitem__(m,q[0][m]),r.__setitem__(m,q[1][m])))(along(p,H("lowerarm"+s),H("hand"+s)),g==v) for v,s in((1,"_l"),(-1,"_r"))]; return t,r
def shin(p): g=np.sign(p[:,0]); t=np.zeros(len(p)); r=np.ones(len(p)); [(lambda q,m:(t.__setitem__(m,q[0][m]),r.__setitem__(m,q[1][m])))(along(p,H("calf"+s),H("foot"+s)),g==v) for v,s in((1,"_l"),(-1,"_r"))]; return t,r
# the body itself, as the thing the cloth lies on
c=b.copy(); c.data=b.data.copy(); c.name="collider"; sc.collection.objects.link(c); drop(c,~inb|np.isin(dom,("head",))); [c.modifiers.remove(m) for m in list(c.modifiers) if m.type!="ARMATURE"]; collide(c,.003,10)
HK=H("neck_01"); hipz=H("thigh_l")[2]; W=S["cut"][G]
def shell(keep,smooth,off,vox):
    """closed copy of a part of the body, evened out, let out by off (metres) and given an even cloth grid"""
    o=b.copy(); o.data=b.data.copy(); o.name=G; sc.collection.objects.link(o); o.modifiers.clear(); [o.vertex_groups.remove(g) for g in list(o.vertex_groups)]; drop(o,~(inb&keep)); bm=bmesh.new(); bm.from_mesh(o.data); bmesh.ops.holes_fill(bm,edges=[e for e in bm.edges if e.is_boundary]); bmesh.ops.triangulate(bm,faces=[f for f in bm.faces if len(f.verts)>4]); bmesh.ops.subdivide_edges(bm,edges=[e for e in bm.edges if e.calc_length()>.02],cuts=1,use_grid_fill=True); bmesh.ops.triangulate(bm,faces=[f for f in bm.faces if len(f.verts)>4]); bmesh.ops.recalc_face_normals(bm,faces=bm.faces); bm.to_mesh(o.data); bm.free()
    p=co(o); p=relax(p,edges(o),smooth,(1-.85*sst(np.abs(p[:,0]),.20,.28)) if G in("coat","shirt") else 1.); put(o,p); n=normals(o); p=co(o); put(o,p+n*off(p)[:,None]); voxel(o,vox); put(o,relax(co(o),edges(o),4)); return o
def airy(o,off):
    """even room between cloth and body everywhere before the cloth starts to move"""
    e=edges(o); p=co(o); q=p.copy()
    for r in range(6):
        g=off(p); q=p.copy()
        for i in range(len(p)):
            h=BT.find_nearest(Vector(p[i].tolist()),.08)
            if h[0] is None: continue
            d=(Vector(p[i].tolist())-h[0]).dot(h[1])
            if d<g[i]*.85: q[i]+=np.array(h[1])*(g[i]*.95-d)
        p=relax(q,e,2,1.,.4) if r<5 else q
    put(o,p)
src=(b,np.nonzero(inb&~np.isin(dom,("head",)))[0]); BT=tree((rest,[tuple(f.vertices) for f in b.data.polygons if all(inb[i] for i in f.vertices)]))
if G in("coat","shirt"):
    keep=~np.isin(dom,("head",""))&~np.char.startswith(dom.astype(str),"hand")&~np.array([d[:5] in("index","middl","ring_","pinky","thumb","calf_","foot_","ball_") for d in dom])&(rest[:,2]>hipz-.10)&(rest[:,2]<HK[2]+.045)
    def off(p): a=sst(np.abs(p[:,0]),.20,.27); return W["torso"]*(1-a)+W["sleeve"]*a
    o=shell(keep,W.get("smooth",14),off,W.get("voxel",.0075)); airy(o,off); p=co(o); t,r=fore(p); ax=unit(H("head")-HK); nr=lambda p:np.linalg.norm((p-HK)-np.outer((p-HK)@ax,ax),axis=1); neck=(nr(p)<W.get("neck",.080))&((p-HK)@ax>np.where(p[:,1]<HK[1],-.12,-.004-.6*np.clip(p[:,1]-HK[1],0,.1))); drop(o,neck|(p[:,2]<W["bottom"])|((t>W["cuff"])&(r<.11)&(np.abs(p[:,0])>.3)))
    p=co(o); t,r=fore(p); arm=(r<.11)&(np.abs(p[:,0])>.3); dn=np.where((p-HK)@ax>np.where(p[:,1]<HK[1],-.13,-.045),nr(p)-W.get("neck",.080),9); pin=np.maximum.reduce([1-sst(p[:,2],W["bottom"]+.030,W["bottom"]+.055),1-sst(dn,.012,.032),np.where(arm,sst(t,W["cuff"]-.14,W["cuff"]-.05),0)]); a=sst(np.abs(p[:,0]),.24,.30); shr=-(W["ease"][0]*(1-a)+W["ease"][1]*a)
elif G=="trousers":
    keep=np.isin(dom,("pelvis","spine_01","thigh_l","thigh_r","calf_l","calf_r"))&(rest[:,2]<hipz+.16)&(rest[:,2]>.10); o=shell(keep,W.get("smooth",10),lambda p:np.full(len(p),W["off"]),W.get("voxel",.0075)); p=co(o)
    flat=np.exp(-(p[:,0]/.075)**4)*sst(p[:,2],hipz-.16,hipz-.09)*(1-sst(p[:,2],hipz+.06,hipz+.12)); put(o,relax(p,edges(o),160,flat)); clear(o,BT,W["off"]*.5,flat<.3); p=co(o); drop(o,(p[:,2]>W["top"])|(p[:,2]<W["hem"])); p=co(o); pin=np.maximum(sst(p[:,2],W["top"]-.05,W["top"]-.03),1-sst(p[:,2],W["hem"]+.015,W["hem"]+.045)); shr=np.full(len(p),-W["ease"])
R0=co(o); weights(o,src); E0=edges(o); SK=getattr(K,W["stuff"])
rng=np.random.default_rng(5)
if W.get("fit"):          # close-fitting layer: goes along with the body, no simulation
    sc.frame_set(EF); p_,_=posed(o); o.modifiers.clear(); put(o,p_)
else: sim(o,EF-1+W.get("settle",30),SK,np.maximum(pin,W.get("lead",.72)),hold=EF-1,quality=W.get("quality",8),dist=.004,shrink=shr,self_=W.get("self",0.),log=WHO)
bv,bf=posed(c); BT2=tree((bv,bf)); n=clear(o,BT2,W.get("gap",.004),e=E0,rounds=3 if W.get("fit") else 2); p=relax(co(o),E0,1,1.,.35); f=faces(o)
np.savez(OUT,v=p,rest=R0,f=np.array([q for q in f if len(q)==4]),f3=np.array([q for q in f if len(q)==3]).reshape(-1,3),pin=pin); print("CUT",WHO,G,len(p),"points, pushed out",n,flush=True)
