# Prior review patch (not standalone)

Apply the numbered edits manually to the applicable draft or integration runner. Do not run this block as a script.

```python
# 1. Add beside v2's imports and configuration.
from mathutils import Vector

DUNE_RELIEF = 1.0           # Height only; 0.8 drops all dune crests by 20%.
CREST_ROUND = 0.14          # Fraction of each flank near its crest.
GROUND_NAMES = ()           # Required: exact names of receiving terrain meshes.
GROUND_RAY_HEIGHT = 10.0    # World units; must start above the local ground.
MIN_BURIAL = 0.03           # World units above the buried edge.

# 2. In preflight(), before the dune loop, insert:
if (not all(isfinite(x) for x in
            (DUNE_RELIEF, CREST_ROUND, GROUND_RAY_HEIGHT, MIN_BURIAL))
        or DUNE_RELIEF <= 0 or not 0.05 <= CREST_ROUND <= 0.25
        or not 0 < MIN_BURIAL < GROUND_RAY_HEIGHT):
    raise ValueError("Check relief, crest rounding and ground ray settings.")
# In the dune loop, replace "h <= EDGE_SINK" with
# "h * DUNE_RELIEF <= EDGE_SINK". Leave the footprint tests in place.

# 3. Add these functions immediately before dune().
def crest_profile(w, power):
    """w is 0 at the dune toe and 1 at the ridge."""
    k = 1.0 - CREST_ROUND
    if w <= k:
        return w ** power
    t = (w-k) / CREST_ROUND
    # Cubic Hermite: keep the lower profile's slope and flatten at the crest.
    a = k ** power
    tangent = CREST_ROUND * power * k ** (power-1.0)
    return ((2*t**3-3*t**2+1)*a + (t**3-2*t**2+t)*tangent
            + (-2*t**3+3*t**2))

def receiving_ground(scene):
    if not GROUND_NAMES:
        raise ValueError("Name the actual receiving terrain mesh(es).")
    depsgraph = bpy.context.evaluated_depsgraph_get()
    targets = []
    for name in GROUND_NAMES:
        obj = scene.objects.get(name)
        if obj is None or obj.type != "MESH":
            raise ValueError(f"Receiving mesh not found in the scene: {name}")
        evaluated = obj.evaluated_get(depsgraph)
        targets.append((evaluated, evaluated.matrix_world.inverted()))
    return targets

def check_dune_border(tag, verts, n, stride, ground):
    last = n*stride
    ring = ([i*stride for i in range(n+1)]
            + [last+j for j in range(1, stride)]
            + [i*stride+stride-1 for i in range(n-1, -1, -1)]
            + list(range(stride-2, 0, -1)))
    for i, index in enumerate(ring):
        p = Vector(place(*verts[index]))
        q = Vector(place(*verts[ring[(i+1) % len(ring)]]))
        for sample in (p, (p+q)*0.5):
            top = sample + Vector((0, 0, GROUND_RAY_HEIGHT))
            low = sample + Vector((0, 0, MIN_BURIAL))
            for obj, world_to_local in ground:
                start = world_to_local @ top
                delta = (world_to_local @ low) - start
                hit, *_ = obj.ray_cast(
                    start, delta.normalized(), distance=delta.length)
                if hit:
                    break
            else:
                raise ValueError(
                    f"{tag}: border not buried at ({sample.x:.2f}, "
                    f"{sample.y:.2f}); check ground height and mesh names.")

# 4. Make these replacements within v2's existing dune() and build().
# Change the dune signature to:
# def dune(collection, tag, spec, n, m, ground):
# Replace crest_h and profile with:
# crest_h = DUNE_RELIEF * height * max(0, 1-u*u)**0.9
# profile = crest_profile(1-abs(v), 1.55 if v < 0 else 1.35)
# Immediately before add_mesh() in dune(), insert:
# check_dune_border(tag, verts, n, stride, ground)
#
# In build(), right after "scene = preflight()" and before creating IDs:
# ground = receiving_ground(scene)
# Pass ground=ground in both dune() calls. Use m=28 near and m=24 far
# so the rounded crest gets a few sample rows. Keep the v2 rollback,
# original copy guard, and final collection link unchanged.
```
