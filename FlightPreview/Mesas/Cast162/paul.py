# Paul's desert outfit on the real body: stillsuit legs with plates and knee guards, boots, linen wrappings, dark earth robe, sash, neck wrapping. Same wardrobe as before.
# The mantle with the hood, the shawl and the robe skirt are draped in drape.py. Works for the standing figure and for the one at the controls.
# blender -b --factory-startup BODY.blend --python paul.py -- WORKDIR OUT.blend Paul|Paul_seat
import bpy, sys, os, math, numpy as np
HERE=os.path.dirname(os.path.abspath(__file__)); sys.path[:0]=[HERE,os.path.join(os.path.dirname(HERE),"Cast160")]
import kit as K, cloths as C; from kit import *; from boots import boot, ridge; from people import PEOPLE
from suit import Sheet, poly, box, pill, rib; from wraps import strip
WD,OUT,WHO=sys.argv[sys.argv.index("--")+1:][:3]; S=PEOPLE[WHO]; SEAT=bool(S.get("seat")); b=D.objects["body"]; rig=D.objects["rig"]; EF=S.get("frames",40)
bi=b.vertex_groups["body"].index; vg={g.index:g.name for g in b.vertex_groups}; bones={x.name for x in rig.data.bones}; inb=np.array([any(g.group==bi for g in v.groups) for v in b.data.vertices]); dom=np.array([max(((g.weight,vg[g.group]) for g in v.groups if vg[g.group] in bones),default=(0,""))[1] for v in b.data.vertices]); R0=co(b); F0=[tuple(f.vertices) for f in b.data.polygons if all(inb[i] for i in f.vertices)]
RH=lambda n:np.array(rig.data.bones[n].head_local); RT_=lambda n:np.array(rig.data.bones[n].tail_local); sc.frame_set(EF); BP=lambda n:np.array(rig.pose.bones[n].head); bv,_=posed(b)
def turned(n,v): return np.array((rig.pose.bones[n].matrix.to_3x3()@rig.data.bones[n].matrix_local.to_3x3().inverted())@Vector(v))
sm=lambda x:x*x*(3-2*x)
# ---------------------------------------------------------------- stuffs
earth=C.fabric("Paul | robe, dark earth",(.088,.055,.034),thread=.0016,rough=.92,dust=.42); wrapm=C.fabric("Paul | wrapping linen",(.37,.285,.190),thread=.0013,rough=.92,dust=.45,spread=.20,lo=.60); skinm=C.leather("Paul | stillsuit skin",(.034,.027,.021),.66,grain=.0003,dust=.40); hide=C.leather("Paul | boot leather",(.070,.040,.022),.56,dust=.62); solem=C.leather("Paul | sole leather",(.040,.025,.016),.66,dust=.7); hose=C.rubber("Paul | hose",(.020,.017,.014),.55); belt=C.leather("Paul | belt leather",(.095,.052,.026),.50)
def metal():
    s=C.Mat("Paul | worn bronze"); tc=s.N("ShaderNodeTexCoord"); r=tc.outputs["Object"]; n=s.noise(r,40.,8,.7); s.bump(s.noise(r,300.,4),.0002,.4); return s.done(s.worn((.20,.135,.075),.45,1.5,.2,r),s.step(n,.3,.7,.30,.55),1.,0.,.5)
def carapace():
    s=C.Mat("Paul | stillsuit shell"); r=s.attr("rest",True); t=s.attr("tone"); rp=s.N("ShaderNodeValToRGB"); s.L(t,rp.inputs[0]); cr=rp.color_ramp; pts=[(0,(.010,.008,.006)),(.42,(.040,.032,.024)),(.75,(.090,.072,.052)),(1,(.150,.122,.088))]
    while len(cr.elements)<len(pts): cr.elements.new(.5)
    for e,(x,g) in zip(cr.elements,pts): e.position=x
    for e,(x,g) in zip(cr.elements,pts): e.color=(*g,1)
    v=s.N("ShaderNodeTexVoronoi",feature="DISTANCE_TO_EDGE"); v.inputs["Scale"].default_value=620; s.L(r,v.inputs["Vector"]); s.bump(s.noise(r,70.,6,.62),.0008,.35); s.bump(s.step(v.outputs[0],0,.12),.00022,.5); n=s.noise(r,26.,8,.68); f=s.math("MULTIPLY",s.attr("dust"),s.step(s.noise(r,15.,6,.7),.38,.70,.20,1.)); return s.done(s.mix(s.math("MULTIPLY",f,.42),s.worn(rp.outputs[0],.60,1.45,.16,r),C.DUST),s.step(n,.3,.7,.52,.74),0.,.05,.38,.04)
