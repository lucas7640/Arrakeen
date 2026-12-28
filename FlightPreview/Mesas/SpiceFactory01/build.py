# Spice factory v01, clay stage. Replaces plain parts of the site with modelled ones, in a separate file.
# blender -b Factory_site_base.blend --python build.py -- OUT.blend
import sys,json,time
from pathlib import Path
P=Path(__file__).resolve().parent;exec((P/'kit.py').read_text('utf8'))
import bmesh
OUT=(P/sys.argv[sys.argv.index('--')+1]).resolve();assert not OUT.exists();T=time.time()
s=bpy.context.scene;site=D.collections['Existing factory | from 1.6.16b']
top=D.collections.new('Spice factory v01 | new parts');s.collection.children.link(top)
def coll(n):c=D.collections.new(n);top.children.link(c);return c

# ---------------------------------------------------------------- 1. take out the plain parts that get replaced
def loose(me):
    n=len(me.vertices);g=np.arange(n);e=np.empty(len(me.edges)*2,'i');me.edges.foreach_get('vertices',e);e=e.reshape(-1,2)
    while True:
        m=np.minimum(g[e[:,0]],g[e[:,1]]);h=g.copy();np.minimum.at(h,e[:,0],m);np.minimum.at(h,e[:,1],m);h=h[h]
        if(h==g).all():return g
        g=h
SN=[(5530+q*493,-14350+(k-1.5)*84) for q in(-1,1) for k in range(4)];SS=[(x,-14733) for x in(4640,4703,4766,4829,4892)]
HALL=[(x,-14050) for x in(4617,4880,5370,5850)];FAN=(5064,-14026);TW=(4552,-14354)
MAST=[(4504,-14185),(4596,-14226),(4596,-14590),(4504,-14590),(4716,-14096),(4972,-14146),(5226,-14100),(5500,-14060)]
LANE=[4613,4747,4782,4916];found=dict(edge=[],kerb=[],N=set(),S=set(),hall=set())
def kill(n,a,b):
    c=(a+b)/2;d=b-a;x,y=c[0],c[1]
    if 'Transfer |' in n or 'Gallery |' in n or 'Foundry |' in n or 'West •' in n:return False
    for i,(u,v) in enumerate(SN):
        if max(abs(a[0]-u),abs(b[0]-u),abs(a[1]-v),abs(b[1]-v))<37 and b[2]<119.5:
            if d[2]>60 and d[0]>60:found['N'].add(i)
            return True
    for i,(u,v) in enumerate(SS):
        if max(abs(a[0]-u),abs(b[0]-u),abs(a[1]-v),abs(b[1]-v))<28.6 and b[2]<99.5:
            if d[2]>50 and d[0]>50:found['S'].add(i)
            return True
    if 'enclosed transfer' not in n:return False
    for i,(u,v) in enumerate(HALL):
        if abs(x-u)<70 and abs(y-v)<34 and a[2]>32.2 and b[2]<52 and d[2]>.5:
            if d[0]>130:found['hall'].add(i)
            return True
    if abs(x-FAN[0])<91 and abs(y-FAN[1])<68 and a[2]>31 and b[2]<66:return True
    if abs(x-TW[0])<50 and abs(y-TW[1])<72 and a[2]>31.5 and d[2]>1:return True
    if abs(x-4440)<27 and y<-14235 and y>-15010 and d[2]<36 and 14<d[1]<20:
        if d[2]>30:found['edge'].append(round(float(y),1))
        return True
    if abs(x-4420)<5 and y<-14235 and y>-15010 and d[2]<2 and d[0]<8 and a[2]>35:return True
    if min(abs(x-l) for l in LANE)<1 and -14570<y<-14270 and 32.9<a[2]<47 and 10<d[0]<13 and 10<d[1]<13:
        if d[2]>10:found['kerb'].append((float(x),float(y)))
        return True
    if min(abs(x-l) for l in LANE)<1 and -14570<y<-14270 and 45.5<a[2]<47.5 and d[2]<1.6:return True
    return False
rep={}
for o in list(site.objects):
    me=o.data;a=np.empty(len(me.vertices)*3,'f');me.vertices.foreach_get('co',a);M=np.array(o.matrix_world);w=(a.reshape(-1,3)@M[:3,:3].T+M[:3,3])*U-O
    if o.name.startswith('Transfer |') and not any(k in o.name for k in('Corbel','Headwall')):continue
    g=loose(me);idx=np.unique(g,return_inverse=True)[1];n=idx.max()+1
    lo=np.full((n,3),1e9);hi=-lo;np.minimum.at(lo,idx,w);np.maximum.at(hi,idx,w)
    k=np.array([kill(o.name,lo[i],hi[i]) for i in range(n)])
    if k.any():
        rep[o.name]=[[round(float(v),2) for v in(*lo[i],*hi[i])] for i in np.where(k)[0]]
        b=bmesh.new();b.from_mesh(me);b.verts.ensure_lookup_table();bmesh.ops.delete(b,geom=[b.verts[int(i)] for i in np.where(k[idx])[0]],context='VERTS');b.to_mesh(me);b.free()
