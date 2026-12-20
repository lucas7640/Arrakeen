# Build in local metres. The same eight plans drive the courtyard and distance sets.
salt=mat('Chalk coping',(.92,.774,.547))
sandpl=mat('Pale dune plaster',(.825,.63,.428))
wheat=mat('Dust limestone',(.725,.524,.324))
honey=mat('Warm adobe',(.546,.302,.161))
russet=mat('Sienna plaster',(.433,.185,.094))
wood=mat('Palm lattice',(.236,.098,.037))
recess=mat('Door shadow',(.047,.020,.012))
linen=mat('Flax screens',(.934,.696,.38),.087)
amber=mat('Saffron lining',(.72,.304,.07),.065)
pitch=mat('Umber paving',(.229,.119,.075))
way=mat('Waystone',(.64,.423,.254))
guide=mat('Sun path',(.986,.68,.272),.34)
light=mat('Niche lamp',(1,.41,.113),3)
def master(n,b):
 v=[];f=[];ids=[];ml=list(b.b)
 for ix,(m,(a,faces)) in enumerate(b.b.items()):
  k=len(v);v.extend([(x/U,y/U,z/U) for x,y,z in a]);f.extend([tuple(i+k for i in face) for face in faces]);ids.extend([ix]*len(faces))
 o=mesh(src,n,v,f,ml[0],True)
 for m in ml[1:]:o.data.materials.append(m)
 o.data.polygons.foreach_set('material_index',np.array(ids,np.int32));hide(o)
 return o
