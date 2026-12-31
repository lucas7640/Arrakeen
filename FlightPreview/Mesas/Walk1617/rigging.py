# Gives a finished still figure real joints: the pose it stands in becomes the rest pose, skin weights come from the body it was dressed on.
from mathutils import Quaternion
from mathutils.bvhtree import BVHTree
from mathutils.kdtree import KDTree
inv=np.linalg.inv
def bring_rig(path):
    with D.libraries.load(str(path)) as (a,b):b.objects=['rig','body']
    r,b=[o for o in b.objects];tmp=D.collections.new('rig source');s.collection.children.link(tmp);tmp.objects.link(r);tmp.objects.link(b)
    if r.type!='ARMATURE':r,b=b,r
    act=r.animation_data.action
    f0=s.frame_current;s.frame_set(40);bpy.context.view_layer.update();dg=bpy.context.evaluated_depsgraph_get()
    re=r.evaluated_get(dg);B={p.name:(np.array(p.matrix),p.length,p.parent.name if p.parent else None) for p in re.pose.bones}
    me=b.evaluated_get(dg).to_mesh();P=coords(me);nb=len(b.data.vertices);assert len(P)==nb
    W=np.zeros((nb,len(B)));ix={g.index:list(B).index(g.name) for g in b.vertex_groups if g.name in B};body=b.vertex_groups['body'].index;ok=np.zeros(nb,bool)
    for v in b.data.vertices:
        for g in v.groups:
            if g.group in ix:W[v.index,ix[g.group]]=g.weight
            elif g.group==body:ok[v.index]=True
    W/=np.maximum(W.sum(1,keepdims=True),1e-9);T=[]
    for p in b.data.polygons:
        q=list(p.vertices)
        if ok[q].all():T+=[(q[0],q[i],q[i+1]) for i in range(1,len(q)-1)]
    s.frame_set(f0);D.objects.remove(b);D.objects.remove(r);D.collections.remove(tmp);D.actions.remove(act)
    return B,P,W,np.array(T)