shell=carapace(); au=metal()
def load(n,mat): N=np.load(f"{WD}/{WHO}_{n}.npz"); o=mesh(n,N["v"],[*map(tuple,N["f"]),*map(tuple,N["f3"])],mat); setrest(o,N["rest"]); return o,N["rest"]
def hug(o):
    """a piece made on the relaxed figure goes along with the body"""
    if not o.vertex_groups: weights(o,SRC)
    [o.modifiers.remove(m) for m in list(o.modifiers)]; m=o.modifiers.new("rig","ARMATURE"); m.object=rig; sc.frame_set(EF); bake(o); o.vertex_groups.clear(); return o
SRC=(b,np.nonzero(inb&(dom!="head"))[0])
# ---------------------------------------------------------------- the leg layer: thin, close, with folds where the leg bends
trou,RT=load("trousers",skinm); p=co(trou); add=np.zeros(len(p))
for sf in("_l","_r"):
    k=BP("calf"+sf); h=BP("thigh"+sf); fr=turned("thigh"+sf,(0,-1,0)); back=-((p-k)@fr); add+=np.exp(-(np.linalg.norm(p-k,axis=1)/.085)**2)*sst(back,-.01,.04)*.0040+np.exp(-(np.linalg.norm(p-h-fr*.06,axis=1)/.095)**2)*.0038
