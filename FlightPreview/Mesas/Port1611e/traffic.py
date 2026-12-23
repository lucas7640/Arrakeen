# Shared traffic tools for 1.6.11d and later. Exec after lib.py. City metres in, Blender units out.
# Everything is instanced from shared meshes and driven by scene time. No keyframes, simulation, new materials or lights.
ALIAS={'Warm adobe':'163 | Earthen render','Pale dune plaster':'163 | Bleached lime'}
def mat(n):n=ALIAS.get(n,n);return D.materials[n] if n in D.materials else D.materials['Basin | '+n]
def boxes(name,parts):
    """parts: (cx,cy,cz, sx,sy,sz, material name[, taper x, taper y]) in metres. Few-sided solid boxes in one mesh."""
    V_=[];F_=[];mi=[];mats=[]
    for p in parts:
        cx,cy,cz,sx,sy,sz,m=p[:7];tx,ty=p[7:9] if len(p)>7 else (1,1);b=len(V_)
        for z,kx,ky in ((-1,1,1),(1,tx,ty)):
            for x,y in ((-1,-1),(1,-1),(1,1),(-1,1)):V_.append(((cx+x*sx/2*kx)/U,(cy+y*sy/2*ky)/U,(cz+z*sz/2)/U))
        F_+=[tuple(b+i for i in f) for f in ((3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7))]
        if m not in mats:mats.append(m)
        mi+=[mats.index(m)]*6
    me=D.meshes.new(name);me.from_pydata(V_,[],F_);me.validate()
    for m in mats:me.materials.append(mat(m))
    me.polygons.foreach_set('material_index',mi);me.update();return me
def source(name,me):
    """Mesh holder used only through Object Info. It is never linked to the scene, so it cannot render by itself."""
    o=D.objects.new(name,me);o.use_fake_user=True;return o
def fillet(pts,r):
    pts=np.array(pts,float);out=[];n=len(pts)
    for i in range(n):
        p=pts[i];a=pts[i-1]-p;b=pts[(i+1)%n]-p;la,lb=np.linalg.norm(a),np.linalg.norm(b);a/=la;b/=lb
        ang=math.acos(np.clip(a@b,-1,1));d=min(r/math.tan(ang/2),.49*la,.49*lb);rr=d*math.tan(ang/2)
        c=p+(a+b)/np.linalg.norm(a+b)*(rr/math.sin(ang/2));s0=p+a*d-c;s1=p+b*d-c
        t0=math.atan2(s0[1],s0[0]);t1=math.atan2(s1[1],s1[0]);dt=(t1-t0+pi)%tau-pi;k=max(6,int(abs(dt)*rr/3))
        out+=[c+rr*np.array([math.cos(t0+dt*q/k),math.sin(t0+dt*q/k)]) for q in range(k+1)]
    return np.array(out)
def route(name,pts,z,r=24):
    xy=fillet(pts,r);P=world(np.c_[xy,np.full(len(xy),z)]);cu=D.curves.new(name,'CURVE');cu.dimensions='3D';sp=cu.splines.new('POLY');sp.points.add(len(P)-1)
    sp.points.foreach_set('co',np.c_[P,np.ones(len(P))].ravel());sp.use_cyclic_u=True
    o=D.objects.new(name,cu);o.use_fake_user=True;return o,float(np.linalg.norm(xy-np.roll(xy,-1,0),axis=1).sum())
def progress(u,K,dw):
    """Fraction of the loop covered at cycle fraction u, with K stops of relative length dw. Same formula as the nodes."""
    q=(np.asarray(u)%1)*K;f=np.floor(q);w=np.clip((q-f-dw)/(1-dw),0,1);return (f+w*w*(3-2*w))/K
def kit(kinds,x=600):
    """kinds: list of lists of objects. Returns instances in that order, all referencing the original meshes."""
    J=N('GeometryNodeJoinGeometry',x+600,300)
    for q in reversed(range(len(kinds))):
        j=N('GeometryNodeJoinGeometry',x+200,-q*260)
        for ob in kinds[q]:
            i=N('GeometryNodeObjectInfo',x,-q*260);i.inputs['Object'].default_value=ob;i.inputs['As Instance'].default_value=True;wire(i.outputs['Geometry'],j.inputs[0])
        g=N('GeometryNodeGeometryToInstance',x+400,-q*260);wire(j.outputs[0],g.inputs[0]);wire(g.outputs[0],J.inputs[0])
    return J.outputs[0]
def at(s_,L,K,dw,T,frame):
    """Cycle phase that puts the lead s_ metres along the route at this film frame."""
    u=np.linspace(0,1,20001);return float((np.interp((s_/L)%1,progress(u[:-1],K,dw),u[:-1])-(frame-1)/24./T)%1)
