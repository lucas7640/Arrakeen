# Dresses one person: the shared stillsuit fitted to the body, loose cloth by simulation, wraps, masks and the things they carry.
# blender -b --factory-startup BODY.blend --python run.py -- dress.py WORKDIR Who OUT.blend
from loose import *; from people import PEOPLE
WD,WHO,OUT=sys.argv[sys.argv.index("--")+1:][:3]; S=PEOPLE[WHO]; B=Body(S,WD); nk=B.BP("neck_01"); NZ=float(nk[2]); LO=B.lo; T_=B.tall; FINAL=[]; PR=np.load(f"{WD}/props_p.npz"),np.load(f"{WD}/props_f.npz")
def out(*o):
    for x in o: FINAL.extend(x if isinstance(x,list) else [x])
    return o[0]
# ---------------------------------------------------------------- stuffs, muted and dusty
def cloth(n,rgb,**k): return C.fabric(f"{WHO} | {n}",rgb,**(dict(thread=.0015,rough=.92,dust=.50,spread=.17,lo=.60)|k))
def metal(n,rgb,rough=.42):
    s=C.Mat(f"{WHO} | {n}"); tc=s.N("ShaderNodeTexCoord"); r=tc.outputs["Object"]; q=s.noise(r,40.,8,.7); s.bump(s.noise(r,300.,4),.0002,.4); return s.done(s.worn(rgb,.42,1.6,.2,r),s.step(q,.3,.7,rough-.10,rough+.16),1.,0.,.5)
def carapace(rgb):
    s=C.Mat(f"{WHO} | stillsuit shell"); r=s.attr("rest",True); t=s.attr("tone"); rp=s.N("ShaderNodeValToRGB"); s.L(t,rp.inputs[0]); cr=rp.color_ramp; c=np.array(rgb); pts=[(0,tuple(c*.11)),(.42,tuple(c*.46)),(.75,tuple(c)),(1,tuple(c*1.55))]
    while len(cr.elements)<len(pts): cr.elements.new(.5)
    for e,(x,g) in zip(cr.elements,pts): e.position=x
    for e,(x,g) in zip(cr.elements,pts): e.color=(*g,1)
    v=s.N("ShaderNodeTexVoronoi",feature="DISTANCE_TO_EDGE"); v.inputs["Scale"].default_value=620; s.L(r,v.inputs["Vector"]); s.bump(s.noise(r,70.,6,.62),.0008,.35); s.bump(s.step(v.outputs[0],0,.12),.00022,.5); n=s.noise(r,26.,8,.68); f=s.math("MULTIPLY",s.attr("dust"),s.step(s.noise(r,15.,6,.7),.38,.70,.20,1.)); return s.done(s.mix(s.math("MULTIPLY",f,.42),s.worn(rp.outputs[0],.60,1.45,.16,r),C.DUST),s.step(n,.3,.7,.52,.74),0.,.05,.38,.04)
def beltm(rgb,clasp): 
    s=C.Mat(f"{WHO} | belt leather"); r=s.attr("rest",True); t=s.attr("tone"); v=s.N("ShaderNodeTexVoronoi",feature="DISTANCE_TO_EDGE"); v.inputs["Scale"].default_value=430; s.L(r,v.inputs["Vector"]); s.bump(s.noise(r,60.,6,.62),.0010,.4); s.bump(s.step(v.outputs[0],0,.12),.0003,.55); m=s.step(t,.82,.85); n=s.noise(r,24.,8,.68); base=s.mix(1.,s.worn(rgb,.55,1.3,.2,r),s.grey(s.step(t,0,.75,.25,1.15)),"MULTIPLY"); f=s.math("MULTIPLY",s.attr("dust"),s.step(s.noise(r,16.,6,.7),.35,.68,.2,.8)); return s.done(s.mix(m,s.mix(s.math("MULTIPLY",f,.4),base,C.DUST),s.worn(clasp,.5,1.4,.15,r)),s.step(n,.3,.7,.40,.62),s.math("MULTIPLY",m,.9),0.,.45,.05)
