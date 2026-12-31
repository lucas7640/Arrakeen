# Hayt's new uniform, sharper cut (Lucas, 2026-12-30): original chest shield, square vent panels, clean collar, real shirt cuffs.
# apply() once per file, after wardrobe.apply('new'), shoulders and greens. Old meshes stay in the file; replaced parts go to the hidden collection 'Hayt | new uniform, first cut'.
# Metres, figure space: x to his left, y to his back, z up.
import bpy,bmesh,numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from mathutils.kdtree import KDTree
D=bpy.data;S={}
smooth=lambda x,a,b:(lambda t:t*t*(3-2*t))(np.clip((np.asarray(x,float)-a)/(b-a),0,1))
def unit(v):v=np.asarray(v,float);return v/np.maximum(np.linalg.norm(v,axis=-1,keepdims=True),1e-12)
def mtx(o):                                                       # hidden parts have no fresh world matrix, so by hand
    assert o.parent==S['rig'],o.name;return np.array(o.matrix_parent_inverse@o.matrix_basis)
def getP(o):
    v=np.empty(len(o.data.vertices)*3,'f');o.data.vertices.foreach_get('co',v);M=mtx(o);return (v.reshape(-1,3).astype(float)@M[:3,:3].T+M[:3,3])*1.5
def setP(o,p):
    M=np.linalg.inv(mtx(o));o.data.vertices.foreach_set('co',((p/1.5)@M[:3,:3].T+M[:3,3]).astype('f').ravel());o.data.update()
def own(o,tag=' | sharper cut'):
    o.data.use_fake_user=True;o.data=o.data.copy();o.data.name=o.name+tag
def tree(p,o):return BVHTree.FromPolygons([tuple(x) for x in p],[tuple(q.vertices) for q in o.data.polygons])
def weights(o):
    n=len(o.data.vertices);G=[g.name for g in o.vertex_groups];W=np.zeros((n,len(G)),'f')
    for v in o.data.vertices:
        for g in v.groups:W[v.index,g.group]=g.weight
    return G,W
def finish(o,src,srcp=None,WG=None):
    """hang a part on the skeleton with the weights of the nearest points of src"""
    G,W=WG or weights(src);q=getP(o);p=srcp if srcp is not None else getP(src);t=KDTree(len(p))
    for i,x in enumerate(p):t.insert(x,i)
    t.balance();w=np.zeros((len(q),len(G)))
    for i,x in enumerate(q):
        for c,j,d in t.find_n(x,4):w[i]+=W[j]/(d+.0005)
    w/=np.maximum(w.sum(1,keepdims=True),1e-9);setw(o,G,w);hang(o)
def setw(o,G,w):
    o.vertex_groups.clear()
    for k,g in enumerate(G):
        idx=np.where(w[:,k]>.002)[0]
        if len(idx):
            vg=o.vertex_groups.new(name=g)
            for i in idx:vg.add([int(i)],float(w[i,k]),'REPLACE')
def hang(o):
    if o.name not in S['col'].objects:
        for c in list(o.users_collection):c.objects.unlink(o)
        S['col'].objects.link(o)
    o.parent=S['rig'];o.matrix_parent_inverse.identity();o.matrix_basis.identity()
    if not any(m.type=='ARMATURE' for m in o.modifiers):m=o.modifiers.new('joints','ARMATURE');m.object=S['rig']
    a=S['coat'].animation_data
    if a and a.action:o.animation_data_create();o.animation_data.action=a.action;o.animation_data.action_slot=a.action_slot
def make(name,v,f,mats,smoothed=True,mi=None):
    me=D.meshes.new(name);me.from_pydata([tuple(x) for x in np.asarray(v)/1.5],[],[tuple(map(int,q)) for q in f]);o=D.objects.new(name,me);S['col'].objects.link(o);o.parent=S['rig'];o.matrix_parent_inverse.identity();o.matrix_basis.identity()
    for m in mats:me.materials.append(m)
    me.polygons.foreach_set('use_smooth',np.full(len(f),smoothed))
    if mi is not None:me.polygons.foreach_set('material_index',np.asarray(mi,'i'))
    me.update();return o
def retire(*names):
    c=D.collections.get('Hayt | new uniform, first cut')
    if not c:c=D.collections.new('Hayt | new uniform, first cut');S['home'].children.link(c);c.hide_render=c.hide_viewport=True
    for n in names:
        o=S['part'](n)
        if o is None:print('CUT not found',n);continue
        S['col'].objects.unlink(o);c.objects.link(o)
def dup(o,name):
    q=o.copy();q.data=o.data.copy();q.name=name;q.data.name=name
    for c in list(q.users_collection):c.objects.unlink(q)
    S['col'].objects.link(q);hang(q);return q
def arc(v,closed=False):
    d=np.linalg.norm(np.diff(v,axis=0),axis=1);return np.r_[0,np.cumsum(d)]
def resample(v,n):
    a=arc(v);t=np.linspace(0,a[-1],n);return np.stack([np.interp(t,a,v[:,i]) for i in range(3)],1)
