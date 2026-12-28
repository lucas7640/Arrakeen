# Spaceport v01, clay stage. Replaces the plainest parts of the port with modelled ones, in a separate file.
# blender -b Port_site_base.blend --python build.py -- OUT.blend        (kit.py comes from SpiceFactory01; here the door hoods are 0.2 m wider and round shapes are shaded smooth)
import sys,json,time
from pathlib import Path
P=Path(__file__).resolve().parent;exec((P/'kit.py').read_text('utf8'))
import bmesh
ROLE.update(pale='163 | Bleached lime',stone='163 | Worn limestone',clay='163 | Earthen render',bronze='Citadel • Sand bronze',brass='Citadel • Pale brass',iron='Basin | Carbon steel',dark='Basin | Basalt',grey='Citadel • Tungsten',blue='01 Fremen light blue',green='03 Atreides racing green',glass='Smoked indigo',lamp='Basin | Niche lamp',ice='Landing • ice',shade='Citadel • Dust canvas',copper='Palette | 08 Dove gray')
OUT=(P/sys.argv[sys.argv.index('--')+1]).resolve();assert not OUT.exists();T=time.time()
s=bpy.context.scene;site=D.collections['Existing port | from 1.6.16b']
top=D.collections.new('Spaceport v01 | new parts');s.collection.children.link(top)
def coll(n):c=D.collections.new(n);top.children.link(c);return c

# ---------------------------------------------------------------- 1. take out the plain parts that get replaced
def loose(me):
    n=len(me.vertices);g=np.arange(n);e=np.empty(len(me.edges)*2,'i');me.edges.foreach_get('vertices',e);e=e.reshape(-1,2)
    while True:
        m=np.minimum(g[e[:,0]],g[e[:,1]]);h=g.copy();np.minimum.at(h,e[:,0],m);np.minimum.at(h,e[:,1],m);h=h[h]
        if(h==g).all():return g
        g=h
HALL=[(4292,-4067,0),(4292,-3753,pi),(6078,-4067,0),(6078,-3753,pi)];found=dict(shed=set(),tower=set(),stack=[],canopy=set())
def kill(n,a,b):
    c=(a+b)/2;d=b-a
    if 'Trade exchanges' in n:
        if d[2]>5 and abs(d[0]-14)<.3 and abs(d[1]-66)<.3:found['stack'].append((round(float(c[0]),1),round(float(c[1]),1),round(float(d[2])),n.split('|')[-1].strip()));return True
        if d[0]>150 and d[1]>70 and b[2]<40 and d[2]>5:
            if a[2]<1:found['shed'].add((round(float(c[0]),1),round(float(c[1]),1)))
            return True
        if d[2]>100 and 50<d[0]<70:found['tower'].add((round(float(c[0]),1),round(float(c[1]),1)));return True
        if a[2]>115 and b[2]<140 and d[0]>100:return True
        if b[2]<14 and((abs(d[0]-22)<2 and abs(d[1]-27)<.5) or (abs(d[0]-3)<.2 and abs(d[1]-3)<.2)):
            found['canopy'].add((c[0]>5185,round(float(c[1]))));return True
    if 'central walk' in n:
        for x,y,_ in HALL:
            if abs(c[0]-x)<100 and abs(c[1]-y)<8 and ((d[0]>200 and d[1]>90) or (a[2]>44 and abs(d[0]-17)<.5)):return True
    return False
rep={}
for o in list(site.objects):
    if 'Trade exchanges' not in o.name and 'central walk' not in o.name:continue
    me=o.data;a=np.empty(len(me.vertices)*3,'f');me.vertices.foreach_get('co',a);M=np.array(o.matrix_world);w=(a.reshape(-1,3)@M[:3,:3].T+M[:3,3])*U-O
    g=loose(me);idx=np.unique(g,return_inverse=True)[1];n=idx.max()+1
    lo=np.full((n,3),1e9);hi=-lo;np.minimum.at(lo,idx,w);np.maximum.at(hi,idx,w)
    k=np.array([kill(o.name,lo[i],hi[i]) for i in range(n)])
    if k.any():
        rep[o.name]=[[round(float(v),2) for v in(*lo[i],*hi[i])] for i in np.where(k)[0]]
        o.data=me=me.copy();b=bmesh.new();b.from_mesh(me);b.verts.ensure_lookup_table();bmesh.ops.delete(b,geom=[b.verts[int(i)] for i in np.where(k[idx])[0]],context='VERTS');b.to_mesh(me);b.free()
