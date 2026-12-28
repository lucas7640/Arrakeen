# Workers' houses: new models for "Module Artisan0-3" (row of three vaulted workshops) and "Module Store0-3" (storehouses). Same origin, footprint (48 x 36), front (-y) and material names as the old ones,
# so a mesh can take the place of the old one. Metres of the module (the city scales them by about .7); mesh units are metres / 1.5.
import bpy,math,numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
D=bpy.data
NAMES=dict(pad='Wards | Packed silt',clay='163 | Earthen render',lime='163 | Bleached lime',stone='163 | Worn limestone',shade='Basin | Door shadow',graphite='ARR19 • Plasmetal | Screen graphite',copper='Basin | Beaten copper',glow='164 | Lamps behind screens',cumin='Wards | Cumin',indigo='Wards | Indigo linen',flax='Wards | Flax screens',madder='Wards | Madder')
KEYS=list(NAMES);K={k:i for i,k in enumerate(KEYS)}

def rr(x0,x1,y0,y1,r,k=4):
    """outline of a rectangle with round corners, counter-clockwise"""
    r=min(r,(x1-x0)/2-.001,(y1-y0)/2-.001);return np.array([(cx+r*math.cos(a+math.pi/2*j/k),cy+r*math.sin(a+math.pi/2*j/k)) for cx,cy,a in((x1-r,y0+r,-math.pi/2),(x1-r,y1-r,0),(x0+r,y1-r,math.pi/2),(x0+r,y0+r,math.pi)) for j in range(k+1)])
def loft(L,mats):
    """closed solid through loops of the same length; mats = one material for each ring of faces, then the two caps"""
    n=len(L[0]);V=np.concatenate([np.asarray(l,float) for l in L]);F=[];m=[];q=len(L)
    if isinstance(mats,str):mats=[mats]*(q+1)
    for i in range(q-1):
        for j in range(n):F.append((i*n+j,i*n+(j+1)%n,(i+1)*n+(j+1)%n,(i+1)*n+j));m.append(K[mats[i]])
    F.append(tuple(range(n))[::-1]);F.append(tuple(range((q-1)*n,q*n)));m+=[K[mats[-2]],K[mats[-1]]];return V,F,m
def z3(P,z):return np.c_[P,np.full(len(P),z)]
def block(x0,x1,y0,y1,h,mat,bat=(.9,.9,.9,.9),r=1.5,foot=.3,top=None,z0=-.3,cap='stone'):
    """thick wall mass: stone foot, sloped sides, soft upper edge. bat = how far left, right, front and back lean in at the top"""
    L=[]
    for z,o in((z0,foot),(.95,foot*.85),(1.2,0.),(h-.5,0.),(h-.15,-.13),(h,-.45)):
        t=max(z,0)/h;L.append(z3(rr(x0+bat[0]*t-o,x1-bat[1]*t+o,y0+bat[2]*t-o,y1-bat[3]*t+o,r),z))
    return loft(L,['stone','stone',mat,cap,cap,'stone',cap])
def box(x0,y0,z0,x1,y1,z1,mat,c=.07):
    q=lambda o:rr(x0+o,x1-o,y0+o,y1-o,c,1);return loft([z3(q(c),z0),z3(q(0),z0+c),z3(q(0),z1-c),z3(q(c),z1)],mat)
def prof(P,a0,a1,axis,mat):
    """closed profile pulled along x or y. P = points (u,z)"""
    P=np.asarray(P,float);f=(lambda t:np.c_[np.full(len(P),t),P]) if axis=='x' else (lambda t:np.c_[P[:,0],np.full(len(P),t),P[:,1]]);A=np.sum(P[:,0]*np.roll(P[:,1],-1)-np.roll(P[:,0],-1)*P[:,1]);s=(A>0)==(axis=='x');return loft([f(a0),f(a1)] if s else [f(a1),f(a0)],mat)
def arc(w,z0,rise,k=16,e=2.):
    u=np.linspace(-1,1,k+1);return np.c_[u*w,z0+rise*(1-np.abs(u)**e)]
def vault(cx,w,y0,y1,z0,rise,mat,k=16,deep=1.2,tail=5.,nar=.10):
    """earth vault along y, open plane at y0, closing like a shell at y1; its feet reach down into the walls"""
    L=[]
    for y,f in((y0,1.),(y1-tail,1.),(y1-tail*.62,.93),(y1-tail*.32,.76),(y1-tail*.12,.50),(y1,.16)):
        a=arc(w*(1-nar+nar*f),z0,rise*f,k);P=np.r_[a,[[a[-1,0],z0-deep],[a[0,0],z0-deep]]];L.append(np.c_[P[:,0]+cx,np.full(len(P),y),P[:,1]])
    return loft(L[::1],mat)
