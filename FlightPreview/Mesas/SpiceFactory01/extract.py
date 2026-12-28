# Copies the spice factory site out of the city into its own light file. Reads the city, never saves it.
# blender -b --factory-startup Clasp1616\Arrakis_1_6_16b_Clasp.blend --python extract.py
import bpy, numpy as np, json
from pathlib import Path
from mathutils import Matrix, Vector
P=Path(__file__).resolve().parent; DEST=P/'Factory_site_base.blend'; assert not DEST.exists()
s=bpy.context.scene; D=bpy.data; U=1.5; O=np.array([7.5,8124.72,0]); import time; T=time.time()
def say(*a): print('EX',round(time.time()-T,1),*a,flush=True)
s.frame_set(735)
slide=D.objects['1.6.12 | World slide']
cam=s.camera; frames=list(range(640,801)); path=[]
chain=set(); q=cam
while q: chain.add(q); q=q.parent
chain.add(slide)
hid=[o for o in s.objects if o not in chain and o.type in ('MESH','CURVE','CURVES','POINTCLOUD','VOLUME') and not o.hide_viewport]
for o in hid: o.hide_viewport=True
say('hidden',len(hid))
for f in frames:
    s.frame_set(f); path.append((slide.matrix_world.inverted()@cam.matrix_world).copy())
for o in hid: o.hide_viewport=False
s.frame_set(735); say('path done'); S=slide.matrix_world.inverted()
par={}
def walk(c,p):
    for o in c.objects: par.setdefault(o.name,p+[c.name])
    for k in c.children: walk(k,p+[c.name])
walk(s.collection,[])
take=('222 |','301 |','302 |','303 |','327 |','395 |','396 |','404 |','406 |','A | Bat','B | Wind','C | Tran','D | Encl','Foundry 154','Underworks | Ref','Harvester carrier','21 |','23 | Outer','382 |','443 |','24 | Aeol')
keep=[]
for o in s.objects:
    c=par.get(o.name,[''])[-1]
    if o.type=='MESH' and not o.hide_render and c.startswith(take): keep.append(o)
    if o.type=='LIGHT' and o.data.type=='SUN' and not o.hide_render: keep.append(o)
info=[]
for o in keep: info.append((o,S@o.matrix_world if o.type!='LIGHT' else o.matrix_world.copy()))
kn={o.name for o in keep}|{slide.name}
slide.animation_data_clear(); slide.matrix_world=Matrix()
for o,m in info:
    o.parent=None; o.animation_data_clear()
    for c in list(o.constraints): o.constraints.remove(c)
    o.matrix_world=m
cd=cam.data.copy(); cd.animation_data_clear(); nc=D.objects.new('Flight camera (baked copy)',cd)
site=D.collections.new('Existing factory | from 1.6.16b'); ctx=D.collections.new('Terrain and roads')
col={}
for o in keep: col[o.name]=par[o.name][-1]
D.batch_remove([o for o in D.objects if o.name not in kn and o!=nc]); say('objects removed')
for c in list(D.collections):
    if c not in (site,ctx): D.collections.remove(c)
s.collection.children.link(site); s.collection.children.link(ctx)
for o in keep:
    k=ctx if (o.type=='LIGHT' or col[o.name].startswith(('21 |','23 |','382','443','24 |','302','Foundry 154'))) else site
    k.objects.link(o); o['old collection']=col[o.name]
ctx.objects.link(slide); ctx.objects.link(nc)
nc.rotation_mode='QUATERNION'; q0=None
for f,m in zip(frames,path):
    l,q,_=m.decompose()
    if q0 is not None and q0.dot(q)<0: q.negate()
    q0=q; nc.location=l; nc.rotation_quaternion=q
    nc.keyframe_insert('location',frame=f); nc.keyframe_insert('rotation_quaternion',frame=f)
s.camera=nc; s.timeline_markers.clear(); s.frame_start=640; s.frame_end=800; s.frame_set(735)
s.render.use_compositing=False
say('purging')
for t in list(D.texts): D.texts.remove(t)
for _ in range(4): bpy.ops.outliner.orphans_purge(do_local_ids=True,do_linked_ids=True,do_recursive=True)
def city(m): return np.array(m.translation)*U-O
print('KEPT',len(keep),'CAMERA city metres',[ (f,[round(float(v)) for v in city(path[f-640])]) for f in (640,677,700,720,735,757,780,796)])
print('LIGHTS',[(o.name,o.data.energy,tuple(o.data.color)) for o in keep if o.type=='LIGHT'])
bpy.context.preferences.filepaths.file_preview_type='NONE'
bpy.ops.wm.save_as_mainfile(filepath=str(DEST),compress=True,copy=True); print('SAVED',DEST.stat().st_size)
