
# Original silhouettes for two plants along the southern edge of the old processing yard.
ember=mat('Cinder • furnace light',(1,.169,.012),6.3)
coke=mat('Cinder • stack throat',(.014,.012,.011),0,.28)
def flue(b,x,y,z,r,h):
 # Ribbed liners and open mouths. Internal shadow well with a narrow reflected band at its neck.
 M=b.drum;B=b.box
 M(iron,x,y,z,r*1.48,h*.135,28)
 M(rust,x,y,z+h*.13,r*1.27,h*.04,28)
 b.tube(umber,(x,y,z+h*.16),(x,y,z+h*.67),r*1.13,r*.87,32)
 b.tube(iron,(x,y,z+h*.668),(x,y,z+h*.940),r*.876,r*.76,32)
 M(coke,x,y,z+h*.938,r*.75,.4,32)
 for k in range(12):
  a=k*pi/6
  b.beam(tan if k%3==0 else iron,(x+r*1.13*cos(a),y+r*1.13*sin(a),z+h*.17),(x+r*.87*cos(a),y+r*.87*sin(a),z+h*.669),r*.113,r*.115)
 for t,rr,m,dh in [(.18,1.23,red,.026),(.36,1.14,iron,.019),(.47,1.05,rust,.018),(.61,1.01,iron,.034),(.66,1.13,tan,.021),(.685,.92,red,.061),(.8,.932,rust,.016),(.85,.87,ochre,.022),(.906,.85,iron,.021)]:
  M(m,x,y,z+t*h,r*rr,h*dh,32)
 def ring(R,Z):return [(x+r*R*cos(j*tau/32),y+r*R*sin(j*tau/32),z+h*Z) for j in range(32)]
 b.rings(dark,[ring(.78,.936),ring(.88,.987),ring(.86,1),ring(.65,1),ring(.61,.941)],False)
 b.rings(tan,[ring(.90,.976),ring(.91,.995),ring(.86,1.001),ring(.65,1.001)],False)
 b.rings(ember,[ring(.62,.952),ring(.627,.962)],False)
 for t,rr in [(.36,1.27),(.66,1.19),(.90,1)]:
  a0=z+h*t
  b.tor(iron,x,y,a0,rr*r,r*.39,32)
  for i in range(24):
   a=i*tau/24
   M(iron,x+rr*r*cos(a),y+rr*r*sin(a),a0-.3,.43,3.7,6)
   if i%6==0:M(ember,x+rr*r*cos(a),y+rr*r*sin(a),a0+3.4,.8,.96,8)
  b.tor(ochre,x,y,a0+3.2,rr*r,.88,32)
 for k in [-1,1]:
  B(grey,x+r*1.23,y+2*k,z+h*.17,1,1,h*.51)
 for i in range(28):B(tan,x+r*1.23,y,z+h*(.18+i*.017),1,5,.68)
def duct(b,pts,r,m):
 # Swept elbow with a tight articulated bend and flanged straight runs.
 vs=[Vector(p) for p in pts];P=[vs[0]]
 for a,middle,c in zip(vs,vs[1:],vs[2:]):
  d=min((a-middle).length*.44,(c-middle).length*.44,r*2.17)
  u=middle+(a-middle).normalized()*d;v=middle+(c-middle).normalized()*d
  for j in range(8):
   t=j/7;P.append(u*(1-t)**2+middle*2*t*(1-t)+v*t*t)
 P.append(vs[-1]);rs=[]
 axis=(vs[1]-vs[0]).cross(vs[2]-vs[1]).normalized()
 if axis.length<.01:axis=(vs[1]-vs[0]).orthogonal().normalized()
 for i,p in enumerate(P):
  t=(P[min(len(P)-1,i+1)]-P[max(0,i-1)]).normalized()
  v=t.cross(axis).normalized();axis=v.cross(t)
  rs.append([tuple(p+r*(axis*cos(j*tau/20)+v*sin(j*tau/20))) for j in range(20)])
 b.rings(m,rs)
 for p,q in zip(P,P[1:]):
  if (q-p).length<r*1.32:continue
  d=(q-p).normalized()
  for i in range(ceil((q-p).length/42)):
   v=p.lerp(q,(i+.5)/ceil((q-p).length/42));b.tube(iron,v-r*.18*d,v+r*.18*d,r*1.18,n=20)
   b.tube(tan,v-r*.08*d,v+r*.08*d,r*1.23,n=20)
def blast(b,x,y):
 B=b.box;M=b.drum
 for m,h,r,z in [(iron,31,67,0),(red,11,65,31),(dark,63,58,42),(tan,9,63,103),(iron,11,54,112)]:
  M(m,x,y,z,r,h,32)
 b.tube(rust,(x,y,122),(x,y,165),54,34,32)
 M(dark,x,y,165,36,16,32);M(ochre,x,y,178,38,6,32)
 M(iron,x,y,184,30,14,32)
 for j in range(16):
  a=tau*j/16;xx=x+59*cos(a);yy=y+59*sin(a)
  B(ember,xx,yy,53,3,9,31,a)
  B(iron,xx+3*cos(a),yy+3*sin(a),66,3,11,4,a)
  B(umber,x+60*cos(a+.16),y+60*sin(a+.16),37,10,5,73,a+.16)
  b.beam(tan,(x+56*cos(a),y+56*sin(a),122),(x+35*cos(a),y+35*sin(a),165),4)
  for h in (44,94,113):
   M(iron,x+68*cos(a),y+68*sin(a),h,.6,4,8)
 for z in (44,94,113):
  b.tor(iron,x,y,z,63,14,48);b.tor(ochre,x,y,z+4,68,1,48)
 for j in range(5):
  a=tau*j/5
  M(iron,x+23*cos(a),y+23*sin(a),197,6.8,10,14)
  M(tan,x+23*cos(a),y+23*sin(a),207,7.5,2,14)

