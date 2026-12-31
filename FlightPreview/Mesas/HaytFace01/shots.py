# Stills of finished figures, lit like a game trailer. Never saves.
# blender -b --factory-startup FIGURE.blend --python shots.py -- OUTDIR shots samples WxH [with=OTHER.blend ...] [city=CITY.blend]
import bpy, sys, os, math, time, numpy as np
from mathutils import Vector
A=sys.argv[sys.argv.index("--")+1:]; OUT,W,SM,RES=A[:4]; W=W.split(","); os.makedirs(OUT,exist_ok=True); D=bpy.data; sc=bpy.context.scene; M=1/1.5; CITY=next((a[5:] for a in A if a.startswith("city=")),None)
for a in A:
    if a.startswith("with="):
        with D.libraries.load(a[5:]) as (x,y): y.collections=[c for c in x.collections if c!="HAIR_OLD"]
roots=[o for o in D.objects if o.type=="EMPTY" and o.parent is None and o.name in D.collections]; cols=[D.collections[r.name] for r in roots]
for c in list(sc.collection.children): sc.collection.children.unlink(c)
for r in roots: r.location=(0,0,0)
for o in list(D.objects):
    if o.type in("LIGHT","CAMERA"): D.objects.remove(o)
eyes={r.name:max((v[2] for c in r.children if c.name.endswith("| eyes") for v in c.bound_box),default=1.1)*1.5-.012 for r in roots}; made=[]
def show(c,x,y,t): o=D.objects.new("copy",None); o.instance_type="COLLECTION"; o.instance_collection=c; o.location=(x*M,y*M,0); o.rotation_euler=(0,0,math.radians(t)); sc.collection.objects.link(o); made.append(o)
n=24; prof=[(-14,0),(3.6,0)]+[(3.6+3*math.sin(t*math.pi/2/n),3-3*math.cos(t*math.pi/2/n)) for t in range(1,n+1)]+[(6.6,14)]; me=D.meshes.new("b"); me.from_pydata([(x,y,z) for y,z in prof for x in(-20,20)],[],[(2*i,2*i+1,2*i+3,2*i+2) for i in range(len(prof)-1)]); [setattr(p,"use_smooth",True) for p in me.polygons]; m=D.materials.new("b"); m.use_nodes=True; m.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value=(.15,.115,.085,1); m.node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value=.9; me.materials.append(m); sc.collection.objects.link(D.objects.new("b",me))
w=D.worlds.new("w"); sc.world=w; w.use_nodes=True; w.node_tree.nodes["Background"].inputs[0].default_value=(.45,.55,.70,1); w.node_tree.nodes["Background"].inputs[1].default_value=.16
def lamp(loc,tgt,e,s,c): l=D.objects.new("l",D.lights.new("l","AREA")); l.data.energy,l.data.size,l.data.color=e,s,c; l.location=loc; l.rotation_euler=(Vector(tgt)-Vector(loc)).to_track_quat("-Z","Y").to_euler(); sc.collection.objects.link(l)
if CITY:
    with D.libraries.load(CITY,link=False) as (a_,b_): b_.worlds=[x for x in a_.worlds if x!="World"][:1]; b_.lights=[x for x in a_.lights if x in("Raking sun","Wards | Sand bounce")]
    sc.world=b_.worlds[0]
    for l_ in b_.lights: o=D.objects.new("city "+l_.name,l_); sc.collection.objects.link(o); d_=Vector((.62,.77,-.16)) if l_.name.startswith("Raking") else Vector((0,.3,1)); o.rotation_euler=d_.to_track_quat("-Z","Y").to_euler()
else: lamp((-2.6,-2.9,2.4),(0,0,.9),260,.8,(1,.88,.74)); lamp((3.0,-2.2,1.2),(0,0,.9),34,2.2,(.72,.85,1)); lamp((1.9,2.2,2.3),(0,0,1),300,.6,(1,.84,.66)); lamp((-2.3,2.0,2.0),(0,0,1),95,.6,(.80,.88,1))
cam=D.objects.new("c",D.cameras.new("c")); sc.collection.objects.link(cam); sc.camera=cam; cam.data.clip_start=.02; sc.render.engine="CYCLES"; pr=bpy.context.preferences.addons["cycles"].preferences; pr.compute_device_type="OPTIX"; pr.get_devices()
for d in pr.devices: d.use=d.type=="OPTIX"
if hasattr(sc,"cycles_curves"): sc.cycles_curves.shape="THICK"; sc.cycles_curves.subdivisions=2
c=sc.cycles; c.device="GPU"; c.samples=int(SM); c.use_denoising=True; c.max_bounces=12; c.transmission_bounces=12; c.use_adaptive_sampling=True; c.adaptive_threshold=.015; rx,ry=map(int,RES.split("x")); sc.render.resolution_x,sc.render.resolution_y,sc.render.resolution_percentage=rx,ry,100; sc.view_settings.view_transform="AgX"; sc.view_settings.look="AgX - Medium High Contrast"; cam.data.sensor_fit="VERTICAL"; cam.data.sensor_height=24; sc.render.use_persistent_data=True
def shot(name,loc,tgt,h,put,f=None):
    """h = metres of height in the picture at the target"""
    if name not in W: return
    for o in made: D.objects.remove(o)
    made.clear(); [show(*p) for p in put]; loc,tgt=Vector(loc),Vector(tgt); cam.location=loc*M; cam.rotation_euler=(tgt-loc).to_track_quat("-Z","Y").to_euler(); d=(tgt-loc).length; cam.data.lens=d*24/h; cam.data.dof.use_dof=f is not None
    if f: cam.data.dof.focus_distance=f[0]*M; cam.data.dof.aperture_fstop=f[1]
    t0=time.time(); sc.render.filepath=os.path.join(OUT,name+".png"); bpy.ops.render.render(write_still=True); print("SHOT",name,round(time.time()-t0,1),"s",flush=True)
