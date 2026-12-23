# The stillsuit of the desert people, made once on a standing body and later fitted to everybody by binding it to the skin (see dress.py).
# Same family as Alia's approved suit: ribbed layer, sculpted plates, hoses. Own design.
# blender -b --factory-startup BODY.blend --python run.py -- master.py OUT.npz
import bpy, sys, os, math, numpy as np
import kit as K; from kit import *; from boots import boot, ridge; from suit import Sheet, poly, box, pill, rib
OUT=sys.argv[sys.argv.index("--")+1]; b=D.objects["body"]; rig=D.objects["rig"]; sc.frame_set(1); WOMAN=b["who"]=="Woman"
bi=b.vertex_groups["body"].index; vg={g.index:g.name for g in b.vertex_groups}; bones={x.name for x in rig.data.bones}; R0=co(b); inb=np.array([any(g.group==bi for g in v.groups) for v in b.data.vertices]); dom=np.array([max(((g.weight,vg[g.group]) for g in v.groups if vg[g.group] in bones),default=(0,""))[1] for v in b.data.vertices]); F0=[tuple(f.vertices) for f in b.data.polygons if all(inb[i] for i in f.vertices)]
H=lambda n:np.array(rig.data.bones[n].head_local); TALL=float(R0[inb][:,2].max()); hipz=H("thigh_l")[2]; NK=H("neck_01"); PIECES={}
def keep(name,o,mat,**a):
    """store a finished piece with its cloth coordinates"""
    e={"rest":(co(o) if "rest" not in a else a.pop("rest"))}; e.update(a); PIECES[name]=(co(o),[tuple(q.vertices) for q in o.data.polygons],mat,e)
def without(*w): return inb&~np.array([d.startswith(w) for d in dom])
# ---------------------------------------------------------------- the close layer: the body evened out, so that no anatomy shows through
c=b.copy(); c.data=b.data.copy(); sc.collection.objects.link(c); c.modifiers.clear(); [c.vertex_groups.remove(g) for g in list(c.vertex_groups)]; drop(c,~without("head","hand","index","middle","ring","pinky","thumb","foot","ball")); bm=bmesh.new(); bm.from_mesh(c.data); bmesh.ops.holes_fill(bm,edges=[e for e in bm.edges if e.is_boundary]); bmesh.ops.triangulate(bm,faces=[f for f in bm.faces if len(f.verts)>4]); bmesh.ops.subdivide_edges(bm,edges=[e for e in bm.edges if e.calc_length()>.02],cuts=1,use_grid_fill=True); bmesh.ops.triangulate(bm,faces=[f for f in bm.faces if len(f.verts)>4]); bmesh.ops.recalc_face_normals(bm,faces=bm.faces); bm.to_mesh(c.data); bm.free()
p=co(c); arm=sst(np.abs(p[:,0]),.21,.30); p=relax(p,edges(c),16,1-.75*arm); put(c,p); put(c,p+normals(c)*.0032); voxel(c,.0048); p=relax(co(c),edges(c),6); e=edges(c)
flat=np.exp(-(p[:,0]/.080)**4)*sst(p[:,2],hipz-.17,hipz-.09)*(1-sst(p[:,2],hipz+.05,hipz+.12)); p=relax(p,e,420,flat); front=(p[:,1]<H("spine_02")[1]-.02)*sst(p[:,2],hipz+.02,hipz+.10)*(1-sst(np.abs(p[:,0]),.20,.24)); p=relax(p,e,60 if WOMAN else 90,front); put(c,p)
SF=faces(c); smooth0=p.copy()
add=np.zeros(len(p))
for sf in("_l","_r"):
    for n,r,a in(("calf",.085,.0030),("thigh",.10,.0030),("lowerarm",.070,.0028),("upperarm",.080,.0026)): add+=np.exp(-(np.linalg.norm(p-H(n+sf),axis=1)/r)**2)*a
