"""Render a rear three-quarter preview of the generated portrait accessories."""

from pathlib import Path

import bpy
from mathutils import Vector


REPO = Path(r"C:\Users\Administrator\Documents\Paradox Interactive\Crusader Kings III\mod\UMA_Cavalry")
OUTPUT = REPO / "tools" / "blender" / "uma_horse_girl_preview.png"


def point_camera(camera: bpy.types.Object, target: Vector) -> None:
    camera.rotation_euler = (target - camera.location).to_track_quat("-Z", "Y").to_euler()


def main() -> None:
    scene = bpy.context.scene
    scene.render.engine = "BLENDER_WORKBENCH"
    scene.display.shading.light = "STUDIO"
    scene.display.shading.color_type = "OBJECT"
    scene.display.shading.show_shadows = True
    scene.display.shading.show_cavity = True
    scene.display.shading.cavity_type = "WORLD"
    scene.display.shading.show_specular_highlight = True
    scene.render.resolution_x = 720
    scene.render.resolution_y = 900
    scene.render.resolution_percentage = 100
    scene.render.image_settings.file_format = "PNG"
    scene.render.film_transparent = False

    for obj in bpy.data.objects:
        if obj.type in {"MESH", "ARMATURE"}:
            obj.hide_render = obj.type == "ARMATURE"
            obj.hide_set(False)

    ears = bpy.data.objects.get("uma_horse_earsShape")
    tail = bpy.data.objects.get("uma_horse_tailShape")
    head = next(obj for obj in bpy.data.objects if obj.type == "MESH" and obj.name.startswith("female_head"))
    body = next(obj for obj in bpy.data.objects if obj.type == "MESH" and obj.name.startswith("female_body"))
    head_rig = ears.parent
    head_rig.location.z = 106.5
    head.location.z = 106.5

    head.color = (0.72, 0.65, 0.61, 1.0)
    body.color = (0.34, 0.38, 0.44, 1.0)
    ears.color = (0.38, 0.16, 0.08, 1.0)
    tail.color = (0.38, 0.16, 0.08, 1.0)

    camera_data = bpy.data.cameras.new("UMA_preview_camera")
    camera = bpy.data.objects.new("UMA_preview_camera", camera_data)
    scene.collection.objects.link(camera)
    camera.location = Vector((155.0, 285.0, 132.0))
    camera.data.lens = 58
    point_camera(camera, Vector((0.0, 0.0, 91.0)))
    scene.camera = camera

    scene.render.filepath = str(OUTPUT)
    bpy.ops.render.render(write_still=True)
    print(f"UMA_PREVIEW {OUTPUT}")


if __name__ == "__main__":
    main()