houses=[]
for o in list(site.objects):
    if o.name.startswith('Transfer |') and not any(k in o.name for k in('Corbel','Headwall')):
        a=np.array([v.co[:] for v in o.data.vertices]);M=np.array(o.matrix_world);w=(a@M[:3,:3].T+M[:3,3])*U-O;lo=w.min(0);hi=w.max(0)
        houses.append((o.name[11:],(lo[0]+hi[0])/2,(lo[1]+hi[1])/2,hi[2]-21.8,lo[2],hi[0]-lo[0]-3))
        rep[o.name]='whole object';D.objects.remove(o,do_unlink=True)
spans=[tuple(o.name[10:].split(' to ')) for o in site.objects if o.name.startswith('Gallery |')]
(P/'removed_v01.json').write_text(json.dumps(rep,indent=0,ensure_ascii=False),'utf8')
print('REMOVED islands',sum(len(v) if isinstance(v,list) else 1 for v in rep.values()),{k:len(v) for k,v in found.items()},'houses',len(houses))

# ---------------------------------------------------------------- 2. silos
def silo(name,R,H,cap,n=16,stair=1.15):
    """R outer radius, H height of the shoulder above the apron, cap radius left free for the existing crown."""
    k=Kit(name);r=R*.875;u=H*.15
    k.lathe('shale',0,0,[(R,-.4),(R,1.6),(R*.955,2.6),(R*.955,3.2)],48)                               # footing
    k.lathe('dark',0,0,[(r*.86,2.5),(r*.86,u+1)],32)                                                  # shaded undercroft
    k.lathe('pale',0,0,[(r*.86,u),(r*.99,u+1.2),(r,u+3),(r,H*.42),(r*.982,H*.43),(r*.982,H*.455),(r,H*.465),(r,H*.80),(r*.982,H*.81),(r*.982,H*.835),(r,H*.845),(r,H*.9),(r*.97,H*.915)],48)
    for j in range(n):                                                                                # legs that grow into wall ribs
        a=tau*j/n;c,q=cos(a),sin(a);w=R*.085
        def st(z,ri,ro,ww):return [(c*x-q*y,q*x+c*y,z) for x,y in((ri,-ww),(ro,-ww*.72),(ro,ww*.72),(ri,ww))]
        k.loft('shale' if j%2 else 'clay',[st(2.4,r*.8,R*.95,w),st(u*.7,r*.8,R*.93,w*.85),st(u+3,r*.95,r*1.055,w*.62),st(H*.88,r*.95,r*1.035,w*.5),st(H*.905,r*.94,r*1.0,w*.4)])
        if j%2==0:k.loft('iron',[st(u*.98,r*.8,r*.98,w*2.1),st(u+.9,r*.8,r*1.01,w*2.1)])
    k.lathe('copper',0,0,[(r*.96,H*.9),(r*1.05,H*.905),(r*1.05,H*.93),(r*.9,H*.955),(r*.72,H*.985),(cap*1.04,H),(cap*1.04,H+.8)],48)   # shoulder and dome
    for j in range(n):
        a=tau*(j+.5)/n;c,q=cos(a),sin(a);L=[(r*1.0,H*.932),(r*.9,H*.957),(r*.72,H*.987),(cap*1.02,H+.25)]
        for (x0,z0),(x1,z1) in zip(L,L[1:]):k.bar('bronze',(c*x0,q*x0,z0),(c*x1,q*x1,z1),.8,1.1)
    for z in(H*.44,H*.82):                                                                             # walkways in the two waists
        k.hoop('iron',0,0,r*1.045,z,r*.13,.5,48)
        for h in(.75,1.35):k.hoop('iron',0,0,r*1.1,z+h,.14,.14,48)
        for j in range(24):a=tau*j/24;k.bar('iron',(r*1.1*cos(a),r*1.1*sin(a),z+.3),(r*1.1*cos(a),r*1.1*sin(a),z+1.45),.16)
        for j in range(n):a=tau*(j+.5)/n;k.bar('bronze',(r*.99*cos(a),r*.99*sin(a),z-2.2),(r*1.09*cos(a),r*1.09*sin(a),z+.1),.5,.5)
    m=44;z0,z1=H*.455,H*.822                                                                           # winding stair between the walkways
    def hel(ro,w,t,up):
        k.loft('iron' if up else 'grey',[[(x*cos(a),x*sin(a),z0+(z1-z0)*j/m+e) for x,e in((ro,up),(ro+w,up),(ro+w,up+t),(ro,up+t))] for j in range(m+1) for a in[.4+tau*.62*j/m]])
    hel(r*1.04,r*.075,.3,0);hel(r*1.11,.14,.14,1.25);hel(r*1.108,.18,.8,-.25)
    for j in range(0,m+1,2):
        a=.4+tau*.62*j/m;z=z0+(z1-z0)*j/m;k.bar('iron',(r*1.112*cos(a),r*1.112*sin(a),z),(r*1.112*cos(a),r*1.112*sin(a),z+1.3),.13)
    for j in range(3):                                                                                 # discharge spouts, level gauge
        a=tau*(j+.25)/n*4;k.lathe('grey',r*.62*cos(a),r*.62*sin(a),[(r*.2,u+1.5),(r*.07,u*.45),(r*.07,2.4)],16)
    a=tau*4.5/n;f=Fr(k,(r*cos(a)*.997,r*sin(a)*.997,u+4),(-sin(a),cos(a),0),(0,0,1));f.windows(0,3,r*.13,H*.2,1,.6);f.windows(0,H*.33,r*.13,H*.24,1,.6)
    return k.mesh()