(P/(OUT.stem+'_removed.json')).write_text(json.dumps(rep,indent=0,ensure_ascii=False),'utf8')
print('REMOVED',{k:len(v) for k,v in rep.items()});print('FOUND sheds',sorted(found['shed']),'towers',sorted(found['tower']),'stacks',len(found['stack']),'canopies',sorted(found['canopy']))

# ---------------------------------------------------------------- helpers
def arc(k,m,prof,a0,a1,step=2.5):
    """Sweeps a (radius, height) profile round the centre, angles in degrees."""
    n=max(1,round(abs(a1-a0)/step));k.loft(m,[[(r*cos(a),r*sin(a),z) for r,z in prof] for a in(radians(a0+(a1-a0)*j/n) for j in range(n+1))])
def fin(k,m,a,st):
    """Radial fin. st: (z, inner radius, outer radius, half width)."""
    a=radians(a);c,q=cos(a),sin(a);k.loft(m,[[(c*x-q*y,q*x+c*y,z) for x,y in((ri,-w),(ro,-w*.75),(ro,w*.75),(ri,w))] for z,ri,ro,w in st])
def merge(k,o,x,y,z,a):
    c,q=cos(a),sin(a);v=[(x+c*p[0]-q*p[1],y+q*p[0]+c*p[1],z+p[2]) for p in o.v]
    for i,m in enumerate(o.mats):
        f=[t for t,j in zip(o.f,o.m) if j==i];u=sorted({p for t in f for p in t});e={p:j for j,p in enumerate(u)};k.add(m,[v[p] for p in u],[tuple(e[p] for p in t) for t in f])
def slope(k,b0,b1,t0,t1):
    b0,b1,t0,t1=map(Vector,(b0,b1,t0,t1));m0=(b0+b1)/2;u=(b1-b0).normalized();v=(t0+t1)/2-m0;v-=u*v.dot(u);return Fr(k,m0,u,v,(b1-b0).length,(t1-t0).length,v.length)
def rib(f,m,u,st):k=f.k;k.loft(m,[[f.p(u*x+i*e,v,z) for i,z in((-1,-.7),(1,-.7),(.72,d),(-.72,d))] for v,d,e,x in st])
def ridge(k,m,f,u,v,w,h,d):
    """Cheap raised rib: a front and four sides."""
    k.add(m,[f.p(u-w/2,v,-.08),f.p(u+w/2,v,-.08),f.p(u+w/2,v+h,-.08),f.p(u-w/2,v+h,-.08),f.p(u-w*.3,v+w*.2,d),f.p(u+w*.3,v+w*.2,d),f.p(u+w*.3,v+h-w*.2,d),f.p(u-w*.3,v+h-w*.2,d)],[(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)])

# ---------------------------------------------------------------- 2. freight halls on the city road
c=coll('01 | Freight halls');k=Kit('Freight hall')
k.body('stone',0,0,[(-.3,223,115,8),(1.4,223,115,8),(2.2,220,112,7)])
A=(0,218,110,7);B1=(20,210,102,6.4);k.body('pale',0,0,[A,B1]);F=k.faces(0,0,A,B1)
for n,f in F.items():
    b=9 if n in'NS' else 5;p=f.W/b
    p=(f.W1-3.6)/b
    for j in range(b+1):rib(f,'stone',-p*b/2+j*p,[(-.2,2.3,2.7,1),(9,1.6,2.0,1),(16,1.5,1.7,1),(f.H,2.9,2.1,1)])
    for j in range(b):
        u=-p*b/2+(j+.5)*p;door=(n in'EW' and j in(1,2,3)) or (n in'NS' and j in(1,4,7))
        if door:f.shutter(u,.4,min(13,p*.62),12,1.3,1.9,8)
        else:f.louvre(u,9.5,p*.56,6,6,1.2);f.block('clay',u,1.6,p*.6,6,.9,.3)
