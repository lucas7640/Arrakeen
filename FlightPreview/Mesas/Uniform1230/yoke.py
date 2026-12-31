# each green shoulder as one closed piece with a red edge: from the arch over the upper arm one straight line runs into the corner of the collar (Lucas, 2026-12-31, his drawn line). yoke_v10.py is the version with the scallop on the chest.
import os,bpy,numpy as np
import sharp as U,fold as FO,trim as TR
from sharp import S,D,smooth,unit
OUT=np.array([(.130,-.1090),(.146,-.1010),(.159,-.0915),(.173,-.0835),(.194,-.0765),(.223,-.067),(.249,-.051),(.264,-.037),(.273,-.0275)]);BACK=np.array([(.273,-.0275),(.258,-.0195),(.240,-.0075),(.215,.0075),(.190,.0165),(.166,.0262),(.145,.0345),(.122,.0410),(.100,.0455),(.082,.0480)])
SH=.6                                                              # looked at from above and a little from the front: a point is kept as x, u=y+SH*z and its height z
def below(T,x,u,top):
    """the uppermost cloth on this line of sight that is not above 'top' (what stands up under the collar does not count)"""
    z=1.72
    for _ in range(6):
        h=hit(T,x,u,z)
        if h!=h or h<=top:return h
        z=min(z-.0005,h-.0006)
    return np.nan
