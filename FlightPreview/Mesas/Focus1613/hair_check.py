# Compare a groom as the renderer sees it with the same groom as the viewport sees it. Saves nothing.
import bpy,sys,time,numpy as np
s=bpy.context.scene;D=bpy.data;a=sys.argv[sys.argv.index('--')+1:];o=D.objects[a[0]];F=int(a[1]);OUT={}
for q in D.objects:
    if q.type=='CURVES' and q is not o:q.hide_viewport=q.hide_render=True
    if q.type=='VOLUME':q.hide_render=True
if o.animation_data:o.animation_data.action=None
o.hide_viewport=False;o.hide_render=False
def grab(dg,k):
    d=o.evaluated_get(dg).data;p=np.empty(len(d.points)*3,'f');d.points.foreach_get('position',p);p=p.reshape(-1,3);r=np.empty(len(p),'f');d.points.foreach_get('radius',r);n=np.empty(len(d.curves),'i');d.curves.foreach_get('points_length',n);OUT[k]=(p,r,n)
    i=np.r_[0,np.cumsum(n)];seg=np.linalg.norm(np.diff(p,axis=0),axis=1);c=np.r_[0,np.cumsum(seg)];ln=c[i[1:]-1]-c[i[:-1]];ch=np.linalg.norm(p[i[1:]-1]-p[i[:-1]],axis=1)
    print('S',k,'strands',len(n),'points',len(p),'radius',r.mean(),r.max(),'length',ln.mean(),'straightness',(ch/ln).mean(),'min',p.min(0),'max',p.max(0),'std',p.std(0),'tips',p[i[1:]-1].mean(0),flush=True)
class E(bpy.types.RenderEngine):
    bl_idname='FOCUS_PROBE';bl_label='probe'
    def render(self,dg):
        try:grab(dg,'render')
        except Exception as e:print('S error',repr(e))
bpy.utils.register_class(E);s.frame_set(F);old=s.render.engine;s.render.engine='FOCUS_PROBE';s.render.use_motion_blur=False;s.render.use_compositing=False
t=time.time();bpy.ops.render.render();print('S render pass',time.time()-t);s.render.engine=old
g=next(m for m in o.modifiers if m.name=='Groom').node_group
for n in g.nodes:
    for i in n.inputs:
        if i.name=='Viewport Amount':i.default_value=1.
bpy.context.view_layer.update();grab(bpy.context.evaluated_depsgraph_get(),'viewport')
for x in ('Hayt | coat','Hayt | head.001','Hayt | scalp','Hayt | shoulder board 1','Hayt | standing collar.001'):
    q=D.objects[x];print('S obj',x,'hidden v/r',q.hide_viewport,q.hide_render,'eye',q.visible_get(),[(m.name,m.type,m.show_viewport,m.show_render,getattr(m,'levels',None),getattr(m,'render_levels',None)) for m in q.modifiers])