c=coll('01 | Silos');a=silo('Silo, large',35.6,85,13.0);b=silo('Silo, small',27.4,66,13.0)
for i,(x,y) in enumerate(SN):
    if i in found['N']:place(a,f'Silo large {i+1}',c,x,y,32,pi if x>5530 else 0)
for i,(x,y) in enumerate(SS):
    if i in found['S']:place(b,f'Silo small {i+1}',c,x,y,32,pi*.5)

# ---------------------------------------------------------------- 3. transfer houses
c=coll('02 | Transfer houses');pos={h[0]:h for h in houses}
def house(name,x,y,z,base,w):
    k=Kit('House | '+name);ports=set()
    for p in spans:
        if name in p:
            q=pos[p[1] if p[0]==name else p[0]];dx,dy=q[1]-x,q[2]-y;ports.add(('E' if dx>0 else 'W') if abs(dx)>abs(dy) else('N' if dy>0 else 'S'))
    g=z-base-18;B=base-z;t=w*.72
    if g>1:                                                                                            # pier: battered core, corner fins, haunches
        A=(B-.3,t,t,4);C=(-18,t*.86,t*.86,3.4);k.body('clay',0,0,[A,C]);F=k.faces(0,0,A,C);tall=g>30
        for f in F.values():
            hw=f.half(0)
            for q in(-1,1):k.loft('shale',[[f.p(q*hw*.86+i*w*.075*e,v,n) for i,n in((-1,-1),(1,-1),(.7,d),(-.7,d))] for v,d,e in((0,3.6,1.15),(f.H*.55,2,.9),(f.H*.86,2.2,.85),(f.H,5.2,1))])
            if tall:
                f.louvre(0,f.H*.62,hw*.95,f.H*.24,max(6,int(g/9)),1.2)
                f.block('dark',0,6,hw*.8,f.H*.5,.2,.05);f.frame('shale',0,6,hw*.8,f.H*.5,1.5,1.7)
                for j in range(3):f.block('bronze',0,6+f.H*.5*(j+.6)/3.2,hw*.8,1.1,1.1,.25)
        if tall:F['W'].ladder(F['W'].half(0)*.6,0,F['W'].H*.98,1.5,1.6);F['N'].shutter(0,0,5.5,6.5,1,2.2,5)
        k.pipe('copper',[(t*.32,-t*.5-1.4,B+.5),(t*.32,-t*.5-1.4,-16.4)],.95,10)
    k.body('iron',0,0,[(-18.2,w*.70,w*.70,4),(-13.6,w-1,w-1,4.4),(-12.8,w-1,w-1,4.4)])                  # flared collar
    A=(-13,w,w,4.2);C=(9.6,w-1.0,w-1.0,4.2);k.body('pale',0,0,[A,(-1.5,w,w,4.2),C]);F=k.faces(0,0,A,C)
    for n,f in F.items():
        if n in ports:
            for q in(-1,1):f.block('bronze',q*(w*.5-6.0),1,2.2,21,1.3,.4)
            continue
        W=f.W-3;f.louvre(-W*.24,3,W*.42,12.5,7,1.2);f.windows(W*.27,9.5,W*.34,4,4);f.block('shale',W*.27,2.2,W*.38,4.6,.8,.3)
        f.block('bronze',0,18.2,W+1.4,1.0,.8,.25)
        o=[f.p(q*W/2,.1,1.9) for q in(-1,1)];k.bar('iron',f.p(-W/2-.6,.1,1.0),f.p(W/2+.6,.1,1.0),.35,2.6,tuple(f.n));k.rail([f.p(-W/2-.4,.2,2.15),f.p(W/2+.4,.2,2.15)],1.3)
    k.body('shale',0,0,[(9.4,w+.6,w+.6,4.4),(11,w+2.8,w+2.8,5),(14.6,w+2.8,w+2.8,5),(15.4,w+2,w+2,4.8)])   # cornice
    k.body('bronze',0,0,[(15.2,w-1.5,w-1.5,4),(16.6,w-2.5,w-2.5,4)])
    k.rail([(p[0],p[1],15.3) for p in ring(w+.9,w+.9,4.6)],1.2,6,True)
    q=-1 if 'W' in ports else 1                                                                         # roof plant
    A=(16.4,w*.5,w*.42,1.5);C=(20.4,w*.46,w*.38,1.4);k.body('grey',q*w*.1,-w*.12,[A,C]);R=k.faces(q*w*.1,-w*.12,A,C)
    for n in'NWES':R[n].louvre(0,.8,R[n].W*.82,2.3,3,.5)
    for i in(-1,1):k.lathe('iron',q*w*.1+i*w*.115,-w*.12,[(w*.085,20.2),(w*.085,21.3),(w*.095,21.8),(w*.075,21.8),(w*.075,20.9),(.5,20.9),(.5,21.5)],20)
    k.pipe('copper',[(-q*w*.3,w*.28,16),(-q*w*.3,w*.28,19),(q*w*.1,w*.28,19),(q*w*.1,w*.05,19)],.8,10)
    for i in(-1,1):
        for j in(-1,1):k.box('bronze',i*(w/2-5.2),j*(w/2-5.2),16.2,2.6,2.6,1.6,.4);k.box('fire',i*(w/2-5.2),j*(w/2-5.2),17.7,1.2,1.2,.9,.2)
    place(k.mesh(),'House | '+name,c,x,y,z)