def glass(n,rgb,rough=.05,tr=1.,ior=1.45): m=D.materials.new(f"{WHO} | {n}"); m.use_nodes=True; p=m.node_tree.nodes["Principled BSDF"]; p.inputs["Base Color"].default_value=(*rgb,1); p.inputs["Roughness"].default_value=rough; p.inputs["Transmission Weight"].default_value=tr; p.inputs["IOR"].default_value=ior; return m
# ---------------------------------------------------------------- the shared stillsuit
def stillsuit(shell=(.088,.070,.050),skin=(.034,.027,.021),boot=(.070,.042,.024),skip=(),boots="boot",clasp=(.24,.165,.09)):
    F=Fit(B,f"{WD}/suit_{'Woman' if B.woman else 'Man'}.npz"); M=dict(skin=C.leather(f"{WHO} | stillsuit skin",skin,.80,grain=.0003,dust=.42),shell=carapace(shell),rubber=C.rubber(f"{WHO} | hose",(.020,.017,.014),.55),belt=beltm((.085,.050,.027),clasp),boot=C.leather(f"{WHO} | boot leather",boot,.60,dust=.62),sole=C.leather(f"{WHO} | sole leather",(.040,.025,.016),.66,dust=.7))
    for n in F.Z["names"].tolist():
        if n.startswith(("boot","shoe")) and not n.startswith(boots): continue
        if n.startswith(tuple(skip)) and skip: continue
        o=F.piece(n,M[str(F.Z[n+"|m"])]); 
        if n.startswith(("boot","shoe")) and "sole" not in n: sub(o,1); thick(o,.0026)
        out(o)
    return F,M
# ---------------------------------------------------------------- things to lie on
def under(torso=.020,arm=.019,leg=.018,hands=(1,1),fore=(1,1),hip=.022,hand=.007,cover=(0,0)):
    B.mitts=[]
    """the dressed body, a little let out: whole for collisions, and without raised forearms for laying the cloth"""
    g=np.full(len(B.v),torso); g[B.isin("upperarm","lowerarm")]=arm; g[B.isin("thigh","calf","foot","ball")]=leg; g[B.isin("pelvis")]=hip; g[B.isin("hand","index","middle","ring","pinky","thumb")]=hand; g[B.isin("neck")]=.012
    all_=B.part("under all",~B.isin("head","neck"),g); dr=np.zeros(len(B.v),bool)
    for k,sf in enumerate(("_l","_r")):
        en=np.array([q.endswith(sf) for q in B.dom])
        if not hands[k]: dr|=en&B.isin("hand","index","middle","ring","pinky","thumb")
        if not fore[k]: dr|=en&B.isin("hand","index","middle","ring","pinky","thumb","lowerarm")
    lay=B.part("under lay",~B.isin("head","neck")&~dr,g)
    for k,sf in enumerate(("_l","_r")):          # a hand under cloth counts as one rounded shape, so that no finger comes through
        if not cover[k]: continue
        en=np.array([q.endswith(sf) for q in B.dom]); i=np.nonzero(en&B.isin("hand","index","middle","ring","pinky","thumb"))[0]; b=bmesh.new(); [b.verts.new(q) for q in B.v[i]]; q=bmesh.ops.convex_hull(b,input=b.verts); bmesh.ops.delete(b,geom=[v for v in b.verts if not v.link_faces],context="VERTS"); bmesh.ops.recalc_face_normals(b,faces=b.faces); bmesh.ops.subdivide_edges(b,edges=b.edges,cuts=3,use_grid_fill=True); b.normal_update(); [setattr(v,"co",v.co+v.normal*.014) for v in list(b.verts)]; [bmesh.ops.smooth_vert(b,verts=b.verts,factor=.5,use_axis_x=True,use_axis_y=True,use_axis_z=True) for _ in range(3)]; b.verts.index_update(); hv_=np.array([v.co[:] for v in b.verts]); hf_=[tuple(v.index for v in f.verts) for f in b.faces]; b.free()
        def add(o): n=len(o.data.vertices); r=mesh(o.name+" m",np.concatenate([co(o),hv_]),faces(o)+[tuple(j+n for j in f) for f in hf_]); D.objects.remove(o); return r
        all_=add(all_); lay=add(lay); B.mitts.append(mesh("mitt",hv_,hf_)); B.mitts[-1].hide_render=True
    return all_,lay
