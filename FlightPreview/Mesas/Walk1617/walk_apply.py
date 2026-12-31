# Puts Hayt's new walk (and, when they exist, the new clasp keys and the moving robe) into a city file. Nothing old is thrown away: the old actions stay in the file.
# As a module: apply(). As a script: blender -b CITY.blend -P walk_apply.py -- NEW.blend   (never overwrites)
import bpy,sys,os,numpy as np
from pathlib import Path
from mathutils import Matrix
HERE=Path(__file__).resolve().parent;sys.path.insert(0,str(HERE));D=bpy.data;s=bpy.context.scene
F0,F1=6150,6672;FADE=12
def bag(o):
    a=o.animation_data;return next(cb for l in a.action.layers for st in l.strips for cb in st.channelbags if cb.slot==a.action_slot)
def newaction(o,tag):
    a=o.animation_data;old=a.action;ident=a.action_slot.identifier;old.use_fake_user=True;new=old.copy();new.name=(old.name.split(' | walk')[0] if ' | walk' in old.name else old.name)+tag;a.action=new;a.action_slot=next(x for x in new.slots if x.identifier==ident);return old,new
def read(fc,fr):
    x=np.empty(len(fc.keyframe_points)*2);fc.keyframe_points.foreach_get('co',x);x=x.reshape(-1,2);return np.interp(fr,x[:,0],x[:,1])
def write(cb,path,i,fr,v):
    fc=next((f for f in cb.fcurves if f.data_path==path and f.array_index==i),None)
    if fc is None:fc=cb.fcurves.new(path,index=i)
    fc.keyframe_points.clear();fc.keyframe_points.add(len(fr));fc.keyframe_points.foreach_set('co',np.c_[fr,v].astype('f').ravel());fc.keyframe_points.foreach_set('interpolation',np.full(len(fr),1,'i'));fc.update();return fc
inv=np.linalg.inv
def quat(M):
    q=np.array([Matrix(m[:3,:3].tolist()).to_quaternion()[:] for m in M])
    for i in range(1,len(q)):
        if q[i]@q[i-1]<0:q[i]*=-1
    return q
def nlerp(a,b,w):
    a=np.where((a*b).sum(1,keepdims=True)<0,-a,a);q=a*(1-w)+b*w;return q/np.linalg.norm(q,axis=1,keepdims=True)
def apply_robe():
    import robe_apply;robe_apply.apply(os.environ.get('ROBE'))
def apply_sway():
    import sway_apply;sway_apply.apply()
    if os.environ.get('WEAR'):import wardrobe;wardrobe.hair()
def apply_tails():
    p=Path(os.environ['TAILS'])
    if not p.exists():print('TAILS none yet');return
    import tails_apply;tails_apply.apply(str(p))
ARMS0=6545;GRIP0,GRIP1=6581,6595
def apply_arms():
    # both right arms from 6545 on: the reach, the clasp, the shake, the hold
    p=Path(os.environ.get('ARMS') or HERE/'work/arms.npz')
    if not p.exists():print('ARMS none yet');return
    Q=np.load(p);fr=Q['frames'];k=fr>=ARMS0;fr=fr[k];newaction(D.objects['Paul 1.6.2 rig'],' | new clasp');n=0;allf=np.arange(5761,F1+1);j=np.searchsorted(allf,fr)
    for t,name in(('H','Hayt 1.6.2 rig'),('P','Paul 1.6.2 rig')):
        cb=bag(D.objects[name]);C={(c.data_path,c.array_index):c for c in cb.fcurves}
        for key in Q.files:
            if not key.startswith(t+'|'):continue
            pb='pose.bones["%s"].'%key[2:];v=Q[key][k];oq=np.stack([read(C[pb+'rotation_quaternion',i],allf) if (pb+'rotation_quaternion',i) in C else np.full(len(allf),float(i==0)) for i in range(4)],1);ol=np.stack([read(C[pb+'location',i],allf) if (pb+'location',i) in C else np.zeros(len(allf)) for i in range(3)],1)
            q=v[:,:4]*(1. if oq[j[0]]@v[0,:4]>0 else -1.);gap=np.abs(oq[j[0]]-q[0]).max()
            if gap>.01:print('ARMS step at the join',key,round(float(gap),3))
            oq[j]=q;ol[j]=v[:,4:]
            for path,dat in(('rotation_quaternion',oq),('location',ol)):
                for i in range(dat.shape[1]):
                    if np.ptp(dat[:,i])<1e-7 and (pb+path,i) not in C:continue
                    write(cb,pb+path,i,allf,dat[:,i]);n+=1
    for o in D.objects:                                                      # the sleeve gives way when the hand arrives, not before
        if o.type=='MESH' and o.data.shape_keys and 'Hayt grips' in o.data.shape_keys.key_blocks:
            sk=o.data.shape_keys;newaction(sk,' | new clasp')
            for c in bag(sk).fcurves:
                if 'Hayt grips' in c.data_path:x=np.arange(6570,6673);u=np.clip((x-GRIP0)/(GRIP1-GRIP0),0,1);write(bag(sk),c.data_path,c.array_index,np.r_[5761,x],np.r_[0,u*u*(3-2*u)])
    print('ARMS curves',n)