def rib(cx,w,y0,y1,z0,rise,t,mat,k=16,deep=1.):
    """stone arch on the front edge of a vault"""
    a=arc(w,z0,rise,k);b=arc(w-t,z0,rise-t*.9,k);P=np.r_[[[a[0,0],z0-deep]],a,[[a[-1,0],z0-deep]],[[b[-1,0],z0-deep]],b[::-1],[[b[0,0],z0-deep]]];P[:,0]+=cx;return prof(P,y0,y1,'y',mat)
def mouth(cx,w,h,spring,k=14):
    a=arc(w,spring,h-spring,k,2.3);P=np.r_[[[-w,-.0]],a,[[w,-.0]]];P[:,0]+=cx;P[[0,-1],1]=.24;return P
def lathe(cx,cy,P,mat,n=14):
    a=np.arange(n)*2*math.pi/n;return loft([np.c_[cx+r*np.cos(a),cy+r*np.sin(a),np.full(n,z)] for r,z in P],mat)
def bar(p,q,r,mat,n=8):
    p,q=np.asarray(p,float),np.asarray(q,float);d=(q-p)/np.linalg.norm(q-p);u=np.cross(d,(0,0,1.) if abs(d[2])<.9 else (1.,0,0));u/=np.linalg.norm(u);v=np.cross(d,u);a=np.arange(n)*2*math.pi/n;C=lambda c:c+r*(np.cos(a)[:,None]*u+np.sin(a)[:,None]*v);return loft([C(p),C(q)],mat)
def wall(P,h,mat,w=.55):
    """low yard wall along a line, thicker at the foot, round on top"""
    P=np.asarray(P,float);n=len(P);L=[];D_=[(P[i+1]-P[i])/np.linalg.norm(P[i+1]-P[i]) for i in range(n-1)]
    for i in range(n):
        a,b=D_[max(i-1,0)],D_[min(i,n-2)];d=a+b;d/=np.linalg.norm(d);o=np.array([-d[1],d[0]])/max(d@a,.4);q=[(-w,-.25),(w,-.25),(w*.72,h-.25),(w*.42,h-.06),(0,h),(-w*.42,h-.06),(-w*.72,h-.25)];L.append(np.array([(*(P[i]+o*-s),z) for s,z in q]))
    return loft(L[::-1],mat)
def cloth(x0,x1,ya,za,yb,zb,mat,sag=.32,nx=8,ny=6):
    """shade cloth between two rails"""
    U,W=np.meshgrid(np.linspace(0,1,nx+1),np.linspace(0,1,ny+1));e=.35*np.sin(np.pi*W);X=x0+e*.6+(x1-x0-e*1.2)*U;Y=ya+(yb-ya)*W;Z=za+(zb-za)*W-sag*np.sin(np.pi*W)*(.55+.45*np.sin(np.pi*U));T=np.c_[X.ravel(),Y.ravel(),Z.ravel()];n=len(T);V=np.r_[T,T-[0,0,.07]];I=np.arange(n).reshape(ny+1,nx+1);F=[]
    s=1 if yb<ya else -1
    for i in range(ny):
        for j in range(nx):q=(I[i,j],I[i+1,j],I[i+1,j+1],I[i,j+1])[::s];F.append(tuple(map(int,q)));F.append(tuple(int(v)+n for v in q[::-1]))
    ed=[*I[0,:],*I[1:,-1],*I[-1,-2::-1],*I[-2:0:-1,0]]
    for a,b in zip(ed,ed[1:]+ed[:1]):q=(a,b,b+n,a+n)[::s];F.append(tuple(map(int,q)))
    return V,F,[K[mat]]*len(F)