class Figure:
    def __init__(k,name,rigfile,coll,fit):
        k.name=name;B,P,W,T=bring_rig(rigfile);P=P/1.5;tree=BVHTree.FromPolygons(P.tolist(),T.tolist())
        a=wc(fit);a=a[::max(1,len(a)//3000)];off=np.zeros(3)
        for _ in range(40):
            h=[tree.find_nearest(Vector(q-off))[0] for q in a];off+=np.median(a-off-np.array(h),0)*1.0
        d=np.linalg.norm(a-off-np.array([tree.find_nearest(Vector(q-off))[0] for q in a]),axis=1);print('FIT',name,'offset mm',(off*1500).round(1).tolist(),'left mm median',round(float(np.median(d))*1500,2),'95%',round(float(np.quantile(d,.95))*1500,2))
        k.P=P+off;k.W=W;k.T=T;k.names=list(B);k.tree=BVHTree.FromPolygons(k.P.tolist(),T.tolist());k.par={n:B[n][2] for n in B};k.B0={}
        ad=D.armatures.new(name+' rig');k.arm=ar=D.objects.new(name+' rig',ad);coll.objects.link(ar);bpy.context.view_layer.objects.active=ar;bpy.ops.object.mode_set(mode='EDIT')
        for n,(M4,L,pa) in B.items():
            e=ad.edit_bones.new(n);e.head=(0,0,0);e.tail=(0,L/1.5,0);q=M4.copy();q[:3,3]=q[:3,3]/1.5+off;e.matrix=Matrix(q.tolist());e.length=L/1.5
            if pa:e.parent=ad.edit_bones[pa]
        bpy.ops.object.mode_set(mode='OBJECT')
        for n in k.names:k.B0[n]=np.array(ad.bones[n].matrix_local)
        ar.hide_render=True;ar.display_type='WIRE'
    def add_bone(k,n,pa,p):
        bpy.context.view_layer.objects.active=k.arm;bpy.ops.object.mode_set(mode='EDIT');e=k.arm.data.edit_bones.new(n);e.head=p;e.tail=(p[0],p[1]-.02,p[2]);e.parent=k.arm.data.edit_bones[pa];bpy.ops.object.mode_set(mode='OBJECT');k.names.append(n);k.par[n]=pa;k.B0[n]=np.array(k.arm.data.bones[n].matrix_local);k.W=np.c_[k.W,np.zeros(len(k.W))]
    def head(k,n):return k.B0[n][:3,3]
    def weights(k,a):
        out=np.zeros((len(a),len(k.names)))
        H=[k.tree.find_nearest(Vector(q)) for q in a.tolist()];f=np.array([h[2] for h in H]);p=np.array([h[0][:] for h in H]);t=k.T[f];A,B_,C_=k.P[t[:,0]],k.P[t[:,1]],k.P[t[:,2]]
        v0=B_-A;v1=C_-A;v2=p-A;d00=(v0*v0).sum(1);d01=(v0*v1).sum(1);d11=(v1*v1).sum(1);d20=(v2*v0).sum(1);d21=(v2*v1).sum(1);dn=np.maximum(d00*d11-d01*d01,1e-18);v=(d11*d20-d01*d21)/dn;w=(d00*d21-d01*d20)/dn;b=np.clip(np.c_[1-v-w,v,w],0,1);b/=b.sum(1,keepdims=True)
        return np.einsum('ij,ijk->ik',b,k.W[t])
    def only(k,**w):
        r=np.zeros(len(k.names))
        for n,v in w.items():r[k.names.index(n)]=v
        return r
    def smooth(k,me,W,it):
        e=np.empty(len(me.edges)*2,'i');me.edges.foreach_get('vertices',e);e=e.reshape(-1,2);use=np.where(W.max(0)>0)[0];w=W[:,use];cnt=np.bincount(e.ravel(),minlength=len(w)).astype(float)[:,None];cnt[cnt==0]=1
        for _ in range(it):
            q=np.zeros_like(w)
            for j in range(w.shape[1]):q[:,j]=np.bincount(e[:,0],w[e[:,1],j],len(w))+np.bincount(e[:,1],w[e[:,0],j],len(w))
            w=.5*w+.5*q/cnt
        W=W.copy();W[:,use]=w;return W/np.maximum(W.sum(1,keepdims=True),1e-9)
    def skin(k,o,W):
        """weights in, armature on; the object is moved into the rig's space first"""
        o.vertex_groups.clear()
        for j in np.where(W.max(0)>.01)[0]:
            g=o.vertex_groups.new(name=k.names[j]);lv=np.round(W[:,j]*60).astype(int)
            for l in range(1,61):
                i=np.where(lv==l)[0]
                if len(i):g.add(i.tolist(),l/60,'REPLACE')
        if o.data.users>1:o.data=o.data.copy()
        Mx=np.array(o.matrix_world) if o.parent else np.array(o.matrix_basis);o.data.transform(Matrix((k.S@Mx).tolist()));o.parent=k.arm;o.matrix_parent_inverse=Matrix();o.matrix_basis=Matrix();md=o.modifiers.new('joints','ARMATURE');md.object=k.arm
    def to_bone(k,o,bone):
        Mx=k.S@(np.array(o.matrix_world) if o.parent else np.array(o.matrix_basis));o.parent=k.arm;o.parent_type='BONE';o.parent_bone=bone;L=k.arm.data.bones[bone].length;o.matrix_parent_inverse=Matrix(inv(k.B0[bone]@np.array(Matrix.Translation((0,L,0)))).tolist());o.matrix_basis=Matrix(Mx.tolist())
    def animate(k,frames,G):
        """G: bone -> (n,4,4) movement in the figure's own space; bones not named follow their parent"""
        n=len(frames);act=D.actions.new(k.name+' | walk and clasp');ar=k.arm;ad=ar.animation_data_create();ad.action=act;slot=act.slots.new('OBJECT',ar.name);ad.action_slot=slot;cb=act.layers.new('Layer').strips.new(type='KEYFRAME').channelbag(slot,ensure=True);Z={}
        for b in k.names:
            pa=k.par[b];g=G.get(b)
            if g is None:Z[b]=(Z[pa] if pa else np.repeat(np.eye(4)[None],n,0));continue
            Z[b]=g;up_=(Z[pa]@k.B0[pa]) if pa else np.repeat(np.eye(4)[None],n,0);rest=inv(k.B0[pa])@k.B0[b] if pa else k.B0[b];bas=inv(rest)[None]@inv(up_)@(g@k.B0[b]);ar.pose.bones[b].rotation_mode='QUATERNION';q=np.array([Matrix(m[:3,:3].tolist()).to_quaternion()[:] for m in bas])
            for i in range(1,n):
                if q[i]@q[i-1]<0:q[i]*=-1
            for path,dat in (('location',bas[:,:3,3]),('rotation_quaternion',q)):
                for c in range(dat.shape[1]):
                    fc=cb.fcurves.new('pose.bones["%s"].%s'%(b,path),index=c);v=dat[:,c]
                    if np.ptp(v)<1e-7:fc.keyframe_points.add(1);fc.keyframe_points[0].co=(frames[0],float(v[0]));continue
                    fc.keyframe_points.add(n);fc.keyframe_points.foreach_set('co',np.c_[frames,v].astype('f').ravel());fc.keyframe_points.foreach_set('interpolation',np.full(n,1,'i'));fc.update()
        k.Z=Z;return act
def wc(o):
    Mx=np.array(o.matrix_world);return coords(o.data)@Mx[:3,:3].T+Mx[:3,3]
def unit(v):v=np.asarray(v,float);return v/np.linalg.norm(v)
def between(a,b):return np.array(Vector(unit(a)).rotation_difference(Vector(unit(b))).to_matrix())
def about(R,p):M4=np.eye(4);M4[:3,:3]=R;M4[:3,3]=p-R@p;return M4
def rotv(ax,deg):return np.array(Matrix.Rotation(math.radians(deg),3,Vector(unit(ax))))
def slerp(A,B,t):return np.array(Matrix(np.asarray(A).tolist()).to_quaternion().slerp(Matrix(np.asarray(B).tolist()).to_quaternion(),float(t)).to_matrix())
def ease(x,a,b):t=np.clip((np.asarray(x,float)-a)/(b-a),0,1);return t*t*(3-2*t)
def bend(sh,L1,L2,p,pole):
    d=p-sh;l=min(np.linalg.norm(d),(L1+L2)*.998);u=unit(d);xx=(L1*L1-L2*L2+l*l)/(2*l);h=math.sqrt(max(L1*L1-xx*xx,0));v=np.asarray(pole,float);v=unit(v-u*(v@u));return sh+u*xx+v*h,sh+u*l
FN=('index','middle','ring','pinky')
def handframe(k,sf):
    i,p=k.head('index_01'+sf),k.head('pinky_01'+sf);w=k.head('hand'+sf);ax=unit(p-i);fw=(k.head('middle_01'+sf)+k.head('ring_01'+sf))/2-w;fw=unit(fw-ax*(fw@ax));return np.stack([ax,fw,np.cross(ax,fw)],1)
def arm_to(k,sf,U0,F0,H0,target,Rh,w,pole):
    """U0,F0,H0: movements the walk already gives; the wrist goes to target with weight w"""
    sh0,el0,wr0=k.head('upperarm'+sf),k.head('lowerarm'+sf),k.head('hand'+sf);ap=lambda M4,p:M4[:3,:3]@p+M4[:3,3];sh,el,wr=ap(U0,sh0),ap(U0,el0),ap(F0,wr0);p=wr*(1-w)+target*w;L1=np.linalg.norm(el0-sh0);L2=np.linalg.norm(wr0-el0);po=unit((el-(sh+wr)/2)+1e-4*np.array([0,1,0]))*(1-w)+unit(pole)*w;e2,w2=bend(sh,L1,L2,p,po)
    RU=between(el-sh,e2-sh)@U0[:3,:3];RF=between(wr-el,w2-e2)@F0[:3,:3];RH=slerp(between(wr-el,w2-e2)@H0[:3,:3],Rh,w);tw=RH@RF.T;q=Matrix(tw.tolist()).to_quaternion();y=unit(w2-e2);an=2*math.atan2(Vector((q.x,q.y,q.z)).dot(Vector(y)),q.w);an=(an+pi)%tau-pi;RF=rotv(y,math.degrees(an)*.55)@RF
    A=np.eye(4);A[:3,:3]=RU;A[:3,3]=sh-RU@sh0;Bm=np.eye(4);Bm[:3,:3]=RF;Bm[:3,3]=e2-RF@el0;C_=np.eye(4);C_[:3,:3]=RH;C_[:3,3]=w2-RH@wr0;return A,Bm,C_
def curl(k,sf,H,w,add,spread=(0,0,0,0),thumb=None):
    """extra closing of the fingers, degrees per joint; in the hand's rest space, then carried by the hand"""
    out={};fr=handframe(k,sf);sg=-1 if sf=='_r' else 1
    for i,f in enumerate(FN):
        M4=np.eye(4)
        for j in (1,2,3):
            b=f'{f}_0{j}{sf}';p=k.head(b);R=rotv(fr[:,0],sg*add[i][j-1]*w)
            if j==1:R=R@rotv(fr[:,2],spread[i]*w)
            M4=M4@about(R,p);out[b]=H@M4
    if thumb:
        M4=np.eye(4)
        for j,(a,b_,c) in enumerate(thumb):
            b=f'thumb_0{j+1}{sf}';p=k.head(b);M4=M4@about(rotv(fr[:,0],a*w)@rotv(fr[:,1],b_*w)@rotv(fr[:,2],c*w) if a or b_ or c else np.eye(3),p);out[b]=H@M4
    return out