add+=np.exp(-((p[:,2]-hipz-.09)/.05)**2)*(np.abs(p[:,0])<.24)*.0018
z=p[:,2]; r1=ridge(p*np.array((13.,13.,34.)),4); r2=ridge(p*np.array((7.,7.,15.)),8); p=p+normals(c)*(add*(.75*r1+.45*r2+.1)+.0008*r2)[:,None]
low=H("foot_l")[2]+.02; bad=(p[:,2]<low); put(c,p); drop(c,bad); p=co(c); x=np.abs(p[:,0]); keep("stillsuit layer",c,"skin",seam=np.where(p[:,2]>hipz-.02,x-.115,p[:,1]-.012),seam2=np.where(p[:,2]<hipz+.02,x-.165,9.),dust=np.clip(.95-p[:,2]/(.45*TALL),0,1)*.8+.10)
# regions of the close layer, taken from the nearest place of the body
kd=KDTree(int(inb.sum())); ix=np.nonzero(inb)[0]; [kd.insert(Vector(R0[i].tolist()),int(i)) for i in ix]; kd.balance(); src=D.meshes.new("x"); own=np.array([dom[kd.find(Vector(q.tolist()))[1]] for q in smooth0])
def region_tree(o_v,o_f,*w): k=np.array([d.startswith(w) for d in own]); return tree((o_v,[f for f in o_f if all(k[i] for i in f)]))
unw=lambda a:np.where(a>math.pi,a-2*math.pi,a)
ends=lambda x,a,b_,w:sst(x,a,a+w)*(1-sst(x,b_-w,b_))
# ---------------------------------------------------------------- torso shell. The drawing is Alia's (z 1.045 to 1.435, half girth .39), stretched over this body
zb,zt=.602*TALL,NK[2]-.040; yc=float(H("spine_02")[1]*.6+H("spine_03")[1]*.4)-.004; TT=region_tree(smooth0,SF,"pelvis","spine","clavicle","neck"); L=Limb(TT,[(0,yc,zb),(0,yc,(zb+zt)/2),(0,yc,zt)],.34,nt=90,nf=120,smooth=4,hull=2); nz,nf=300,580; t=np.linspace(0,L.len,nz)[:,None]*np.ones((1,nf)); f=(np.arange(nf)/nf*2*math.pi)[None]*np.ones((nz,1)); z=1.045+t/L.len*.39; a=unw(f)*.125; A=np.abs(a); B=math.pi*.125-A
S=Sheet(z.shape,.0030,.42); side=sst(A,.125,.150)*(1-sst(A,.262,.285)); q=rib(z+.10*np.maximum(A-.15,0),.0100); S.add(side*q,.0022); S.T-=side*(1-q)*.25
S.plate(poly(A,z,((-.02,1.215),(.045,1.206),(.115,1.216),(.205,1.192),(.262,1.150),(.262,1.080),(.150,1.066),(-.02,1.066)),.004),.0085+.0025*sst(z,1.10,1.19),.72)
S.plate(poly(A,z,((.060,1.196),(.112,1.204),(.188,1.184),(.188,1.168),(.112,1.186),(.060,1.180)),.002),.0125,.80,.003)
for i in range(4): S.cut(pill(A,z,(.066+.030*i,1.104),(.080+.030*i,1.150-.004*i),.0048-.0005*i),.0070)
S.plate(poly(A,z,((.021,1.400),(.021,1.268),(.058,1.232),(.116,1.234),(.148,1.268),(.150,1.350),(.105,1.405)),.004),.0095,.74)
ribs=poly(A,z,((.048,1.352),(.046,1.296),(.122,1.270),(.132,1.326),(.100,1.356)),.004); S.cut(ribs,.0060,.34); cc=z+.30*(A-.08)-1.6*(A-.08)**2; k=sst(-ribs,.001,.005); S.add(k*rib(cc,.0105),.0062); S.T+=k*(rib(cc,.0105)-.35)*.38
S.plate(poly(A,z,((-.02,1.400),(.012,1.400),(.0135,1.330),(.0135,1.225),(-.02,1.225)),.002),.0065,.55,.003)
for q in np.arange(1.332,1.40,.013): S.cut(pill(A,z,(-.01,q),(.012,q),.0012),.0030,.15,.0012)
S.plate(box(A,z,0,1.138,.0235,.052,.009),.0165,.70,.006,.003); S.plate(box(A,z,0,1.138,.0170,.043,.007),.0205,.60,.004)
for q in(1.106,1.127,1.148,1.169): S.plate(pill(A,z,(-.01,q),(.0110,q),.0052),.0255,.84,.0045,.001)
S.plate(poly(B,z,((-.02,1.200),(.060,1.204),(.118,1.180),(.124,1.085),(-.02,1.068)),.004),.0075,.70); S.cut(pill(B,z,(.045,1.085),(.052,1.185),.0014),.0028,.2,.0014); S.cut(pill(B,z,(.085,1.090),(.090,1.176),.0014),.0028,.2,.0014)
S.plate(poly(B,z,((.034,1.385),(.034,1.262),(.076,1.226),(.122,1.262),(.128,1.350),(.090,1.398)),.004),.0085,.73); S.cut(poly(B,z,((.054,1.352),(.054,1.292),(.080,1.268),(.104,1.288),(.106,1.340)),.002),.0032,.40)
for q in np.arange(1.092,1.395,.0315): S.plate(box(B,z,0,q,.0185,.0128,.005),.0135,.62,.004,.0015)
W=L.at(t,f,S.H); kp=np.ones(z.shape)
for sf in("_l","_r"): u,v=H("upperarm"+sf),H("lowerarm"+sf); e=unit(v-u); tt=np.clip((W-u)@e,-.01,.4); kp*=sst(np.linalg.norm(W-u-tt[...,None]*e,axis=-1),.062 if WOMAN else .078,.082 if WOMAN else .100)
Ht=(S.H+.013)*np.minimum(kp,ends(z,1.045,1.435,.011))-.013; o=grid("x",L.at(t,f,Ht),None,wrap=True); keep("chest shell",o,"shell",rest=np.stack([a*1.2,z,z*0],-1).reshape(-1,3),tone=S.T.clip(0,1).ravel(),dust=(.12+.25*(1-sst(z,1.05,1.25))).ravel())
def at(a_,z_,up): tt=np.array([(z_-1.045)/.39*L.len]); ff=np.array([a_/.125]); i,j=(z_-1.045)/.39*(nz-1),(ff[0]%(2*math.pi))/(2*math.pi)*nf; return L.at(tt,ff,np.array([float(look(Ht,np.array([i]),np.array([j]))[0])+up]))[0]
def hose(name,P,r,mat="rubber",seg=12): P=resample(blur(resample(np.array(P),.004),7),.004); o=tube(name,P,r,None,seg=seg); s_=np.repeat(np.arange(len(P))*.004,seg); keep(name,o,mat,rest=np.stack([s_,np.tile(np.arange(seg)*.002,len(P)),s_*0],1)[:len(o.data.vertices)],dust=np.full(len(o.data.vertices),.15))
for g in(1,-1):
    hose(f"chest hose inner {g}",[at(g*x,y,.0030 if y<1.37 else -.007) for x,y in((.038,1.392),(.031,1.335),(.031,1.285),(.037,1.240),(.040,1.205),(.033,1.180),(.022,1.172))],.0050)
    hose(f"chest hose outer {g}",[at(g*x,y,.0030 if y<1.37 else -.007) for x,y in((.051,1.392),(.043,1.335),(.043,1.285),(.052,1.240),(.066,1.214),(.100,1.216),(.150,1.206),(.200,1.186))],.0043)
