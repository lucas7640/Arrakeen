# Neutral clay studio shared by the look scripts (uses M, Vector, math, bpy from hkit.py)
def studio(sc, floor=0.0):
    sc.render.engine = 'CYCLES'
    try:
        pr = bpy.context.preferences.addons['cycles'].preferences; pr.compute_device_type = 'OPTIX'; pr.get_devices()
        for d in pr.devices: d.use = d.type == 'OPTIX'
        sc.cycles.device = 'GPU'
    except Exception as e: print("GPU", e)
    sc.cycles.samples = 40; sc.cycles.use_denoising = True; sc.view_settings.view_transform = 'AgX'
    w = bpy.data.worlds.new("Studio"); sc.world = w; w.use_nodes = True; w.node_tree.nodes["Background"].inputs[0].default_value = (.75, .78, .82, 1); w.node_tree.nodes["Background"].inputs[1].default_value = .42
    st = bpy.data.collections.new("Review stage (not part of the asset)"); sc.collection.children.link(st)
    sun = bpy.data.objects.new("Key sun", bpy.data.lights.new("Key sun", 'SUN')); st.objects.link(sun); sun.data.energy = 4.6; sun.data.angle = math.radians(2)
    sun.rotation_euler = (-Vector((.45, -.62, .72))).to_track_quat('-Z', 'Y').to_euler()
    me = bpy.data.meshes.new("Studio floor"); s = 3000 * M; me.from_pydata([(-s, -s, 0), (s, -s, 0), (s, s, 0), (-s, s, 0)], [], [(0, 1, 2, 3)]); g = bpy.data.objects.new("Studio floor", me); st.objects.link(g); g.location.z = floor * M
    m = bpy.data.materials.new("Studio floor"); m.use_nodes = True; m.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (.22, .215, .21, 1); m.node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value = .9; me.materials.append(m)
    cam = bpy.data.objects.new("Review camera", bpy.data.cameras.new("Review camera")); st.objects.link(cam); sc.camera = cam; cam.data.clip_end = 20000
    return g
def clay(obs, on=True):
    c = bpy.data.materials.get("Clay") or bpy.data.materials.new("Clay"); c.use_nodes = True; p = c.node_tree.nodes["Principled BSDF"]; p.inputs["Base Color"].default_value = (.40, .355, .30, 1); p.inputs["Roughness"].default_value = .62
    k = bpy.data.materials.get("Clay glass") or bpy.data.materials.new("Clay glass"); k.use_nodes = True; k.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (.10, .10, .11, 1); k.node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value = .3
    for o in obs:
        for s in o.material_slots:
            glass = s.material and s.material.name.endswith(("| glass", "windows, warm"))
            s.link = 'OBJECT' if on else 'DATA'
            if on: s.material = k if glass else c
def shoot(sc, loc, tgt, lens, path, width=960, h=.5625):
    cam = sc.camera; cam.data.type = 'PERSP'; cam.data.lens = lens; cam.location = Vector(loc) * M; cam.rotation_euler = (Vector(tgt) * M - cam.location).to_track_quat('-Z', 'Y').to_euler()
    sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage = width, int(width * h), 100; sc.render.filepath = os.path.abspath(path); bpy.ops.render.render(write_still=True); print("STILL", path)
