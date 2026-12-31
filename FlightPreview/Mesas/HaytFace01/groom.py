# Strand hair, brows, lashes and beards for the 1.6.2 cast. Reads a finished figure from finish.py, never saves over it.
# blender -b --factory-startup FIGURE.blend --python-exit-code 1 --python groom.py -- OUT.blend [guides|full] [hero|mid|far]
import bpy, sys, os, math, numpy as np
HERE=os.path.dirname(os.path.abspath(__file__)); sys.path[:0]=[HERE,os.path.join(os.path.dirname(HERE),"Cast161")]; import guides2 as gd
OUT,STAGE,LOD=(lambda a:a+["full","hero"][len(a)-1:])(sys.argv[sys.argv.index("--")+1:]); D=bpy.data; U=1.5
LODS=dict(hero=(1.,1.,1.),mid=(.26,2.0,.22),far=(.07,3.6,.0))                             # share of the strands, strand thickness, share of the fine extras
MEN=dict(part_crossers=0,back_crossers=0,flyaways=1500,baby_hairs=1500,brow_hairs=1050,brow_thick=1.60,brow_radius=.044,upper_lashes=170,lower_lashes=70,lash_scale=.86)
# ================================================================ style settings, one block per character
STYLE={"Hayt":dict(
    seed=23, part_x=.0, crown=.28, swept=(1.30,1.80),                                                     # long hair swept back from the forehead over the ears, loose part
    hairline_angle=(0,.18,.35,.55,.75,.95,1.15,1.32,1.62,1.95,2.3,3.15), hairline_height=(.0600,.0625,.0690,.0725,.0610,.0360,.0090,-.0150,.0300,.0160,-.0420,-.0700), hairline_fade=.0190,
    edge_angle=(0,.30,.60,.90,1.20,1.50,1.80), edge_height=(.0580,.0600,.0620,.0500,.0350,.0220,-.0300),
    lift=(.0045,.0165,.0050), end_z=-.315, front_shorter=.030, fall_width=(.096,.098,.090,.068), fall_thickness=(.036,.018),
    guides_per_side=230, part_guides=26, guide_points=24, locks_per_side=22, lock_tightness=.80, lock_drift=.055, back_crossing=.18, loose_front=0, sweep_back=.0, lock_depth=.0085, lock_round=.0085, lock_length_variation=(.0,.20), wave_length=.120, wave_amount=.0090, layer_fill=.88, root_rise=.55, brow_height=(.0135,.0172,.0208,.0168),
    lies_on=("long cape","standing collar","coat"),
    strand=dict(MEN,strands=105000, points=26, interpolation_guides=3,
        clumps=(("3 Medium clumps",10.5,.72,.30,1.0,5),("4 Fine clumps",3.4,.62,.25,.5,6)),
        noise=(2.4,9.,2.,.10), frizz=.6, length_variation=.14, root_radius_mm=.045, tip_factor=.45, scalp_dark=.70,
        melanin=.90, brow_melanin=.93, lash_melanin=.98, redness=.28, roughness=.30, random_color=.12, tip_lighter=.16, clump_variation=.05, strand_variation=.04, dust=.05),
    beard=dict(scale=1.,hairs=34000,top=(-.0465,-.0465,-.0480,-.0530,-.0550,-.0460,-.0290,.0020,.0400),mouth=-.068,bottom=-.146,fade=.013,length=.0130,moustache=.0095,radius_mm=.058,tuft=10,clump=.55,curl=.0010,skin_shadow=.74,look=dict(melanin=1.0,redness=.04,roughness=.33,random_color=.06,tip_lighter=.03,clump_variation=0.,strand_variation=.03,dust=.03))),
}
# Hayt with dark loose curls, after the four pictures of 21 December (hair only): swept back from the forehead, full at the sides, down to the collar
q=dict(STYLE["Hayt"]); q.update(end_z=-.205,front_shorter=.055,lift=(.0090,.0310,.0190),fall_width=(.122,.132,.120,.085),fall_thickness=(.050,.030),lock_tightness=.70,lock_drift=.10,lock_depth=.014,lock_round=.010,lock_length_variation=(.0,.34),wave_length=.070,wave_amount=.0120,loose_front=4,locks_per_side=30,guides_per_side=280,sweep_back=-.03)
C2=q; q["strand"]=dict(q["strand"],strands=88000,points=40,clumps=(("3 Medium clumps",12.5,.90,.12,.9,5),("4 Fine clumps",3.6,.55,.25,.5,6)),curls=(dict(lock=12.5,radius=11.5,start=.13,pitch=46.,root=.40,tip=1.15,random=.03,gather=.74,spread=2.2),),noise=(1.6,9.,2.,.06),frizz=.45,length_variation=.20,flyaways=1700,melanin=.94,redness=.22,tip_lighter=.10); STYLE["Hayt curls"]=q
# Hayt after the drawing Lucas called the most perfect depiction (hair and beard only): long dark waves, half of them forward over the shoulders, loose strands at the forehead, short stubble
q=dict(C2); q.update(end_z=-.400,front_shorter=.0,hairline_fade=.0140,lock_depth=.008,lift=(.0060,.0190,.0100),fall_width=(.106,.118,.122,.112),fall_thickness=(.044,.030),lock_drift=.07,lock_length_variation=(.0,.24),wave_length=.135,wave_amount=.0110,loose_front=0,sweep_back=.0,locks_per_side=28,guides_per_side=300,lies_on=("standing collar","coat","yoke","shoulder board"),
    front_fall=dict(reach=.66,share=.80,depth=.028,back=.085,x=(.088,.094,.108,.122,.122,.112)),
    tendrils=((((-.030,-.006,.074),(-.040,-.034,.062),(-.058,-.040,.040),(-.070,-.036,.012),(-.070,-.036,-.014),(-.084,-.034,-.026),(-.104,-.030,-.018)),70,.0024),(((-.022,-.008,.075),(-.026,-.036,.064),(-.040,-.044,.046),(-.046,-.044,.030),(-.038,-.046,.022)),40,.0016),(((.032,-.005,.074),(.046,-.030,.066),(.064,-.034,.046),(.084,-.026,.030),(.106,-.022,.030),(.122,-.020,.014),(.118,-.022,-.002)),70,.0024),(((.040,-.002,.070),(.060,-.022,.052),(.077,-.026,.018),(.080,-.030,-.022),(.072,-.036,-.058),(.062,-.042,-.072)),55,.0020)))
