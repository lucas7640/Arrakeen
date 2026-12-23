# On-screen size and position of ceremony Alia for every second frame, from the film camera. Renders nothing.
from pathlib import Path
exec((Path(__file__).resolve().parent/'lib.py').read_text('utf8'))
h=D.objects['Vesper | hair'];AL=[o for c in D.collections if c.name.startswith('167 | Alia, ceremony') for o in c.objects]
print('VIS hair',h.type,'parent',h.parent.name if h.parent else None,'hide',h.hide_render,h.hide_viewport,'anim',bool(h.animation_data and h.animation_data.action),'drivers',len(h.animation_data.drivers) if h.animation_data else 0,'collections',[c.name for c in h.users_collection],'users',h.users)
def chain(o):
    r=[]
    while o:r.append((o.name[:40],[c.type for c in o.constraints],bool(o.animation_data and o.animation_data.action)));o=o.parent
    return r
print('VIS chain',chain(h))
for md in h.modifiers:
    print('VIS mod',md.name,md.type,md.show_render,md.show_viewport,md.node_group.name if md.type=='NODES' else '')
    if md.type=='NODES':
        for n in md.node_group.nodes:
            if n.bl_idname in('GeometryNodeObjectInfo','GeometryNodeInputSceneTime','GeometryNodeCollectionInfo','GeometryNodeInputActiveCamera'):print('VIS   node',n.bl_idname,n.inputs[0].default_value.name if n.inputs and getattr(n.inputs[0],'default_value',None) else '')
print('VIS objects that reference the hair',[u.name for u in D.user_map(subset=[h])[h]])
s.frame_set(6000);dg=bpy.context.evaluated_depsgraph_get();e=h.evaluated_get(dg);bb=np.array([list(e.matrix_world@Vector(c)) for c in e.bound_box]);print('VIS hair box at 6000 m',np.round(city(bb.min(0)),2),np.round(city(bb.max(0)),2))
cen=h.matrix_world.inverted()@Vector(bb.mean(0));rad=float(np.linalg.norm(np.ptp(bb,axis=0))/2)
keep=set()
def up(o):
    while o:
        if o.name in keep:break
        keep.add(o.name);[up(c.target) for c in o.constraints if getattr(c,'target',None)];o=o.parent
up(s.camera);up(h)
for o in s.objects:
    if o.name not in keep or o is h:o.hide_viewport=True
piv=h.parent if h.parent else h;loc=piv.matrix_world.inverted()@Vector(bb.mean(0));R=[]
for f in range(1,6673,2):
    s.frame_set(f);c=s.camera;p=piv.matrix_world@loc;q=c.matrix_world.normalized().inverted()@p;w=c.data.sensor_width;fl=c.data.lens
    d=q.length;pix=1920*fl/w*2*rad/max(d,1e-3);z=-q.z
    nx=(fl/w*q.x/z-c.data.shift_x) if z>0 else 9;ny=(fl/w*q.y/z-c.data.shift_y) if z>0 else 9
    R.append((f,d*U,pix,z,nx,ny,fl))
R=np.array(R);np.save(P0:=str(Path(__file__).resolve().parent/'vis.npy'),R)
m=.5+R[:,2]/1920+.25                                                         # frame edge plus a quarter frame of margin
inn=(R[:,3]>0)&(abs(R[:,4])<m)&(abs(R[:,5])<m*.5625+.1)
for thr in (.3,1.,3.):
    v=inn&(R[:,2]>thr);e=np.flatnonzero(np.diff(np.r_[0,v.astype(int),0]));print('VIS hair wider than',thr,'px inside the widened frame:',[(int(R[a,0]),int(R[b-1,0]),round(float(R[a:b,2].max()),1),round(float(R[a:b,1].min()))) for a,b in zip(e[::2],e[1::2])])
print('VIS',round(time.time()-T0,1),'s')