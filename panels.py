import bpy
from bpy.types import Panel


class GONDOLA_PT_panel(Panel):
    bl_label       = "Gondola"
    bl_idname      = "GONDOLA_PT_panel"
    bl_space_type  = "VIEW_3D"
    bl_region_type = "UI"
    bl_category    = "Store Generator"

    def draw(self, context):
        layout = self.layout
        props  = context.scene.gondola_props

        # ── Single Gondola ────────────────────────────────────────────────
        box = layout.box()
        box.label(text="Single Gondola", icon="MESH_CUBE")

        col = box.column(align=True)
        col.prop(props, "gondola_width")
        col.prop(props, "gondola_depth")
        col.prop(props, "gondola_height")

        col.separator()
        col.prop(props, "shelf_count")
        col.prop(props, "base_height")
        col.prop(props, "double_sided")
        col.prop(props, "sections")

        col.separator()

        # ── Articles ──────────────────────────────────────────────────────
        sub = box.box()
        sub.label(text="Articles", icon="LINENUMBERS_ON")
        scol = sub.column(align=True)
        scol.prop(props, "base_article")
        scol.prop(props, "cap_article")
        scol.prop(props, "upright_article")
        scol.prop(props, "shelf_article")

        col.separator()
        col.operator("gondola.add_single", icon="ADD")

        layout.separator()

        # ── Store Layout ──────────────────────────────────────────────────
        box = layout.box()
        box.label(text="Store Layout", icon="GRID")

        col = box.column(align=True)
        col.prop(props, "aisle_count")
        col.prop(props, "gondolas_per_aisle")
        col.prop(props, "aisle_spacing")
        col.prop(props, "gondola_spacing")
        col.prop(props, "layout_origin")

        col.separator()
        col.operator("gondola.generate_layout", icon="PLAY")
        col.operator("gondola.clear_layout",    icon="TRASH")
        col.separator()
        col.operator("gondola.export_bom",      icon="EXPORT")


# ---------------------------------------------------------------------------
# Registration
# ---------------------------------------------------------------------------

classes = [GONDOLA_PT_panel]


def register():
    for cls in classes:
        bpy.utils.register_class(cls)


def unregister():
    for cls in reversed(classes):
        bpy.utils.unregister_class(cls)
