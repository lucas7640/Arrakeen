# Tailoring kit: garments cut from the body, draped by a real cloth simulation, and hard pieces that sit on the finished cloth. Metres.
import bpy, bmesh, math, os, sys, time, numpy as np
from mathutils import Vector, Matrix
from mathutils.bvhtree import BVHTree
from mathutils.kdtree import KDTree
D=bpy.data; sc=bpy.context.scene
def sst(x,a,b): t=np.clip((np.asarray(x,float)-a)/(b-a),0,1); return t*t*(3-2*t)
unit=lambda v: v/np.maximum(np.linalg.norm(v,axis=-1,keepdims=True),1e-9)
def blur(a,n,ax=0,wrap=False):
    for _ in range(n):
        if wrap: a=(np.roll(a,1,ax)+2*a+np.roll(a,-1,ax))/4
        else: p=np.concatenate([a.take([0],ax),a,a.take([-1],ax)],ax); m=p.shape[ax]; a=(p.take(range(0,m-2),ax)+2*p.take(range(1,m-1),ax)+p.take(range(2,m),ax))/4
    return a
def look(R,i,j):
    m,n=R.shape[:2]; i=np.clip(i,0,m-1.001); j=np.clip(j,0,n-1.001); a,b=i.astype(int),j.astype(int); u,v=i-a,j-b
    if R.ndim==3: u,v=u[...,None],v[...,None]
    return R[a,b]*(1-u)*(1-v)+R[a+1,b]*u*(1-v)+R[a,b+1]*(1-u)*v+R[a+1,b+1]*u*v
# ---------------------------------------------------------------- meshes
def co(o): a=np.empty(len(o.data.vertices)*3,"f"); o.data.vertices.foreach_get("co",a); return a.reshape(-1,3).astype(float)
def put(o,p): o.data.vertices.foreach_set("co",np.asarray(p,"f").ravel()); o.data.update()
def faces(o): return [tuple(q.vertices) for q in o.data.polygons]
def posed(o):
    ev=o.evaluated_get(bpy.context.evaluated_depsgraph_get()); me=ev.to_mesh(); a=np.empty(len(me.vertices)*3,"f"); me.vertices.foreach_get("co",a); f=[tuple(q.vertices) for q in me.polygons]; ev.to_mesh_clear(); return a.reshape(-1,3).astype(float),f
def tree(*pairs):
    V=[];F=[];n=0
    for v,f in pairs: V.append(v); F+=[tuple(i+n for i in q) for q in f]; n+=len(v)
    return BVHTree.FromPolygons(np.concatenate(V).tolist(),F)
of=lambda *obs: tree(*[(co(o),faces(o)) for o in obs])
def mesh(name,V,F,mat=None,smooth=True):
    me=D.meshes.new(name); me.from_pydata(np.asarray(V,float).tolist(),[],[tuple(map(int,f)) for f in F]); me.update(); o=D.objects.new(name,me); sc.collection.objects.link(o)
    if mat: me.materials.append(mat)
    if smooth: me.polygons.foreach_set("use_smooth",np.ones(len(me.polygons),bool))
    return o
def gridf(m,n,wrap=False):
    j=np.arange(n if wrap else n-1); i=np.arange(m-1)[:,None]; a=i*n+j; b=i*n+(j+1)%n; return np.stack([a,b,b+n,a+n],-1).reshape(-1,4)
def grid(name,P,mat=None,wrap=False,flip=False):
    m,n,_=P.shape; F=gridf(m,n,wrap); F=F[:,::-1] if flip else F; return mesh(name,P.reshape(-1,3),F,mat)
def attr(o,name,v,kind="FLOAT"): a=o.data.attributes.get(name) or o.data.attributes.new(name,kind,"POINT"); a.data.foreach_set("value" if kind!="FLOAT_VECTOR" else "vector",np.asarray(v,"f").ravel())
def setrest(o,rest):
    """where every point lay on the flat (or uncut) cloth, and which way the cloth faced there"""
    r=np.asarray(rest,float).reshape(-1,3); attr(o,"rest",r,"FLOAT_VECTOR")
    if np.ptp(r[:,2])<1e-6: n=np.tile((0,0,1.),(len(r),1))
    else: p=co(o); put(o,r); n=normals(o); put(o,p)
    attr(o,"rn",n,"FLOAT_VECTOR")