def egg(c,r,name="frame",n=40):
    """a smooth stand-in shape in eye coordinates, for cloth that is held out by a frame"""
    a=np.linspace(.02,math.pi-.02,n)[:,None]; b=np.arange(2*n)/(2*n)*2*math.pi; o=grid(name,B.world((np.stack([np.sin(a)*np.sin(b)*r[0]+c[0],-np.sin(a)*np.cos(b)*r[1]+c[1],np.cos(a)*r[2]+c[2]+0*b],2)).reshape(-1,3)).reshape(n,2*n,3),wrap=True); q=co(o); m_=q.mean(0)
    if ((q-m_)*normals(o)).sum(1).mean()<0: o.data.flip_normals(); o.data.update()
    return o
def skull(gap=.012): return B.part("skull",B.isin("head","neck"),gap)
def cowl(name,obs,lay,mat,drop_=(.170,.105,.160),rolls=(2.7,.034,.45),start=(.084,.020),frames=14,nc=170,**k):
    m=cape(B,name,obs,hem=[NZ-q for q in drop_],start=start,rolls=rolls,ripple=(7,.0),nc=nc,n2=64,frames=frames,stuff=K.LINEN|dict(bend=7.,mass=.34,damp=14),shape_only=lay,flare=14.,back_flare=0.,shrink=-.002,relaxed=1,fric=30,**k); m["mat"]=mat.name; return m
def shawl(obs,mat,to="r",k_=.55,wide=.250):
    """a pleated sweep of linen from one shoulder across the chest, round the other arm and up the back (after Paul's)"""
    a_,b_=("l","r") if to=="r" else("r","l"); A_=B.BP("upperarm_"+a_)+np.array(((-.010 if a_=="l" else .010),0,.060)); B_=B.BP("upperarm_"+b_)*(1-k_)+B.BP("lowerarm_"+b_)*k_+np.array(((-.045 if b_=="r" else .045),0,-.01)); c_=(A_+B_)/2; e1=unit(A_-B_); fw=np.array((0,-1.,0)); ax=unit(np.cross(e1,fw)); ax=ax*np.sign(ax[2]); T=of(*obs); L=Limb(T,[c_-ax*.27,c_,c_+ax*.27],.55,nt=100,nf=170,ref=fw,smooth=9,hull=3); nt,na=100,270; v=np.linspace(0,1,nt)[:,None]; F=np.arange(na)/na*2*math.pi; mi=L.nt//2; al=np.stack([np.cos(F),np.sin(F)],1)@np.array((L.X[mi]@e1,L.Y[mi]@e1)); al=al/np.abs(al).max(); near=sst(al,-.35,.95); width=(wide*(1-near)+.105*near)[None]; Tt=.27+(-.020*(1-near)+.012*near)[None]+(v-.52)*width
    def fold(x,seed): i=np.floor(x); f_=x-i; k=.62+.38*np.sin(i*2.4+seed+F[None]*(1.3+.4*np.sin(i))); return np.sin(np.pi*f_**.8)**1.25*k
    x=v*4.3+.42*np.sin(F+.6)[None]*np.sin(np.pi*v)+.22*np.sin(F*2+v*3.1+1); amp=(.0225*(1-near)+.0135*near)[None]; H=.0085+amp*fold(x,1.)+.0035*np.sin(x*9.+F*3)*fold(x+.5,4.)*(1-near)[None]; o=grid("shawl",L.at(Tt,np.broadcast_to(F,Tt.shape),H),wrap=True)
    for c in obs: collide(c,.003,14)
    pin=np.broadcast_to(sst(al,.86,.95)[None],Tt.shape); sim(o,30,K.LINEN|dict(mass=.26,bend=.55,tension=18),pin.ravel(),quality=6,dist=.004,shrink=-.012,log=WHO); put(o,relax(co(o),edges(o),4,1.,.5)); clear(o,T,.005,rounds=3,e=edges(o)); [collide(c,on=False) for c in obs]
    setrest(o,np.stack([np.broadcast_to(F*.30,Tt.shape),v*width*1.4,v*0+0*Tt],-1).reshape(-1,3)); attr(o,"seam",(np.minimum(v,1-v)*width*1.4-.012).ravel()); attr(o,"dust",np.full(nt*na,.14)); q=co(o); put(o,q+normals(o)*(ridge(q*np.array((14.,14.,9.)),6)*.0009)[:,None]); o.data.materials.append(mat); sub(o,1); return thick(o,.0024)