def tube(path,r,n=8,closed=False,flat=None,N=None):
    """round cord along path; flat=(across, up) with N gives a flat oval that lies on the cloth"""
    p=np.asarray(path,float);m=len(p);T=unit(np.gradient(p,axis=0)) if not closed else unit(np.roll(p,-1,0)-np.roll(p,1,0))
    if N is None:N=np.tile([0,0,1.],(m,1));N[np.abs((N*T).sum(1))>.95]=[1.,0,0]
    N=unit(N-T*(N*T).sum(1)[:,None]);B=np.cross(T,N);a=np.linspace(0,2*np.pi,n,endpoint=False);ra,rb=flat or (r,r);v=(p[:,None]+B[:,None]*(np.cos(a)*ra)[None,:,None]+N[:,None]*(np.sin(a)*rb)[None,:,None]).reshape(-1,3);f=[]
    for i in range(m if closed else m-1):
        j=(i+1)%m
        for k in range(n):f.append((i*n+k,i*n+(k+1)%n,j*n+(k+1)%n,j*n+k))
    if not closed:f+=[tuple(range(n))[::-1],tuple((m-1)*n+k for k in range(n))]
    return v,f
def join(parts):
    V,F,n=[],[],0
    for v,f in parts:V.append(np.asarray(v));F+=[tuple(i+n for i in q) for q in f];n+=len(v)
    return np.concatenate(V),F
def stitches(path,N,length=.0024,gap=.0014,r=.00033):
    a=arc(path);n=int(a[-1]/(length+gap));out=[]
    for i in range(n):
        t=np.linspace(i*(length+gap)+gap/2,i*(length+gap)+gap/2+length,4);p=np.stack([np.interp(t,a,path[:,k]) for k in range(3)],1);q=unit(np.stack([np.interp(t,a,N[:,k]) for k in range(3)],1));h=np.array([-.6,.7,.7,-.6])*r;out.append(tube(p+q*h[:,None],r,5,N=q))
    return out
def plain(name,col,rough=.8,spec=.25,metal=0,sheen=0):
    m=D.materials.get(name) or D.materials.new(name);m.use_nodes=True;b=next(q for q in m.node_tree.nodes if q.type=='BSDF_PRINCIPLED');b.inputs['Base Color'].default_value=(*col,1);b.inputs['Roughness'].default_value=rough;b.inputs['Specular IOR Level'].default_value=spec;b.inputs['Metallic'].default_value=metal;b.inputs['Sheen Weight'].default_value=sheen;return m
# ------------------------------------------------------------------ 1. straighter waist
def torso():
    o=S['coat'];own(o);p=getP(o);G,W=weights(o);S['WG']=(G,W);arm=W[:,[i for i,g in enumerate(G) if g.startswith(('upperarm','lowerarm','hand','index','middle','ring','pinky','thumb'))]].sum(1);S['arm']=arm;T=(arm<.3)
    zz=np.arange(1.17,1.46,.01);hw=np.array([np.abs(p[T&(abs(p[:,2]-z)<.005),0]).max() for z in zz]);line=np.interp(zz,[1.17,1.19,1.42,1.46],[.156,.1585,.184,.178]);dx=np.clip(line-hw,0,.013);dx=np.convolve(np.pad(dx,3,'edge'),np.hanning(9)[1:-1]/np.hanning(9)[1:-1].sum(),'valid')*smooth(zz,1.185,1.215)*(1-smooth(zz,1.38,1.42))
    print('CUT waist, half width mm before',(hw*1000).round()[::3],'added',(dx*1000).round(1)[::3]);h=np.interp(p[:,2],zz,hw);d=np.interp(p[:,2],zz,dx,0,0);p[:,0]+=np.where(T,np.sign(p[:,0])*d*smooth(np.abs(p[:,0])/h,.35,.95),0);p=drape(calm(o,p,T),T);setP(o,p);S['p']=p
    me=o.data;k=(T&(p[:,1]<.02)&(p[:,2]<1.60)&(p[:,2]>1.0))|((np.abs(p[:,0])<.182)&(p[:,1]<.02)&(p[:,2]>1.36)&(p[:,2]<1.62))                       # the curved darts in front go
    for n in('seam','seam2','seam3','seam4'):
        a=me.attributes[n].data;x=np.empty(len(a),'f');a.foreach_get('value',x);x[k]=5.
        if n=='seam2':x[(arm>.3)&(np.abs(p[:,0])>.17)]=5.                                      # the outer sleeve seam broke up into a jagged dark line
        a.foreach_set('value',x)
def calm(o,p,T):
    """the small crackle in the cloth over the chest goes, the big shapes stay"""
    x,y,z=p.T;return ease(o,p,(T&(y<.02))*smooth(z,1.383,1.400)*(1-smooth(z,1.585,1.605))*(1-smooth(np.abs(x),.172,.196)))
def ease(o,p,w,turns=24):
    E=np.array([e.vertices[:] for e in o.data.edges]);k=(w[E]>0).any(1);E=E[k];d=np.maximum(np.bincount(E.ravel(),minlength=len(p)),1)[:,None];q=p.copy();n=len(p)
    for i in range(turns):
        a=np.stack([np.bincount(E[:,0],q[E[:,1],c],n)+np.bincount(E[:,1],q[E[:,0],c],n) for c in range(3)],1)/d;q=q+(a-q)*(w*(.55 if i%2==0 else -.565))[:,None]
    print('CUT cloth calmed',o.name,'largest move mm',round(np.linalg.norm(q-p,axis=1).max()*1000,2));return q