# ---------------------------------------------------------------- arms
for g,sf in((1,"_l"),(-1,"_r")):
    u,v,w=H("upperarm"+sf),H("lowerarm"+sf),H("hand"+sf); out=unit(np.array((g,.25,.35))); Lu=np.linalg.norm(v-u); AT=region_tree(smooth0,SF,"upperarm"+sf,"lowerarm"+sf); a0=u+(v-u)*.10; M=Limb(AT,[a0,(a0+v)/2,v,v+(w-v)*.12],.11,nt=80,nf=90,ref=out,smooth=4,hull=1); nt_,na=190,220; l0=np.linspace(0,M.len,nt_)[:,None]*np.ones((1,na)); an=(np.arange(na)/na*2*math.pi)[None]*np.ones((nt_,1)); l=l0/M.len*.262; bb=unw(an)*.046; Q=np.abs(bb); S=Sheet(l.shape,.0025,.42); rr=rib(l,.0092); S.add(sst(Q,.055,.075)*rr,.0020); S.T-=sst(Q,.055,.075)*(1-rr)*.22
    for i,(c_,w_) in enumerate(((.036,.066),(.068,.060),(.098,.052))): S.plate(box(bb,l,0,c_,w_,.0205,.012),.0125-.0012*i+.0030*sst(c_+.02-l,0,.035),.74,.005)
    S.plate(box(bb,l,0,.150,.040,.0270,.010),.0080,.70); S.cut(pill(bb,l,(-.018,.133),(-.018,.167),.0014),.003,.2,.0014); S.cut(pill(bb,l,(.018,.133),(.018,.167),.0014),.003,.2,.0014)
    el=box(bb,l,0,.216,.042,.0290,.012); S.plate(el,.0060,.46); k=sst(-el,.002,.007); S.add(k*rib(l-.004,.0098),.0052); S.T+=k*(rib(l-.004,.0098)-.4)*.35
    dive=sst(l,-.004,.014)*(1-sst(l,.246,.260))*(1-sst(Q,.068,.090)*(1-sst(l,.075,.100))); HH=(S.H+.011)*dive-.011; o=grid("x",M.at(l0,an,HH),None,wrap=True); keep(f"arm shell {g}",o,"shell",rest=np.stack([bb,l,l*0],-1).reshape(-1,3),tone=S.T.clip(0,1).ravel(),dust=np.full(l.size,.15))
    # forearm guard: long outer plate with a raised spine, two straps, ribbed inside
    N_=Limb(region_tree(smooth0,SF,"lowerarm"+sf),[v+(w-v)*.24,v+(w-v)*.6,v+(w-v)*.90],.080,nt=60,nf=90,ref=unit(np.array((g*.6,.30,1.))),smooth=4,hull=1); nt_,na=150,190; l0=np.linspace(0,N_.len,nt_)[:,None]*np.ones((1,na)); an=(np.arange(na)/na*2*math.pi)[None]*np.ones((nt_,1)); l=l0/N_.len*.170; bb=unw(an)*.036; Q=np.abs(bb); S=Sheet(l.shape,.0024,.38); rr=rib(l,.0088); S.add(sst(Q,.050,.062)*rr,.0018); S.T-=sst(Q,.050,.062)*(1-rr)*.22
    S.plate(poly(Q,l,((-.02,.008),(.030,.014),(.046,.050),(.044,.120),(.030,.160),(-.02,.164)),.004),.0070,.70); S.plate(poly(Q,l,((-.02,.020),(.012,.026),(.018,.070),(.014,.140),(-.02,.148)),.003),.0105,.80,.004)
    for y in(.036,.048,.060): S.cut(pill(Q,l,(-.01,y),(.009,y),.0014),.0030,.12,.0014)
    S.cut(pill(Q,l,(-.01,.088),(-.01,.130),.0026),.0030,.12)
    for y in(.076,.146): st=np.abs(l-y); S.plate(st-.0075,.0100,.28,.0028,.0014)
    HH=(S.H+.010)*ends(l,0,.170,.010)-.010; o=grid("x",N_.at(l0,an,HH),None,wrap=True); keep(f"forearm guard {g}",o,"shell",rest=np.stack([bb,l,l*0],-1).reshape(-1,3),tone=S.T.clip(0,1).ravel(),dust=np.full(l.size,.35))
    # ------------------------------------------------------------ legs (Paul's approved leg armour, fuller)
    h,kn,an_=H("thigh"+sf),H("calf"+sf),H("foot"+sf); d1,d2=unit(kn-h),unit(an_-kn); Lt=np.linalg.norm(kn-h); TH=Limb(region_tree(smooth0,SF,"thigh"+sf,"calf"+sf),[h,h+d1*Lt*.5,kn],.150,nt=90,nf=110,ref=(0,-1,0),smooth=5,hull=1); sc_=.075; nt_,na=230,290; k_=Lt/.443; l0_,l1=.100,.443-.058; l=np.linspace(l0_,l1,nt_)[:,None]*np.ones((1,na)); an=(np.arange(na)/na*2*math.pi)[None]*np.ones((nt_,1)); BB=g*unw(an)*sc_; Q=np.abs(BB); S=Sheet(l.shape,.0026,.40); e_=l1
    side=sst(Q,.066,.080)*(1-sst(Q,.150,.165)); q=rib(l+.18*np.maximum(Q-.07,0),.0098); S.add(side*q,.0024); S.T-=side*(1-q)*.26; bk=sst(Q,.165,.178); S.add(bk*rib(BB,.017),.0016)
    S.plate(poly(BB,l,((-.050,.112),(.046,.106),(.060,.170),(.058,.262),(.046,e_-.020),(.0,e_-.012),(-.044,e_-.020),(-.058,.262),(-.060,.170)),.004),.0080,.72); S.plate(poly(BB,l,((-.034,e_-.108),(.034,e_-.108),(.040,e_-.060),(.030,e_-.028),(0,e_-.022),(-.030,e_-.028),(-.040,e_-.060)),.003),.0118,.80,.004)
    for i in range(3): S.cut(pill(BB,l,(-.020+.003*i,e_-.092+.013*i),(.020-.003*i,e_-.092+.013*i),.0022),.0040,.12)
    for x in(-.030,.030): S.cut(pill(BB,l,(x,.128),(x*.92,.196),.0013),.0030,.18,.0014)
    S.plate(poly(BB,l,((-.014,.124),(.014,.124),(.018,.150),(.014,.196),(-.014,.196),(-.018,.150)),.003),.0112,.62,.0035)
    for y in(.140,.153,.166,.179): S.cut(pill(BB,l,(-.008,y),(.008,y),.0014),.0030,.10,.0014)
    st=np.abs(l-.224); S.plate(st-.0125,.0112,.30,.003,.0016); S.cut(np.abs(st-.0088)-.0006,.0010,.18,.0008)
    for y in(.150,e_-.045): S.plate(box(BB,l,.092,y,.013,.010,.004),.0150,.66,.0035)
    HH=(S.H+.011)*ends(l,l0_,l1,.012)-.011; o=grid("x",TH.at(l*k_,an,HH),None,wrap=True); keep(f"thigh shell {g}",o,"shell",rest=np.stack([BB,l,l*0],-1).reshape(-1,3),tone=S.T.clip(0,1).ravel(),dust=(.25+.35*sst(l,.15,.36)).ravel())
    y=np.linspace(l0_+.004,l1-.004,90); hh=.0085-.017*(1-ends(y,l0_,l1,.022)); P_=TH.at(y*k_,g*(.092+.004*np.sin((y-l0_)*16))/sc_,hh); hose(f"thigh hose {g}",P_,.0052)
    KL=Limb(region_tree(smooth0,SF,"thigh"+sf,"calf"+sf),[kn-d1*.105,kn-d1*.05,kn,kn+d2*.05,kn+d2*.105],.140,nt=80,nf=110,ref=(0,-1,0),smooth=5,hull=1); LK=KL.len; nt_,na=190,190; fm=math.radians(84); an=np.linspace(-fm,fm,na)[None]*np.ones((nt_,1)); l=np.linspace(0,LK,nt_)[:,None]*np.ones((1,na)); BB=g*an*.062; Q=np.abs(BB); S=Sheet(l.shape,-.0090,.35); m=LK/2
    S.plate(poly(BB,l,((-.036,m-.088),(.036,m-.088),(.050,m-.040),(.050,m-.024),(-.050,m-.024),(-.050,m-.040)),.004),.0075,.66,.006); S.plate(poly(BB,l,((-.050,m+.026),(.050,m+.026),(.046,m+.060),(.030,m+.086),(-.030,m+.086),(-.046,m+.060)),.004),.0075,.66,.006)
    dm=((BB/.060)**2+((l-m)/.043)**2)**.5; S.plate((dm-1)*.045,.0100+.0060*np.sqrt(np.clip(1-dm**2,0,1)),.76,.006,.0026); S.cut(np.abs(dm-.66)*.045-.0009,.0016,.30,.0012); S.plate((((BB/.020)**2+((l-m)/.015)**2)**.5-1)*.016,.0185,.60,.003,.0014)
    for y in(-.070,-.058,-.046,.046,.058,.070): S.cut(pill(BB,l,(-.020,m+y),(.020,m+y),.0013),.0026,.16,.0014)
    o=grid("x",KL.at(l,an,S.H),None); keep(f"knee guard {g}",o,"shell",rest=np.stack([BB,l,l*0],-1).reshape(-1,3),tone=S.T.clip(0,1).ravel(),dust=np.full(l.size,.55))
