"""
Geometry builders for the Store Generator add-on.

Spec reference: GONDOLE.md

Coordinate convention:
  X = along the gondola run (element width direction)
  Y = depth  (side A = Y+,  side B = Y-)
  Z = vertical  (floor = 0)

All dimension constants are in metres (1 Blender unit = 1 m).
Article numbers are generated automatically from the constants below.
"""

import bpy
import bmesh
from mathutils import Vector


# ---------------------------------------------------------------------------
# Dimension constants  (metres)
# ---------------------------------------------------------------------------

LEG_W         = 0.030   # leg cross-section: width  (X)
LEG_D         = 0.100   # leg cross-section: depth  (Y)
LEG_H         = 2.230   # leg height                (Z)

INSERT_H      = 0.010   # leg insert height         (Z)

SUPPORT_H     = 0.080   # base support height       (Z)  — stands on its 30 mm narrow edge
SUPPORT_X     = 0.030   # base support width        (X)  — same as leg width

BACK_T        = 0.010   # back panel thickness      (Y)

SHELF_T       = 0.020   # shelf thickness           (Z)

BRACKET_H_LEG = 0.080   # bracket height at leg end (Z)
BRACKET_H_TIP = 0.020   # bracket height at tip end (Z)
BRACKET_T     = 0.010   # bracket thickness         (X)

ELEMENT_W     = 1.330   # element (bay) width       (X)


# ---------------------------------------------------------------------------
# Article number helpers
# ---------------------------------------------------------------------------

def _mm(metres: float) -> int:
    """Convert metres to integer millimetres for article labels."""
    return round(metres * 1000)


def article_leg() -> str:
    return f"LEG-{_mm(LEG_D)}x{_mm(LEG_H)}"


def article_leg_insert() -> str:
    return f"LEG-INSERT-{_mm(LEG_D)}x{_mm(INSERT_H)}"


def article_support(depth: float) -> str:
    return f"BASE-SUPPORT-{_mm(SUPPORT_H)}x{_mm(depth)}"


def article_back_panel() -> str:
    return f"BACK-PANEL-{_mm(ELEMENT_W - LEG_W)}x{_mm(LEG_H)}"


def article_shelf(depth: float) -> str:
    return f"SHELF-{_mm(ELEMENT_W - LEG_W)}x{_mm(depth)}"


def article_bracket(depth: float) -> str:
    return f"BRACKET-{_mm(depth)}x{_mm(BRACKET_H_LEG)}"


# ---------------------------------------------------------------------------
# Low-level mesh primitives  (pure bmesh, no bpy.ops)
# ---------------------------------------------------------------------------

def _box(name: str,
         x0: float, x1: float,
         y0: float, y1: float,
         z0: float, z1: float) -> bpy.types.Object:
    """
    Create an axis-aligned box from min/max extents.
    Returns an object NOT yet linked to any collection.
    """
    mesh = bpy.data.meshes.new(name)
    bm = bmesh.new()

    co = [
        (x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0),
        (x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1),
    ]
    v = [bm.verts.new(c) for c in co]

    for idx in [
        (0, 3, 2, 1),   # bottom  -Z
        (4, 5, 6, 7),   # top     +Z
        (0, 1, 5, 4),   # front   -Y
        (3, 7, 6, 2),   # back    +Y
        (0, 4, 7, 3),   # left    -X
        (1, 2, 6, 5),   # right   +X
    ]:
        bm.faces.new([v[i] for i in idx])

    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(mesh)
    bm.free()
    return bpy.data.objects.new(name, mesh)


def _trapezoid_prism(name: str,
                     x0: float, x1: float,
                     y_start: float, y_end: float,
                     z_top: float,
                     z_bot_start: float, z_bot_end: float) -> bpy.types.Object:
    """
    Create a tapered prism (trapezoid cross-section in the Y-Z plane).

    The top face is flat at z_top.
    The bottom face is angled: z_bot_start at y_start, z_bot_end at y_end.
    Works for both Y+ (side A) and Y- (side B) directions.
    Returns an object NOT yet linked to any collection.
    """
    mesh = bpy.data.meshes.new(name)
    bm = bmesh.new()

    co = [
        (x0, y_start, z_bot_start),  # 0  start-face, bottom, -X
        (x1, y_start, z_bot_start),  # 1  start-face, bottom, +X
        (x1, y_start, z_top),        # 2  start-face, top,    +X
        (x0, y_start, z_top),        # 3  start-face, top,    -X
        (x0, y_end,   z_bot_end),    # 4  end-face,   bottom, -X
        (x1, y_end,   z_bot_end),    # 5  end-face,   bottom, +X
        (x1, y_end,   z_top),        # 6  end-face,   top,    +X
        (x0, y_end,   z_top),        # 7  end-face,   top,    -X
    ]
    v = [bm.verts.new(c) for c in co]

    for idx in [
        (3, 2, 1, 0),   # start face
        (4, 5, 6, 7),   # end face
        (0, 1, 5, 4),   # bottom  (angled)
        (3, 7, 6, 2),   # top     (flat)
        (0, 4, 7, 3),   # -X side
        (1, 2, 6, 5),   # +X side
    ]:
        bm.faces.new([v[i] for i in idx])

    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(mesh)
    bm.free()
    return bpy.data.objects.new(name, mesh)


