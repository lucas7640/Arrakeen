# Narrower shoulders for Hayt. One smooth sideways change of the rest shape, the same for every layer of clothing, so layers never cut into each other:
# the arms (sleeves, cuffs, hands, joints) move in as they are, the chest and the shoulder pieces between collar and arm give way evenly, neck, head, hands and waist keep their shape.
# Plain numpy (warp) plus the Blender part (apply). Metres, figure space: x to his left, y to his back, z up. Old meshes and the old skeleton stay in the file.
import numpy as np,os
WIDTH=os.environ.get('WIDTH') or 'mid'                       # 'mid': halfway, what Lucas asked for on 2026-12-30 (shoulder pieces about 55 cm across); 'slim': the first try (about 50 cm); the broad original is about 61 cm
TAG={'mid':'_m','slim':'_n'}[WIDTH];JOINT={'mid':.2046,'slim':.176}[WIDTH]                                                   # where both shoulder joints end up, from the middle: the same for both uniforms, so one walk fits both
KIND={
 # d: how far each arm moves in; x0 (nothing moves) and x1 (moves fully) over the height z
 'new':dict(d=.028,z=[1.00,1.07,1.10,1.13,1.19,1.22,1.28,1.34,1.40,1.46,1.52,1.56,1.62,1.72],
            x0=[.230,.212,.200,.190,.180,.150,.135,.110,.050,.050,.070,.085,.108,.125],
            x1=[.275,.262,.250,.240,.222,.208,.195,.186,.170,.172,.200,.215,.228,.235],slim=.10,fade=(1.00,1.10)),
 'old':dict(d=.058,z=[1.00,1.10,1.19,1.22,1.28,1.34,1.40,1.46,1.52,1.56,1.62,1.72],
            x0=[.100,.100,.120,.125,.135,.120,.050,.050,.045,.060,.085,.110],
            x1=[.310,.285,.256,.243,.228,.225,.235,.220,.225,.250,.275,.290],slim=.09,fade=(.70,1.00))}
if WIDTH=='mid':KIND['new'].update(d=-.001,slim=.04);KIND['old'].update(d=.029,slim=.045)
ARMS_FILE=lambda wear:'arms_%s.npz'%wear if WIDTH=='slim' else 'arms_m_%s.npz'%wear
#       # the sash and the top of the robe come in too, the hem stays
def ramp(t,e=.22):
    """0 to 1 with soft ends and an even middle: never steeper than 1/(1-e)"""
    t=np.clip(t,0,1);h=1/(1-e);a=h*t*t/(2*e);b=h*(t-e/2);c=1-h*(1-t)**2/(2*e);return np.where(t<e,a,np.where(t>1-e,c,b))
def shift(x,z,kind):
    k=KIND[kind];a=np.abs(x);x0,x1=np.interp(z,k['z'],k['x0']),np.interp(z,k['z'],k['x1']);return k['d']*ramp((a-x0)/(x1-x0))*(smooth(z,*k['fade']) if k['fade'] else 1.)
def smooth(x,a,b):t=np.clip((np.asarray(x,float)-a)/(b-a),0,1);return t*t*(3-2*t)
def warp(v,kind,arm=None,rigid=None,axis=None):
    """v: points; rigid 'arm': the whole part goes with the arm, 'piece': the part keeps its shape and moves by what its middle moves; arm: how much each point hangs on the arm (0 to 1), for the sleeves; axis: side -> shoulder, elbow, wrist (already moved in)"""
    v=np.array(v,float);k=KIND[kind];sg=np.sign(v[:,0])
    if rigid=='arm':v[:,0]-=sg*k['d'];return v
    if rigid=='piece':
        for q in(sg>0,sg<0):
            if q.any():m=v[q].mean(0);v[q,0]-=np.sign(m[0])*float(shift(m[0],m[2],kind))
        return v
    m=shift(v[:,0],v[:,2],kind)
    if arm is not None:m=np.maximum(m,k['d']*smooth(arm,.3,.8)*(1-smooth(v[:,2],1.22,1.30)))      # the lower sleeve goes with the arm
    v[:,0]-=sg*m
    if arm is not None and axis:
        for s_,P in axis.items():
            q=np.where((sg==s_)&(arm>.25)&(v[:,2]>1.08))[0]
            if not len(q):continue
            best=None
            for a,b in zip(P[:-1],P[1:]):                    # nearest point on the line shoulder, elbow, wrist
                u=b-a;t=np.clip((v[q]-a)@u/(u@u),0,1);c=a+t[:,None]*u;d=np.linalg.norm(v[q]-c,axis=1)
                if best is None:best=(d,c)
                else:m=(d<best[0]);best=(np.where(m,d,best[0]),np.where(m[:,None],c,best[1]))
            c=best[1];w=smooth(arm[q],.3,.9)*smooth(v[q,2],1.10,1.24)*(1-smooth(v[q,2],1.42,1.53));v[q]=c+(v[q]-c)*(1-k['slim']*w)[:,None]
    return v