c0=cols[0]; z=eyes[roots[0].name]; H=z+.13
shot("turn",(0,-7,1.2),(0,0,H/2+.0),H+.28,[(c0,-1.02,0,10),(c0,.04,0,-48),(c0,1.08,.1,168)])
shot("hero",(-1.35,-3.3,.95),(0,0,H*.57),H*.98,[(c0,0,0,6)],(3.55,4.))
shot("bust",(-.55,-2.4,z-.02),(.0,0,z-.20),.92,[(c0,0,0,4)],(2.35,5.))
if os.environ.get("NOHOOD"): [setattr(o,"hide_render",True) for o in bpy.data.objects if any(q in o.name for q in("mantle","hood edge","shawl"))]
shot("face",(-.35,-1.6,z+.01),(0,-.02,z-.035),.42,[(c0,0,0,4)],(1.52,7.))
shot("back",(-1.5,-5.2,1.25),(0,0,H*.50),H*1.12,[(c0,0,0,168)])
shot("hands",(-.2,-2.6,1.05),(0,0,.92),.95,[(c0,0,0,0)])
shot("side",(3.2,-1.1,1.55),(.16,0,1.42),.75,[(c0,0,0,0)])
shot("side2",(-3.0,1.5,1.6),(-.16,0,1.42),.75,[(c0,0,0,0)])
shot("nape",(.5,2.4,1.9),(0,.05,1.52),.36,[(c0,0,0,0)])
for nm_,a_ in(("head_front",-12),("head_left",58),("head_side",92),("head_back",178),("head_right",-52)): shot(nm_,(math.sin(math.radians(a_))*2.4,-math.cos(math.radians(a_))*2.4,z+.03),(0,.03,z-.035),.54,[(c0,0,0,0)])
for nm_,a_ in(("h0",0),("h40",-38),("h40r",42),("h90",-90),("h150",-150)): shot(nm_,(math.sin(math.radians(a_))*2.4,-.07-math.cos(math.radians(a_))*2.4,z+.0),(0,-.07,z-.030),.40,[(c0,0,0,0)])
for nm_,a_ in(("m0",0),("m40",-38),("m150",-155)): shot(nm_,(math.sin(math.radians(a_))*2.8,-.05-math.cos(math.radians(a_))*2.8,z+.0),(0,-.05,z-.130),.66,[(c0,0,0,0)])
for nm_,t_ in(("p0",0),("p40",38),("p90",-90)): shot(nm_,(0,-2.9,z-.02),(0,0,z-.150),.74,[(c0,0,.0,t_)])
shot("hairline",(0,-2.3,z+.06),(0,-.07,z+.060),.13,[(c0,0,0,0)])
eo=next(o for o in roots[0].children if o.name.endswith("| eyes")); ep=np.empty(len(eo.data.vertices)*3,"f"); eo.data.vertices.foreach_get("co",ep); ep=ep.reshape(-1,3)*1.5; el=ep[ep[:,0]>(ep[:,0].min()+ep[:,0].max())/2]; el=(el.min(0)+el.max(0))/2; em=(ep.min(0)+ep.max(0))/2
for nm_,a_,h_,t_ in(("eyes_front",0,.125,em),("eyes_side",80,.060,el)): shot(nm_,(t_[0]+math.sin(math.radians(a_))*1.3,t_[1]-math.cos(math.radians(a_))*1.3,t_[2]+.01),(t_[0],t_[1]-(.012 if a_ else .0),t_[2]),h_,[(c0,0,0,0)])
shot("mouth",(-.22,-1.4,z-.04),(0,-.06,z-.078),.13,[(c0,0,0,0)])
shot("full",(-1.7,-5.2,1.0),(0,0,H*.50),H*1.12,[(c0,0,0,8)])
shot("boots",(-.9,-2.4,.55),(0,0,.27),.66,[(c0,0,0,8)])
shot("hand",(1.0,-1.9,1.05),(.34,-.10,.90),.36,[(c0,0,0,0)])
shot("low",(1.1,-3.0,.45),(0,0,H*.52),H*1.10,[(c0,0,0,-6)])
if len(cols)>1: k=len(cols); shot("group",(0,-8,1.3),(0,0,.98),2.25,[(q,(i-(k-1)/2)*1.12,0 if i%2 else .1,(-(i-(k-1)/2))*7) for i,q in enumerate(cols)])


