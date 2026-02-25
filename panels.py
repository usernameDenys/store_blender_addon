import bpy
from bpy.types import Panel


# ---------------------------------------------------------------------------
# Root panel  (defines the tab; draws nothing itself)
# ---------------------------------------------------------------------------

class STORE_PT_main(Panel):
    bl_label       = "Store Generator"
    bl_idname      = "STORE_PT_main"
    bl_space_type  = "VIEW_3D"
    bl_region_type = "UI"
    bl_category    = "Store Generator"

    def draw(self, context):
        pass


# ---------------------------------------------------------------------------
# Sub-panel: Gondola
# ---------------------------------------------------------------------------

class STORE_PT_gondola(Panel):
    bl_label       = "Gondola"
    bl_idname      = "STORE_PT_gondola"
    bl_space_type  = "VIEW_3D"
    bl_region_type = "UI"
    bl_category    = "Store Generator"
    bl_parent_id   = "STORE_PT_main"

    def draw(self, context):
        layout = self.layout
        props  = context.scene.gondola_props

        col = layout.column(align=True)
        col.prop(props, "elements")
        col.prop(props, "shelf_count")

        layout.separator()

        # Island toggle + depths
        col = layout.column(align=True)
        col.prop(props, "island")

        row = col.row(align=True)
        row.prop(props, "depth_A")

        # depth_B shown but greyed out when not island
        row = col.row(align=True)
        row.enabled = props.island
        row.prop(props, "depth_B")

        layout.separator()
        layout.operator("gondola.add_single", icon="ADD")


# ---------------------------------------------------------------------------
# Sub-panel: Store Layout
# ---------------------------------------------------------------------------

class STORE_PT_layout(Panel):
    bl_label       = "Store Layout"
    bl_idname      = "STORE_PT_layout"
    bl_space_type  = "VIEW_3D"
    bl_region_type = "UI"
    bl_category    = "Store Generator"
    bl_parent_id   = "STORE_PT_main"

    def draw(self, context):
        layout = self.layout
        props  = context.scene.gondola_props

        col = layout.column(align=True)
        col.prop(props, "aisle_count")
        col.prop(props, "gondolas_per_aisle")

        layout.separator()

        col = layout.column(align=True)
        col.prop(props, "aisle_spacing")
        col.prop(props, "gondola_spacing")

        layout.separator()

        layout.prop(props, "layout_origin")

        layout.separator()

        col = layout.column(align=True)
        col.operator("gondola.generate_layout", icon="PLAY")
        col.operator("gondola.clear_layout",    icon="TRASH")

        layout.separator()
        layout.operator("gondola.export_bom", icon="EXPORT")


# ---------------------------------------------------------------------------
# Registration
# ---------------------------------------------------------------------------

classes = [
    STORE_PT_main,
    STORE_PT_gondola,
    STORE_PT_layout,
]


def register():
    for cls in classes:
        bpy.utils.register_class(cls)


def unregister():
    for cls in reversed(classes):
        bpy.utils.unregister_class(cls)
