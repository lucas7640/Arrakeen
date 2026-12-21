carr=import_asset(2,'Harvester carrier v01')
tern=D.objects['Tern • control']
oldhoist=D.objects['Tern • hoist | Basalt']
for o in tern.children_recursive:hide(o)
def get(c,k):return next(o for o in c.objects if o.name.endswith(k))
root=get(carr,'| Root');load=get(carr,'(moves the lifting frame)');cables=get(carr,'| Cables')
design=json.loads(root['design_values_m']);lo=design['lowered_z'];hi=design['docked_z']
root.parent=tern;root.matrix_basis=Matrix.Rotation(-pi/2,4,'Z')
# The second craft holds a lowered lift over the parked crawler in lane 05.
def copy_kit(c,group,tag):
 target=D.collections.new(tag)
 if group:group.children.link(target)
 pair={}
 for src in c.objects:
  ob=src.copy();ob.name=tag+' | '+src.name.split(' | ',1)[-1];target.objects.link(ob);pair[src]=ob
 for a,b in pair.items():
  b.parent=pair.get(a.parent)
 return target,pair
spare,dups=copy_kit(carr,home,'Bay 05')
dups[root].location=pos(3768,-14771,32.32-lo);dups[load].location.z=lo/U;dups[cables].scale.z=(1.2+hi-lo)/U
u='max(0.0,min(1.0,(v-0.004)/0.996))'
drive(load,'location',2,oldhoist,'scale[2]',f'{hi/U} + {(lo-hi)/U}*'+u)
drive(cables,'scale',2,oldhoist,'scale[2]',f'{1.2/U} + {(hi-lo)/U}*'+u)
say('carrier',hi,lo)