# ---------------------------------------------------------------------------
# Part builders  (return single objects, not linked)
# ---------------------------------------------------------------------------

def _build_leg(leg_x: float) -> list:
    """
    Build one leg and its base insert.
    The leg is centred at X=leg_x, Y=0.
    Returns [leg_obj, insert_obj].
    """
    hx0 = leg_x - LEG_W / 2
    hx1 = leg_x + LEG_W / 2
    hy0 = -LEG_D / 2
    hy1 =  LEG_D / 2

    leg    = _box("Leg",       hx0, hx1, hy0, hy1, 0.0,      LEG_H)
    insert = _box("LegInsert", hx0, hx1, hy0, hy1, 0.0,      INSERT_H)
    return [leg, insert]


def _build_base_support(leg_x: float, depth: float, side_sign: float) -> bpy.types.Object:
    """
    Build one base support for a given side.
    side_sign: +1.0 = side A (Y+),  -1.0 = side B (Y-).
    The support is centred on the leg in X and extends outward from the leg face.
    """
    sx0 = leg_x - SUPPORT_X / 2
    sx1 = leg_x + SUPPORT_X / 2

    y_face = side_sign * LEG_D / 2          # leg outer face on this side
    y_far  = y_face + side_sign * depth     # outer end of the support

    y0 = min(y_face, y_far)
    y1 = max(y_face, y_far)

    return _box("BaseSupport", sx0, sx1, y0, y1, 0.0, SUPPORT_H)


def _build_back_panel(elem_x: float) -> bpy.types.Object:
    """
    Build the back panel for one element.
    The panel fits between the inner faces of the two bounding legs,
    so adjacent element panels never share a face at the shared leg.
    Width = ELEMENT_W - LEG_W.
    """
    x0 = elem_x + LEG_W / 2           # right inner face of left leg
    x1 = elem_x + ELEMENT_W - LEG_W / 2  # left inner face of right leg

    y0 = -BACK_T / 2
    y1 =  BACK_T / 2

    return _box("BackPanel", x0, x1, y0, y1, 0.0, LEG_H)


def _build_shelf(elem_x: float, depth: float, side_sign: float,
                 z_bottom: float) -> bpy.types.Object:
    """
    Build one shelf for one element on one side.
    The shelf fits between the inner faces of adjacent legs (length = ELEMENT_W - LEG_W).
    """
    x0 = elem_x + LEG_W / 2
    x1 = elem_x + ELEMENT_W - LEG_W / 2

    y_face = side_sign * LEG_D / 2
    y_far  = y_face + side_sign * depth

    y0 = min(y_face, y_far)
    y1 = max(y_face, y_far)

    return _box("Shelf", x0, x1, y0, y1, z_bottom, z_bottom + SHELF_T)


def _build_bracket(leg_x: float, depth: float, side_sign: float,
                   z_shelf_bottom: float) -> bpy.types.Object:
    """
    Build one tapered bracket for a given leg, side and shelf level.
    The bracket's top face is flush with the shelf's bottom face (z_shelf_bottom).
    The bracket is centred on the leg in X and extends outward from the leg face.
    """
    bx0 = leg_x - BRACKET_T / 2
    bx1 = leg_x + BRACKET_T / 2

    y_face = side_sign * LEG_D / 2
    y_tip  = y_face + side_sign * depth

    z_top      = z_shelf_bottom
    z_bot_face = z_shelf_bottom - BRACKET_H_LEG
    z_bot_tip  = z_shelf_bottom - BRACKET_H_TIP

    return _trapezoid_prism(
        "Bracket",
        bx0, bx1,
        y_face, y_tip,
        z_top, z_bot_face, z_bot_tip,
    )


# ---------------------------------------------------------------------------
# BOM data storage
# ---------------------------------------------------------------------------

def _store_bom(obj: bpy.types.Object,
               n: int, s: int,
               island: bool,
               depth_a: float, depth_b: float) -> None:
    """
    Store article numbers and part counts as custom properties on the gondola object.
    These are read by the BOM exporter.
    """
    obj["leg_article"]        = article_leg()
    obj["leg_count"]          = n + 1

    obj["insert_article"]     = article_leg_insert()
    obj["insert_count"]       = n + 1

    obj["support_A_article"]  = article_support(depth_a)
    obj["support_A_count"]    = n + 1

    obj["back_panel_article"] = article_back_panel()
    obj["back_panel_count"]   = n

    obj["shelf_A_article"]    = article_shelf(depth_a)
    obj["shelf_A_count"]      = n * (s + 1)   # base shelf + s hanging shelves

    obj["bracket_A_article"]  = article_bracket(depth_a)
    obj["bracket_A_count"]    = s * (n + 1)

    if island:
        obj["support_B_article"] = article_support(depth_b)
        obj["support_B_count"]   = n + 1

        obj["shelf_B_article"]   = article_shelf(depth_b)
        obj["shelf_B_count"]     = n * (s + 1)

        obj["bracket_B_article"] = article_bracket(depth_b)
        obj["bracket_B_count"]   = s * (n + 1)