class House:
    def __init__(s,name):s.name=name;s.solid=[];s.cut=[];s.solid2=[];s.cut2=[];s.frames=[];s.slabs=[];s.roofs=[];s.parts=[];s.rg=np.random.default_rng(sum(map(ord,name)))
    def add(s,*p):s.parts+=p
    def make(s):
        """joins the masses, cuts the openings, adds the parts, returns one light mesh"""
        def ob(p,i):
            V,F,m=p;me=D.meshes.new('t');me.from_pydata(V.tolist(),[],[tuple(map(int,f)) for f in F]);[me.materials.append(D.materials[NAMES[k]]) for k in KEYS];me.polygons.foreach_set('material_index',m);me.update();o=D.objects.new('t%d'%i,me);return o
        sc=bpy.context.scene;C=[D.collections.new(x) for x in 'abcd'];[sc.collection.children.link(x) for x in C];base=ob(s.solid[0],0);sc.collection.objects.link(base)
        for i,p in enumerate(s.solid[1:]):p[0][:,2]=np.where(p[0][:,2]<-.29,p[0][:,2]-.013*(i+1),p[0][:,2]);C[0].objects.link(ob(p,i+1))
        for c,q in zip(C[1:],(s.cut,s.solid2,s.cut2)):[c.objects.link(ob(p,i+100)) for i,p in enumerate(q)]          # second round: what stands on a roof that was cut open before
        for c,op in zip(C,('UNION','DIFFERENCE')*2):
            if len(c.objects):m=base.modifiers.new(op,'BOOLEAN');m.operation=op;m.solver='EXACT';m.operand_type='COLLECTION';m.collection=c;m.material_mode='TRANSFER';m.use_self=True
        dg=bpy.context.evaluated_depsgraph_get();e=base.evaluated_get(dg).to_mesh();V=np.array([v.co[:] for v in e.vertices]);F=[tuple(p.vertices) for p in e.polygons];m=[NAMES_INV.get(e.materials[p.material_index].name,0) if e.materials and e.materials[p.material_index] else 0 for p in e.polygons];nb=len(F);bad=0
        ec={}
        for f in F:
            for a,b in zip(f,f[1:]+f[:1]):ec[(min(a,b),max(a,b))]=ec.get((min(a,b),max(a,b)),0)+1
        bad=sum(v!=2 for v in ec.values())
        # window frames: the wall is sloped, so ask the finished wall where its face is
        W=BVHTree.FromPolygons(V.tolist(),F)
        for p,d,w,t,z in s.frames:
            e=np.array((1.,0,0) if d[0]=='x' else (0,1.,0))*(1 if d[1]=='+' else -1);u=np.array((0,1.,0) if d[0]=='x' else (1.,0,0))
            for za,zb,x in((z-.24,z,.30),(z+t,z+t+.28,.30)):
                o_=np.array([p[0],p[1],(za+zb)/2]);h_=W.ray_cast(Vector(o_+e*6),Vector(-e))[0]
                if h_ is None:continue
                f=np.array(h_);a_=f+e*.13+u*(w/2+x);b_=f-e*.5-u*(w/2+x);s.parts.append(box(*np.minimum(a_,b_)[:2],za,*np.maximum(a_,b_)[:2],zb,'stone',.04))
        # roof slabs, but none hidden under a roof vault
        s.parts+=[m for a,b,c,d,m in s.slabs if not any(a>p-.3 and b<q+.3 and c>r-.3 and d<t+.3 for p,q,r,t in s.roofs)]
        for p in s.parts:F+=[tuple(int(v)+len(V) for v in f) for f in p[1]];m+=list(p[2]);V=np.r_[V,p[0]]
        for o in [base,*[q for c in C for q in c.objects]]:me=o.data;D.objects.remove(o);D.meshes.remove(me)
        [D.collections.remove(c) for c in C];use=sorted(set(m));me=D.meshes.new('House | '+s.name);me.from_pydata((V/1.5).tolist(),[],F);[me.materials.append(D.materials[NAMES[KEYS[k]]]) for k in use];me.polygons.foreach_set('material_index',[use.index(k) for k in m]);me.polygons.foreach_set('use_smooth',[True]*len(F));me.update();me.set_sharp_from_angle(angle=math.radians(27));me.validate();lo,hi=V.min(0),V.max(0)
        print('HOUSE %-9s faces %5d (walls %d, open edges %d) box %s %s'%(s.name,len(F),nb,bad,lo.round(2).tolist(),hi.round(2).tolist()));return me
# the city hangs its lamps ("164 | Dyers, Courts, Souk") at these points of every house, so the new walls have stone there: x, y of the stone face, z
LAMPS=dict(Artisan=[(-7.44,-6.40,3.72),(7.44,-6.40,3.72),(-15.12,-6.25,8.81),(15.12,-6.25,8.81)],Store=[(-10.7,-14.05,3.72),(10.7,-14.05,3.72),(2.4,-13.97,3.92),(-15.12,-6.25,8.81),(15.12,-6.25,8.81)])
NAMES_INV={v:K[k] for k,v in NAMES.items()}

# ---- pieces
def pad(h):h.add(loft([z3(rr(-24,24,-18,18,3.2),-.3),z3(rr(-23.9,23.9,-17.9,17.9,3.2),.0),z3(rr(-23.1,23.1,-17.1,17.1,2.8),.22)],'pad'))
def door(h,x,y,w,t,lit,z=.24):
    """human size door in a deep recess: stone frame, metal leaf set back"""
    h.add(box(x-w/2-.42,y-.35,z,x-w/2,y+.4,z+t,'stone'),box(x+w/2,y-.35,z,x+w/2+.42,y+.4,z+t,'stone'),box(x-w/2-.6,y-.45,z+t-.02,x+w/2+.6,y+.4,z+t+.5,'stone'),box(x-w/2-.02,y-.12,z,x+w/2+.02,y+.4,z+t,'graphite',.03),bar((x+w*.30,y-.22,z+1.0),(x+w*.30,y-.22,z+2.0),.05,'copper',6),*[box(x-w/2+.12,y-.18,z+q,x+w/2-.12,y,z+q+.12,'graphite',.03) for q in(.45,t*.52,t-.55)],bar((x+w*.30,y-.24,z+1.08),(x+w*.30,y,z+1.08),.035,'copper',6),bar((x+w*.30,y-.24,z+1.92),(x+w*.30,y,z+1.92),.035,'copper',6),box(x-w/2-.7,y-1.1,z-.1,x+w/2+.7,y+.3,z+.16,'stone'))
