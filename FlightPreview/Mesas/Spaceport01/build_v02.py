# Spaceport v02: customs depots, barracks, paving and the port's own materials, added to v01. The input file is not changed.
# blender -b Spaceport_v01_clay.blend --python build_v02.py -- OUT.blend
import bpy as _blender
if not _blender.app.background:
    raise RuntimeError('Run in a fresh background Blender session')

import sys,json,time
from pathlib import Path
P=Path(__file__).resolve().parent;exec((P/'kit.py').read_text('utf8'))
import bmesh
OUT=(P/sys.argv[sys.argv.index('--')+1]).resolve();assert not OUT.exists();T=time.time()
site=D.collections['Existing port | from 1.6.16b'];top=D.collections['Spaceport v01 | new parts'];top.name='Spaceport | new parts'
def coll(n):c=D.collections.new(n);top.children.link(c);return c

# ---------------------------------------------------------------- 1. materials: copies, the originals stay as they are
def tint(new,src,build):
    """Copy of a material with something multiplied into its base colour."""
    m=find(src).copy();m.name=new;t=m.node_tree;b=next(n for n in t.nodes if n.type=='BSDF_PRINCIPLED');i=b.inputs['Base Color']
    x=t.nodes.new('ShaderNodeMixRGB');x.blend_type='MULTIPLY';x.inputs[0].default_value=1
    if i.is_linked:t.links.new(i.links[0].from_socket,x.inputs[1])
    else:x.inputs[1].default_value=i.default_value
    build(t,x);t.links.new(x.outputs[0],i);return m
POS=next(n.node_tree for n in find('163 | Industrial road').node_tree.nodes if n.type=='GROUP')                 # city position, does not swim when the city slides
def slabs(size,joint,lo=.91,hi=1.05,dark=.6,gain=(1,1,1)):
    def go(t,x):
        N=t.nodes.new;L=t.links.new;g=N('ShaderNodeGroup');g.node_tree=POS
        def vm(op,a,b=None):
            n=N('ShaderNodeVectorMath');n.operation=op;L(a,n.inputs[0])
            if b is not None:n.inputs[1].default_value=b
            return n.outputs[0]
        def ma(op,a,b):
            n=N('ShaderNodeMath');n.operation=op;L(a,n.inputs[0])
            if isinstance(b,(int,float)):n.inputs[1].default_value=b
            else:L(b,n.inputs[1])
            return n.outputs[0]
        q=vm('MULTIPLY',g.outputs['Position'],(U/size,U/size,0));q=vm('ADD',q,(.013,.013,.5));fl=vm('FLOOR',q);fr=vm('FRACTION',q)
        w=N('ShaderNodeTexWhiteNoise');w.noise_dimensions='2D';L(fl,w.inputs['Vector']);s=N('ShaderNodeSeparateXYZ');L(fr,s.inputs[0])
        e=[ma('ABSOLUTE',ma('SUBTRACT',s.outputs[i],.5),0) for i in(0,1)];edge=ma('GREATER_THAN',ma('MAXIMUM',e[0],e[1]),.5-joint/size/2)
        tone=ma('ADD',ma('MULTIPLY',w.outputs['Value'],hi-lo),lo);v=ma('MULTIPLY',tone,ma('SUBTRACT',ma('MULTIPLY',edge,-(1-dark)),-1.))
        c=N('ShaderNodeCombineColor')
        for i in range(3):L(ma('MULTIPLY',v,gain[i]),c.inputs[i])
        L(c.outputs[0],x.inputs[2])
    return go
def flat(c):
    def go(t,x):x.inputs[2].default_value=(*c,1)
    return go