def head_limb(T,z0,z1,smooth=4,hull=2,nf=150,rmax=.20): c=B.world((0,.080,0)); ax=np.array((0,0,1.)); return Limb(T,[c+ax*z0,c+ax*(z0+z1)/2,c+ax*z1],rmax,nt=60,nf=nf,ref=B.RZ@np.array((0,-1.,0)),smooth=smooth,hull=hull)
def mask(mat,rub,filt,hoses=True,T=None):
    """breathing mask of the stillsuit: moulded muzzle, two filter caps, straps that run back under the cloth"""
    T=T or tree((B.v,[f for f in B.f if all(B.dom[i] in("head","neck_01") for i in f)])); z0,z1=-.150,-.004; L=head_limb(T,z0,z1); nt,nf=230,520; lim=math.radians(118); l=np.linspace(0,z1-z0,nt)[:,None]*np.ones((1,nf)); f=np.linspace(-lim,lim,nf)[None]*np.ones((nt,1)); y=l+z0; b=f*.088; A=np.abs(b); S_=Sheet(l.shape,0.,.5); base=poly(A,y,((-.02,-.012),(.007,-.013),(.017,-.034),(.046,-.050),(.090,-.044),(.185,-.030),(.185,-.052),(.100,-.076),(.076,-.108),(.034,-.133),(-.02,-.138)),.004)
    S_.H=.0050*sst(-base,-.001,.004); S_.T[:]=.50; S_.plate(poly(A,y,((-.02,-.030),(.013,-.034),(.030,-.058),(.034,-.082),(.022,-.112),(-.02,-.118)),.005),.0125+.0055*np.sqrt(np.clip(1-(A/.036)**2,0,1)),.70,.009,.002); S_.plate(poly(A,y,((-.02,-.020),(.0045,-.020),(.0075,-.050),(-.02,-.052)),.003),.0135,.62,.004)
    for q in(-.070,-.079,-.088,-.097): S_.cut(pill(A,y,(-.01,q),(.0135-.02*abs(q+.083),q),.0021),.0042,.08,.0018)
    c0=(.0455,-.083); d=np.hypot(A-c0[0],y-c0[1]); S_.plate(d-.0165,.0160,.66,.004,.002); S_.cut(np.abs(d-.0118)-.0010,.0018,.2,.001)
    for q in np.arange(6)*math.pi/3: S_.cut(np.hypot(A-c0[0]-.0062*math.cos(q),y-c0[1]-.0062*math.sin(q))-.0021,.0030,.05,.0012)
    S_.plate(poly(A,y,((.088,-.049),(.185,-.034),(.185,-.048),(.092,-.068)),.002),.0085,.34,.003)
    P=L.at(l,f,S_.H+.0010); o=grid("breathing mask",P,mat); setrest(o,np.stack([b,y,y*0],-1).reshape(-1,3)); attr(o,"tone",S_.T.clip(0,1).ravel()); attr(o,"dust",np.full(l.size,.18)); drop(o,(base>.0006).ravel()); out(thick(o,.0022))
    if hoses:
        for g in(1,-1): 
            p=[L.at(np.array([q[1]-z0]),np.array([g*q[0]/.088]),np.array([q[2]]))[0] for q in((.0455,-.090,.017),(.050,-.112,.019),(.050,-.140,.016))]; e_=p[-1]; p+=[e_+np.array((g*.004,-.004,-.030)),e_+np.array((g*.006,.012,-.075))]; P=resample(blur(resample(np.array(p),.004),8),.004); h=tube(f"mask hose {g}",P,.0050+.0006*np.sin(np.arange(len(P))*1.6),rub,seg=12); setrest(h,co(h)); attr(h,"dust",np.full(len(h.data.vertices),.1)); out(h)