ax=np.stack([turned("thigh"+("_l" if x>0 else "_r"),(0,0,1)) for x in RT[:,0]]); q=p*14+ax*((p*ax).sum(1)*22)[:,None]; p=p+normals(trou)*(add*(ridge(q,4)*.8+.1))[:,None]; put(trou,p); attr(trou,"seam",RT[:,1]-.012); attr(trou,"dust",np.clip(.9-RT[:,2]/.75,0,1)*.7+.12); TL=co(trou),faces(trou); sub(trou,1)
def leg(g,test): ok=(np.sign(RT[:,0])==g)&test; return tree((TL[0],[f for f in TL[1] if all(ok[i] for i in f)]))
ends=lambda x,a,b_,w:sst(x,a,a+w)*(1-sst(x,b_-w,b_))
for g,sf in((1,"_l"),(-1,"_r")):
    h,k,a=BP("thigh"+sf),BP("calf"+sf),BP("foot"+sf); ft,fc=turned("thigh"+sf,(0,-1,0)),turned("calf"+sf,(0,-1,0)); d1=unit(k-h); d2=unit(a-k); Lt=np.linalg.norm(k-h)
    # thigh shell: front plate, ribbed sides, strap, hose channel on the outside
    TH=Limb(leg(g,RT[:,2]>RH("calf_l")[2]-.02),[h,h+d1*Lt*.5,k],.150,nt=90,nf=110,ref=ft,smooth=5,hull=1); sc_=.075; nt,na=330,430; l0,l1=.100,Lt-.058; l=np.linspace(l0,l1,nt)[:,None]*np.ones((1,na)); an=(np.arange(na)/na*2*math.pi)[None]*np.ones((nt,1)); B=-g*(np.mod(an+math.pi,2*math.pi)-math.pi)*sc_; Q=np.abs(B); s=Sheet(l.shape,.0026,.40); e_=l1
    side=sst(Q,.066,.080)*(1-sst(Q,.150,.165)); s.add(side*rib(l+.18*np.maximum(Q-.07,0),.0098),.0024); s.T-=side*(1-rib(l+.18*np.maximum(Q-.07,0),.0098))*.26; bk=sst(Q,.165,.178); s.add(bk*rib(B,.017),.0016)
    s.plate(poly(B,l,((-.050,.112),(.046,.106),(.060,.170),(.058,.262),(.046,e_-.020),(.0,e_-.012),(-.044,e_-.020),(-.058,.262),(-.060,.170)),.004),.0080,.72)
    s.plate(poly(B,l,((-.034,e_-.108),(.034,e_-.108),(.040,e_-.060),(.030,e_-.028),(0,e_-.022),(-.030,e_-.028),(-.040,e_-.060)),.003),.0118,.80,.004)
    for i in range(3): s.cut(pill(B,l,(-.020+.003*i,e_-.092+.013*i),(.020-.003*i,e_-.092+.013*i),.0022),.0040,.12)
    for x in(-.030,.030): s.cut(pill(B,l,(x,.128),(x*.92,.196),.0013),.0030,.18,.0014)
    s.plate(poly(B,l,((-.014,.124),(.014,.124),(.018,.150),(.014,.196),(-.014,.196),(-.018,.150)),.003),.0112,.62,.0035)
    for y in(.140,.153,.166,.179): s.cut(pill(B,l,(-.008,y),(.008,y),.0014),.0030,.10,.0014)
    st=np.abs(l-.224); s.plate(st-.0125,.0112,.30,.003,.0016); s.cut(np.abs(st-.0088)-.0006,.0010,.18,.0008)          # strap round the thigh
    for y in(.150,e_-.045): s.plate(box(B,l,.092,y,.013,.010,.004),.0150,.66,.0035)
    H=(s.H+.011)*ends(l,l0,l1,.012)-.011; W=TH.at(l,an,H); o=grid(f"thigh shell {g}",W,shell,wrap=True); setrest(o,np.stack([B,l,l*0],-1).reshape(-1,3)); attr(o,"tone",s.T.clip(0,1).ravel()); attr(o,"dust",(.25+.35*sst(l,.15,.36)).ravel())
    f_=lambda x:np.mod(-g*np.asarray(x,float)/sc_,2*math.pi)
    y=np.linspace(l0+.004,l1-.004,90); x=.092+.004*np.sin((y-l0)*16); hh=.0085-.017*(1-ends(y,l0,l1,.022)); tube(f"thigh hose {g}",TH.at(y,f_(x),hh),.0052,hose,seg=12)
    c=TH.at(np.array([.224]),f_([.040]),np.array([.0125]))[0]; no=unit(c-TH.at(np.array([.224]),f_([.040]),np.array([-.03]))[0]); up=unit(d1-no*(d1@no)); si=np.cross(up,no); t=np.linspace(0,2*math.pi,33)[:-1]; sq=lambda v:np.sign(v)*np.abs(v)**.32; tube(f"thigh buckle {g}",c+np.outer(sq(np.cos(t))*.0105,si)+np.outer(sq(np.sin(t))*.0150,up),.0019,au,closed=True,seg=8); tube(f"thigh buckle pin {g}",[c-si*.010+no*.0008,c+si*.010+no*.0008],.0013,au,seg=8)
    # knee guard: three plates that slide over each other
    KL=Limb(leg(g,(RT[:,2]>RH("calf_l")[2]-.16)&(RT[:,2]<RH("calf_l")[2]+.16)),[k-d1*.105,k-d1*.05,k,k+d2*.05,k+d2*.105],.140,nt=80,nf=110,ref=unit(ft+fc),smooth=5,hull=1); LK=KL.len; nt,na=300,300; fm=math.radians(84); an=np.linspace(-fm,fm,na)[None]*np.ones((nt,1)); l=np.linspace(0,LK,nt)[:,None]*np.ones((1,na)); B=-g*an*.062; Q=np.abs(B); s=Sheet(l.shape,-.0090,.35); m=LK/2
    s.plate(poly(B,l,((-.036,m-.088),(.036,m-.088),(.050,m-.040),(.050,m-.024),(-.050,m-.024),(-.050,m-.040)),.004),.0075,.66,.006); s.plate(poly(B,l,((-.050,m+.026),(.050,m+.026),(.046,m+.060),(.030,m+.086),(-.030,m+.086),(-.046,m+.060)),.004),.0075,.66,.006)
    dm=((B/.060)**2+((l-m)/.043)**2)**.5; s.plate((dm-1)*.045,.0100+.0060*np.sqrt(np.clip(1-dm**2,0,1)),.76,.006,.0026); s.cut(np.abs(dm-.66)*.045-.0009,.0016,.30,.0012); s.plate((((B/.020)**2+((l-m)/.015)**2)**.5-1)*.016,.0185,.60,.003,.0014)
    for y in(-.070,-.058,-.046,.046,.058,.070): s.cut(pill(B,l,(-.020,m+y),(.020,m+y),.0013),.0026,.16,.0014)
    W=KL.at(l,an,s.H); o=grid(f"knee guard {g}",W,shell,flip=False); setrest(o,np.stack([B,l,l*0],-1).reshape(-1,3)); attr(o,"tone",s.T.clip(0,1).ravel()); attr(o,"dust",np.full(l.size,.55))
