# where Paul's right sleeve stretches or folds, and where that sits in the calm camera's picture. blender -b work/light.blend -P sleeve_measure.py -- OUTDIR
import bpy,sys,numpy as np
from pathlib import Path
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view as w2c
H=Path(__file__).resolve().parent;sys.path.insert(0,str(H));a=sys.argv[sys.argv.index('--')+1:];D=bpy.data;s=bpy.context.scene
import walk_apply,cam_steady;walk_apply.apply(only_walk=True);walk_apply.apply_arms();import sleeve_new;sleeve_new.build()
o=D.objects['Paul | coat'];me=o.data;rig=D.objects['Paul 1.6.2 rig'];R=np.array([v.co for v in me.vertices])*1.5;E=np.array([e.vertices[:] for e in me.edges]);L0=np.linalg.norm(R[E[:,0]]-R[E[:,1]],axis=1);zm=R[E].mean(1)[:,2];B_,P_,L_=(float(x) for x in a[1].split(':'));cam_steady.apply(BACK=B_,PITCH=P_,LENS=L_)
print('SM mods',[(m.name,m.type) for m in o.modifiers],'keys',me.shape_keys and [(k.name,round(k.value,2)) for k in me.shape_keys.key_blocks],'hide_render',o.hide_render)
if me.shape_keys and len(me.shape_keys.key_blocks)>1:
    K=me.shape_keys.key_blocks;d=np.array([K[1].data[i].co-K[0].data[i].co for i in range(len(R))])*1.5;m=np.linalg.norm(d,axis=1)
    for z in np.arange(1.05,1.92,.08):
        q=(R[:,2]>=z)&(R[:,2]<z+.08)
        if q.any():print('SM key move at z',round(z,2),'mean',m[q].mean().round(4),'max',m[q].max().round(4))
G={g.index:g.name for g in o.vertex_groups}
for z in np.arange(1.05,1.92,.06):
    q=np.where((R[:,2]>=z)&(R[:,2]<z+.06))[0]
    if len(q):
        w={}
        for i in q[::max(1,len(q)//60)]:
            for g in me.vertices[int(i)].groups:w[G[g.group]]=w.get(G[g.group],0)+g.weight
        n=len(q[::max(1,len(q)//60)]);print('SM weights z',round(z,2),{k:round(v/n,2) for k,v in sorted(w.items(),key=lambda t:-t[1])[:4]})
cam=s.camera
for f in(6552,6566,6574,6578,6588,6640):
    s.frame_set(f);dg=bpy.context.evaluated_depsgraph_get();ev=o.evaluated_get(dg);m=ev.to_mesh();W=np.array([o.matrix_world@v.co for v in m.vertices])*1.5;L=np.linalg.norm(W[E[:,0]]-W[E[:,1]],axis=1);r=L/np.maximum(L0,1e-6)
    print('SM frame',f,'stretch by z (median, 95%)',[(round(float(z),2),round(float(np.median(r[(zm>=z)&(zm<z+.06)])),2),round(float(np.percentile(r[(zm>=z)&(zm<z+.06)],95)),2)) for z in np.arange(1.05,1.9,.06) if ((zm>=z)&(zm<z+.06)).any()])
    U=np.array([w2c(s,cam,Vector(p/1.5))[:] for p in W]);vis=(U[:,2]>0)&(U[:,0]<1)&(U[:,1]>0)&(U[:,1]<1);print('SM   in the picture: z from',R[vis,2].min().round(3) if vis.any() else None,'to',R[vis,2].max().round(3) if vis.any() else None,'nearest to the eye m',(U[vis,2].min()*1.5).round(3) if vis.any() else None,'joints',{b:[round(x*1.5,3) for x in (rig.matrix_world@rig.pose.bones[b].head)] for b in('upperarm_r','lowerarm_r','hand_r')});ev.to_mesh_clear()
# the whole arm from the side, grey
r=s.render;r.engine='BLENDER_WORKBENCH';s.display.shading.light='STUDIO';s.display.shading.color_type='OBJECT';s.display.shading.show_backface_culling=False;s.display.render_aa='8';r.use_motion_blur=False;r.resolution_x,r.resolution_y,r.resolution_percentage=640,480,100;r.use_border=False;r.image_settings.file_format='PNG'
c=D.cameras.new('side');co=D.objects.new('side',c);s.collection.objects.link(co);c.lens=40;c.clip_start=.01;o.color=(.8,.6,.35,1);fc=s.camera
s.display.shading.color_type='OBJECT';r.resolution_x,r.resolution_y=640,360
for f in(6562,6566,6570,6574,6578,6584,6588,6640):s.frame_set(f);r.filepath=str(Path(a[0])/f'film_{f}.png');bpy.ops.render.render(write_still=True)
r.resolution_y=480
for f in(6566,6578,6640):
    s.frame_set(f);e=fc.matrix_world.translation.copy();x=fc.matrix_world.to_3x3().normalized()@Vector((1,0,0));q=(rig.matrix_world@rig.pose.bones['lowerarm_r'].head)
    for n,off in(('right',x*.75+Vector((0,0,.12))),('top',x*.25+Vector((0,0,.7)))):
        co.location=q+off;co.rotation_euler=(q-co.location).to_track_quat('-Z','Y').to_euler();s.camera=co;r.filepath=str(Path(a[0])/f'{n}_{f}.png');bpy.ops.render.render(write_still=True)
    s.camera=fc
print('SM done')