k.body('bronze',0,0,[(19.5,212,104,6.6),(21.2,217,109,8),(23.6,217,109,8),(24.4,215,107,7.6)])                # cornice and roof edge
k.rail([(p[0],p[1],24.2) for p in ring(213,105,7)],1.3,9,True)
pr=[(-36,24),(-35.4,28.5),(-31,32.6),(-22,35.8),(-9,37.6),(0,38),(9,37.6),(22,35.8),(31,32.6),(35.4,28.5),(36,24)]    # one long vault with hipped ends
def cut(x,e,h,m='pale'):return [(x,y*e,24+(z-24)*h) for y,z in pr]
k.loft('pale',[cut(q*(78+16*sin(e)),.45+.55*cos(e)**.6,max(.04,cos(e))) for q,E in((-1,(1.52,1.3,1.05,.75,.4,0)),(1,(0,.4,.75,1.05,1.3,1.52))) for e in E])
for j in range(9):                                                                                            # arches over the vault
    x=-78+j*19.5;q=[(y*1.02,z+.9) for y,z in pr];q[0]=(-37.4,23.9);q[-1]=(37.4,23.9);k.loft('stone',[[(x+i*1.5,y,z) for y,z in q] for i in(-1,1)])
for j in range(8):                                                                                            # roof lights between the arches, on both slopes
    x=-78+(j+.5)*19.5
    for q in(-1,1):
        f=slope(k,(x-q*5.6,-q*22.6,35.5),(x+q*5.6,-q*22.6,35.5),(x-q*5.6,-q*9.6,37.4),(x+q*5.6,-q*9.6,37.4));f.block('glass',0,.6,10.6,11.8,.35,.1);f.frame('bronze',0,.6,10.6,11.8,.8,.8)
        for i in(1,2):f.block('bronze',0,.6+11.8*i/3,10.6,.5,.7,.1)
for x in(-70,-35,0,35,70):                                                                                    # air intakes along the roof terrace
    for q in(-1,1):
        a,b=(23.9,16,8,1.6),(28.4,14.6,6.8,1.4);k.body('grey',x,q*45.5,[a,b])
        for f in k.faces(x,q*45.5,a,b).values():f.louvre(0,.7,f.W*.74,2.7,4,.5)
        k.box('bronze',x,q*45.5,28.2,11,4.4,.7,.2)
me=k.mesh()
for i,(x,y) in enumerate(sorted(found['shed'])):place(me,f'Freight hall {i+1}',c,x,-4020 if y==-3990 else y,.3)      # the old one stood partly on the entry road

# ---------------------------------------------------------------- 3. approach control towers
c=coll('02 | Control towers');k=Kit('Port control tower')
k.lathe('stone',0,0,[(43,-.3),(43,1.6),(41,2.6)],16);k.lathe('stone',0,0,[(38,2.4),(38,9.6),(36.4,11),(30,12)],16)     # base with the staff floor
for j in range(16):
    a=tau*(j+.5)/16;R=38*cos(pi/16);f=Fr(k,(R*cos(a),R*sin(a),2.6),(-sin(a),cos(a),0),(0,0,1))
    if j%4==0:f.shutter(0,0,6,5,.8,1.4,5)
    else:f.windows(0,1.6,8.5,3.2,3,.6)
SH=[(31,11),(26,20),(21.5,34),(18.6,52),(17.6,70),(18.2,86),(21,98),(27,108),(36,114.5),(41,116.5)]
k.lathe('pale',0,0,SH,32)
for j in range(8):
    fin(k,'stone',45*j,[(2.4,28,42,2.6),(8,26,38.5,2.4),(20,23,30.5,2.1),(34,19,25.2,1.8),(52,16.5,21.4,1.6),(70,15.6,20,1.5),(86,16,21,1.5),(98,18,24.6,1.6),(108,23,32.5,1.7),(115.6,32,44.5,1.9)])