tint('Port | apron slabs','163 | Industrial road',slabs(30,.7))
tint('Port | freight slabs','163 | Industrial road',slabs(24,.7,gain=(.86,.9,.95)))
tint('Port | walk slabs','163 | Worn limestone',slabs(12,.35,.94,1.04,.7))
tint('Port | court slabs','163 | Worn limestone',slabs(7.6,.22,.94,1.05,.68,(.62,.66,.72)))
tint('Port | track slabs','163 | Industrial road',slabs(11,.3,.93,1.05,.7,(.52,.54,.58)))
tint('Port | carmine render','163 | Earthen render',flat((.98,.15,.11)))
m=find('Niche lamp').copy();m.name='Port | lit window';b=m.node_tree.nodes['Principled BSDF'];b.inputs['Base Color'].default_value=(.5,.3,.14,1);b.inputs['Emission Color'].default_value=(1,.5,.2,1);b.inputs['Emission Strength'].default_value=.42;b.inputs['Roughness'].default_value=.3
ROLE.update(pale='163 | Bleached lime',stone='163 | Worn limestone',clay='163 | Earthen render',bronze='Citadel • Sand bronze',brass='Citadel • Pale brass',iron='Basin | Carbon steel',dark='Basin | Basalt',grey='Citadel • Tungsten',glass='Smoked indigo',lamp='Basin | Niche lamp',shade='Citadel • Dust canvas',
 red='Port | carmine render',warm='Port | lit window',track='Port | track slabs',walk='Port | walk slabs',graphite='Palette | 09 Graphite',gold='Palette | 05 Sun gold')
def paint(end,mat):
    o=[o for o in site.objects if o.name.endswith(end)];assert len(o)==1,(end,len(o));me=o[0].data=o[0].data.copy();assert len(me.materials)==1;me.materials[0]=find(mat);print('PAINT',o[0].name,'->',mat)
paint('Freight | Umber paving','Port | apron slabs');paint('Freight | Slate','Port | freight slabs');paint('great landing grounds | Slate','Port | freight slabs')
paint('passenger field | Slate','Port | apron slabs');paint('Trade exchanges | Ivory','Port | walk slabs');paint('central walk | Dust limestone','Port | walk slabs');paint('Parade court - 07 Blue gray','Port | court slabs')

def worn(t,x):                                                                                                # sun and sand wear on painted containers: broad patches and faint streaks down the sides
    N=t.nodes.new;L=t.links.new;g=N('ShaderNodeGroup');g.node_tree=POS;r=[]
    for s,f in(((.12,.12,.12),1.),((1.1,1.1,.07),1.)):
        v=N('ShaderNodeVectorMath');v.operation='MULTIPLY';L(g.outputs['Position'],v.inputs[0]);v.inputs[1].default_value=s
        n=N('ShaderNodeTexNoise');n.inputs['Scale'].default_value=f;n.inputs['Detail'].default_value=4;L(v.outputs[0],n.inputs['Vector']);r.append(n.outputs[0])
    m=N('ShaderNodeMath');m.operation='ADD';L(r[0],m.inputs[0]);L(r[1],m.inputs[1]);q=N('ShaderNodeValToRGB');q.color_ramp.elements[0].position=.36;q.color_ramp.elements[0].color=(.5,.43,.36,1);q.color_ramp.elements[1].position=.62;q.color_ramp.elements[1].color=(.86,.80,.70,1)
    h=N('ShaderNodeMath');h.operation='MULTIPLY';h.inputs[1].default_value=.5;L(m.outputs[0],h.inputs[0]);L(h.outputs[0],q.inputs[0]);L(q.outputs[0],x.inputs[2])
wear={}
for me in {o.data for o in top.all_objects if o.name.startswith(('Container stack','Freight canopy'))}:
    for i,m in enumerate(me.materials):
        if m.name.endswith(('Dove gray','Fremen light blue','Basin | Ochre','Basin | Slate','Basin | Bronze','Graphite','06 Carmine')):
            if m.name not in wear:wear[m.name]=tint('Port | worn '+m.name.split('|')[-1].strip(),m.name,worn)
            me.materials[i]=wear[m.name]
print('WORN',sorted(wear))
# ---------------------------------------------------------------- 2. take out the old depots and barracks
def loose(me):
    n=len(me.vertices);g=np.arange(n);e=np.empty(len(me.edges)*2,'i');me.edges.foreach_get('vertices',e);e=e.reshape(-1,2)
    while True:
        m=np.minimum(g[e[:,0]],g[e[:,1]]);h=g.copy();np.minimum.at(h,e[:,0],m);np.minimum.at(h,e[:,1],m);h=h[h]
        if(h==g).all():return g
        g=h
