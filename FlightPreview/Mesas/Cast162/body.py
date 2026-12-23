# One whole, rigged human per character: real anatomy, own face, own stance. Garments are made on the relaxed A-pose and then follow the body into the stance.
# blender -b --factory-startup --python body.py -- OUT.blend Who
# Works in real metres (1 unit = 1 m). dress.py turns the finished figure into city units (1 unit = 1.5 m).
import bpy, sys, os, math, addon_utils
import numpy as np
from mathutils import Matrix, Vector, Quaternion
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); from people import PEOPLE
OUT,WHO=sys.argv[sys.argv.index("--")+1:][:2]; S=PEOPLE[WHO]; D=bpy.data; sc=bpy.context.scene
KIT=os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),"HumanKit"); SYS=KIT+"/makehuman_system_assets_cc0"
for o in list(D.objects): D.objects.remove(o)
MP="bl_ext.user_default.mpfb"; addon_utils.enable(MP,default_set=True)
from importlib import import_module as im
HS=im(MP+".services.humanservice").HumanService; TS=im(MP+".services.targetservice").TargetService; LS=im(MP+".services.locationservice").LocationService
b=HS.create_human(macro_detail_dict=S["m"],scale=.1); td=LS.get_mpfb_data("targets")
for k,v in S["t"].items():
    for side in (("l","r") if "*" in k else ("",)):
        p=os.path.join(td,*k.replace("*",side).split("/")); f=next((p+e for e in (".target.gz",".target") if os.path.exists(p+e)),None)
        if f: TS.load_target(b,f,weight=v)
        else: print("BODY missing target",k,side)
def asset(path,kind): return HS.add_mhclo_asset(path,b,asset_type=kind,subdiv_levels=0,material_type="MAKESKIN",set_up_rigging=False,interpolate_weights=False,import_subrig=False,import_weights=False)
X={"eyes":asset(SYS+"/eyes/high-poly/high-poly.mhclo","Eyes"),"lashes":asset(f"{SYS}/eyelashes/{S['lash']}/{S['lash']}.mhclo","Eyelashes"),"teeth":asset(SYS+"/teeth/teeth_base/teeth_base.mhclo","Teeth")}
TS.bake_targets(b); rig=HS.add_builtin_rig(b,"game_engine"); b.name="body"; rig.name="rig"; ups=bpy.context.view_layer.update; ups()
k=S["hand_ref"]/rig.data.bones["hand_l"].head_local.length if "hand_ref" in S else S["height"]/max(v.co.z for v in b.data.vertices if any(g.group==b.vertex_groups["body"].index for g in v.groups)); lo=min(v.co.z for v in b.data.vertices)
# scale everything to the character's height, in the data, so that all lengths are real
for o in [b,*X.values()]:
    o.parent=None if o is not b else o.parent; o.data.transform(Matrix.Scale(k,4)); o.data.update()
bpy.context.view_layer.objects.active=rig; rig.select_set(True); bpy.ops.object.mode_set(mode="EDIT")
for e in rig.data.edit_bones: e.use_connect=False
co={e.name:(e.head*k,e.tail*k,e.roll) for e in rig.data.edit_bones}
for e in rig.data.edit_bones: e.head,e.tail,e.roll=co[e.name]
bpy.ops.object.mode_set(mode="OBJECT"); ups()
for n,o in X.items():
    o.name=n; g=o.vertex_groups.new(name="head"); g.add(list(range(len(o.data.vertices))),1,"REPLACE"); o.modifiers.clear(); a=o.modifiers.new("rig","ARMATURE"); a.object=rig; o.matrix_world=Matrix()
B=rig.pose.bones
if "names" in sys.argv: print("BODY bones",[x.name for x in B])
# ---------------------------------------------------------------- stance: every bone gets a world rotation on top of its rest pose
for x in B: x.rotation_mode="QUATERNION"; x.bone.inherit_scale="NONE"
order=[]; todo=[x for x in B if x.parent is None]
while todo: x=todo.pop(0); order.append(x); todo+=list(x.children)
rest={x.name:x.bone.matrix_local.copy() for x in B}
def key(f):
    for x in B: x.keyframe_insert("location",frame=f); x.keyframe_insert("rotation_quaternion",frame=f)
