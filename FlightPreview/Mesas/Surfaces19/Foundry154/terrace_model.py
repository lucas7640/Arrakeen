# Shared material from the palace substructure. The shell fits the actual apartment hulls.
cast=D.materials['ARR19 • Plascement | Old foundations']
oldmass=group('Deep city 155 | Inherited infrastructure')
districts=[group('Deep city | '+n,oldmass) for n in ['Lift courts','Reservoir vaults','Bastions','Stepped galleries']]
changed=set();sites=[]
def housing(u):
 h=u['h'];k=u['id'];rake=u['inset']/h
 a=np.array(u['shape']);q=np.array(u['cap'])
 if np.cross(np.r_[a[1]-a[0],0],np.r_[a[2]-a[1],0])[2]*np.cross(np.r_[q[1]-q[0],0],np.r_[q[2]-q[1],0])[2]<0:q=q[::-1]
 q=np.roll(q,-np.argmin(((q-a[0])**2).sum(1)),axis=0)
 if np.max(abs(np.linalg.norm(q-a,axis=1)-u['inset']))>u['inset']*.9:return
 for name,i,co in u['raise']:
  ob=D.objects.get(name)
  if not ob or i>=len(ob.data.vertices) or np.max(np.abs(np.array(ob.data.vertices[i].co)-co))>.001 or (name,i) in changed:return
 kind=k%4;b=Kit(districts[kind],'Old city | %05d  •  %d m'%(k,h))
 def ring(t,retreat=0):
  center=q.mean(0)
  return [(x,y,t*h) for x,y in center+(a+(q-a)*t-center)*(1-retreat)]
 def tier(m,mn,mx,r=0,r2=0):b.rings(m,[ring(mn,r),ring(mx,r2)])
 tier(cast,-.015,.185)
 tier(umber,.185,.202)
 tier(cast,.202,.764)
 tier(iron,.764,.817,.009,.009)
 tier(cast,.817,.954)
 tier(umber,.954,.967)
 tier(cast,.967,1)
 edges=np.roll(a,-1,axis=0)-a
 longest=np.argmax(np.linalg.norm(edges,axis=1))
 for j,(u0,direction) in enumerate(zip(a,edges)):
  length=np.linalg.norm(direction)
  if length<16:continue
  t=direction/length;n=np.array([t[1],-t[0]]);center=u0+direction/2
  def slab(m,x,z,w,hgt,front,back=-.21,pinch=0,drift=0,lean=0):
   def layer(l):
    level=z+l*hgt;rad=w/2-l*pinch
    return [(*(center+(x+l*drift+p*rad)*t+(e-rake*level-l*(lean if e==front else 0))*n),level) for p,e in [(-1,front),(1,front),(1,back),(-1,back)]]
   b.rings(m,[layer(0),layer(1)])
  # Poured lifts and unbroken blank retaining planes, cut deeply only at access points.
  for level in ([.29,.57] if kind in (0,2) else [.43]):
   slab(umber,0,level*h,length-5,.08,.025)
  if j==longest or (length>94 and (k+j)%3==0):
   width=min(25,h*.51,length*.26);high=width*.59
   slab(dark,0,-.09,width,high,.12,pinch=.11*width)
   for sig in (-1,1):
    slab(iron,sig*width*.172,0,width*.338,high*.84,.21)
    slab(cast,sig*.572*width,-.18,width*.23,high+2.1,1.9,pinch=width*.028,drift=-sig*.087*width,lean=.72)
    slab(tan,sig*width*.34,0,.27,high*.83,.29)
    slab(lit,sig*width*.39,high*.86,1.02,.14,.34)
   slab(cast,0,high,width*1.21,1.7,1.86,pinch=.4)
   slab(dark,0,high+2,width*.74,.61,.16)
   for sgn in [-1,1]:
    slab(cast,sgn*width*.77,.25*h,.17*width,.711*h,1.27,drift=sgn*width*.05,lean=.67)
  else:
   if length>24 and (kind!=1 or length>86):
    step=(length-7)/max(1,int((length-7)/(38 if kind in (0,1) else 24)))
    for m in range(round((length-7)/step)):
     x=-length*.5+3.5+(m+.5)*step;w=min(6,step*.21)
     slab(cast,x,-.08,w,h*[.51,.73,.94,.64][kind],min(2.2,.7+u['inset']*.22),pinch=w*.19,drift=(kind-2)*w*.15,lean=.67)
     if kind==2:
      slab(umber,x+w*.48,.14*h,.34,.44*h,.13)
  if length>32:
   count=max(1,int((length-14)/36))
   for i in range(count):
    x=(i-(count-1)/2)*(length-11)/count
    slab(dark,x,h*.825,15,.066*h,.09)
    slab(cast,x,h*.891,16,.62,.67)
    for r in [-3,-2,-1,0,1,2,3]:slab(umber,x+2.05*r,h*.825,.45,h*.066,.27)
    if i%3==0:slab(low,x+6.96,h*.84,.18,.52,.22)
 ob=emit(b)
 ob['Raised housing']=len(u['plots']);ob['Terrace height (m)']=h
 for name,i,co in u['raise']:
  D.objects[name].data.vertices[i].co.z+=h/U;changed.add((name,i))
 sites.append(u)
# Include large sites first, then keep some lower neighbourhoods untouched.
options=rd('options.json')
for u in sorted(options,key=lambda q:-(q['area']**.4*q['h']**.6)):
 if len(sites)>=286:break
 if sites and min(math.dist(u['center'],v['center']) for v in sites)<217:continue
 housing(u)
for name in set(n for n,i in changed):D.objects[name].data.update()
say('selected',len(sites),len(changed),Counter(u['h'] for u in sites))
assert len(sites)>170
dump('districts.json',sites)