for h in houses:house(*[h[0]]+[float(v) for v in h[1:]])

# ---------------------------------------------------------------- 4. control tower
c=coll('03 | Control tower');k=Kit('Control tower')
# The freight road runs past the west side, so the podium is open there: a covered loading bay behind the west piers.
A2=(0,92,136,6);MID=(10.5,89,132.8,5.8);B1=(29,81,124,6)
k.body('clay',0,0,[MID,B1]);k.body('shale',0,0,[(9.4,91.5,135.4,6),(11.4,91,134.8,6)])                    # upper storey and ring beam
LO=[(-.3,69,136,4,11.5,0),(10.6,66.5,132.8,3.8,11.25,0)];k.body('clay',0,0,LO);k.body('shale',0,0,[(-.3,71,138,4.4,11.5,0),(1.6,71,138,4.4,11.5,0),(2.4,69.4,136.4,4,11.5,0)])
F=k.faces(0,0,A2,B1);SL=F['N'].H/29
def pier(f,u,d0,back=.6):k.loft('pale',[[f.p(u*(1-.055*v/26)+i*e,v,q) for i,q in((-1,-back),(1,-back),(.75,d),(-.75,d))] for v,d,e in((-2.2,d0+.5,3.2),(9,d0*.73,2.6),(22,2.4,2.3),(f.H,4.2,2.7))])
for n in'NS':
    f=F[n];g=1 if n=='S' else -1                                                                          # g*x gives the position along the wall
    X=[39,10,-19.5,-39]
    for x in X:pier(f,g*x,4.2,5.5 if x==-39 else .6)
    f.shutter(g*24.5,1.2,12,13,1.5,2.4)
    if n=='N':f.block('dark',g*-4.7,1.2,8,9.5,.4,.05);f.frame('bronze',g*-4.7,1.2,8,9.5,1.4,2.4);[f.block('bronze',g*-4.7+q*2,1.3,3.6,9.1,.9,.3) for q in(-1,1)]
    else:f.louvre(g*-4.7,3,13,8,6,1.3)
    for a,b in zip(X,X[1:]):f.windows(g*(a+b)/2*.97,18.5,(a-b)*.5,3.6,5,.9)
for n in'EW':
    f=F[n];P=f.W/5
    for j in range(6):pier(f,-f.W/2+j*P+(.0 if 0<j<5 else (2.5 if j==0 else -2.5)),3.0 if n=='W' else 4.2,5.2 if n=='W' else .6)
    for j in range(5):
        u=-f.W/2+(j+.5)*P;f.windows(u*.97,18.5,P*.56,3.6,5,.9)
        if n=='E':
            if j in(1,3):f.shutter(u,1.2,12,13,1.5,2.4)
            else:f.louvre(u,3,P*.52,9,6,1.3)
f=k.faces(0,0,*LO)['W']                                                                                  # loading docks inside the roadway
for u in(-42,-14,14,42):f.shutter(u,1.2,11,6,1,1.2,5)
for u in(-28,0,28):f.block('lamp',u,7.4,6,.6,.6,.1)
k.body('bronze',0,0,[(28.6,86,129,9),(31.2,88,131,9.6),(33.2,88,131,9.6),(33.9,86.6,129.6,9.2)])        # terrace parapet
k.rail([(p[0],p[1],33.8) for p in ring(85.4,128.4,8.8)],1.3,6,True)
ST=[(33.5,60,82,9,2,-8),(41,53,73,9,2,-9),(56,45,63,8.5,3,-11),(74,40,56,8,4,-13),(88,40,56,8,5,-14),(94,46,62,9,5,-14)]
k.body('stone',0,0,ST)                                                                                   # curved waist
for a,b in zip(ST[:4],ST[1:5]):
    F=k.faces(0,0,a,b)
    for n,f in F.items():
        for q in(-1,1):
            u0,u1=q*f.W*.44,q*f.W1*.44;d0={33.5:6.5,41:4.6,56:3.2,74:2.6}[a[0]];d1={41:4.6,56:3.2,74:2.6,88:3.4}[b[0]]
            k.loft('clay',[[f.p(u+i*e,v,z) for i,z in((-1,-.8),(1,-.8),(.7,d),(-.7,d))] for u,v,d,e in((u0,(-5 if a[0]<40 else -.2),d0+(1.5 if a[0]<40 else 0),2.6*(1.25 if a[0]<40 else 1)),(u1,f.H+.2,d1,2.6))])
    if a[0]>=41:
        for n in'NW':F[n].louvre(0,3,F[n].W1*.36,F[n].H-6,int(F[n].H/2),1.4)
        for n in'SE':F[n].windows(0,3,4,F[n].H-6,1,1)
F=k.faces(0,0,ST[4],ST[5])
for f in F.values():
    for j in range(-2,3):k.loft('shale',[[f.p(j*f.W*.2+i*1.1,v,z) for i,z in((-1,-1),(1,-1),(1,d),(-1,d))] for v,d in((-3,.7),(f.H*.6,2.2),(f.H+.6,5.4))])
