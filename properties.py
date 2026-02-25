import bpy
from bpy.props import (
    FloatProperty,
    IntProperty,
    BoolProperty,
    FloatVectorProperty,
    StringProperty,
)
from bpy.types import PropertyGroup


class GondolaProperties(PropertyGroup):
    # --- Single gondola ---
    gondola_width: FloatProperty(
        name="Width",
        description="Width of one gondola section",
        default=1.2,
        min=0.3,
        max=5.0,
        unit="LENGTH",
    )
    gondola_depth: FloatProperty(
        name="Depth",
        description="Depth of the gondola (per side)",
        default=0.5,
        min=0.1,
        max=2.0,
        unit="LENGTH",
    )
    gondola_height: FloatProperty(
        name="Height",
        description="Total height of the gondola",
        default=1.8,
        min=0.5,
        max=5.0,
        unit="LENGTH",
    )
    shelf_count: IntProperty(
        name="Shelves",
        description="Number of shelves",
        default=4,
        min=0,
        max=20,
    )
    base_height: FloatProperty(
        name="Base Height",
        description="Height of the lower closed base unit",
        default=0.2,
        min=0.05,
        max=1.0,
        unit="LENGTH",
    )
    double_sided: BoolProperty(
        name="Double Sided",
        description="Add shelves on both sides of the gondola",
        default=True,
    )
    sections: IntProperty(
        name="Sections",
        description="Number of sections in one gondola run",
        default=1,
        min=1,
        max=20,
    )

    # --- Articles ---
    base_article: StringProperty(
        name="Base",
        description="Article number for the base unit",
        default="",
    )
    cap_article: StringProperty(
        name="Top Cap",
        description="Article number for the top cap",
        default="",
    )
    upright_article: StringProperty(
        name="Upright",
        description="Article number for upright posts",
        default="",
    )
    shelf_article: StringProperty(
        name="Shelf",
        description="Article number for shelves",
        default="",
    )

    # --- Store layout ---
    aisle_count: IntProperty(
        name="Aisles",
        description="Number of gondola aisles (rows)",
        default=3,
        min=1,
        max=50,
    )
    gondolas_per_aisle: IntProperty(
        name="Per Aisle",
        description="Number of gondolas in one aisle",
        default=4,
        min=1,
        max=50,
    )
    aisle_spacing: FloatProperty(
        name="Aisle Spacing",
        description="Distance between aisle centre-lines (walkway)",
        default=2.5,
        min=0.5,
        max=20.0,
        unit="LENGTH",
    )
    gondola_spacing: FloatProperty(
        name="Gap",
        description="Gap between gondolas in one aisle",
        default=0.05,
        min=0.0,
        max=1.0,
        unit="LENGTH",
    )
    layout_origin: FloatVectorProperty(
        name="Origin",
        description="Start point of the store layout",
        default=(0.0, 0.0, 0.0),
        subtype="XYZ",
    )


def register():
    bpy.utils.register_class(GondolaProperties)


def unregister():
    bpy.utils.unregister_class(GondolaProperties)
