"""Build CK3 horse-ear and horse-tail portrait accessories from the vanilla horse.

This script is intentionally deterministic.  It imports the documented source
meshes through IO PDX Mesh, extracts vertices influenced by the horse ear/tail
bones, moves them into the female head/torso coordinate spaces, re-skins each
piece to the corresponding CK3 portrait skeleton and exports game .mesh files.
"""

from __future__ import annotations

import json
from pathlib import Path

import bmesh
import bpy
from mathutils import Vector

from io_pdx_mesh.pdx_blender.blender_import_export import export_meshfile, import_meshfile


GAME = Path(r"D:\steamdir\steamapps\common\Crusader Kings III\game")
REPO = Path(r"C:\Users\Administrator\Documents\Paradox Interactive\Crusader Kings III\mod\UMA_Cavalry")
OUTPUT = REPO / "mod" / "UMA" / "gfx" / "models" / "portraits" / "uma_horse_girl"
SOURCE_BLEND = REPO / "tools" / "blender" / "uma_horse_girl_accessories.blend"

HORSE_MESH = GAME / "gfx" / "models" / "pets" / "horses" / "ep2_horse_01.mesh"
HEAD_MESH = GAME / "gfx" / "models" / "portraits" / "female_head" / "female_head.mesh"
BODY_MESH = GAME / "gfx" / "models" / "portraits" / "female_body" / "female_body.mesh"

EAR_GROUPS = {"bn_l_ear", "bn_r_ear"}
TAIL_GROUPS = {"bn_joint25", "bn_joint26", "bn_joint27", "bn_joint28", "bn_joint29"}


def reset_scene() -> None:
    bpy.ops.object.select_all(action="SELECT")
    bpy.ops.object.delete(use_global=False)
    for datablocks in (bpy.data.meshes, bpy.data.armatures, bpy.data.materials):
        for datablock in list(datablocks):
            if datablock.users == 0:
                datablocks.remove(datablock)


def import_parts(path: Path) -> tuple[list[bpy.types.Object], list[bpy.types.Object]]:
    before = set(bpy.data.objects)
    import_meshfile(
        str(path),
        imp_mesh=True,
        imp_skel=True,
        imp_locs=False,
        join_materials=False,
    )
    imported = list(set(bpy.data.objects) - before)
    meshes = [obj for obj in imported if obj.type == "MESH"]
    rigs = [obj for obj in imported if obj.type == "ARMATURE"]
    return meshes, rigs


def influenced_vertices(
    obj: bpy.types.Object,
    group_names: set[str],
    threshold: float,
    spatial_filter,
) -> set[int]:
    group_indices = {group.index for group in obj.vertex_groups if group.name in group_names}
    selected = {
        vertex.index
        for vertex in obj.data.vertices
        if spatial_filter(vertex.co)
        and any(item.group in group_indices and item.weight >= threshold for item in vertex.groups)
    }
    return selected


def extracted_copy(source: bpy.types.Object, selected: set[int], name: str) -> bpy.types.Object:
    mesh = source.data.copy()
    mesh.name = name
    obj = bpy.data.objects.new(name, mesh)
    bpy.context.collection.objects.link(obj)

    bm = bmesh.new()
    bm.from_mesh(mesh)
    bm.verts.ensure_lookup_table()
    bmesh.ops.delete(bm, geom=[vert for vert in bm.verts if vert.index not in selected], context="VERTS")
    bm.to_mesh(mesh)
    bm.free()
    mesh.update()
    return obj


def transform_ears(obj: bpy.types.Object) -> None:
    scale = 0.58
    source = {
        1: Vector((7.9237938, -78.1539078, 183.6734009)),
        -1: Vector((-7.9237900, -78.1539612, 183.6732178)),
    }
    target = {
        1: Vector((5.7, 0.2, 53.2)),
        -1: Vector((-5.7, 0.2, 53.2)),
    }
    for vertex in obj.data.vertices:
        side = 1 if vertex.co.x >= 0 else -1
        vertex.co = target[side] + (vertex.co - source[side]) * scale


def transform_tail(obj: bpy.types.Object) -> None:
    source_base = Vector((0.0, 98.3630829, 137.1644135))
    target_base = Vector((0.0, 13.0, 82.0))
    scale = 0.62
    for vertex in obj.data.vertices:
        vertex.co = target_base + (vertex.co - source_base) * scale


