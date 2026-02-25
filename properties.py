import bpy
from bpy.props import (
    FloatProperty,
    IntProperty,
    BoolProperty,
    FloatVectorProperty,
)
from bpy.types import PropertyGroup


class GondolaProperties(PropertyGroup):

    # --- Gondola structure ---

    elements: IntProperty(
        name="Elements",
        description="Number of elements (bays) in one gondola run",
        default=1,
        min=1,
        max=20,
    )
    shelf_count: IntProperty(
        name="Hanging Shelves",
        description="Number of hanging shelf levels per element",
        default=4,
        min=0,
        max=20,
    )
    island: BoolProperty(
        name="Island",
        description="Island (double-sided) gondola. Off = wall (single-sided)",
        default=False,
    )
    depth_A: FloatProperty(
        name="Depth A",
        description="Shelf and bracket depth on side A (Y+)",
        default=0.4,
        min=0.1,
        max=2.0,
        unit="LENGTH",
    )
    depth_B: FloatProperty(
        name="Depth B",
        description="Shelf and bracket depth on side B (Y-), island type only",
        default=0.4,
        min=0.1,
        max=2.0,
        unit="LENGTH",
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
        name="Spacing",
        description="Distance between aisle centre-lines",
        default=2.5,
        min=0.5,
        max=20.0,
        unit="LENGTH",
    )
    gondola_spacing: FloatProperty(
        name="Gap",
        description="Gap between gondolas within one aisle",
        default=0.05,
        min=0.0,
        max=2.0,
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
