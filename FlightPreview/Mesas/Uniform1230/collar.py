# the original collar (Lucas, 2026-12-30: "This collar is perfect for the uniform"): white ribbed cloth, tan inner collar; its outline is a pressed and stitched edge of the same cloth since 2026-12-31 (trim.py; collar_v11.py is the version with the red cord).
# One colour to change: COLLAR=green in the environment, or recolour('green') later on. The new uniform's first collar goes to the hidden collection.
import os,bpy,numpy as np
import sharp as U
from sharp import S,D
CLOTH='Hayt | original collar cloth';COLOURS={'white':(.8,.775,.725,1.),'green':(.0066,.0585,.0365,1.)}              # green: the skirt's pine emerald
PARTS=(('Hayt | standing collar.001','Hayt | original collar'),('Hayt | inner collar.001','Hayt | original collar, inner'),('Hayt | collar edge.001','Hayt | original collar, gold edge'))
def recolour(c):
    m=D.materials[CLOTH]
    for i in m.node_tree.nodes['Mix'].inputs:
        if i.type=='RGBA' and not i.is_linked:i.default_value=COLOURS[c]
def collar():
    U.retire('Hayt | standing collar','Hayt | inner collar','Hayt | collar edge','Hybrid | Neck guard','Hybrid | Neck guard lip','09c | Neckline binding','09c | Collar facing','Hayt | collar seam cord','09c | Collar lockstitch')
    for a,b in PARTS:
        s=D.objects[a];o=U.dup(s,b);U.setP(o,U.getP(s))
    ge=U.getP(S['part']('Hayt | original collar, gold edge'))
    for sg,need in((1,.0052),(-1,.0036)):
        g_=ge[(ge[:,0]*sg>.02)&(ge[:,1]<-.09)];t_=g_[g_[:,2]<g_[:,2].min()+.0045].mean(0)
        for n in('Hayt | original collar','Hayt | original collar, gold edge'):
            o=S['part'](n);U.own(o,' | corners forward');p=U.getP(o);d=np.linalg.norm((p-t_)*[.75,.6,1],axis=1);p[:,1]-=need*np.exp(-(d/.026)**2)*(p[:,0]*sg>0);U.setP(o,p)
    m=D.materials['Hayt | white Guild wool'].copy();m.name=CLOTH;D.objects['Hayt | original collar'].data.materials[0]=m;recolour(os.environ.get('COLLAR','white'));cord();print('COLLAR',os.environ.get('COLLAR','white'))