q["strand"]=dict(C2["strand"],strands=112000,points=44,clumps=(("3 Medium clumps",12.,.80,.42,1.2,5),("4 Fine clumps",4.,.55,.25,.5,6)),curls=(dict(lock=12.,radius=9.0,start=.24,pitch=82.,root=.08,tip=1.45,random=.02,gather=.76,gather_shape=.42,spread=1.8),),noise=(1.9,9.,2.,.06),frizz=.35,length_variation=.11,flyaways=1500,melanin=.92,redness=.30,tip_lighter=.12)
q["beard"]=dict(q["beard"],hairs=27000,length=.0064,moustache=.0041,radius_mm=.053,clump=.25,curl=.0005,skin_shadow=.50,mouth=-.0775,lip_up=.0108,lip_low=.0122,lip_side=.0285,top=(-.0583,-.0586,-.0590,-.0590,-.0575,-.0480,-.0310,.0020,.0400)); q.update(hairline_height=(.0600,.0615,.0640,.0640,.0560,.0350,.0090,-.0150,.0300,.0160,-.0420,-.0700)); q["strand"].update(roughness=.42,scalp_dark=.93); STYLE["Hayt long"]=q
# Hayt's second face: hair and beard between the three photos. Swept back with loose waves, to the shoulders, a few locks in front; dark brown, lighter where the sun gets at the ends; medium beard, neat on the cheeks, low and off the lips
q=dict(STYLE["Hayt long"]); q.update(seed=47,end_z=-.300,rag=.45,hairline_fade=.0175,hairline_height=(.0612,.0626,.0660,.0692,.0612,.0385,.0100,-.0150,.0300,.0160,-.0420,-.0700),edge_height=(.0620,.0640,.0660,.0540,.0370,.0230,-.0300),lift=(.0060,.0200,.0110),fall_width=(.108,.120,.120,.100),fall_thickness=(.046,.030),lock_drift=.085,lock_depth=.010,lock_length_variation=(.0,.30),wave_length=.105,wave_amount=.0125,brow_height=(.0128,.0163,.0196,.0160),
    front_fall=None,
    tendrils=((((-.034,-.004,.078),(-.046,-.032,.064),(-.062,-.036,.040),(-.074,-.030,.010),(-.076,-.030,-.020),(-.086,-.028,-.040)),75,.0026),(((.036,-.004,.077),(.050,-.028,.064),(.066,-.032,.042),(.078,-.026,.016),(.080,-.028,-.012)),65,.0024)))
