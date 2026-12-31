# edges made of cloth and thread instead of round cords (Lucas, 2026-12-31: "It cannot be a rubbery looking thing ... I need this to be fabricy", "the red doesn't look good on the collar").
# The collar has a flat pressed edge of its own cloth with a row of stitches; the green shoulders have a flat woven garnet band, sewn on.
# The collar's edge band is dyed dark green (Lucas, 2026-12-31: "The collar edge will be dark green"). COLLAREDGE=white, red, green or deep in the environment, or edge_colour('white') later on, changes it.
# green is the pine emerald of the shoulders and the fold, deep is a darker shade of it.
import os,bpy,numpy as np
from mathutils.kdtree import KDTree
import sharp as U
from sharp import S,D,smooth,unit
GARNET=(.118,.0080,.0165,1.);CLOTH=(.8,.775,.725);DYE=dict(red=GARNET[:3],green=(.0066,.0585,.0365),deep=(.0036,.0300,.0190));THREAD=dict(white=((.60,.56,.49),.8,.2),red=((.60,.56,.49),.8,.2),green=((.018,.105,.068),.7,.25),deep=((.011,.066,.043),.7,.25));BAND=.0058;DYED=7.0;SEW=.0018                                                        # width of the collar's turned edge; the same in the shader, where the coarse cloth makes it come out narrower; how far inside its border it is sewn
def avg(q,w):
    k=np.hanning(w+2)[1:-1];k/=k.sum();return np.stack([np.convolve(np.pad(q[:,i],w//2,'reflect',reflect_type='odd'),k,'valid') for i in range(q.shape[1])],1)
def kd(P):
    K=KDTree(len(P));[K.insert(x,i) for i,x in enumerate(P)];K.balance();return K
def far(K,P):return np.array([K.find(x)[2] for x in P])
def onto(T,p,N,reach=.010):
    """each point goes onto the outermost of the surfaces T, seen along N"""
    o=p.copy();ok=np.zeros(len(p),bool)
    for i,(x,n) in enumerate(zip(p,N)):
        h=[r[3] for t in T for r in[t.ray_cast(tuple(x+n*reach),tuple(-n),2.2*reach)] if r[0]]
        if h:o[i]=x+n*(reach-min(h));ok[i]=True
    if ok.any() and not ok.all():
        s=np.arange(len(p));d=((o-p)*N).sum(1);o=p+N*np.interp(s,s[ok],d[ok])[:,None]
    return o
def inset(q,A,N,T,a):
    """the line a metres in from the line q, on the cloth; round a corner it turns the corner instead of making a loop"""
    a=np.broadcast_to(np.asarray(a,float),len(q));p=q+A*a[:,None];Q=U.resample(q,int(U.arc(q)[-1]/.0004));K=kd(Q)
    for _ in range(14):
        c=np.array([Q[K.find(x)[1]] for x in p]);v=p-c;v-=N*(v*N).sum(1)[:,None];d=np.linalg.norm(v,axis=1);k=(d<a-1e-5)&(d>1e-6);p[k]+=v[k]/d[k,None]*((a-d)[k]*.7)[:,None]
    return avg(onto(T,p,N),5)
def band(name,q,A,N,T,prof,mat,width=None,cap=False):
    """a flat strip along q. prof: (a across, h above the cloth); columns with a>0 and h>-.0012 lie on the cloth"""
    top=max(np.max(a) for a,_ in prof);w=np.ones(len(q)) if width is None else np.clip(width/top,.02,1);f=np.ones(len(q));C=[]
    for a,h in prof:b=a*w if np.max(a)>0 else a*np.ones(len(q));C.append((inset(q,A,N,T,b) if np.max(a)>0 and np.max(h)>-.0012 else q+A*b[:,None])+N*(h*f)[:,None])
    m=len(C);o=U.make(name,np.stack(C,1).reshape(-1,3),[(i*m+j,i*m+j+1,(i+1)*m+j+1,(i+1)*m+j) for i in range(len(q)-1) for j in range(m-1)]+([tuple(range(m)),tuple((len(q)-1)*m+j for j in range(m))] if cap else []),[mat]);import fold;fold.fix(o);U.rest(o);P=np.stack(C,1);j0=next(j for j,(a,h) in enumerate(prof) if np.max(a)>0 and np.max(h)>-.0012);R=P.copy();u=np.zeros(len(q))
    for j in range(j0-1,-1,-1):u=u+np.linalg.norm(P[:,j]-P[:,j+1],axis=1);R[:,j]=P[:,j0]-A*u[:,None]                    # round the fold the weave is unrolled
    o.data.attributes['rest'].data.foreach_set('vector',(R/1.5).astype('f').ravel());o.data.attributes['rn'].data.foreach_set('vector',np.repeat(N,m,0).astype('f').ravel());return o
def sewing(name,lines,col,length=.0026,gap=.0015,r=.0003):
    st=[]
    for p,n in lines:
        if len(p)>8:st+=U.stitches(p,n,length,gap,r)
    v,f=U.join(st);return U.make(name,v,f,[col])
def stiff(o):
    U.hang(o);o.vertex_groups.clear();o.vertex_groups.new(name='spine_03').add(list(range(len(o.data.vertices))),1.,'REPLACE')
def frame(q,T,c,inward):
    """outside direction N and the direction A into the cloth, along a line on the collar"""
    out=q-c;out[:,2]=0;out=unit(out);t=unit(np.gradient(q,axis=0));A=unit(np.cross(out,t));A*=np.sign((A*inward).sum(1))[:,None];N=[]
    for x,o_ in zip(q+A*.006,out):
        r=T.ray_cast(tuple(x+o_*.02),tuple(-o_),.05);n=np.array(r[1]) if r[0] else o_;N.append(n*np.sign(n@o_))
    N=unit(avg(np.array(N),41));A=np.cross(N,t);A*=np.sign((A*inward).sum(1))[:,None];return N,unit(avg(unit(A),9))
def one_weave(o,n):
    """the weave of a part laid out in one direction n, so its ribs never fade where the cloth turns from one side to the next"""
    n=unit(n);a=unit(np.cross([0,1.,0],n));b=np.cross(n,a);k=o.data.attributes['rest'].data;r=np.empty(len(k)*3,'f');k.foreach_get('vector',r);r=r.reshape(-1,3);k.foreach_set('vector',np.stack([r@a,r@b,r@n],1).astype('f').ravel());o.data.attributes['rn'].data.foreach_set('vector',np.tile([0,0,1.],(len(r),1)).astype('f').ravel())
def edge_colour(c):
    """white, red, green or deep; the stitches on the band take the matching thread"""
    N=D.materials['Hayt | original collar cloth'].node_tree.nodes;N['Edge dye'].inputs['Factor'].default_value=float(c in DYE)
    if c in DYE:N['Edge dye colour'].inputs['B'].default_value=(*[a/b for a,b in zip(DYE[c],CLOTH)],1.)
    o=next((o for o in D.objects if o.name.startswith('Hayt | original collar, stitches')),None)
    if o:o.data.materials[0]=U.plain('Hayt | collar thread, '+c,*THREAD[c])
def edge_shader(m,width=BAND*1000,base=CLOTH,soft=.2,step=.00055):
    """the turned edge as a small step in the cloth, and a dye for it that can be switched on"""
    t=m.node_tree;N=t.nodes;L=t.links;b=next(q for q in N if q.type=='BSDF_PRINCIPLED');a=N.new('ShaderNodeAttribute');a.attribute_name='edge_mm';r=N.new('ShaderNodeMapRange');L.new(a.outputs['Fac'],r.inputs['Value'])
    for k,v in(('From Min',width-.2),('From Max',width+.2),('To Min',1.),('To Max',0.)):r.inputs[k].default_value=v
    g=N.new('ShaderNodeMapRange');g.interpolation_type='SMOOTHSTEP';L.new(a.outputs['Fac'],g.inputs['Value'])                                    # the step itself is softer than the colour, or it turns black where it meets the stitch pattern of the collar's cloth
    for k,v in(('From Min',width-soft),('From Max',width+soft),('To Min',1.),('To Max',0.)):g.inputs[k].default_value=v
    u=N.new('ShaderNodeBump');u.name='Edge step';u.inputs['Strength'].default_value=1.;u.inputs['Distance'].default_value=step;old=b.inputs['Normal'].links[0].from_socket;L.new(old,u.inputs['Normal']);L.new(g.outputs['Result'],u.inputs['Height']);L.new(u.outputs[0],b.inputs['Normal'])
    src=b.inputs['Base Color'].links[0].from_socket;x=N.new('ShaderNodeMix');x.name='Edge dye colour';x.data_type='RGBA';x.blend_type='MULTIPLY';x.inputs['Factor'].default_value=1.;L.new(src,x.inputs['A']);x.inputs['B'].default_value=(*[a/b for a,b in zip(GARNET,base)],1.)
    k=N.new('ShaderNodeMath');k.operation='MULTIPLY';k.name='Edge dye amount';f=N.new('ShaderNodeMix');f.name='Edge dye';f.data_type='RGBA';s=N.new('ShaderNodeMix');s.data_type='RGBA'
    f.inputs['Factor'].default_value=0.;L.new(src,f.inputs['A']);L.new(x.outputs['Result'] if False else x.outputs[2],f.inputs['B']);L.new(r.outputs['Result'],s.inputs['Factor']);L.new(src,s.inputs['A']);L.new(f.outputs[2],s.inputs['B']);L.new(s.outputs[2],b.inputs['Base Color'])
def border(o,p,mm,line,lim):
    """how far in from the edge the dyed band really ends, for each point along it: line(a) gives the points a metres in, lim is the band's width in the shader"""
    from mathutils.bvhtree import BVHTree
    from mathutils.interpolate import poly_3d_calc
    from mathutils import Vector
    F=[tuple(f.vertices) for f in o.data.polygons];T=BVHTree.FromPolygons([tuple(x) for x in p],F);g=np.arange(.0012,.0100,.0004);V=[]
    for a in g:
        r=[]
        for x in line(a):
            h=T.find_nearest(Vector(x));f=F[h[2]];r.append(sum(mm[i]*w for i,w in zip(f,poly_3d_calc([Vector(p[i]) for i in f],h[0]))))
        V.append(r)
    V=np.maximum.accumulate(np.array(V),0);b=np.array([np.interp(lim,V[:,i]+np.arange(len(g))*1e-6,g) for i in range(V.shape[1])]);return b,avg(b[:,None],61)[:,0]
def edging(C,q,cx,cy):
    """the collar's outline: its free edge pressed flat and stitched, its lower edge a turned hem along the seam q"""
    o=S['part']('Hayt | original collar');m=o.data.materials[0];e0=U.getP(S['part']('Hayt | original collar, gold edge'));ring=e0.reshape(-1,8,3).mean(1);e=U.resample(avg(U.resample(ring,900),7),1400);c=np.array([cx,cy,0.])
    p=U.getP(o);K=kd(e);a=o.data.attributes.new('edge_mm','FLOAT','POINT');mm=(far(K,p)*1000).astype('f');a.data.foreach_set('value',mm);edge_shader(m,DYED,soft=.7,step=.00035)
    thread=U.plain('Hayt | coat thread',(.60,.56,.49),.8,.2);mid=len(e)//2;inw=np.tile([0,0,-1.],(len(e),1));top=e[np.argmax(e[:,2])]
    # into the cloth: down along the top, away from the opening along the two front edges
    s=U.arc(e);side=np.sign(e[:,0]);fr=e[:,1]<-.095;inw[fr]=np.c_[side*1.,0*side,-.55*np.ones(len(e))][fr];N,A=frame(e,C,c,inw);lines=[]
    KQ=kd(q)
    for n,line,near in((N,lambda a:inset(e,A,N,[C],a),.0044),(-N,lambda a:avg(onto([C],e+A*np.broadcast_to(np.asarray(a,float),len(e))[:,None],-N),5),.0075)):
        raw,b=border(o,p,mm,line,DYED);w=np.clip(b-SEW,.0014,None);print('TRIM band really ends at mm',np.quantile(raw*1000,[0,.05,.5,.95,1]).round(1),'stitches in from its border by mm',np.quantile((raw-w)*1000,[0,.05,.5,.95,1]).round(1));l=line(w)+n*.00012;k=far(KQ,l)>near
        if near>.005:                                                                          # the row on the inside stays out where the collar is so thin that it would show on the outside
            th=((onto([C],l,N)-l)*N).sum(1);thin=th<.0020;print('TRIM collar thickness at the inner row mm',np.quantile(th*1000,[0,.05,.25,.5,1]).round(2),'left out',int((thin&k).sum()),'of',int(k.sum()));k&=np.convolve(thin,np.ones(25),'same')<.5
        lines.append((l[k],n[k]))
    q=U.resample(q,900);N,A=frame(q,C,c,np.tile([0,0,1.],(len(q),1)));s=U.arc(q)
    for w,end,nxt in((1-smooth(s,0,.012),q[0],None),(1-smooth(s[-1]-s,0,.012),q[-1],None)):
        d=e[-14 if np.linalg.norm(e[-1]-end)<np.linalg.norm(e[0]-end) else 14]-end;d=unit(d);A=unit(A*(1-w[:,None])+d*w[:,None]);A=unit(A-N*(A*N).sum(1)[:,None])
    h=band('Hayt | original collar, turned hem',q,A,N,[C],[(.0014,-.0034),(-.0004,-.0030),(-.0017,-.0016),(-.0020,-.0004),(-.0015,.0004),(-.0003,.0008),(.0018,.0008),(.0038,.0008),(.0052,.0007),(.0058,.0005),(.0062,-.0004)],m,cap=True)
    l=inset(q,A,N,[C],.0040)+N*.0009;k=far(K,l)>.0046;lines.append((l[k],N[k]));t=sewing('Hayt | original collar, stitches',lines,thread)
    edge_colour(os.environ.get('COLLAREDGE','deep'))
    for y in(h,t):stiff(y)
    print('TRIM collar edge mm',round(U.arc(e)[-1]*1000),'seam mm',round(s[-1]*1000),'stitch rows',[len(x[0]) for x in lines])