DEP=[(x,-3385) for x in(4206,4355,4504)];DEP+=[(10370-x,y) for x,y in DEP];BAR=[(3912,-4873),(3958,-4873),(4004,-4873)];rep={};gone=[]
for o in list(site.objects):
    if 'customs depot' in o.name:
        me=o.data;a=np.empty(len(me.vertices)*3,'f');me.vertices.foreach_get('co',a);M=np.array(o.matrix_world);w=(a.reshape(-1,3)@M[:3,:3].T+M[:3,3])*U-O
        idx=np.unique(loose(me),return_inverse=True)[1];n=idx.max()+1;lo=np.full((n,3),1e9);hi=-lo;np.minimum.at(lo,idx,w);np.maximum.at(hi,idx,w);c=(lo+hi)/2
        k=[any(abs(p[0]-x)<67 and abs(p[1]-y)<90 for x,y in DEP) for p in c];rep[o.name]=[int(n),int(sum(k))];assert all(k),(o.name,n,sum(k),c[[not q for q in k]][:4]);gone.append(o)
    elif o.name.startswith(('Barracks 1 - ','Barracks 2 - ','Barracks 3 - ')):rep[o.name]=[1,1];gone.append(o)
    elif o.type=='MESH' and not len(o.data.vertices):rep[o.name]=[0,0];gone.append(o)
assert sum(o.name.startswith('Barracks') for o in gone)==15
assert not any(o.children for o in gone)
for o in gone:D.objects.remove(o)
(P/(OUT.stem+'_removed.json')).write_text(json.dumps(rep,indent=0,ensure_ascii=False),'utf8');print('REMOVED',len(rep),rep)

# ---------------------------------------------------------------- helpers
def slope(k,b0,b1,t0,t1):
    b0,b1,t0,t1=map(Vector,(b0,b1,t0,t1));m0=(b0+b1)/2;u=(b1-b0).normalized();v=(t0+t1)/2-m0;v-=u*v.dot(u);return Fr(k,m0,u,v,(b1-b0).length,(t1-t0).length,v.length)
def sides(k,a,b):A=ring(a[1],a[2],a[3],0,0,a[0]);B=ring(b[1],b[2],b[3],0,0,b[0]);return [slope(k,A[i],A[(i+1)%8],B[i],B[(i+1)%8]) for i in range(8)]   # 0 S, 2 E, 4 N, 6 W, odd = corners
def rib(f,m,u,st):f.k.loft(m,[[f.p(u*x+i*e,v,z) for i,z in((-1,-.7),(1,-.7),(.72,d),(-.72,d))] for v,d,e,x in st])
def win(f,u,v,w,h,n,m='glass',d=.8,fr='bronze'):
    f.block(m,u,v,w,h,.12,.02);f.frame(fr,u,v,w,h,.6,d)
    for j in range(1,n):f.block(fr,u-w/2+w*j/n,v,.45,h,d-.1,.12)
def along(k,m,f,u0,u1,sec):k.loft(m,[[f.p(u,v,n) for v,n in sec] for u in(u0,u1)])

# ---------------------------------------------------------------- 3. customs depots. Local -y is the gate side.
c=coll('08 | Customs depots');k=Kit('Customs depot')
k.body('stone',0,0,[(-.3,133,155,21),(1.6,133,155,21),(2.4,131,153,20.6)])
A=(0,130,152,20.4);B=(30.5,122,144,18.6);k.body('clay',0,0,[A,B]);F=sides(k,A,B);f=F[0]
for u in(-43,-14.5,14.5,43):rib(f,'pale',u,[(-.2,4.2,2.7,1),(9,3.2,2.2,.995),(17,2.8,2.0,.985),(f.H,3.6,2.6,.965)])
for u in(-28.8,0,28.8):                                                                                       # three inspection gates
    f.shutter(u,.4,18.4,12.6,1.5,3,8);win(f,u*.98,22.6,19,4.2,6,'warm' if u==0 else 'glass')
along(k,'pale',f,-49,49,[(16.6,-.8),(17.6,8),(18.9,15.4),(20.2,15.4),(20.6,8),(21.1,-.8)])                        # one canopy over all gates
along(k,'brass',f,-49.4,49.4,[(18.6,15.0),(18.6,16.2),(20.6,16.2),(20.6,15.0)])
for u in(-43,-14.5,14.5,43):k.loft('stone',[[f.p(u+e,v,n) for v,n in((9.5,1),(12.5,3.6),(17.9,12.6),(19.2,13.4),(19.2,1))] for e in(-1.1,1.1)])
for i in(2,6):                                                                                                # sides: goods stores with high air slots
    f=F[i];p=(f.W1-4)/6
    for j in range(7):rib(f,'pale',-p*3+j*p,[(-.2,2.6,2.7,1),(10,1.7,2.0,1),(f.H,2.9,2.1,1)])
    for j in range(6):
        u=-p*3+(j+.5)*p
        if j==(1 if i==2 else 4):f.shutter(u,.4,11,11,1.3,2,7)
        else:f.louvre(u,16,p*.58,7.5,7,1.2);f.block('stone',u,2.6,p*.62,9.5,.9,.3)