q["strand"]=dict(q["strand"],strands=108000,curls=(dict(lock=12.,radius=10.0,start=.30,pitch=64.,root=.12,tip=1.40,random=.02,gather=.74,gather_shape=.35,spread=2.0),),flyaways=1600,melanin=.91,redness=.30,tip_lighter=.13,clump_variation=.05,brow_hairs=1350,brow_thick=1.80,brow_melanin=.96)
q["beard"]=dict(q["beard"],seed=17,hairs=34000,length=.0142,moustache=.0085,moustache_dense=1.9,cheek_round=.012,radius_mm=.055,tuft=12,clump=.55,curl=.0016,fade=.013,bottom=-.150,skin_shadow=.66,mouth=-.0785,lip_up=.0098,lip_low=.0122,lip_side=.0290,top=(-.0585,-.0583,-.0576,-.0555,-.0545,-.0470,-.0330,-.0050,.0340),look=dict(melanin=.93,redness=.26,roughness=.36,random_color=.10,tip_lighter=.16,clump_variation=0.,strand_variation=.07,dust=.03)); STYLE["Hayt mix"]=q
# Version 2 (Lucas, 2026-12-30: "The face is great. The only change is that the hair on the mustache needs to go a little bit closer to the nose")
q=dict(STYLE["Hayt mix"]); q["beard"]=dict(q["beard"],top=(-.0566,-.0550,-.0541,-.0538,-.0540,-.0470,-.0330,-.0050,.0340),philtrum=.50,moustache_dense=2.4); STYLE["Hayt mix 2"]=q
# Version 3 (Lucas, 2026-12-30: "Make the side profile look more like this"): same hair and beard on the head from profile.py; the two loose locks lie closer to the forehead, the mustache follows the nose
q=dict(STYLE["Hayt mix 2"]); q["beard"]=dict(q["beard"],top=(-.0555,-.0542,-.0536,-.0537,-.0540,-.0470,-.0330,-.0050,.0340)); q["tendrils"]=((((-.034,.004,.078),(-.046,-.017,.064),(-.062,-.010,.040),(-.074,.008,.010),(-.077,.018,-.020),(-.084,.022,-.040)),75,.0026),(((.036,.004,.077),(.050,-.014,.064),(.066,-.006,.042),(.078,.010,.016),(.081,.018,-.012)),65,.0024)); STYLE["Hayt mix 3"]=q
# Paul: short dark waves under the hood, only the forelocks show
q=dict(STYLE["Hayt"]); q.pop("beard"); q.update(seed=31,crown=.20,end_z=-.098,front_shorter=.050,hairline_fade=.0130,hairline_height=(.0560,.0575,.0600,.0590,.0500,.0310,.0070,-.0170,.0300,.0160,-.0420,-.0700),lift=(.0035,.0085,.0040),fall_width=(.086,.084,.078,.060),fall_thickness=(.022,.012),lock_tightness=.62,lock_drift=.075,lock_depth=.0050,lock_round=.0060,lock_length_variation=(.0,.38),wave_length=.060,wave_amount=.0060,locks_per_side=24,guides_per_side=200,guide_points=18,ignore=("mantle","hood edge","shawl","neck wrapping"),lies_on=("coat",),
    tidy=.24,tendril_lie=.0055,tendrils=((((.040,.074),(.052,.056),(.061,.034),(.066,.012),(.067,-.006)),300,.0062),(((.030,.077),(.040,.060),(.051,.043),(.058,.026),(.060,.012)),320,.0066),(((.018,.078),(.026,.062),(.037,.046),(.045,.032),(.047,.021)),300,.0064),(((.008,.078),(.012,.062),(.020,.047),(.025,.036),(.024,.027)),240,.0056),(((.000,.078),(-.003,.062),(-.010,.047),(-.017,.034),(-.019,.024)),300,.0062),(((-.010,.078),(-.017,.062),(-.028,.046),(-.037,.031),(-.041,.018)),320,.0066),(((-.022,.077),(-.031,.060),(-.043,.043),(-.052,.026),(-.056,.009)),320,.0066),(((-.036,.075),(-.047,.057),(-.057,.036),(-.064,.014),(-.066,-.004)),300,.0062),(((.004,.078),(.006,.064),(.004,.052),(.007,.042)),150,.0040),(((-.028,.077),(-.034,.062),(-.038,.050),(-.036,.040)),150,.0040)))
