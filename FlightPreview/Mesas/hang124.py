
# Retain 304's ramps, landing markings and pad geometry. Replace the four shallow door props.
for o in geo(gid(304)):
 bm=bmesh.new();bm.from_mesh(o.data)
 drop=[]
 for v in bm.verts:
  x,y,z=unit(o.matrix_world@v.co)
  if z>44.535 and ((y>7770 and (z>44.60 or any(n in o.name for n in ["Dust limestone","Pale dune","Basalt"]))) or (abs(x)>379 and y>7640 and ('Dust limestone' in o.name or z>45.1))):drop.append(v)
 if drop:
  track(o);o.data=o.data.copy()
  bmesh.ops.delete(bm,geom=drop,context='VERTS')
  bm.to_mesh(o.data);o.data.update()
 bm.free()
# Take a grounded static sample of the actual Escort rig after touchdown.
s.frame_set(4900);bpy.context.view_layer.update()
objects=geo(gid(312));shapes=[pts(o) for o in objects]
cloud=np.vstack(shapes);hull=np.ptp(cloud,axis=0)
pivot=(cloud.max(0)+cloud.min(0))*.5;pivot[2]=cloud[:,2].min()
assert np.all(hull<[22,20,5]),hull
air=Kit(park,'Airframe')
for o,xyz in zip(objects,shapes):
 v=(xyz-pivot)*[-1,-1,1]
 for mat_i,m in enumerate(o.data.materials):
  polys=[p for p in o.data.polygons if p.material_index==mat_i]
  if not polys:continue
  verts,faces=air.b[m];start=len(verts);verts.extend(v.tolist())
  faces.extend([tuple(k+start for k in p.vertices) for p in polys])
airmesh=section_mesh('North • linked ground model',air)
s.frame_set(initial);bpy.context.view_layer.update()
audit['parked_dimensions']=hull.tolist()
bays=[]
for sign in (-1,1):
 tag='West' if sign<0 else 'East'
 b=Kit(deck,tag+' • five-place galleries',sign*300,7804,44.56)
 box=b.box;pr=b.slab
 box(iron,0,-4,0,412,54,.29)
 box(dark,0,16,.28,410,3,15.2)
 box(clay,0,29,0,409,28,20.4)
 for j in range(16):
  u=(j-7.5)*27
  box(iron,u,-3,0,2.05,38,14.6)
  b.plate(tan,u,-22,.2,2.34,1.2,14.6,.3)
  box(low,u,-22.68,2,.48,.27,8)
  if j%5==0:
   box(umber,u,-4,14.3,4,45,7.9)
   box(bone,u,-5,22,4.7,48,1.3)
 for j in range(15):
  u=(j-7)*27;xx=sign*300+u
  idx=j+1+(15 if sign>0 else 0)
  # Color and symbol coded slots. Clear approach is from the south.
  reserve=j in ((7,12) if sign<0 else (2,7))
  strip=ice if reserve else lit
  for q in (-1,1):
   box(ochre,u+q*11.55,-7,.292,.27,39,.042)
   for r in range(4):box(strip,u+q*11.55,-26-r*4,.315 if r<2 else .01,.51,1.4,.092)
   box(dark,u+q*10.83,13.3,.3,1.6,1.8,10)
   box(bar,u+q*10.83,12.34,3,.3,.26,6)
  box(iron,u,14,5,17,1,5)
  box(umber,u,-21.5,11.85,25,2.1,4.2)
  for k in range(4):box(grey,u,-22.6,11.91+k*.52,24.92,.45,.29)
  box(strip,u,-22.9,11.52,17.6,.43,.32)
  box(dark,u,-7,14.52,26.92,33,1.85)
  for k in (-4.1,4.1):box(bar,u+k,-11,14.32,.48,19,.25)
  box(ochre,u,-28,.305,.46,5,.068)
  for r in [-1,1]:box(ochre,u+r*1.01,-27,.312,.4,3.01,.071,r*.74)
  box(green,u,-22.5,15.12,24.3,2.4,4.05)
  for k in range(j%5+1):box(brass,u+(k-j%5*.5)*1.38,-23.79,15.94,.67,.39,2.19)
  light=D.lights.new('Overhead • service lamp','AREA');light.shape='RECTANGLE';light.size=10;light.size_y=4;light.energy=3650
  light.color=(.85,.912,1) if not reserve else (.39,.71,1)
  work=obj(deck,'Shelter %02d • working light'%idx,light);work.location=pos(xx,7790,56.93)
  bays.append(dict(bay=idx,wing=tag,center=[xx,7796,44.86],vacant=reserve))
  if not reserve:
   q=obj(park,'Shelter %02d • Spearpoint'%idx,airmesh);q.location=pos(xx,7796,44.86)
   q['slot']=idx
 for j in (-1,0,1):
  u=j*135
  pr(hall,u,-4,15,133,40,6.8,1.6,.985)
  pr(bone,u,-5,21.7,132,43,1.16,1.6,.993)
  box(green,u,-4,22.86,125,36,.68)
  for r in range(-7,8):box(tan,u+r*8,-3,23.45,.78,35,.32)
  pr(umber,u,27,20,113,29,8,2,.958)
  box(glass,u,12.7,23,101,1,3.6)
  for k in range(-6,7):box(tan,u+8*k,12.1,23,1.25,1.7,3.87)
  pr(bone,u,26,28,114,33,1.51,1)
  for k in (-1,1):
   pr(iron,u+41*k,26,29.45,22,20,2.6,2)
   for r in range(-3,4):box(grey,u+41*k+r*2.5,26,32,1.46,17,.51)
 # A recessed upper watch desk above the bays, clear of the four returning escorts.
 u=113*sign
 pr(clay,u,21,26,60,39,31,5,.74)
 pr(dark,u,21,56.9,52,33,3,3,1.14)
 pr(glass,u,21,59.9,60,36,7,4,1.09)
 for v in range(-25,26,5):box(iron,u+v,2,59.5,1.2,3,7.66)
 pr(bone,u,21,66.9,72,49,4,4,.96)
 pr(green,u,21,70.9,60,36,3,4,.94)
 box(brass,u,21,73.9,2,2,17);b.drum(lit,u,21,90.87,1.45,2,12)
 b.box(umber,u,4,38,20,4.5,17)
 b.emblem(u,1.65,47,8)
 for j in (-1,1):box(iron,u+j*15,23,73.9,1.2,1.2,11)
 # Apron maintenance bays on the outer edge and registration strips.
 u=sign*132
 for j in range(3):
  yy=-143+j*40
  box(ash,u,yy,.002,70,35,.081)
  for v in (-1,1):box(tan,u,yy+v*16.1,.084,64,.55,.12)
  for k in range(5):
   box(grey if k%2 else umber,u+sign*27,yy-10+k*5,.085,5,3.5,3.2)
  b.tor(ochre,u,yy,.108,9,.43,32)
 for j in range(-10,11):
  u=j*18
  box(dark,u,-232,-27,14,6,18)
  box(tan,u,-235,-13,14,2,2)
  box(low,u,-236.1,-12,6,1,1)
 b.flush()
audit['bays']=bays
print('Bays',len(bays),'occupied',len(park.objects),'airframe',hull,flush=True)
