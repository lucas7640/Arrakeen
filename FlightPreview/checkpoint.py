from pathlib import Path
import bpy,sys
sys.path.insert(0,str(Path(__file__).parent))
import integration as I
stage=I.run()
bpy.ops.wm.save_as_mainfile(filepath=str(I.out/'Approach.blend'),copy=True,relative_remap=True)