for j in range(8):                                                                                            # tall windows of the lift and stair core
    a=radians(45*j+22.5)
    for z0,z1,r0,r1 in((37,51,20.8,18.7),(54,69,18.4,17.6),(72,85,17.7,18.1)):
        f=slope(k,*[((r*cos(a)-e*sin(a)),(r*sin(a)+e*cos(a)),z) for r,z,e in((r0,z0,-2.6),(r0,z0,2.6),(r1,z1,-2.6),(r1,z1,2.6))])
        (f.windows if j%2 else f.louvre)(0,0,4.2,f.H,*((1,.7) if j%2 else (10,1.0)))
k.lathe('bronze',0,0,[(40,115.6),(50,116.4),(52,117.4),(52,118.6),(46,118.6)],48)                              # gallery
k.hoop('iron',0,0,51.4,119.7,.16,.16,48);k.hoop('iron',0,0,51.4,119.1,.13,.13,48)
for j in range(48):a=tau*j/48;k.bar('iron',(51.4*cos(a),51.4*sin(a),118.4),(51.4*cos(a),51.4*sin(a),119.8),.16)
k.lathe('dark',0,0,[(43,118.4),(43,119.6)],32);k.lathe('glass',0,0,[(43.2,119.4),(47.6,127.6)],32)               # outward leaning control room
for j in range(32):a=tau*j/32;k.bar('bronze',(43.4*cos(a),43.4*sin(a),119.2),(47.9*cos(a),47.9*sin(a),127.8),.7,1.1,(cos(a),sin(a),0))
k.hoop('bronze',0,0,46,123.4,.9,.5,32)
k.lathe('pale',0,0,[(47,127.2),(56.6,128.6),(58,130),(58,131.8),(54,133.6),(30,136.2),(24,136.4)],48)            # shaded roof
for j in range(16):a=radians(22.5*j+11.25);k.bar('stone',(56.6*cos(a),56.6*sin(a),132.3),(27*cos(a),27*sin(a),136.4),1.3,1.2)
k.lathe('stone',0,0,[(24,135.6),(23,138),(17,138.4)],24)
for j in range(12):
    a=tau*j/12;f=Fr(k,(23.4*cos(a),23.4*sin(a),136.3),(-sin(a),cos(a),0),(0,0,1));f.block('iron',0,0,7,1.2,.5,.2)
k.lathe('bronze',0,0,[(9,138),(7.6,138.7),(5,139),(5,139.05)],24)                                            # seat of the kept beacon
for x,y,h in((13,6,155),(-12,9,149),(3,-14,152)):
    k.lathe('iron',x,y,[(1.6,137.8),(1.1,140),(.5,h-4),(.5,h)],10);k.bar('iron',(x-2.4,y,146),(x+2.4,y,146),.3);k.lathe('ice',x,y,[(.9,h-.2),(.9,h+.8)],10)
me=k.mesh()
for i,(x,y) in enumerate(sorted(found['tower'])):place(me,f'Port control tower {i+1}',c,x,y,.3)

# ---------------------------------------------------------------- 4. reception halls beside the entry road. Local +y is the road side.
c=coll('03 | Reception halls');k=Kit('Reception hall')
def oc(z,hx,hy,cx,cy,r=None):
    r=r or hy                                                                                                 # r: half depth on the road side, where the kept arcade stands
    return [(x,y,z) for x,y in((-hx+cx,-hy),(hx-cx,-hy),(hx,-hy+cy),(hx,r-cy),(hx-cx,r),(-hx+cx,r),(-hx,r-cy),(-hx,-hy+cy))]
W0=oc(0,160,88,38.4,21.1);W1=oc(30,147.2,81,35.3,19.5);k.loft('clay',[W0,W1])
FC=[slope(k,W0[i],W0[(i+1)%8],W1[i],W1[(i+1)%8]) for i in range(8)]                                             # 0 back, 2 and 6 ends, 4 road, odd = corners
f=FC[0];p=218/9
for j in range(10):rib(f,'pale',-109+j*p,[(-.2,3.4,3.0,1),(12,2.2,2.2,1),(24,1.8,1.9,1),(f.H,3.6,2.4,1)])
for j in range(9):
    u=-109+(j+.5)*p;f.block('dark',u,2,p*.52,19,.2,.05);f.frame('bronze',u,2,p*.52,19,1.1,1.5)
    for i in(-1,0,1):f.block('bronze',u+i*p*.13,2,.6,19,1.0,.1)
    f.block('stone',u,12.4,p*.52,1.5,1.3,.1);f.louvre(u,24,p*.5,3,3,.8)
