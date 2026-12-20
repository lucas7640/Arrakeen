from pathlib import Path
exec((Path(__file__).parent/'base.py').read_text(encoding='utf-8-sig'))
exec("def signature():"+ (out/'verify.py').read_text(encoding='utf-8-sig').split("def signature():")[1].split("print('Motion'")[0])
def record():
 h=hashlib.sha256()
 def tag(*p):h.update(repr(p).encode())
 tag(s.camera.name,s.frame_start,s.frame_end,s.render.fps,s.unit_settings.scale_length,s.view_settings.view_transform,s.view_settings.look,s.view_settings.exposure,s.view_settings.gamma)
 for o in sorted(s.objects,key=lambda o:o.name):
  tag(o.name,o.type,o.matrix_world[:],o.hide_render)
  d=o.data
  if o.type=='MESH':
   for col,prop,n,dtype in [(d.vertices,'co',3,np.float32),(d.loops,'vertex_index',1,np.int32),(d.polygons,'loop_start',1,np.int32)]:
    ar=np.empty(len(col)*n,dtype);col.foreach_get(prop,ar);h.update(ar.tobytes())
  if o.type=='LIGHT':tag(d.energy,d.color[:],d.type)
  if o.type=='CAMERA':tag(d.lens,d.clip_start,d.clip_end,d.sensor_width)
 for n in s.world.node_tree.nodes:
  tag(n.name,n.type)
  for i in n.inputs:
   val=getattr(i,'default_value',None)
   tag(i.name,list(val) if hasattr(val,'__len__') else val)
 return {'geometry_transforms_lights_camera':h.hexdigest(),'curves':signature(),'dunes':dunehash()}
if __name__=='__main__' and Path(D.filepath).stem=='Arrakis_Basic_Atreides':
 assert record()==json.loads((out/'original_identity.json').read_text()),'geometry, light, camera or animation mismatch'
 print('MATCH',record()['geometry_transforms_lights_camera'])
 print('Color slots',[(m.name,m.users) for m in D.materials if m.name.startswith('Palette')])