# ---------------------------------------------------------------- belt with pouches and a plain clasp, collar
hz=.5865*TALL; BL=Limb(region_tree(smooth0,SF,"pelvis","spine","thigh"),[(0,yc,hz-.045),(0,yc,hz),(0,yc,hz+.045)],.32,nt=40,nf=140,smooth=6,hull=2); nt_,na=104,660; l=np.linspace(0,BL.len,nt_)[:,None]*np.ones((1,na)); f=(np.arange(na)/na*2*math.pi)[None]*np.ones((nt_,1)); gir=.165 if not WOMAN else .150; a=unw(f)*gir; A=np.abs(a); y=l-BL.len/2; S=Sheet(l.shape,-.010,.30); S.plate(np.abs(y)-.0215,.0075,.42,.003,.0012); S.cut(np.abs(np.abs(y)-.0165)-.0006,.0010,.25,.0008)
for x,w_,h_ in((.150,.030,.0335),(.224,.026,.0300),(.300,.031,.0345),(.385,.024,.0290)):
    d=np.maximum(np.abs(A-x)-w_,np.abs(y+.004)-h_); d=box(A,y,x,-.004,w_,h_,.008); S.plate(d,.0300,.60,.007,.002); fl=box(A,y,x,-.004+h_*.45,w_+.0012,h_*.58,.007); S.plate(fl,.0330,.72,.003,.0012); S.plate(box(A,y,x,-.004-h_*.10,.0065,.0060,.002),.0352,.30,.002)
