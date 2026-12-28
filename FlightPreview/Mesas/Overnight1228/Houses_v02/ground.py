# Ground around the houses by the spice factory: forecourts from the yards to the road, footpaths that find their own way round the houses, stone steps from the gates, sand that the wind has piled up against the walls.
# Metres, frame "Settlement | frame" (origin at 4350,-5800 of the World slide). Reads the placed houses, the roads and the sand from the opened scene.
import bpy,bmesh,math,heapq,numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
WIND=np.array([math.cos(math.radians(-22)),math.sin(math.radians(-22))])          # the way the wind blows
LINES=[[(-302,100),(-297,45),(-284,-15),(-262,-72)],[(-262,-112),(-270,-170),(-271,-235),(-262,-305)],[(-452,100),(-447,40),(-453,-20),(-464,-75),(-458,-125)],[(56,356),(130,350),(205,341),(292,331)]]          # the four sand walls
def read(F):
    I=np.array(F.matrix_world.inverted());dg=bpy.context.evaluated_depsgraph_get();H=[];road=[];sand=[]
    for i in dg.object_instances:
        o=i.object
        if o.type!='MESH':continue
        if o.name.startswith('Module'):
            m=I@np.array(i.matrix_world)
            if abs(m[0,3])<620 and abs(m[1,3])<620:b=np.array(o.bound_box);H.append((o.name.split(' ')[-1],m,b.min(0),b.max(0)))
        elif 'shared surface' in o.name or o.name.startswith(('Sand plain','Crescents')):
            m=I@np.array(i.matrix_world);b=np.array(o.bound_box)@m[:3,:3].T+m[:3,3]
            if b[:,0].max()<-620 or b[:,0].min()>620 or b[:,1].max()<-620 or b[:,1].min()>620:continue
            me=o.data;v=np.empty(len(me.vertices)*3,'f');me.vertices.foreach_get('co',v);v=v.reshape(-1,3)@m[:3,:3].T+m[:3,3];k=(np.abs(v[:,:2])<680).all(1);P=[tuple(p.vertices) for p in me.polygons if len(me.polygons)<2000 or k[p.vertices[0]]]
            if P:(road if 'shared' in o.name else sand).append(BVHTree.FromPolygons(v.tolist(),P))
    return H,road,sand
def down(T,x,y,d=None):
    r=[q[0].z for q in(t.ray_cast(Vector((x,y,400)),Vector((0,0,-1)),900) for t in T) if q[0] is not None];return max(r) if r else d
def rect(m,l,h,g=0.):return np.array([(m@np.array([x,y,0,1]))[:2] for x,y in((l[0]-g,l[1]-g),(h[0]+g,l[1]-g),(h[0]+g,h[1]+g),(l[0]-g,h[1]+g))])
def mesh(col,root,name,V,F,mat,smooth):
    me=bpy.data.meshes.new(name);me.from_pydata([tuple(map(float,v)) for v in V],[],F);me.materials.append(mat);me.polygons.foreach_set('use_smooth',[smooth]*len(F));me.update();o=bpy.data.objects.new(name,me);col.objects.link(o);o.parent=root;return o