def house(i,detail):
 b=Batch(None,'');box=b.box;g=random.Random(494+i)
 wall=[sandpl,wheat,sandpl,honey,wheat,sandpl,wheat,sandpl][i];warm=g.choice([honey,wheat,russet])
 def rim(m,x,y,z,w,d,h,ch=.65,k=.15):
  def rect(Z,r):
   a=w/2-r;c=d/2-r;t=min(ch,a*.48,c*.48)
   return [(x+u,y+v,Z) for u,v in [(-a+t,-c),(a-t,-c),(a,-c+t),(a,c-t),(a-t,c),(-a+t,c),(-a,c-t),(-a,-c+t)]]
  b.rings(m,[rect(z,0),rect(z+h,k)])
 def storey(m,x,y,z,w,d,h):
  rim(m,x,y,z,w,d,h,1,.29);rim(salt,x,y,z+h-.03,w-.19,d-.19,.42,.85,.03)
  if detail:
   rim(sandpl,x,y,z+h+.39,w-.78,d-.78,.27,.72,.01)
   box(salt,x,y-d/2+.31,z+h+.38,w-2,.34,.68)
 def arch(x,y,z,w,h,depth,material):
  # Flat head with a faceted curved soffit. The centre remains open.
  for j in range(8):
   a=j*pi/8;c=(j+1)*pi/8
   lo=x-.501*w*cos(a);hi=x-.501*w*cos(c)
   b.rings(material,[[(lo,y+v,z+h-.98+.90*sin(a)),(hi,y+v,z+h-.98+.90*sin(c)),(hi,y+v,z+h),(lo,y+v,z+h)] for v in [depth/2,-depth/2]])
 box(way,0,0,-.09,42,34,.17)
 # joined U around a court. The back bar has three inset entries.
 box(warm,0,11.9,.08,41.88,10.18,3.85)
 H=3.65*(3+i%2);storey(wall,0,11.1,3.88,41.85,11.72,H-3.88)
 storey(g.choice([wheat,sandpl,honey]),g.choice([-7,4,7]),12,H+.36,g.choice([19,23,25]),9.7,3.38)
 if detail:
  for x,w in [(-17,7.8),(-6,9.9),(6,9.9),(17,7.8)]:box(wall,x,6.01,.08,w,1.64,3.82)
  for x in [-12,0,12]:
   box(recess,x,6.78,.08,2.16,.14,3.10);box(wood,x,6.68,.08,1.78,.11,2.79)
   for u in [-.72,0,.72]:box(amber,x+u,6.612,.08,.045,.06,2.75)
   box(light,x,6.62,2.94,1.52,.14,.105);box(wall,x,6.05,3.19,2.44,1.65,.7)
  for level in range(2+i%2):
   for x in [-8,-7, -2,-1,1,2,7,8]:box(recess,x,5.23+.088*level,5.1+level*3.22,.39,.19,1.54)
  box(wood,0,4.42,3.68,20.4,2.4,.25)
 for side0 in [-1,1]:
  u=side0*15.5;z2=7.3+(3.65 if (i+side0)%3==0 else 0)
  storey(g.choice([wall,warm]),u,-5.12,.08,10.93,23.74,z2)
  storey(g.choice([wall,wheat,sandpl]),u+side0*.55,g.uniform(-4,-1.5),z2+.46,9.24,g.uniform(12,17),3.43)
  # Shaded side galleries. Clear pedestrian width 2.8 m.
  box(wall,side0*8.66,-4,3.45,3.52,19.47,.47)
  for yy in [-13.35,-7.2,-1.05,5.1]:box(warm,side0*7.44,yy,.08,.81,.86,3.4)
  if detail:
   for yy in [-13.35,-7.2,-1.05,5.1]:
    box(salt,side0*7.44,yy,3.04,1.08,1.19,.39)
    box(honey,side0*7.44,yy,.08,1.01,1.08,.46)
   for yy in [-10.4,-4.25,1.9]:
    box(wood,side0*10.04,yy,.08,.32,1.8,2.7)
    for dy in [-1.18,1.18]:box(wheat,side0*9.75,yy+dy,.08,.77,.55,3.4)
    box(light,side0*9.8,yy,2.96,.58,1.57,.11)
   for yy in range(-14,6,4):
    box(recess,side0*10.13,yy,4.9,.42,.61,1.77)
    box(recess,side0*20.81,yy,5.02,.29,.63,1.45)
   for dx in [-2.25,-.43,.43,2.25]:
    for z in [1.53,5.21]:box(recess,u+dx,-16.86,z,.47,.37,1.44)
   box(wood,u,-16.64,3.94,9.47,.69,.3)
   for j in range(4):
    rim(sandpl,side0*19.54,-14.94+j*6.06,.07,2.47,2.42,7.43,.39,.46)
  if (i+side0)%4==0:
   b.drum(salt,u,-1,z2+4.26,3.61,2.63,12,True)
  elif detail:
   for yy in [0,1.42,2.84]:box(wood,u,yy,z2+4.60,4,.54,.66)
 # Continuous archway facing the shaded square.
 for x in [-6.5,-2.18,2.18,6.5]:box(wheat,x,2.64,.08,.74,.8,3.68)
 box(sandpl,0,3.94,3.62,15,3.64,.55)
 if detail:
  for x in [-4.34,0,4.34]:arch(x,2.64,.08,3.64,3.55,.71,sandpl)
  for x in [-6.5,-2.18,2.18,6.5]:
   box(salt,x,2.64,2.42,1.01,1.03,.24);box(honey,x,2.64,.08,.97,1,.46)
  for x in [-4.35,4.35]:
   box(honey,x,5.01,.08,2.06,.32,2.67)
   for j in range(-3,4):box(wood,x+.26*j,4.81,.08,.065,.16,2.67)
   box(light,x,4.79,2.72,1.8,.15,.09)
  for x in [-6,6]:
   box(salt,x,-7,.08,1.1,6,.52);box(wood,x,-7,.60,1.14,6.05,.1)
  for k in range(3):
   for x in [-2.45,2.45]:box(salt,x,-10+k*5.46,.081,.14,5.35,.019)
 # Two curved cloth spans, central skylight between them.
 for y,col in ([(-9.35,linen),(-3.38,amber if i%3==1 else linen)] if i not in (0,2,5) else [(-6.7,linen if i else amber)]):
  v,f=b.b[col];base=len(v)
  for k in range(9):
   x=(k-4)*1.9
   for u in [-2.35,2.35]:v.append((x,y+u,3.82+(.053+.006*(i%4))*x*x+.28*sin(k*.46)+.08*u))
   if k:f.append(tuple(base+2*k+j for j in [-2,0,1,-1]))
  for side0 in [-1,1]:
   for dy in [-2.35,2.35]:box(wood,side0*7.6,y+dy,3.78,.19,.19,.62+(.053+.006*(i%4))*57.76)
 if i in [1,2,5,6]:
  b.drum(salt,-9 if i==6 else 6,12,H+4.05,2.65,2.05,10,True)
 return master(('Courtyard' if detail else 'Horizon')+' | '+str(i+1),b)
def instances(c,n,source,pts):
 if not pts:return
 data=D.meshes.new(n);data.from_pydata([pos(*a[:3]) for a in pts],[],[]);data.update()
 for key,vals in [('Rotation',[(0,0,p[3]) for p in pts]),('Scale',[(1,1,1)]*len(pts))]:
  attr=data.attributes.new(key,'FLOAT_VECTOR','POINT');attr.data.foreach_set('vector',np.asarray(vals,np.float32).ravel())
 o=obj(c,n,data);g=D.node_groups['Crowd | Pilgrim 00'].copy();g.name=n
 next(a for a in g.nodes if a.bl_idname=='GeometryNodeObjectInfo').inputs['Object'].default_value=source
 o.modifiers.new('Linked modules','NODES').node_group=g
def populate(lots):
 pools=defaultdict(list)
 for ix,x,y,t,k,u,v in lots:
  level=ix==83 or (abs(x)<1550 and y<-5800) or (abs(y+450)<520 and -800<x<3200) or ix%19==0
  pools[level,k].append((x,y,0,t))
 for (level,k),p in pools.items():
  mo=house(k,level);instances(near if level else far,'Rows | '+mo.name,mo,p)
 print('Apartment masters',[(o.name,len(o.data.polygons)) for o in src.objects])