key(1); T=S["pose"]
def turn(name,axis,deg):
    """turn a bone and everything below it about a world axis through its head"""
    x=B[name]; m=x.matrix.copy(); q=Matrix.Rotation(math.radians(deg),4,Vector(axis)); t=Matrix.Translation(m.translation); x.matrix=t@q@t.inverted()@m; ups()
def aim(name,d):
    x=B[name]; m=x.matrix.copy(); y=(m.to_3x3()@Vector((0,1,0))).normalized(); q=y.rotation_difference(Vector(d).normalized()).to_matrix().to_4x4(); t=Matrix.Translation(m.translation); x.matrix=t@q@t.inverted()@m; ups()
def flat(name,yaw):
    """sole level on the ground, toes turned by yaw degrees"""
    x=B[name]; t=x.matrix.translation.copy(); x.matrix=Matrix.Translation(t)@Matrix.Rotation(math.radians(yaw),4,(0,0,1))@rest[name].to_3x3().to_4x4(); ups()
def put_at(name,p):
    """move the whole figure so that the middle of the hips (or a bone) lies at p"""
    x=B["Root"] if "Root" in B else order[0]; h=(B["thigh_l"].head+B["thigh_r"].head)/2 if name=="hips" else B[name].head; m=x.matrix.copy(); m.translation+=Vector(p)-h; x.matrix=m; ups()
def aim_at(name,child,p):
    """point a bone so that the next joint lies on the line to p"""
    x=B[name]; m=x.matrix.copy(); q=(B[child].head-x.head).normalized().rotation_difference((Vector(p)-x.head).normalized()).to_matrix().to_4x4(); t=Matrix.Translation(m.translation); x.matrix=t@q@t.inverted()@m; ups()
def reach(up,lo,end,p,pole):
    """two bones bend at the middle joint so that the end joint lands on p; the middle joint points towards pole"""
    a=B[up].head.copy(); L1=(B[lo].head-a).length; L2=(B[end].head-B[lo].head).length; d=Vector(p)-a; D_=min(d.length,(L1+L2)*.9985); u=d.normalized(); x=(L1*L1-L2*L2+D_*D_)/(2*D_); h=math.sqrt(max(L1*L1-x*x,0)); v=Vector(pole); v=(v-u*v.dot(u)).normalized(); aim_at(up,lo,a+u*x+v*h); aim_at(lo,end,p); print("BODY reach",end,"gap mm",round((B[end].head-Vector(p)).length*1000,1),"bend",round(math.degrees(math.acos(max(-1,min(1,(L1*L1+L2*L2-D_*D_)/(2*L1*L2))))),0))
FN=("index","middle","ring","pinky")
def frame_of(sf):
    kn=[np.array(B[f"{f}_01{sf}"].head) for f in FN]; w=np.array(B["hand"+sf].head); ax=kn[3]-kn[0]; ax/=np.linalg.norm(ax); fw=(kn[1]+kn[2])/2-w; fw-=ax*(fw@ax); fw/=np.linalg.norm(fw); return np.stack([ax,fw,np.cross(ax,fw)],1),w,kn
def rot(axis,deg): return np.array(Matrix.Rotation(math.radians(deg),3,Vector(axis)))
def orient(sf,ax,fw):
    ax=np.array(ax,float); ax/=np.linalg.norm(ax); fw=np.array(fw,float); fw-=ax*(fw@ax); fw/=np.linalg.norm(fw); want=np.stack([ax,fw,np.cross(ax,fw)],1)
    for part in(.55,1.):          # the forearm takes half of the turn, so the wrist does not wring
        cur,w,_=frame_of(sf); Q=Matrix((want@cur.T).tolist()).to_quaternion()
        if part<1: y=(B["hand"+sf].head-B["lowerarm"+sf].head).normalized(); s_=Vector((Q.x,Q.y,Q.z)).dot(y); an=2*math.atan2(s_,Q.w); an=(an+math.pi)%(2*math.pi)-math.pi; keep=B["hand"+sf].head.copy(); turn("lowerarm"+sf,y,math.degrees(an)*part)
        else: x=B["hand"+sf]; m=x.matrix.copy(); t=Matrix.Translation(m.translation); x.matrix=t@Q.to_matrix().to_4x4()@t.inverted()@m; ups()