f=F[4]
for u in(-43,-21.5,0,21.5,43):rib(f,'pale',u,[(-.2,2.8,2.7,1),(10,1.8,2.0,.99),(f.H,3.0,2.1,.965)])
for u in(-32,-10.7,10.7,32):win(f,u,14,12.5,9,4,'warm' if u==-10.7 else 'glass',.9);f.block('stone',u,2.6,13,8,.9,.3)
for i in(1,7):                                                                                                # offices beside the gates
    f=F[i];win(f,0,15,17,9.5,5,'warm' if i==7 else 'glass',.9);f.block('dark',0,.4,5,8.4,.3,.05);f.frame('bronze',0,.4,5,8.4,1,1.7);f.block('bronze',0,.4,.4,8.4,.7,.2)
    along(k,'pale',f,-5.4,5.4,[(10.2,-.5),(10.4,5),(11.3,5),(12.2,-.5)]);f.block('lamp',0,9.7,3.4,.5,2.2,.2)
    for u in(-11,11):f.louvre(u*.86,2.4,5,6,5,1)
for i in(3,5):f=F[i];f.louvre(0,8,f.W*.52,14,9,1.4)
for i in(1,3,5,7):f=F[i];[rib(f,'pale',q*f.W*.44,[(-.2,2.5,1.7,1),(12,1.8,1.4,.97),(f.H,2.7,1.6,.92)]) for q in(-1,1)]
k.body('bronze',0,0,[(29.8,123.5,145.5,19),(31,127,149,20)]);k.body('stone',0,0,[(30.6,128,150,20.2),(33.6,128,150,20.2),(34.6,125.6,147.6,19.6)])
k.body('shade',0,0,[(34.2,118,140,18.4),(35.0,118,140,18.4)]);k.rail([(p[0],p[1],34.5) for p in ring(123.6,145.6,19.2)],1.3,10,True)
pr=[(-12.5,34.7),(-12.5,39.2),(-10.8,41),(-6.5,41.5),(0,41),(7,39),(12.4,36.4),(13.4,34.7)]                         # three roof hoods, glass on one side
for x in(-34,0,34):
    k.loft('pale',[[(x+u,y,z) for u,z in pr] for y in(-52,52)])
    for j in range(7):y=-52+104*j/6;k.loft('stone',[[(x+u*1.05-.3,y+e,34.6+(z-34.6)*1.1) for u,z in pr] for e in(-.9,.9)])
    for j in range(6):f=Fr(k,(x-12.5,-52+104*(j+.5)/6,34.7),(0,-1,0),(0,0,1));win(f,0,1.2,13.2,2.7,4,'glass',.6)
for x in(-17,17):                                                                                             # air intakes between the hoods
    a,b=(34.6,8,12,1.4),(39,7,10.6,1.2);k.body('grey',x,0,[a,b]);[g.louvre(0,.8,g.W*.72,2.6,4,.5) for g in k.faces(x,0,a,b).values()];k.box('bronze',x,0,38.8,5.4,8,.7,.2)
for u in(-14.4,14.4):                                                                                         # islands between the lanes, one with the inspector's booth
    k.loft('stone',[[(u+x,y,z) for x,y in((-2.4,-104),(-1.2,-106.4),(1.2,-106.4),(2.4,-104),(2.4,-83),(-2.4,-83))] for z in(-.1,1.1)]);k.box('iron',u,-104,1,1.1,1.1,3,.2);k.box('lamp',u,-104,3.9,1.2,1.2,.6,.1)
    a,b=(1,3.9,9,.7),(6.4,3.7,8.6,.6);k.body('clay',u,-93,[a,b])
    for n,g in k.faces(u,-93,a,b).items():win(g,0,1.9,g.W*.76,2.3,3 if n in'EW' else 2,'warm',.35)
    k.body('pale',u,-93,[(6.2,5.6,11.4,1.2),(6.9,6.4,12.4,1.4),(7.5,6,12,1.3)])
