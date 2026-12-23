# What does the window mirror at a given picture position? python args: frame px py (1920x1080, from the top left)
from pathlib import Path
exec((Path(__file__).resolve().parent/'lib.py').read_text('utf8'))
hid=[o for o in s.objects if o.hide_render];[setattr(o,'hide_viewport',True) for o in hid]
for q in args:
    f,px,py=map(int,q.split(','));s.frame_set(f);dg=bpy.context.evaluated_depsgraph_get();c=s.camera;s.render.resolution_x,s.render.resolution_y,s.render.resolution_percentage=1920,1080,100
    F=[c.matrix_world@v for v in c.data.view_frame(scene=s)];o=c.matrix_world.translation.copy();p=F[3]+(F[0]-F[3])*(px/1920)+(F[2]-F[3])*(py/1080);d=(p-o).normalized();n_=0
    for i in range(8):
        h=s.ray_cast(dg,o,d)
        if not h[0]:break
        nm=h[4].name;mt=h[4].material_slots[h[4].evaluated_get(dg).data.polygons[h[3]].material_index].name if h[4].type=='MESH' and h[4].material_slots else ''
        r=d.reflect(h[2]);g=s.ray_cast(dg,h[1]+r*.002,r);gm=''
        if g[0] and g[4].material_slots:gm=g[4].material_slots[g[4].evaluated_get(dg).data.polygons[g[3]].material_index].name
        print('BOUNCE',q,'hits',nm,'|',mt,round((h[1]-c.matrix_world.translation).length*1.5,2),'mirrors',g[4].name if g[0] else 'sky','|',gm)
        o=h[1]+d*.002
        if 'glass' not in mt:break
ck=D.objects['Cockpit 2.4 | frame'];b=D.objects['Ornithopter 2.5 | Body'];a=coords(b.data);M=np.array(ck.matrix_world.inverted()@b.matrix_world);a=a@M[:3,:3].T+M[:3,3];print('BOUNCE body lo',a.min(0).round(2).tolist(),'hi',a.max(0).round(2).tolist(),'scale',[round(v,3) for v in ck.matrix_world.to_scale()],'eye',[round(v,2) for v in ck.matrix_world.inverted()@s.camera.matrix_world.translation])
nose=a[(np.abs(a[:,0]+.68)<.5)&(a[:,1]<-1.5)];print('BOUNCE nose under',[(float(y),round(float(nose[np.abs(nose[:,1]-y)<.25][:,2].min()),2)) for y in (-2,-2.5,-3,-3.5,-4) if (np.abs(nose[:,1]-y)<.25).any()])