def edges(o): e=np.empty(len(o.data.edges)*2,"i"); o.data.edges.foreach_get("vertices",e); return e.reshape(-1,2)
def relax(p,e,k,w=1.,f=.6):
    n=len(p); dg=np.maximum(np.bincount(e.ravel(),minlength=n),1); w=np.broadcast_to(np.asarray(w,float),(n,))[:,None]
    for _ in range(k): a=np.stack([np.bincount(e[:,0],p[e[:,1],i],n)+np.bincount(e[:,1],p[e[:,0],i],n) for i in range(3)],1)/dg[:,None]; p=p+w*f*(a-p)
    return p
def field(v,e,k,f=.6):
    n=len(v); dg=np.maximum(np.bincount(e.ravel(),minlength=n),1)
    for _ in range(k): a=(np.bincount(e[:,0],v[e[:,1]],n)+np.bincount(e[:,1],v[e[:,0]],n))/dg; v=v+f*(a-v)
    return v
def normals(o): o.data.update(); a=np.empty(len(o.data.vertices)*3,"f"); o.data.vertices.foreach_get("normal",a); return a.reshape(-1,3).astype(float)
def drop(o,bad):
    b=bmesh.new(); b.from_mesh(o.data); b.verts.ensure_lookup_table(); bmesh.ops.delete(b,geom=[b.verts[int(i)] for i in np.nonzero(bad)[0]],context="VERTS"); b.to_mesh(o.data); b.free(); o.data.update()
def active(o): bpy.ops.object.select_all(action="DESELECT"); o.select_set(True); bpy.context.view_layer.objects.active=o
def bake(o):
    """keep the shape that the modifiers give now"""
    me=D.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get()),preserve_all_data_layers=True,depsgraph=bpy.context.evaluated_depsgraph_get()); o.modifiers.clear(); o.data=me; me.polygons.foreach_set("use_smooth",np.ones(len(me.polygons),bool)); return o
def voxel(o,s):
    o.data.remesh_voxel_size=s; o.data.remesh_voxel_adaptivity=0; active(o); bpy.ops.object.voxel_remesh(); o.data.polygons.foreach_set("use_smooth",np.ones(len(o.data.polygons),bool)); return o
def sub(o,n=1): m=o.modifiers.new("s","SUBSURF"); m.levels=m.render_levels=n; return bake(o)
def thick(o,t,offset=-1.,lining=None,rim=None):
    m=o.modifiers.new("t","SOLIDIFY"); m.thickness=t; m.offset=offset; m.use_even_offset=False; m.use_quality_normals=True
    if lining: o.data.materials.append(lining); m.material_offset=len(o.data.materials)-1; m.material_offset_rim=(m.material_offset if rim is None else rim)
    return bake(o)
def tube(name,pts,r,mat,closed=False,seg=10,flat=1.,nrm=None):
    """round cord along points; flat<1 presses it, nrm gives the surface normal at each point"""
    P=np.asarray(pts,float); n=len(P); T=unit(np.roll(P,-1,0)-np.roll(P,1,0)) if closed else unit(np.gradient(P,axis=0)); N=np.zeros_like(P); a=np.array((0,0,1.)) if abs(T[0,2])<.9 else np.array((1.,0,0)); v=unit(a-T[0]*(a@T[0]))
    for i in range(n): v=unit(v-T[i]*(v@T[i])); N[i]=v
    if nrm is not None: N=unit(nrm-T*(nrm*T).sum(1,keepdims=True))
    B=np.cross(T,N); th=np.arange(seg)/seg*2*math.pi; r=np.broadcast_to(np.asarray(r,float),(n,))[:,None,None]; Q=P[:,None]+r*(np.cos(th)[None,:,None]*N[:,None]*flat+np.sin(th)[None,:,None]*B[:,None]); F=gridf(n,seg,True)
    if closed: i=(n-1)*seg; j=np.arange(seg); F=np.concatenate([F,np.stack([i+j,i+(j+1)%seg,(j+1)%seg,j],-1)])
    o=mesh(name,Q.reshape(-1,3),F,mat)
    if not closed: b=bmesh.new(); b.from_mesh(o.data); bmesh.ops.holes_fill(b,edges=[e for e in b.edges if e.is_boundary]); b.to_mesh(o.data); b.free()
    return o
