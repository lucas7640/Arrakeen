# Shape kit for the spice factory. Metres, city coordinates or local to a module. Loaded with exec.
import bpy,numpy as np
from math import *
from mathutils import Vector,Matrix
D=bpy.data;U=1.5;O=np.array([7.5,8124.72,0.])
def find(end):
    m=[x for x in D.materials if x.name.endswith(end)];assert m,end;return m[0]
ROLE=dict(pale='Citadel • Pale ochre',stone='Citadel • Cut travertine',clay='Citadel • Kiln beds',shale='Citadel • Scoured shale',bronze='Citadel • Sand bronze',iron='Citadel • Tungsten',dark='Citadel • Milled graphite',grey='Citadel • Pewter',copper='Citadel • Burnished copper',red='Citadel • Scoria',ochre='Citadel • Ochre stripe',apron='Citadel • Cast apron',glass='Smoked indigo',lamp='Sodium',fire='Brazier')
def ring(w,d,c,x=0,y=0,z=0):
    u=w/2;v=d/2;c=min(c,u*.95,v*.95)
    return [(x+a,y+b,z) for a,b in ((-u+c,-v),(u-c,-v),(u,-v+c),(u,v-c),(u-c,v),(-u+c,v),(-u,v-c),(-u,-v+c))]
class Fr:
    """A flat working plane on a wall. u to the right seen from outside, v up the wall, n outwards."""
    def __init__(s,k,o,u,v,W=0,W1=0,H=0):
        s.k=k;s.o=Vector(o);s.u=Vector(u).normalized();s.v=Vector(v).normalized();s.n=s.u.cross(s.v);s.W=W;s.W1=W1;s.H=H
    def p(s,u,v,n):return tuple(s.o+s.u*u+s.v*v+s.n*n)
    def half(s,v):return (s.W+(s.W1-s.W)*v/max(s.H,1e-6))/2
    def block(s,m,u,v,w,h,d,b=.3,n0=-.5,top=1.):
        """Raised block. b chamfers the front edge, top narrows the upper end."""
        b=min(b,w*.3,h*.3,(d-n0)*.6);R=[]
        for n,i in ((n0,0),(d-b,0),(d,b)):
            R.append([s.p(u-w/2+i,v+i,n),s.p(u+w/2-i,v+i,n),s.p(u+w/2*top-i,v+h-i,n),s.p(u-w/2*top+i,v+h-i,n)])
        s.k.loft(m,R)
    def frame(s,m,u,v,w,h,t,d,n0=-.5):
        for q in(-1,1):s.block(m,u+q*(w/2+t/2),v,t,h,d,.2,n0)
        s.block(m,u,v+h,w+2*t,t,d+.15,.2,n0);s.block(m,u,v-t*.7,w+2*t,t*.7,d+.3,.2,n0)
    def louvre(s,u,v,w,h,n=6,d=1.1,fr='bronze',sl='iron'):
        """Deep bank of angled blades inside a frame, with a dark back."""
        s.block('dark',u,v,w,h,.15,.02);s.frame(fr,u,v,w,h,max(.7,min(w,h)*.07),d+.35)
        for j in range(n):
            a=v+h*(j+.18)/n;e=h/n
            s.k.loft(sl,[[s.p(x,a+e*.55,.05),s.p(x,a+e*.7,.05),s.p(x,a+e*.2,d),s.p(x,a,d)] for x in(u-w/2,u+w/2)])
    def shutter(s,u,v,w,h,t=1.6,d=2.6,ribs=7):
        """Vehicle door: thick surround, ribbed leaf set back, hood and lamp."""
        s.block('iron',u,v,w,h,.35,.05)
        for j in range(ribs):s.block('grey',u,v+h*(j+.18)/ribs,w-.4,h/ribs*.55,.8,.25)
        for q in(-1,1):s.block('bronze',u+q*(w/2+t/2),v,t,h+t,d,.35)
        s.k.loft('bronze',[[s.p(x,v+h,-.4),s.p(x,v+h,d),s.p(x,v+h+t*.5,d+t*1.1),s.p(x,v+h+t*1.25,d+t*1.1),s.p(x,v+h+t*2,-.4)] for x in(u-w/2-t-.2,u+w/2+t+.2)])
        s.block('lamp',u,v+h+t*.62,w*.6,t*.42,d+t*1.1+.2,.05)
    def windows(s,u,v,w,h,n,d=.8):
        s.block('glass',u,v,w,h,.12,.02);s.frame('bronze',u,v,w,h,.6,d)
        for j in range(1,n):s.block('bronze',u-w/2+w*j/n,v,.45,h,d-.1,.12)
    def ladder(s,u,v,h,w=1.5,n=1.1):
        for q in(-1,1):s.block('iron',u+q*w/2,v,.22,h,n,.05,n-.25)
        for j in range(int(h/1.6)):s.block('iron',u,v+.5+j*1.6,w,.18,n-.03,.03,n-.2)
        for j in range(max(2,int(h/7)+1)):
            for q in(-1,1):s.block('iron',u+q*w/2,v+.4+(h-1)*j/max(1,int(h/7)),.25,.3,n,.03)