k.box('walk',0,-94,-.1,98,37,.2,.05)                                                                          # paved strip in front of the gates
for u in(-43.5,-14.4,14.4,43.5):
    for y0,y1 in((-112,-107),(-82,-79)) if abs(u)<20 else((-112,-79),):k.box('brass',u,(y0+y1)/2,.05,.8,y1-y0,.1,.02)
me=k.mesh()
for i,(x,y) in enumerate(DEP):place(me,f'Customs depot {i+1}',c,x,y,.3)

# ---------------------------------------------------------------- 4. barracks. Local -y is the parade court. Same plots as before.
c=coll('09 | Barracks');k=Kit('Atreides barracks')
k.body('stone',0,0,[(-.1,44,43,4),(1.7,44,43,4),(2.4,43,42,3.8)])
A=(2.2,42.6,41.6,3.7);B=(17.6,40.6,39.6,3.4);k.body('red',0,0,[A,B]);F=sides(k,A,B)
for i in(0,2,4,6):
    f=F[i];p=(f.W1-1.6)/6
    for j in range(7):
        if i==0 and j==3:continue
        rib(f,'red',-p*3+j*p,[(-1.0,1.5,1.0,1),(6,1.0,.75,1),(f.H,1.5,.9,1)])
    for j in range(6):
        if i==0 and j in(2,3):continue
        u=-p*3+(j+.5)*p;warm='warm' if (i,j) in((0,0),(0,4),(2,2),(6,3),(6,4)) else 'glass';win(f,u,7.6,2.6,5.2,1,warm,.55);f.block('dark',u,1.2,2.6,3.6,.3,.05)
f=F[0]                                                                                                        # entrance porch with a deep, calm frame
k.loft('stone',[[f.p(u,v,z) for u,v in((-6.8,-2.8),(-6.4,11.6),(-5,13.2),(5,13.2),(6.4,11.6),(6.8,-2.8),(4.4,-2.8),(4.4,8.8),(3.6,9.8),(-3.6,9.8),(-4.4,8.8),(-4.4,-2.8))] for z in(-1,4.6)])
f.block('graphite',0,-.2,9,10.4,.3,.05);[f.block('bronze',u,-.2,.45,9.6,.8,.2) for u in(-2.2,0,2.2)];f.block('lamp',0,9.0,6.6,.4,1.6,.2)
f.block('gold',0,10.6,1.1,1.9,4.9,4.3)                                                                          # small house mark over the door
ST=[(-20,-.1),(-20,2.02),(-25.8,2.02)]+[q for j in range(4) for q in((-25.8-.55*j,1.62-.4*j),(-26.35-.55*j,1.62-.4*j))]+[(-28,-.1)];k.loft('stone',[[(x,y,z) for y,z in ST] for x in(-4.5,4.5)])       # steps in one piece between the porch legs
k.body('stone',0,0,[(17.2,41.4,40.4,3.6),(18.2,43,42,4),(19.6,43,42,4),(20.1,42,41,3.8)])                       # parapet band
A2=(19.8,34,28,3);B2=(26,32.4,26.4,2.8)
def up(st):return [(q[0],q[1],q[2],q[3],0,3.5) for q in st]
k.body('red',0,0,up([A2,B2]))
for n,g in k.faces(0,0,*up([A2,B2])).items():
    b=4 if n in'NS' else 3;p=(g.W1-1.4)/b
    for j in range(b+1):rib(g,'red',-p*b/2+j*p,[(-.2,1.0,.8,1),(g.H,1.2,.75,1)])
    for j in range(b):g.louvre(-p*b/2+(j+.5)*p,1.4,p*.6,2.9,4,.6)