def sm2(q,w):
    k=np.hanning(w)[1:-1];k/=k.sum();return np.stack([np.convolve(np.pad(q[:,i],w//2-1,'reflect',reflect_type='odd'),k,'valid') for i in range(q.shape[1])],1)
def curve(P,n):return U.resample(np.c_[sm2(U.resample(np.c_[P,np.zeros(len(P))],200)[:,:2],41),np.zeros(200)],n)[:,:2]
def below(T,p,sh,top):
    """height of the uppermost cloth on the line of sight through p (direction 0,sh,-1) that is not above 'top' (what stands up under the collar does not count)"""
    z=1.72;l=np.hypot(1,sh)
    for _ in range(6):
        r=T.ray_cast((p[0],p[1]-sh*(z-p[2]),z),(0,sh/l,-1/l),.45)
        if not r[0]:return np.nan
        if r[0][2]<=top:return r[0][2]
        z=min(z-.0005,r[0][2]-.0006)
    return np.nan
def sm2(q,w):
    k=np.hanning(w)[1:-1];k/=k.sum();return np.stack([np.convolve(np.pad(q[:,i],w//2-1,'reflect',reflect_type='odd'),k,'valid') for i in range(q.shape[1])],1)
def curve(P,n):return U.resample(np.c_[sm2(U.resample(np.c_[P,np.zeros(len(P))],200)[:,:2],41),np.zeros(200)],n)[:,:2]
def hit(T,x,u,z):r=T.ray_cast((x,u-SH*z,z),(0,SH/np.hypot(1,SH),-1/np.hypot(1,SH)),.45);return r[0][2] if r[0] else np.nan
def even(L,Z,s,flat=False):
    """a value at every point of the sheet L from its neighbours within about s metres, measured on the cloth and not along the net, so no crease follows the net; flat=True is a plain average"""
    A=np.linalg.norm(np.cross(np.gradient(L,axis=0),np.gradient(L,axis=1)),axis=2);k=(slice(None,None,2),slice(None,None,2));p,z,a=L[k].reshape(-1,3),Z[k].ravel(),A[k].ravel()+1e-9;c,m=p.mean(0),z.mean();p=(p-c)/.05;q=(L.reshape(-1,3)-c)/.05;out=np.empty(len(q));s=s/.05
    for i in range(0,len(q),1500):
        b=q[i:i+1500];w=np.exp(-((b[:,None]-p[None])**2).sum(2)/(2*s*s))*a;w/=w.sum(1,keepdims=True)
        if flat:out[i:i+1500]=w@(z-m);continue
        mu=w@p;zm=w@(z-m);C=np.einsum('qs,si,sj->qij',w,p,p,optimize=True)-mu[:,:,None]*mu[:,None,:];r=(w*(z-m))@p-mu*zm[:,None];g=np.linalg.solve(C+np.eye(3)*.02*s*s,r[...,None])[...,0];out[i:i+1500]=zm+((b-mu)*g).sum(1)
    return out.reshape(Z.shape)+m
def outline(sg,trees):
    """front edge (straight from the collar corner to the arch, then the arch) and back edge, as points on the cloth"""
    cd=S['cord'];rear=lambda x,y:np.nanmax([(lambda r:r[0][2] if r[0] else np.nan)(T.ray_cast((x,y,float(cd[np.argmin(np.hypot(cd[:,0]-x,cd[:,1]-y)),2])+.003),(0,0,-1),.4)) for T in trees])      # behind, only the cloth below the collar's line counts
    top=lambda x,y:np.nanmax([(lambda r:r[0][2] if r[0] else np.nan)(T.ray_cast((x,y,1.70),(0,0,-1),.4)) for T in trees]);t=S['tip'][sg];o=curve(OUT,240);o=np.c_[o[:,0]*sg,o[:,1],[top(x*sg,y) for x,y in o]];o[:,2]=np.convolve(np.pad(o[:,2],8,'reflect',reflect_type='odd'),np.full(17,1/17),'valid')
    m=np.abs(o[:,0])>.150;k=np.where(m)[0][np.argmax(((o[:,2]-t[2])/np.abs(o[:,0]-t[0]))[m])];x=np.linspace(t[0],o[k,0],160);z=t[2]+(o[k,2]-t[2])*(x-t[0])/(o[k,0]-t[0]);y=np.array([np.nanmin([(lambda r:r[0][1] if r[0] else np.nan)(T.ray_cast((a,-1,b),(0,1,0),1.2)) for T in trees]) for a,b in zip(x,z)])
    y=np.convolve(np.pad(y,12,'reflect',reflect_type='odd'),np.full(25,1/25),'valid');f=np.r_[np.c_[x,y,z],o[k+1:]];f=sm2(U.resample(f,400),45);b=curve(BACK,160);b=np.c_[b[:,0]*sg,b[:,1],[rear(x_*sg,y_) for x_,y_ in b]];b[:,2]=np.convolve(np.pad(b[:,2],8,'reflect',reflect_type='odd'),np.full(17,1/17),'valid')
    b=b[np.abs(b[:,0])>.150];g=cd[(cd[:,1]>.02)&(cd[:,0]*sg>.03)];g=g[np.argmin(np.abs(g[:,0]*sg-.060))];u=np.linspace(0,1,140)[1:,None];q=(1-u)**2*b[-1,:2]+2*u*(1-u)*np.array([.104*sg,g[1]+.0006])+u*u*g[:2]                       # behind, the edge swings softly into the collar's seam, which stands a little off the coat there
    z=np.array([rear(x_,y_) for x_,y_ in q]);z=np.convolve(np.pad(z,10,'reflect',reflect_type='odd'),np.full(21,1/21),'valid');zc=np.array([cd[np.argmin(np.hypot(cd[:,0]-x_,cd[:,1]-y_)),2] for x_,y_ in q]);w=smooth(u[:,0],.22,.92);b=np.r_[b,np.c_[q,z*(1-w)+(zc-.0004)*w]];b=sm2(U.resample(b,300),45)
    print('YOKE',sg,'line touches the arch at mm',(o[k]*1000).round(),'rise deg',round(float(np.degrees(np.arctan2(o[k,2]-t[2],abs(o[k,0]-t[0])))),1));return f,b
def sewn(o):
    """the coat is sewn to the collar: within 34 mm of the collar's seam it moves with the collar"""
    from mathutils.kdtree import KDTree
    c=S['cord'];K=KDTree(len(c));[K.insert(x,i) for i,x in enumerate(c)];K.balance();d=np.array([K.find(x)[2] for x in U.getP(o)]);k=1-smooth(d,.001,.034);sp=o.vertex_groups.get('spine_03') or o.vertex_groups.new(name='spine_03');n=0
    for i in np.where(k>.002)[0]:
        i=int(i);w={g.group:g.weight for g in o.data.vertices[i].groups};s=sum(w.values()) or 1.;w={g:v/s*(1-k[i]) for g,v in w.items()};w[sp.index]=w.get(sp.index,0)+k[i];n+=1
        for g,v in w.items():o.vertex_groups[g].add([i],float(v),'REPLACE')
    print('YOKE sewn to the collar',o.name,n)
INSEAM=os.environ.get('INSEAM','red')=='red'                     # INSEAM=none: no red line where the green meets the collar
def yokes():
    coat=S['coat'];wool=coat.data.materials[0];p=U.getP(coat);bad=np.zeros(len(p),bool)
    for i,m in enumerate(coat.data.materials):                                               # the old strips become plain coat again
        if m and m.name.startswith(('09n | Herringbone','09m | Fitted yoke','09j | Turned edge')):
            for q in coat.data.polygons:
                if q.material_index==i:bad[list(q.vertices)]=True
            coat.data.materials[i]=wool
    for n in('seam','seam2','seam3','seam4'):
        a=coat.data.attributes[n].data;x=np.empty(len(a),'f');a.foreach_get('value',x);x[bad]=5.;a.foreach_set('value',x)
    green=FO.cloth('Hayt | pine emerald wool',FO.GREEN).copy();green.name='Hayt | pine emerald wool, garnet rim';TR.edge_shader(green,4.6,FO.GREEN[:3]);green.node_tree.nodes['Edge dye'].inputs['Factor'].default_value=1.;red=FO.cloth('Hayt | garnet wool band',TR.GARNET);rt=U.plain('Hayt | garnet thread',(.235,.030,.045),.75,.25);Gc,Wc=U.weights(coat);C=S['part']('Hayt | original collar');Ct=U.tree(U.getP(C),C);inside=S['part']('Hayt | folded front'),S['part']('Hayt | folded front, under panel')
    for sg in(1,-1):
        fs=S['part']('Field | Flush shoulder %d'%sg);U.own(fs);fs.data.materials[0]=wool;U.rest(fs);U.retire('09c | Turned shoulder hem %d'%sg,'09c | Shoulder topstitch %d'%sg);base=[S['full']]+[U.tree(U.getP(o),o) for o in inside];fr,bk=outline(sg,base+[U.tree(U.getP(fs),fs)]);uv=lambda q:np.c_[q[:,0],q[:,1]+SH*(q[:,2]-1.6)*(1-smooth(q[:,1],-.07,-.02))]
        # what the old piece had outside the new outline goes
        import bmesh
        ol=np.r_[uv(fr),uv(bk)[1:]];nl=len(ol);ol=np.r_[ol,[[.066*sg,.030],[.055*sg,-.03],[.055*sg,-.125]]];q=U.getP(fs);xy=uv(q);x1,y1=ol[:,0],ol[:,1];x2,y2=np.roll(x1,-1),np.roll(y1,-1);ins=np.array([(((y1>y)!=(y2>y))&(x<(x2-x1)*(y-y1)/np.where(y2==y1,1e-12,y2-y1)+x1)).sum()%2 for x,y in xy]);far=np.array([np.min(np.linalg.norm(ol[:nl]-a,axis=1)) for a in xy]);cut=(ins==0)|(far<.006)
        bm=bmesh.new();bm.from_mesh(fs.data);bm.verts.ensure_lookup_table();bmesh.ops.delete(bm,geom=[bm.verts[int(i)] for i in np.where(cut)[0]],context='VERTS');bm.to_mesh(fs.data);bm.free();fs.data.update();low=[U.outer(p,coat)]+base[1:];q=q[cut];print('YOKE old rim taken off',int(cut.sum()),'no coat under it',sum(all(T.ray_cast((a[0],a[1]-.01*SH,a[2]+.01),(0,SH,-1),.06)[0] is None for T in low) for a in q[::5]),'of',len(q[::5]))
        trees=base+[U.tree(U.getP(fs),fs)]
        c=S['cord'].copy();c=c[c[:,0]*sg>.03];c=c[np.argsort(np.arctan2(c[:,0]*sg,-(c[:,1]+.044)))];a=np.where(c[:,0]*sg>.0655)[0][0];b=np.where((c[:,1]>.02)&(c[:,0]*sg<.072))[0][0];inn=U.resample(c[a:b+1],170)
        # the wedge begins where the front line comes out from under the collar's hem (seen from the front)
        cf=c[(c[:,1]<-.06)];gap=np.array([cf[np.argmin(np.hypot(cf[:,0]-x[0],cf[:,2]-x[2])),2]-x[2] for x in fr]);k=np.where((fr[:,0]*sg>.052)&(gap>.0021))[0][0];x0=fr[k,0]*sg;a=np.where(c[:,0]*sg>x0-.0015)[0][0];inn=U.resample(c[a:b+1],170);print('YOKE',sg,'wedge begins at x mm',round(x0*1000,1))
        # near the corner the coat dips away under the collar; the edge does not follow it down there but runs on straight to the collar
        y0=cf[np.argmin(np.hypot(cf[:,0]-fr[k,0],cf[:,2]-fr[k,2])),1]+.0014;t_=np.clip((fr[:,0]*sg-x0)/(.084-x0),0,1);i1=np.where(t_>=1)[0][0];f_=fr[k:].copy();yl=y0*(1-t_)+fr[i1,1]*t_;f_[:,1]=np.where(t_[k:]<1,np.minimum(f_[:,1],yl[k:]),f_[:,1]);f_=np.r_[f_[:1],sm2(f_,15)[1:]]
        n1=int(170*.53);o2=np.r_[U.resample(f_,n1),U.resample(bk,170-n1+1)[1:]];t=np.linspace(0,1,64);L=inn[:,None]*(1-t[None,:,None])+o2[:,None]*t[None,:,None];d_=np.linalg.norm(L-L[:,:1],axis=2);h=np.full(L.shape[:2],np.nan)
        sh=np.interp(np.arange(170)/169,[0,.30,.53,.75,1],[SH,SH,.1,-.25,-.35]);sh=sm2(sh[:,None],31)[:,0]                      # in front one looks from the front, behind from behind
        for i in range(170):
            for j in range(64):
                m=L[i,j,2];r=[(lambda z:z if z>m-.030-.5*d_[i,j] else np.nan)(below(T,L[i,j],sh[i],m+.0008+.0045*float(smooth(d_[i,j],0,.005))+.35*d_[i,j])) for T in trees]+[(lambda z:z if z<inn[i,2]-.0003 and z>m-.03 else np.nan)(below(Ct,L[i,j],sh[i],inn[i,2]-.0003))];r=[v-m for v in r if v==v]
                h[i,j]=max(r) if r else np.nan
        print('YOKE',sg,'missed',int(np.isnan(h).sum()));h[:,0]=0
        for i in range(170):k=np.isnan(h[i]);h[i,k]=np.interp(t[k],t[~k],h[i,~k])
        # a calm cloth over everything below it: strongly smoothed, then lifted softly wherever something would stick out
        hs=even(L,h,.0085);lift=np.maximum(h-hs-.0002,0)
        for _ in range(3):q=np.pad(lift,1,'edge');lift=np.max([q[1:-1,1:-1],q[2:,1:-1],q[:-2,1:-1],q[1:-1,2:],q[1:-1,:-2]],0)
        h0=h.copy();h=hs+even(L,lift,.0065,True);l2=np.maximum(h0-hs,0);l2[:,:6]=0;Q=L.reshape(-1,3);l3=np.concatenate([np.where(((Q[i:i+1500,None]-Q[None,::3])**2).sum(2)<.0055**2,l2.ravel()[None,::3],0).max(1) for i in range(0,len(Q),1500)]).reshape(h.shape)
        m2=np.maximum(smooth(np.arange(170),118,142),1-smooth(np.arange(170),9,22))[:,None];h=h*(1-m2)+np.maximum(h,0)*m2;mk=(1-smooth(np.arange(170),8,20))[:,None]*smooth(np.arange(64),4,18)[None];h=h*(1-mk)+np.maximum(h,hs+even(L,l3,.0028,True)+.0003)*mk;        # where it runs out narrow beside the collar it stays on top of the coat in any case
        h-=h[:,:1]*(1-smooth(np.arange(64),0,8))[None];print('YOKE lifted mm',np.percentile(lift*1000,[50,90,99,100]).round(2))
        print('YOKE still below the coat mm by row',[(i,round(float((h0-h)[i:i+10,4:].max())*1000,1)) for i in range(0,170,10)]);P=L.copy();P[...,2]+=h;P[...,1]-=sh[:,None]*h;N=unit(np.cross(np.gradient(P,axis=0),np.gradient(P,axis=1)));N*=np.sign(N[...,2:]-sh[:,None,None]*N[...,1:2]);ii=np.arange(170);Kc=TR.kd(U.resample(S['cord'],1600));B=P+N*(.0013*smooth(TR.far(Kc,P.reshape(-1,3)),.0006,.0030).reshape(170,64)*(smooth(ii,0,8)*(1-smooth(ii,158,169)))[:,None])[...,None];B[:,0]=P[:,0]-N[:,0]*.0006         # beside the collar it lies lower, so the collar's hem covers it
        rm=TR.far(Kc,B[:,-1]);ke=120+int(np.argmax(rm[120:]<.0014)) if (rm[120:]<.0014).any() else 169;f=[(i*64+j,i*64+j+1,(i+1)*64+j+1,(i+1)*64+j) for i in range(ke) for j in range(63)];o=U.make('Hayt | green shoulder %d'%sg,B.reshape(-1,3),f,[green]);FO.fix(o);U.rest(o);Ke=TR.kd(U.resample(B[:ke+1,-1],1600));dq=np.minimum(TR.far(Ke,B.reshape(-1,3)),TR.far(Kc,B.reshape(-1,3))+(.0002 if INSEAM else 1.));o.data.attributes.new('edge_mm','FLOAT','POINT').data.foreach_set('value',(dq*1000).astype('f'))      # its rim is garnet too, so beside the collar, where the band has no room, the red runs on without a break
        # the red edge: a flat woven band, folded over the rim of the green and sewn on; it comes out from under the collar's corner, runs along the front, round the tip and under the collar again behind
        gt=U.tree(B.reshape(-1,3),o);Ki=TR.kd(inn);Ko=TR.kd(U.resample(B[:ke+1,-1],1600))
        for y in(coat,fs,*inside):                                                           # what lies under the green right beside the collar steps back as well; what shows below its edge stays where it is
            if y is fs:U.own(y,' | under the shoulder')
            v=U.getP(y);near=[int(i) for i in np.where((v[:,0]*sg>.055)&(v[:,2]>1.54))[0]]
            for i in near:
                _,r_,d_i=Ki.find(v[i])
                if d_i>.014:continue
                n_=N[min(r_,ke),6];h_=gt.ray_cast(tuple(v[i]+n_*.010),tuple(-n_),.020)
                if h_[0]:v[i]-=n_*(.0055*(1-smooth(d_i,.0070,.0140))*smooth(Ko.find(v[i])[2],.0030,.0070))
            U.setP(y,v)
        gt=U.tree(B.reshape(-1,3),o);on_=[gt]+trees;
        def lane(q,nn,n,w=33):
            s=U.arc(q);u=np.linspace(0,s[-1],n);q,nn=[np.stack([np.interp(u,s,v[:,k]) for k in range(3)],1) for v in(q,nn)];q=sm2(q,w);t_=unit(np.gradient(q,axis=0));nn=unit(sm2(nn,41));nn=unit(nn-t_*(nn*t_).sum(1)[:,None]);return q,nn,np.cross(nn,t_)
        q,nn,A=lane(B[:ke+1,-1],N[:ke+1,-1],1000);m=np.argmin(np.linalg.norm(q-B[40,-1],axis=1));turn=np.sign(A[m]@(inn[40]-B[40,-1]));A=A*turn;room=TR.far(Kc,q);w=sm2(np.clip(room-.0004,.0002,.0048)[:,None],21)[:,0];g=smooth(room,.0065,.0150);up=lambda h:h*g-.0005*(1-g);s_=U.arc(q);lip=.1+.9*smooth(np.minimum(s_,s_[-1]-s_),.002,.012)
        dp=np.array([(lambda h:min(h) if h else .003)([r[3] for T in trees for r in[T.ray_cast(tuple(x),tuple(-n),.012)] if r[0]]) for x,n in zip(q,nn)]);dp=sm2(np.clip(dp,.0010,.0070)[:,None],41)[:,0]+.0016
        dp=dp*(.10+.90*smooth(np.minimum(s_,s_[-1]-s_),.001,.015))                      # at both ends it does not hang down below the collar
        e=TR.band('Hayt | green shoulder %d, red edge'%sg,q,A,nn,on_,[(.0020,-dp),(-.0003*lip,-dp*.85),(-.0010*lip,-np.minimum(.0016,dp*.5)),(-.0010*lip,-.0003),(-.0005*lip,.0006*g),(.0004,.0009*g-.0002*(1-g)),(.0020,up(.0009)),(.0036,up(.0008)),(.0044,up(.0005)),(.0048,-.0006)],red,width=w);l=TR.inset(q,A,nn,on_,.0033*np.clip(w/.0048,.02,1))+nn*(.00095*g+.0001)[:,None];k=room>.0066;st=[TR.sewing('Hayt | green shoulder %d, red edge stitches'%sg,[(l[k],nn[k])],rt,.0023,.0014,.00026)]
        ex=[]
        for y in(o,e):TR.one_weave(y,np.array([.25*sg,-.25,.93]))
        g1,w1=U.weights(fs);nm=list(dict.fromkeys(Gc+g1));k=(p[:,2]>1.50)&(p[:,0]*sg>.05);W=np.zeros((k.sum()+len(w1),len(nm)));W[:k.sum(),[nm.index(g) for g in Gc]]=Wc[k];W[k.sum():,[nm.index(g) for g in g1]]=w1
        k=(p[:,2]>1.50)&(p[:,0]*sg>.05)
        for y in[o,e]+ex:U.finish(y,coat,np.r_[p[k],U.getP(fs)],(nm,W));U.relaxw(y,40)
        from mathutils.kdtree import KDTree
        inn=S['cord'];K=KDTree(len(inn));[K.insert(x_,i) for i,x_ in enumerate(inn)];K.balance()                      # along the collar it moves with the collar
        for y in[o,e]+ex:
            g0,w0=U.weights(y);n_=list(dict.fromkeys(g0+['spine_03']));w=np.zeros((len(w0),len(n_)));w[:,[n_.index(g) for g in g0]]=w0;w/=np.maximum(w.sum(1,keepdims=True),1e-9);c_=(1-smooth([K.find(x_)[2] for x_ in U.getP(y)],.001,.034))[:,None];w*=1-c_;w[:,n_.index('spine_03')]+=c_[:,0];U.setw(y,n_,w)
        for y in st:U.finish(y,e)
    for o in(coat,S['part']('Field | Flush shoulder 1'),S['part']('Field | Flush shoulder -1'),*inside):sewn(o)
    S['WG']=U.weights(coat);S['p']=U.getP(coat)