def resample(P,step,closed=False):
    P=np.asarray(P,float); P=np.concatenate([P,P[:1]]) if closed else P; d=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))]; n=max(4,int(d[-1]/step)); t=np.linspace(0,d[-1],n+(1 if closed else 0)); q=np.stack([np.interp(t,d,P[:,i]) for i in range(3)],1); return q[:-1] if closed else q
def loops(o):
    """open edges of a mesh as ordered point lists, longest first"""
    b=bmesh.new(); b.from_mesh(o.data); left={e for e in b.edges if e.is_boundary}; out=[]
    while left:
        e=left.pop(); a,z=e.verts; c=[a.index,z.index]; cur=z
        while True:
            nx=next((q for q in cur.link_edges if q in left),None)
            if nx is None: break
            left.discard(nx); cur=nx.other_vert(cur); c.append(cur.index)
        out.append(np.array(c))
    b.free(); return sorted(out,key=lambda c:-len(c))
# ---------------------------------------------------------------- skinning and simulation
def weights(o,src,k=5):
    """bone weights from the nearest places of the body"""
    b,idx=src; rest=np.array([b.data.vertices[int(i)].co[:] for i in idx]); kd=KDTree(len(rest)); [kd.insert(Vector(x),i) for i,x in enumerate(rest.tolist())]; kd.balance(); names={g.index:g.name for g in b.vertex_groups}; bones={x.name for x in D.objects["rig"].data.bones}; W={}
    own=[{names[g.group]:g.weight for g in b.data.vertices[int(i)].groups if names[g.group] in bones} for i in idx]
    for i,p in enumerate(co(o).tolist()):
        q=kd.find_n(Vector(p),k); s=sum(1/(d+.003) for _,_,d in q)
        for _,j,d in q:
            for n,w in own[j].items(): W.setdefault(n,{}); W[n][i]=W[n].get(i,0)+w/(d+.003)/s
    for n,t in W.items():
        g=o.vertex_groups.get(n) or o.vertex_groups.new(name=n)
        for i,w in t.items():
            if w>.004: g.add([i],float(w),"REPLACE")
    if not o.modifiers.get("rig"): m=o.modifiers.new("rig","ARMATURE"); m.object=D.objects["rig"]
    return o
def group(o,name,w):
    g=o.vertex_groups.get(name) or o.vertex_groups.new(name=name)
    for i,v in enumerate(np.asarray(w,float)):
        if v>.001: g.add([i],float(min(1,v)),"REPLACE")
def collide(o,out=.004,friction=12,on=True):
    m=o.modifiers.get("hit")
    if not on:
        if m: o.modifiers.remove(m)
        return
    if not m: o.modifiers.new("hit","COLLISION")
    c=o.collision; c.thickness_outer=out; c.thickness_inner=.03; c.cloth_friction=friction; c.damping=.4; c.use_culling=False