def screen(h,x0,x1,y,z0,z1,lit,n=4):
    """window with upright stone fins, light behind them where somebody is at home"""
    h.add(box(x0-.3,y-.3,z0-.35,x1+.3,y+.4,z0,'stone'),box(x0,y-.06,z0-.02,x1,y+.4,z1,'glow' if lit else 'graphite',.02))
    for i in range(n+1):x=x0+(x1-x0)*i/n;h.add(box(x-.11,y-.24,z0-.02,x+.11,y+.4,z1+.06,'stone',.03))
def slot(h,p,d,w=.85,t=2.2,z=5.1,deep=1.3,lit=False):
    """deep narrow window in an outer wall. p = point on the wall, d = direction out of the wall ('x+','x-','y+')"""
    h.frames.append((p,d,w,t,z));s=1 if d[1]=='+' else -1;a,b=(p[0]-s*deep,p[0]+s*2.4) if d[0]=='x' else (p[1]-s*deep,p[1]+s*2.4);a,b=min(a,b),max(a,b)
    if d[0]=='x':h.cut.append(box(a,p[1]-w/2,z,b,p[1]+w/2,z+t,'shade',.02));f=p[0]-s*deep;h.add(box(min(f-.3,f+s*.12),p[1]-w/2-.1,z-.1,max(f+.3,f+s*.12) if s<0 else f+.12,p[1]+w/2+.1,z+t+.1,'glow' if lit else 'graphite',.02))
    else:h.cut.append(box(p[0]-w/2,a,z,p[0]+w/2,b,z+t,'shade',.02));f=p[1]-s*deep;h.add(box(p[0]-w/2-.1,f-.3,z-.1,p[0]+w/2+.1,f+.12,z+t+.1,'glow' if lit else 'graphite',.02))
def awning(h,cx,w,y0,z0,y1,z1,mat):
    h.add(bar((cx-w-.55,y0,z0),(cx+w+.55,y0,z0),.11,'graphite'),bar((cx-w-.12,y1,z1),(cx+w+.12,y1,z1),.10,'graphite'),cloth(cx-w,cx+w,y0,z0+.06,y1,z1+.06,mat))
    for q in(-1,1):h.add(bar((cx+q*w,y1,.1),(cx+q*w,y1,z1+.05),.11,'graphite'))
def bay_vault(h,x0,x1,y0,y1,hb,rise,mat,shell,col,lit,flip=1,aw=True):
    """one workshop: walls, earth vault, arched porch with door and window, shade cloth over the yard"""
    cx,w=(x0+x1)/2,(x1-x0)/2;h.solid.append(block(x0-.15,x1+.15,y0,y1,hb,mat,(.0,.0,.35,1.1)));f=y0+.35;h.solid.append(vault(cx,w-.55,f+.25,y1-1.2,hb-.35,rise,shell))
    for y in(f+5.6,f+10.6):h.solid.append(rib(cx,w-.43,y,y+.55,hb-.35,rise+.13,.6,shell))          # seams between the building stages of the vault
    h.solid.append(rib(cx,w-.30,y0-.45,y0+1.3,hb-.3,rise+.12,.95,'stone',deep=hb-.1));h.cut.append(prof(mouth(cx,w*.60,min(hb+.3,8.),3.4),y0-2.,y0+3.6,'y',mat));b=y0+3.6;m=w*.60
    door(h,cx-flip*m*.42,b,1.7,3.1,lit);screen(h,cx+flip*m*.36-1.35,cx+flip*m*.36+1.35,b,1.5,3.35,lit,4);screen(h,cx-m*.46,cx+m*.46,b,4.9,6.3,False,6)
    if aw:awning(h,cx,m-.25,y0+1.1,5.6 if rise>2.6 else 5.2,y0-5.4,4.1,col)
