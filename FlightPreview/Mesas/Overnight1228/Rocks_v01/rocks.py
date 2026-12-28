# New canyon walls for the start of the flight: layered desert stone in place of the coarse "Wadi NN | West/East" ridges (1,624 faces each).
# Every wall keeps the line, the foot and the height of the old one. All in slide metres, mesh written in units (1 unit = 1.5 m).
import bpy,bmesh,json,math,numpy as np
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from mathutils.kdtree import KDTree
D=bpy.data;U=1.5;NAMES=['Wadi 11 | West','Wadi 11 | East','Wadi 21 | West','Wadi 21 | East','Wadi 04 | West','Wadi 04 | East'];LOG=[]
def vn(x,y,k):
    """smooth value noise 0..1"""
    xi,yi=np.floor(x).astype(np.int64),np.floor(y).astype(np.int64);fx,fy=x-xi,y-yi;fx,fy=fx*fx*(3-2*fx),fy*fy*(3-2*fy)
    h=lambda a,b:((np.sin((a*127.1+b*311.7+k*74.7)%6283.185)*43758.5453)%1.)
    return (h(xi,yi)*(1-fx)+h(xi+1,yi)*fx)*(1-fy)+(h(xi,yi+1)*(1-fx)+h(xi+1,yi+1)*fx)*fy
def smooth(a,sg):
    k=np.exp(-.5*(np.arange(-3*sg,3*sg+1)/sg)**2);k/=k.sum();p=np.concatenate([2*a[:1]-a[3*sg:0:-1],a,2*a[-1:]-a[-2:-3*sg-2:-1]]);return np.convolve(p,k,'valid')
class Cells:
    """vertical joints: blocks of random width along the wall, each with its own number"""
    def __init__(s,rg,L,lo,hi):s.b=np.cumsum(rg.uniform(lo,hi,int(L/lo)+4))-hi;s.rg=rg;s.n=len(s.b)+1
    def i(s,t):return np.searchsorted(s.b,t)
    def val(s,t,lo,hi):return s.rg.uniform(lo,hi,s.n)[s.i(t)]
    def turn(s,t,a):          # slope of every block's face, so the front is not one flat plane
        i=np.clip(s.i(t),1,len(s.b)-1);return s.rg.uniform(-a,a,s.n)[s.i(t)]*(t-(s.b[i-1]+s.b[i])/2)
    def joint(s,t):i=np.clip(s.i(t),1,len(s.b)-1);return np.minimum(t-s.b[i-1],s.b[i]-t),np.where(t-s.b[i-1]<s.b[i]-t,i-1,i)
_r=np.random.default_rng(5);BEDS=[];_z=-10.
for _h,_q,_b in[(26,4,0),(9,3,0),(7,5,7),(38,6,0),(6,2.5,0),(10,3,0),(8,6,11),(31,3,0),(12,5,0),(6,3,6),(44,6,0),(9,3,0),(14,7,9),(27,4,0),(8,3,0),(36,5,0),(20,5,0)]:BEDS.append((_z,_z+_h,_z+_h+_q,_r.uniform(1.6,4.6),_b));_z+=_h+_q
def hulls(k=9):
    out=[];rg=np.random.default_rng(8)
    for i in range(k):
        bm=bmesh.new();p=rg.normal(size=(15,3));p/=np.abs(p).max(1)[:,None]**.75*np.linalg.norm(p,axis=1)[:,None]**.25;p*=[1,rg.uniform(.6,.95),rg.uniform(.42,.75)]
        for q in p:bm.verts.new(q*.5)
        r=bmesh.ops.convex_hull(bm,input=bm.verts[:]);bmesh.ops.delete(bm,geom=[v for v in bm.verts if not v.link_faces],context='VERTS');bm.verts.index_update();out.append((np.array([v.co[:] for v in bm.verts]),[tuple(v.index for v in f.verts) for f in bm.faces]));bm.free()
    return out
def shave(z,X,Y,wide=22.,up=6.):
    z=z.copy()
    for _ in range(2):
        for k in range(1,9):
            d=np.hypot(X[2*k:]-X[:-2*k],Y[2*k:]-Y[:-2*k]);m=np.maximum(z[2*k:],z[:-2*k])+up;z[k:-k]=np.where(d<wide,np.minimum(z[k:-k],m),z[k:-k])
    return z