def cord():
    """the seam at the foot of the collar: an even line on the collar itself, always a little above the shoulders and the coat, so it never slips under them"""
    t=lambda n:U.tree(U.getP(S['part'](n)),S['part'](n));C=t('Hayt | original collar');B=[U.outer(S['p'],S['coat'])]+[t(n) for n in('Field | Flush shoulder 1','Field | Flush shoulder -1')]
    p=U.getP(S['part']('Hayt | original collar'));cx,cy=(p[:,0].min()+p[:,0].max())/2,(p[:,1].min()+p[:,1].max())/2;deg=np.arange(-150,150.01,.5);zz=np.arange(1.70,1.50,-.0010)
    def ray(a,z):
        d=np.array([np.sin(np.radians(a)),np.cos(np.radians(a)),0.]);e=U.unit(d+np.array([0,0,.9]));return np.array([cx,cy,z])+d*.10+e*.20,e
    low=np.full(len(deg),np.nan)
    for i,a in enumerate(deg):
        for z in zz:
            o,e=ray(a,z);h=lambda T:(lambda r:r[3] if r[0] else 9.)(T.ray_cast(tuple(o),tuple(-e),.40));c=h(C)
            if c<9 and c<min(h(T) for T in B)-.0002:low[i]=z
            elif not np.isnan(low[i]):break
    k=np.isnan(low);print('CORD angles without the collar',int(k.sum()));low[k]=np.interp(deg[k],deg[~k],low[~k]);n=len(deg)
    def calm(x,s):
        g=np.exp(-(np.arange(-4*s,4*s+1)/s)**2/2);g/=g.sum();return np.convolve(np.pad(x,4*s,'reflect',reflect_type='odd'),g,'valid')
    wide=lambda x,f,m:np.array([f(x[max(0,i-w):i+w+1]) for i in range(n) for w in[min(m,i,n-1-i)]]);f_=U.smooth(np.abs(deg),105,125);line=calm(wide(wide(low,np.max,24),np.min,24)*(1-f_)+low*f_,7)      # gaps between collar and shoulder are bridged
    for _ in range(8):line=calm(np.maximum(line,low+.0012),4)
    print('CORD above the seam mm',((line-low)*1000).round(1)[::20].tolist(),'least',round((line-low).min()*1000,2));P=[]
    for a,z in zip(deg,line):
        o,e=ray(a,z);r=C.ray_cast(tuple(o),tuple(-e),.40)
        if r[0]:P.append(np.array(r[0]))
    sm=lambda q,w:(lambda k:np.stack([np.convolve(np.pad(q[:,i],w//2-1,'reflect',reflect_type='odd'),k/k.sum(),'valid') for i in range(3)],1))(np.hanning(w)[1:-1]);q=sm(U.resample(sm(np.array(P),9),420),15);ge=U.getP(S['part']('Hayt | original collar, gold edge'));tip={}
    for sg in(1,-1):
        g_=ge[(ge[:,0]*sg>.02)&(ge[:,1]<-.09)];g_=g_[g_[:,2]<g_[:,2].min()+.0045];tip[sg]=g_.mean(0);print('CORD corner',sg,(tip[sg]*1000).round(1),'cord end',(q[0 if q[0,0]*sg>0 else -1]*1000).round(1))
    a_,b_=(1,-1) if q[0,0]>0 else (-1,1);trim=lambda q,t:q[np.linalg.norm(q-t,axis=1)>.016];q=trim(trim(q,tip[a_]),tip[b_])
    def run(e,t):
        """from the last good point down to the corner, on the collar's own surface"""
        t=t+np.array([0,-.0012,-.0002]);w=np.linspace(0,1,14)[1:,None];g=e*(1-w)+t*w
        for i,x in enumerate(g):
            h=C.ray_cast((x[0],-1,x[2]+.0012),(0,1,0))
            if h[0] and h[0][1]<-.08:g[i,1]=min(x[1],h[0][1])
        return g
    q=np.r_[run(q[0],tip[a_])[::-1],q,run(q[-1],tip[b_])];q=sm(U.resample(q,440),11);r_=np.hypot(q[:,0]-cx,q[:,1]-cy);an=np.degrees(np.arctan2(q[:,0]-cx,q[:,1]-cy));o_=np.argsort(an);deg,line=an[o_],(q[:,2]-.9*(r_-.1))[o_];S['cord']=q;S['tip']=tip
    import bmesh,trim;trim.edging(C,q,cx,cy)
    # the collar ends at the gold line: what hung below it goes
    for m in('Hayt | original collar','Hayt | original collar, gold edge'):
        y=S['part'](m);w=U.getP(y);r=np.hypot(w[:,0]-cx,w[:,1]-cy);a=np.degrees(np.arctan2(w[:,0]-cx,w[:,1]-cy));zp=w[:,2]-.9*(r-.1);h=zp-np.interp(a,deg,line)+.0002;low_=h<0
        bm=bmesh.new();bm.from_mesh(y.data);bm.verts.ensure_lookup_table();keep=[(v,[u for e in v.link_edges for u in[e.other_vert(v)] if not low_[u.index]]) for v in bm.verts if low_[v.index]];pos={v:sum((v.co+(u.co-v.co)*float(-h[v.index]/(h[u.index]-h[v.index])) for u in us),v.co*0)/len(us) for v,us in keep if us};gone=[v for v,us in keep if not us]
        for v,c in pos.items():v.co=c                                                       # the last row is drawn up to the line, so the cut is even
        bmesh.ops.delete(bm,geom=gone,context='VERTS');bm.to_mesh(y.data);bm.free();y.data.update();print('CORD trimmed',m,len(gone),'of',len(w))
    y=S['part']('Hayt | original collar');w=U.getP(y);d=trim.far(trim.kd(U.resample(q,1600)),w);o=w-np.array([cx,cy,0]);o[:,2]=0;U.setP(y,w-U.unit(o)*(.0017*(1-U.smooth(d,.0030,.0058)))[:,None])                 # under the hem the collar's cloth steps back a little, so it never shows through
    U.retire('Hayt | original collar, gold edge')