def nosetube(mat,side=1):
    """thin tube under the nose, along the cheek and back under the cloth"""
    T=tree((B.v,[f for f in B.f if all(B.dom[i]=="head" for i in f)])); P=[]
    for x,z in((-.0135,-.0425),(-.006,-.0445),(.006,-.0445),(.016,-.0430),(.030,-.0440),(.046,-.0420),(.060,-.0340),(.071,-.0240),(.079,-.0160)):
        h=T.ray_cast(Vector(B.world((side*x*(1 if x<.055 else 1.),-.20,z)).tolist()),Vector((B.RZ@np.array((0,1.,0))).tolist())); p,n=(np.array(h[0]),np.array(h[1])) if h[0] is not None else (lambda q:(np.array(q[0]),np.array(q[1])))(T.find_nearest(Vector(B.world((side*x,0,z)).tolist()))); P.append(p+n*.0030)
    P=np.array(P); P=resample(blur(resample(P,.003),10),.0025)
    for _ in range(4):
        for i in range(len(P)): h=T.find_nearest(Vector(P[i].tolist()),.03); q=(Vector(P[i].tolist())-h[0]).dot(h[1]) if h[0] is not None else 1; P[i]+=np.array(h[1])*max(0,.0027-q) if h[0] is not None else 0
        P=np.concatenate([P[:1],blur(P,1)[1:-1],P[-1:]])
    o=tube("nose tube",P,.0021,mat,seg=12); setrest(o,co(o)); attr(o,"dust",np.zeros(len(o.data.vertices))); out(o)
def beads(name,o_on,pts,mat,r=.0040): pass
# ---------------------------------------------------------------- things they carry, taken over from the first version and given real surfaces
IRON=lambda:metal("dark iron",(.060,.052,.045),.45); STEEL=lambda:metal("worn steel",(.230,.215,.195),.38); BRONZE=lambda:metal("old bronze",(.260,.150,.070),.36); HIDE=lambda:C.leather(f"{WHO} | dark leather",(.050,.030,.018),.55,dust=.35)
def tooth(): return C.leather(f"{WHO} | crysknife tooth",(.62,.55,.42),.30,grain=.00008,dust=.05,lo=.80)
_M={}
def pm(nme):
    for k,f in(("blackened iron",IRON),("dull steel",STEEL),("dull alloy",STEEL),("beaten copper",BRONZE),("worn brass",BRONZE),("pot copper",BRONZE),("smoked copper",BRONZE),("titanium",STEEL),("dark leather",HIDE),("crysknife tooth",tooth),("red cord",lambda:cloth("red cord",(.24,.030,.018),dust=.2)),("suit tube",lambda:C.rubber(f"{WHO} | hose 2",(.020,.017,.014),.55)),("smoked visor",lambda:glass("smoked glass",(.020,.017,.014),.10,.0)),("clear glass",lambda:glass("clear glass",(.86,.95,.93),.02)),("water",lambda:glass("water",(.55,.82,.80),.0,1.,1.33)),("canopy underside",lambda:cloth("canopy underside",(.150,.040,.018),dust=.3)),("canopy",lambda:cloth("canopy, sun-faded",(.200,.062,.030),dust=.45)),("sun cap shell",lambda:C.leather(f"{WHO} | sun cap hide",(.40,.31,.21),.62,dust=.35,lo=.55)),("stiff canvas, bone",lambda:cloth("stiff canvas",(.46,.39,.29),dust=.35)),("damp sand",lambda:cloth("damp sand",(.040,.023,.012),dust=0.)),("palm",None)):
        if k in nme:
            if f is None: return None
            return _M.setdefault(k,f()) if k not in _M else _M[k]
    print("DRESS no material for",nme); return _M.setdefault("x",HIDE())
