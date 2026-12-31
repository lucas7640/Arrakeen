# below the waist: the green skirt goes under the belt all the way round, the trouser front has no tan edge (Lucas, 2026-12-31: final touches)
import bpy,numpy as np
import sharp as U
from sharp import S,D,smooth
def lower():
    b=S['part']('Hayt | sash');p=U.getP(b);c=(p.min(0)+p.max(0))/2;a=np.arctan2(p[:,0]-c[0],-(p[:,1]-c[1]));r=np.hypot(p[:,0]-c[0],p[:,1]-c[1]);G=[g.name for g in b.vertex_groups]
    A=np.linspace(-np.pi,np.pi,180,endpoint=False);near=lambda x:np.abs((a-x+np.pi)%(2*np.pi)-np.pi)<.05;mid=[]
    for z in(1.128,1.178):
        k=np.abs(p[:,2]-z)<.012;q=np.array([r[k&near(x)].max()-.0027 for x in A]);w=np.hanning(9)[1:-1];w/=w.sum();mid.append(np.convolve(np.r_[q[-3:],q,q[:3]],w,'valid'))
    Z=np.linspace(1.060,1.190,14);V=[];n=len(A)
    for z in Z:R=mid[0]+(mid[1]-mid[0])*np.clip((z-1.128)/.050,-.6,1);V.append(np.c_[c[0]+np.sin(A)*R,c[1]-np.cos(A)*R,np.full(n,z)])
    o=U.make('Hayt | belt guide for the skirt (not rendered)',np.concatenate(V),[(i*n+j,i*n+(j+1)%n,(i+1)*n+(j+1)%n,(i+1)*n+j) for i in range(len(Z)-1) for j in range(n)],[]);nn=np.array(o.data.polygons[0].normal);ce=np.array(o.data.polygons[0].center)*1.5-c
    if nn[0]*ce[0]+nn[1]*ce[1]<0:o.data.flip_normals()
    for k in('camera','diffuse','glossy','transmission','volume_scatter','shadow'):setattr(o,'visible_'+k,False)                      # unseen even where a script switches it on
    o.hide_render=True;o.display_type='WIRE';U.hang(o);g=o.vertex_groups.new(name=G[0]);g.add(list(range(len(o.data.vertices))),1.,'REPLACE')
    for sg in('1','-1'):
        t=S['part']('Field | Side tail '+sg);q=U.getP(t);U.own(t) if not t.data.shape_keys else None;g=t.vertex_groups.new(name='under the belt');w=smooth(q[:,2],1.074,1.102)
        for i in np.where(w>0)[0]:g.add([int(i)],float(w[i]),'REPLACE')
        m=t.modifiers.new('Tucked under the belt','SHRINKWRAP');m.target=o;m.wrap_method='NEAREST_SURFACEPOINT';m.wrap_mode='INSIDE';m.offset=.0004;m.vertex_group=g.name;t.modifiers.move(len(t.modifiers)-1,[x.type for x in t.modifiers].index('SOLIDIFY'));s_=t.modifiers.new('Rounder cloth','SUBSURF');s_.levels=s_.render_levels=2;s_.boundary_smooth='PRESERVE_CORNERS';t.modifiers.move(len(t.modifiers)-1,[x.type for x in t.modifiers].index('SOLIDIFY'));print('LOWER',t.name,[(x.name,x.type) for x in t.modifiers],int((w>0).sum()))
    t=S['part']('Hayt | trousers');U.own(t);q=U.getP(t);k=smooth(q[:,2],.60,.70)*(1-smooth(q[:,2],1.080,1.110))*smooth(np.abs(q[:,0]+.01),.022,.040);U.setP(t,U.ease(t,q,k,16));U.relaxw(t,60,k)       # small dimples in the trouser cloth
    iv=U.plain('Hayt | trouser fly, ivory',(.74,.715,.67),.85,.2)
    for n in('09h | Underlap','09h | Turned cloth edge'):
        x=S['part'](n)
        if x:
            U.own(x);print('LOWER fly',n,[m.name for m in x.data.materials])
            for i in range(len(x.data.materials)):x.data.materials[i]=iv
    U.retire('09h | Slider','09h | Pull')