for i in(2,6):                                                                                                # ends: the main entrances
    f=FC[i];k.loft('pale',[[f.p(u,v,z) for u,v in((-19,0),(-19,23),(-15,27),(15,27),(19,23),(19,0),(13.5,0),(13.5,19.5),(11,22),(-11,22),(-13.5,19.5),(-13.5,0))] for z in(-3,4.6)])
    f.block('dark',0,.3,26,21,.4,.1);[f.block('bronze',u,.3,1,20.5,1.2,.2) for u in(-8,-2.7,2.7,8)];f.block('bronze',0,13,26,1.2,1.3,.2);f.block('lamp',0,20.2,18,.6,1.3,.2)
    for q in(-1,1):
        for m in(33,51):f.windows(q*m,9,11,13,3,.8)
        for m in(23.5,42,59):rib(f,'pale',q*m,[(-.2,3,2.2,1),(12,2,1.7,1),(f.H,2.6,1.9,1)])
for i in(1,3,5,7):f=FC[i];f.louvre(0,8,f.W*.5,14,9,1.5);[rib(f,'pale',q*f.W*.42,[(-.2,2.6,2,1),(12,1.8,1.6,.97),(f.H,2.8,1.8,.93)]) for q in(-1,1)]
k.loft('bronze',[oc(29.7,148.5,82.2,35.6,19.8,81.1),oc(31.2,151.5,84.6,36.3,20.4,80.4),oc(33.4,151.5,84.6,36.3,20.4,78.2),oc(34.2,149.5,82.8,35.8,20,77.4)])
R0=oc(33.8,146,79.5,35,19.2,77.7);R1=oc(41.3,131,70.4,31.6,17,70);k.loft('stone',[R0,R1])                               # sloped roof with standing seams
for i in range(8):
    f=slope(k,R0[i],R0[(i+1)%8],R1[i],R1[(i+1)%8]);n=max(2,round(f.W/14))
    for j in range(1,n if i!=4 else 1):
        u=(-.5+j/n)*f.W1;k.bar('pale',f.p(u,-.3,.2),f.p(u,f.H,.2),.9,1.0,tuple(f.n))
    a,b=Vector(R0[i]),Vector(R1[i]);k.bar('pale',a.lerp(b,-.02),b,1.3,1.3)
k.loft('green',[oc(41,130,69.4,31.4,16.8),oc(42.4,127,66.6,30.6,16)])
for j in range(7):                                                                                            # roof light hoods, glass towards the evening sun
    x=-87+29*j;pr=[(-8,42),(-8,46.4),(-6.6,48),(-3,48.2),(3,46.6),(8.6,43.8),(9.4,42)];k.loft('pale',[[(x+u,y,z) for u,z in pr] for y in(-46,46)])
    for y in(-46,-15.3,15.3,46):k.loft('stone',[[(x+u*1.05-.3,y+e,42+(z-42)*1.08) for u,z in pr] for e in(-.8,.8)])
    for y in(-30.6,0,30.6):f=Fr(k,(x-8,y,42),(0,-1,0),(0,0,1));f.windows(0,.7,27,3.2,6,.6)
me=k.mesh()
for i,(x,y,a) in enumerate(HALL):place(me,f'Reception hall {i+1}',c,x,y,.3,a)

# ---------------------------------------------------------------- 5. equipment on the six passenger pads. Local +y is the bridge.
c=coll('04 | Passenger pads');k=Kit('Passenger pad equipment')
arc(k,'pale',[(142.4,-.1),(145.6,-.1),(145.6,1.1),(144.9,1.7),(143.1,1.7),(142.4,1.0)],109,431)                 # raised edge
for j in range(54):
    a=112+j*5.9
    if a<428:arc(k,'ice' if j%3==0 else 'lamp',[(142.2,.35),(142.6,.35),(142.6,.8),(142.2,.8)],a,a+2.2,2.2)
