bl_info = {
    "name": "Store Generator",
    "author": "Store Generator",
    "version": (1, 0, 0),
    "blender": (3, 6, 0),
    "location": "View3D > Sidebar > Store Generator",
    "description": "Procedural store gondola shelving generator",
    "category": "Add Mesh",
}

import bpy

from . import properties, operators, panels


def register():
    properties.register()
    operators.register()

    bpy.types.Scene.gondola_props = bpy.props.PointerProperty(
        type=properties.GondolaProperties
    )

    panels.register()


def unregister():
    panels.unregister()

    if hasattr(bpy.types.Scene, "gondola_props"):
        del bpy.types.Scene.gondola_props

    operators.unregister()
    properties.unregister()