def bay_flat(h,x0,x1,y0,y1,hb,mat,bat=(0,0,.8,1.)):
    h.solid.append(block(x0-.12,x1+.12,y0,y1,hb,mat,bat));t=1.;q=rr(x0+max(bat[0],.0)+t,x1-max(bat[1],.0)-t,y0+bat[2]+t,y1-bat[3]-t,.9,3);h.cut.append(loft([z3(q,hb-1.15),z3(q,hb+2.)],['pad','pad','pad']));a0,a1,b0,b1=q[:,0].min()+.28,q[:,0].max()-.28,q[:,1].min()+.28,q[:,1].max()-.28;nx,ny=round((a1-a0)/3.1),round((b1-b0)/2.6)
    for j in range(ny):
        E=[a0+(a1-a0)*i/nx for i in range(nx+1)] if j%2==0 else [a0]+[a0+(a1-a0)*(i+.5)/nx for i in range(nx)]+[a1]          # every second row starts with half a slab
        for i in range(len(E)-1):
            c=.45 if i in(0,len(E)-2) and j in(0,ny-1) else 0;X0,X1,Y0_,Y1_=E[i]+.03,E[i+1]-.03,b0+(b1-b0)*j/ny+.03,b0+(b1-b0)*(j+1)/ny-.03;z=hb-1.15+h.rg.uniform(.05,.075);X0+=c if i==0 else 0;X1-=c if c and i else 0;Y0_+=c if j==0 else 0;Y1_-=c if c and j else 0;h.slabs.append((X0,X1,Y0_,Y1_,slab(X0,X1,Y0_,Y1_,hb-1.3,z,'stone' if h.rg.random()<.72 else mat)))
    for x in(x0+(x1-x0)*.25,x0+(x1-x0)*.75):h.cut.append(box(x-.45,y1-bat[3]-t-.6,hb-1.2,x+.45,y1+.6,hb-.72,'shade',.03))
def slab(x0,x1,y0,y1,z0,z1,mat):
    P=lambda o:np.array([(x0+o,y0+o),(x1-o,y0+o),(x1-o,y1-o),(x0+o,y1-o)]);return loft([z3(P(0),z0),z3(P(0),z1-.03),z3(P(.03),z1)],mat)
def case(h,x,y,w,d,t,z=.2):
    """sealed transport case on two runners, band round the lid"""
    h.add(box(x-w/2+.1,y-d/2+.15,z-.1,x-w/2+.35,y+d/2-.15,z+.2,'graphite',.03),box(x+w/2-.35,y-d/2+.15,z-.1,x+w/2-.1,y+d/2-.15,z+.2,'graphite',.03),box(x-w/2,y-d/2,z+.17,x+w/2,y+d/2,z+t,'stone',.12),box(x-w/2-.04,y-d/2-.04,z+t*.68,x+w/2+.04,y+d/2+.04,z+t*.78,'graphite',.13))
def catcher(h,x,y,z,t,d,mat,a=1.75):
    """wind catcher: leans together towards the top, one deep mouth with fins, round shoulders. d = +1 or -1, side of the mouth in y"""
    L=[]
    for u,i,o in((-1.,0,0),(t*.55,.28,0),(t-.5,.45,0),(t-.14,.62,.0),(t,1.0,.0)):L.append(z3(rr(x-a+i,x+a-i,y-a*1.1+i,y+a*1.1-i,.7),z+u))
    h.solid2.append(loft(L,mat));f=y+d*(a*1.1);c,e=sorted((f+d*1.,f-d*1.7));h.cut2.append(box(x-a+.85,c,z+t-2.7,x+a-.85,e,z+t-.95,'shade',.05))
    for q in(-.33,.33):p=x+q*(a-.85)*2;h.add(box(p-.12,min(f-d*.5,f-d*1.9),z+t-2.75,p+.12,max(f-d*.5,f-d*1.9),z+t-.9,'stone',.03))
def stair(h,x0,x1,ya,yb,z1,mat,n=16):
    """solid flight along a side wall"""
    P=[(ya,-.3)]
    for i in range(n):y=ya+(yb-ya)*i/n;z=.22+(z1-.22)*(i+1)/n;P+=[(y,z),(ya+(yb-ya)*(i+1)/n,z)]
    s=1 if yb>ya else -1;P+=[(yb+s*2.2,z1),(yb+s*2.2,-.3)];h.add(prof(P,x0,x1,'x',mat))
def yard(h,gates,mat,yb,div,t=1.9):
    """yard wall with a gate for every house, walls between the yards, stone path from gate to door"""
    X=[-22.6];y=-16.9
    for g,_ in gates:X+=[g-1.75,g+1.75]
    X.append(22.6);h.add(wall([(-22.6,yb),(-22.6,y+1.),(-21.6,y),(X[1],y)],t,mat),wall([(X[-2],y),(21.6,y),(22.6,y+1.),(22.6,yb)],t,mat))
    for a,b in zip(X[2:-2:2],X[3:-2:2]):h.add(wall([(a,y),(b,y)],t,mat))
    for g,_ in gates:
        for q in(-1,1):h.add(loft([z3(rr(g+q*1.75-r,g+q*1.75+r,y-r,y+r,.22,2),z) for z,r in((-.25,.82),(t+.35,.62),(t+.5,.46))],'stone'))
    for d in div:h.add(wall([(d,y+.2),(d,yb)],t*.86,mat))
    for g,(tx,ty) in gates:
        n=6
        for i in range(n):f=(i+.5)/n;x=g+(tx-g)*(f*f*(3-2*f));yy=y+1.1+(ty-y-1.6)*f;w=(ty-y-1.6)/n/2-.07;h.add(box(x-1.05+h.rg.uniform(-.12,.12),yy-w,.1,x+1.05+h.rg.uniform(-.12,.12),yy+w,.31,'stone',.06))
