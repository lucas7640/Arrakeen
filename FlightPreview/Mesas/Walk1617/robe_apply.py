# The moving robe inside Blender: the cloth run is kept in the file as one hidden mesh, a small node group lays the fine skirt and its gold hem on it, also between frames.
import bpy,numpy as np
from pathlib import Path
HERE=Path(__file__).resolve().parent;D=bpy.data;U=1.5
def coords(me):
    a=np.empty(len(me.vertices)*3,'f');me.vertices.foreach_get('co',a);return a.reshape(-1,3).astype(float)
def frames_of(P):
    """directions along the columns, down the rows, and straight out, per point"""
    tu=np.zeros_like(P);tv=np.zeros_like(P);tu[:,1:-1]=P[:,2:]-P[:,:-2];tu[:,0]=P[:,1]-P[:,0];tu[:,-1]=P[:,-1]-P[:,-2];tv[1:-1]=P[2:]-P[:-2];tv[0]=P[1]-P[0];tv[-1]=P[-1]-P[-2];n=np.cross(tu,tv);un=lambda v:v/np.maximum(np.linalg.norm(v,axis=2,keepdims=True),1e-9);return un(tu),un(tv),un(n)
def cr(t):return np.stack([-.5*t+t*t-.5*t**3,1-2.5*t*t+1.5*t**3,.5*t+2*t*t-1.5*t**3,-.5*t*t+.5*t**3],-1)
def sample(P,r,c):
    nr,nc=P.shape[:2];i=np.clip(np.floor(r).astype(int),0,nr-2);j=np.clip(np.floor(c).astype(int),0,nc-2);a,b=cr(r-i),cr(c-j);o=np.zeros((len(r),3))
    for x in range(4):
        for y in range(4):o+=(a[:,x]*b[:,y])[:,None]*P[np.clip(i+x-1,0,nr-1),np.clip(j+y-1,0,nc-1)]
    return o
def bil(P,r,c):
    nr,nc=P.shape[:2];i=np.clip(np.floor(r).astype(int),0,nr-2);j=np.clip(np.floor(c).astype(int),0,nc-2);a,b=(r-i)[:,None],(c-j)[:,None];return (P[i,j]*(1-b)+P[i,j+1]*b)*(1-a)+(P[i+1,j]*(1-b)+P[i+1,j+1]*b)*a
def setattr_(me,n,kind,v):
    if n in me.attributes:me.attributes.remove(me.attributes[n])
    a=me.attributes.new(n,kind,'POINT');a.data.foreach_set('vector' if kind=='FLOAT_VECTOR' else 'value',np.asarray(v,'f').ravel())
def along_border(me,hv,bi,bp):
    # which border point of the skirt each hem point belongs to. In front two layers lie on each other, so nearest alone mixes them up: the hem is followed along its own edges instead
    top=bi[:,0]==0;bot=bi[:,0]==150;lft=bi[:,1]==0;per=np.where(top,bi[:,1],np.where(bi[:,1]==470,470+bi[:,0],np.where(bot,470+150+(470-bi[:,1]),470+150+470+(150-bi[:,0])))).astype(float);tot=2*(470+150)
    D2=np.concatenate([((q[:,None]-bp[None])**2).sum(2) for q in np.array_split(hv,12)]);d=np.sqrt(D2);dm=d.min(1);near=d.argmin(1);cand=[np.where(d[i]<dm[i]+.012)[0] for i in range(len(hv))];gap=lambda a,b:np.abs((a-b+tot/2)%tot-tot/2)
    spread=np.array([gap(per[c],per[near[i]]).max() for i,c in enumerate(cand)]);e=np.empty(len(me.edges)*2,'i');me.edges.foreach_get('vertices',e);e=e.reshape(-1,2);nb=[[] for _ in hv]
    for a,b in e.tolist():nb[a].append(b);nb[b].append(a)
    out=near.copy();done=spread<12;todo=list(np.where(done)[0]);n0=int((~done).sum());ch=0;import collections;q=collections.deque(todo)
    while q:
        a=q.popleft()
        for b in nb[a]:
            if done[b]:continue
            c=cand[b];j=c[(gap(per[c],per[out[a]])*.004+d[b][c]).argmin()];ch+=int(gap(per[j],per[near[b]])>12);out[b]=j;done[b]=True;q.append(b)
    L=gap(per[out[e[:,0]]],per[out[e[:,1]]]);print('ROBE hem points in doubt',n0,'moved to the other layer',ch,'never reached',int((~done).sum()),'edges that still jump',int((L>14).sum()));return out