def apply(walk=None,only_walk=False):
    W_=os.environ.get('WEAR')                                                # 'new' or 'old': the narrower Hayt in one of his two uniforms (wardrobe.py); empty: as in 1.6.17f
    if W_:
        import wardrobe,shoulders;wardrobe.apply(W_);t_=shoulders.TAG;import greens;greens.apply()
        for k_,f_ in(('WALK','walk%s.npz'%t_),('ARMS',shoulders.ARMS_FILE(W_)),('ROBE','robe%s.npz'%t_),('TAILS','tails%s.npz'%t_)):os.environ.setdefault(k_,str(HERE/'work'/f_))
    Q=np.load(walk or os.environ.get('WALK') or HERE/'work/walk.npz');root,rig,deck=D.objects['167 | Hayt'],D.objects['Hayt 1.6.2 rig'],D.objects['Palace landing decks | frame'];sc0=s.frame_current;fr=np.arange(F0,F1+1)
    # 1. where he is: one clean path, the small side corrections of 1.6.16b are folded in
    X=None;basis=[];allf=np.arange(5761,F1+1)
    for f in (6150,6300,6500,6672):
        s.frame_set(f);x=np.array(deck.matrix_world.inverted()@root.matrix_world@root.matrix_basis.inverted())
        assert X is None or np.abs(x-X).max()<2e-3,('the ground frame moves',np.abs(x-X).max());X=x
    old,new=newaction(root,' | new walk');cb=bag(root);C={(c.data_path,c.array_index):read(c,allf) for c in cb.fcurves};loc=np.stack([C['location',i]+C.get(('delta_location',i),0) for i in range(3)],1);eu=np.stack([C['rotation_euler',i]+C.get(('delta_rotation_euler',i),0*allf) for i in range(3)],1)
    for c in list(cb.fcurves):
        if c.data_path.startswith('delta'):cb.fcurves.remove(c)
    root.delta_location=(0,0,0);root.delta_rotation_euler=(0,0,0);sc=np.array(root.scale);k=np.searchsorted(allf,F0);b=inv(X)@Q['root']
    for i in range(len(fr)):
        m=Matrix(b[i].tolist());e=m.to_euler('XYZ',Matrix.Identity(3).to_euler() if i==0 else tuple_e);tuple_e=e;loc[k+i]=b[i,:3,3];eu[k+i]=e[:]
    d=eu[k]-eu[k-1];eu[k:]-=np.round(d/(2*np.pi))*2*np.pi
    for i in range(3):write(cb,'location',i,allf,loc[:,i]);write(cb,'rotation_euler',i,allf,eu[:,i])
    print('WALK root: largest step in place mm',round(float(np.abs(np.diff(loc[k+1:],axis=0)).max()*1500),1),'scale kept',np.abs(np.linalg.norm(b[0][:3,0])-sc[0])<1e-3)
    # 2. how he moves
    names=[q.name for q in rig.data.bones];par={q.name:(q.parent.name if q.parent else None) for q in rig.data.bones};B0={q.name:np.array(q.matrix_local) for q in rig.data.bones}
    old,new=newaction(rig,' | new walk and clasp');cb=bag(rig);Z={};eye=np.tile(np.eye(4),(len(fr),1,1));w=np.clip((fr-F0)/FADE,0,1)[:,None];cnt=0
    curves={(c.data_path,c.array_index):c for c in cb.fcurves}
    for b_ in names:
        pa=par[b_];key='G|'+b_
        if key in Q.files:g=Q[key].copy();g[:,:3,3]/=1.5
        elif 'L|'+b_ in Q.files:pg=Z[pa];l=Q['L|'+b_].copy();l[:,:3,3]/=1.5;g=pg@l
        else:g=Z[pa] if pa else eye
        Z[b_]=g;rest=inv(B0[pa])@B0[b_] if pa else B0[b_];up=Z[pa]@B0[pa] if pa else eye;bas=inv(rest)[None]@inv(up)@(g@B0[b_]);q=quat(bas);l=bas[:,:3,3];pb='pose.bones["%s"].'%b_;rig.pose.bones[b_].rotation_mode='QUATERNION'
        oq=np.stack([read(curves[pb+'rotation_quaternion',i],allf) if (pb+'rotation_quaternion',i) in curves else np.full(len(allf),float(i==0)) for i in range(4)],1);ol=np.stack([read(curves[pb+'location',i],allf) if (pb+'location',i) in curves else np.zeros(len(allf)) for i in range(3)],1)
        oq[k:]=nlerp(oq[k:],q,w);ol[k:]=ol[k:]*(1-w)+l*w
        for i in range(1,len(oq)):
            if oq[i]@oq[i-1]<0:oq[i]*=-1
        for path,dat in(('rotation_quaternion',oq),('location',ol)):
            for i in range(dat.shape[1]):
                if np.ptp(dat[:,i])<1e-7 and (pb+path,i) not in curves and abs(dat[0,i]-(path[0]=='r' and i==0))<1e-7:continue
                write(cb,pb+path,i,allf,dat[:,i]);cnt+=1
    print('WALK curves',cnt)
    # 3. boots bend at the ball of the foot
    for o in rig.children:
        if o.type!='MESH' or not(o.name.startswith('09d') or ('boot' in o.name and any(q in o.name for q in('boot 1','boot -1','sole')))):continue
        k_='l' if o.vertex_groups.get('foot_l') else 'r'
        if not o.vertex_groups.get('foot_'+k_):continue
        if o.vertex_groups.get('ball_'+k_):continue
        a=np.empty(len(o.data.vertices)*3,'f');o.data.vertices.foreach_get('co',a);a=a.reshape(-1,3)*1.5;an,ba=B0['foot_'+k_][:3,3]*1.5,B0['ball_'+k_][:3,3]*1.5;d=(ba-an)*[1,1,0];d/=np.linalg.norm(d);y=(a-an)@d;yb=(ba-an)@d;t=np.clip((y-yb+.022)/.048,0,1);wb=t*t*(3-2*t);fg=o.vertex_groups['foot_'+k_];bg=o.vertex_groups.new(name='ball_'+k_);lv=np.round(wb*40).astype(int);fw=np.zeros(len(a))
        for v in o.data.vertices:
            for g in v.groups:
                if g.group==fg.index:fw[v.index]=g.weight
        for l in range(1,41):
            idx=np.where((lv==l)&(fw>.01))[0]
            for u in np.unique(np.round(fw[idx],2)):
                j=idx[np.round(fw[idx],2)==u].tolist();bg.add(j,float(u*l/40),'REPLACE');fg.add(j,float(u*(1-l/40)),'REPLACE')
    for name in(() if only_walk else ('arms','tails','robe','sway') if W_ else ('arms','robe','sway')):
        f=globals().get('apply_'+name)
        if f:f()
    s.frame_set(sc0)
if __name__=='__main__':
    out=Path(sys.argv[sys.argv.index('--')+1]);assert not out.exists(),'never overwrite';apply();bpy.context.preferences.filepaths.save_version=0;bpy.context.preferences.filepaths.file_preview_type='NONE';bpy.ops.wm.save_as_mainfile(filepath=str(out),compress=True);print('SAVED',out)
