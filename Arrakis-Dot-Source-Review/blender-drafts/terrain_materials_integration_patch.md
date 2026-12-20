# Prior review patch (not standalone)

Apply the numbered edits manually to the applicable draft or integration runner. Do not run this block as a script.

```python
# Add to the guarded integration runner. new_id(group, *args) MUST
# register every created ID for rollback in dependency-safe order.
# Build before linking staged preview collections into the scene.
from math import isfinite

LOOK = "ARRAKIS_LOOK_PREVIEW_v1"

def terrain_look(new_id, datum, wind_heading_rad, world_units_per_meter):
    if (len(datum) != 3 or not all(isfinite(v) for v in
            (*datum, wind_heading_rad, world_units_per_meter))
            or world_units_per_meter <= 0):
        raise ValueError("Confirm the shared datum and world units per meter.")
    if any(x.name.startswith(LOOK) for g in
           (bpy.data.collections, bpy.data.objects, bpy.data.materials) for x in g):
        raise RuntimeError("Look preview already exists.")
    look = new_id(bpy.data.collections, LOOK)
    anchor = new_id(bpy.data.objects, LOOK+"_WindDatum", None)
    look.objects.link(anchor)
    anchor.location = datum
    anchor.rotation_euler.z = wind_heading_rad

    def make(role, low, high, rough):
        rock = role == "WallRock"
        m = new_id(bpy.data.materials, LOOK+"_"+role)
        m.use_nodes = True
        nodes, links = m.node_tree.nodes, m.node_tree.links
        bs = next(n for n in nodes if n.type == "BSDF_PRINCIPLED")
        bs.inputs["Roughness"].default_value = rough
        tex = nodes.new("ShaderNodeTexCoord")
        tex.object = anchor
        units = nodes.new("ShaderNodeVectorMath")
        units.operation = "SCALE"
        units.inputs["Scale"].default_value = 1/world_units_per_meter
        links.new(tex.outputs["Object"], units.inputs[0])

        stretch = nodes.new("ShaderNodeVectorMath")
        stretch.operation = "MULTIPLY"
        stretch.inputs[1].default_value = (.22,.22,2.3) if rock else (1,1,1)
        links.new(units.outputs["Vector"], stretch.inputs[0])
        broad = nodes.new("ShaderNodeTexNoise")
        broad.inputs["Scale"].default_value = .55 if rock else .11
        links.new(stretch.outputs["Vector"], broad.inputs["Vector"])
        ramp = nodes.new("ShaderNodeValToRGB")
        ramp.color_ramp.elements[0].color = (*low,1)
        ramp.color_ramp.elements[1].color = (*high,1)
        links.new(broad.outputs["Fac"], ramp.inputs["Fac"])
        links.new(ramp.outputs["Color"], bs.inputs["Base Color"])

        if role == "SandNear":
            fine = nodes.new("ShaderNodeTexNoise")
            fine.inputs["Scale"].default_value = 7.0
            links.new(units.outputs["Vector"], fine.inputs["Vector"])
            bump = nodes.new("ShaderNodeBump")
            bump.inputs["Strength"].default_value = .16
            bump.inputs["Distance"].default_value = .014*world_units_per_meter
            links.new(fine.outputs["Fac"], bump.inputs["Height"])
            links.new(bump.outputs["Normal"], bs.inputs["Normal"])
        return m

    lo, hi = (.26,.17,.10), (.42,.31,.21)   # Scene-linear starting colors.
    return look, {
        "SandNear":make("SandNear",lo,hi,.79),
        "SandFar":make("SandFar",lo,hi,.79),
        "WallRock":make("WallRock",(.10,.083,.070),(.27,.202,.146),.84),
    }

# Integration call sites, not a scene-wide name scan:
# Dune add_mesh(): after creating the new mesh, assign by exact tag family.
# Near_Dune_ -> SandNear; Far_Dune_ -> SandFar; Far_Outcrop_ -> WallRock.
# Wall mesh creation: Cliff_, Backing_, Talus_ -> WallRock.
# Append the one role material with mesh.materials.append(look_mats[role]).
# Future wall-foot drift meshes -> SandNear, using the same WindDatum.
# Don't touch existing receiving ground or thopter material slots.
# Link the new Look collection only on successful integration.
```
