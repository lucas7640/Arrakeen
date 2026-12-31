# Pictures of Hayt on the film's skeleton at given frames, with the same lamps as shots.py. Never saves.
# blender -b --factory-startup FILM.blend --python-exit-code 1 --python film_look.py -- OUTDIR "p40@6480,back@6480" samples WxH
import bpy, sys, os, math, time
from mathutils import Vector, Matrix
A=sys.argv[sys.argv.index("--")+1:]; OUT,W,SM,RES=A; os.makedirs(OUT,exist_ok=True); D=bpy.data; s=bpy.context.scene; root=D.objects["167 | Hayt"]; M=1/1.5
for o in list(D.objects):
    if o.type in("LIGHT","CAMERA"): D.objects.remove(o)
w=D.worlds.new("w"); s.world=w; w.use_nodes=True; b=next(q for q in w.node_tree.nodes if q.type=="BACKGROUND"); b.inputs[0].default_value=(.45,.55,.70,1); b.inputs[1].default_value=.16
frame=D.objects.new("view",None); s.collection.objects.link(frame)                                              # turns with the view, stands where he stands
def lamp(loc,tgt,e,z,c):
    l=D.objects.new("l",D.lights.new("l","AREA")); l.data.energy,l.data.size,l.data.color=e,z,c; s.collection.objects.link(l); l.parent=frame; l.matrix_local=Matrix.LocRotScale(Vector(loc),(Vector(tgt)-Vector(loc)).to_track_quat("-Z","Y"),None)
lamp((-2.6,-2.9,2.4),(0,0,.9),260,.8,(1,.88,.74)); lamp((3.0,-2.2,1.2),(0,0,.9),34,2.2,(.72,.85,1)); lamp((1.9,2.2,2.3),(0,0,1),300,.6,(1,.84,.66)); lamp((-2.3,2.0,2.0),(0,0,1),95,.6,(.80,.88,1))
me=D.meshes.new("b"); n=24; prof=[(-14,0),(3.6,0)]+[(3.6+3*math.sin(t*math.pi/2/n),3-3*math.cos(t*math.pi/2/n)) for t in range(1,n+1)]+[(6.6,14)]; me.from_pydata([(x,y,z-.004) for y,z in prof for x in(-20,20)],[],[(2*i,2*i+1,2*i+3,2*i+2) for i in range(len(prof)-1)]); [setattr(p,"use_smooth",True) for p in me.polygons]
m=D.materials.new("b"); m.use_nodes=True; m.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value=(.15,.115,.085,1); m.node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value=.9; me.materials.append(m); o=D.objects.new("b",me); s.collection.objects.link(o); o.parent=frame
cam=D.objects.new("c",D.cameras.new("c")); s.collection.objects.link(cam); s.camera=cam; cam.parent=frame; cam.data.clip_start=.02; cam.data.sensor_fit="VERTICAL"; cam.data.sensor_height=24
s.render.engine="CYCLES"; pr=bpy.context.preferences.addons["cycles"].preferences; pr.compute_device_type="OPTIX"; pr.get_devices()
for d in pr.devices: d.use=d.type=="OPTIX"
if hasattr(s,"cycles_curves"): s.cycles_curves.shape="THICK"; s.cycles_curves.subdivisions=2
c=s.cycles; c.device="GPU"; c.samples=int(SM); c.use_denoising=True; c.max_bounces=12; c.use_adaptive_sampling=True; c.adaptive_threshold=.015; rx,ry=map(int,RES.split("x")); r=s.render; r.resolution_x,r.resolution_y,r.resolution_percentage=rx,ry,100; r.use_motion_blur=False; r.image_settings.media_type="IMAGE"; r.image_settings.file_format="PNG"; s.view_settings.view_transform="AgX"; s.view_settings.look="AgX - Medium High Contrast"; s.view_settings.exposure=0; r.use_persistent_data=True
# name: his turn in the picture (degrees), distance, eye height, target height, height of the picture in metres
V={"p0":(0,2.9,1.77,1.64,.74),"p40":(38,2.9,1.77,1.64,.74),"p40r":(-38,2.9,1.77,1.64,.74),"p90":(-90,2.9,1.77,1.64,.74),"back":(152,2.9,1.77,1.60,.80),"neck":(-120,2.2,1.80,1.62,.46),"cl":(-62,1.8,1.86,1.68,.26),"cr":(62,1.8,1.86,1.68,.26),"cf":(0,1.8,1.72,1.66,.26),"full":(24,5.4,1.10,.95,2.10)}
for q in W.split(","):
    n,f=q.split("@"); s.frame_set(int(f)); t,di,e,z,h=V[n]; R=root.matrix_world; frame.matrix_world=Matrix.Translation(R.translation)@Matrix.Rotation(R.to_euler().z-math.radians(t),4,"Z")
    head=frame.matrix_world.inverted()@(D.objects["Hayt 1.6.2 rig"].matrix_world@D.objects["Hayt 1.6.2 rig"].pose.bones["neck_01"].head); x,y=(head.x,head.y) if n!="full" else (0,0)
    a,k=Vector((x,y-di*M,e*M)),Vector((x,y,z*M)); cam.matrix_local=Matrix.LocRotScale(a,(k-a).to_track_quat("-Z","Y"),None); cam.data.lens=(k-a).length*1.5*24/h
    t0=time.time(); r.filepath=os.path.join(OUT,"%s_%s.png"%(n,f)); bpy.ops.render.render(write_still=True); print("SHOT",n,f,round(time.time()-t0,1),"s",flush=True)