S.plate(box(A,y,0,0,.030,.026,.006),.0125,.86,.0035); S.plate(poly(A,y,((-.02,.014),(.012,.014),(.020,0),(.012,-.014),(-.02,-.014)),.002),.0160,.95,.003); S.cut(pill(A,y,(-.01,0),(.009,0),.0022),.0035,.10,.0014)
o=grid("x",BL.at(l,f,S.H),None,wrap=True); keep("belt",o,"belt",rest=np.stack([a,y,y*0],-1).reshape(-1,3),tone=S.T.clip(0,1).ravel(),dust=np.full(l.size,.45))
CL=Limb(region_tree(R0[inb]*0+R0[inb],[],"x") if False else tree((R0,[q for q in F0 if all(dom[i] in("neck_01","head","spine_03","clavicle_l","clavicle_r") for i in q)])),[NK-(H("head")-NK)*.25,NK,H("head")],.15,nt=50,nf=96,smooth=8,hull=2); nt_,na=60,180; l=np.linspace(.012,CL.len*.80,nt_)[:,None]*np.ones((1,na)); f=(np.arange(na)/na*2*math.pi)[None]*np.ones((nt_,1)); l_=l-.012; hc=l_.max(); S=Sheet(l.shape,.0045,.42); S.add(rib(l_,.0125),.0034); S.T-=.25*(1-rib(l_,.0125)); S.plate(hc-.012-l_,.0095,.62,.004); S.plate(np.abs(np.abs(unw(f))*.06-.0)-.011,.0100,.55,.003); HH=(S.H+.012)*ends(l_,-.001,hc+.001,.006)-.012; o=grid("x",CL.at(l,f,HH),None,wrap=True); keep("collar",o,"shell",rest=np.stack([unw(f)*.06,l,l*0],-1).reshape(-1,3),tone=S.T.clip(0,1).ravel(),dust=np.full(l.size,.1))
# ---------------------------------------------------------------- boots
lo=R0[inb][:,2].min()
def pair(tag,top,rise,fold,gap):
    for g,sf in((1,"_l"),(-1,"_r")):
        ok=np.isin(dom,("calf"+sf,"foot"+sf,"ball"+sf))&inb&(R0[:,2]<top+.09); V=R0.copy(); V[:,2]-=lo; z_=np.array((0,0,lo))
        for o,n in zip(boot(tag,V,F0,ok,H("foot"+sf)-z_,H("calf"+sf)-z_,g,top,None,None,None,fold=fold,rise=rise,gap=gap,vox=.0068),(f"{tag} {g}",f"{tag} sole {g}")):
            q=co(o); q[:,2]+=lo; put(o,q); at_={}
            for k in("rest","rn","dust","seam","seam2","seam3","seam4"):
                x=o.data.attributes.get(k)
                if x: m_=3 if k in("rest","rn") else 1; buf=np.empty(len(q)*m_,"f"); x.data.foreach_get("vector" if m_==3 else "value",buf); at_[k]=buf.reshape(-1,3) if m_==3 else buf
            keep(n,o,"boot" if "sole" not in n else "sole",**at_)
pair("boot",.325,.020,.0040,.0065); pair("shoe",.155,.012,.0026,.0050)
Z={"BODY|v":R0,"BODY|f":np.array([(q[0],q[i],q[i+1]) for q in F0 for i in range(1,len(q)-1)]),"BODY|in":inb,"names":np.array(list(PIECES))}
for n,(v,f,m,a) in PIECES.items():
    Z[n+"|v"]=v.astype("f"); Z[n+"|f"]=np.array([q for q in f if len(q)==4],"i"); Z[n+"|t"]=np.array([q for q in f if len(q)==3],"i").reshape(-1,3); Z[n+"|m"]=m
    for k,x in a.items(): Z[f"{n}|a|{k}"]=np.asarray(x,"f")
np.savez(OUT,**Z); print("SUIT",b["who"],len(PIECES),"pieces",sum(len(v[0]) for v in PIECES.values()),"points |",{n:len(v[0]) for n,v in PIECES.items() if "-1" not in n},flush=True)
