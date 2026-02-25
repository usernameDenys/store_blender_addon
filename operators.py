import bpy
import csv
from bpy.types import Operator
from bpy.props import StringProperty
from bpy_extras.io_utils import ExportHelper
from mathutils import Vector

from .mesh_builder import build_gondola, _ensure_collection, _move_to_collection

COLLECTION_GONDOLAS = "Gondolas"
COLLECTION_LAYOUT   = "Store Layout"


# ---------------------------------------------------------------------------
# Helper
# ---------------------------------------------------------------------------

def _get_props(context):
    return context.scene.gondola_props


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

        # Make the new object active and selected
        bpy.ops.object.select_all(action="DESELECT")
        obj.select_set(True)
        context.view_layer.objects.active = obj

        self.report({"INFO"}, f"Gondola added to collection '{COLLECTION_GONDOLAS}'")
        return {"FINISHED"}


class GONDOLA_OT_generate_layout(Operator):
    """Generate a full store layout (grid of gondola aisles)"""
    bl_idname  = "gondola.generate_layout"
    bl_label   = "Generate Layout"
    bl_options = {"REGISTER", "UNDO"}

    def execute(self, context):
        props = _get_props(context)

        col = _ensure_collection(COLLECTION_LAYOUT)

        origin  = Vector(props.layout_origin)
        # Total length of one aisle (all gondola sections end-to-end)
        gondola_run = (
            props.gondola_width * props.sections
            + props.gondola_spacing * (props.sections - 1)
        )
        aisle_step = gondola_run + props.gondola_spacing

        # Build one template gondola, then duplicate it
        template_location = (origin.x, origin.y, origin.z)
        template = build_gondola(context, props, location=template_location)
        template.name = "Gondola_Template"
        _move_to_collection(template, col)
        template.hide_set(False)

        created_objects = [template]

        for aisle_idx in range(props.aisle_count):
            y_pos = origin.y + aisle_idx * props.aisle_spacing

            for gondola_idx in range(props.gondolas_per_aisle):
                x_pos = origin.x + gondola_idx * aisle_step

                if aisle_idx == 0 and gondola_idx == 0:
                    # The template already sits here
                    template.location = Vector((x_pos, y_pos, origin.z))
                    continue

                # Linked duplicate of the template
                bpy.ops.object.select_all(action="DESELECT")
                template.select_set(True)
                context.view_layer.objects.active = template
                bpy.ops.object.duplicate(linked=True)

                dup = context.active_object
                dup.location = Vector((x_pos, y_pos, origin.z))
                dup.name = f"Gondola_A{aisle_idx + 1}_G{gondola_idx + 1}"
                _move_to_collection(dup, col)
                created_objects.append(dup)

        self.report(
            {"INFO"},
            f"Layout generated: {props.aisle_count} aisles × "
            f"{props.gondolas_per_aisle} gondolas "
            f"({len(created_objects)} objects)",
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

        # Collect objects to remove (iterate over a copy)
        to_remove = list(col.objects)
        bpy.ops.object.select_all(action="DESELECT")
        for obj in to_remove:
            obj.select_set(True)

        count = len(to_remove)
        bpy.ops.object.delete()

        self.report({"INFO"}, f"Cleared {count} object(s) from '{COLLECTION_LAYOUT}'")
        return {"FINISHED"}


_PART_LABELS = {
    "base":    "Base",
    "cap":     "Top Cap",
    "upright": "Upright",
    "shelf":   "Shelf",
}


class GONDOLA_OT_export_bom(Operator, ExportHelper):
    """Export a bill of materials (CSV) for all gondolas in the scene"""
    bl_idname      = "gondola.export_bom"
    bl_label       = "Export BOM"
    bl_options     = {"REGISTER"}

    filename_ext   = ".csv"
    filter_glob: StringProperty(default="*.csv", options={"HIDDEN"})

    def execute(self, context):
        from collections import defaultdict

        totals = defaultdict(int)   # article -> total count
        labels = {}                 # article -> human-readable part type

        for col_name in (COLLECTION_GONDOLAS, COLLECTION_LAYOUT):
            col = bpy.data.collections.get(col_name)
            if col is None:
                continue
            for obj in col.objects:
                for part in _PART_LABELS:
                    art = obj.get(f"{part}_article", "")
                    cnt = obj.get(f"{part}_count",   0)
                    if art:
                        totals[art] += cnt
                        labels[art]  = _PART_LABELS[part]

        if not totals:
            self.report({"WARNING"}, "No gondola data found. Generate a layout first.")
            return {"CANCELLED"}

        with open(self.filepath, "w", newline="", encoding="utf-8") as f:
            writer = csv.writer(f)
            writer.writerow(["Article", "Type", "Quantity"])
            for article, count in sorted(totals.items()):
                writer.writerow([article, labels[article], count])

        self.report({"INFO"}, f"BOM exported to {self.filepath}  ({len(totals)} lines)")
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
