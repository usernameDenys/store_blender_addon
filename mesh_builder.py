"""
Pure geometry logic for the Gondola Generator.

All measurements are in Blender metres (1 BU = 1 m).
Coordinate convention: X = width, Y = depth, Z = height.
The gondola origin is at the bottom-centre-front of the base.
"""

import bpy
import bmesh
from mathutils import Vector


# ---------------------------------------------------------------------------
# Low-level helpers
# ---------------------------------------------------------------------------

def _add_box(name: str, location: tuple, dimensions: tuple) -> bpy.types.Object:
    """
    Create a cube, resize it to *dimensions* (x, y, z), place at *location*.
    Returns the new object (already active, selected).
    """
    bpy.ops.mesh.primitive_cube_add(location=location)
    obj = bpy.context.active_object
    obj.name = name
    obj.dimensions = dimensions
    bpy.ops.object.transform_apply(scale=True)
    return obj


def _ensure_collection(name: str) -> bpy.types.Collection:
    """Return an existing collection or create a new one linked to the scene."""
    col = bpy.data.collections.get(name)
    if col is None:
        col = bpy.data.collections.new(name)
        bpy.context.scene.collection.children.link(col)
    return col


def _move_to_collection(obj: bpy.types.Object, collection: bpy.types.Collection):
    """Move *obj* out of every current collection and into *collection*."""
    for c in obj.users_collection:
        c.objects.unlink(obj)
    collection.objects.link(obj)


# ---------------------------------------------------------------------------
# Gondola part builders
# ---------------------------------------------------------------------------

UPRIGHT_W = 0.04   # upright width / depth (thin box)
SHELF_T   = 0.025  # shelf thickness
CAP_T     = 0.03   # top-cap thickness


def _build_base(props, section_offset_x: float) -> bpy.types.Object:
    w = props.gondola_width
    d = props.gondola_depth * (2 if props.double_sided else 1)
    h = props.base_height
    loc = (
        section_offset_x + w / 2,
        0.0,
        h / 2,
    )
    return _add_box("Base", loc, (w, d, h))


def _build_top_cap(props, section_offset_x: float) -> bpy.types.Object:
    w = props.gondola_width
    d = props.gondola_depth * (2 if props.double_sided else 1)
    loc = (
        section_offset_x + w / 2,
        0.0,
        props.gondola_height - CAP_T / 2,
    )
    return _add_box("TopCap", loc, (w, d, CAP_T))


def _build_uprights(props, section_offset_x: float) -> list:
    """Two thin vertical posts at the left and right edge of a section."""
    h = props.gondola_height
    d = props.gondola_depth * (2 if props.double_sided else 1)
    objs = []
    for side, label in ((0.0, "UprightL"), (props.gondola_width, "UprightR")):
        loc = (
            section_offset_x + side,
            0.0,
            h / 2,
        )
        obj = _add_box(label, loc, (UPRIGHT_W, d, h))
        objs.append(obj)
    return objs


def _build_shelves(props, section_offset_x: float) -> list:
    """Evenly distributed shelves between base top and top-cap bottom."""
    if props.shelf_count <= 0:
        return []

    w = props.gondola_width
    d = props.gondola_depth * (2 if props.double_sided else 1)

    usable_bottom = props.base_height
    usable_top    = props.gondola_height - CAP_T
    usable_h      = usable_top - usable_bottom

    # Distribute n shelves evenly; spacing between consecutive shelves
    n = props.shelf_count
    step = usable_h / (n + 1)

    objs = []
    for i in range(n):
        z_centre = usable_bottom + step * (i + 1)
        loc = (
            section_offset_x + w / 2,
            0.0,
            z_centre,
        )
        obj = _add_box(f"Shelf_{i + 1}", loc, (w, d, SHELF_T))
        objs.append(obj)
    return objs


# ---------------------------------------------------------------------------
# Public API
# ---------------------------------------------------------------------------

def build_gondola(context, props, location=(0.0, 0.0, 0.0)) -> bpy.types.Object:
    """
    Build a complete gondola mesh (all sections joined into one object).

    Parameters
    ----------
    context : bpy.types.Context
    props   : GondolaProperties
    location: world-space (x, y, z) for the gondola origin

    Returns
    -------
    bpy.types.Object  – the joined gondola object
    """
    parts = []
    section_w = props.gondola_width

    for s in range(props.sections):
        offset = s * (section_w + props.gondola_spacing
                      if hasattr(props, "gondola_spacing") else s * section_w)
        # Use gondola_spacing if available (it belongs to layout props, so
        # fall back to 0 for single-gondola adds).
        gap = getattr(props, "gondola_spacing", 0.0)
        offset = s * (section_w + gap)

        parts.append(_build_base(props, offset))
        parts.append(_build_top_cap(props, offset))
        parts.extend(_build_uprights(props, offset))
        parts.extend(_build_shelves(props, offset))

    joined = _join_objects(context, parts, name="Gondola")

    # Store article numbers and part counts as custom properties
    n_sections = props.sections
    joined["base_article"]    = getattr(props, "base_article", "")
    joined["base_count"]      = n_sections
    joined["cap_article"]     = getattr(props, "cap_article", "")
    joined["cap_count"]       = n_sections
    joined["upright_article"] = getattr(props, "upright_article", "")
    joined["upright_count"]   = n_sections * 2
    joined["shelf_article"]   = getattr(props, "shelf_article", "")
    joined["shelf_count"]     = n_sections * props.shelf_count

    # Place at the requested world location
    joined.location = Vector(location)
    bpy.ops.object.transform_apply(location=False, scale=False)

    return joined


def _join_objects(context, objects: list, name: str = "Gondola") -> bpy.types.Object:
    """Select all *objects*, join them, rename the result to *name*."""
    # Deselect everything
    bpy.ops.object.select_all(action="DESELECT")

    for obj in objects:
        obj.select_set(True)

    # Make the first object active
    context.view_layer.objects.active = objects[0]
    bpy.ops.object.join()

    joined = context.active_object
    joined.name = name
    return joined