ARMB=('upperarm','lowerarm','hand','index','middle','ring','pinky','thumb')
STAY=('Hayt | head','Hayt | eyes','Hayt | teeth','Hayt | boot','09d','09g','Hayt | inner collar')                       # never touched
RIGID=('Hayt | cuff','Hayt | hands');PIECE=('Hayt | chest disc','09i | Atreides hawk')
# ---------------------------------------------------------------- Blender
def bones(rig,kind):
    """the skeleton: a copy with both arms moved in, turned exactly as before"""
    import bpy
    from mathutils import Matrix
    old=rig.data;old.use_fake_user=True;rig.data=old.copy();rig.data.name=old.name+' | narrower';d=KIND[kind]['d']/1.5;vl=bpy.context.view_layer
    keep=(rig.hide_viewport,rig.hide_get(),vl.objects.active);rig.hide_viewport=False;rig.hide_set(False);vl.objects.active=rig;bpy.ops.object.mode_set(mode='EDIT');M={e.name:e.matrix.copy() for e in rig.data.edit_bones}
    for e in rig.data.edit_bones:
        if e.name.startswith(ARMB):m=M[e.name];sg=1 if e.name.endswith('_l') else -1;L=e.length;e.use_connect=False;m.translation.x-=sg*d;e.matrix=m;e.length=L
    bpy.ops.object.mode_set(mode='OBJECT');rig.hide_viewport=keep[0];rig.hide_set(keep[1]);vl.objects.active=keep[2]
    n=max(np.abs(np.array(b.matrix_local)-np.array(old.bones[b.name].matrix_local)-(np.array([[0,0,0,-d*(1 if b.name.endswith('_l') else -1)*b.name.startswith(ARMB)]]+[[0]*4]*3))).max() for b in rig.data.bones)
    print('SHOULDER joints now at mm',[round(rig.data.bones['upperarm_'+q].matrix_local.translation.x*1500,1) for q in 'lr'],'turned by at most',round(float(n),6));return rig
def axis_of(rig):return {s_:[np.array(rig.data.bones[b+q].matrix_local.translation)*1.5 for b in('upperarm_','lowerarm_','hand_')] for s_,q in((1,'l'),(-1,'r'))}
def apply(rig,objs,kind,joints=True):
    """joints=False: the skeleton has already been narrowed"""
    if joints:bones(rig,kind)
    ax=axis_of(rig);iv=np.linalg.inv(np.array(rig.matrix_world));n=0
    for o in objs:
        if o.type!='MESH' or o.name.startswith(STAY):continue
        M=iv@np.array(o.matrix_world);Mi=np.linalg.inv(M);me=o.data;N=len(me.vertices);v=np.empty(N*3,'f');me.vertices.foreach_get('co',v);f=lambda q:(q.reshape(-1,3).astype(float)@M[:3,:3].T+M[:3,3])*1.5
        p=f(v);rigid='arm' if o.name.startswith(RIGID) else 'piece' if o.name.startswith(PIECE) else None;arm=None
        if o.name.startswith('Hayt | coat') and not any(k in o.name for k in('skirt','hem')):
            G=np.array([g.name.startswith(ARMB[:3]) for g in o.vertex_groups]);arm=np.zeros(N)
            for q in me.vertices:
                for g in q.groups:
                    if G[g.group]:arm[q.index]+=g.weight
        w=warp(p,kind,arm,rigid,ax);mv=np.linalg.norm(w-p,axis=1)*1000
        if mv.max()<.02:continue
        old=me;old.use_fake_user=True;me=old.copy();me.name=old.name+' | narrower';o.data=me;back=lambda q:((q/1.5)@Mi[:3,:3].T+Mi[:3,3]).astype('f').ravel();me.vertices.foreach_set('co',back(w))
        if me.shape_keys:
            for kb in me.shape_keys.key_blocks:x=np.empty(N*3,'f');kb.data.foreach_get('co',x);kb.data.foreach_set('co',back(warp(f(x),kind,arm,rigid,ax)))
        me.update();n+=1;print('SHOULDER',o.name,'moved mm, most',mv.max().round(1),'half width',np.abs(p[:,0]).max().round(3),'to',np.abs(w[:,0]).max().round(3))
    print('SHOULDER parts changed',n)