def jar(h,x,y,r=.85,t=1.9):h.add(lathe(x,y,[(r*.72,.1),(r,t*.32),(r*.96,t*.62),(r*.62,t*.9),(r*.62,t*.94)],'clay'),lathe(x,y,[(r*.72,t*.9),(r*.74,t),(r*.4,t+.16),(r*.1,t+.24)],'copper'))
def bench(h,x0,x1,y0,y1,mat='lime'):h.add(loft([z3(rr(x0,x1,y0,y1,.25,2),.1),z3(rr(x0+.05,x1-.05,y0+.05,y1-.05,.25,2),.85),z3(rr(x0+.16,x1-.16,y0+.16,y1-.16,.2,2),.95)],mat))
def tank(h,x,y,r=2.05,t=4.6):
    """water tank on a stone ring, copper shell with two bands and a low dome"""
    h.add(lathe(x,y,[(r+.35,-.1),(r+.3,.5),(r-.1,.55)],'stone',20),lathe(x,y,[(r-.06,.5),(r,.62),(r,t*.3),(r+.08,t*.3+.05),(r+.08,t*.3+.3),(r,t*.3+.35),(r,t*.75),(r+.08,t*.75+.05),(r+.08,t*.75+.3),(r,t*.75+.35),(r,t),(r*.86,t+.38),(r*.5,t+.72),(r*.2,t+.84),(r*.2,t+1.1),(r*.08,t+1.14)],'copper',20))
def monitor(h,cx,w,y0,y1,z,rise,mat,fins=5):
    """low roof vent: a shell with one open end and fins"""
    h.roofs.append((cx-w,cx+w,y0,y1));h.solid2.append(vault(cx,w,y0,y1,z,rise,mat,12,.8,min(5.,(y1-y0)*.5) if fins>3 else (y1-y0)*.85,.10 if fins>3 else .8));h.cut2.append(prof(np.r_[[[cx-w*.74,z+.18]],arc(w*.74,z+.55,rise*.55,10)+[cx,0],[[cx+w*.74,z+.18]]],y0-1.,y0+1.8,'y','shade'))
    for i in range(1,fins+1):u=2*i/(fins+1)-1;x=cx+w*.74*u;t=.45+rise*.55*(1-u*u);h.add(box(x-.12,y0+.2,z-.2,x+.12,y0+1.9,z+t+.18,'stone',.03))