# ---------------------------------------------------------------- pieces made on the relaxed figure: boots and wrappings
sc.frame_set(1); r0=co(b); lo=r0[inb][:,2].min()
for g,sf in((1,"_l"),(-1,"_r")):
    ok=np.isin(dom,("calf"+sf,"foot"+sf,"ball"+sf))&inb&(r0[:,2]<.36); V=r0.copy(); V[:,2]-=lo; A_=RH("foot"+sf)-np.array((0,0,lo)); kn=RH("calf"+sf)-np.array((0,0,lo))
    for o in boot("Paul",V,F0,ok,A_,kn,g,.285,hide,solem,None,fold=.0036): q=co(o); q[:,2]+=lo; put(o,q); hug(o); sc.frame_set(1)
def region(name,keep,lv):
    """a piece of the relaxed body surface, finely divided, still tied to the bones"""
    o=b.copy(); o.data=b.data.copy(); o.name=name; sc.collection.objects.link(o); o.modifiers.clear(); drop(o,~(inb&keep)); gr=o.vertex_groups; m=o.modifiers.new("s","SUBSURF"); m.levels=m.render_levels=lv; me=D.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get()),preserve_all_data_layers=True,depsgraph=bpy.context.evaluated_depsgraph_get()); o.modifiers.clear(); o.data=me; me.materials.clear(); me.polygons.foreach_set("use_smooth",np.ones(len(me.polygons),bool)); me.polygons.foreach_set("material_index",np.zeros(len(me.polygons),"i")); return o
def wound(o,t,ang,rad,pitch,h0,cut,seed,mat,step=.0019,tilt=1.):
    """linen strips wound round a limb: t along it, every turn lies over the last one"""
    p=co(o); n=normals(o); w=.0035*np.sin(ang*2+seed)+.0022*np.sin(ang*3+seed*2.3+t*40); s_=(t+w)/pitch+tilt*ang/(2*math.pi); i=np.floor(s_); u=s_-i; hv=np.sin(i*2.7+seed)*.0005; r=ridge(p*np.array((30.,30.,30.))+np.stack([i*.7,i*1.3,i*.4],1),seed); h=h0+hv+step*(sm(np.clip(u/.93,0,1))*(1-sst(u,.945,1.)))+.0009*r+.0006*np.sin(u*17+ang*2+i); put(o,p+n*h[:,None]); setrest(o,np.stack([ang*rad+i*.37,u*pitch,i*0],1)); attr(o,"dust",np.full(len(p),.55)); drop(o,cut); o.data.materials.append(mat); hug(o); thick(o,.0011); return o
