from pathlib import Path
exec(Path(__file__).with_name('contract123.py').read_text(encoding='utf-8-sig'))
W=out/'Transit126';W.mkdir(exist_ok=True)
source=out/'Arrakis_1_25_2_Cinder.blend'
DEST=out/'Arrakis_1_26_0_Transit.blend'
DRAY=out/'Fleet116/Transport/Dray_v07_color.blend'
def verify():
 assert Path(D.filepath)==source
 assert hashlib.sha256(source.read_bytes()).hexdigest()==json.loads((out/'Cinder125/verification.json').read_text())['sha256']
def geo(c):return [o for o in c.all_objects if o.type=='MESH' and not o.hide_render]

verify()
assert hashlib.sha256(DRAY.read_bytes()).hexdigest()=='48e9a578cb08b480fd28ec4256d36f550325ebe2014ab8997b43a7e9c678489d'
rows=json.loads((W/'placements.json').read_text())
with bpy.data.libraries.load(str(DRAY),link=False) as (src,dst):dst.meshes=[n for n in src.meshes if n.startswith('Dray v07 |')]
meshes={m.name:m for m in dst.meshes}
assert len(meshes)==13
root=group('410 | Transit • Dray v07')
cols={lv:group(str(411+i)+' | Dray • '+lv.title(),root) for i,lv in enumerate(('civic','service','royal'))}
hub=D.objects['Harbour | All nine berths']
for r in rows:
 lv=r['livery'];i=r['number'];col=cols[lv]
 names=[f"Dray v07 | {lv} | {p}" for p in ("Hull", "Sun brow", "Roof intakes")]+[f"Dray v07 | {p}" for p in ("Grav pods","Lamps","Fittings")]+(["Dray v07 | Boarding stairs (deployed)"] if r['stairs'] else [])
 driver=obj(col,f'Dray {i:02d} • {lv} | '+r['label'])
 if i<=3:driver.parent=hub;driver.matrix_parent_inverse=hub.matrix_world.inverted()
 driver.location=pos(r['x'],r['y'],r['z']);driver.rotation_euler.z=r['heading'];driver.empty_display_size=1.3;driver['Dray ID']=i;driver['livery']=lv
 for n in names:
  o=obj(col,f'Dray {i:02d} | '+n.split(' | ')[-1],meshes[n]);o.parent=driver
s['Transit placements']=json.dumps(rows)
bpy.context.view_layer.update()
assert len(geo(root))==241
for o in root.all_objects:
 if o.get('Dray ID'):
  r=rows[o['Dray ID']-1];assert np.linalg.norm(np.array(unit(o.matrix_world.translation))-[r['x'],r['y'],r['z']])<.005
assert not DEST.exists(),DEST
bpy.context.preferences.filepaths.file_preview_type='NONE'
bpy.ops.wm.save_as_mainfile(filepath=str(DEST),compress=True,copy=True)
print(DEST,hashlib.sha256(DEST.read_bytes()).hexdigest())