def artisan(k):
    h=House(f'Artisan{k}');mat=('lime','clay','clay','stone')[k];shell=('clay','stone','stone','clay')[k];col=('cumin','indigo','flax','madder')[k];lit=(None,1,None,None)[k];pad(h);G=[];Y0,Y1=-5.75,16.2
    # x0, x1, kind, front, wall height, rise
    B={0:[(-22.2,-7.5,'v',Y0,7.8,3.3),(-7.5,7.5,'v',Y0+1.3,8.6,3.8),(7.5,22.2,'v',Y0,7.8,3.3)],1:[(-22.2,-7.5,'v',Y0,7.9,3.5),(-7.5,7.5,'v',Y0,7.9,3.5),(7.5,20.0,'f',Y0-.2,9.9,0)],2:[(-20.0,-7.5,'f',Y0-.2,9.7,0),(-7.5,7.5,'v',Y0,8.5,4.1),(7.5,22.2,'v',Y0,7.7,3.1)],3:[(-22.2,-7.5,'v',Y0,8.1,3.6),(-7.5,7.5,'c',Y0+.6,5.4,0),(7.5,22.2,'v',Y0,8.1,3.6)]}[k];F=1
    for i,(a,b,kd,y0,hb,r) in enumerate(B):
        cx=(a+b)/2;w=(b-a)/2;F=-F
        if kd=='v':
            bay_vault(h,a,b,y0,Y1,hb,r,mat,shell,col,lit==i,F);G.append((cx-F*w*.60*.42 if i!=1 else cx,(cx-F*w*.60*.42,y0+3.2)));monitor(h,cx,2.3,(4.6,2.6,3.4,5.2)[k]+(1.6 if i==1 else 0),12.6,hb-.35+r-.75,2.7,shell,3)
        elif kd=='f':
            bay_flat(h,a,b,y0,Y1,hb,mat);h.cut.append(box(cx-3.4,y0-2,.24,cx+3.4,y0+2.6,5.4,mat,.3));door(h,cx-1.5,y0+2.6,1.7,3.1,0);screen(h,cx+.7,cx+2.5,y0+2.6,1.5,3.2,0,3);G.append((cx,(cx-1.5,y0+2.2)));awning(h,cx,3.1,y0+.9,4.9,y0-4.6,3.9,col)
            for q in(-3.3,0,3.3):slot(h,(cx+q,y0+.5),'y-',z=6.6,t=1.5)
            q=1 if cx>0 else -1;s0,s1=sorted((q*(max(abs(a),abs(b))-.35),q*(max(abs(a),abs(b))+2.3)));stair(h,s0,s1,-3.2,9.,hb-1.12,mat);h.cut.append(box(*((s0-3.,9.2,hb-1.12) if q>0 else (s1-.5,9.2,hb-1.12)),*((s0+.5,11.,hb+2) if q>0 else (s1+3.,11.,hb+2)),'pad',.02));catcher(h,cx,11.4,hb-1.2,6.6,-1,mat,2.);bench(h,cx-3.8,cx-1.2,y0+2.6,y0+3.7,'stone')
        else:
            # open court between two workshops, half of it in the shade of a cloth
            h.solid.append(block(a-.3,b+.3,y0,Y1-.6,hb,mat,(0,0,.4,.5)));q=rr(a+.9,b-.9,y0+1.5,Y1-2.1,1.2,3);h.cut.append(loft([z3(q,.24),z3(q,hb+2)],['pad','pad','pad']));h.cut.append(prof(mouth(cx,1.9,4.2,2.9,8),y0-1.,y0+2.4,'y',mat));G.append((cx,(cx,y0+.6)))
            h.add(bar((a+.4,Y1-2.6,4.7),(b-.4,Y1-2.6,4.7),.11,'graphite'),bar((a+.4,5.2,4.2),(b-.4,5.2,4.2),.11,'graphite'),cloth(a+1.1,b-1.1,Y1-2.6,4.76,5.2,4.26,col,.5));tank(h,cx-3.6,1.2,1.6,2.6);bench(h,cx+1.6,cx+5.2,-1.6,-.5)
    e0,e1=B[0],B[-1]
    for i,y in enumerate((-.5,5.,10.5)):
        if e0[2]=='v':slot(h,(e0[0]+.1,y),'x-',z=4.9,lit=lit is not None and i==1)
        if e1[2]=='v':slot(h,(e1[1]-.1,y),'x+',z=4.9)
    for a,b,kd,y0,hb,r in B:
        if kd!='c':
            for q in(-.27,.0,.27):slot(h,((a+b)/2+q*(b-a),Y1-.5),'y+',z=4.7,lit=lit is not None and q==0)
    for q in(-1,1):h.add(box(q*7.44-.62,-6.40,-.2,q*7.44+.62,-3.2,5.0,'stone',.12),box(q*15.12-.5,-6.25,8.2,q*15.12+.5,-3.6,9.4,'stone',.12))
    yard(h,G,mat,Y0+1.6,[(B[0][1]),(B[1][1])]);jar(h,B[0][0]+1.9,-8.6);jar(h,B[2][1]-2.2,-15.2,.8,1.7);jar(h,B[2][1]-4.,-15.,.62,1.35);bench(h,B[1][0]+1.0,B[1][0]+2.1,-13.2,-9.8);return h