WOOL=dict(mass=.36,tension=26,shear=10,bend=.5,damp=8,air=1.2); SILK=dict(mass=.22,tension=14,shear=5,bend=.12,damp=4,air=1.); LINEN=dict(mass=.28,tension=18,shear=7,bend=.55,damp=6,air=1.1); LEATHER=dict(mass=.55,tension=40,shear=25,bend=6.,damp=12,air=1.)
def sim(o,frames,stuff,pin,first=1,hold=0,quality=8,dist=.004,shrink=None,self_=0.,gravity=1.,log=""):
    """run the cloth from frame `first`, keep the last frame"""
    t0=time.time(); group(o,"pin",pin); m=o.modifiers.new("cloth","CLOTH"); s=m.settings; s.quality=quality; s.mass=stuff["mass"]; s.tension_stiffness=s.compression_stiffness=stuff["tension"]; s.shear_stiffness=stuff["shear"]; s.bending_stiffness=stuff["bend"]; s.tension_damping=s.compression_damping=stuff["damp"]; s.shear_damping=stuff["damp"]*.6; s.bending_damping=.5; s.air_damping=stuff["air"]; s.vertex_group_mass="pin"; s.pin_stiffness=1.
    if hold:          # while the body moves the whole garment is led along, then it is let go and settles
        for f_,v_ in((first,12.),(first+hold,12.),(first+hold+5,0.)): s.pin_stiffness=v_; s.keyframe_insert("pin_stiffness",frame=f_)
    s.effector_weights.gravity=gravity
    if shrink is not None:
        if np.ndim(shrink): lo,hi=float(np.min(shrink)),float(np.max(shrink)); group(o,"shr",(np.asarray(shrink)-lo)/max(hi-lo,1e-6)); s.vertex_group_shrink="shr"; s.shrink_min,s.shrink_max=lo,hi
        else: s.shrink_min=shrink
    c=m.collision_settings; c.use_collision=True; c.distance_min=dist; c.collision_quality=4; c.damping=.3
    if self_: c.use_self_collision=True; c.self_distance_min=self_; c.self_friction=6
    m.point_cache.frame_start=first; m.point_cache.frame_end=first+frames; last=None
    for f in range(first,first+frames+1): sc.frame_set(f)
    p,_=posed(o); ok=np.isfinite(p).all(1); e=edges(o); a,b=co(o),p; l0=np.linalg.norm(a[e[:,0]]-a[e[:,1]],axis=1); l1=np.linalg.norm(b[e[:,0]]-b[e[:,1]],axis=1); st=l1/np.maximum(l0,1e-6)
    print("CLOTH",o.name,log,len(p),"points",frames,"frames",round(time.time()-t0,1),"s | bad",int((~ok).sum()),"| stretch p1-p50-p99",np.percentile(st,(1,50,99)).round(3).tolist(),flush=True)
    for q in list(o.modifiers): o.modifiers.remove(q)
    put(o,p); return o
def clear(o,T,gap,only=None,rounds=2,e=None):
    """push the few points that still lie under another surface back outside it"""
    p=co(o); n=0; ix=np.arange(len(p)) if only is None else np.nonzero(only)[0]
    for r in range(rounds):
        for i in ix:
            h=T.find_nearest(Vector(p[i].tolist()),.06)
            if h[0] is None: continue
            d=(Vector(p[i].tolist())-h[0]).dot(h[1])
            if d<gap: p[i]+=np.array(h[1])*(gap-d); n+=r==0
        if e is not None and r<rounds-1: w=np.zeros(len(p)); w[ix]=1; p=relax(p,e,2,w,.4)
    put(o,p); return n
def under(o,T,gap,reach=.05,only=None):
    """tuck a piece in below a covering surface"""
    p=co(o); n=0
    for i in range(len(p)) if only is None else np.nonzero(only)[0]:
        h=T.find_nearest(Vector(p[i].tolist()),reach)
        if h[0] is None: continue
        d=(Vector(p[i].tolist())-h[0]).dot(h[1])
        if d>-gap: p[i]-=np.array(h[1])*(d+gap); n+=1
    put(o,p); return n
