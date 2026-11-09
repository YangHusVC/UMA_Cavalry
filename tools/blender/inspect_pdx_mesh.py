"""Import CK3 meshes with IO PDX Mesh and print their scene structure.

Run through Blender, for example:
    blender --background --python inspect_pdx_mesh.py -- source.mesh [source2.mesh ...]
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

import bpy


def _script_args() -> list[str]:
    return sys.argv[sys.argv.index("--") + 1 :] if "--" in sys.argv else []


def _bounds(obj: bpy.types.Object) -> dict[str, list[float]]:
    points = [obj.matrix_world @ vertex.co for vertex in obj.data.vertices]
    return {
        "min": [min(point[i] for point in points) for i in range(3)],
        "max": [max(point[i] for point in points) for i in range(3)],
    }


def main() -> None:
    from io_pdx_mesh.pdx_blender.blender_import_export import import_meshfile

    bpy.ops.object.select_all(action="SELECT")
    bpy.ops.object.delete(use_global=False)

    sources = [Path(value) for value in _script_args()]
    if not sources:
        raise SystemExit("No .mesh source path supplied after --")

    for source in sources:
        before = set(bpy.data.objects)
        # Blender 4 removed the legacy operator context dictionary used by the
        # add-on's material-joining path, so preserve material parts here.
        import_meshfile(
            str(source),
            imp_mesh=True,
            imp_skel=True,
            imp_locs=True,
            join_materials=False,
        )
        imported = sorted(set(bpy.data.objects) - before, key=lambda item: item.name)
        print(f"UMA_INSPECT_SOURCE {source}")
        for obj in imported:
            record: dict[str, object] = {"name": obj.name, "type": obj.type}
            if obj.type == "MESH":
                record.update(
                    vertices=len(obj.data.vertices),
                    polygons=len(obj.data.polygons),
                    materials=[slot.material.name if slot.material else None for slot in obj.material_slots],
                    vertex_groups=[group.name for group in obj.vertex_groups],
                    bounds=_bounds(obj),
                )
            elif obj.type == "ARMATURE":
                relevant = ("root", "head", "neck", "cervical", "spine", "thoracic", "cloak")
                record.update(
                    bone_count=len(obj.data.bones),
                    bones=[
                        {
                            "name": bone.name,
                            "parent": bone.parent.name if bone.parent else None,
                            "head": list(bone.head_local),
                            "tail": list(bone.tail_local),
                        }
                        for bone in obj.data.bones
                        if any(token in bone.name.lower() for token in relevant)
                    ]
                )
            print("UMA_INSPECT_OBJECT " + json.dumps(record, ensure_ascii=False))


if __name__ == "__main__":
    main()
