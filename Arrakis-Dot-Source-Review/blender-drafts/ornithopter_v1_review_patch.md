# Prior review patch (not standalone)

Apply the numbered edits manually to the applicable draft or integration runner. Do not run this block as a script.

```python
# Add near imports and settings. Adjust these after inspecting the copy.
from bpy_extras.object_utils import world_to_camera_view
BEATS = (1, 80, 145, 240)
EYE_ERROR = .10                 # Design units; max position offset, not yaw.
# Start with one. For two, try ((-14,10,2), (-24,32,-1)).

# Add before creating any datablocks. This checks spacing between craft,
# not terrain. The 6.5 design-unit envelope covers the draft's full sweep.
slots = [Vector((0,0,0)), *(Vector(q) for q in ESCORTS)]
for i, a in enumerate(slots):
    for b in slots[i+1:]:
        if (a-b).length <= 13.5:
            raise ValueError('Flight envelopes overlap; widen escort spacing.')

# Insert after scene.collection.children.link(root), inside the existing try.
# This temporarily scrubs only the test copy, then restores frame/subframe.
saved = scene.frame_current, scene.frame_subframe
try:
    for f in BEATS:
        if not scene.frame_start <= f <= scene.frame_end:
            raise ValueError(f'Confirm the shot timing: missing beat {f}.')
        scene.frame_set(f)
        if scene.camera != cam:
            raise ValueError(f'Frame {f} uses a different shot camera.')
        dg = bpy.context.evaluated_depsgraph_get()
        eye = cam.evaluated_get(dg)
        pose = body.evaluated_get(dg)
        err = (eye.matrix_world.translation-pose.matrix_world.translation).length
        if err > EYE_ERROR*S:
            raise ValueError(f'Frame {f}: eye offset {err:.3f}; recalibrate '
                             'the preview carrier or pilot datum, not the camera.')
        # Report geometry spanning the near plane. A report is conservative;
        # an off-screen mesh can straddle it without affecting the shot.
        inv = eye.matrix_world.normalized().inverted()
        for col in (pit, ext):
            for obj in col.objects:
                if obj.type != 'MESH':
                    continue
                ev = obj.evaluated_get(dg)
                depth = [-(inv @ (ev.matrix_world @ Vector(v))).z
                         for v in ev.bound_box]
                if min(depth) <= eye.data.clip_start <= max(depth):
                    print(f'{f}: inspect near-plane straddle: {obj.name}')
        if GLANCE:
            preview = glance.evaluated_get(dg)
            for i in range(len(ESCORTS)):
                escort = escorts.objects[f'{P}_Escort{i}_Carrier'].evaluated_get(dg)
                uv = world_to_camera_view(scene, preview, escort.matrix_world.translation)
                print(f'{f}: glance escort {i}: center {tuple(uv)}')
finally:
    scene.frame_set(saved[0], subframe=saved[1])
```