k.body('stone',0,0,up([(25.6,33.4,27.4,3),(26.3,35.4,29.4,3.4),(27.3,35.4,29.4,3.4)]))
V=[(-12.4,27.1),(-12,28.4),(-8.6,30.4),(-4,31.3),(0,31.5),(4,31.3),(8.6,30.4),(12,28.4),(12.4,27.1)]                 # low vaulted roof
k.loft('graphite',[[(x,3.5+y,z) for y,z in V] for x in(-15.4,15.4)])
for j in range(6):x=-15.2+30.4*j/5;k.loft('stone',[[(x+e,3.5+y*1.03,27+(z-27)*1.12) for y,z in V] for e in(-.55,.55)])
for q in(-1,1):a,b=(19.9,5,4,.6),(22.6,4.4,3.4,.5);k.body('grey',q*13,-15.5,[a,b]);[g.louvre(0,.5,g.W*.7,1.6,3,.35) for g in k.faces(q*13,-15.5,a,b).values()]
me=k.mesh()
for i,(x,y) in enumerate(BAR):place(me,f'Atreides barracks {i+1}',c,x,y,.5)

# ---------------------------------------------------------------- 5. paving
c=coll('10 | Paving')
def rr(x0,y0,x1,y1,r,n=8):
    P=[]
    for cx,cy,a in((x1-r,y0+r,-90),(x1-r,y1-r,0),(x0+r,y1-r,90),(x0+r,y0+r,180)):P+=[(cx+r*cos(radians(a+90*j/n)),cy+r*sin(radians(a+90*j/n))) for j in range(n+1)]
    return P
def band(k,m,o,i,z0,z1):n=len(o);k.loft(m,[[(*o[j],z0),(*o[j],z1),(*i[j],z1),(*i[j],z0)] for j in range(n)],False,True)
k=Kit('Convoy yard');X,Y=139.5,182                                                                             # the lane the ground convoys already follow
R=lambda e,r:rr(-X-e,-Y-e,X+e,Y+e,r)
band(k,'track',R(0,40),R(-25,15),-.15,.08);band(k,'pale',R(1.2,41.2),R(-.2,39.8),-.15,.16);band(k,'pale',R(-24.8,15.2),R(-26.2,13.8),-.15,.16)
for y in range(-120,121,30):                                                                                  # loading bays inside the lane, open to it on both sides
    for q in(-1,1):k.box('pale',q*70,y,-.1,62,1.4,.17,.02)
k.box('pale',-39,0,-.1,.9,240.9,.17,.02);k.box('pale',39,0,-.1,.9,240.9,.17,.02)
k.box('walk',0,0,-.1,24,250,.28,.05)                                                                           # walkway for the loaders
for q in(-1,1):k.box('stone',q*18,0,-.1,2.4,250,.16,.03);k.box('grey',q*18,0,0,1.1,248,.1,.02)                       # covered drains
me=k.mesh();place(me,'Convoy yard west',c,4397.5,-4365,.3);place(me,'Convoy yard east',c,5972.5,-4365,.3)
k=Kit('Port edge kerb');x0,y0,x1,y1=3840,-5730,6430,-3210
def kerb(a,b):
    a,b=Vector((*a,0)),Vector((*b,0));n=max(1,round((b-a).length/90))
    for j in range(n):p,q=a.lerp(b,j/n),a.lerp(b,(j+1)/n);d=(q-p).normalized()*.25;k.bar('stone',p+d+Vector((0,0,.35)),q-d+Vector((0,0,.35)),3,1)
kerb((x0+1.6,y0+3.4),(x0+1.6,-3965));kerb((x0+1.6,-3855),(x0+1.6,y1-3.4));kerb((x1-1.6,y0+3.4),(x1-1.6,-3965));kerb((x1-1.6,-3855),(x1-1.6,y1-3.4));kerb((x0,y0+1.6),(x1,y0+1.6));kerb((x0,y1-1.6),(x1,y1-1.6))
place(k.mesh(),'Port edge kerb',c)

# ---------------------------------------------------------------- save
tri=0
for o in top.all_objects:o.data.calc_loop_triangles();tri+=len(o.data.loop_triangles)
use={o.data for o in top.all_objects};print('NEW objects',len(top.all_objects),'triangles shown',tri,'stored',sum(len(m.loop_triangles) for m in use),'t',round(time.time()-T,1))
for m in use:
    if m.name in('Customs depot','Atreides barracks','Convoy yard'):print('   ',m.name,len(m.loop_triangles))
bpy.context.preferences.filepaths.file_preview_type='NONE'
bpy.ops.wm.save_as_mainfile(filepath=str(OUT),compress=True,copy=True);print('SAVED',OUT.name,OUT.stat().st_size)