class Kit:
    def __init__(s,name):s.name=name;s.v=[];s.f=[];s.m=[];s.mats=[]
    def add(s,m,vs,fs):
        k=len(s.v);s.v+=[tuple(p) for p in vs];i=s.mats.index(m) if m in s.mats else (s.mats.append(m) or len(s.mats)-1)
        s.f+=[tuple(a+k for a in f) for f in fs];s.m+=[i]*len(fs)
    def loft(s,m,R,caps=True,loop=False):
        n=len(R[0]);vs=[p for r in R for p in r];c=len(R);fs=[]
        for i in range(c if loop else c-1):
            j=(i+1)%c
            for a in range(n):b=(a+1)%n;fs.append((i*n+a,i*n+b,j*n+b,j*n+a))
        if caps and not loop:fs+=[tuple(range(n))[::-1],tuple((c-1)*n+a for a in range(n))]
        s.add(m,vs,fs)
    def body(s,m,x,y,st):
        """Lofted mass. Stations: (z,width,depth,corner cut[,dx,dy])."""
        s.loft(m,[ring(q[1],q[2],q[3],x+(q[4] if len(q)>4 else 0),y+(q[5] if len(q)>5 else 0),q[0]) for q in st])
    def box(s,m,x,y,z,w,d,h,c=.25,a=0):
        c=min(c,w*.3,d*.3,h*.4);ca,sa=cos(a),sin(a)
        R=[ring(w-2*i,d-2*i,c,0,0,zz) for zz,i in((z,0),(z+h-c,0),(z+h,c*.8))]
        s.loft(m,[[(x+ca*p[0]-sa*p[1],y+sa*p[0]+ca*p[1],p[2]) for p in r] for r in R])
    def lathe(s,m,x,y,prof,n=32,loop=False,a0=0):
        s.loft(m,[[(x+r*cos(a0+tau*j/n),y+r*sin(a0+tau*j/n),z) for j in range(n)] for r,z in prof],True,loop)
    def hoop(s,m,x,y,r,z,w,h,n=32):s.lathe(m,x,y,[(r-w/2,z),(r+w/2,z),(r+w/2,z+h),(r-w/2,z+h)],n,True)
    def bar(s,m,p,q,w,h=None,up=(0,0,1)):
        p=Vector(p);q=Vector(q);d=(q-p).normalized();u=d.cross(Vector(up))
        if u.length<1e-3:u=Vector((1,0,0))
        u.normalize();l=u.cross(d);h=h or w
        s.loft(m,[[tuple(o+u*i*w/2+l*j*h/2) for i,j in((-1,-1),(1,-1),(1,1),(-1,1))] for o in(p,q)])
    def pipe(s,m,pts,r,n=12,R=None,flange='iron',gap=22):
        """Pipe with real bends and bolted flanges."""
        P=[Vector(p) for p in pts];R=R or r*2.4;c=[P[0]]
        for a,b,e in zip(P,P[1:],P[2:]):
            i=(a-b);o=(e-b);t=min(R,i.length*.45,o.length*.45);i.normalize();o.normalize()
            for j in range(6):
                k=j/5;c.append(b+i*t*(1-k)**2+o*t*k**2)
        c.append(P[-1]);t0=(c[1]-c[0]).normalized();u=t0.orthogonal().normalized();G=[]
        for i,p in enumerate(c):
            t=((c[min(i+1,len(c)-1)]-c[max(i-1,0)])).normalized();u=(u-t*u.dot(t)).normalized();l=t.cross(u)
            G.append([tuple(p+(u*cos(tau*j/n)+l*sin(tau*j/n))*r) for j in range(n)])
        s.loft(m,G)
        for a,b in zip(P,P[1:]):
            L=(b-a).length
            if L<R*2.6:continue
            d=(b-a)/L;u=d.orthogonal().normalized();l=d.cross(u)
            for j in range(max(1,int(L/gap))+1):
                t=R*1.15+(L-2.3*R)*j/max(1,int(L/gap));q=a+d*t
                s.loft(flange,[[tuple(q+d*z+(u*cos(tau*i/n)+l*sin(tau*i/n))*r*1.28) for i in range(n)] for z in(-r*.2,r*.2)])
    def rail(s,pts,h=1.3,gap=4.5,close=False):
        P=[Vector(p) for p in pts]
        for a,b in zip(P,P[1:]+(P[:1] if close else [])):
            n=max(1,round((b-a).length/gap));z=Vector((0,0,1))
            for j in range(n):q=a.lerp(b,j/n);s.bar('iron',q-z*.15,q+z*h,.16)
            for k in(.55,1):s.bar('iron',a+z*h*k,b+z*h*k,.13)
        if not close:s.bar('iron',P[-1]-Vector((0,0,.15)),P[-1]+Vector((0,0,h)),.16)
    def stair(s,p,q,w=2.2):
        """Straight flight: two stringers, treads and a handrail."""
        p=Vector(p);q=Vector(q);f=(q-p);h=Vector((f.x,f.y,0));sd=h.normalized().cross(Vector((0,0,1)))
        for k in(-1,1):
            s.bar('iron',p+sd*k*w/2,q+sd*k*w/2,.25,.7)
            s.bar('iron',p+sd*k*w/2+Vector((0,0,1.2)),q+sd*k*w/2+Vector((0,0,1.2)),.13)
            for j in range(0,5):o=p.lerp(q,j/4)+sd*k*w/2;s.bar('iron',o,o+Vector((0,0,1.2)),.13)
        n=max(3,int(f.z/.6))
        for j in range(n):o=p.lerp(q,(j+.5)/n);s.bar('grey',o-sd*w/2,o+sd*w/2,.7,.14)
    def faces(s,x,y,a,b):
        """Working planes on the four sides of a body between two stations."""
        out={}
        for k,nx,ny,ux,uy in(('N',0,1,-1,0),('S',0,-1,1,0),('E',1,0,0,1),('W',-1,0,0,-1)):
            P=[]
            for q in(a,b):
                e=q[4:6] if len(q)>4 else(0,0);P.append(Vector((x+e[0]+nx*q[1]/2,y+e[1]+ny*q[2]/2,q[0])))
            W=[(q[1] if ny else q[2])-2*q[3] for q in(a,b)]
            out[k]=Fr(s,P[0],(ux,uy,0),P[1]-P[0],W[0],W[1],(P[1]-P[0]).length)
        return out
    def mesh(s):
        me=D.meshes.new(s.name);me.from_pydata((np.array(s.v)/U).tolist(),[],s.f)
        for m in s.mats:me.materials.append(find(ROLE[m]))
        me.polygons.foreach_set('material_index',np.array(s.m,'i'));me.update()
        import bmesh
        b=bmesh.new();b.from_mesh(me);bmesh.ops.recalc_face_normals(b,faces=b.faces);b.to_mesh(me);b.free();me.shade_smooth();me.set_sharp_from_angle(angle=.45);return me
def place(me,name,col,x=0,y=0,z=0,a=0,local=True):
    o=D.objects.new(name,me);col.objects.link(o)
    o.location=((x+O[0])/U,(y+O[1])/U,z/U);o.rotation_euler[2]=a;return o
