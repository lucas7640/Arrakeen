# No clouds in the air (Lucas, 2026-12-30). The sky is one world for the whole film; its clouds are the noise streaks behind the value "High wind streaks" (was 0.98).
# They are only in what the camera sees, the light on the city comes from another branch and stays the same.
# As script: blender -b CITY.blend -P sky_clear.py -- NEW.blend   (never overwrites)
import bpy,sys
from pathlib import Path
def apply():
    t=bpy.context.scene.world.node_tree;v=next(n for n in t.nodes if n.type=='VALUE' and n.label=='High wind streaks');old=v.outputs[0].default_value;v.outputs[0].default_value=0.
    # the same noise also made the disk of the sun patchy (1 down to .21); a clear sky has an even sun, as bright as its clearest part was
    m=next(n for n in t.nodes if n.type=='MATH' and n.operation=='MULTIPLY' and any(l.to_node.type=='MATH' and l.to_node.inputs[1].is_linked and l.to_node.inputs[1].links[0].from_node.label=='Visible disk brightness' for l in n.outputs[0].links));d=m.inputs[1].links[0].from_node;assert d.type=='MAP_RANGE';d.inputs['To Max'].default_value=1.
    print('SKY clear, streaks',round(old,3),'-> 0, sun disk even')
if __name__=='__main__':
    out=Path(sys.argv[sys.argv.index('--')+1]);assert not out.exists(),'never overwrite';apply();bpy.context.preferences.filepaths.save_version=0;bpy.context.preferences.filepaths.file_preview_type='NONE';bpy.ops.wm.save_as_mainfile(filepath=str(out),compress=True);print('SAVED',out)
