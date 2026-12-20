import bpy,sys
from pathlib import Path
path=Path(__file__).parent
def use(n):exec((path/(n+'.py')).read_text(encoding='utf-8-sig'),globals())
use('base')
assert Path(D.filepath).resolve()==(out/'Review_Backup.blend').resolve()
assert hashlib.sha256(Path(D.filepath).read_bytes()).hexdigest().upper()=='9135B65DCE0E07DA9EB741EB824CFF5961D1DBA6A3A364CEE98A2CF7B8A086E9'
s.unit_settings.scale_length=U
s.unit_settings.length_unit='METERS'
(out/'six.json').write_text(json.dumps(dunehash()))
palette();q=path_points();animate(q);print('Animation ready',flush=True)
for n in ['terrain','sacred','city','port','sky']:
 if (path/(n+'.py')).exists():use(n)
assert dunehash()==json.loads((out/'six.json').read_text())
for a in bpy.context.screen.areas:
 if a.type=='VIEW_3D':
  v=a.spaces.active;v.clip_end=75000;v.clip_start=.25;v.overlay.show_overlays=False;v.shading.color_type='MATERIAL';v.region_3d.view_location=(X,Y,25);v.region_3d.view_distance=14400;v.region_3d.view_rotation=Vector((-.18,1,-1.55)).to_track_quat('-Z','Y')
s.frame_set(1);s.render.filepath='//Frames/'
bpy.ops.wm.save_as_mainfile(filepath=str(out/'Arrakis_Sunset.blend'),copy=True,relative_remap=True,compress=True)
