from pathlib import Path
exec((Path(__file__).parent/'base.py').read_text(encoding='utf-8-sig'))
assert Path(D.filepath).resolve()==(out/'Sunward/Before.blend').resolve()
assert hashlib.sha256(Path(D.filepath).read_bytes()).hexdigest().startswith('670e8c4cd036e4f957f0dd20ba1dc1d7')
assert s.unit_settings.scale_length==1.5 and s.frame_end==7200
def use(n):exec((out/(n+'.py')).read_text(encoding='utf-8-sig'),globals())
def layer(k):return next(c for c in D.collections if c.name.startswith(str(k)+' |'))
plan=json.loads((out/'Sunward/plan.json').read_text())
root=group('110 | Sunward quarters')
near=group('111 | Courtyard apartments',root);far=group('112 | Village roofs',root)
src=group('113 | Edit these apartment models',root)
artery=group('114 | Main roads and open junctions',root);twigs=group('115 | Neighbourhood forks',root)
avenue=group('116 | Wall to temple procession',root);souk=group('117 | Roadside souks',root);portc=group('118 | Octagon and satellite pads',root)
portm=group('119 | Customs markets',root);older=group('120 | Earlier detailed terraces',root)
use('quarter_kit')
def retire(c):
 for o in list(c.all_objects):hide(o)
for n in (31,32,33,34,35,86):retire(layer(n))
retire(D.collections['Southern arrival district | preserved pilot set'])
for o in list(layer(104).objects):
 if o.name.startswith('Joined homes'):hide(o)
 elif o.data.materials and any(k in o.data.materials[0].name for k in ['blue','Blue']):o.material_slots[0].link='OBJECT';o.material_slots[0].material=sandpl if 'Pale' in o.data.materials[0].name else wheat
for o in list(layer(105).objects):
 if o.name.startswith(('Blue','Gold')):hide(o)
populate([p for p in plan['lots'] if p[0]==83])
q=Batch(artery,'Test streets')
for p,w in plan['roads']+plan['branches']:
 if min(dist(a,plan['hubs'][83]) for a in p)<720:q.line(way,p,w,.04)
q.flush()
s.frame_set(1)
bpy.ops.wm.save_as_mainfile(filepath=str(out/'Sunward/PilotBlock.blend'),copy=True,compress=True)