def wall(nm,G,pts,rg):
    F0,F1=G[:,0,:2],G[:,-1,:2];C=(F0+F1)/2;s0=np.r_[0,np.cumsum(np.linalg.norm(np.diff(C,axis=0),axis=1))];L=s0[-1];ds=5.;t=np.arange(0,L,ds)
    I=lambda a,sg:smooth(np.interp(t,s0,a),sg);cx,cy=I(C[:,0],4),I(C[:,1],4);W=I(np.linalg.norm(F1-F0,axis=1)/2,3);H=np.minimum(I(G[:,:,2].max(1),3),np.interp(t,s0,G[:,:,2].max(1))+2);tx,ty=np.gradient(cx),np.gradient(cy);l=np.hypot(tx,ty);sd=np.sign(((F1-F0)@np.array([0,0])).sum()+1);nx,ny=ty/l,-tx/l
    if ((np.interp(t,s0,F1[:,0])-cx)*nx+(np.interp(t,s0,F1[:,1])-cy)*ny).sum()<0:nx,ny=-nx,-ny
    # rows: close together where the flight sees the wall from near
    if len(pts):P=pts[pts[:,3]<1000];P=P[::max(1,len(P)//500),:2] if len(P) else np.zeros((0,2))
    else:P=np.zeros((0,2))
    near=np.array([np.hypot(P[:,0]-x,P[:,1]-y).min()<150 if len(P) else False for x,y in zip(cx,cy)]);T=[0.]
    while T[-1]<L-16:T.append(T[-1]+(3.4 if near[min(int(T[-1]/ds),len(near)-1)] else 15.))
    T=np.array(T);g=lambda a:np.interp(T,t,a);x,y,w,h,nx,ny,nr=g(cx),g(cy),g(W),g(H),g(nx),g(ny),g(near.astype(float))>.5;ln=np.hypot(nx,ny);nx,ny=nx/ln,ny/ln;ux,uy=np.gradient(x,T),np.gradient(y,T);cu=np.gradient(nx,T)*ux+np.gradient(ny,T)*uy;cu=np.convolve(np.pad(cu,9,'edge'),np.ones(19)/19,'valid');sides=[];tal=[]
    for sg in(-1,1):
        ci=[0,1,2,3,4,5,6,7] if sg<0 else [14,13,12,11,10,9,8];ur=(F1-F0)/np.linalg.norm(F1-F0,axis=1)[:,None];Lo=np.stack([np.interp(T,s0,sg*((G[:,c,:2]-C)*ur).sum(1)) for c in ci],1);Zo=np.maximum.accumulate(np.stack([np.interp(T,s0,G[:,c,2]) for c in ci],1),1)
        def outer(z,Lo=Lo,Zo=Zo):
            r=Lo[:,0].copy()
            for j in range(len(ci)-1):f_=np.clip((z-Zo[:,j])/np.maximum(Zo[:,j+1]-Zo[:,j],.01),0,1);r=np.where(z>=Zo[:,j],Lo[:,j]+(Lo[:,j+1]-Lo[:,j])*f_,r)
            return r
        def under(l,Lo=Lo,Zo=Zo):          # height of the old rock at a distance l from the middle
            z=np.full(len(l),-4.)
            for j in range(len(ci)-1):f_=np.clip((Lo[:,j]-l)/np.maximum(Lo[:,j]-Lo[:,j+1],.01),0,1);z=np.where(l<=Lo[:,j],Zo[:,j]+(Zo[:,j+1]-Zo[:,j])*f_,z)
            return z
        rmax=np.where(-cu*sg>1e-5,.72/np.maximum(-cu*sg,1e-5),1e9);A=Cells(rg,L,48,120);dj,ji=A.joint(T);gul=(rg.random(A.n)<.42)[ji]*np.clip(1-dj/rg.uniform(9,19,A.n)[ji],0,1);dep=rg.uniform(14,36,A.n)[ji];bend=np.clip(1-.62*w*np.maximum(-cu*sg,0)*1.5,0,1);gul=gul*(bend>.35)*nr;hs=h*(.90+(A.val(T,-.17,.03)+.07)*bend)-gul*h*.20;hs=shave(hs,x+nx*sg*w*.55,y+ny*sg*w*.55,36.,4.);k=np.clip(hs/95,.04,1.15);oa=A.val(T,-16,2);R=[];Z=[];pr=np.full(len(T),1e9);last=w*.73;med=None;dip=5*np.sin(T*.0021+len(nm))+4*np.sin(T*.0007)
        for b,(z0,z1,z2,rec,back) in enumerate(BEDS):
            if b%3==0:M=Cells(rg,L,17,40);sh=rg.uniform(-4,4)+7*np.sin(T*.011+b);med=M.val(T+sh,-6,4.5)+M.turn(T+sh,.30)-(rg.random(M.n)<(.10 if b<3 else .24))[M.i(T+sh)]*rg.uniform(6,13);step=0. if b==0 else step
            fc=Cells(rg,L,8,24);f=fc.val(T,-1.6,1.6)+fc.turn(T,.22);z0,z1,z2=(np.maximum(v+dip*(b>0),-10.+v*.001) for v in(z0,z1,z2));q=np.clip((z0+z1)/2/np.maximum(hs,8),0,1);ro=np.minimum(outer(np.clip((z0+z1)/2,hs*.16,hs*.985)),w*.80);r=ro-.45*step+k*(oa+med+f-gul*dep*(.45+.55*q)+2.4*(vn(T*.13,z0*.1,b)-.5));r=np.minimum(np.minimum(r,rmax),ro+2.5*k);step=step+back*k*(.35+1.3*vn(T*.012,T*0+b,31));r=np.maximum(np.minimum(r,pr+1.5*k),w*.13);pr=r
            ch=np.minimum((z1-z0)*.3,1.2+3.2*vn(T*.09,T*0+b,41))          # worn upper edge
            for z,rr in((z0,r),((z0*.55+z1*.45),r+k*1.3*(vn(T*.21,T*0+b,43)-.5)),(z1-ch,r-.5*k),(z1,r-.5*k-ch*1.1*k),(z1+.01,r-(rec+ch)*k),(z2,r-(rec+ch+.7)*k)):
                over=z0>=hs;R.append(np.where(over,last,rr));Z.append(np.minimum(z,hs));last=R[-1]
        R=np.array(R).T;Z=np.array(Z).T;sides.append((R*sg,Z));cal=lambda a:np.convolve(np.pad(a,6,'edge'),np.hanning(15)[1:-1]/np.hanning(15).sum(),'valid');base=np.minimum(cal(np.minimum(outer(hs*.16),w*.80)+k*(oa-gul*dep*.45)),rmax);gul=cal(gul)
        zt=np.minimum(np.clip(hs,0,190)*(.13+.13*vn(T*.021,T*0+sg,3))+gul*hs*.13+4*k*(vn(T*.09,T*0,7)-.5),.60*(w-base+6));zt=np.maximum(cal(zt),-6);wf=np.minimum(w*1.01,rmax*1.25);fr=np.array([0,.1,.22,.36,.5,.64,.78,.9,1.]);q=wf[:,None]+(base-15*k-wf)[:,None]*fr;tz=-8+(zt[:,None]+8)*fr**1.22+np.where((fr>0)&(fr<1),1.7*k[:,None]*(vn(T[:,None]*.11,fr*9.+sg*20,11)-.5),0)
        if ROAD is not None:
            for i in range(len(T)):
                for j in range(len(fr)):
                    tz[i,j]=min(tz[i,j],-1.5+.5*max(ROAD.find((x[i]+nx[i]*sg*q[i,j],y[i]+ny[i]*sg*q[i,j],0.))[2]-20,0))
        tal.append((q*sg,tz))
    # one closed section from the left foot over the top to the right foot
    (Ra,Za),(Rb,Zb)=sides;K=np.array([.03,.08,.14,.21,.28,.36,.43,.5,.57,.64,.72,.79,.86,.92,.97]);kk=np.clip(h/95,.04,1)[:,None];q=Ra[:,-1:]+(Rb[:,-1:]-Ra[:,-1:])*K;B=Cells(rg,L,30,80);bi=B.i(T);tt=T[:,None]+0*K;la=q;big=(vn(tt*.017,la*.021,19)-.5)*26+(vn(tt*.05,la*.055,23)-.5)*9+rg.uniform(-2.5,2.5,(B.n,3))[bi][:,np.minimum((K*3).astype(int),2)];ed=np.clip(np.minimum(K,1-K)/.14,0,1);Q_=5.2;big=big*ed*(1-(1-np.minimum(np.clip(1-w*np.abs(cu),0,1),1))[:,None]*.8);st_=np.floor(big/Q_);fr_=big/Q_-st_;big=Q_*(st_+np.clip((fr_-.62)/.30,0,1))+.8*(vn(tt*.16,la*.16,29)-.5);dj2,_=B.joint(T);dj3=np.abs((la+7*np.sin(tt*.03)+400)%27-13.5);crack=np.maximum(np.clip(1-dj2[:,None]/2.6,0,1),np.clip(1-dj3/2.4,0,1)*(vn(tt*.03,la*.04,37)>.45))*ed;zz=np.minimum(Za[:,-1:]+(Zb[:,-1:]-Za[:,-1:])*K+kk*(big*np.where(nr,1.,.35)[:,None]-3.2*crack),h[:,None]*.985);zf=np.concatenate([Za[:,-1:],zz,Zb[:,-1:]],1);zz=np.minimum(zz,np.maximum(zf[:,:-2],zf[:,2:])+5);zz=np.stack([shave(zz[:,j],x+nx*q[:,j],y+ny*q[:,j],30.,4.) for j in range(len(K))],1);R=np.concatenate([Ra,q,Rb[:,::-1]],1);Z=np.concatenate([Za,zz,Zb[:,::-1]],1)
    def grid(R,Z,flip=False):
        n,m=R.shape;V=np.stack([x[:,None]+nx[:,None]*R,y[:,None]+ny[:,None]*R,Z],-1).reshape(-1,3);i,j=np.meshgrid(np.arange(n-1),np.arange(m-1),indexing='ij');a=(i*m+j).ravel();F=np.stack([a,a+1,a+m+1,a+m],1);return V,F[:,::-1] if flip else F
    out=[grid(R,Z)]+[grid(q,z,sg>0) for (q,z),sg in zip(tal,(-1,1))]
    V=[];F=[];n0=0
    for v,f in out:V.append(v);F.append(f+n0);n0+=len(v)
    V=np.concatenate(V);F=np.concatenate(F)
    if ROAD is not None:
        for i in np.where(V[:,2]>-1.5)[0]:
            d_=ROAD.find((V[i,0],V[i,1],0.))[2]
            if d_<70:V[i,2]=min(V[i,2],-1.5+3.*max(d_-18,0))
    # weld points in the same place, drop empty faces
    key,inv=np.unique(np.round(V,2),axis=0,return_inverse=True);inv=inv.ravel();F=inv[F];faces=[]
    a=np.linalg.norm(np.cross(key[F[:,2]]-key[F[:,0]],key[F[:,3]]-key[F[:,1]]),axis=1)/2
    for f,ar in zip(F.tolist(),a):
        g_=[p for i,p in enumerate(f) if p!=f[i-1]]
        if ar>.03 and len(set(g_))==len(g_)>=3:faces.append(tuple(g_))
    V=[key];n0=len(key);cnt=0;tr=BVHTree.FromPolygons(key.tolist(),faces)
    def rest(X,Y,s):          # lowest of five points under the block; None on an edge that is too steep
        z=[]
        for a_,b_ in((0,0),(.38,0),(-.38,0),(0,.38),(0,-.38)):
            r_=tr.ray_cast(Vector((X+a_*s,Y+b_*s,900)),Vector((0,0,-1)))
            if r_[0] is None:return None
            z.append(r_[0].z)
        return None if max(z)-min(z)>.75*s else min(z)*.6+z[0]*.4
    # fallen blocks on the slopes below, only where the flight comes near
    idx=np.where(nr)[0]
    for (q2,z) in tal:
        if not len(idx):break
        for _ in range(int(len(idx)*3.4/4.)):
            i=int(rg.choice(idx[1:-1]));u=float(rg.random()**1.35*.86+.03);s=float(min(2.2*(1+rg.pareto(1.6)),21.));frp=np.array([0,.1,.22,.36,.5,.64,.78,.9,1.]);la=float(np.interp(u,frp,q2[i]));zz_=float(np.interp(u,frp,z[i]))
            if zz_<-2 or h[i]<30:continue
            v,f=HU[int(rg.integers(len(HU)))];an=rg.uniform(0,6.28);ti=rg.normal(0,.22,2);c,s_=math.cos(an),math.sin(an);v=v*s*np.array([1.25,1,1]);v=v@np.array([[c,s_,0],[-s_,c,0],[0,0,1]]);v[:,2]+=v[:,0]*ti[0]+v[:,1]*ti[1];o_=float(rg.uniform(-1.6,1.6));X_,Y_=x[i]+nx[i]*la+o_*ny[i],y[i]+ny[i]*la-o_*nx[i];z_=rest(X_,Y_,s)
            if z_ is None or ROAD is not None and ROAD.find((X_,Y_,0.))[2]<32:continue
            V.append(v+[X_,Y_,z_+s*.07]);faces+=[tuple(p+n0 for p in g_) for g_ in f];n0+=len(v);cnt+=1
    m_=R.shape[1];c0=Ra.shape[1]
    for _ in range(int(len(idx)*1.1)):
        i=int(rg.choice(idx[1:-1]));j=int(rg.integers(1,len(K)-1));s=float(min(1.3*(1+rg.pareto(1.9)),8.))
        if h[i]<30:continue
        v,f=HU[int(rg.integers(len(HU)))];an=rg.uniform(0,6.28);c,s_=math.cos(an),math.sin(an);v=(v*s*np.array([1.2,1,.8]))@np.array([[c,s_,0],[-s_,c,0],[0,0,1]]);la=float(q[i,j]);X_,Y_=x[i]+nx[i]*la,y[i]+ny[i]*la;z_=rest(X_,Y_,s)
        if z_ is None:continue
        V.append(v+[X_,Y_,z_+s*.07]);faces+=[tuple(p+n0 for p in g_) for g_ in f];n0+=len(v);cnt+=1
    LOG.append((nm,round(L),len(T),int(nr.sum()),len(faces),cnt,round(float(w.max())),round(float(h.max()))));return np.concatenate(V),faces
HU=None;ROAD=None
def roads():
    """every road edge near the walls, a point at least every 12 m"""
    P=[];sl=D.objects.get('1.6.12 | World slide')
    for o in D.objects:
        if o.type!='MESH' or 'road' not in o.name.lower() or o.parent is not sl or sl is None:continue
        M=np.array(o.matrix_local);v=np.empty(len(o.data.vertices)*3,'f');o.data.vertices.foreach_get('co',v);v=(v.reshape(-1,3)@M[:3,:3].T+M[:3,3])*U;e=np.empty(len(o.data.edges)*2,'i');o.data.edges.foreach_get('vertices',e);e=e.reshape(-1,2);a,b=v[e[:,0],:2],v[e[:,1],:2];l=np.linalg.norm(b-a,axis=1);k=np.abs(a-[3000,-6000]).max(1)<9000
        for p,q,d in zip(a[k],b[k],l[k]):n=int(d//12)+1;P.append(p+(q-p)*np.arange(n)[:,None]/n)
    P=np.concatenate(P);n0=len(P);VV=[];FF=[];m=0
    for nm in NAMES:          # where the road was already hidden under the old rock it stays hidden
        o=D.objects[nm];v=np.empty(len(o.data.vertices)*3,'f');o.data.vertices.foreach_get('co',v);v=(v.reshape(-1,3)+np.array(o.location))*U;VV.append(v);FF+=[tuple(i+m for i in p.vertices) for p in o.data.polygons];m+=len(v)
    VV=np.concatenate(VV);tr=BVHTree.FromPolygons(VV.tolist(),FF);lo,hi=VV.min(0),VV.max(0);P=P[((P>lo[:2]-150)&(P<hi[:2]+150)).all(1)];hid=[(h[0] is not None and h[0].z>.6) for h in (tr.ray_cast(Vector((*p,900.)),Vector((0,0,-1))) for p in P.tolist())];P=P[~np.array(hid)];print('ROCK road points',n0,'near the walls and visible',len(P),'hidden under the old rock',sum(hid));k=KDTree(len(P));[k.insert((*p,0.),i) for i,p in enumerate(P.tolist())];k.balance();return k
def stone():
    m=D.materials['ARR19 • Bedded sandstone'].copy();m.name='Rock walls | bedded sandstone, flat grain';t=m.node_tree;N=t.nodes;L=t.links
    for n in N:
        if n.bl_idname=='ShaderNodeVectorMath' and n.name in('Vector Math.001','Vector Math.002','Vector Math.003'):print('ROCK grain',n.name,n.operation,[tuple(round(c,3) for c in i.default_value) if i.type=='VECTOR' else round(i.default_value,3) for i in n.inputs if not i.is_linked])
    v=N['Vector Math.001'];q=[i for i in v.inputs if i.type=='VECTOR' and not i.is_linked]
    if v.operation=='MULTIPLY':q[0].default_value=(.62,.62,1.45)
    b=N['Principled BSDF'];s=b.inputs['Base Color'];src=s.links[0].from_socket;pos=N['Group.001'].outputs['Position'];sx=N.new('ShaderNodeSeparateXYZ');L.new(pos,sx.inputs[0]);wa=N.new('ShaderNodeTexNoise');wa.inputs['Scale'].default_value=.006;L.new(pos,wa.inputs['Vector']);ad=N.new('ShaderNodeMath');ad.operation='MULTIPLY_ADD';L.new(wa.outputs[0],ad.inputs[0]);ad.inputs[1].default_value=14.;L.new(sx.outputs[2],ad.inputs[2]);be=N.new('ShaderNodeTexNoise');be.noise_dimensions='1D';be.inputs['Scale'].default_value=.105;be.inputs['Detail'].default_value=3.;L.new(ad.outputs[0],be.inputs['W']);mr=N.new('ShaderNodeMapRange');L.new(be.outputs[0],mr.inputs[0]);mr.inputs[1].default_value=.32;mr.inputs[2].default_value=.68;mr.inputs[3].default_value=.74;mr.inputs[4].default_value=1.16;mx=N.new('ShaderNodeMixRGB');mx.blend_type='MULTIPLY';ge=N.new('ShaderNodeNewGeometry');sn=N.new('ShaderNodeSeparateXYZ');L.new(ge.outputs['Normal'],sn.inputs[0]);fl=N.new('ShaderNodeMapRange');L.new(sn.outputs[2],fl.inputs[0]);fl.inputs[1].default_value=.45;fl.inputs[2].default_value=.85;fl.inputs[3].default_value=1.;fl.inputs[4].default_value=.12;L.new(fl.outputs[0],mx.inputs[0]);L.new(src,mx.inputs[1]);g=N.new('ShaderNodeCombineColor');[L.new(mr.outputs[0],g.inputs[i]) for i in range(3)];L.new(g.outputs[0],mx.inputs[2]);L.new(mx.outputs[0],s);return m
def build(col,root,src=None):
    global HU,ROAD;HU=hulls();ROAD=roads();MA=stone();pt=json.load(open(Path(__file__).resolve().parents[1]/'prep'/'rock_view.json'))['pts'];O=[]
    for n,nm in enumerate(NAMES):
        o=(src or D.objects)[nm];v=np.empty(len(o.data.vertices)*3,'f');o.data.vertices.foreach_get('co',v);G=(v.reshape(117,15,3)+np.array(o.location))*U;V,F=wall(nm,G.astype(float),np.array(pt.get(nm,[])),np.random.default_rng(900+n));c=V.mean(0).round();c[2]=0;me=D.meshes.new('Rock wall | '+nm);me.from_pydata(((V-c)/U).tolist(),[],F);me.materials.append(MA);me.polygons.foreach_set('use_smooth',[True]*len(me.polygons));me.set_sharp_from_angle(angle=math.radians(28));me.update();ob=D.objects.new('Rock wall | '+nm,me);ob.location=c/U;ob.parent=root;col.objects.link(ob);O.append(ob)
    return O
