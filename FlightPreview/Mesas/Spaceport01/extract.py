# Copies the spaceport site out of the city into its own light file. Reads the city, never saves it.
# blender -b --factory-startup Clasp1616\Arrakis_1_6_16b_Clasp.blend --python extract.py
import bpy, numpy as np, time
from pathlib import Path
from mathutils import Matrix
P=Path(__file__).resolve().parent; DEST=P/'Port_site_base.blend'; assert not DEST.exists()
s=bpy.context.scene; D=bpy.data; U=1.5; O=np.array([7.5,8124.72,0]); T=time.time(); F0,F1,FM=1500,1900,1650
def say(*a): print('EX',round(time.time()-T,1),*a,flush=True)
s.frame_set(FM); slide=D.objects['1.6.12 | World slide']; cam=s.camera; path={}
chain=set(); q=cam
while q: chain.add(q); q=q.parent
chain.add(slide)
hid=[o for o in s.objects if o not in chain and o.type in ('MESH','CURVE','CURVES','POINTCLOUD','VOLUME') and not o.hide_viewport]
for o in hid: o.hide_viewport=True
near=[]
for f in sorted(set(range(1,6700,40))|set(range(F0,F1+1))):
    s.frame_set(f); m=(slide.matrix_world.inverted()@cam.matrix_world).copy()
    if F0<=f<=F1: path[f]=m
    if f%40==1:
        p=np.array(m.translation)*U-O; d=np.linalg.norm(p[:2]-np.array([5185,-4300])); near.append((f,int(d)))
print('CAMERA distance to the port centre under 4 km:',[n for n in near if n[1]<4000])
for o in hid: o.hide_viewport=False
s.frame_set(FM); say('path done'); S=slide.matrix_world.inverted(); par={}
def walk(c,p):
    for o in c.objects: par.setdefault(o.name,p+[c.name])
    for k in c.children: walk(k,p+[c.name])
walk(s.collection,[])
port=('118 | Oct','153 |','324 |','325 |','326 |','421 |','422 |','423 |','424 |','425 |','426 |','427 |','452 |','Arrival 04','East • Guild','West • Guild','52 |','92 |','93 |','94 |','99 |','351 |','228 |')
ctxn=('21 |','202 |','443 |','431 |','432 |','433 |','434 |','352 |')
keep=[]
for o in s.objects:
    c=par.get(o.name,[''])[-1]
    if o.type=='MESH' and not o.hide_render and c.startswith(port+ctxn): keep.append(o)
    if o.type=='LIGHT' and o.data.type=='SUN' and not o.hide_render: keep.append(o)
info=[(o,S@o.matrix_world if o.type!='LIGHT' else o.matrix_world.copy()) for o in keep]
kn={o.name for o in keep}|{slide.name}
slide.animation_data_clear(); slide.matrix_world=Matrix()
for o,m in info:
    o.parent=None; o.animation_data_clear()
    for c in list(o.constraints): o.constraints.remove(c)
    o.matrix_world=m
cd=cam.data.copy(); cd.animation_data_clear(); nc=D.objects.new('Flight camera (baked copy)',cd)
site=D.collections.new('Existing port | from 1.6.16b'); ctx=D.collections.new('Surroundings')
col={o.name:par[o.name][-1] for o in keep}
D.batch_remove([o for o in D.objects if o.name not in kn and o!=nc]); say('objects removed')
for c in list(D.collections):
    if c not in (site,ctx): D.collections.remove(c)
s.collection.children.link(site); s.collection.children.link(ctx)
for o in keep:
    k=ctx if (o.type=='LIGHT' or col[o.name].startswith(ctxn)) else site
    k.objects.link(o); o['old collection']=col[o.name]
ctx.objects.link(slide); ctx.objects.link(nc); nc.rotation_mode='QUATERNION'; q0=None
for f,m in sorted(path.items()):
    l,q,_=m.decompose()
    if q0 is not None and q0.dot(q)<0: q.negate()
    q0=q; nc.location=l; nc.rotation_quaternion=q
    nc.keyframe_insert('location',frame=f); nc.keyframe_insert('rotation_quaternion',frame=f)
s.camera=nc; s.timeline_markers.clear(); s.frame_start=F0; s.frame_end=F1; s.frame_set(FM); s.render.use_compositing=False
for t in list(D.texts): D.texts.remove(t)
for _ in range(3): bpy.ops.outliner.orphans_purge(do_local_ids=True,do_linked_ids=True,do_recursive=True)
print('KEPT',len(keep))
bpy.context.preferences.filepaths.file_preview_type='NONE'
bpy.ops.wm.save_as_mainfile(filepath=str(DEST),compress=True,copy=True); print('SAVED',DEST.stat().st_size); say('end')
