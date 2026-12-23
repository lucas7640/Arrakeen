import bpy,sys,os,math,numpy as np
from mathutils import Vector
A=sys.argv[sys.argv.index("--")+1:]; D=bpy.data; sc=bpy.context.scene; U=1.5; show=A[1].split(","); root=next(o for o in D.objects if o.type=="EMPTY" and o.parent is None); Z=np.load(r"C:\Users\Lucas\ChatGPT\Arrakis\FlightPreview\Mesas\Cast162\cockpit\ornithopter23_pilot_space.npz"); low=root.get("low",0.)
for o in D.objects:
    if o.type in("MESH","CURVES"): o.hide_render=o.hide_render or o.name.split(" | ")[-1] not in show and "all" not in show or ("pov" in show and any(w in o.name.split(" | ")[-1].lower() for w in("head","eye","lash","teeth","hair","brow","hood","neck","scalp")))
def mat(n,c,r,m=0): q=D.materials.new(n); q.use_nodes=True; p=q.node_tree.nodes["Principled BSDF"]; p.inputs["Base Color"].default_value=(*c,1); p.inputs["Roughness"].default_value=r; p.inputs["Metallic"].default_value=m; return q
blk=mat("rubber",(.022,.022,.024),.5); sea=mat("seat",(.09,.075,.06),.65); met=mat("met",(.05,.055,.06),.4,.6)
for k in [k[:-2] for k in Z.files if k.endswith("|v")]:
    if not any(w in k for w in("grip","Grip","seat","Panel cross","Panel housing","Panel post","Panel visor","Cabin floor","Side consoles")): continue
    v=(Z[k+"|v"]+np.array((0,0,1.11-low)))/U; me=D.meshes.new(k); me.from_pydata(v.tolist(),[],[tuple(dict.fromkeys(int(i) for i in f)) for f in Z[k+"|f"]]); me.materials.append(blk if "rip" in k else sea if "seat" in k else met); sc.collection.objects.link(D.objects.new("cockpit "+k,me))
w=D.worlds.new("w"); sc.world=w; w.use_nodes=True; w.node_tree.nodes["Background"].inputs[0].default_value=(.62,.60,.58,1); w.node_tree.nodes["Background"].inputs[1].default_value=.55
l=D.objects.new("s",D.lights.new("s","SUN")); l.data.energy=2.6; l.data.angle=.03; l.data.color=(1,.90,.76); l.rotation_euler=Vector((-.5,.35,-1)).to_track_quat("-Z","Y").to_euler(); sc.collection.objects.link(l)
cam=D.objects.new("c",D.cameras.new("c")); sc.collection.objects.link(cam); sc.camera=cam; cam.data.clip_start=.02; sc.render.engine="CYCLES"; pr=bpy.context.preferences.addons["cycles"].preferences; pr.compute_device_type="OPTIX"; pr.get_devices(); [setattr(d,"use",d.type=="OPTIX") for d in pr.devices]; sc.cycles.device="GPU"; sc.cycles.samples=int(A[2]); sc.cycles.use_denoising=True; rx,ry=map(int,A[3].split("x")); sc.render.resolution_x,sc.render.resolution_y,sc.render.resolution_percentage=rx,ry,100; sc.view_settings.view_transform="AgX"; sc.view_settings.look="AgX - Medium High Contrast"; os.makedirs(A[0],exist_ok=True)
E=np.array((0,0,1.11-low)); S={"pov":((0,-.04,.07),(0,-.50,-.42),20),"left":((.12,-.10,-.05),(.24,-.45,-.45),45),"right":((-.12,-.10,-.05),(-.24,-.45,-.45),45),"front":((.62,-.95,-.25),(.24,-.44,-.45),55),"side":((1.9,-.55,-.10),(0,-.15,-.45),38),"three":((1.25,-1.75,.25),(0,-.12,-.42),34),"lap":((0,-.03,.07),(0,-.33,-.62),24)}
for k in A[4].split(","):
    a,t,f=S[k]; a=Vector(((np.array(a)+E)/U).tolist()); t=Vector(((np.array(t)+E)/U).tolist()); cam.location=a; cam.rotation_euler=(t-a).to_track_quat("-Z","Y").to_euler(); cam.data.lens=f; sc.render.filepath=os.path.join(A[0],k+".png"); bpy.ops.render.render(write_still=True); print("SHOT",k,flush=True)