q["strand"]=dict(q["strand"],strands=46000,points=20,clumps=(("3 Medium clumps",9.,.72,.35,1.0,5),("4 Fine clumps",3.4,.55,.25,.5,6)),flyaways=60,baby_hairs=900,melanin=.93,brow_melanin=.92,redness=.26,roughness=.40,tip_lighter=.12,scalp_dark=.85,length_variation=.20); STYLE["Paul young"]=q
# Paul at 35: short, neat, combed back from a natural hairline, close at the sides; shaved a day ago
q=dict(q); q.pop("tendrils"); q.update(seed=37,cut=((-.060,.000,.030,.055,.075,.110),(.012,.014,.022,.036,.046,.050)),hairline_angle=(0,.18,.35,.55,.75,.95,1.15,1.32,1.45,1.62,1.80,2.0,2.3,3.15),hairline_height=(.0560,.0572,.0600,.0600,.0460,.0180,-.0150,-.0380,.0230,.0300,.0140,-.0280,-.0500,-.0640),hairline_fade=.0150,lift=(.0060,.0120,.0030),lock_tightness=.45,lock_drift=.10,lock_depth=.0030,lock_round=.0030,wave_length=.090,wave_amount=.0022,locks_per_side=34,guides_per_side=260,
    beard=dict(scale=1.,hairs=21000,top=(-.0605,-.0605,-.0610,-.0615,-.0600,-.0500,-.0330,.0000,.0380),mouth=-.0765,lip_up=.0085,lip_low=.0105,lip_side=.0290,bottom=-.150,fade=.014,length=.0010,moustache=.0009,radius_mm=.040,tuft=10,clump=.0,curl=.0,points=4,skin_shadow=.17,look=dict(melanin=.98,redness=.10,roughness=.45,random_color=.08,tip_lighter=.0,clump_variation=0.,strand_variation=.03,dust=.10)))