def grip(sf,C):
    """hold a real object: palm against it, every finger closes until it touches, the thumb lies on the button"""
    from mathutils.bvhtree import BVHTree
    g=1 if sf=="_l" else -1; Z=np.load(os.path.join(os.path.dirname(os.path.abspath(__file__)),"cockpit",C["file"])); off=np.array(C["offset"]); gv=Z[C["part"]+"|v"]+off; TG=BVHTree.FromPolygons(gv.tolist(),[tuple(dict.fromkeys(int(i) for i in f)) for f in Z[C["part"]+"|f"]]); c0,c1=[np.array(q)+off for q in C["axis"]]; A_=(c1-c0)/np.linalg.norm(c1-c0); mid=c0+(c1-c0)*C.get("at",.5); fw=np.array(C["forward"],float); axw=-A_; fr=fw-axw*(fw@axw); fr/=np.linalg.norm(fr); pn=np.cross(axw,fr)*g
    for _ in range(2): reach("upperarm"+sf,"lowerarm"+sf,"hand"+sf,mid-fr*C["along"]-pn*C["deep"],C["pole"]); orient(sf,axw,fw)
    def sd(p):          # inside when the way out from the middle line still meets the surface
        q=p-c0; u=q-A_*(q@A_); u=u/max(np.linalg.norm(u),1e-6); v=Vector(p.tolist()); d=(v-TG.find_nearest(v)[0]).length; return -d if TG.ray_cast(v,Vector(u.tolist()),.09)[0] is not None else d
    def shaft(p): q=p-c0; return np.linalg.norm(q-A_*(q@A_))-C.get("radius",.0350)
    dist=lambda P,r: min(sd(p)-r_ for p,r_ in zip(P,r)); sam=np.linspace(.15,1,6)
    for i,f in enumerate(FN):
        J=[np.array(B[f"{f}_0{j}{sf}"].head) for j in(1,2,3)]+[np.array(B[f"{f}_03{sf}"].tail)]; k=(.92,.97,.92,.80)[i]; R_=[.0092*k,.0084*k,.0076*k]; out=[]
        for j,cap in enumerate((78,104,72)):
            a=0
            while a<cap:
                Q=rot(axw*g,a+2); q=J[:j+1]+[J[j]+Q@(p-J[j]) for p in J[j+1:]]; P=q[j]+(q[j+1]-q[j])*sam[:,None]
                if min(shaft(p) for p in P)<R_[j]-.0004: break
                a+=2
            Q=rot(axw*g,a); J=J[:j+1]+[J[j]+Q@(p-J[j]) for p in J[j+1:]]; out.append(a)
        for j,a in enumerate(out): turn(f"{f}_0{j+1}{sf}",axw*g,a)
        print("BODY grip",f+sf,"bends",out,"tip to surface mm",round(shaft(J[3])*1000,1),"knuckle to surface",round(shaft(J[0])*1000,1))
    if "index_down" in C:          # the forefinger slopes down to stay clear of what sits above the grip
        z0=B["index_03"+sf].tail.z; turn("index_01"+sf,pn,C["index_down"]); z1=B["index_03"+sf].tail.z
        if z1>z0: turn("index_01"+sf,pn,-2*C["index_down"])
        print("BODY index tip lowered mm",round((z0-B["index_03"+sf].tail.z)*1000,1))
    tg=np.array(C["button"])+off; h=TG.find_nearest(Vector(tg.tolist())); nr=np.array(h[1]); tg=np.array(h[0])+nr*.0085; J0=[np.array(B[f"thumb_0{j}{sf}"].head) for j in(1,2,3)]+[np.array(B[f"thumb_03{sf}"].tail)]; F=np.stack([axw,fr,pn],1)          # thumb: search the four natural joint angles
    FL=np.cross(J0[2]-J0[1],J0[3]-J0[2]); FL/=np.linalg.norm(FL); LIM=((-55,55),(-55,55),(-20,60),(-15,70),(-45,45))
    def chain(a):
        J=list(J0)
        rs=[(0,F[:,1],a[0]*g),(0,F[:,0],a[1]*g),(0,F[:,2],a[4]*g),(1,FL,a[2]),(2,FL,a[3])]
        for j,ax_,d in rs: Q=rot(ax_/np.linalg.norm(ax_),d); J=J[:j+1]+[J[j]+Q@(p-J[j]) for p in J[j+1:]]
        return J,rs
    def cost(a): J,_=chain(a); P=[J[j]+(J[j+1]-J[j])*s_ for j in(0,1,2) for s_ in(.4,.7,.95)]; tr_=C.get("thumb_r",1.); pen=min(0,dist(P,[.011*tr_]*3+[.0105*tr_]*3+[.0088*tr_]*3)); e=np.linalg.norm(J[3]-(J[3]-J[2])*.12-tg); return e+abs(min(0,pen))*3+2e-5*float(np.abs(a).sum()*.25)
    rg=np.random.default_rng(1); tries=[np.array([rg.uniform(*l) for l in LIM]) for _ in range(900)]; tries.sort(key=cost); best,bc=None,9.
    for t0 in tries[:8]:
        cur,cc,st=t0.copy(),cost(t0),12.
        while st>.6:
            im_=False
            for i in range(5):
                for sg in(1,-1):
                    t=cur.copy(); t[i]=np.clip(t[i]+sg*st,*LIM[i]); c=cost(t)
                    if c<cc-1e-7: cur,cc,im_=t,c,True
            if not im_: st/=2
        if cc<bc: best,bc=cur,cc
    print("BODY thumb start",[q.round(3).tolist() for q in J0],"target",tg.round(3).tolist())
    J,rs=chain(best); [turn(f"thumb_0{j+1}{sf}",ax_/np.linalg.norm(ax_),d) for j,ax_,d in rs]; print("BODY thumb"+sf,"angles",best.round(0).tolist(),"pad to button mm",round(float(np.linalg.norm(J[3]-(J[3]-J[2])*.12-tg))*1000,1))
