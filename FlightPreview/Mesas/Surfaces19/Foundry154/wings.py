# The cockpit eye is the alignment datum shared with the source flight.
thop=import_asset(3,'Ornithopter 2.3')
craft=rootname(thop,'Ornithopter 2.3')
eye=get(thop,'| Pilot eye')
FI=Matrix(((0,0,-1,0),(-1,0,0,.78/U),(0,1,0,1.71/U),(0,0,0,1))).inverted()
lead=D.objects['Kestrel | Camera follower']
labels=['Duncan']+['Escort '+str(i) for i in range(1,5)]
active=[lead]+[D.objects['Return | '+n] for n in labels]
# Build lightweight, linked versions before binding the lead's gauges.
copies=[(thop,{o:o for o in thop.objects})]+[copy_kit(thop,home,'23 | '+x) for x in labels]
stored,park=copy_kit(thop,None,'23 | Folded hangar model')
for src,o in park.items():
 if 'parked' in src:
  data=list(src['parked'])
  if len(data)==4:o.rotation_quaternion=Quaternion(data)
  if len(data)==16:o.matrix_basis=Matrix([data[i:i+4] for i in range(0,16,4)])
parked=group('23 | North shelters',home)
for src in coll(392).objects:
 if src.type!='MESH' or src.hide_render:continue
 hide(src)
 o=D.objects.new('Stand '+src.name[8:10]+' | Folded 23',None);parked.objects.link(o)
 o.instance_type='COLLECTION';o.instance_collection=stored
 o.location=src.matrix_world.translation+Vector((.78,-5.6,.282))/U
 o.rotation_euler.z=-pi/2
say('parked',len(parked.objects))
sourcepanel={o.name:o for o in lead.children_recursive if o.parent==lead and (o.users_collection[0].name.startswith(('285','287','276')) or 'wash' in o.name.lower())}
oldvis={o for o in sourcepanel.values() if not o.hide_render and not o.hide_viewport}
mapped=set()
for o in thop.objects:
 if 'panel move' not in o:continue
 name=o.name.split('Panel | ',1)[-1]
 src=sourcepanel.get(name)
 if src not in oldvis:continue
 pm=list(o['panel move']);shift=Matrix([pm[i:i+4] for i in range(0,16,4)])
 src.matrix_parent_inverse=FI @ shift @ FI.inverted() @ src.matrix_parent_inverse
 mapped.add(src);hide(o)
say('instruments',len(mapped),'live',[o.name for o in mapped if o.animation_data or 'navigation' in o.name])
assert all(D.objects[q] in mapped for q in ('NJ | Heading-up navigation screen','NJ | Indicated speed','NJ | Moving horizon • bank and climb'))
# Existing track, instrument keyframes and wing channels remain untouched. Read a reduced stroke at the new ball joints.
wingcount=0
for idx,rig in enumerate(active):
 col,pairs=copies[idx];top=pairs[craft];orig=[o for o in rig.children_recursive if o.type in ('MESH','CURVE','FONT','LIGHT') and not o.hide_render and o not in mapped]
 for ob in orig:
  if ob.type=='LIGHT' and ob in oldvis:continue
  hide(ob)
 top.parent=rig;top.matrix_basis=FI
 for src,hinge in pairs.items():
  if 'parked' not in src:continue
  data=list(src['parked'])
  if len(data)==16:
   down=-.405 if idx>=2 else -.406
   limit=51.23 if idx>=2 else 30
   drive(hinge,'location',2,rig,'matrix_world[3][2]',f'{down/U}*min(1.0,max(0.0,({limit}-1.5*v)/4.5))')
   continue
  desc=src.name.split(' | ',1)[1]
  key=desc.split(' hinge ')[0]
  port='port' in desc
  name=('' if idx==0 else labels[idx-1]+' • ')+'NJ joint '+('L' if port else 'R')+' • '+key
  oldjoint=D.objects[name];assert oldjoint.parent==rig
  motion=D.objects.new('Stroke %02d | '%idx+desc,None);col.objects.link(motion);motion.empty_display_size=.04
  motion.parent=top;motion.location=hinge.location.copy()
  hinge.parent=motion;hinge.location=(0,0,0)
  drive(motion,'rotation_euler',0,oldjoint,'rotation_euler[2]','-0.45*v')
  wingcount+=1
 say('active',rig.name,len(orig))
assert wingcount==48
