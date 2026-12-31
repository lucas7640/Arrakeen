# Hayt's two uniforms on one skeleton, both with the narrower shoulders (shoulders.py). Head, eyes, teeth, hair and hands are shared and keep their shape.
# As a module: apply('new') or apply('old') once per file, before the walk; afterwards wear('new') / wear('old') swaps them at any time.
# The new one comes from ChatGPT's Hayt_09o (read only, copied into work/uni_clothes.blend by wardrobe_read.py).
import bpy,numpy as np
from pathlib import Path
from mathutils import Matrix
import shoulders as S
HERE=Path(__file__).resolve().parent;D=bpy.data;OLD,NEW='Hayt | old uniform','Hayt | new uniform'
SHARED=('Hayt | head','Hayt | eyes','Hayt | teeth','Hayt | hands');LEAVE=('09e | Drape',)                    # the loose scarf stays off, as in the finished pictures of the new uniform
def wear(which):
    for n,on in((OLD,which=='old'),(NEW,which=='new')):
        c=D.collections.get(n)
        if c:c.hide_render=not on;c.hide_viewport=not on
    print('WARDROBE he wears the',which,'uniform')
def hair(kind='old'):
    # once per file, after the stored hair is in (sway_apply.py)
    """the locks that lie on chest and shoulders move in with them; everything above the collar stays"""
    n=0
    for o in D.objects:
        if o.type!='CURVES' or not o.name.startswith('Hayt | hair'):continue
        d=o.data;p=np.empty(len(d.points)*3,'f');d.points.foreach_get('position',p);p=p.reshape(-1,3).astype(float)*1.5;q=p.copy();q[:,0]-=np.sign(p[:,0])*S.shift(p[:,0],np.minimum(p[:,2],1.56),kind)*(1-S.smooth(p[:,2],1.48,1.66));m=np.abs(q-p).max()*1000
        if m<.05 or kind not in S.KIND:continue
        d.use_fake_user=True;o.data=d=d.copy();d.points.foreach_set('position',(q/1.5).astype('f').ravel());n+=1;print('WARDROBE hair',o.name,'moved mm, most',m.round(1))
def apply(which='new'):
    rig=D.objects['Hayt 1.6.2 rig'];home=next(c for c in D.collections if c.name=='Hayt');clothes=[o for o in rig.children if o.type=='MESH' and 'distant' not in o.name and not o.name.startswith(SHARED+('Hayt | scalp','Hayt | guides'))];hands=next(o for o in rig.children if o.name.startswith('Hayt | hands'))
    # the old uniform: a collection of its own, narrower
    co=D.collections.new(OLD);home.children.link(co)
    for o in clothes:
        co.objects.link(o)
        for c in list(o.users_collection):
            if c!=co:c.objects.unlink(o)
    vl=bpy.context.view_layer;vl.update();print('WARDROBE old uniform, parts',len(clothes));S.apply(rig,clothes+[hands],'old');vl.update()
    # the new uniform
    hide=next(o for o in clothes if o.name.startswith('Hayt | coat') and 'skirt' not in o.name).animation_data;hide=(hide.action,hide.action_slot) if hide else None
    with D.libraries.load(str(HERE/'work/uni_clothes.blend')) as (a,b):b.objects=list(a.objects)
    cn=D.collections.new(NEW);home.children.link(cn);src=next(o for o in b.objects if o.type=='ARMATURE' and o.name.startswith('Hayt'));L=[]
    for o in b.objects:cn.objects.link(o)
    vl.update();iv=np.linalg.inv(np.array(src.matrix_world))
    drop=[]
    for o in list(b.objects):
        if o==src:continue
        if o.type!='MESH' or o.name.startswith(SHARED+LEAVE) or not any(m.type=='ARMATURE' and m.object==src for m in o.modifiers):drop.append(o);continue
        M=iv@np.array(o.matrix_world);o.parent=rig;o.parent_type='OBJECT';o.matrix_parent_inverse=Matrix();o.matrix_basis=Matrix(M.tolist());o.hide_render=o.hide_viewport=False
        for m in list(o.modifiers):
            if m.type=='ARMATURE':m.object=rig
            elif m.type=='NODES' and 'clearance' in m.name:o.modifiers.remove(m)                         # small corrections made for another walk
        if o.data.shape_keys:
            for k in o.data.shape_keys.key_blocks[1:]:k.value=0
        if hide:o.animation_data_create();o.animation_data.action=hide[0];o.animation_data.action_slot=hide[1]
        L.append(o)
    print('WARDROBE left out',[o.name for o in drop]);D.batch_remove(drop+[src]);vl.update();print('WARDROBE new uniform, parts',len(L));S.apply(rig,L,'new',joints=False);wear(which);vl.update()
    low=sorted((round(float(min(v.co.z for v in o.data.vertices))*1500,1),o.name) for o in L if o.name.startswith(('09d','Hayt | boot')));print('WARDROBE lowest boot parts mm',low[:4])