def drape(p,T):
    """soft folds a real coat gets: a fan from each armpit over the chest, and a little fullness above the belt; none near the square vents"""
    x,y,z=p.T;out=unit(np.c_[x,y+.03,0*x]);h=np.zeros(len(p));fr=T&(y<.0)
    for sg,ph in((1,.4),(-1,2.1)):
        dx=.196-x*sg;dz=z-1.442;r=np.hypot(dx,dz);a=np.arctan2(dz,dx);w=smooth(r,.020,.045)*(1-smooth(r,.070,.135))*smooth(x*sg,.030,.060)*smooth(z,1.388,1.402)*(1-smooth(a,.55,.85));h+=w*.0013*(np.sin(a*9.5+ph)+.45*np.sin(a*17+ph*2.3+r*30))
    w=(1-smooth(np.abs(x),.070,.102))*(1-smooth(z,1.205,1.262))*smooth(z,1.150,1.180);h+=w*.0011*(np.sin((z*1.0+x*.28)*2*np.pi/.031+1.1)+.4*np.sin((z*.9-x*.45)*2*np.pi/.021))
    return p+out*(h*fr)[:,None]
def relaxw(o,it=60,mask=None):
    """even weights along a part, so thin lines on it stay smooth when he moves"""
    G,w=weights(o);w=w.astype(float);w0=w.copy();E=np.array([e.vertices[:] for e in o.data.edges]);d=np.maximum(np.bincount(E.ravel(),minlength=len(w)),1)[:,None]
    for _ in range(it):
        a=np.zeros_like(w)
        for k in range(w.shape[1]):a[:,k]=np.bincount(E[:,0],w[E[:,1],k],len(w))+np.bincount(E[:,1],w[E[:,0],k],len(w))
        w=.5*w+.5*a/d
    if mask is not None:w=w0+(w-w0)*np.asarray(mask)[:,None]
    w/=np.maximum(w.sum(1,keepdims=True),1e-9);setw(o,G,w)
def weave():
    """finer weave: about one millimetre instead of two, and shallower"""
    for m in D.materials:
        if not m.use_nodes:continue
        for v0,k,d in((3383.25366,1.9,.00005),(3926.99072,1.6,.00006)):
            q=[i for n in m.node_tree.nodes if n.type=='MATH' and n.operation=='MULTIPLY' for i in n.inputs if not i.is_linked and abs(i.default_value-v0)<.5]
            if not q:continue
            for i in q:i.default_value=v0*k
            b=[n for n in m.node_tree.nodes if n.type=='BUMP'][-1];b=next((n for n in m.node_tree.nodes if n.type=='BUMP' and any(l.to_node.type=='BSDF_PRINCIPLED' for l in n.outputs[0].links)),b);print('WEAVE',m.name,len(q),b.name,b.inputs['Distance'].default_value);b.inputs['Distance'].default_value=d