HX,HY=5,-14
k.body('pale',HX,HY,[(93.6,52,70,10),(94.8,58,76,11),(97,58,76,11)]);k.rail([(HX+p[0],HY+p[1],96.9) for p in ring(56.4,74.4,10.6)],1.3,5,True)   # gallery deck
a,b=(96.8,46,62,8),(109,52,70,10);k.body('glass',HX,HY,[a,b])                                            # outward leaning glass
for f in k.faces(HX,HY,a,b).values():
    f.block('shale',0,-.2,f.W*1.01,2.6,.9,.3);f.block('bronze',0,7.4,f.half(7.4)*2,.55,.7,.15)
    n=int(f.W/4.4)
    for j in range(n+1):k.bar('bronze',f.p(-f.W/2+f.W*j/n,0,.45),f.p(-f.W1/2+f.W1*j/n,f.H,.45),.6,1.3,tuple(f.n))
R0=ring(46,62,8,HX,HY,96.8);R1=ring(52,70,10,HX,HY,109)
for i in(1,3,5,7):
    j=(i+1)%8;m0=(Vector(R0[i])+Vector(R0[j]))/2;m1=(Vector(R1[i])+Vector(R1[j]))/2;k.bar('bronze',m0,m1,1.0,1.4)
k.body('stone',HX,HY,[(108.6,54,72,10.5),(110,62,80,12),(112.6,62,80,12),(114.8,56,74,11)])              # brow
k.body('shale',HX,HY,[(114.4,42,56,8),(117.4,38,52,7.5)])
a,b=(117,24,30,4),(121.5,21,27,4);k.body('pale',HX+3,HY-6,[a,b])
for f in k.faces(HX+3,HY-6,a,b).values():f.louvre(0,1,f.W*.7,2.8,4,.5)
k.lathe('iron',HX-8,HY+15,[(3.2,117),(2.2,118.5),(1.2,119),(1.2,122)],16)                               # scanner
k.loft('bronze',[[(HX-8+x*7,HY+15+y,z) for y,z in((-.5,121.6),(.5,121.6),(1.2+abs(x)*1.4,125),(.4+abs(x)*1.4,125.2))] for x in(-1,-.6,0,.6,1)])
for x,y,h in((HX+3,HY-6,138),(HX+8,HY-1,133),(HX-2,HY-12,130)):
    k.lathe('iron',x,y,[(1.3,121.2),(.9,123),(.45,h-3),(.45,h-1)],10);k.lathe('fire',x,y,[(.8,h-1.2),(.8,h)],10)
    for z in(126,):k.bar('iron',(x-2,y,z),(x+2,y,z),.25)
# lift shaft on the west side, from the terrace to the gallery
a,b=(33.6,11,15,2.5),(93.9,9.5,13,2.3);LX,LY=-23.5,-14;k.body('grey',LX,LY,[(33.5,14,18,3),(36,14,18,3),(38,11,15,2.5),(97.4,9.5,13,2.3),(98.6,8,11.5,2)]);f=k.faces(LX,LY,a,b)['W'];f.windows(0,8,2.6,f.H-14,14,.8)
for j in range(5):
    z=44+j*11;k.box('shale',LX+5,LY,z,17,11.5,2.4,.5)
    for q in(-1,1):f.block('bronze',q*4.4,z-33,1,2.6,.7,.2)
# terrace plant, stair and hatches
for x,y in((-18,48),(14,48)):
    k.body('grey',x,y,[(33.6,20,14,2),(39,18.5,12.5,2)])
    for q in(-1,1):k.lathe('iron',x+q*4.6,y,[(3.7,38.8),(3.7,40.2),(4.2,40.9),(3.4,40.9),(3.4,39.6),(.6,39.6),(.6,40.6)],20)
    for f in k.faces(x,y,(33.6,20,14,2),(39,18.5,12.5,2)).values():f.louvre(0,1,f.W*.8,3,4,.5)
k.pipe('copper',[(-18,40.8,36.5),(-18,36.5,36.5),(-2,36.5,36.5),(-2,22,36.5)],1.1);k.pipe('copper',[(14,40.8,36.5),(14,38.5,36.5),(6,38.5,36.5),(6,22,36.5)],1.1)
for y in(-48,-40):k.pipe('grey',[(-34,y,33.2),(-34,y,37),(-22,y,37),(-22,y,33.2)],.9)
place(k.mesh(),'Control tower',c,*TW,32)

# ---------------------------------------------------------------- 5. service halls and the cooling deck
c=coll('04 | Service halls');k=Kit('Service hall')
A=(-.2,133,59,5);B1=(12.6,129,55,4.6);k.body('shale',0,0,[(-.3,135.5,61.5,5.4),(1.4,135.5,61.5,5.4),(2,133.6,59.6,5)]);k.body('clay',0,0,[A,B1]);F=k.faces(0,0,A,B1)
for n in'NS':
    f=F[n];p=f.W/7
    for j in range(8):k.loft('pale',[[f.p((-f.W/2+j*p)*.985+i*e,v,z) for i,z in((-1,-.6),(1,-.6),(.75,d),(-.75,d))] for v,d,e in((-1.2,2.8,1.95),(8,1.7,1.5),(12.6,2.6,1.7))])
    for j in range(7):
        u=-f.W/2+(j+.5)*p
        if n=='N' and j!=3:f.shutter(u,.3,10,7.6,1,1.5,6)
        else:f.louvre(u,3.2,11,6,5,1)