for a0 in(196,226,256,286,316):                                                                              # leaning blast screens, away from the concourse
    arc(k,'stone',[(137.6,-.1),(142.1,-.1),(142.1,1.3),(145.2,8.6),(144.3,9),(140.4,3.2),(137.6,1.2)],a0,a0+28,2)
    arc(k,'bronze',[(144,8.4),(145.6,8.4),(145.6,9.5),(144,9.5)],a0,a0+28,2)
    for j in range(6):fin(k,'pale',a0+1.2+j*5.12,[(-.1,133.6,141.5,.9),(1.4,134.6,141.9,.8),(4.6,140,143.2,.6),(8.4,143.1,144.8,.5)]);fin(k,'pale',a0+1.2+j*5.12,[(-.1,141.8,143,.9),(1.4,141.8,143.4,.8),(7.9,144.6,145.9,.5)])
for a0 in(35.5,116.5):                                                                                          # passenger shelters on both sides of the bridge
    arc(k,'stone',[(129.6,-.1),(141.6,-.1),(141.6,.7),(129.6,.7)],a0,a0+28,2);arc(k,'clay',[(139.4,.5),(141,.5),(140.6,7.2),(139.6,7.2)],a0+1,a0+27,2)
    arc(k,'glass',[(132.4,.5),(132.7,.5),(131.8,6.8),(131.5,6.8)],a0+1,a0+27,2)
    arc(k,'pale',[(127,8.2),(128,9.4),(134,10),(141.8,8.9),(142.2,7.6),(139,6.8),(131,6.8)],a0-.6,a0+28.6,2);arc(k,'lamp',[(129.4,7.1),(130.2,7.1),(130.2,7.6),(129.4,7.6)],a0,a0+28,2)
    for j in range(8):fin(k,'bronze',a0+j*4,[(.4,131.2,133.2,.45),(4,131.4,132.9,.4),(7.6,129.2,133,.4)])
    for q in(1,27):fin(k,'clay',a0+q,[(.5,132.4,140.8,.35),(7.1,131.7,140.4,.35)])
    for j in range(7):fin(k,'stone',a0+2+j*4,[(9.0,128.4,141,.5),(10.2,129.6,140,.45)])
for a in(68.5,111.5):                                                                                          # power and water posts
    q=Kit('post');q.body('grey',0,0,[(-.1,7,3.6,.6),(2.6,6.4,3,.5),(3.2,5,2,.4)]);F=q.faces(0,0,(-.1,7,3.6,.6),(2.6,6.4,3,.5));[F[n].louvre(0,.6,4,1.5,3,.4) for n in'NS'];merge(k,q,138*cos(radians(a)),138*sin(radians(a)),0,radians(a+90))
me=k.mesh();PAD=[(5185+q*366,-3910+w*210,0 if w<0 else pi) for q in(-1,1) for w in(-1,1)]+[(5185,-4332,0),(5185,-3488,pi)]
for i,(x,y,a) in enumerate(PAD):place(me,f'Passenger pad equipment {i+1}',c,x,y,73.7,a)

# ---------------------------------------------------------------- 6. edge of the two raised Guild docks. Local +y is the bridge.
c=coll('05 | Guild docks');k=Kit('Guild dock equipment')
arc(k,'pale',[(332.6,-.1),(337.4,-.1),(337.4,1.6),(336.2,2.6),(333.8,2.6),(332.6,1.5)],103,437,2)
for a0,a1 in((206,230),(233,257),(260,280),(283,307),(310,334),(117,147),(33,63)):                              # tall blast screens
    arc(k,'stone',[(326,-.1),(333,-.1),(333,2),(337.6,14.4),(336.2,15),(330.4,5),(326,2)],a0,a1,2);arc(k,'bronze',[(335.8,14),(338.4,14),(338.4,15.8),(335.8,15.8)],a0,a1,2)
    n=round((a1-a0)/3.4)
    for j in range(n+1):fin(k,'pale',a0+.5+(a1-a0-1)*j/n,[(-.1,319,332,1.6),(2.4,321,332.6,1.4),(8,330.4,334.6,1.1),(14,334.6,337,.9)]);fin(k,'pale',a0+.5+(a1-a0-1)*j/n,[(-.1,332.6,334.8,1.6),(2.2,332.6,335.4,1.4),(13.6,336.6,338.3,.9)])
