import bpy
import csv
from bpy.types import Operator
from bpy.props import StringProperty
from bpy_extras.io_utils import ExportHelper
from mathutils import Vector

from .mesh_builder import (
    build_gondola,
    _ensure_collection,
    _move_to_collection,
    ELEMENT_W,
)

COLLECTION_GONDOLAS = "Gondolas"
COLLECTION_LAYOUT   = "Store Layout"

# BOM custom-property key pairs written by mesh_builder._store_bom.
# Order matches the part sequence in GONDOLE.md.
_BOM_KEYS = (
    ("leg_article",        "leg_count"),
    ("insert_article",     "insert_count"),
    ("support_A_article",  "support_A_count"),
    ("support_B_article",  "support_B_count"),
    ("back_panel_article", "back_panel_count"),
    ("shelf_A_article",    "shelf_A_count"),
    ("shelf_B_article",    "shelf_B_count"),
    ("bracket_A_article",  "bracket_A_count"),
    ("bracket_B_article",  "bracket_B_count"),
)


def _get_props(context):
    return context.scene.gondola_props


def _copy_bom_props(src: bpy.types.Object, dst: bpy.types.Object) -> None:
    """Copy all BOM custom properties from src to dst."""
    for art_key, cnt_key in _BOM_KEYS:
        if art_key in src:
            dst[art_key] = src[art_key]
        if cnt_key in src:
            dst[cnt_key] = src[cnt_key]


# ---------------------------------------------------------------------------
# Operators
# ---------------------------------------------------------------------------

class GONDOLA_OT_add_single(Operator):
    """Add a single gondola at the 3D cursor position"""
    bl_idname  = "gondola.add_single"
    bl_label   = "Add Gondola"
    bl_options = {"REGISTER", "UNDO"}

    def execute(self, context):
        props    = _get_props(context)
        cursor   = context.scene.cursor.location
        location = (cursor.x, cursor.y, cursor.z)

        obj = build_gondola(context, props, location=location)

        col = _ensure_collection(COLLECTION_GONDOLAS)
        _move_to_collection(obj, col)

        bpy.ops.object.select_all(action="DESELECT")
        obj.select_set(True)
        context.view_layer.objects.active = obj

        self.report({"INFO"}, f"Gondola added to '{COLLECTION_GONDOLAS}'")
        return {"FINISHED"}


class GONDOLA_OT_generate_layout(Operator):
    """Generate a full store layout (grid of gondola aisles)"""
    bl_idname  = "gondola.generate_layout"
    bl_label   = "Generate Layout"
    bl_options = {"REGISTER", "UNDO"}

    def execute(self, context):
        props = _get_props(context)
        col   = _ensure_collection(COLLECTION_LAYOUT)

        origin = Vector(props.layout_origin)

        # X-step between gondola run starts (run width + gap between runs)
        gondola_run = ELEMENT_W * props.elements
        x_step      = gondola_run + props.gondola_spacing

        # Build one real gondola as the template (at origin)
        template = build_gondola(context, props, location=(origin.x, origin.y, origin.z))
        template.name = "Gondola_Template"
        _move_to_collection(template, col)

        created = [template]

        for aisle_idx in range(props.aisle_count):
            y_pos = origin.y + aisle_idx * props.aisle_spacing

            for gondola_idx in range(props.gondolas_per_aisle):
                x_pos = origin.x + gondola_idx * x_step

                if aisle_idx == 0 and gondola_idx == 0:
                    # Template already placed at origin; just update its position
                    template.location = Vector((x_pos, y_pos, origin.z))
                    continue

                # Create a linked duplicate: shares the same mesh data as template.
                # This keeps file size small and allows bulk geometry edits.
                dup = bpy.data.objects.new(
                    f"Gondola_A{aisle_idx + 1}_G{gondola_idx + 1}",
                    template.data,
                )
                dup.location = Vector((x_pos, y_pos, origin.z))

                # BOM data lives on the object (not on the mesh), so copy it.
                _copy_bom_props(template, dup)

                col.objects.link(dup)
                created.append(dup)

        self.report(
            {"INFO"},
            f"Layout: {props.aisle_count} aisles × "
            f"{props.gondolas_per_aisle} gondolas "
            f"({len(created)} objects)",
        )
        return {"FINISHED"}


class GONDOLA_OT_clear_layout(Operator):
    """Remove all objects from the Store Layout collection"""
    bl_idname  = "gondola.clear_layout"
    bl_label   = "Clear Layout"
    bl_options = {"REGISTER", "UNDO"}

    def execute(self, context):
        col = bpy.data.collections.get(COLLECTION_LAYOUT)
        if col is None:
            self.report({"INFO"}, "No Store Layout collection found")
            return {"CANCELLED"}

        to_remove = list(col.objects)
        count = len(to_remove)

        for obj in to_remove:
            mesh = obj.data if obj.type == "MESH" else None
            bpy.data.objects.remove(obj, do_unlink=True)
            # Remove mesh only when no other objects reference it
            if mesh and mesh.users == 0:
                bpy.data.meshes.remove(mesh)

        self.report({"INFO"}, f"Cleared {count} object(s) from '{COLLECTION_LAYOUT}'")
        return {"FINISHED"}


class GONDOLA_OT_export_bom(Operator, ExportHelper):
    """Export a bill of materials (CSV) for all gondolas in the scene"""
    bl_idname    = "gondola.export_bom"
    bl_label     = "Export BOM"
    bl_options   = {"REGISTER"}

    filename_ext = ".csv"
    filter_glob: StringProperty(default="*.csv", options={"HIDDEN"})

    def execute(self, context):
        from collections import defaultdict

        totals = defaultdict(int)   # article -> total quantity

        for col_name in (COLLECTION_GONDOLAS, COLLECTION_LAYOUT):
            col = bpy.data.collections.get(col_name)
            if col is None:
                continue
            for obj in col.objects:
                for art_key, cnt_key in _BOM_KEYS:
                    article = obj.get(art_key, "")
                    count   = obj.get(cnt_key, 0)
                    if article and count:
                        totals[article] += count

        if not totals:
            self.report({"WARNING"}, "No gondola data found. Add a gondola first.")
            return {"CANCELLED"}

        with open(self.filepath, "w", newline="", encoding="utf-8") as f:
            writer = csv.writer(f)
            writer.writerow(["Article", "Quantity"])
            for article, count in sorted(totals.items()):
                writer.writerow([article, count])

        self.report({"INFO"}, f"BOM exported: {len(totals)} articles → {self.filepath}")
        return {"FINISHED"}


# ---------------------------------------------------------------------------
# Registration
# ---------------------------------------------------------------------------

classes = [
    GONDOLA_OT_add_single,
    GONDOLA_OT_generate_layout,
    GONDOLA_OT_clear_layout,
    GONDOLA_OT_export_bom,
]


def register():
    for cls in classes:
        bpy.utils.register_class(cls)


def unregister():
    for cls in reversed(classes):
        bpy.utils.unregister_class(cls)