q["strand"]=dict(q["strand"],strands=60000,points=14,clumps=(("3 Medium clumps",7.,.42,.35,1.0,5),("4 Fine clumps",2.8,.40,.25,.5,6)),noise=(1.0,9.,2.,.06),frizz=.35,flyaways=120,length_variation=.16,root_rise=.7,melanin=.95,brow_melanin=.94,redness=.22,scalp_dark=.90); STYLE["Paul"]=STYLE["Paul at the controls"]=q
root=next(o for o in D.objects if o.type=="EMPTY" and o.parent is None and any(c.name.endswith("| head") for c in o.children)); K=root.name; col=D.collections[K]; cf=dict(STYLE[os.environ.get("HAIR_STYLE",K)]); exec(os.environ.get("HAIR_TRY","")); part={o.name.split(" | ")[-1]:o for o in root.children}
def get(o): a=np.empty(len(o.data.vertices)*3,"f"); o.data.vertices.foreach_get("co",a); return a.reshape(-1,3).astype(float)
p=get(part["eyes"]); x0=(p[:,0].min()+p[:,0].max())/2; e=[(q.min(0)+q.max(0))/2 for q in(p[p[:,0]>x0],p[p[:,0]<=x0])]; mid=(e[0]+e[1])/2*U; ln=e[0]-e[1]; yaw=math.atan2(ln[1],ln[0]); cy,sy=math.cos(yaw),math.sin(yaw); RZ=np.array(((cy,-sy,0),(sy,cy,0),(0,0,1.)))
loc=lambda q:(q*U-mid)@RZ; W=lambda l:l@RZ.T+mid
c=cf["strand"]; share,thick,extra=LODS[LOD]; c["strands"]=int(c["strands"]*share); c["root_radius_mm"]*=thick
for k in("part_crossers","back_crossers"): c[k]=max(300,int(c[k]*share)) if c[k] else 0
for k in("flyaways","baby_hairs"): c[k]=max(60,int(c[k]*extra))
# the old hair stays in the file, hidden and never rendered, until the new one is approved
old=D.collections.new("HAIR_OLD"); bpy.context.scene.collection.children.link(old); old.hide_render=True; old.hide_viewport=True
for n in [q for q in("hair solid",) if q in part]: o=part.pop(n); col.objects.unlink(o); old.objects.link(o); o.hide_render=True; o.name="HAIR_OLD "+o.name.replace(" | "," ")
faces=lambda o:[tuple(q.vertices) for q in o.data.polygons]; cv=[];ct=[];n=0
for k,o in part.items():
    if o.type=="MESH" and not any(s in k for s in(*cf.get("ignore",()),"head","eyes","lashes","teeth","hand","glove","sole",*(() if cf.get("front_fall") else ("yoke",)),"boot","sleeve","knife","pouch","mask","knee","leg","thigh","patella","belt","wrist","cuff","trousers","skirt","sash","clasp","disc","piping","buckle","shoulder board edge","chest disc","strap","hem edge","collar edge")): q=loc(get(o)); cv.append(q); ct+=[tuple(i+n for i in f) for f in faces(o)]; n+=len(q)
H=gd.Head(loc(get(part["head"])),faces(part["head"]),np.concatenate(cv),ct); scalp,go,G,SV,SD,SH=gd.build(H,cf,K,root,col,W,U)

if STAGE=="full": import strands2 as strands; strands.build(K,root,col,cf,scalp,go,G,SH,H,part,get,loc,W,U,gd)
if STAGE=="full":
    hd=part["head"]; P=loc(get(hd)); at=hd.data.attributes["under"]; un=np.empty(len(P),"f"); at.data.foreach_get("value",un); x=np.abs(P[:,0]); by=np.interp(x,(.010,.022,.040,.0535),cf["brow_height"]); un=np.maximum(un,.42*np.exp(-((P[:,2]-by)/.0042)**2)*gd.sst(x,.008,.014)*(1-gd.sst(x,.046,.056))*(P[:,1]<0))
    if "beard" in cf:
        import beard, strands2 as strands; bc=dict(cf["beard"]); bc["hairs"]=int(bc["hairs"]*share); bc["radius_mm"]*=thick; q,nb=beard.build(K,root,col,bc,H,part,get,loc,W,U,gd,strands); un=np.maximum(un,q); print("BEARD",nb,"hairs",flush=True)
    at.data.foreach_set("value",un.astype("f"))
hd=loc(get(part["head"])); e_=np.abs(hd[(np.abs(hd[:,0])>.066)&(hd[:,1]>.05)&(hd[:,1]<.13)]); print("HEAD top",hd[:,2].max().round(3),"half width",np.abs(hd[hd[:,2]>.02][:,0]).max().round(3),"back",hd[hd[:,2]>0][:,1].max().round(3),"eyes apart",round(float(np.linalg.norm(ln))*U,4),"chin z",hd[(np.abs(hd[:,0])<.01)&(hd[:,1]<.03)][:,2].min().round(3),flush=True)
bpy.ops.wm.save_as_mainfile(filepath=OUT); print("GROOM saved",STAGE,flush=True)