L=Kit('lift')                                                                                                 # freight lift head, doors on local -y
a,b=(0,44,17,3),(13,41,14.6,2.6);L.body('stone',0,0,[(-.1,46,19,3.4),(1.2,46,19,3.4),(1.8,44,17,3)]);L.body('clay',0,0,[a,b]);F=L.faces(0,0,a,b)
F['S'].shutter(0,.6,24,9,1.3,2,7)
for n in'NEW':F[n].louvre(0,3,F[n].W*.6,6.5,6,1)
for q in(-1,1):
    for n in'NS':rib(F[n],'pale',q*F[n].W*.43,[(-.2,2.2,1.7,1),(7,1.4,1.3,.98),(F[n].H,2.3,1.5,.95)])
L.body('bronze',0,0,[(12.6,42.4,16,3),(14,44.6,18,3.4),(15.6,44.6,18,3.4),(16.2,43,16.6,3)])
for q in(-1,1):
    L.lathe('iron',q*11,0,[(4.6,16),(4.6,18.4),(5.4,19.4),(4.2,19.4),(4.2,18),(.8,18),(.8,19)],20)
for a in(168,192,12,-12):merge(k,L,323*cos(radians(a)),323*sin(radians(a)),0,radians(a-90))
me=k.mesh();DOCK=[(4481,-5060),(5889,-5060)]
for i,(x,y) in enumerate(DOCK):place(me,f'Guild dock equipment {i+1}',c,x,y,105.7)

# ---------------------------------------------------------------- 7. freight canopies on the west apron
c=coll('06 | Freight yard');k=Kit('Freight canopy')
k.body('stone',0,0,[(-.1,198,12,1),(1.1,198,12,1),(1.4,197,11.2,.8)])                                           # loading platform
for q in(-1,1):k.loft('stone',[[(q*98.6,y,-.1),(q*98.6,y,1.35),(q*103,y,.05),(q*103,y,-.1)] for y in(-5,5)])
for j in range(9):
    x=-92+23*j;k.body('pale',x,0,[(1.2,4,4,.8),(2.4,2.8,2.8,.6),(7.6,2.2,2.4,.5)])
    for q in(-1,1):k.loft('pale',[[(x+i*w,q*y+e,z) for i,e in((-1,-w),(1,-w),(1,w),(-1,w))] for y,z,w in((0,6.4,1.1),(5,10.2,.9),(9.6,12.9,.7))])
    k.box('lamp',x,0,7.5,1.6,1.8,.5,.1)
up=[(-13.4,14.6),(-12.6,15.3),(-6,13.6),(0,12.7),(6,13.6),(12.6,15.3),(13.4,14.6),(12.6,14.2),(6,12.5),(0,11.6),(-6,12.5),(-12.6,14.2)]
k.loft('shade',[[(x,y,z) for y,z in up] for x in(-102.5,102.5)])
for j in range(19):x=-101.7+11.3*j;k.loft('bronze',[[(x+e,y*1.005,z+(.55 if i<7 else -.35)) for i,(y,z) in enumerate(up)] for e in(-.5,.5)])
k.loft('bronze',[[(x,y,z) for y,z in((-.9,12.4),(.9,12.4),(.6,13.5),(-.6,13.5))] for x in(-102.7,102.7)])         # gutter
for x,w,m in((-74,9,'copper'),(-62,8,'blue'),(-28,9,'blue'),(17,8,'copper'),(28.5,9,'copper'),(66,9,'blue')):
    k.body(m,x,0,[(1.3,w,7,.5),(1.8,w,7,.5),(2,w-.5,6.5,.4),(4.8,w-.5,6.5,.4),(5,w,7,.5),(5.5,w,7,.5)])
    for f in k.faces(x,0,(2,w-.5,6.5,.4),(4.8,w-.5,6.5,.4)).values():[ridge(k,m,f,u*f.W*.3,0,.8,2.8,.24) for u in(-1,0,1)]