for n in'WE':
    f=F[n]
    for q in(-1,1):f.louvre(q*14,3,12,6.4,6,1.1)
    f.shutter(0,.3,7,8,1,1.6,6)
k.body('bronze',0,0,[(12.3,132.5,58.5,5),(13.6,134,60,5.4),(15.4,134,60,5.4),(15.9,133,59,5)]);k.rail([(p[0],p[1],15.8) for p in ring(132,58,4.8)],1.2,8,True)
for j in range(6):                                                                                       # curved light scoops on the roof, open to the north
    x=-52+j*20.8;pr=[(22,15.5),(22,21.4),(19.5,23.6),(13,23.4),(4,21.4),(-8,18.6),(-19,15.5)]
    k.loft('pale',[[(x+q*8.2,y,z) for y,z in pr] for q in(-1,1)])
    for q in(-1,1):k.loft('shale',[[(x+q*(8.2+e),y+(1 if y>20 else 0),z+.5) for y,z in pr[1:]]+[(x+q*(8.2+e),-19.5,15.4),(x+q*(8.2+e),21.8,15.4)] for e in(-.4,.9)])
    f=Fr(k,(x,22,15.7),(-1,0,0),(0,0,1));f.windows(0,1,13.6,4,6,.6)
for q in(-1,1):
    k.lathe('iron',q*62,-20,[(3.2,15.5),(3.2,18.2),(3.9,19.4),(3.9,20.4),(2.8,20.4),(2.8,18)],20)
k.pipe('copper',[(-64,-24.5,16),(-64,-24.5,18.5),(64,-24.5,18.5),(64,-24.5,16)],.8,10,None,'iron',16)
for j in range(7):k.box('iron',-54+j*18,-24.5,15.6,1.2,2.4,2.3,.2)
for x,y,z,a in((77.5,-14,0,0),(77.5,-1,0,.05),(77.3,-7.5,5.6,0),(77.5,14,0,-.04)):                          # stacked freight cases on the pad
    k.body('copper' if y>-5 else 'grey',x,y,[(z-.1,8.4,12,.6),(z+.5,8.4,12,.6),(z+.7,8,11.6,.5),(z+5.0,8,11.6,.5),(z+5.2,8.4,12,.6),(z+5.7,8.4,12,.6)])
    for f in k.faces(x,y,(z+.7,8,11.6,.5),(z+5.0,8,11.6,.5)).values():
        for j in range(5):f.block('iron',-f.W*.4+f.W*.2*j,.1,.7,4.1,.32,.1)
me=k.mesh()
for i,(x,y) in enumerate(HALL):
    if i in found['hall']:place(me,f'Service hall {i+1}',c,x,y,32.37)
k=Kit('Cooling deck');A=(-.2,178,130,6);B1=(18,172,124,6);k.body('shale',0,0,[(-.3,180,132,6.4),(1.8,180,132,6.4),(2.6,178,130,6)]);k.body('clay',0,0,[A,B1]);F=k.faces(0,0,A,B1)
for n,f in F.items():
    b=9 if n in'NS' else 7;p=f.W/b
    for j in range(b+1):k.loft('pale',[[f.p((-f.W/2+j*p)*.98+i*e,v,z) for i,z in((-1,-.6),(1,-.6),(.7,d),(-.7,d))] for v,d,e in((-1.2,2.2,2.15),(11,1.6,1.7),(f.H,2.6,1.9))])
    for j in range(b):
        u=(-f.W/2+(j+.5)*p)*.985
        if n in'SW' and j==b//2:f.shutter(u,0,10,9.5,1.2,1.6)
        else:f.louvre(u,3,p*.6,10.5,7,1.2)
k.body('bronze',0,0,[(17.6,175,127,6),(19.2,177,129,6.4),(20.8,177,129,6.4),(21.4,175.6,127.6,6)]);k.rail([(p[0],p[1],21.3) for p in ring(174,126,6)],1.3,8,True)
for q in(-1,0,1):
    x=q*52;y=4;k.lathe('shale',x,y,[(25,21),(25,22.6),(23.4,23.4)],40)
    k.lathe('pale',x,y,[(23,23),(20.6,26.5),(20.2,29.5),(22.2,32),(22.2,32.6),(20.8,32.6),(18.6,29.5),(18.6,23.6),(21,23)],40,True)       # flared cowl
    k.lathe('dark',x,y,[(18.9,23.2),(18.9,24)],32);k.lathe('iron',x,y,[(3.6,23.8),(3.6,28),(2.6,29.6),(1,30.2)],20)
    for j in range(8):                                                                                   # twisted fan blades
        a=tau*j/8+.2*q
        def pt(r,t,z):return (x+r*cos(a)-t*sin(a),y+r*sin(a)+t*cos(a),z)
        k.loft('grey',[[pt(r,-w,27+h),pt(r,w,27-h),pt(r,w,27.35-h),pt(r,-w,27.35+h)] for r,w,h in((3,1.6,1.3),(9,3.2,.9),(17.8,2.4,.4))])
    for j in range(4):a=tau*j/8;k.bar('iron',(x-21.2*cos(a),y-21.2*sin(a),32.3),(x+21.2*cos(a),y+21.2*sin(a),32.3),.6,.7)
    for r in(6,12,17):k.hoop('iron',x,y,r,32.15,.35,.35,32)
    for j in range(12):a=tau*j/12;k.bar('shale',(x+24.4*cos(a),y+24.4*sin(a),22),(x+20.7*cos(a),y+20.7*sin(a),29),1.1,1.5)
    k.pipe('copper',[(x-4,y-24.6,22.6),(x-4,-34,22.6+.0),(x-4,-34,24.5),(x-4,-42,24.5)],1.2)
