# Close look at the clasp: hands from the film camera, the same hands from the other side, and the face. Saves nothing. -- PREFIX [shots]
from pathlib import Path
exec((Path(__file__).resolve().parent/'lib.py').read_text('utf8'))
cp=bpy.context.preferences.addons['cycles'].preferences;cp.compute_device_type='OPTIX';cp.refresh_devices()
for d in cp.devices:d.use=d.type=='OPTIX'
s.cycles.samples=48;s.cycles.use_denoising=True;s.render.use_motion_blur=False;s.render.use_persistent_data=True;s.render.image_settings.media_type='IMAGE';s.render.image_settings.file_format='PNG';s.render.image_settings.color_depth='8';s.frame_set(6660);r=s.render;cam=s.camera
if 'shift' in args[1:]:
    E=D.objects.new('World shift',None);s.collection.objects.link(E);R0=[o for o in s.objects if o.parent is None and o is not E]
    for o in R0:o.parent=E;o.matrix_parent_inverse=Matrix()
    b4={o.name:o.matrix_world.translation.copy() for o in s.objects};E.location=(125,-6116,0);bpy.context.view_layer.update();s.frame_set(6660);bad=[(n,[round(v,1) for v in (D.objects[n].matrix_world.translation-p)]) for n,p in b4.items() if (D.objects[n].matrix_world.translation-p-Vector((125,-6116,0))).length>.01];print('CROP not shifted alike',len(bad),[(q,[(c.type,c.target and c.target.name) for c in D.objects[q[0]].constraints],D.objects[q[0]].parent.name) for q in bad[:14]]);print('CROP roots',len(R0),'camera now',[round(v,2) for v in cam.matrix_world.translation])
    pos=[mt.name for mt in D.materials if mt.node_tree and any(l.from_node.type=='NEW_GEOMETRY' and l.from_socket.name=='Position' for l in mt.node_tree.links)];print('CROP materials that use world position',len(pos),pos[:12])
def crop(tag,x0,x1,y0,y1,w):
    r.resolution_x,r.resolution_y,r.resolution_percentage=int(w/(x1-x0)),int(w/(x1-x0)*9/16),100;r.use_border=r.use_crop_to_border=True;r.border_min_x,r.border_max_x,r.border_min_y,r.border_max_y=x0,x1,1-y1,1-y0;r.filepath=args[0]+tag+'.png';bpy.ops.render.render(write_still=True);print('CROP',tag)
if 'hands' in args[1:]:crop('hands',.52,.70,.60,.95,900)
if 'face' in args[1:]:crop('face',.48,.60,.03,.27,900)
if 'far' in args[1:]:
    k=D.objects['Hayt 1.6.2 rig'];p=k.matrix_world@k.pose.bones['thumb_02_r'].head;c=D.objects.new('c',D.cameras.new('c'));s.collection.objects.link(c);v=(p-cam.matrix_world.translation);v.z=0;v.normalize();e=p+v*.25+Vector((0,0,.22));c.data.lens=35;c.data.clip_start=.01
    side=Vector((-v.y,v.x,0));e=p+side*(-.30)+Vector((0,0,.14));c.matrix_world=Matrix.LocRotScale(e,(p-e).to_track_quat('-Z','Y'),None);s.camera=c;r.use_border=False;r.resolution_x,r.resolution_y=900,900;r.filepath=args[0]+'far.png';s.view_settings.exposure+=.8;bpy.ops.render.render(write_still=True)
    c.matrix_world=Matrix.LocRotScale(p+side*.30+Vector((0,0,.14)),(-(side*.30+Vector((0,0,.14)))).to_track_quat('-Z','Y'),None);r.filepath=args[0]+'near.png';bpy.ops.render.render(write_still=True)
    for f in('thumb_01_r','thumb_02_r','thumb_03_r','index_01_r','index_02_r','index_03_r','middle_01_r','pinky_01_r','hand_r'):q=k.pose.bones[f];w=s.view_settings and (cam.matrix_world.inverted()@(k.matrix_world@q.tail));F=cam.data.view_frame(scene=s);print('CROP bone',f,'picture',round(.5+w.x/-w.z*-F[0].z/(2*F[0].x),3),round(.5-w.y/-w.z*-F[0].z/(2*F[0].y),3),'depth m',round(-w.z*1.5,3))