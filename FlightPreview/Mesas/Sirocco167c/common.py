s=bpy.context.scene;D=bpy.data;cam=s.camera;U=1.5;follow=D.objects['Kestrel | Camera follower'];pov=D.objects['Passage | Airframe']
args=sys.argv[sys.argv.index('--')+1:]
def save(name):
 target=P/(name+'.blend')
 assert not target.exists()
 s.frame_set(1)
 bpy.context.preferences.filepaths.file_preview_type='NONE'
 bpy.ops.wm.save_as_mainfile(filepath=str(target),compress=True,relative_remap=True,copy=True)
 print('SAVED',target,flush=True)
