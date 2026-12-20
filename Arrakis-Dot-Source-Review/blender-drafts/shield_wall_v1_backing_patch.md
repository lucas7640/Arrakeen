# Prior review patch (not standalone)

Apply the numbered edits manually to the applicable draft or integration runner. Do not run this block as a script.

```python
# 1. Add beside PATH. Fill these from the exact separate test copy.
SHOT = None       # (first frame, last frame) of the actual sequence
PATH_ERROR = None # conservative world-unit bound on curve-to-chord error
MAX_STEP = 0.25   # frames; sampling alone is not proof of clearance

# 2. Insert before the existing saved-file guard.
if bpy.app.version[:2] != (4, 5):
    raise RuntimeError('This draft targets Blender 4.5.x.')

# 3. Replace the existing PATH validation block.
if (SHOT is None or len(SHOT) != 2 or not all(isfinite(f) for f in SHOT)
        or not scene.frame_start <= SHOT[0] < SHOT[1] <= scene.frame_end
        or PATH_ERROR is None or not isfinite(PATH_ERROR) or PATH_ERROR < 0
        or len(PATH) < 2
        or any(len(p) != 4 or not all(isfinite(v) for v in p) for p in PATH)
        or PATH[0][0] != SHOT[0] or PATH[-1][0] != SHOT[1]
        or any(not 0 < b[0]-a[0] <= MAX_STEP for a, b in pairwise(PATH))):
    raise ValueError('Supply the verified shot, evaluated camera samples, '
                     'and a conservative curve allowance.')

# 4. Inside the side loop, after the four cliffs and before rng = Random(...).
    parts.append((f'Backing_{side}', 'Cliffs',
                  *rock(sign*(GAP_HALF+57), -24, 38, 15, 31,
                        CLIFF_LAYERS, 331+sign)))

# 5. Replace the pad assignment before the collision loop.
pad = (CLEARANCE + PATH_ERROR) / SCALE
# In hits_box(), replace `if abs(d) < 1e-9` with `if d == 0.0`.
# Keep the existing saddle, duplicate-family and exact-copy guards.
```