me=k.mesh();assert len(found['canopy'])>=2
CAN=sorted({(e,y) for e,y in found['canopy']})
print('CANOPY rows',CAN)
for i,y in enumerate(sorted({-4642,-4398})):place(me,f'Freight canopy {i+1}',c,3947,y,.35)

# ---------------------------------------------------------------- 8. container stacks: 3 heights, colours of the old blocks
OLD={'Ivory':'copper','Ochre':'Basin | Ochre','Slate':'Basin | Slate','Red plaster':'blue','Bronze':'Basin | Bronze','Dove':'copper'};stackm={}
def stack(H):
    t={7:1,12:2,17:3}[H];h=H/t;k=Kit(f'Container stack {t} high')
    for i in range(t):
        for j in range(4):
            y=-24.75+16.5*j+(.25 if (i+j)%2 else -.2);x=.15*((i*2+j)%3-1);w,d=13.4,15.7;z=i*h
            k.loft('copper',[ring(w-e,d-e,.5,x,y,zz) for zz,e in((z,0),(z+.6,0),(z+.8,.7),(z+h-.8,.7),(z+h-.6,0),(z+h+(.03 if i<t-1 else 0),0))])
            for q in(-1,1):
                f=Fr(k,(x+q*(w/2-.35),y,z+.8),(0,q,0),(0,0,1))
                for u in(-5.6,-2.8,0,2.8,5.6):ridge(k,'copper',f,u,0,1.5,h-1.6,.33)
                f=Fr(k,(x,y+q*(d/2-.35),z+.8),(-q,0,0),(0,0,1))
                for u in(-3,3):ridge(k,'iron',f,u,0,1.0,h-1.6,.33)
    return k.mesh()
for x,y,H,n in found['stack']:
    if (H,n) not in stackm:
        m=stackm.get(H) or stackm.setdefault(H,stack(H));me=m.copy();me.name=f'{m.name}, {n}'
        old=[x_ for x_ in D.objects if 'Trade exchanges' in x_.name and x_.name.endswith(n)]
        if old:me.materials[0]=old[0].data.materials[0]
        stackm[(H,n)]=me
for i,(x,y,H,n) in enumerate(sorted(found['stack'])):place(stackm[(H,n)],f'Container stack {i+1:03d}',c,x,y,.3)

# ---------------------------------------------------------------- 9. light masts on the aprons
c=coll('07 | Light masts');k=Kit('Port light mast')
k.body('stone',0,0,[(-.2,7,7,1.8),(1.8,7,7,1.8),(2.6,5,5,1.3)]);k.body('grey',0,0,[(2.4,3,3,.9),(24,2,2,.6),(40,1.4,1.4,.4)]);k.body('iron',0,0,[(12,3.4,3.4,1),(13,3.4,3.4,1)])
k.lathe('bronze',0,0,[(1.6,37.6),(6.6,38.6),(7.2,39.4),(7.2,40.2),(2,41.6),(.6,43)],24)
for j in range(6):fin(k,'bronze',60*j,[(34.6,.6,1.1,.3),(38.8,.6,6,.3)])
k.lathe('lamp',0,0,[(5.9,38.2),(6.1,38.75),(3,38.75),(3,38.2)],24)
me=k.mesh();MAST=[(4240,-4200),(4240,-4500),(4550,-4230),(4550,-4480),(4112,-3695),(4112,-3512)];MAST+=[(10370-x,y) for x,y in MAST]
for i,(x,y) in enumerate(MAST):place(me,f'Port light mast {i+1}',c,x,y,.35)

# ---------------------------------------------------------------- save
tri=0
for o in top.all_objects:o.data.calc_loop_triangles();tri+=len(o.data.loop_triangles)
use={o.data for o in top.all_objects};print('NEW objects',len(top.all_objects),'triangles shown',tri,'stored',sum(len(m.loop_triangles) for m in use),'t',round(time.time()-T,1))
for m in sorted(use,key=lambda m:-len(m.loop_triangles))[:9]:print('   ',m.name,len(m.loop_triangles))
bpy.context.preferences.filepaths.file_preview_type='NONE'
bpy.ops.wm.save_as_mainfile(filepath=str(OUT),compress=True,copy=True);print('SAVED',OUT.name,OUT.stat().st_size)