def prop(fig,names,X=None,mats=None,sm=True):
    """old pieces with a rigid change of place X(points)"""
    Z=next(z for z in PR if any(k.startswith(fig+"|") for k in z.files)); r=[]
    for n in names:
        k=f"{fig}|{n}"; v=Z[k+"|v"].astype(float); v=X(v) if X else v; q=[tuple(x) for x in Z[k+"|f"].tolist()]; t=[tuple(x) for x in Z[k+"|t"].tolist()]; o=mesh(n,v,q+t); ms=[str(x) for x in Z[k+"|names"]]; [o.data.materials.append(mats if mats else pm(x)) for x in ms]
        if len(ms)>1: o.data.polygons.foreach_set("material_index",np.concatenate([Z[k+"|m"],np.zeros(len(t),"i")]).astype("i"))
        setrest(o,Z[k+"|v"]); attr(o,"dust",np.full(len(v),.25)); out(o); r.append(o)
    return r
def place(a0,a1,b0,b1=None,s=1.):
    """rigid move that brings the line a0-a1 onto the line b0-b1"""
    a0,a1,b0=map(lambda q:np.array(q,float),(a0,a1,b0)); Q=np.eye(3) if b1 is None else np.array(Vector(unit(a1-a0)).rotation_difference(Vector(unit(np.array(b1,float)-b0))).to_matrix()); return lambda v:(v-a0)@Q.T*s+b0
def staff_place(fig,shaft,p,dr,foot=.004):
    """stands a staff on the ground so that it runs through the hand"""
    Z=next(z for z in PR if any(k.startswith(fig+"|") for k in z.files)); v=Z[f"{fig}|{shaft}|v"]; lo_=v[v[:,2]<v[:,2].min()+.06].mean(0); hi=v[v[:,2]>v[:,2].max()-.06].mean(0); lo_=lo_+(hi-lo_)*((v[:,2].min()-lo_[2])/(hi[2]-lo_[2])); p,dr=np.array(p,float),unit(np.array(dr,float)); b0=p-dr*((p[2]-LO-foot)/dr[2]); return place(lo_,hi,b0,b0+dr)
def carried(h):          # where the hand really holds, from the pose
    q=S["pose"]["hand_"+h]; a,b=np.array(q["axis"][0]),np.array(q["axis"][1]); return (a+b)/2,unit(b-a)
def eyes_place(fig,dy=0.,dz=0.,s=1.,tilt=0.):
    Z=next(z for z in PR if any(k.startswith(fig+"|") for k in z.files)); e=Z[fig+"|eyes"]; a=math.radians(tilt); R=np.array(((1,0,0),(0,math.cos(a),-math.sin(a)),(0,math.sin(a),math.cos(a)))); return lambda v:B.world(((v-e)*s)@R.T+np.array((0,dy,dz)))
SKIN_ONLY=lambda:tree((B.v,B.f))
import outfits; outfits.G.update(globals()); getattr(outfits,WHO.replace(" ","_").replace("-","_"))()
for o in FINAL: o.name="G "+o.name.split(".")[0]
D.libraries.write(OUT,set(FINAL),fake_user=True); print("DRESS",WHO,"pieces",len(FINAL),"points",sum(len(o.data.vertices) for o in FINAL),flush=True)