def reskin(obj: bpy.types.Object, rig: bpy.types.Object, bone_name: str) -> None:
    for modifier in list(obj.modifiers):
        obj.modifiers.remove(modifier)
    for group in list(obj.vertex_groups):
        obj.vertex_groups.remove(group)
    group = obj.vertex_groups.new(name=bone_name)
    group.add(list(range(len(obj.data.vertices))), 1.0, "REPLACE")
    modifier = obj.modifiers.new(name="Armature", type="ARMATURE")
    modifier.object = rig
    obj.parent = rig


def retarget_material_textures(obj: bpy.types.Object) -> None:
    replacements = {
        "ep2_horse_body_01_diffuse.dds": "uma_horse_body_diffuse.dds",
        "ep2_horse_body_01_normal.dds": "uma_horse_body_normal.dds",
        "ep2_horse_body_01_properties.dds": "uma_horse_body_properties.dds",
    }
    for material_slot in obj.material_slots:
        material = material_slot.material
        if material is None or material.node_tree is None:
            continue
        for node in material.node_tree.nodes:
            image = getattr(node, "image", None)
            if image is None:
                continue
            replacement = replacements.get(Path(image.filepath).name)
            if replacement:
                image.filepath = str(OUTPUT / replacement)


def mesh_bounds(obj: bpy.types.Object) -> dict[str, list[float]]:
    points = [vertex.co for vertex in obj.data.vertices]
    return {
        "min": [round(min(point[i] for point in points), 4) for i in range(3)],
        "max": [round(max(point[i] for point in points), 4) for i in range(3)],
    }


def export_one(obj: bpy.types.Object, rig: bpy.types.Object, path: Path) -> None:
    bpy.ops.object.select_all(action="DESELECT")
    obj.select_set(True)
    rig.select_set(True)
    bpy.context.view_layer.objects.active = obj
    export_meshfile(
        str(path),
        exp_mesh=True,
        exp_skel=True,
        exp_locs=False,
        exp_selected=True,
        sort_verts="+",
        plain_txt=False,
    )


def main() -> None:
    OUTPUT.mkdir(parents=True, exist_ok=True)
    reset_scene()

    horse_meshes, horse_rigs = import_parts(HORSE_MESH)
    horse_body = max(horse_meshes, key=lambda obj: len(obj.data.vertices))

    # Bone weights locate the intended parts; conservative spatial gates keep
    # neighboring scalp/rump polygons (which share blended weights) out of the
    # exported accessories.
    ear_indices = influenced_vertices(
        horse_body,
        EAR_GROUPS,
        threshold=0.15,
        spatial_filter=lambda co: abs(co.x) >= 5.5 and co.z >= 176.0,
    )
    tail_indices = influenced_vertices(
        horse_body,
        TAIL_GROUPS,
        threshold=0.10,
        spatial_filter=lambda co: abs(co.x) <= 14.0 and co.y >= 91.0,
    )
    ears = extracted_copy(horse_body, ear_indices, "uma_horse_earsShape")
    tail = extracted_copy(horse_body, tail_indices, "uma_horse_tailShape")
    transform_ears(ears)
    transform_tail(tail)
    retarget_material_textures(ears)
    retarget_material_textures(tail)

    # The source horse is no longer needed; remove it before importing the two
    # portrait skeletons so export can resolve each attachment unambiguously.
    for obj in horse_meshes + horse_rigs:
        bpy.data.objects.remove(obj, do_unlink=True)

    head_meshes, head_rigs = import_parts(HEAD_MESH)
    head_rig = head_rigs[0]
    body_meshes, body_rigs = import_parts(BODY_MESH)
    body_rig = body_rigs[0]
    reskin(ears, head_rig, "bn_h_head")
    reskin(tail, body_rig, "body_root")

    for obj in head_meshes + body_meshes:
        obj.hide_render = True
        obj.hide_set(True)

    export_one(ears, head_rig, OUTPUT / "uma_horse_ears.mesh")
    export_one(tail, body_rig, OUTPUT / "uma_horse_tail.mesh")

    bpy.context.preferences.filepaths.save_version = 0
    bpy.ops.wm.save_as_mainfile(filepath=str(SOURCE_BLEND))
    report = {
        "source": str(HORSE_MESH),
        "ears": {
            "vertices": len(ears.data.vertices),
            "polygons": len(ears.data.polygons),
            "bounds": mesh_bounds(ears),
        },
        "tail": {
            "vertices": len(tail.data.vertices),
            "polygons": len(tail.data.polygons),
            "bounds": mesh_bounds(tail),
        },
    }
    print("UMA_BUILD_REPORT " + json.dumps(report, ensure_ascii=False))


if __name__ == "__main__":
    main()