k.pipe('grey',[(-78,-42,24.5),(78,-42,24.5)],2.2,14,None,'iron',14)
for j in range(9):k.box('iron',-72+j*18,-42,21,2,5.4,2.2,.3)
for x in(-60,-36,-12,12,36,60):                                                                          # screened intakes with walkable covers
    k.body('shale',x,46,[(20.8,19,17,2),(22.2,19,17,2),(22.8,17.6,15.6,1.6)])
    for j in range(7):k.box('iron',x,40.4+j*1.9,22.6,14,.8,.9,.15)
    k.box('bronze',x,55.6,20.9,5,1.6,1.1,.2)
for x in(-78,78):k.body('grey',x,4,[(20.8,9,34,1.5),(23.4,8,33,1.4)]);[k.box('iron',x,-9+j*4.4,23.2,6.4,1.4,.7,.15) for j in range(7)]
for x in(-66,66):
    a,b=(21,20,12,2),(26.5,18.6,10.6,2);k.body('grey',x,-54,[a,b])
    for f in k.faces(x,-54,a,b).values():f.louvre(0,1,f.W*.78,3.2,4,.5)
place(k.mesh(),'Cooling deck',c,*FAN,32)

# ---------------------------------------------------------------- 6. unloading lanes, edge of the apron, retaining wall
c=coll('05 | Lanes and edge');k=Kit('Lane pylon')
k.body('shale',0,0,[(-.1,11.6,11.6,2.4),(1.2,11.6,11.6,2.4),(2,8.4,9.6,2)]);A=(1.8,7.6,8.8,2);B1=(9.6,5,6.6,1.5);k.body('clay',0,0,[A,(5,5.6,7.2,1.6),B1])
k.body('bronze',0,0,[(9.4,6.4,8,1.8),(10.4,8,9.6,2),(12.2,8,9.6,2),(13,6.6,8.2,1.6)])
for f in k.faces(0,0,(10.4,8,9.6,2),(12.2,8,9.6,2)).values():f.block('lamp',0,.4,f.W*.8,.9,.12,.05,-.3)
for n,f in k.faces(0,0,(5,5.6,7.2,1.6),B1).items():
    f.block('iron',0,.4,f.W*.6,3.4,.4,.15)
me=k.mesh();kp=sorted(set((round(x),round(y,1)) for x,y in found['kerb']))
for i,(x,y) in enumerate(kp):place(me,f'Lane pylon {i+1:02d}',c,x,y,33.2)
k=Kit('Lane kerb')
for x in sorted({p[0] for p in kp}):
    Y=sorted(p[1] for p in kp if p[0]==x)
    for a,b in zip(Y,Y[1:]):
        if b-a>70:continue
        a,b=a+5.6,b-5.6;pr=((-2.2,33.1),(2.2,33.1),(2.0,34.6),(1.1,35.6),(-1.1,35.6),(-2.0,34.6));k.loft('stone',[[(x+u,y,z) for u,z in pr] for y in(a,b)])
        for j in range(4):
            y=a+(b-a)*(j+.5)/4
            for q in(-1,1):k.box('lamp',x+q*1.95,y,33.7,.5,3,.6,.1)
        for j in range(3):y=a+(b-a)*(j+.5)/3;k.box('iron',x,y,35.4,1.8,1.2,2.7,.2)
me=k.mesh();o=place(me,'Lane kerbs',c)
k=Kit('Edge fin')
Q=[(-1,45,15,3),(8,40,12.5,3),(20,38,11,3),(28,43,12.5,3.2),(32.6,48,16,3.6)];k.body('shale',0,0,Q);k.body('stone',0,0,[(32.4,46,15,3.4),(33.4,49,17.4,4),(35.4,49,17.4,4),(36.2,47.4,15.8,3.6)])
for a,b in zip(Q[1:3],Q[2:4]):
    F=k.faces(0,0,a,b)
    for n in'NS':
        for q in(-1,0,1):F[n].block('clay',q*11,-.2,3.4,F[n].H+.4,1.4,.4)
    F['W'].block('iron',0,0,3.4,F['W'].H,.9,.3)
k.box('iron',-6,0,36,26,7,.6,.2);[k.box('dark',-16+4*j,0,36.5,2.2,6,.35,.1) for j in range(6)]
k.box('bronze',-20,0,36,6,8,1.5,.5);k.box('lamp',-22.9,0,36.3,.5,6,.8,.1);k.box('lamp',-20,0,37.4,3.4,5,.3,.1)
me=k.mesh()
for i,y in enumerate(sorted(set(found['edge']),reverse=True)):place(me,f'Edge fin {i+1:02d}',c,4440,y,0)
k=Kit('Retaining wall, west corner')
def slope(b0,b1,t0,t1):
    b0,b1,t0,t1=map(Vector,(b0,b1,t0,t1));m0=(b0+b1)/2;m1=(t0+t1)/2;u=(b1-b0).normalized();v=(m1-m0);v-=u*v.dot(u);return Fr(k,m0,u,v,(b1-b0).length,(t1-t0).length,v.length)
