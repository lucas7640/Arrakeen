
# West extension keeps clear of the hamlets to the north. Six duplicate-width arrival lanes
# supplement the two active ones, offset one apron south and tied to a common transfer rack.
b=Kit(yard,'West • crawler reception')
B=b.box;S=b.slab
S(umber,3831,-14939,-24,1172,788,55.8,53,.978)
S(ash,3831,-14940,31.74,1136,749, .26,39)
S(umber,4159,-15541,-24,1828,582,55.73,54,.987)
S(ash,4159,-15542,31.68,1784,537,.32,32)
for yy in [-14606,-15119,-15293]:
 B(iron,3850,yy,32,1044,36,.12)
 for j in range(44):B(linen,3358+j*23,yy,32.13,10,.76,.068)
B(iron,4401,-15120,32,197,34,.15)
B(iron,4983,-15308,32,54,392,.15)
S(ash,4377,-14941,31.18,117,651,.82,12)
S(ash,4716,-15273,31.23,670,73,.77,11)
B(iron,3312,-15211,32,40,1201,.14)
for j in range(17):
 x=3318+j*62
 S(clay,x,-14566,-3,28,58,35,2,.76,0,-8)
 B(hall,x,-14578,32,28,22,2)
 B(low,x,-14572,34,11,5,1)
for j in range(21):
 y=-14622-j*55
 S(tan,3262,y,-4,52,19,36,3,.83,13)
 B(iron,3274,y,32,32,17,2.91)
 B(lit,3267,y,34.8,11,5,1.8)
for j in range(6):
 x=3440+j*164
 audit['lanes'].append(x)
 cy=-14847
 S(dark,x,cy,32,134,409,.16,8)
 B(ash,x,cy,32.16,91,406,.06)
 for k in [-1,1]:
  B(umber,x+18*k,cy,32.22,9,404,.026)
  B(ochre,x+48*k,cy,32.17,1.8,405,.06)
  for i in range(22):
   yy=cy+189-i*18
   B(linen,x+k*36,yy,32.23,1.25,8,.035)
   B(low,x+k*51,yy,32.25,1.4,5,.10)
   for r in range(2):B(iron,x+18*k,yy+r*7,32.25,11,1.5,.026)
  for i in range(6):
   yy=cy-175+65*i
   S(iron,x+61*k,yy,32.14,10,19,5,1,.78)
   S(ochre,x+61*k,yy,37,9,15,1.5)
   B(bar,x+61*k,yy,38.45,4,10,1)
  # Conduits climb the back end of the runway without closing off the reception rectangle.
  for r in range(2):
   xx=x+k*(59+6*r)
   linepipe(b,[(xx,cy+114,32),(xx,cy+114,37.7),(xx,cy-106,37.7),(xx,cy-106,66+r*6),(xx,cy-181,66+r*6),(xx,-15195,88+r*6)],2.4,grey if r else rust)
  for i in [-1,1]:
   yy=cy-130+24*i
   S(clay,x+48*k,yy,32,24,18,48,2,.79)
   S(tan,x+48*k,yy,80,22,16,7)
   B(ochre,x+48*k,yy,54,22,17,7)
   B(lit,x+48*k,yy+8,44,4,2,19)
  B(iron,x+k*48,cy-130,86,22,84,8)
  for i in range(7):B(grey,x+k*48,cy-155+i*9,94,20,5,1.3)
  b.beam(tan,(x+34*k,cy-132,84),(x+45*k,cy-132,70),5)
  B(iron,x+k*52,cy-220,32.19,7,8,42)
  B(rust,x+k*52,cy-220,69,22,9,5)
 B(iron,x,cy-130,80,105,23,9)
 B(ochre,x,cy-117,81,87,3,4.41)
 B(bar,x,cy-115,81,57,2,1.26)
 B(tan,x,cy-130,89,78,21,1)
 b.rails((x-39,cy-120,90),(x+39,cy-120,90),2.45)
 for r in range(3):B(dark,x+(r-1)*17,cy-130,90,13,13,3.6)
 S(umber,x,-15195,32,119,78,25,9,.85)
 S(iron,x,-15195,57,114,74,14,6,.85)
 B(tan,x,-15195,71,107,74,4)
 for i in range(14):B(dark,x+(i-6.5)*6.24,-15156,35,3,8,20)
 for i in [-1,1]:
  b.drum(iron,x+31*i,-15195,75,16,9)
  b.drum(rust,x+31*i,-15195,84,14,5)
  b.drum(dark,x+31*i,-15195,89,12,3)
 for i in range(3):
  yy=cy+127+17*i
  for k in [-1,1]:B(linen,x+9*k,yy,32.28,20,2,.043,.39*k)
 for k in range(j+1):B(ochre,x+(k-j*.5)*7,cy+182,32.30,4,12,.022)
bridge(b,(3368,-15195,94),(4337,-15195,94),23,18)
for x in [3368,4337]:
 S(iron,x,-15195,32,24,36,68,2)
 S(tan,x,-15195,100,29,39,5,2)
for x in [3492,3932,4333]:
 bridge(b,(x,-15195,95),(x,-15468,140),19,17)
bridge(b,(4457,-15419,129),(4697,-15199,98),21,14)
bridge(b,(4697,-15199,98),(4938,-14981,78),21,14)
b.flush()
# Reuse the waiting model as linked static geometry. No drivers, rig or new animation.
ctrl=D.objects['Collector • waiting control']
targets=[o for o in ctrl.children_recursive if o.type=='MESH' and not o.hide_render]
assert targets
for j,y0 in [(0,-14905),(2,-14771),(3,-14957),(5,-14839)]:
 center=np.array([3440+j*164,y0,32.32])
 p=obj(cargo,'Receiving %02d • static crawler'%(j+3));p.location=pos(*center)
 for old in targets:
  o=obj(cargo,'Standing • '+old.name,old.data);o.parent=p
  o.matrix_basis=ctrl.matrix_world.inverted()@old.matrix_world
print('Receiving',len(targets),'mesh parts per crawler',flush=True)

# Join the inset corner of the old landing apron to the southern hall.
b=Kit(yard,'West • causeway and gate')
b.slab(umber,4508,-15234,-5,331,228,36.96,12)
b.slab(ash,4508,-15229,31.91,312,195,.099,10)
b.box(ash,4688,-15114,31.8,582,119,.212)
b.box(iron,4729,-15091,32.025,550,25,.103)
b.box(iron,4476,-15112,32.04,29,44,.116)
b.box(iron,4491,-15046,32.014,35,106,.112)
b.box(iron,4983,-15097,32.03,54,38,.08)
for i in range(24):
 b.box(linen,4519+19*i,-15091,32.133,10,.63,.033)
for i in range(5):
 b.box(ochre,4477+i*3.4,-15112,32.172,1.42,18,.037)
# A roofed service stop below the diagonal crossing.
for j in [0,1]:
 x=4490+99*j
 b.slab(umber,x,-15222,32.02,89,104,1.2,5)
 for v in [-1,1]:
  for k in [-1,1]:
   b.box(iron,x+35*k,-15222+v*41,33,3,4,15)
   b.box(lit,x+35*k,-15222+v*43.2,40,1.5,.68,6)
 b.slab(tan,x,-15222,48,91,105,3,4)
 for k in range(-4,5):b.box(grey,x+9*k,-15222,51,6,97,.59)
b.flush()
