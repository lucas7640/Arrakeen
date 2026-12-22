# Strand hair for the 1.6.1 cast. Reads a finished 1.6.0 figure, never saves over it.
# blender -b --factory-startup FIGURE.blend --python-exit-code 1 --python groom.py -- OUT.blend [guides|full] [hero|mid|far]
import bpy, sys, os, math, numpy as np
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); import guides as gd
OUT,STAGE,LOD=(lambda a:a+["full","hero"][len(a)-1:])(sys.argv[sys.argv.index("--")+1:]); D=bpy.data; U=1.5
LODS=dict(hero=(1.,1.,1.),mid=(.26,2.0,.22),far=(.07,3.6,.0))                             # share of the strands, strand thickness, share of the fine extras
# ================================================================ style settings, one block per character
STYLE={"Alia, desert suit":dict(
    seed=7, part_x=-.012, crown=-.50,                                                     # off-centre part that ends in the crown whorl
    hairline_angle=(0,.20,.42,.62,.86,1.05,1.30,1.62,1.95,2.3,3.15), hairline_height=(.0655,.0685,.0690,.0630,.0435,.0180,-.0080,.0260,.0140,-.0420,-.0700), hairline_fade=.0095,
    edge_angle=(0,.30,.55,.78,.98,1.22), edge_height=(.0585,.0580,.0500,.0300,.0040,-.0320),   # how the front edge of the hair falls past the forehead and the temple
    lift=(.0050,.0225,.0020), end_z=-.37, front_shorter=.085, fall_width=(.101,.104,.094,.066), fall_thickness=(.034,.018),
    guides_per_side=230, part_guides=26, guide_points=24, locks_per_side=24, locks_note="48 large locks", lock_tightness=.74, lock_drift=.07, back_crossing=.16, loose_front=0, sweep_back=.050, lock_depth=.0060, lock_round=.0060, lock_length_variation=(.0,.13), wave_length=.150, wave_amount=.0095, layer_fill=.88, root_rise=.55, brow_height=(.0190,.0215,.0255,.0205),
    strand=dict(strands=118000, points=28, interpolation_guides=3,
        clumps=(("3 Medium clumps",10.,.68,.30,1.0,5),("4 Fine clumps",3.2,.60,.25,.5,6)),                 # name, spacing mm, strength, shape, tip spread mm, seed
        noise=(2.2,9.,2.,.10), frizz=.5, length_variation=.10, root_radius_mm=.042, tip_factor=.45,
        flyaways=2000, part_crossers=5000, back_crossers=7500, baby_hairs=1100, brow_hairs=560, upper_lashes=150, lower_lashes=70, scalp_dark=.72,
        melanin=.72, brow_melanin=.80, lash_melanin=.98, redness=.40, roughness=.30, random_color=.14, tip_lighter=.22, clump_variation=.06, strand_variation=.05, dust=.07),
)}
root=next(o for o in D.objects if o.type=="EMPTY" and o.parent is None and any(c.name.endswith("| head") for c in o.children)); K=root.name; col=D.collections[K]; cf=STYLE[K]; part={o.name.split(" | ")[-1]:o for o in root.children}
def get(o): a=np.empty(len(o.data.vertices)*3,"f"); o.data.vertices.foreach_get("co",a); return a.reshape(-1,3).astype(float)
p=get(part["eyes"]); x0=(p[:,0].min()+p[:,0].max())/2; e=[(q.min(0)+q.max(0))/2 for q in(p[p[:,0]>x0],p[p[:,0]<=x0])]; mid=(e[0]+e[1])/2*U; ln=e[0]-e[1]; yaw=math.atan2(ln[1],ln[0]); cy,sy=math.cos(yaw),math.sin(yaw); RZ=np.array(((cy,-sy,0),(sy,cy,0),(0,0,1.)))
loc=lambda q:(q*U-mid)@RZ; W=lambda l:l@RZ.T+mid
c=cf["strand"]; share,thick,extra=LODS[LOD]; c["strands"]=int(c["strands"]*share); c["root_radius_mm"]*=thick
for k in("part_crossers","back_crossers"): c[k]=max(300,int(c[k]*share))
for k in("flyaways","baby_hairs"): c[k]=max(60,int(c[k]*extra))
# the old hair stays in the file, hidden and never rendered, until the new one is approved
old=D.collections.new("HAIR_OLD"); bpy.context.scene.collection.children.link(old); old.hide_render=True; old.hide_viewport=True
for n in("hair solid",): o=part.pop(n); col.objects.unlink(o); old.objects.link(o); o.hide_render=True; o.name="HAIR_OLD "+o.name.replace(" | "," ")
faces=lambda o:[tuple(q.vertices) for q in o.data.polygons]; cv=[];ct=[];n=0
for k,o in part.items():
    if o.type=="MESH" and not any(s in k for s in("head","eyes","lashes","teeth","hand","glove","sole","boot","sleeve","knife","pouch","mask","knee","leg","thigh","patella","belt","wrist")): q=loc(get(o)); cv.append(q); ct+=[tuple(i+n for i in f) for f in faces(o)]; n+=len(q)
H=gd.Head(loc(get(part["head"])),faces(part["head"]),np.concatenate(cv),ct); scalp,go,G,SV,SD,SH=gd.build(H,cf,K,root,col,W,U)
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
if STAGE=="full": import strands; strands.build(K,root,col,cf,scalp,go,G,SH,H,part,get,loc,W,U,gd)
if os.path.exists(OUT): raise FileExistsError(OUT)
bpy.ops.wm.save_as_mainfile(filepath=OUT); print("GROOM saved",STAGE,flush=True)