wall=[slope((4537.3,-13890,-30),(4375,-14010.7,-30),(4588.9,-13936.1,30),(4437.1,-14049,30)),slope((4375,-14010.7,-30),(4375,-14236,-30),(4437.1,-14049,30),(4437.1,-14236,30))]
for i,f in enumerate(wall):
    L=[-66,-33,0,33,66] if i==0 else [-52,-20,12,44,76,104]
    for u in L:k.loft('shale',[[f.p(u+a*e,v,z) for a,z in((-1,-1),(1,-1),(.7,d),(-.7,d))] for v,d,e in((30,9,5),(56,6,4),(74,4.4,3.4),(82,5.6,4.2),(f.H+.2,5.6,4.2))])
    for u,w in zip(L,L[1:]):
        m=(u+w)/2;s0=w-u-7.6;f.block('stone',m,76,s0+3,3.2,2.4,.6)
        for j in range(3):f.block('clay',m+(j-1)*s0/3,46,s0/3-1.6,28,1.1,.5)
        f.block('iron',m,33,s0+3,2,2.2,.4)
        f.louvre(m,56,s0*.24,11,6,2.2)
place(k.mesh(),'Retaining wall, west corner',c)

# ---------------------------------------------------------------- 7. light masts and freight on the open apron
c=coll('06 | Apron equipment');k=Kit('Light mast')
k.body('shale',0,0,[(-.2,5.4,5.4,1.4),(1.6,5.4,5.4,1.4),(2.2,4,4,1)]);k.body('grey',0,0,[(2,2.4,2.4,.7),(20,1.5,1.5,.45),(26,1.3,1.3,.4)]);k.body('iron',0,0,[(9,2.7,2.7,.8),(9.8,2.7,2.7,.8)])
Fr(k,(0,-1.18,2.2),(1,0,0),(0,.022,1)).ladder(0,0,21,1.2,.7)
for q in(-1,1):
    k.bar('iron',(0,0,24.6),(q*5,0,26),.7,.8);k.bar('iron',(q*.3,0,20.5),(q*3,0,25.2),.35,.4)
    k.loft('bronze',[[(q*5+x,y,z) for x,y,z in((-w,-d,h),(w,-d,h),(w,d,h),(-w,d,h))] for h,w,d in((25.2,2.3,3.4),(25.9,2.3,3.4),(27.4,1.2,2))]);k.box('lamp',q*5,0,24.95,3.6,5.6,.35,.1)
me=k.mesh()
for i,(x,y) in enumerate(MAST):place(me,f'Light mast {i+1}',c,x,y,32)
k=Kit('Freight cases')
def case(x,y,z,w,d,h,m):
    k.body(m,x,y,[(z-.05,w,d,.5),(z+.5,w,d,.5),(z+.7,w-.5,d-.5,.4),(z+h-.7,w-.5,d-.5,.4),(z+h-.5,w,d,.5),(z+h,w,d,.5)])
    for f in k.faces(x,y,(z+.7,w-.5,d-.5,.4),(z+h-.7,w-.5,d-.5,.4)).values():
        n=max(2,int(f.W/1.6))
        for j in range(n):f.block('iron',f.W*((j+.5)/n-.5),.1,.6,h-1.6,.24,.08)
for x,y,z,w,d,h,m in((-26,0,0,8,12,5.4,'copper'),(-16.5,.4,0,8,12,5.4,'grey'),(-21.2,.2,5.35,8,12,5.4,'red'),(-5,-1,0,9,9,4.2,'bronze'),(6,2,0,8,12,5.4,'copper'),(15.5,1.6,0,8,12,5.4,'red'),(26.5,-1,0,9,6,4.2,'grey')):case(x,y,z,w,d,h,m)
k.body('iron',26.5,6.2,[(-.1,9,5.5,.6),(1.2,9,5.5,.6)]);k.lathe('grey',24.4,6.2,[(1.6,1.1),(1.6,4.2),(1,4.8)],16);k.lathe('grey',28.4,6.2,[(1.6,1.1),(1.6,4.2),(1,4.8)],16)
me=k.mesh()
for i,(x,y,a) in enumerate(((4549,-14201,0),(4549,-14560,pi),(4549,-14640,0))):place(me,f'Freight cases {i+1}',c,x,y,32.15 if i<2 else 32,a)

# ---------------------------------------------------------------- save
tri=0
for o in top.all_objects:o.data.calc_loop_triangles();tri+=len(o.data.loop_triangles)
uniq=sum(len(m.loop_triangles) for m in{o.data for o in top.all_objects})
print('NEW objects',len(top.all_objects),'triangles shown',tri,'stored',uniq,'t',round(time.time()-T,1))
bpy.context.preferences.filepaths.file_preview_type='NONE'
bpy.ops.wm.save_as_mainfile(filepath=str(OUT),compress=True,copy=True);print('SAVED',OUT.name,OUT.stat().st_size)
