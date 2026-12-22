# Non-destructive site-specific overrides. Build as a separate material library.
if len(names)==6:names.extend(['ARR19 • Reclamation | Washed blue','ARR19 • Reclamation | Shaded enamel','ARR19 • Foundry | Silt','ARR19 • Foundry | Pale casting','ARR19 • Foundry | Fired aggregate','ARR19 • Reclamation | District condenser'])
def make_sites():
 g,I,O=group('SURF_04 • Desiccated blue enamel',{'Bleach':.79,'Sand':.93,'Stripe':.4,'Rim height':.21},dict(Color='c',Roughness=0.,Metallic=0.))
 p,up,wind,z,d,seed=common()
 # z is in site metres. An original glazed strip survives below the upper lip.
 flake=noise(p,.297,3,.63,.16,'Graded, wind-scoured deposits • 3.37 m')
 scour=noise(vop('MULTIPLY',p,(1.,1.,.27)),.94,3,.56,.07,'Faded streaks')
 high=ramp(add(z,mul(flake,2.7)),mul(100,I['Rim height']),add(mul(100,I['Rim height']),8.2))
 edge=mul(one(high),I['Stripe'])
 facing=ramp(add(mul(.2,wind),up),-.45,1.)
 bleach=mul(I['Bleach'],add(.67,mul(.27,facing),mul(.1,high),mul(.07,flake)))
 faded=mix(bleach,(.078,.587,1.),(.513,.547,.525),'Chalked enamel')
 sand=ramp(add(mul(.41,facing),mul(.31,high),mul(.42,flake),mul(scour,.26),-.143,mul(-.51,edge)),.21,1.10)
 sand=mul(I['Sand'],sand)
 c=mix(sand,faded,(.704,.53,.358),'Bleached cap')
 c=mix(mul(.44,edge),c,(.061,.427,.795))
 close(O,Color=c,Roughness=add(.46,mul(.34,sand)),Metallic=mul(up,0.))
 surface(6,g,(.51,.52,.47),.71,0,Bleach=.58,Sand=.91,Stripe=.99,**{'Rim height':.248})
 surface(11,g,(.438,.471,.464),.73,0,Bleach=.84,Sand=.93,Stripe=.26,**{'Rim height':.009})
 surface(7,g,(.32,.499,.56),.58,0,Bleach=.49,Sand=.61,Stripe=1.0,**{'Rim height':.61})
 g,I,O=group('SURF_04 • Works | Kiln-cured plascement',{'Exposure':.57,'Dust':.56,'Oxide':.43},dict(Color='c',Roughness=0.))
 p,up,wind,z,d,seed=common()
 wide=noise(p,.046,3,.52,name='Large cast lifts')
 stain=noise(vop('MULTIPLY',p,(1.,1.,.18)),.32,2.5,.6,name='Heat streaks below the lips')
 face=ramp(add(mul(.71,up),mul(.31,wind),.21),-.36,.99)
 age=mul(I['Exposure'],add(.52,mul(.44,face),mul(.16,wide)))
 raw=mix(I['Oxide'],(.134,.103,.082),(.38,.144,.052),'Fired core')
 c=mix(age,raw,(.635,.478,.309),'Upper faces bleach first')
 stack=mul(ramp(z,242.,443.),ramp(up,-.65,.17))
 c=mix(mul(stack,.59,add(.66,mul(.51,stain))),c,(.102,.082,.063))
 shelf=mul(I['Dust'],ramp(up,.19,.93),add(.59,mul(.56,wide)))
 c=mix(shelf,c,(.691,.527,.377),'Powder on ledges')
 close(O,Color=c,Roughness=add(.66,mul(.13,wide),mul(.074,shelf)))
 surface(8,g,(.351,.268,.196),.72,0,Exposure=.56,Dust=.56,Oxide=.16)
 surface(9,g,(.528,.398,.272),.75,0,Exposure=.78,Dust=.63,Oxide=.31)
 surface(10,g,(.384,.22,.126),.76,0,Exposure=.38,Dust=.45,Oxide=.82)
def site_select(ob,n):
 if ob.name.startswith('Reclamation • covered cisterns'):
  if n=='Palette | 01 Fremen light blue':return 6,'Cistern roofs and filtration hall, sun-faded blue'
  if n=='Basin | Distillate':return 7,'Shaded band below domes'
 if ob.name.startswith('Research • water |'):
  if n=='Basin | Distillate':return 6,'Adjoining water institute dome'
  if n=='Palette | 01 Fremen light blue':return 7,'Water institute fascia'
 if ob.name=='Module • Water' and n=='Basin | Tarnished copper':return 11,'District condenser rings and sheltered entrance'
 if any(t.name.split(' |')[0] in ('222','301','395','404','405','406') for t in ob.users_collection):
  loc=local(ob.matrix_world@Vector(ob.bound_box[0]))
  if max((ob.matrix_world@Vector(v)).y for v in ob.bound_box)<0:
   if n=='Basin | Citadel • Scoured shale':return 8,'Quieter sand-toned refinery casing'
   if n in ['Basin | Citadel • Kiln beds','Basin | Warm adobe']:return 9,'Bleached factory plinths and walls'
   if n=='Basin | Citadel • Scoria':return 10,'Warm kiln and tower cladding'
