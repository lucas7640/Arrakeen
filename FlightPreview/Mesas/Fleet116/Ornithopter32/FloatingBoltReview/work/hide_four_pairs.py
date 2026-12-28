from pathlib import Path
import json, bpy, hashlib,os
P=Path(__file__).resolve().parent
S=bpy.context.scene
D=bpy.data
src=P.parents[1]/'Ornithopter_v32.blend'
dest=P.parent/'Ornithopter_v32a.blend'
assert src.samefile(D.filepath) and not dest.exists() and not dest.is_symlink()
assert hashlib.sha256(src.read_bytes()).hexdigest()=='afbe62f23bac449e491aa98a0e708644528548044e7612e5c1cc99791d7bb02e'
assert S.camera.name=="Paul's eye" and S.frame_current==1 and abs(S.camera.data.clip_start-.02)<1e-6
assert S.render.threads_mode=='AUTO' and S.render.resolution_percentage==100
projected=json.loads((P/'Ornithopter_v32_proj.json').read_text())
gaps=json.loads((P/'clearance.json').read_text(encoding='utf8'))
assert len(gaps)==4
chosen=set()
for entry in gaps:
 assert not entry['external_intersections'] and entry['nearest_gap_mm']>29
 for key in [entry['cup'],entry['head']]:
  x,y,z=projected[key]['px']
  assert 575<x<632 and 404<y<409 and 784<z<791
  chosen.add(key)
assert chosen=={f'C 167 | {name}.{k:03d}' for k in range(4,8) for name in ('Recess','Hex fastener')}
def flags():return {o.name:[o.hide_viewport,o.hide_render,o.hide_get()] for o in D.objects}
saved=flags()
for name in sorted(chosen):
 o=D.objects[name]
 assert saved[name]==[False,False,False] and not o.children
 o.hide_render=True
 o.hide_viewport=True
print('Hidden in viewport and render',sorted(chosen))
assert {k for k,v in flags().items() if saved[k]!=v}==chosen
# Preserve an unused duplicate packed image, as in v3.2.
for im in D.images:
 if im.packed_file and im.users==0:im.use_extra_user=True
 # The new file sits one directory deeper. Keep the same external source for packed data.
 if im.filepath.startswith('//'):
  absfile=Path(bpy.path.abspath(im.filepath)).resolve()
  assert absfile.is_file()
  im.filepath_raw='//'+os.path.relpath(absfile,dest.parent)
  print('Same image source',im.filepath_raw,absfile)
(P/'source_flags.json').write_text(json.dumps(saved,sort_keys=True,indent=1))
assert not dest.exists()
res=bpy.ops.wm.save_as_mainfile(filepath=str(dest),copy=True,compress=True,relative_remap=False)
assert 'FINISHED' in res and dest.is_file()
print('CANDIDATE',dest)