# ------------------------------------------------------------------ 2. the original front
def shield():
    old=D.objects['Hayt | coat'];p0=getP(old);p1=S['p'];B=tree(p0,old);tri=[tuple(q.vertices) for q in old.data.polygons];n0=np.empty(len(p0)*3,'f');old.data.vertices.foreach_get('normal',n0);n0=n0.reshape(-1,3);S['coat'].data.update();n1=np.empty(len(p1)*3,'f');S['coat'].data.vertices.foreach_get('normal',n1);n1=n1.reshape(-1,3)
    def carry(q,lift=0.):
        out=np.empty_like(q)
        for i,x in enumerate(q):
            l,n,f,d=B.find_nearest(tuple(x));vs=list(tri[f]);w=1/(np.linalg.norm(p0[vs]-np.array(l),axis=1)+1e-5);w/=w.sum();a=(p0[vs]*w[:,None]).sum(0);out[i]=x+(p1[vs]*w[:,None]).sum(0)-a
        return out
    S['carry']=carry
    names=(('Hayt | yoke.001','Hayt | chest shield'),('Hayt | yoke edge.001','Hayt | chest shield edge'),('Hayt | coat piping.001','Hayt | front piping'),('Hayt | chest disc 1','Hayt | shield button 1'),('Hayt | chest disc -1','Hayt | shield button -1'))
    B1=outer(p1,S['coat']);Q={}
    for n,m in names:
        o=dup(D.objects[n],m);Q[m]=(o,carry(getP(o)))
    y=Q['Hayt | chest shield'][1];dist=lambda q:np.array([(lambda r:(np.array(x)-np.array(r[0]))@np.array(r[1]))(B1.find_nearest(tuple(x))) for x in q])
    # how far the underside of the shield stands off the coat, as an even field over the front; that much it goes back
    d=dist(y);gx,gz=np.meshgrid(np.linspace(-.17,.17,35),np.linspace(1.30,1.63,34),indexing='ij');lo=np.full(gx.shape,np.nan)
    for i in np.ndindex(gx.shape):
        k=(np.abs(y[:,0]-gx[i])<.009)&(np.abs(y[:,2]-gz[i])<.009)
        if k.sum()>5:lo[i]=np.quantile(d[k],.03)
    ok=~np.isnan(lo);print('CUT shield stood off by mm',np.percentile(lo[ok]*1000,[0,10,50,90,100]).round(1));P0=np.c_[gx[ok],gz[ok]];L0=lo[ok]-.0012
    def field(q):
        w=np.exp(-((q[:,None,0]-P0[None,:,0])**2+(q[:,None,2]-P0[None,:,1])**2)/(2*.022**2))+1e-12;return (w*L0).sum(1)/w.sum(1)
    nn=n1.copy();E=np.array([e.vertices[:] for e in S['coat'].data.edges])
    for _ in range(60):
        a=nn.copy();np.add.at(a,E[:,0],nn[E[:,1]]);np.add.at(a,E[:,1],nn[E[:,0]]);nn=unit(a)
    front=np.where((p1[:,1]<0)&(p1[:,2]>1.15)&(np.abs(p1[:,0])<.2)&(n1[:,1]<.3))[0];K=KDTree(len(front))
    for i,j in enumerate(front):K.insert(p1[j],int(j))
    K.balance()
    # the neckline keeps its place against the original collar, which comes with it (Lucas: "this collar is perfect")
    cv=getP(D.objects['Hayt | standing collar.001']);KC=KDTree(len(cv))
    for i,x in enumerate(cv):KC.insert(x,i)
    KC.balance();byc=lambda q:1-smooth([KC.find(x)[2] for x in q],.010,.040)[:,None];raw={}
    for m,(o,q) in Q.items():
        if 'piping' in m:q[:,0]-=.010*smooth(q[:,2],1.19,1.365);setP(o,q);continue
        raw[m]=getP(o).copy();r=np.empty_like(q);f=np.concatenate([field(x) for x in np.array_split(q,max(1,len(q)//4000))])
        for i,x in enumerate(q):r[i]=x-nn[K.find(x)[1]]*f[i]
        Q[m]=(o,r)
    # where an edge would sink into the coat it comes out again
    e=Q['Hayt | chest shield edge'][1];sh=lambda:Q['Hayt | chest shield'][1];rimK=KDTree(len(e))
    for i,x in enumerate(e):rimK.insert(x,i)
    rimK.balance();rim=np.where([rimK.find(x)[2]<.022 for x in sh()])[0];pick=rim[::40]
    for turn in range(3):
        d=dist(e);P2=e[::3];low=np.array([d[np.linalg.norm(e-x,axis=1)<.006].min() for x in P2]);print('CUT gold edge deepest in the coat mm',(d.min()*1000).round(1));need=np.clip(.0004-low,0,.012)
        y3=sh()[rim];d3=dist(y3);P3=sh()[pick];top=np.array([d3[((y3-x)**2).sum(1)<.005**2].max() for x in P3]);print('CUT shield rim lowest top mm',(top.min()*1000).round(1));need=np.r_[need,np.clip(.0034-top,0,.012)];P2=np.r_[P2,P3]
        for m,(o,r) in Q.items():
            if 'piping' in m:continue
            out=np.empty_like(r)
            for a in range(0,len(r),4000):
                x=r[a:a+4000];w=np.exp(-((x[:,None]-P2[None])**2).sum(2)/(2*.009**2));f=(w*need).sum(1)/np.maximum(w.sum(1),.35);out[a:a+4000]=x+np.array([nn[K.find(y_)[1]] for y_ in x])*f[:,None]
            Q[m]=(o,out)
        e=Q['Hayt | chest shield edge'][1]
    for m,(o,r) in Q.items():
        if 'piping' in m:continue
        q=getP(o)
        if 'button' in m:r=q+np.median(r-q,0)+np.array([0,-.0025,0])
        else:c_=byc(raw[m]);S.setdefault('byc',{})[m]=c_;r=r*(1-c_)+raw[m]*c_
        setP(o,r)
        print('CUT',m,'set back mm',np.linalg.norm(r-q,axis=1).mean().round(4)*1000)
    # towards the arms the shield follows the shirt under it, so the shirt never comes through when an arm swings
    Gc,Wc=S['WG'];ft=np.where((p1[:,1]<.03)&(p1[:,2]>1.3)&(p1[:,2]<1.68)&(np.abs(p1[:,0])<.2)&((n1*(p1-np.array([0,-.03,0]))*[1,1,0]).sum(1)>0))[0];Kc=KDTree(len(ft))
    for i,j in enumerate(ft):Kc.insert(p1[j],int(j))
    Kc.balance()
    for m,(o,_) in Q.items():
        if 'piping' in m:continue
        q=getP(o);g0,w0=weights(o);names_=list(dict.fromkeys(g0+Gc));a=np.zeros((len(q),len(names_)));a[:,[names_.index(g) for g in g0]]=w0;b=np.zeros_like(a);ic=[names_.index(g) for g in Gc]
        for i,x in enumerate(q):
            h_=Kc.find_n(x,6);ws=np.array([1/(d+.002) for _,_,d in h_]);b[i,ic]=(Wc[[j for _,j,_ in h_]]*ws[:,None]).sum(0)/ws.sum()
        t_=smooth(np.abs(q[:,0]),.095,.140)[:,None]
        if m in S['byc']:t_=t_*(1-S['byc'][m])
        w=a*(1-t_)+b*t_
        if 'button' in m:w[:]=w.mean(0)
        setw(o,names_,w)
    retire('Hayt | chest disc 1','Hayt | chest disc -1','Hybrid | Gold chest seam 1','Hybrid | Gold chest seam -1')
def outer(p,o):
    """only the outside of the shirt, without its lining"""
    F=[tuple(q.vertices) for q in o.data.polygons];a=np.array([f[:3] for f in F]);n=np.cross(p[a[:,1]]-p[a[:,0]],p[a[:,2]]-p[a[:,0]]);c=p[a[:,0]];k=(n[:,0]*c[:,0]+n[:,1]*(c[:,1]+.03))>0;return BVHTree.FromPolygons([tuple(x) for x in p],[f for f,x in zip(F,k) if x])
def grid(o):
    """collar points as columns (along the neck) x rows (from the lower edge up)"""
    p=getP(o);f=o.data.polygons[0].vertices[:];st=min(x for x in(abs(a-b) for a in f for b in f) if x>1)+1;g=p.reshape(-1,st,3)
    if g.shape[0]<g.shape[1]:g=g.transpose(1,0,2)
    if g[len(g)//2,0,2]>g[len(g)//2,-1,2]:g=g[:,::-1]
    return g
def neck():
    """height of the collar's lower edge over the front, as a function of x"""
    e=grid(S['part']('Hayt | standing collar'))[:,0];e=e[e[:,1]<-.02];e=e[np.argsort(e[:,0])];print('CUT collar lower edge, front',(e[::12]*1000).round().tolist());return lambda x:np.interp(x,e[:,0],e[:,2])
def tuck(o,r,nn,K,p1,zc,gold):
    """the shield gets thin towards the collar and slips under it; what would lie deep under the collar goes"""
    j=np.array([K.find(x)[1] for x in r]);h=((r-p1[j])*nn[j]).sum(1);z=zc(r[:,0]);k=smooth(z-r[:,2],-.001,.011);r=r-nn[j]*((h-.0004)*(1-k)*(h>.0004)*.93)[:,None]
    if not gold:                                                                     # the thick rolled neckline would crumple there: pressed smooth
        E=np.array([e.vertices[:] for e in o.data.edges]);dg=np.bincount(E.ravel(),minlength=len(r))[:,None];w=smooth(r[:,2]-z,-.034,-.017)[:,None]
        for _ in range(200):a=np.zeros_like(r);np.add.at(a,E[:,0],r[E[:,1]]);np.add.at(a,E[:,1],r[E[:,0]]);r=r+(a/dg-r)*w*.6
        z=zc(r[:,0])
    setP(o,r);bm=bmesh.new();bm.from_mesh(o.data);bm.verts.ensure_lookup_table();lim=.001 if gold else .005
    bmesh.ops.delete(bm,geom=[bm.verts[int(i)] for i in np.where(r[:,2]>z+lim)[0]],context='VERTS');bm.to_mesh(o.data);bm.free()
def settle():
    """the shield keeps an even distance from the coat"""
    B=tree(S['p'],S['coat']);y=D.objects['Hayt | chest shield'];q=getP(y);d=np.array([(lambda r:(np.array(x)-np.array(r[0]))@np.array(r[1]))(B.find_nearest(tuple(x))) for x in q])*1000;print('CUT shield above the coat mm',np.percentile(d,[0,2,10,50,90,100]).round(1))
def hawk():
    o=S['part']('09i | Atreides hawk');y=S['part']('Hayt | folded front') or D.objects['Hayt | chest shield'];p=getP(o);B=tree(getP(y),y);hit=[];xy=[]
    for x in np.linspace(p[:,0].min(),p[:,0].max(),9):
        for z in np.linspace(p[:,2].min(),p[:,2].max(),7):
            l,n,i,d=B.ray_cast((x,-1,z),(0,1,0))
            if l:hit.append(l[1]);xy.append((1,x,z))
    c=np.linalg.lstsq(np.array(xy),np.array(hit),rcond=None)[0];A=np.c_[np.ones(len(p)),p[:,0],p[:,2]];k=np.linalg.lstsq(A,p[:,1],rcond=None)[0];depth=p[:,1]-A@k;own(o);p[:,1]=A@c+depth-depth.max()-.0004-max(0,(np.array(xy)@c-np.array(hit)).max());setP(o,p);finish(o,y);o.data.polygons.foreach_set('use_smooth',np.ones(len(o.data.polygons),bool));o.data.set_sharp_from_angle(angle=np.radians(24));print('CUT hawk on the shield')
# ------------------------------------------------------------------ 3. square vents
FLUSH=.0018                                                     # Lucas, 2026-12-30: no raised borders, the mesh lies level with the shirt
EDGE,ZS=.112,((1.205,1.2525),(1.2645,1.312),(1.324,1.3715))
def ventcloth():
    m=D.materials.new('Hayt | thin vent cloth');m.use_nodes=True;t=m.node_tree;N=t.nodes;L=t.links;b=next(q for q in N if q.type=='BSDF_PRINCIPLED');a=N.new('ShaderNodeAttribute');a.attribute_name='vent_mm';sx=N.new('ShaderNodeSeparateXYZ');L.new(a.outputs['Vector'],sx.inputs[0])
    def M(op,x,y=None,z=None):
        n=N.new('ShaderNodeMath');n.operation=op
        for i,v in enumerate((x,y,z)):
            if v is None:continue
            if isinstance(v,(int,float)):n.inputs[i].default_value=v
            else:L.new(v,n.inputs[i])
        return n.outputs[0]
    def hole(c):return M('SMOOTH_MIN',M('MULTIPLY',M('SUBTRACT',.29,M('ABSOLUTE',M('SUBTRACT',M('FRACT',M('DIVIDE',c,4.)),.5))),12.),1.,.1)
    h=M('MAXIMUM',M('MINIMUM',hole(sx.outputs[0]),hole(sx.outputs[1])),0.);mix=N.new('ShaderNodeMix');mix.data_type='RGBA';L.new(h,mix.inputs['Factor']);mix.inputs['A'].default_value=(.34,.225,.12,1);mix.inputs['B'].default_value=(.045,.028,.015,1);L.new(mix.outputs['Result'],b.inputs['Base Color']);bp=N.new('ShaderNodeBump');bp.inputs['Strength'].default_value=.6;bp.inputs['Distance'].default_value=.0006;L.new(M('SUBTRACT',1.,h),bp.inputs['Height']);L.new(bp.outputs[0],b.inputs['Normal']);b.inputs['Roughness'].default_value=.75;b.inputs['Specular IOR Level'].default_value=.25;return m
def vents():
    o=S['coat'];M=mtx(o);P0,WG0=S['p'].copy(),S['WG'];bm=bmesh.new();bm.from_mesh(o.data);bm.verts.ensure_lookup_table();P=S['p'];big=[];mat=ventcloth();thread=plain('Hayt | vent topstitch',(.42,.33,.22));wool=o.data.materials[0];Mi=np.linalg.inv(M);cut=lambda pt,n:(Vector(Mi[:3,:3]@(np.array(pt)/1.5)+Mi[:3,3]),Vector(Mi[:3,:3]@np.array(n,float)))
    w2=lambda v:(M[:3,:3]@np.array(v.co)+M[:3,3])*1.5
    pv,pf,puv,wv,wf,st=[],[],[],[],[],[];nP=nW=0;holes=[];skinF=set()
    for sg in(1,-1):
        near=[(q,v) for v in bm.verts for q in[w2(v)] if abs(q[1]+.03)<.012 and abs(q[2]-1.29)<.012 and .12<sg*q[0]<.185];near=[(q,v) for q,v in near if S['arm'][v.index]<.3 and v.index>=0] if sg==1 else near;seed=max(near,key=lambda a:sg*a[0][0])[1];print('CUT shell depths mm',sorted({int(sg*q[0]*1000) for q,v in near}))
        seen={seed};todo=[seed]
        while todo:
            v=todo.pop()
            for e in v.link_edges:
                u=e.other_vert(v)
                if u in seen:continue
                q=w2(u)
                if 1.19<q[2]<1.385 and sg*q[0]>.085:seen.add(u);todo.append(u)
        F={f for v in seen for f in v.link_faces};print('CUT vent side',sg,'verts',len(seen),'widest x',max(sg*w2(v)[0] for v in seen))
        def bis(F,pt,n):
            co,no=cut(pt,n);g=list(F)+list({e for f in F for e in f.edges})+list({v for f in F for v in f.verts});r=bmesh.ops.bisect_plane(bm,geom=g,dist=1e-6,plane_co=co,plane_no=no);return {x for x in r['geom'] if isinstance(x,bmesh.types.BMFace)}
        F=bis(F,(sg*EDGE,0,0),(1,0,0))
        for z in [z for a in ZS for z in a]:F=bis(F,(0,0,z),(0,0,1))
        skinF|=F
        for z0,z1 in ZS:
            box=[f for f in F if f.is_valid and (lambda c:sg*c[0]>EDGE and z0<c[2]<z1)((M[:3,:3]@np.array(f.calc_center_median())+M[:3,3])*1.5)]
            vs=list({v for f in box for v in f.verts});ix={v:i for i,v in enumerate(vs)};q=np.array([w2(v) for v in vs]);nn=unit(np.array([M[:3,:3]@np.array(v.normal) for v in vs]))
            cnt={}
            for f in box:
                for e in f.edges:cnt[e]=cnt.get(e,0)+1
            be=[e for e,c in cnt.items() if c==1];adj={}
            for e in be:
                a,b=[ix[v] for v in e.verts];adj.setdefault(a,[]).append(b);adj.setdefault(b,[]).append(a)
            assert all(len(x)==2 for x in adj.values()),('vent outline',len(adj));s0=next(iter(adj));loop=[s0,adj[s0][0]]
            while True:
                nx=[x for x in adj[loop[-1]] if x!=loop[-2]][0]
                if nx==s0:break
                loop.append(nx)
            loop=np.array(loop);assert len(loop)==len(adj)
            # the thin cloth: smoothed flat, two millimetres deeper than the shirt
            nb=[[] for _ in vs]
            for f in box:
                l=[ix[v] for v in f.verts]
                for a,b in zip(l,l[1:]+l[:1]):nb[a].append(b);nb[b].append(a)
            E=np.array([(i,j) for i,x in enumerate(nb) for j in x]);deg=np.bincount(E[:,0],minlength=len(vs))[:,None];r=q.copy();n2=nn.copy();fix=np.zeros(len(vs),bool);fix[loop]=True
            for it in range(40):a=np.zeros_like(r);np.add.at(a,E[:,0],n2[E[:,1]]);n2=unit(n2+a/deg)
            # stiff cloth: straight up and down between the lower and the upper edge, no waves
            pol=lambda x:(np.arctan2(x[:,0]*sg,-(x[:,1]+.03)),np.hypot(x[:,0],x[:,1]+.03));ga,ra=pol(q);lp=q[loop];gl,rl=ga[loop],ra[loop];edg=[]
            for zz in(z0,z1):h_=np.abs(lp[:,2]-zz)<2e-4;o_=np.argsort(gl[h_]);edg.append((gl[h_][o_],rl[h_][o_]))
            f_=(q[:,2]-z0)/(z1-z0);ruled=np.interp(ga,*edg[0])*(1-f_)+np.interp(ga,*edg[1])*f_
            for cy in(-1,1):
                h_=(np.abs(sg*lp[:,0]-EDGE)<2e-4)&((lp[:,1]+.03)*cy>0);o_=np.argsort(lp[h_][:,2]);zz,gg,dr=lp[h_][o_,2],gl[h_][o_],(rl-ruled[loop])[h_][o_];ruled+=np.interp(q[:,2],zz,dr)*np.exp(-(np.abs(ga-np.interp(q[:,2],zz,gg))*.16/.007)**2)
            r=np.where(fix[:,None],q,np.c_[np.sin(ga)*ruled*sg,-.03-np.cos(ga)*ruled,q[:,2]])
            r2=r-n2*.0024;g=np.arctan2(r[:,0]*sg,-(r[:,1]+.03));order=np.argsort(g);gs=np.linspace(g.min(),g.max(),80);rad=np.array([np.median(np.hypot(r[:,0],r[:,1]+.03)[np.abs(g-x)<.06]) for x in gs]);u=np.r_[0,np.cumsum((rad[1:]+rad[:-1])/2*np.diff(gs))]
            # fresh even cloth between the four edges (the old mesh is folded there)
            ng,nz=72,16;zz_=np.linspace(z0,z1,nz);lim=[]
            for cy in(-1,1):h_=(np.abs(sg*lp[:,0]-EDGE)<2e-4)&((lp[:,1]+.03)*cy>0);o_=np.argsort(lp[h_][:,2]);lim.append((lp[h_][o_,2],gl[h_][o_],(rl-ruled[loop])[h_][o_],h_))
            ends=[np.interp(zz_,a[0],a[1]) for a in lim];Z_=np.repeat(zz_[None],ng,0);Gg=np.linspace(ends[0],ends[1],ng);ff_=(Z_-z0)/(z1-z0);Rr=np.interp(Gg,*edg[0])*(1-ff_)+np.interp(Gg,*edg[1])*ff_
            for a in lim:
                q_=lp[a[3]];o_=np.argsort(q_[:,2]);e_=(q_[:,2]-z0)/(z1-z0);base_=np.interp(gl[a[3]],*edg[0])*(1-e_)+np.interp(gl[a[3]],*edg[1])*e_;Rr=Rr+np.interp(Z_,q_[o_,2],(rl[a[3]]-base_)[o_])*np.exp(-(np.abs(Gg-np.interp(Z_,a[0],a[1]))*.16/.007)**2)
            X_=np.stack([np.sin(Gg)*Rr*sg,-.03-np.cos(Gg)*Rr,Z_],-1);N_=unit(np.cross(np.gradient(X_,axis=0),np.gradient(X_,axis=1)));N_*=np.sign((N_*(X_-np.array([0,-.03,(z0+z1)/2]))).sum(-1).mean());X_=X_-N_*FLUSH;u_=np.concatenate([np.zeros((1,nz)),np.cumsum(np.linalg.norm(np.diff(X_,axis=0),axis=2),0)])
            puv.append(np.stack([np.repeat(u_[:,nz//2][:,None],nz,1)*1000,(Z_-z0)*1000,Z_*0],-1).reshape(-1,3));pv.append(X_.reshape(-1,3));pf+=[(nP+i*nz+j,nP+(i+1)*nz+j,nP+(i+1)*nz+j+1,nP+i*nz+j+1) for i in range(ng-1) for j in range(nz-1)];nP+=ng*nz
            # the turned edge of the shirt around it
            L=q[loop];Nn=n2[loop];on=lambda a,b:np.abs(a-b)<2e-4;I=np.zeros_like(L);I[:,0]+=np.where(on(sg*L[:,0],EDGE),sg,0);I[:,2]+=np.where(on(L[:,2],z0),1,0)+np.where(on(L[:,2],z1),-1,0);ex=(np.abs(I)>.5);corner=np.zeros(len(L),bool)
            for cy in(-1,1):
                for z in(z0,z1):h_=np.where(on(sg*L[:,0],EDGE)&((L[:,1]+.03)*cy>0))[0];corner[h_[np.argmin(np.abs(L[h_,2]-z))]]=True
            tx=np.cross(Nn,[0,0,1.]);J=np.zeros_like(L)
            xe=ex[:,0];ze=ex[:,2];a=np.array([sg,0,0.]);a=unit(a-Nn*(Nn@a)[:,None]);b=np.array([0,0,1.]);b=unit(b-Nn*(Nn@b)[:,None]);J=a*xe[:,None]+b*(I[:,2])[:,None]
            print('  box',z0,'corners',corner.sum(),'outline',len(L));prof=[(-.0003,-.0022),(-.0003,-.0003),(0.,.00003),(.0009,.00005),(.0014,-.0004)]   # (out over the shirt, up)
            ring=np.stack([L-J*c+Nn*h for c,h in prof],1);m=len(prof);wv.append(ring.reshape(-1,3));k=len(L)
            wf+=[(nW+i*m+j,nW+i*m+j+1,nW+((i+1)%k)*m+j+1,nW+((i+1)%k)*m+j) for i in range(k) for j in range(m-1)];nW+=k*m
            sp=L-J*.0052+Nn*.0002;co=np.where(corner)[0]
            for i,c in enumerate(co):
                e=co[(i+1)%len(co)];idx=np.arange(c,e+1) if e>c else np.r_[np.arange(c,k),np.arange(0,e+1)];pass                                                       # no stitching either
            holes+=box
    # the lining behind the openings goes too, a little wider than the openings
    gone=set(holes);K=BVHTree.FromPolygons([tuple(x) for x in np.concatenate(pv)],[tuple(map(int,f)) for f in pf]);lin=[]
    for f in bm.faces:
        if f in gone:continue
        c=(M[:3,:3]@np.array(f.calc_center_median())+M[:3,3])*1.5
        if not(1.195<c[2]<1.385 and .105<abs(c[0])<.19):continue
        l,n,i,d=K.find_nearest(tuple(c))
        l=np.array(l)
        if d<.0060 and f not in skinF and all(S['arm'][v.index]<.3 for v in f.verts if 0<=v.index<len(S['arm'])) and (c-l)@unit(l-np.array([0,-.03,l[2]]))<.0030:lin.append(f)
    print('CUT lining faces taken out',len(lin));bmesh.ops.delete(bm,geom=list(gone)+lin,context='FACES');bm.to_mesh(o.data);bm.free();o.data.update();S['p']=getP(o);S['WG']=weights(o);B=o
    panel=make('Hayt | square vents',np.concatenate(pv),pf,[mat]);at=panel.data.attributes.new('vent_mm','FLOAT_VECTOR','POINT');at.data.foreach_set('vector',np.concatenate(puv).astype('f').ravel())
    welt=make('Hayt | vent turned edges',np.concatenate(wv),wf,[wool])
    G,W=WG0;k=(P0[:,2]<1.42)&(P0[:,2]>1.17);keep=k&(np.abs(P0[:,0])<.2)&(W[:,[i for i,g in enumerate(G) if g.startswith(('lowerarm','upperarm','hand'))]].sum(1)<.35)
    for x in(panel,welt):finish(x,o,P0[keep],(G,W[keep]))
    rest(welt);bm=bmesh.new()
    retire('Hybrid | Bronze side panel 1','Hybrid | Bronze side panel -1','Hybrid | Pocket rim 1','Hybrid | Pocket rim -1')
def rest(o,p=None):
    """coordinates the wool weave needs"""
    me=o.data;p=getP(o) if p is None else p;me.update();n=np.empty(len(p)*3,'f');me.vertices.foreach_get('normal',n)
    for k,x in(('rest',(p/1.5).astype('f').ravel()),('rn',n)):
        a=me.attributes.get(k) or me.attributes.new(k,'FLOAT_VECTOR','POINT');a.data.foreach_set('vector',x)
    for k in('seam','seam2','seam3','seam4'):
        a=me.attributes.get(k) or me.attributes.new(k,'FLOAT','POINT');a.data.foreach_set('value',np.full(len(p),.05,'f'))
def shoulders():
    """both shoulder pieces in the skirt's pine emerald (Lucas, 2026-12-30: "sholders can be green"); SHOULDERS=brown keeps them brown"""
    import os
    if os.environ.get('SHOULDERS')=='brown':return
    import greens;made={}
    def green(m):
        """the same cloth in the skirt's dye: only the brown threads change, the dark red edge stays"""
        if m.name not in made:
            g=D.materials.get(m.name+' | pine emerald')
            if not g:
                g=m.copy();g.name=m.name+' | pine emerald';n=0
                for x in g.node_tree.nodes:
                    if x.type=='MIX_RGB' and x.name.startswith('Roasted umber'):x.inputs['Color1'].default_value=greens.DARK;x.inputs['Color2'].default_value=greens.LIGHT;n+=1
                print('SHOULDER dyed',m.name,n,[(x.name,x.type) for x in g.node_tree.nodes if x.type.startswith('MIX')])
            made[m.name]=g
        return made[m.name]
    for o in[S['coat']]+[S['part'](n+sg) for sg in('1','-1') for n in('Field | Flush shoulder ','09c | Turned shoulder hem ')]:
        if o!=S['coat']:own(o)
        for i,m in enumerate(o.data.materials):
            if m and m.name.startswith(('09n | Herringbone','09m | Fitted yoke','09j | Turned edge')) and 'pine' not in m.name:
                f=[q for q in o.data.polygons if q.material_index==i];p=getP(o);z=[p[q.vertices[0]][2] for q in f];print('SHOULDER',o.name,m.name,len(f),'height',(round(min(z),2),round(max(z),2)) if z else '');o.data.materials[i]=green(m)
PLATE=('torso','shield','settle','vents','hawk','shoulders','collar','cuffs')                        # the version with the chest shield
def apply(steps=('torso','vents','collar','fold','hawk','yokes','cuffs','buttons','lower','weave','one_green')):
    col=D.collections['Hayt | new uniform'];S.update(col=col,home=D.collections['Hayt'],rig=D.objects['Hayt 1.6.2 rig'])
    S['part']=lambda n:next((o for o in col.objects if o.name==n or (o.name.startswith(n+'.') and o.name[len(n)+1:].isdigit())),None);S['coat']=S['part']('Hayt | coat')
    import cuffs,collar,fold,yoke,lower,buttons,onegreen
    for n in steps:
        f=globals().get(n) or getattr(fold,n,None) or getattr(cuffs,n,None) or getattr(collar,n,None) or getattr(yoke,n,None) or getattr(lower,n,None) or getattr(buttons,n,None) or getattr(onegreen,n,None);print('== ',n)
        if n=='cuffs':G,W=S['WG'];S['arm2']=W[:,[i for i,g in enumerate(G) if g.startswith(('upperarm','lowerarm','hand'))]].sum(1)
        f()
    bpy.context.view_layer.update()