b=Kit(pyre,'Furnace • Cinder crown',3712,-15554,32)
S=b.slab;B=b.box;M=b.drum
S(umber,0,0,0,756,403,18,28,.96)
S(iron,0,-2,17,738,391,6,23)
S(red,0,-26,22,674,254,40,18,.92)
S(tan,0,-26,62,652,253,5,12)
for i,x in enumerate([-203,0,203]):
 blast(b,x,50)
 flue(b,x,-115,65,32,[292,349,305][i])
 duct(b,[(x,46,193),(x,46,255),(x,-113,255),(x,-113,178)],15,rust)
 for k in [-1,1]:
  xx=x+k*44
  duct(b,[(xx,54,131),(xx,54,185),(xx,-89,185),(xx,-89,60)],8,grey)
  S(iron,x+k*68,125,15,21,41,111,3,.73,0,-11)
  B(ochre,x+k*68,126,100,21,30,6)
 for j in range(3):
  xx=x+(j-1)*39
  S(tan,xx,151,20,33,58,18,2)
  B(dark,xx,179,21,23,6,13)
  for k in range(4):B(ember,xx,183,22+2.46*k,18,.63,.89)
for x in (-312,-101,101,312):
 S(umber,x,41,67,43,119,68,3,.94)
 S(tan,x,45,135,45,121,3,2)
 B(maroon,x,101,73,21,4,54);b.emblem(x,104,109,9)
 for j in range(7):B(dark,x,46+(j-3)*13,138,34,8,4)
for k in (-1,1):
 for j in range(3):
  x=k*(293+j*22)
  duct(b,[(x,-94,67),(x,-94,117-j*9),(x,145,117-j*9),(x,145,19)],6.2,red if j==1 else grey)
for y in [-59,102]:
 bridge(b,(-270,y,133),(270,y,133),14,11)
for j in range(19):
 x=(j-9)*37
 S(clay,x,191,-.1,14,31,30,2,.81,0,-5)
 B(lit,x,204,11,5,4,7)
for j in range(3):
 x=-220+220*j
 B(ash,x,226,.03,123,45,.16)
 for k in range(5):B(linen,x+(k-2)*21,226,.21,.82,35,.05)
b.flush()

# Heat recovery house with a long stepped roof and a bank of inverted U-shaped metal risers.
b=Kit(arc,'Recuperator • sawtooth vault',4608,-15554,32)
S=b.slab;B=b.box
S(umber,0,0,0,672,394,33,21,.96)
S(clay,0,1,33,626,351,61,12,.94)
S(iron,0,1,93,624,337,13,11)
S(tan,0,1,106,633,349,6,11)
for i in range(5):
 x=(i-2)*114
 S(red,x,-13,112,108,267,18,4)
 S(iron,x,-13,130,103,266,49,3,.76,10,32)
 B(glass,x+9,119,151,74,6,17)
 for j in range(-3,4):B(tan,x+j*11+10,122,151,2,5,19)
 S(tan,x+10,19,179,93,224,5,3)
 for j in range(2):
  yy=55-j*73
  b.drum(dark,x+10,yy,184,29,5,32)
  b.tor(rust,x+10,yy,189,28,3.6,32)
  for l in range(10):B(grey,x+10,yy,189,48,1.8,2,pi*l/10)
  b.drum(tan,x+10,yy,190,8,3,16)
 for k in (-1,1):
  xx=x+k*23
  duct(b,[(xx,208,1),(xx,208,127),(xx,138,127),(xx,138,81)],10,rust if k==1 else grey)
  S(dark,xx,209,0,33,39,31,2)
  B(ochre,xx,228,19,34,1,4)
  B(lit,xx,229,13,20,1,1.4)
 for j in range(6):
  xx=x+(j-2.5)*13
  B(dark,xx,176,49,10,9,35);B(ember,xx,181,53,5,3,27)
  for k in range(3):B(iron,xx,183,56+k*8,10,2.4,2)
 for j in [-1,1]:B(iron,x+j*52,176,18,12,49,95)
for i in range(4):
 x=-240+i*159
 S(umber,x,-127,105,79,78,37,6,.93)
 S(iron,x,-127,141,76,73,4,5)
 flue(b,x,-126,143,24,151 if i%2 else 129)
for q in [-1,1]:
 for j in range(6):
  y=-108+j*41
  B(dark,q*309,y,39,18,33,47)
  for k in range(7):B(tan,q*319,y,41+k*6,7,32,3)
  S(red,q*320,y+19,0,36,7,99,1,.6,-13*q)
for x in [-295,295]:
 S(iron,x,151,0,62,76,129,6,.89)
 S(glass,x,153,129,66,73,13,6,1.04)
 S(bone,x,154,142,81,88,5,7)
 B(red,x,192,40,31,5,78)
 b.emblem(x,196,97,14)
 for j in range(4):B(iron,x+(j-1.5)*16,166,147,2.1,2.1,23+j*5)
b.flush()
b=Kit(arc,'Recuperator • high crossings')
for q in [-1,1]:
 bridge(b,(3943,-15560+q*61,143),(4400,-15560+q*61,173),21,20)
 for j in range(3):
  z=83+j*14
  linepipe(b,[(3979,-15560+q*107,z),(4334,-15560+q*107,z)],5,grey if j==0 else rust)
b.flush()