if "lift" in T: x=B["Root"]; m=x.matrix.copy(); m.translation+=Vector(T["lift"]); x.matrix=m; ups()
for op,name,*a in T["do"]:
    {"turn":turn,"aim":aim,"flat":flat,"put":put_at,"reach":reach}[op](name,*a)
for g,sf in((1,"_l"),(-1,"_r")):          # fingers: curl about the axis across the knuckles, a little more for each outer finger
    kn=[B[f"{f}_01{sf}"].head.copy() for f in("index","middle","ring","pinky")]; ax=(kn[3]-kn[0]).normalized(); hd=B["hand"+sf].head.copy(); mid=(kn[1]+kn[2])/2; fw=(mid-hd).normalized(); pn=ax.cross(fw).normalized()*(1 if g>0 else -1)
    C=T["hand"+sf]
    if "part" in C: grip(sf,C); continue
    if "names" in sys.argv: print("BODY hand",sf,"across",[round(v,2) for v in ax],"forward",[round(v,2) for v in fw],"palm normal",[round(v,2) for v in pn])
    for i,f in enumerate(("index","middle","ring","pinky")):
        for j in(1,2,3): turn(f"{f}_0{j}{sf}",ax,g*C["curl"][i]*C["share"][j-1])
        if "spread" in C: turn(f"{f}_01{sf}",pn,C["spread"][i])
    for j,(axis,deg) in enumerate(C.get("thumb",())): turn(f"thumb_0{j+1}{sf}",{"across":ax,"forward":fw,"palm":pn}[axis],deg)
key(S.get("frames",40))
for l in rig.animation_data.action.layers if hasattr(rig.animation_data.action,"layers") else ():
    for s_ in l.strips:
        for cb in s_.channelbags:
            for fc in cb.fcurves:
                for kp in fc.keyframe_points: kp.interpolation="BEZIER"
for m in list(b.modifiers):
    if m.type=="MASK": b.modifiers.remove(m)
sc.frame_start,sc.frame_end=1,120; sc.frame_set(S.get("frames",40)); ups()
bi=b.vertex_groups["body"].index; ev=b.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh(); q=np.array([v.co[:] for v in ev.vertices]); inb=np.array([any(g.group==bi for g in v.groups) for v in b.data.vertices]); q=q[inb]
J=lambda n:[round(float(v),3) for v in B[n].head]; dz=float(q[:,2].min()); print("BODY",WHO,"height",round(float(np.ptp(q[:,2])),3),"feet at",round(dz,4),"shoulders wide",round(2*abs(B['upperarm_l'].head.x),3),"hip",J("thigh_l"),"knee",J("calf_l"),"ankle",J("foot_l"),J("foot_r"),"elbow",J("lowerarm_l"),J("lowerarm_r"),"wrist",J("hand_l"),J("hand_r"),"neck",J("neck_01"),"head",J("head"),flush=True)
b["feet"]=dz; b["who"]=WHO; bpy.ops.file.pack_all(); bpy.ops.wm.save_as_mainfile(filepath=OUT); print("BODY saved",flush=True)
