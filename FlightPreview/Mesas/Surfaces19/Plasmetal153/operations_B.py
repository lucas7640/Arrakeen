def snapshot():
 s=bpy.context.scene
 signature=hashlib.sha256()
 views=[(t.frame,t.name,t.camera.name if t.camera else '') for t in s.timeline_markers]
 for a in sorted(bpy.data.actions,key=lambda a:a.name):
  signature.update(a.name.encode())
  for layer in a.layers:
   for strip in layer.strips:
    for ch in strip.channelbags:
     for f in ch.fcurves:
      signature.update((f.data_path+str(f.array_index)).encode())
      v=np.empty(2*len(f.keyframe_points),np.float32)
      for key in ('co','handle_left','handle_right'):
       f.keyframe_points.foreach_get(key,v);signature.update(v.tobytes())
 return (s.camera.name,s.frame_start,s.frame_end,sorted(views),signature.hexdigest())




exec((P/'library.py').read_text('utf-8-sig'))
def seedval(name):
 return int.from_bytes(hashlib.sha256(name.encode()).digest()[:4],'big')/2**32
exec((P/'industry_B.py').read_text('utf-8-sig'))
def select_material(ob,n):
 alt=site_select(ob,n)
 if alt:return alt
 if n=='Study • Date wood':
  return (0 if ob.name.startswith('Planks') else 2 if ob.name=='Wooden seat' else 1),'Residential sheet, grille, seat and shade kit'
 if n=='Wards | Palm lattice':
  return 1,'Residential screens, stall frames and shade supports'
 if n=='Basin | Palm lattice' and any(c.name.split(' |')[0] in ('113','379','171','172','173','119','223','222','227','132','155') for c in ob.users_collection):
  return 1,'Lattice on apartments, guest houses, markets and service buildings'
 if n=='Basin | Cedar' and ob.name=='Kit | stall':
  return 1,'Stall frame'
 if n=='Basin | Beaten copper' and ob.name.startswith('Module • Cottage'):
  return 2,'Solid door leaf only, matched to the satin sheet study'
 if n=='Basin | Citadel • Cast apron':
  for c in ob.users_collection:
   if c.name.startswith('Underworks |'):return 3,'Historic Harkonnen cast mass'
   if c.name in ('Ritual | Palace substructure','Ritual | Temple substructure'):return 4,'Exposed old casemate and battered wall'
def gather():
 records=[];fake={}
 for o in D.objects:
  for i,sl in enumerate(o.material_slots):
   if not sl.material:continue
   n=sl.material.name;sel=select_material(o,n)
   if not sel:continue
   k,why=sel
   if n=='Basin | Beaten copper':assert sum(len(f.vertices) for f in o.data.polygons if f.material_index==i)==24
   assert sl.link=='DATA' and not o.library and not o.data.library
   fake[n]=sl.material.use_fake_user
   records.append(dict(object=o.name,index=i,link=sl.link,mesh=o.data.name,old=n,new=names[k],reason=why,seed_old=o.get('arr_seed_153'),seed=seedval(o.name)))
 return dict(slots=records,fake=fake,placements=[],parked=[],added=[])
def switch(man,forward):
 # Check the entire shared-slot inventory before the first write.
 first,second=('old','new') if forward else ('new','old')
 users={(e['object'],e['index']) for e in man['slots']}
 changed={(e['mesh'],e['index']) for e in man['slots']}
 for o in D.objects:
  if not o.data:continue
  for i,sl in enumerate(o.material_slots):
   if sl.link=='DATA' and (o.data.name,i) in changed:assert (o.name,i) in users,(o.name,i)
 for e in man['slots']:
  o=D.objects[e['object']];sl=o.material_slots[e['index']]
  assert o.data.name==e['mesh'] and sl.link==e['link'] and hue(sl.material)==e[first],e
  assert e[second] in D.materials
 if forward:
  for n in man['fake']:D.materials[n].use_fake_user=True
 for e in man['slots']:
  o=D.objects[e['object']];sl=o.material_slots[e['index']]
  if hue(sl.material)!=e[second]:sl.material=D.materials[e[second]]
  if forward:o['arr_seed_153']=e['seed']
  elif e['seed_old'] is None:
   if 'arr_seed_153' in o:del o['arr_seed_153']
  else:o['arr_seed_153']=e['seed_old']
 if not forward:
  for n,f in man['fake'].items():D.materials[n].use_fake_user=f
 for e in man['slots']:assert hue(D.objects[e['object']].material_slots[e['index']].material)==e[second]
def inv():
 return [(o.name,i,hue(sl.material),sl.link) for o in D.objects for i,sl in enumerate(o.material_slots)]
