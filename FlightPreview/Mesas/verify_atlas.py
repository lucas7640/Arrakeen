"""Check the fictional cockpit display against the saved shot in Blender."""
import math

import bpy


def check_display():
    data = bpy.data
    scene = bpy.context.scene
    assert (scene.frame_start, scene.frame_end, scene.render.fps) == (1, 7200, 24)
    assert scene.camera.name == "Passage | Pilot"
    assert scene.unit_settings.scale_length == 1.5
    body = data.objects["Passage | Airframe"]
    nodes = data.materials["Atlas • position and heading"].node_tree.nodes
    assert nodes["Image Texture"].image.packed_file
    inputs = nodes["Aircraft to chart"].inputs
    labels = [
        obj.data.body for obj in data.collections["270 | NIGHTJAR   •   04 + 06"].all_objects
        if obj.type == "FONT" and not obj.hide_render
    ]
    assert labels and all(label.replace(".", "").isdigit() for label in labels)
    assert data.objects["NJ | Inlaid cockpit glyphs"].data.polygons

    # Chart width is 4096 pixels at 12 fictional metres per pixel.
    width = 4096 * 12
    origin_y = 52 + 8046.72 / scene.unit_settings.scale_length
    worst_distance = worst_angle = 0.0
    for frame in range(1, scene.frame_end + 1):
        scene.frame_set(frame)
        uv = inputs["Location"].default_value
        x = (body.location.x - 5) * scene.unit_settings.scale_length
        y = (body.location.y - origin_y) * scene.unit_settings.scale_length
        distance = math.hypot((uv.x - .5) * width - x, (uv.y - .5) * width - y)
        angle = abs(inputs["Rotation"].default_value.z - body.rotation_euler.z)
        assert min(uv.x, uv.y, 1 - uv.x, 1 - uv.y) * width > 4000, frame
        assert distance < .015 and angle < 1e-5, (frame, distance, angle)
        worst_distance = max(worst_distance, distance)
        worst_angle = max(worst_angle, angle)
    print(f"7200 frames passed. Maximum differences {worst_distance:.6f} m, {worst_angle:.8f} rad")


if __name__ == "__main__":
    check_display()