def store(k):
    h=House(f'Store{k}');mat=('lime','clay','clay','stone')[k];sh=('clay','stone','stone','clay')[k];col=('cumin','indigo','flax','madder')[k];lit=(None,1,2,0)[k];pad(h);Y0,Y1=-6.75,16.2;C=(-14.6,0.,14.6)
    H={0:(9.8,9.8,9.8),1:(9.6,9.6,11.6),2:(9.8,11.4,9.8),3:(11.4,9.6,9.6)}[k];X=(-22.3,-7.3,7.3,22.3)
    for i,hb in enumerate(H):bay_flat(h,X[i],X[i+1],Y0,Y1-(.6 if hb>10 else 0),hb,mat,(1. if i==0 else 0,1. if i==2 else 0,.8,1.))
    for i,cx in enumerate(C):
        hb=H[i];b=Y0+2.8;P=[(cx-4.5,.24),(cx-4.5,4.9),(cx-3.5,6.3),(cx+3.5,6.3),(cx+4.5,4.9),(cx+4.5,.24)];h.cut.append(prof(P,Y0-2.,b,'y',mat))
        # loading door: metal leaf with ribs in a stone frame, small door beside it
        h.add(box(cx-3.7,b-.2,.2,cx+1.6,b+.4,4.7,'graphite',.03),box(cx-4.1,b-.4,.2,cx-3.7,b+.4,4.7,'stone'),box(cx+1.6,b-.4,.2,cx+2.0,b+.4,4.7,'stone'),box(cx-4.3,b-.5,4.68,cx+4.3,b+.4,5.25,'stone'),box(cx+2.3,b-.16,.2,cx+3.7,b+.4,3.2,'graphite',.03),box(cx+2.0,b-.36,3.18,cx+4.1,b+.4,3.55,'stone'))
        for j in range(5):h.add(box(cx-3.65,b-.30,.75+j*.82,cx+1.55,b-.1,.97+j*.82,'graphite',.04))
        if lit==i:h.add(box(cx+2.2,b-.1,3.7,cx+3.9,b+.4,4.55,'glow',.02))
        h.add(box(cx-4.3,Y0-2.2,-.2,cx+4.3,b,.34,'stone',.08));awning(h,cx,4.0,Y0+.75,5.9,Y0-3.0,4.7,col)
    for x in(X[1],X[2]):h.solid.append(block(x-1.25,x+1.25,Y0-1.0,Y0+3.,min(8.7,min(H)-.5),mat,(.3,.3,1.3,0),.5,.2))
    for q in(-1,1):
        for y in(-2.6,4.9,12.4):a,b=sorted((q*20.,q*23.3));h.solid.append(block(a,b,y-1.15,y+1.15,8.2,mat,(1.6 if q<0 else 0,1.6 if q>0 else 0,.3,.3),.5,.2))
        for y in(1.15,8.65):slot(h,(q*22.,y),'x'+'-+'[q>0],1.5,1.1,6.3,1.4)
    for x in(-18.4,-11,-3.7,3.7,11,18.4):slot(h,(x,Y1-.7),'y+',1.6,1.1,6.4,1.4)
    # roof
    z=[v-1.2 for v in H]
    if k==0:[monitor(h,cx,4.3,-1.6,11.8,z[i],2.9,sh) for i,cx in enumerate(C)]
    if k==1:
        for cx in(C[0],C[1]):monitor(h,cx,4.3,-1.,12.2,z[0],2.7,sh)
        catcher(h,C[2]+3.2,10.8,z[2],2.5,-1,sh,1.6);catcher(h,C[2]-3.2,10.8,z[2],2.5,-1,sh,1.6);h.add(box(C[2]-2.2,-1.6,z[2]-.2,C[2]+2.2,2.2,z[2]+.7,'stone',.12),box(C[2]-1.8,-1.2,z[2]+.5,C[2]+1.8,1.8,z[2]+.86,'graphite',.06))
    if k==2:
        for cx in(C[0],C[2]):monitor(h,cx,4.4,-1.,12.2,z[0],2.8,sh)
        for y in(0.,5.,10.):h.add(box(-4.4,y-1.2,z[1]-.2,4.4,y+1.2,z[1]+.62,'stone',.12),box(-3.9,y-.8,z[1]+.4,3.9,y+.8,z[1]+.8,'graphite',.06))
    if k==3:
        monitor(h,C[1],4.3,-1.,12.2,z[1],2.7,sh);monitor(h,C[2],4.3,-1.,12.2,z[1],2.7,sh);tank_r=[(C[0]-2.9,8.9),(C[0]+2.9,8.9)]
        for x,y in tank_r:h.add(lathe(x,y,[(2.6,z[0]-.2),(2.6,z[0]+.5),(2.3,z[0]+.55),(2.1,z[0]+1.1),(1.5,z[0]+1.65),(.7,z[0]+1.95),(.2,z[0]+2.0)],'copper',20))
        h.add(box(C[0]-2.2,-1.6,z[0]-.2,C[0]+2.2,2.2,z[0]+.7,'stone',.12),box(C[0]-1.8,-1.2,z[0]+.5,C[0]+1.8,1.8,z[0]+.86,'graphite',.06))
    # water tanks behind a low wall that keeps transports away; the lamp posts mark the lanes to the doors
    for q in(-1,1):
        tank(h,q*6.75,-10.7);h.add(bar((q*6.9,-9.4,3.9),(q*6.9,Y0+.6,3.9),.16,'copper'),wall([(q*2.4,-11.4),(q*2.4,-13.5),(q*10.7,-13.5),(q*10.7,-11.4)][::q],1.6,mat),box(q*15.12-.5,-6.25,8.2,q*15.12+.5,-4.2,9.4,'stone',.12))
        for x in(2.4,10.7):h.add(box(q*x-.62,-14.05,-.2,q*x+.62,-12.9,4.75,'stone',.12),box(q*x-.8,-14.2,4.7,q*x+.8,-12.75,5.1,'stone',.1))
    if k in(1,2):tank(h,20.3 if k==1 else -20.3,-10.6,1.5,4.0)
    q=(1,-1,1,-1)[k]
    for i,(y,w,d,tt) in enumerate(((-13.6,2.0,1.6,1.5),(-11.5,2.0,1.6,1.5),(-13.5,1.5,1.5,1.1))):case(h,q*(21.1 if i<2 else 18.6),y,w,d,tt) if i<2 or k%2 else None
    # low wall at both ends of the loading yard, the front stays open for transports
    for q in(-1,1):h.add(wall([(q*22.7,Y0+2.),(q*22.7,-14.6),(q*21.7,-15.8),(q*18.6,-15.8)][::q],1.7,mat))
    return h
def build():
    return {n:f(k).make() for f,n0 in((artisan,'Artisan'),(store,'Store')) for k in range(4) for n in [f'{n0}{k}']}