def polar(p,a,c,ref): d=unit(c-a); t=(p-a)@d; q=p-a-np.outer(t,d); x=unit(np.asarray(ref,float)-d*(d@np.asarray(ref,float))); y=np.cross(d,x); return t,np.arctan2(q@y,q@x)
RB=tree((r0,F0))
for g,sf in((1,"_l"),(-1,"_r")):
    kn,an_=RH("calf"+sf),RH("foot"+sf); Lc=np.linalg.norm(kn-an_); LS=Limb(RB,[kn,kn*.5+an_*.5,an_],.13,nt=70,nf=96,smooth=5,hull=1); thick(hug(strip(f"shin wrapping {g}",LS,Lc*.235,Lc*.86,.036,1.42,.0120,.0042,3+g,wrapm,g=g,R=.056)),.0011); sc.frame_set(1)
    e,w=RH("lowerarm"+sf),RH("hand"+sf); La=np.linalg.norm(w-e); LA=Limb(RB,[e,e*.5+w*.5,w+(w-e)*.05],.085,nt=70,nf=96,ref=(0,0,1),smooth=4,hull=1); thick(hug(strip(f"forearm wrapping {g}",LA,La*.36,La*1.01,.0245,1.45,.0024,.0030,7+g,wrapm,g=g,R=.032,wob=.0018,crease=.0008)),.0010); sc.frame_set(1)
    ks=np.array([RH(f"{f}_01{sf}") for f in("index","middle","ring","pinky")]); axk=unit(ks[3]-ks[0]); fw=unit((ks[1]+ks[2])/2-w); hand=np.array([d.startswith(("hand","index_01","middle_01","ring_01","pinky_01","thumb_01","thumb_02")) and d.endswith(sf) for d in dom]); o=region(f"palm wrapping {g}",hand,4); p=co(o); v=(p-w)@fw; u=(p-w)@axk; up=-np.cross(axk,fw)*g; ang=np.arctan2(u,(p-w)@up)
    T1,T2,T3=RH("thumb_01"+sf),RH("thumb_02"+sf),RH("thumb_03"+sf)
    def dseg(p,a,c): d=c-a; t=np.clip((p-a)@d/(d@d),0,1); return np.linalg.norm(p-a-np.outer(t,d),axis=1)
    thumb=np.minimum(dseg(p,T1*.45+T2*.55,T2),dseg(p,T2,T3)); kv=np.interp(u,[(k_-w)@axk for k_ in ks],[(k_-w)@fw for k_ in ks]); wound(o,v+.28*u*g,ang*g,.030,.0205,.0015,(v<-.012)|(v>kv-.021+.0015*np.sin(u*130))|(thumb<.0195),11+g,wrapm,step=.0014,tilt=.35)
# ---------------------------------------------------------------- robe top, sash, neck wrapping
sc.frame_set(EF); coat,RC=load("coat",earth); x,y,z=RC.T; ax_=np.abs(x); k_=1.78/1.88; attr(coat,"seam",ax_-(.180+.16*np.clip(1.42-z,-.6,.4))); attr(coat,"seam2",x-.4*sst(-y,0,.05)); attr(coat,"dust",np.full(len(RC),.35)); RAW=(co(coat).copy(),faces(coat)); TOR=np.abs(RC[:,0])<.225; p=co(coat); fo=np.zeros(len(p))
for sf in("_l","_r"): e,w,s_=BP("lowerarm"+sf),BP("hand"+sf),BP("upperarm"+sf); fo+=np.exp(-(np.linalg.norm(p-e,axis=1)/.105)**2)*.0060+np.exp(-(np.linalg.norm(p-s_,axis=1)/.10)**2)*.0030
put(coat,p+normals(coat)*(fo*(ridge(p*np.array((12.,12.,26.)),4)*.8))[:,None]); lps=[co(coat)[c].copy() for c in loops(coat) if len(c)>12]; sub(coat,1); thick(coat,.0024)
for c in lps:          # rolled hems at the sleeves
    m=c.mean(0)
    if abs(m[0])>.16: tube(f"sleeve hem {1 if m[0]>0 else -1}",resample(blur(c,3,0,True),.005,True),.0034,earth,closed=True,seg=8)
bpy.ops.object.select_all(action="DESELECT")
keepers=[o for o in sc.objects if o.type=="MESH" and o.name not in("body","eyes","lashes","teeth")]
for o in keepers: o.name="G "+o.name
D.libraries.write(OUT,set(keepers),fake_user=True); print("PAUL",WHO,"parts",len(keepers),"points",sum(len(o.data.vertices) for o in keepers),flush=True)