def build(col,root,F,M,log):
    H,road,sand=read(F);rg=np.random.default_rng(8);gz=lambda x,y:max(down(sand,x,y,0.),0.);S=2.;N=600;ax=(np.arange(N)+.5)*S-N*S/2;log.update(houses=len(H),roads=len(road),sands=len(sand))
    # --- maps, 2 m a cell: road, houses
    X,Y=np.meshgrid(ax,ax);R=np.zeros((N,N),bool);B=np.zeros((N,N),bool);Yd=np.zeros((N,N),bool);Bg=np.zeros((N,N),bool);hz=[]
    for r in range(N):
        for c in range(N):R[r,c]=any(t.ray_cast(Vector((ax[c],ax[r],50)),Vector((0,0,-1)),100)[0] is not None for t in road)
    zr=[t.ray_cast(Vector((ax[c],ax[r],50)),Vector((0,0,-1)),100)[0] for r,c in np.argwhere(R)[::400] for t in road];log['road z']=sorted({round(q.z,2) for q in zr if q is not None})[:4]
    J=[]
    for nm,m,l,h in H:
        q=np.linalg.inv(m);lx=q[0,0]*X+q[0,1]*Y+q[0,3];ly=q[1,0]*X+q[1,1]*Y+q[1,3];sc=np.linalg.norm(m[:3,:3],axis=0);J.append((lx,ly,sc));f=lambda g:(lx>l[0]-g/sc[0])&(lx<h[0]+g/sc[0])&(ly>l[1]-g/sc[1])&(ly<h[1]+g/sc[1]);Yd|=f(0);Bg|=f(2.2)
    free=~Bg;net=R.copy();fore=[];steps=[];paths=[];nF=0
    P=lambda m,x,y:(m@np.array([x/1.5,y/1.5,0,1]))[:2]
    ing=lambda p:(int((p[1]+N*S/2)/S),int((p[0]+N*S/2)/S))
    def onroad(p):return any(t.ray_cast(Vector((p[0],p[1],50)),Vector((0,0,-1)),100)[0] is not None for t in road)
    V=[];Fc=[]
    # --- forecourts: every house whose front looks at a road less than 30 m away
    for k,(nm,m,l,h) in enumerate(H):
        x0,x1,y0=l[0]*1.5+1.6,h[0]*1.5-1.6,l[1]*1.5+.5;d=P(m,0,-1)-P(m,0,0);d/=np.linalg.norm(d);n=9;D=[]
        for x in np.linspace(x0,x1,n):
            p=P(m,x,y0);t=next((t for t in np.arange(0,30,.5) if onroad(p+d*t)),None);D.append(t)
        ok=[t for t in D if t is not None]
        if len(ok)>=7:
            D=np.interp(range(n),[i for i,t in enumerate(D) if t is not None],ok)
            # never over another house
            if max(D)>1. and not any(Yd[ing(P(m,x,y0)+d*t)] for x,L in zip(np.linspace(x0,x1,n),D) for t in np.arange(2.5,L,2.) if all(0<=v<N for v in ing(P(m,x,y0)+d*t))):
                b=len(V);nr=4
                for j in range(nr+1):
                    u=j/nr;pin=1-.10*math.sin(math.pi*u)
                    for i,x in enumerate(np.linspace(x0,x1,n)):
                        xx=(x0+x1)/2+(x-(x0+x1)/2)*pin;p=P(m,xx,y0)+d*(D[i]+.6)*u;e=i in(0,n-1);V.append((*p,gz(*p)+(-.12 if e else .075)))
                for j in range(nr):
                    for i in range(n-1):q=b+j*n+i;Fc.append((q,q+n,q+n+1,q+1))
                nF+=1;fore.append(k)
                G=[-14.85,0,14.85] if nm.startswith('Artisan') else [0.]
                for g in G:
                    if not nm.startswith(('Artisan','Store')):continue
                    p=P(m,g,y0);L=next((t for t in np.arange(0,32,.25) if onroad(p+d*t)),0);sd=np.array([-d[1],d[0]]);t=.4
                    while t<L-.9:steps.append((p+d*(t+.5)+sd*rg.uniform(-.12,.12),d,sd,.46,1.05 if nm.startswith('Artisan') else 1.9,rg.uniform(-.05,.05)));t+=1.12
                for x in np.linspace(x0,x1,n):
                    for t in np.arange(0,31,1.5):
                        c=ing(P(m,x,y0)+d*t)
                        if all(0<=v<N for v in c):net[c]=True
                continue
        c=ing(P(m,0,y0)+d*4.)
        if all(0<=v<N for v in c):paths.append((k,c,P(m,0,y0+.4)))
    # --- footpaths: the cheapest way to the next road, forecourt or path, round the houses
    free|=False;lanes=[]
    for k,c0,p0 in sorted(paths,key=lambda q:np.hypot(*(np.argwhere(net)[::7]-np.array(q[1])).T).min()):
        cost={c0:0.};prev={};Q=[(0.,c0)];end=None
        while Q:
            g,c=heapq.heappop(Q)
            if g>cost[c]:continue
            if net[c] and c!=c0:end=c;break
            if g>130:break
            for a,b in((1,0),(-1,0),(0,1),(0,-1),(1,1),(1,-1),(-1,1),(-1,-1),(2,1),(1,2),(-1,2),(-2,1),(2,-1),(1,-2),(-1,-2),(-2,-1)):
                q=(c[0]+a,c[1]+b)
                if not(0<=q[0]<N and 0<=q[1]<N) or (not free[q] and g>4):continue
                w=g+math.hypot(a,b)
                if w<cost.get(q,1e9):cost[q]=w;prev[q]=c;heapq.heappush(Q,(w,q))
        if end is None:continue
        C=[end]
        while C[-1]!=c0:C.append(prev[C[-1]])
        L=np.array([p0]+[(ax[c],ax[r]) for r,c in C[::-1]]);
        for r,c in C:net[r,c]=True
        for _ in range(3):A=L[:-1]*.75+L[1:]*.25;Bb=L[:-1]*.25+L[1:]*.75;L=np.r_[L[:1],np.stack([A,Bb],1).reshape(-1,2),L[-1:]]
        s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(L,axis=0),axis=1))];u=np.linspace(0,s[-1],max(4,int(s[-1]/2.2)));L=np.c_[np.interp(u,s,L[:,0]),np.interp(u,s,L[:,1])];lanes.append(L);T=np.gradient(L,axis=0);T/=np.linalg.norm(T,axis=1)[:,None];O=np.c_[-T[:,1],T[:,0]];b=len(V);w=1.35+.28*np.sin(u*.21+k)+rg.uniform(-.14,.14,len(u))
        for p,o,ww in zip(L,O,w):
            for q,dz in((-1.5,-.12),(-1.,.055),(0,.03),(1.,.055),(1.5,-.12)):x,y=p+o*q*ww;V.append((x,y,gz(x,y)+dz))
        for i in range(len(L)-1):
            for j in range(4):q=b+i*5+j;Fc.append((q+5,q,q+1,q+6)[::-1])
    A=np.array(V)
    f=[]
    for q in Fc:
        n_=np.cross(A[q[1]]-A[q[0]],A[q[2]]-A[q[0]])[2];f.append(q if n_>0 else q[::-1])
    out=[mesh(col,root,'Settlement ground | forecourts and paths',V,f,M['pad'],True)]
    # --- stone steps from the gates to the road
    V=[];f=[]
    for p,d,sd,a,b_,r in steps:
        c,s_=math.cos(r),math.sin(r);d2=d*c+sd*s_;e2=sd*c-d*s_;z=gz(*p)+.075;b=len(V)
        for o,dz in((0,-.25),(0,.04),(.05,.07)):
            for u,v in((-1,-1),(1,-1),(1,1),(-1,1)):V.append((*(p+d2*u*(a-o)+e2*v*(b_-o)),z+dz))
        T=[(b+8,b+9,b+10,b+11)]+[(b+i*4+j,b+i*4+(j+1)%4,b+i*4+4+(j+1)%4,b+i*4+4+j) for i in(0,1) for j in range(4)];Q=np.array([V[i][:2] for i in T[0]]);fl=np.cross(Q[1]-Q[0],Q[2]-Q[1])<0;f+=[t[::-1] if fl else t for t in T]
    out.append(mesh(col,root,'Settlement ground | stone steps',V,f,M['stone'],False))
    # --- sand piled up against the walls: ramp on the windward side, two tails behind, never on a road, in a yard or on a path
    from collections import defaultdict
    V=[];f=[];bl=lambda A_,x,y:A_[np.clip(((y+N*S/2)/S).astype(int),0,N-1),np.clip(((x+N*S/2)/S).astype(int),0,N-1)]
    Lp=np.concatenate(lanes) if lanes else np.zeros((1,2))-9999.;Rd=np.array([(ax[c],ax[r]) for r,c in np.argwhere(R)]);from mathutils import kdtree
    def kd(Pn):
        t=kdtree.KDTree(len(Pn));[t.insert((*p,0),i) for i,p in enumerate(Pn)];t.balance();return t
    kr,kl=kd(Rd),kd(Lp);sw=lambda v:np.clip(v,0,1)**2*(3-2*np.clip(v,0,1))
    for k,(nm,m,l,h) in enumerate(H):
        sc=np.linalg.norm(m[:3,:3],axis=0);ci=m[:2,3];E=[m[:2,0]/np.linalg.norm(m[:2,0]),m[:2,1]/np.linalg.norm(m[:2,1])];yb=(-5.9 if nm.startswith(('Artisan','Store')) else -4.)/1.5;hx0,hx1,hy0,hy1=l[0]*sc[0]+1.1,h[0]*sc[0]-1.1,yb*sc[1],h[1]*sc[1]-1.3;g=np.arange(-14.4,14.5,1.8);xs=np.arange(hx0-14.4,hx1+14.5,1.8);ys=np.arange(hy0-9,hy1+14.5,1.8);U,W=np.meshgrid(xs,ys)
        dx=np.maximum(np.maximum(hx0-U,U-hx1),0);dy=np.maximum(np.maximum(hy0-W,W-hy1),0);dd=np.hypot(dx,dy);ins=np.minimum(np.minimum(U-hx0,hx1-U),np.minimum(W-hy0,hy1-W));ox=np.where(U<hx0,-dx,dx);oy=np.where(W<hy0,-dy,dy);wd=np.array([E[0]@WIND,E[1]@WIND]);cs=-(ox*wd[0]+oy*wd[1])/np.maximum(dd,.01)
        px=ci[0]+U*E[0][0]+W*E[1][0];py=ci[1]+U*E[0][1]+W*E[1][1];nz=.5+.5*np.sin(px*.23+1.7*np.sin(py*.11+k))*np.cos(py*.19+k*1.3);t=np.where(cs>0,1.45*cs*np.clip(1-dd/9.5,0,1)**1.8,.85*np.maximum(-cs,0)**1.5*np.clip(1-dd/13.,0,1)**1.6)*(.55+.75*nz)+.22*np.clip(1-dd/3.,0,1)
        t=np.where(ins>0,t.max()*0+np.where(cs>0,.9,.5),t);fr=sw((W-hy0-1.)/3.);t=t*np.where(ins>0,1.,fr)-.10          # nothing in front of the doors
        cl=np.array([[min(kr.find((a_,b_,0))[2]-2.6,kl.find((a_,b_,0))[2]-2.4) for a_,b_ in zip(ra,rb)] for ra,rb in zip(px,py)]);t=np.where(cl<3.,(t+.10)*sw(cl/3.)-.10,t)
        for q,(lx,ly,s2) in enumerate(J):
            if q==k or np.hypot(*(H[q][1][:2,3]-ci))>75:continue
            iq=np.linalg.inv(H[q][1]);ax_=iq[0,0]*px+iq[0,1]*py+iq[0,3];ay_=iq[1,0]*px+iq[1,1]*py+iq[1,3];t=np.where((ax_>H[q][2][0]-1)&(ax_<H[q][3][0]+1)&(ay_>H[q][2][1]-1)&(ay_<H[q][3][1]+1),-.10,t)
        t=np.where(t<.14,t-(.14-t)*3.,t);t=np.maximum(t,-.6);z=np.array([[gz(a_,b_) for a_,b_ in zip(ra,rb)] for ra,rb in zip(px,py)])+t;keep=(t>0.)&(ins<1.9);b=len(V);nx=len(xs);V+=list(zip(px.ravel(),py.ravel(),z.ravel()));pos=E[0][0]*E[1][1]-E[0][1]*E[1][0]>0
        for r in range(len(ys)-1):
            for c in range(nx-1):
                if keep[r:r+2,c:c+2].any() and ins[r:r+2,c:c+2].min()<1.9:q=(b+r*nx+c,b+r*nx+c+1,b+(r+1)*nx+c+1,b+(r+1)*nx+c);f.append(q if pos else q[::-1])
    # --- four long low walls on the windward side of the groups of houses, sand caught in front of them, a gap wherever a footpath goes through
    WV=[];WF=[];done=[];occ=Bg|R;cell=lambda p:(int((p[1]+N*S/2)/S),int((p[0]+N*S/2)/S))
    def clear(p,g):
        r,c=cell(p);k=int(g/S)
        return k<=r<N-k and k<=c<N-k and not occ[r-k:r+k+1,c-k:c+k+1].any() and kl.find((*p,0))[2]>g and kr.find((*p,0))[2]>g
    for w_,C in enumerate(LINES):
        C=np.array(C,float);Q=np.r_[[2*C[0]-C[1]],C,[2*C[-1]-C[-2]]];L=[]
        for i in range(1,len(Q)-2):
            for u in np.linspace(0,1,24,endpoint=False):a,b_,c,d=Q[i-1:i+3];L.append(.5*(2*b_+(c-a)*u+(2*a-5*b_+4*c-d)*u*u+(3*b_-a-3*c+d)*u**3))
        L=np.array(L+[C[-1]]);s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(L,axis=0),axis=1))];u=np.arange(0,s[-1],1.5);L=np.c_[np.interp(u,s,L[:,0]),np.interp(u,s,L[:,1])];ok=[clear(p,3.4) for p in L];runs=[];i=0
        while i<len(L):
            j=i
            while j<len(L) and ok[j]:j+=1
            if j-i>=14:runs.append((i,j))
            i=max(j,i+1)
        for i0,i1 in runs:
            P_=L[i0:i1];n=len(P_);tg=np.gradient(P_,axis=0);tg/=np.linalg.norm(tg,axis=1)[:,None];nn=np.c_[-tg[:,1],tg[:,0]]
            if (nn.mean(0)@WIND)>0:nn=-nn          # nn looks into the wind
            b=len(WV);done.append((P_[0].round().tolist(),P_[-1].round().tolist(),round(n*1.5)))
            for i,p in enumerate(P_):
                e=min(1.,min(i,n-1-i)*1.5/5.);hh=2.3+.12*math.sin(i*.09);hz_=.6+(hh-.6)*(e*e*(3-2*e));z=gz(*p)
                for o,v in((-.80,-.7),(-.48,hz_),(-.56,hz_+.02),(-.50,hz_+.24),(.50,hz_+.24),(.56,hz_+.02),(.48,hz_),(.80,-.7)):WV.append((*(p+nn[i]*o),z+v))
            for i in range(n-1):
                for j in range(7):WF.append((b+i*8+j,b+i*8+j+1,b+i*8+j+9,b+i*8+j+8))
            WF+=[tuple(b+j for j in range(8))[::-1],tuple(b+(n-1)*8+j for j in range(8))]
            ds=np.r_[-.3,.6,1.6,2.8,4.2,5.8,7.6,9.6,11.6,13.6];b=len(V)
            for i,p in enumerate(P_):
                e=min(1.,min(i,n-1-i)*1.5/9.);e=e*e*(3-2*e)
                for d_ in ds:
                    q=p+nn[i]*d_;tt=1.75*e*(1-min(max(d_,0)/13.,1))**1.8*(.72+.28*math.sin(i*.16+w_)*math.cos(i*.057))
                    tt=tt if tt>=.14 else max(tt-(.14-tt)*3,-.6);r,c=cell(q);tt=-.6 if occ[r,c] or kl.find((*q,0))[2]<2.2 else tt;V.append((*q,gz(*q)+tt))
            for i in range(n-1):
                for j in range(len(ds)-1):
                    q=(b+i*len(ds)+j,b+i*len(ds)+j+1,b+(i+1)*len(ds)+j+1,b+(i+1)*len(ds)+j);A3=np.array([V[x] for x in q[:3]]);f.append(tuple(q) if np.cross(A3[1]-A3[0],A3[2]-A3[0])[2]>0 else tuple(q[::-1]))
    if WF:
        o=mesh(col,root,'Settlement ground | sand walls',WV,WF,M['wall'],False);bm=bmesh.new();bm.from_mesh(o.data);bmesh.ops.recalc_face_normals(bm,faces=bm.faces);bm.to_mesh(o.data);bm.free();out.append(o)
    log['sand walls']=done
    us=np.unique(np.array(f));mp=np.full(len(V),-1);mp[us]=np.arange(len(us));V=np.array(V)[us];f=[tuple(int(mp[i]) for i in q) for q in f];out.append(mesh(col,root,'Settlement ground | sand against the walls',V,f,M['sand'],True))
    log.update(forecourts=nF,footpaths=len(lanes),steps=len(steps),faces=[len(o.data.polygons) for o in out]);return out
