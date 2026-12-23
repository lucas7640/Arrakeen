# 1.6.11g step 2: the new Hayt on the old Hayt's walk, and Paul's wrapped arm in the clasp.
# blender -b G1.blend -P build2.py -- OUT.blend
from pathlib import Path
HERE=Path(__file__).resolve().parent;exec((HERE/'lib.py').read_text('utf8'));exec((HERE/'rigging.py').read_text('utf8'));MS=HERE.parent
CL=json.loads((HERE/'clasp.json').read_text('utf8'))
reg=D.texts['1.6.11g | Old and new parts'];J=json.loads(reg.as_string());s.frame_set(5761);ups=bpy.context.view_layer.update;ups()
Q=np.load(HERE/'work/oldrig.npz');fr=Q['fr'];n=len(fr);old=lambda k:Q[k]
def bring(path,name,pre):
    with D.libraries.load(str(path)) as (a,b):b.collections=[name]
    return b.collections[0]
# ================================================================ Hayt
root=D.objects['167 | Hayt'];OH=[o for o in root.children_recursive if o.type!='EMPTY' and not o.hide_render];hc=newcoll('1.6.11g | Hayt');src=bring(MS/'Cast162/Hayt_162_white02.blend','Hayt','');hc.children.link(src);ups()
part=lambda t:next(o for o in src.all_objects if o.name.startswith('Hayt | '+t) and o not in OH)
K=Figure('Hayt 1.6.2',HERE/'work/rig_Hayt.blend',hc,part('hands'));K.S=np.eye(4);ey=wc(part('eyes'));mid=ey[:,0].mean()
for n_,m_ in (('eye_l',ey[:,0]>mid),('eye_r',ey[:,0]<=mid)):K.add_bone(n_,'head',((ey[m_].min(0)+ey[m_].max(0))/2).tolist())
full=[];ALLP=[];ALLW=[]
for o in list(src.all_objects):
    nm=o.name.split('| ')[-1]
    if o.type=='EMPTY':continue
    if o.hide_render:
        if nm.startswith(('guides','scalp')):K.to_bone(o,'head')
        continue
    full.append(o)
    if o.type=='CURVES':K.to_bone(o,'head');continue
    a=wc(o)
    if nm.startswith('eyes'):W=np.zeros((len(a),len(K.names)));W[a[:,0]>mid,K.names.index('eye_l')]=1;W[a[:,0]<=mid,K.names.index('eye_r')]=1
    elif nm.startswith('teeth'):W=np.tile(K.only(head=1),(len(a),1))
    elif nm.startswith(('standing collar','inner collar','collar','yoke')):W=np.tile(K.only(spine_03=1),(len(a),1))
    elif nm.startswith(('sash','Guild clasp')):W=np.tile(K.only(spine_01=1),(len(a),1))
    elif nm.startswith('cuff'):W=np.tile(K.only(**{'lowerarm_l' if a[:,0].mean()>0 else 'lowerarm_r':1}),(len(a),1))
    elif nm.startswith(('coat skirt','coat hem')):
        t=ease(-a[:,2],-.76,-.52)*.96;sx=ease(a[:,0],-.085,.085);W=np.zeros((len(a),len(K.names)));W[:,K.names.index('thigh_l')]=t*sx;W[:,K.names.index('thigh_r')]=t*(1-sx);W[:,K.names.index('pelvis')]=1-t
    else:
        W=K.weights(a)
        for sd in 'lr':W[:,K.names.index('foot_'+sd)]+=W[:,K.names.index('ball_'+sd)];W[:,K.names.index('ball_'+sd)]=0
        if nm.startswith('head'):
            t=ease(a[:,2],1.065,1.105)[:,None];W=W*(1-t)+K.only(head=1)*t
        elif nm.startswith('hands'):pass
        elif len(a)<9000 or 'board' in nm or nm.startswith(('boot strap','boot band','boot trim')):W=np.tile(W.mean(0)/W.mean(0).sum(),(len(a),1))
        elif nm.startswith('coat'):W=K.smooth(o.data,W,60)
        elif nm.startswith('trousers'):W=K.smooth(o.data,W,40)
        else:W=K.smooth(o.data,W,15)
    st=max(1,len(a)//6000);ALLP.append(a[::st]);ALLW.append(W[::st]);K.skin(o,W);print('SKIN',nm,len(a),round(time.time()-T0),flush=True)
# distant version
with D.libraries.load(str(HERE/'work/hayt_far.blend')) as (a_,b_):b_.objects=list(a_.objects)
far=b_.objects[0];hc.objects.link(far);far.name='1.6.11g | Hayt, distant';far.data.materials.clear();far.data.materials.append(D.materials['1.6.11g | People, baked colours']);AP=np.concatenate(ALLP);AW=np.concatenate(ALLW);kd=KDTree(len(AP));[kd.insert(p,i) for i,p in enumerate(AP.tolist())];kd.balance();a=coords(far.data);K.skin(far,AW[[kd.find(p)[1] for p in a.tolist()]])
hr=part('hair');ups();dg=bpy.context.evaluated_depsgraph_get();hd=hr.data;off_=np.empty(len(hd.curves)+1,'i');hd.curve_offset_data.foreach_get('value',off_);pp=np.empty(len(hd.points)*3,'f');hd.points.foreach_get('position',pp);pp=pp.reshape(-1,3);V_=[];F_=[]
for c in range(0,len(hd.curves),max(1,len(hd.curves)//320)):
    q=pp[off_[c]:off_[c+1]];q=q[np.linspace(0,len(q)-1,7).astype(int)];sd=unit(np.cross(q[-1]-q[0],q[0]-np.array([0,-.045,1.19]))+1e-6)*.0075;b0=len(V_)
    for i,p in enumerate(q):k_=1-.6*(i/6)**2;V_+=[p-sd*k_,p+sd*k_]
    F_+=[(b0+2*i,b0+2*i+1,b0+2*i+3,b0+2*i+2) for i in range(6)]
hm=D.meshes.new('Hayt distant hair');hm.from_pydata([tuple(map(float,v)) for v in V_],[],F_);ho=D.objects.new('1.6.11g | Hayt, distant hair',hm);hc.objects.link(ho);mt=D.materials.new('1.6.11g | Hayt distant hair');mt.use_nodes=True;pb=next(q for q in mt.node_tree.nodes if q.type=='BSDF_PRINCIPLED');pb.inputs['Base Color'].default_value=(.022,.014,.010,1);pb.inputs['Roughness'].default_value=.5;hm.materials.append(mt);K.to_bone(ho,'head')
K.arm.parent=root;K.arm.matrix_parent_inverse=Matrix();K.arm.matrix_basis=Matrix()
# movement
G={};I=np.repeat(np.eye(4)[None],n,0);br=old('Breath');G['spine_03']=br;H=K.head;down=np.array([0,0,-1.])
def joint(R,A,p0,p1):
    """rotation R (n,3,3) after the fixed correction A, joint p0 placed at p1 (n,3)"""
    M4=np.zeros((n,4,4));M4[:,3,3]=1;M4[:,:3,:3]=R@A;M4[:,:3,3]=p1-np.einsum('nij,j->ni',M4[:,:3,:3],p0);return M4
def carry(M4,p):return np.einsum('nij,j->ni',M4[:,:3,:3],p)+M4[:,:3,3]
for sd,g in (('_l','1'),('_r','-1')):
    A=between(H('calf'+sd)-H('thigh'+sd),down);T_=joint(old('Leg'+g)[:,:3,:3],A,H('thigh'+sd),np.tile(H('thigh'+sd),(n,1)));A=between(H('foot'+sd)-H('calf'+sd),down);C_=joint(old('Boot'+g)[:,:3,:3],A,H('calf'+sd),carry(T_,H('calf'+sd)));Ft=joint(old('Boot'+g)[:,:3,:3],np.eye(3),H('foot'+sd),carry(C_,H('foot'+sd)));G['thigh'+sd],G['calf'+sd],G['foot'+sd]=T_,C_,Ft
    sg=1 if sd=='_l' else -1;uo=unit([sg*.060,.004,-.1535]);fo=unit([sg*.02,-.17,-1]);U_=joint(br[:,:3,:3]@old('Upper'+g)[:,:3,:3],between(H('lowerarm'+sd)-H('upperarm'+sd),uo),H('upperarm'+sd),carry(br,H('upperarm'+sd)));Fo=joint(br[:,:3,:3]@old('Fore'+g)[:,:3,:3] if g=='1' else br[:,:3,:3]@np.where((fr<6552)[:,None,None],old('Fore-1')[:,:3,:3],old('Fore-1')[6551-5761][:3,:3]),between(H('hand'+sd)-H('lowerarm'+sd),fo),H('lowerarm'+sd),carry(U_,H('lowerarm'+sd)))
    if g=='-1':
        i0=6551-5761;R=old('Upper-1')[:,:3,:3].copy();R[i0:]=R[i0];U_=joint(br[:,:3,:3]@R,between(H('lowerarm_r')-H('upperarm_r'),uo),H('upperarm_r'),carry(br,H('upperarm_r')));Fo[:,:3,3]=carry(U_,H('lowerarm_r'))-np.einsum('nij,j->ni',Fo[:,:3,:3],H('lowerarm_r'))
    G['upperarm'+sd],G['lowerarm'+sd],G['hand'+sd]=U_,Fo,Fo.copy()
fix=rotv((0,0,1),CL['face']);gz=old('Gaze')[:,:3,:3];fc_=old('Focus')[:,:3,:3];nk=np.array([slerp(np.eye(3),r@fix,.45) for r in gz]);Nk=joint(nk,np.eye(3),H('neck_01'),carry(br,H('neck_01')));Hd=joint(gz,fix,H('head'),carry(Nk,H('head')));G['neck_01'],G['head']=Nk,Hd
for e in('eye_l','eye_r'):G[e]=joint(fc_,rotv((0,0,1),CL['eyes']),H(e),carry(Hd,H(e)))
w=ease(fr,6552,6588);og=old('Hayt_o_grip')[:,:3,3];fin=np.array(CL['hayt_wrist']);hf=handframe(K,'_r');tf=np.stack([unit(CL['hayt_across']),unit(CL['hayt_forward']),np.cross(unit(CL['hayt_across']),unit(CL['hayt_forward']))],1);Rh=tf@hf.T
for i in np.where(w>0)[0]:G['upperarm_r'][i],G['lowerarm_r'][i],G['hand_r'][i]=arm_to(K,'_r',G['upperarm_r'][i],G['lowerarm_r'][i],G['hand_r'][i],og[i]+(fin-og[-1])*w[i],Rh,w[i],CL['hayt_pole'])
G0={b:v.copy() for b,v in G.items()}
#CLASPSOLVE
cw=ease(fr,6570,6592);open_=np.sin(np.clip((fr-6556)/36,0,1)*pi)
def fingers(k,sf,H_,c):
    Z_={}
    for i in range(n):
        q=curl(k,sf,H_[i],1.,[[a*cw[i]-b*open_[i] for a,b in zip(r,CL['open'])] for r in c['curl']],spread=[v*cw[i] for v in c['spread']],thumb=[[v*cw[i] for v in t] for t in c['thumb']])
        for b,m4 in q.items():Z_.setdefault(b,np.zeros((n,4,4)))[i]=m4
    return Z_
G.update(fingers(K,'_r',G['hand_r'],CL['hayt_fingers']))
# feet on the ground: the soles stay exactly as high as the ground under them
sole={sd:wc_ for sd,wc_ in (('_l',None),('_r',None))};lo=np.full(n,9.)
for sd,g in(('_l','1'),('_r','-1')):
    q=coords(part('boot sole '+g).data);q=q[q[:,2]<.012];q=q[::max(1,len(q)//150)];z=np.einsum('nj,mj->nm',G['foot'+sd][:,2,:3],q)+G['foot'+sd][:,2,3:4];lo=np.minimum(lo,z.min(1))
olo=np.full(n,9.)
for g in('1','-1'):
    b=D.objects[f'Hayt | boot {g} sole'];q=coords(b.data);Mx=inv(old('Boot'+g)[0])@inv(np.array(root.matrix_world))@np.array(b.matrix_world);q=q@Mx[:3,:3].T+Mx[:3,3];q=q[::max(1,len(q)//200)];z=np.einsum('nj,mj->nm',old('Boot'+g)[:,2,:3],q)+old('Boot'+g)[:,2,3:4];olo=np.minimum(olo,z.min(1))
rz=old('rootw')[:,2,3];xy=np.array([(D.objects['Palace landing decks | frame'].matrix_world.inverted()@Vector(p))[:2] for p in old('rootw')[:,:3,3]]);stone=np.where((np.abs(xy[:,1]-67.84)<1.7)&(xy[:,0]<23.6),23.3635,23.354)/U;tgt=np.where(fr>6020,stone-rz,olo);j=(fr>6000)&(fr<6040);tgt[j]=np.convolve(np.pad(tgt,6,'edge'),np.ones(13)/13,'valid')[j];lift=np.convolve(np.pad(tgt-lo,1,'edge'),np.ones(3)/3,'valid');print('FEET old sole height mm',(olo[::100]*1500).round().tolist(),'lift mm',(lift[::60]*1500).round().tolist(),'largest step',round(float(np.abs(np.diff(lift)).max())*1500,1))
for b in list(G):G[b]=G[b].copy();G[b][:,2,3]+=lift
Rt=I.copy();Rt[:,2,3]=lift;G['Root']=Rt;pel=I.copy();pel[:,2,3]=lift;G['pelvis']=pel
G['upperarm_r'][:],=(G['upperarm_r'],);act=K.animate(fr,G)
def onoff(o,keys):
    for f,v in keys:o.hide_render=v;o.keyframe_insert('hide_render',frame=f)
    for l in o.animation_data.action.layers:
        for st in l.strips:
            for cb in st.channelbags:
                for fc in cb.fcurves:
                    if fc.data_path=='hide_render':
                        for kp in fc.keyframe_points:kp.interpolation='CONSTANT'
SW=CL['near_from']
for o in full:onoff(o,[(1,True),(SW,False)])
for o in (far,ho):onoff(o,[(1,False),(SW,True)])
J['old']['hayt']=[];J['new']['hayt']=[hc.name]
for o in OH:o.hide_render=True;J['old']['hayt'].append(o.name)
# ================================================================ Paul's arm in the clasp
proot=D.objects['167 | Paul'];pc=newcoll('1.6.11g | Paul, arm in the clasp');src=bring(MS/'Cast162/Paul_162_v03.blend','Paul','');ups();pp_=lambda t:next(o for o in src.all_objects if o.name.split('| ')[-1].startswith(t))
print('PAUL parts',[(o.name,len(o.data.vertices) if o.type=='MESH' else o.type) for o in src.all_objects][:60])
R_=Figure('Paul 1.6.2',HERE/'work/rig_Paul35.blend',pc,pp_('hands'));R_.S=np.eye(4);keep=[]
for o in list(src.all_objects):
    nm=o.name.split('| ')[-1]
    if o.type!='MESH' or o.hide_render or not nm.startswith(('hands','coat','forearm wrapping -1','palm wrapping -1','sleeve hem -1')):continue
    a=wc(o)
    if a[:,0].min()>-.05:continue
    W=R_.weights(a)
    if nm.startswith('coat'):          # the sleeve is what hangs together with the cuff below the armpit: it follows the arm only
        e=np.empty(len(o.data.edges)*2,'i');o.data.edges.foreach_get('vertices',e);e=e.reshape(-1,2);cuff=int(np.argmin(np.linalg.norm(a-(R_.head('lowerarm_r')*.5+R_.head('hand_r')*.5),axis=1)))
        for zc in (.93,.92,.91,.90,.89,.88,.87,.86,.85,.84,.82,.80):
            ok=a[:,2]<zc;f=e[ok[e].all(1)];g=np.arange(len(a))
            while True:
                q=np.minimum(g[f[:,0]],g[f[:,1]]);h=g.copy();np.minimum.at(h,f[:,0],q);np.minimum.at(h,f[:,1],q);h=h[h]
                if (h==g).all():break
                g=h
            sleeve=ok&(g==g[cuff])
            if a[sleeve,0].max()<-.06:break
        print('SLEEVE below',zc,int(sleeve.sum()),'x',a[sleeve,0].min().round(3),a[sleeve,0].max().round(3));armc=np.array([q.endswith('_r') and q.startswith(('upperarm','lowerarm')) for q in R_.names]);W[np.ix_(sleeve,~armc)]=0;none=sleeve&(W.sum(1)<.05);t_=ease(-a[:,2],-R_.head('lowerarm_r')[2]-.03,-R_.head('lowerarm_r')[2]+.03);W[none,R_.names.index('lowerarm_r')]=t_[none];W[none,R_.names.index('upperarm_r')]=1-t_[none];W/=np.maximum(W.sum(1,keepdims=True),1e-9)
    if nm.startswith(('coat','hooded')):W=R_.smooth(o.data,W,40)
    if nm.startswith('sleeve hem'):W=np.tile(W.mean(0),(len(a),1))
    pc.objects.link(o);R_.skin(o,W);aw=W[:,[R_.names.index(q) for q in R_.names if q.endswith('_r') and q.startswith(('upperarm','lowerarm','hand','index','middle','ring','pinky','thumb'))]].sum(1)
    import bmesh
    bm=bmesh.new();bm.from_mesh(o.data);bm.verts.ensure_lookup_table();bmesh.ops.delete(bm,geom=[bm.verts[int(i)] for i in np.where(~sleeve if nm.startswith('coat') else (a[:,0]>-.085)|(a[:,2]>1.02) if nm.startswith('hooded') else aw<.35)[0]],context='VERTS')
    if nm.startswith('coat'):          # the cut end runs on past the edge of the picture
        ed=[e for e in bm.edges if e.is_boundary and min(v.co.z for v in e.verts)>.84];r=bmesh.ops.extrude_edge_only(bm,edges=ed);nv=[v for v in r['geom'] if isinstance(v,bmesh.types.BMVert)];ax_=Vector(unit(R_.head('upperarm_r')-R_.head('lowerarm_r')).tolist());zm=max(v.co.z for v in nv)
        for v in nv:v.co+=ax_*(.20+zm-v.co.z)
        print('EXTEND',len(ed),'edges')
    bm.to_mesh(o.data);bm.free();keep.append(o);print('PAULARM',nm,len(a),'->',len(o.data.vertices))
BACK=np.array(Matrix.Translation((0,.053,0)));R_.arm.parent=proot;R_.arm.matrix_parent_inverse=Matrix();R_.arm.matrix_basis=Matrix(BACK.tolist());P2=inv(old('paulroot')@BACK);og=old('Paul_o_grip')[:,:3,3];fin=np.array(CL['paul_wrist']);hf=handframe(R_,'_r');GP={b:I.copy() for b in('upperarm_r','lowerarm_r','hand_r')};a_,f_=unit(CL['paul_across']),unit(CL['paul_forward']);tf=np.stack([a_,f_,np.cross(a_,f_)],1)
for i in range(n):
    if w[i]>0:
        t=og[i]+(fin-og[-1])*w[i];P4=P2[i];GP['upperarm_r'][i],GP['lowerarm_r'][i],GP['hand_r'][i]=arm_to(R_,'_r',np.eye(4),np.eye(4),np.eye(4),P4[:3,:3]@t+P4[:3,3],P4[:3,:3]@tf@hf.T,w[i],P4[:3,:3]@np.array(CL['paul_pole']))
GP.update(fingers(R_,'_r',GP['hand_r'],CL['paul_fingers']));R_.animate(fr,GP)
for o in keep:onoff(o,[(1,True),(6545,False)])
sir=[o for o in D.objects if o.name.startswith('167 | ') and not o.hide_render and o.users_collection and o.users_collection[0].name=='167 | Sirocco' and any(p and p.name in('167 | Paul • grip','167 | Hayt • grip','167 | Paul • sleeve','167 | Paul','167 | Hayt') for p in (o.parent,o.parent and o.parent.parent,o.parent and o.parent.parent and o.parent.parent.parent))];print('OLD CLASP',len(sir),[o.name for o in sir][:8])
J['old']['clasp']=[]
for o in sir:
    if o.type!='EMPTY':o.hide_render=True;J['old']['clasp'].append(o.name)
J['new']['clasp']=[pc.name]
for c in [c for c in D.collections if c.users==0]:D.collections.remove(c)
reg.clear();reg.write(json.dumps(J,indent=0,ensure_ascii=False))
import os
AX=None;SOFT=os.environ.get('THUMB')=='along'
if SOFT:                                       # 1.6.12: Paul's wide sleeve gives way under Hayt's grip
    T8=old('paulroot')[-1]@BACK;pw=np.array(CL['hayt_wrist'])+.075/U*np.array(CL['hayt_forward']);pr_=(inv((T8@GP['lowerarm_r'][-1])[None])[0]@np.append(pw,1.))[:3];e0,h0=R_.head('lowerarm_r'),R_.head('hand_r');ax8=unit(h0-e0);ln8=np.linalg.norm(h0-e0);tc=float((pr_-e0)@ax8)
    wr=next(o for o in keep if 'forearm wrapping' in o.name);b_=coords(wr.data);tb=(b_-e0)@ax8;rb=np.linalg.norm(b_-e0-tb[:,None]*ax8,axis=1);print('SLEEVEGRIP grip centre from elbow m',round(tc*U,3),'forearm m',round(ln8*U,3),'wrapping from',round(tb.min()*U,3),'to',round(tb.max()*U,3),'radius',np.percentile(rb*U,[5,50,95]).round(4).tolist())
    gr=np.linspace(tb.min(),tb.max(),12);Rg=np.array([np.percentile(rb[np.abs(tb-q)<.02/U],92) if (np.abs(tb-q)<.02/U).any() else np.percentile(rb,92) for q in gr])
    for o in keep:
        if not any(q in o.name for q in('coat','sleeve hem')):continue
        a=coords(o.data);t8=(a-e0)@ax8;v8=a-e0-t8[:,None]*ax8;r8=np.linalg.norm(v8,axis=1);R8=np.interp(t8,gr,Rg)+.005/U;q8=ease(t8*U,-.05,.05);nr=np.where(r8>R8,R8+(r8-R8)*.10,r8);b8=a+v8/np.maximum(r8,1e-9)[:,None]*((nr-r8)*q8)[:,None]
        o.shape_key_add(name='Basis');sk=o.shape_key_add(name='Hayt grips');sk.data.foreach_set('co',b8.astype('f').ravel());last=None
        for i in range(n):
            v=float(cw[i])
            if last is None or abs(v-last)>1e-4 or i==n-1:sk.value=v;sk.keyframe_insert('value',frame=int(fr[i]))
            last=v
        CAP=lambda p:(lambda d_:float(np.linalg.norm(d_-(d_@ax8)*ax8)-np.interp(d_@ax8,gr,Rg)-.007/U))((M9@np.append(p,1.))[:3]-e0);M9=inv((T8@GP['lowerarm_r'][-1])[None])[0]
        print('SLEEVEGRIP',o.name,'largest give mm',round(float(np.linalg.norm(b8-a,axis=1).max())*1500))
# both hands close until the fingers touch
def shut(k,sf,H_,tree,To):
    fr_=handframe(k,sf);sg=-1 if sf=='_r' else 1;ap=lambda M4,p:M4[:3,:3]@p+M4[:3,3];W4=To@H_;near=lambda p:tree.find_nearest(Vector(ap(W4,p).tolist()))[3];out=[];sam=np.linspace(.2,1,5)
    FP=[]
    for i,f in enumerate(FN):
        k_=(.92,.97,.92,.80)[i];rad=[.0092*k_/U,.0084*k_/U,.0076*k_/U];J_=[k.head(f'{f}_0{j}{sf}') for j in(1,2,3)];b3=k.arm.data.bones[f'{f}_03{sf}'];J_.append(np.array(b3.tail_local));ang=[-14.,-8.,-6.] if SOFT else [-26.,-38.,-28.];M4=np.eye(4)
        for j,cap in enumerate((62,70,50)):
            while ang[j]<cap:
                T4=M4@about(rotv(fr_[:,0],sg*(ang[j]+2)),J_[j]);d=min(CAP(ap(W4,ap(T4,J_[j]+(J_[j+1]-J_[j])*q))) if SOFT and k is K else near(ap(T4,J_[j]+(J_[j+1]-J_[j])*q)) for q in sam)
                if d<rad[j]+.0004:break
                ang[j]+=2
            M4=M4@about(rotv(fr_[:,0],sg*ang[j]),J_[j]);FP+=[ap(M4,J_[j]+(J_[j+1]-J_[j])*q) for q in np.linspace(.15,1,5)]
        out.append(ang if ang[0]<62 or ang[1]<70 else ([-10.,-4.,0.] if os.environ.get('THUMB')=='along' else [12.,20.,14.]))
    J_=[k.head(f'thumb_0{j}{sf}') for j in(1,2,3)]+[np.array(k.arm.data.bones['thumb_03'+sf].tail_local)];FL=unit(np.cross(J_[2]-J_[1],J_[3]-J_[2]));best=None
    def chain(v):
        M4=about(rotv(fr_[:,0],v[0])@rotv(fr_[:,1],v[1])@rotv(fr_[:,2],v[2]),J_[0]);q=[ap(M4,J_[0]),ap(M4,J_[1])];M5=M4@about(rotv(FL,v[3]),J_[1]);q.append(ap(M5,J_[2]));M6=M5@about(rotv(FL,v[4]),J_[2]);q.append(ap(M6,J_[3]));return q,(M4,M5,M6)
    R3=[.011/U*.9,.0105/U*.9,.0088/U*.9]
    def cost(v):
        q,_=chain(v);c=0
        for j in range(3):
            ds=[near(q[j]+(q[j+1]-q[j])*t_) for t_ in(.4,.7,.97)];c+=6*max(0,R3[j]-min(ds))
            if j==2:c+=abs(ds[-1]-R3[2])
        c+=.25*max(0,ap(W4,q[3])[2]-ap(W4,q[1])[2]+.004)
        if AX is not None and k is K:
            dv=ap(W4,q[3])-ap(W4,q[1]);c+=.004*(1-float(unit(dv)@AX))
        if SOFT:
            S8=np.concatenate([q[j]+(q[j+1]-q[j])*np.array([[.3],[.65],[1.]]) for j in(1,2)]);dm=np.linalg.norm(S8[:,None]-np.array(FP)[None],axis=2).min();c+=8*max(0,.017/U-dm)
        return c+1.2e-5*float(np.abs(v)@np.array([.6,.6,1.,.5,.5]))
    rg=np.random.default_rng(3);L_=np.array([45,60,30,55,60.]);C_=[np.zeros(5)]+[rg.uniform(-1,1,5)*L_*[1,1,1,.7,.7] for _ in range(500)];C_.sort(key=cost)
    for v0 in C_[:6]:
        v=v0.copy();c=cost(v);st=10.
        while st>.7:
            im=False
            for i in range(5):
                for g_ in(1,-1):
                    t_=v.copy();t_[i]=np.clip(t_[i]+g_*st,-L_[i],L_[i]);q=cost(t_)
                    if q<c-1e-7:v,c,im=t_,q,True
            if not im:st/=2
        if best is None or c<best[0]:best=(c,v)
    print('CLOSE',k.name,'fingers',out,'thumb',best[1].round().tolist(),'cost mm',round(best[0]*1500,1),flush=True);v=best[1];mid=chain(v);return out,mid[1],J_,FL,v
def soup_(objs):
    dg=bpy.context.evaluated_depsgraph_get();RI=root.matrix_world.inverted();V_=[];F_=[];n0=0
    for o in objs:
        me=o.evaluated_get(dg).to_mesh();a=coords(me);Mx=np.array(RI@o.matrix_world);a=a@Mx[:3,:3].T+Mx[:3,3];V_.append(a);F_+=[tuple(i+n0 for i in p.vertices) for p in me.polygons];n0+=len(a)
    return BVHTree.FromPolygons(np.concatenate(V_).tolist(),F_)
s.frame_set(6672);ups();tp=soup_(keep);th=soup_([o for o in full if o.type=='MESH' and o.name.split('| ')[-1].startswith(('cuff -1','cuff ring -1','cuff strap -1','cuff buckle -1','coat.','coat','hands')) and 'skirt' not in o.name and 'hem' not in o.name])
def redo(k,sf,GG,tree,To):
    c,_,J_,FL,v=shut(k,sf,GG['hand'+sf][-1],tree,To);fr_=handframe(k,sf);Z_={}
    for i in range(n):
        H_=GG['hand'+sf][i];q=cw[i];op=open_[i]*(1-q)
        Z_i=curl(k,sf,H_,1.,[[a*q-b*op for a,b in zip(r,CL['open'])] for r in c],spread=[0]*4)
        M4=about(rotv(fr_[:,0],v[0]*q)@rotv(fr_[:,1],v[1]*q)@rotv(fr_[:,2],v[2]*q),J_[0]);M5=M4@about(rotv(FL,v[3]*q),J_[1]);M6=M5@about(rotv(FL,v[4]*q),J_[2])
        for j,m4 in enumerate((M4,M5,M6)):Z_i[f'thumb_0{j+1}{sf}']=H_@m4
        for b,m4 in Z_i.items():Z_.setdefault(b,np.zeros((n,4,4)))[i]=m4
    GG.update(Z_);a0=k.arm.animation_data.action;k.animate(fr,GG);D.actions.remove(a0)
import os
if os.environ.get('THUMB')=='along':
    T9=old('paulroot')[-1]@BACK;h9=lambda b:(T9@GP[b][-1]@np.append(R_.head(b),1.))[:3];AX=unit(h9('lowerarm_r')-h9('hand_r'));print('CLOSE axis to elbow',AX.round(2).tolist())
redo(K,'_r',G,tp,np.eye(4));print('CLOSE thumb clear of own fingers is part of the search') if SOFT else None;redo(R_,'_r',GP,th,old('paulroot')[-1]@BACK);s.frame_set(6671)
# numbers: hands against each other at the end
s.frame_set(6672);ups();dg=bpy.context.evaluated_depsgraph_get();RI=root.matrix_world.inverted()
def ev(o):e=o.evaluated_get(dg);me=e.to_mesh();a=coords(me);Mx=np.array(RI@o.matrix_world);return a@Mx[:3,:3].T+Mx[:3,3],[tuple(p.vertices) for p in me.polygons]
hh=next(o for o in full if '| hands' in o.name);A_,Fa=ev(hh);A_r=A_[A_[:,0]<.12]
for o in keep:
    B_,Fb=ev(o);t=BVHTree.FromPolygons(B_.tolist(),Fb);q=A_r[::12];h=[t.find_nearest(Vector(p)) for p in q.tolist()];d=np.array([(1 if (Vector(p)-k[0]).dot(k[1])>0 else -1)*k[3] for p,k in zip(q.tolist(),h)]);print('CONTACT',o.name,'Hayt hand to it, mm: nearest',round(float(np.abs(d).min())*1500,1),'deepest',round(float(d.min())*1500,1),'share inside',round(float((d<-.0007).mean()),3),'share within 4 mm',round(float((np.abs(d)<.0027).mean()),3))
save(Path(args[0]))