# ---------------------------------------------------------------------------
# Merge helper  (pure data-level join, no bpy.ops)
# ---------------------------------------------------------------------------

def _merge_parts(parts: list, name: str) -> bpy.types.Object:
    """
    Merge a list of mesh objects into a single new object.
    Temporary part objects and their meshes are removed after merging.
    The returned object IS linked to the active scene collection.
    """
    merged_mesh = bpy.data.meshes.new(name)
    bm = bmesh.new()

    for part in parts:
        bm.from_mesh(part.data)

    bm.to_mesh(merged_mesh)
    bm.free()

    # Clean up temporary objects and orphaned mesh data-blocks
    for part in parts:
        mesh = part.data
        bpy.data.objects.remove(part, do_unlink=True)
        if mesh.users == 0:
            bpy.data.meshes.remove(mesh)

    obj = bpy.data.objects.new(name, merged_mesh)
    bpy.context.collection.objects.link(obj)
    return obj


# ---------------------------------------------------------------------------
# Collection helpers  (used by operators.py)
# ---------------------------------------------------------------------------

def _ensure_collection(name: str) -> bpy.types.Collection:
    """Return an existing collection or create a new one linked to the scene."""
    col = bpy.data.collections.get(name)
    if col is None:
        col = bpy.data.collections.new(name)
        bpy.context.scene.collection.children.link(col)
    return col


def _move_to_collection(obj: bpy.types.Object,
                        collection: bpy.types.Collection) -> None:
    """Move obj out of every current collection and into collection."""
    for c in list(obj.users_collection):
        c.objects.unlink(obj)
    collection.objects.link(obj)


# ---------------------------------------------------------------------------
# Public API
# ---------------------------------------------------------------------------

def build_gondola(context, props,
                  location: tuple = (0.0, 0.0, 0.0)) -> bpy.types.Object:
    """
    Build a complete gondola and return it as a single joined mesh object.

    Parameters
    ----------
    context : bpy.types.Context
    props   : GondolaProperties  (from properties.py)
    location: world-space (x, y, z) for the gondola origin

    Returns
    -------
    bpy.types.Object — the joined gondola, already in the active collection.
    """
    n       = props.elements
    s       = props.shelf_count
    island  = props.island
    depth_a = props.depth_A
    depth_b = props.depth_B if island else 0.0

    # Z positions for shelves
    base_shelf_bottom = SUPPORT_H                       # 0.030 m
    base_shelf_top    = SUPPORT_H + SHELF_T             # 0.050 m

    hanging_bottoms = []
    if s > 0:
        usable_h = LEG_H - base_shelf_top
        step = usable_h / (s + 1)
        hanging_bottoms = [base_shelf_top + step * (i + 1) for i in range(s)]

    parts = []

    # --- Per-leg parts (N + 1 legs) ---
    for leg_i in range(n + 1):
        leg_x = leg_i * ELEMENT_W

        parts.extend(_build_leg(leg_x))
        parts.append(_build_base_support(leg_x, depth_a, +1.0))
        if island:
            parts.append(_build_base_support(leg_x, depth_b, -1.0))

        for z_bot in hanging_bottoms:
            parts.append(_build_bracket(leg_x, depth_a, +1.0, z_bot))
            if island:
                parts.append(_build_bracket(leg_x, depth_b, -1.0, z_bot))

    # --- Per-element parts (N elements) ---
    for elem_i in range(n):
        elem_x = elem_i * ELEMENT_W

        parts.append(_build_back_panel(elem_x))

        # Base shelf
        parts.append(_build_shelf(elem_x, depth_a, +1.0, base_shelf_bottom))
        if island:
            parts.append(_build_shelf(elem_x, depth_b, -1.0, base_shelf_bottom))

        # Hanging shelves
        for z_bot in hanging_bottoms:
            parts.append(_build_shelf(elem_x, depth_a, +1.0, z_bot))
            if island:
                parts.append(_build_shelf(elem_x, depth_b, -1.0, z_bot))

    # Merge all parts into one mesh object
    gondola = _merge_parts(parts, name="Gondola")

    # Attach BOM data as custom properties
    _store_bom(gondola, n, s, island, depth_a, depth_b)

    # Place at the requested world location
    gondola.location = Vector(location)

    return gondola