def nodes(cache,nr,nc,f0,nf):
    """builds the node group"""
    t=D.node_groups.new('Walk 1617 | Robe follows the cloth','GeometryNodeTree');t.is_modifier=True;t.interface.new_socket(name='Geometry',in_out='INPUT',socket_type='NodeSocketGeometry');t.interface.new_socket(name='Geometry',in_out='OUTPUT',socket_type='NodeSocketGeometry');N=t.nodes;ln=t.links.new;pos=[0]
    def new(k,**kw):
        n=N.new(k);n.location=(180*(pos[0]//12),-160*(pos[0]%12));pos[0]+=1
        for a,b in kw.items():setattr(n,a,b)
        return n
    def put(x,sk):
        if hasattr(x,'links'):ln(x,sk)
        else:sk.default_value=x
    def M(op,a,b=0.,c=None):
        n=new('ShaderNodeMath',operation=op);put(a,n.inputs[0]);put(b,n.inputs[1])
        if c is not None:put(c,n.inputs[2])
        return n.outputs[0]
    def V(op,a,b=(0,0,0),sc=None):
        n=new('ShaderNodeVectorMath',operation=op);put(a,n.inputs[0])
        if op!='NORMALIZE' and op!='SCALE':put(b,n.inputs[1])
        if sc is not None:put(sc,n.inputs[3])
        return n.outputs[0]
    gi=new('NodeGroupInput');go=new('NodeGroupOutput');oi=new('GeometryNodeObjectInfo');oi.inputs['Object'].default_value=cache;oi.transform_space='ORIGINAL';cg=oi.outputs['Geometry'];ip=new('GeometryNodeInputPosition').outputs[0]
    fr=M('MINIMUM',M('MAXIMUM',M('SUBTRACT',new('GeometryNodeInputSceneTime').outputs['Frame'],float(f0)),0.),nf-1.001);k0=M('FLOOR',fr);kf=M('SUBTRACT',fr,k0);base=M('MULTIPLY',k0,float(nr*nc))
    def pick(geo,val,idx,typ='FLOAT_VECTOR'):
        n=new('GeometryNodeSampleIndex',data_type=typ,domain='POINT',clamp=True);ln(geo,n.inputs['Geometry']);put(val,n.inputs['Value']);put(idx,n.inputs['Index']);return n.outputs[0]
    # the cage for this moment
    gr=new('GeometryNodeMeshLine',mode='OFFSET');gr.inputs['Count'].default_value=nr*nc;ix=new('GeometryNodeInputIndex').outputs[0];a=pick(cg,ip,M('ADD',ix,base));b=pick(cg,ip,M('ADD',ix,M('ADD',base,float(nr*nc))));mix=V('ADD',V('SCALE',a,sc=M('SUBTRACT',1.,kf)),V('SCALE',b,sc=kf))
    sp=new('GeometryNodeSetPosition');ln(gr.outputs[0],sp.inputs['Geometry']);ln(mix,sp.inputs['Position']);cage=sp.outputs[0]
    col=M('MODULO',ix,float(nc));row=M('FLOOR',M('DIVIDE',M('ADD',ix,.5),float(nc)));idx=lambda r,c:M('ADD',M('MULTIPLY',r,float(nc)),c);lo=lambda x:M('MAXIMUM',x,0.)
    def dif(p,q):return V('NORMALIZE',V('SUBTRACT',p,q))
    tu=dif(pick(cage,ip,idx(row,M('MINIMUM',M('ADD',col,1.),nc-1.))),pick(cage,ip,idx(row,lo(M('SUBTRACT',col,1.)))));tv=dif(pick(cage,ip,idx(M('MINIMUM',M('ADD',row,1.),nr-1.),col)),pick(cage,ip,idx(lo(M('SUBTRACT',row,1.)),col)))
    def store(geo,name,val):
        n=new('GeometryNodeStoreNamedAttribute',data_type='FLOAT_VECTOR',domain='POINT');ln(geo,n.inputs['Geometry']);n.inputs['Name'].default_value=name;ln(val,n.inputs['Value']);return n.outputs[0]
    cage2=store(store(cage,'tu',tu),'tv',tv)
    def named(n):x=new('GeometryNodeInputNamedAttribute',data_type='FLOAT_VECTOR');x.inputs['Name'].default_value=n;return x.outputs['Attribute']
    # the fine cloth on the cage
    rc=new('ShaderNodeSeparateXYZ');ln(named('robe_rc'),rc.inputs[0]);r,c=rc.outputs[0],rc.outputs[1];i=M('MINIMUM',M('FLOOR',r),nr-2.);j=M('MINIMUM',M('FLOOR',c),nc-2.);a,b=M('SUBTRACT',r,i),M('SUBTRACT',c,j)
    def cub(t_):
        t2=M('MULTIPLY',t_,t_);t3=M('MULTIPLY',t2,t_);return [M('ADD',M('MULTIPLY',t_,-.5),M('MULTIPLY_ADD',t3,-.5,t2)),M('ADD',1.,M('ADD',M('MULTIPLY',t2,-2.5),M('MULTIPLY',t3,1.5))),M('ADD',M('MULTIPLY',t_,.5),M('ADD',M('MULTIPLY',t2,2.),M('MULTIPLY',t3,-1.5))),M('ADD',M('MULTIPLY',t2,-.5),M('MULTIPLY',t3,.5))]
    A,B=cub(a),cub(b);clampr=lambda x:M('MINIMUM',lo(x),nr-1.);clampc=lambda x:M('MINIMUM',lo(x),nc-1.);R=[clampr(M('ADD',i,float(x-1))) for x in range(4)];Cc=[clampc(M('ADD',j,float(x-1))) for x in range(4)];tot=None
    for x in range(4):
        rowsum=None
        for y in range(4):
            q=V('SCALE',pick(cage2,ip,idx(R[x],Cc[y])),sc=B[y]);rowsum=q if rowsum is None else V('ADD',rowsum,q)
        q=V('SCALE',rowsum,sc=A[x]);tot=q if tot is None else V('ADD',tot,q)
    def bl(name):
        f=named(name);o=None
        for x,wa in((1,M('SUBTRACT',1.,a)),(2,a)):
            for y,wb in((1,M('SUBTRACT',1.,b)),(2,b)):
                q=V('SCALE',pick(cage2,f,idx(R[x],Cc[y])),sc=M('MULTIPLY',wa,wb));o=q if o is None else V('ADD',o,q)
        return V('NORMALIZE',o)
    Tu,Tv=bl('tu'),bl('tv');Nn=V('NORMALIZE',V('CROSS_PRODUCT',Tu,Tv));of=new('ShaderNodeSeparateXYZ');ln(named('robe_off'),of.inputs[0]);final=V('ADD',tot,V('ADD',V('SCALE',Tu,sc=of.outputs[0]),V('ADD',V('SCALE',Tv,sc=of.outputs[1]),V('SCALE',Nn,sc=of.outputs[2]))))
    st=new('GeometryNodeSetPosition');ln(gi.outputs[0],st.inputs['Geometry']);ln(final,st.inputs['Position']);ln(st.outputs[0],go.inputs[0]);return t
def apply(path=None):
    p=Path(path or HERE/'work/robe_mended.npz')
    if not p.exists():print('ROBE no cloth run yet');return
    Z=np.load(p);P=Z['P'];nr,nc,f0=int(Z['nr']),int(Z['nc']),int(Z['f0']);nf=len(P);G=np.load(HERE/'work'/('skirt_grid%s.npz'%__import__('shoulders').TAG if __import__('os').environ.get('WEAR') else 'skirt_grid.npz'));rig=D.objects['Hayt 1.6.2 rig'];wn='Hayt | old uniform';pool=set(D.collections[wn].objects) if wn in D.collections else set(rig.children);part=lambda t:next(o for o in rig.children if o in pool and o.name.startswith('Hayt | '+t))
    me=D.meshes.new('Hayt | robe cloth run');me.vertices.add(nf*nr*nc);me.vertices.foreach_set('co',(P/U).astype('f').ravel());co=D.objects.new('Hayt | robe cloth run (data only)',me);co.hide_render=True;co.hide_viewport=False;co.display_type='BOUNDS'
    sk,hem=part('coat skirt'),part('coat hem edge');sk.users_collection[0].objects.link(co);co.parent=rig;co.hide_select=True
    P0=G['mid'][::3,::2];tu,tv,nn=frames_of(P0);R,C=np.meshgrid(np.arange(151)/3,np.arange(471)/2,indexing='ij');g,h=G['G'],int(G['h']);v=coords(sk.data)*U;rc=np.zeros((len(v),3));off=np.zeros((len(v),3))
    for ids in(g,g+h):
        i=ids.ravel();r,c=R.ravel(),C.ravel();b=sample(P0,r,c);a_,b_=bil(tu,r,c),bil(tv,r,c);a_/=np.linalg.norm(a_,axis=1,keepdims=True);b_/=np.linalg.norm(b_,axis=1,keepdims=True);n_=np.cross(a_,b_);n_/=np.linalg.norm(n_,axis=1,keepdims=True);d=v[i]-b;F=np.stack([a_,b_,n_],2);rc[i,0],rc[i,1]=r,c;off[i]=np.linalg.solve(F,d[:,:,None])[:,:,0]
    print('ROBE offsets of the fine cloth mm, typical',np.abs(np.median(np.abs(off),axis=0)*1000).round(2),'largest',np.abs(off).max(0).round(4)*1000);setattr_(sk.data,'robe_rc','FLOAT_VECTOR',rc);setattr_(sk.data,'robe_off','FLOAT_VECTOR',off/U)
    hv=coords(hem.data)*U;border=np.zeros((151,471),bool);border[[0,-1]]=True;border[:,[0,-1]]=True;bi=np.argwhere(border);bp=G['mid'][bi[:,0],bi[:,1]];near=along_border(hem.data,hv,bi,bp);r,c=bi[near,0]/3,bi[near,1]/2;b=sample(P0,r,c);a_,b_=bil(tu,r,c),bil(tv,r,c);a_/=np.linalg.norm(a_,axis=1,keepdims=True);b_/=np.linalg.norm(b_,axis=1,keepdims=True);n_=np.cross(a_,b_);n_/=np.linalg.norm(n_,axis=1,keepdims=True);o_=np.linalg.solve(np.stack([a_,b_,n_],2),(hv-b)[:,:,None])[:,:,0];setattr_(hem.data,'robe_rc','FLOAT_VECTOR',np.c_[r,c,0*r]);setattr_(hem.data,'robe_off','FLOAT_VECTOR',o_/U);print('ROBE hem offsets mm largest',(np.abs(o_).max(0)*1000).round(1))
    t=nodes(co,nr,nc,f0,nf)
    for o in(sk,hem):
        for m in o.modifiers:
            if m.type=='ARMATURE':m.show_viewport=m.show_render=False
        m=o.modifiers.new('Robe follows the cloth','NODES');m.node_group=t;o.modifiers.move(len(o.modifiers)-1,0)
    print('ROBE in place, frames',f0,'to',f0+nf-1,'points',nr*nc)