def convoy(name,coll,rt,L,cars,kinds,T,K,dw,turn=0.):
    """cars: (phase, metres behind the lead, kind index). One object, one closed route."""
    n=len(cars);me=D.meshes.new(name);me.vertices.add(n);me.vertices.foreach_set('co',np.tile(world([0,0,0]),(n,1)).astype('f').ravel()*0)
    attr(me,'Phase',[c[0] for c in cars]);attr(me,'Back',[c[1]/L for c in cars]);attr(me,'Kind',[c[2] for c in cars],'INT');me.update()
    ob=D.objects.new(name,me);coll.objects.link(ob)
    i,o=group(name,[('Geometry',GEO)],[('Geometry',GEO)],True)
    q=M('MULTIPLY',M('FRACT',M('ADD',M('DIVIDE',seconds(),T),field('Phase'))),K);f=M('FLOOR',q)
    w=M('DIVIDE',M('SUBTRACT',M('FRACT',q),dw),1-dw,clamp=True);e=M('MULTIPLY',M('MULTIPLY',w,w),M('SUBTRACT',3.,M('MULTIPLY',w,2.)))
    d=M('FRACT',M('ADD',M('SUBTRACT',M('DIVIDE',M('ADD',f,e),K),field('Back')),1.))
    ri=N('GeometryNodeObjectInfo',-200,-900);ri.inputs['Object'].default_value=rt;ri.transform_space='ORIGINAL'
    sc=N('GeometryNodeSampleCurve',100,-900);sc.mode='FACTOR';sc.use_all_curves=True;wire(ri.outputs['Geometry'],sc.inputs['Curves']);wire(d,sc.inputs['Factor'])
    al=N('FunctionNodeAlignRotationToVector',400,-900);al.axis='X';al.pivot_axis='Z';wire(sc.outputs['Tangent'],al.inputs['Vector'])
    sp=N('GeometryNodeSetPosition',900,700);wire(i.outputs[0],sp.inputs['Geometry']);wire(sc.outputs['Position'],sp.inputs['Position'])
    ins=N('GeometryNodeInstanceOnPoints',1200,700);wire(sp.outputs[0],ins.inputs['Points']);wire(kit(kinds),ins.inputs['Instance']);ins.inputs['Pick Instance'].default_value=True
    wire(field('Kind','INT'),ins.inputs['Instance Index']);rr=N('FunctionNodeRotateRotation',650,-900);rr.rotation_space='LOCAL';wire(al.outputs[0],rr.inputs[0]);rr.inputs[1].default_value=(0,0,turn);wire(rr.outputs[0],ins.inputs['Rotation']);wire(ins.outputs[0],o.inputs[0])
    ob.modifiers.new(name,'NODES').node_group=tree
    t=np.arange(0,278,.25);P=np.array([progress(t/T+c[0],K,dw)*L-c[1] for c in cars])
    ph=sorted({c[0] for c in cars});tail={p:max(c[1] for c in cars if c[0]==p) for p in ph};gap=9e9
    for a in ph:
        for b in ph:
            if a!=b:
                g=((progress(t/T+a,K,dw)-progress(t/T+b,K,dw))%1)*L-tail[a];gap=min(gap,g.min())
    v=np.abs(np.gradient(P[0],.25));print('ROUTE',name,'length %d m, %d cars, top speed %.1f m/s, smallest gap between trains %.0f m'%(L,n,min(v.max(),L*1.5/(K*(1-dw)*T/K)/K*K),gap));assert gap>25 or len(ph)==1
    return ob
def place(name,coll,items,kinds,move=None,pulse=None):
    """Single instances. items: (x,y,z,yaw,kind[,scale]). move: optional function returning an offset vector socket in metres."""
    n=len(items);me=D.meshes.new(name);me.vertices.add(n);me.vertices.foreach_set('co',world([q[:3] for q in items]).astype('f').ravel())
    attr(me,'Yaw',[q[3] for q in items]);attr(me,'Kind',[q[4] for q in items],'INT');attr(me,'Size',[q[5] if len(q)>5 else 1 for q in items]);attr(me,'Seq',np.arange(n));me.update()
    ob=D.objects.new(name,me);coll.objects.link(ob);i,o=group(name,[('Geometry',GEO)],[('Geometry',GEO)],True);yaw=field('Yaw');src=i.outputs[0]
    if move:
        off,dy=move()
        if off is not None:sp=N('GeometryNodeSetPosition',900,700);wire(src,sp.inputs['Geometry']);wire(V('SCALE',off,1/U),sp.inputs['Offset']);src=sp.outputs[0]
        if dy is not None:yaw=M('ADD',yaw,dy)
    ins=N('GeometryNodeInstanceOnPoints',1200,700);wire(src,ins.inputs['Points']);wire(kit(kinds),ins.inputs['Instance']);ins.inputs['Pick Instance'].default_value=True
    wire(field('Kind','INT'),ins.inputs['Instance Index']);wire(XYZ(0.,0.,yaw),ins.inputs['Rotation']);z=field('Size');z=M('MULTIPLY',z,pulse()) if pulse else z;wire(XYZ(z,z,z),ins.inputs['Scale']);wire(ins.outputs[0],o.inputs[0])
    ob.modifiers.new(name,'NODES').node_group=tree;return ob
def swing(T,peak,amp):
    """Sine travel in metres, fastest when the film is at frame 'peak'."""
    return M('MULTIPLY',sine(M('DIVIDE',M('SUBTRACT',seconds(),(peak-1)/24.),T)),amp)
def dray(n='02'):return sorted([o for o in D.objects if o.name.startswith('Dray %s | '%n) and o.type=='MESH' and 'stairs' not in o.name],key=lambda o:o.name)
def sled(name,colour,trim='Slate'):
    return source(name,boxes(name,[(0,0,1.0,18,6.2,.7,'Carbon steel'),(0,0,.45,13,3.6,.4,'Door shadow'),(0,0,3.95,17,5.6,5.2,colour),(-5.6,0,3.98,.7,5.75,5.3,trim),(5.6,0,3.98,.7,5.75,5.3,trim),(-8.9,1.8,1.2,.25,.8,.3,'Niche lamp'),(-8.9,-1.8,1.2,.25,.8,.3,'Niche lamp')]))