# ---------------------------------------------------------------- shells round a limb: polar profile of what is there, for cuffs, boots, belts, collars
class Limb:
    """places on a bent line (points c), with a ray profile round it"""
    def __init__(s,T,line,rmax,nt=80,nf=96,ref=(0,-1.,0),smooth=2,hull=1):
        L=np.asarray(line,float); d=np.r_[0,np.cumsum(np.linalg.norm(np.diff(L,axis=0),axis=1))]; s.len=d[-1]; s.t=np.linspace(0,s.len,nt); C=np.stack([np.interp(s.t,d,L[:,i]) for i in range(3)],1); C=np.concatenate([C[:1],blur(C,6)[1:-1],C[-1:]]) if len(L)>2 else C; A=unit(np.gradient(C,axis=0)); A=blur(A,6) if len(L)>2 else A; A=unit(A); r=np.asarray(ref,float); X=unit(r-A*(A@r)[:,None]); Y=np.cross(A,X); s.C,s.A,s.X,s.Y=C,A,X,Y; R=np.full((nt,nf+1),np.nan); s.nt,s.nf=nt,nf
        for i in range(nt):
            for j in range(nf):
                f=j/nf*2*math.pi; e=X[i]*math.cos(f)+Y[i]*math.sin(f); h=T.ray_cast(Vector((C[i]+e*rmax).tolist()),Vector((-e).tolist()),rmax)
                if h[0] is not None: R[i,j]=rmax-h[3]
        R[:,-1]=R[:,0]; md=np.array([np.nanmedian(q) if (~np.isnan(q)).any() else np.nan for q in R]); ok=~np.isnan(md); md=np.interp(np.arange(nt),np.arange(nt)[ok],md[ok]); R=np.where(np.isnan(R),md[:,None],R); s.raw=R.copy()
        for _ in range(hull): q=np.concatenate([R[:,-2:-1],R,R[:,1:2]],1); q=np.concatenate([q[:1],q,q[-1:]]); R=np.max([q[1+a:1+a+nt,1+b:1+b+nf+1] for a in(-1,0,1) for b in(-1,0,1)],0)
        s.R=s.soft(R,smooth)
    def soft(s,R,n): R=blur(R,n,0); q=blur(R[:,:-1],n,1,True); return np.concatenate([q,q[:,:1]],1)
    def at(s,t,f,h=0.):
        """point at distance t along the line, angle f, height h over the profile"""
        t=np.asarray(t,float); f=np.asarray(f,float); i=t/s.len*(s.nt-1); j=np.mod(f,2*math.pi)/(2*math.pi)*s.nf; r=look(s.R,i,j)+h; I=np.clip(i,0,s.nt-1.001); a=I.astype(int); u=(I-a)[...,None]; mix=lambda Q:Q[a]*(1-u)+Q[a+1]*u; over=(t-np.clip(t,0,s.len))[...,None]; return mix(s.C)+mix(s.A)*over+unit(mix(s.X))*(r*np.cos(f))[...,None]+unit(mix(s.Y))*(r*np.sin(f))[...,None]
def band(name,L,t0,t1,h,mat,m=40,n=240,f0=0.,f1=2*math.pi):
    """a shell on a limb: h(t,f) is the height over the profile in metres"""
    T,F=np.meshgrid(np.linspace(t0,t1,m),np.linspace(f0,f1,n,endpoint=f1-f0<2*math.pi-1e-6),indexing="ij"); H=h(T,F) if callable(h) else np.full(T.shape,h); return grid(name,L.at(T,F,H),mat,wrap=f1-f0>2*math.pi-1e-6),T,F
def closed_band(name,L,t0,t1,h,t,mat,m=40,n=240,round_=.003):
    """a band with real thickness and rounded lips, open inside"""
    a=np.linspace(0,1,m); T=np.concatenate([[t0+round_*.0],t0+(t1-t0)*a,[t1]]); s=np.linspace(0,math.pi,7); prof=[(t0-math.sin(x)*t/2*.9,(-math.cos(x)*.5-.5)*t+0) for x in s[:-1]]+[(t0+(t1-t0)*x,0) for x in a]+[(t1+math.sin(x)*t/2*.9,(math.cos(x)*.5-.5)*t) for x in s[1:]]; T=np.array([q[0] for q in prof]); K=np.array([q[1] for q in prof]); F=np.arange(n)/n*2*math.pi; TT,FF=np.meshgrid(T,F,indexing="ij"); H=(h(np.clip(TT,t0,t1),FF) if callable(h) else h)+K[:,None]; return grid(name,L.at(TT,FF,H),mat,wrap=True)
