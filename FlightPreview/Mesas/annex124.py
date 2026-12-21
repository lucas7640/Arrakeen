
# Match the old fort's open southeast quarter with a covered transport depot.
b=Kit(motor,'Six-door transport depot',326,7202,.17)
box=b.box;sl=b.slab
sl(ash,0,0,0,453,359,.38,18)
box(ash,0,190,.02,37,155,.24)
box(ash,213,-91,.02,129,37,.24)
box(ash,-245,-127,.02,62,37,.24)
for i in range(13):
 box(bone,198,-140+i*25,.38,1.2,12,.035)
 box(bone,-194,-140+i*25,.38,1.2,12,.035)
for j in [-1,1]:
 u=j*89
 sl(umber,u,51,.35,151,80,28,4,.95)
 sl(iron,u,51,28.3,154,82,8,4)
 for k in [-1,0,1]:
  x=u+k*47
  for sign in [-1,1]:
   sl(tan,x+sign*21.9,-16,.34,3.5,66,29,1,.97)
   box(lit,x+sign*20.21,-48,2,.69,2,18)
   box(ochre,x+sign*15,-83,.39,.7,82,.07)
  b.plate(dark,x,11,1,39,1.5,22,2)
  for m in range(7):box(iron,x,9,1.5+2.6*m,34,2.5,1.86)
  for m in range(5):box(bone,x,-67-m*12,.39,1.4,6,.065)
  for sign in [-1,1]:
   for m in range(2):box(iron,x+sign*16,-13+8*m,.37,5,7,4)
  box(green,x,-50,23,41,5,7)
  box(bar,x,-52,23,23,3,.51)
  box(glass,x,8,30,40,8,5)
  box(brass,x,-52,25,12,1,1.5)
 sl(hall,u,-21,28.38,150,71,5,3)
 sl(green,u,-20,33.38,146,66,1.26,2)
 sl(bone,u,49,36.24,156,91,4,3)
 for m in range(-4,5):box(tan,u+m*16,25,40.2,6,36,1.56)
 for k in [-1,0,1]:
  x=u+k*44
  sl(iron,x,66,40.22,36,41,6,2.22)
  b.drum(dark,x,66,46,14,1.25,24)
  b.tor(brass,x,66,47.3,13,1,32)
  for i in range(6):box(grey,x,66,47.31,24,1.1,1.3,i*pi/6)
  for r in range(4):sl(iron,x,111+r*13,.29,28,10,8,1)
 for k in range(8):
  box(ochre,u-64+18*k,-128,.4,8,4,.1)
 for i in [-1,1]:
  x=u+i*74
  sl(clay,x,0,.37,17,137,40,4,.9)
  sl(tan,x,0,40.36,19,135,3,2)
  box(maroon,x,-65,8,8,9,29)
  box(brass,x,-70,14,1.4,2,16)
sl(hall,0,8,0,34,144,46,5,.92)
sl(iron,0,-34,46,45,54,3,3)
sl(glass,0,-34,49,46,57,6,3,1.05)
sl(bone,0,-34,55,55,68,4,4)
box(green,0,-65,9,18,5,30)
b.emblem(0,-68,27,7)
b.flush()
# Splayed aprons and a recessed band on the retained pair of gate towers.
for side0 in [-1,1]:
 b=Kit(deck,'North • ceremonial flanks',403*side0,8160,0)
 for z,r in [(26,98),(99,81),(154,70)]:
  b.drum(umber,0,0,z,r,3,12)
  b.drum(tan,0,0,z+3,r+.5,1.8,12)
 for j in range(8):
  a=(j+.5)*tau/8
  b.slab(clay,87*cos(a),78*sin(a),.03,23,26,102,4,.67,-15*cos(a),-12*sin(a))
  b.slab(bone,72*cos(a),66*sin(a),102,19,25,4,4)
 b.box(umber,0,-74,23,53,14,86)
 b.box(green,0,-81,26,46,4,80)
 b.emblem(0,-84,80,19)
 b.box(brass,0,-84,39,2.8,2,32)
 for k in range(16):
  a=(k+.5)*tau/16
  b.box(iron,67*cos(a),67*sin(a),158,4,14,12,a)
 b.flush()
