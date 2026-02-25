# Store Generator

A Blender add-on for procedurally generating retail store gondola shelving units and complete store layouts.

## Requirements

- Blender 4.0 or later

## Installation

1. Download the `store_generator.zip` archive
2. Open Blender → **Edit → Preferences → Add-ons → Install**
3. Select the archive and click **Install Add-on**
4. Enable the add-on in the list

The control panel is located in **3D Viewport → N-panel (N key) → Store Generator tab**

---

## Features

### Single Gondola

Builds a single gondola at the current 3D cursor position.

| Parameter | Description |
|---|---|
| Width | Width of one gondola section |
| Depth | Depth of the gondola (per side) |
| Height | Total height of the gondola |
| Shelves | Number of shelves between the base and the top cap |
| Base Height | Height of the closed lower base unit |
| Double Sided | Add shelves on both sides of the gondola |
| Sections | Number of sections in one gondola run |

Each gondola consists of the following parts:
- **Base** — closed lower base unit
- **Uprights** — vertical posts at the edges of each section
- **Shelves** — horizontal shelves evenly distributed along the height
- **Top Cap** — top cover panel

All parts are joined into a single mesh object and placed in the **Gondolas** collection.

---

### Articles

An article number (order/specification identifier) can be assigned to each part type:

| Field | Part |
|---|---|
| Base | Base unit |
| Top Cap | Top cap panel |
| Upright | Vertical post |
| Shelf | Shelf |

Article numbers are stored as custom properties on each generated object.

---

### Store Layout

Generates a grid of gondolas for a complete store floor plan.

| Parameter | Description |
|---|---|
| Aisles | Number of gondola aisles (rows) |
| Per Aisle | Number of gondolas in one aisle |
| Aisle Spacing | Distance between aisle centre-lines (walkway width) |
| Gap | Gap between gondolas within one aisle |
| Origin | Start point of the store layout |

All objects are placed in the **Store Layout** collection. Gondolas are created as linked duplicates of a single template object — this reduces file size and simplifies bulk editing.

The **Clear Layout** button removes all objects from the Store Layout collection.

---

### Export BOM

The **Export BOM** button opens a save dialog and exports a bill of materials in `.csv` format.

The file contains a summary table for all gondolas (from both the Gondolas and Store Layout collections):

```
Article,Type,Quantity
ART-001,Base,12
ART-002,Top Cap,12
ART-003,Upright,24
ART-004,Shelf,48
```

- Identical article numbers from different gondolas are **summed together**
- Parts without an article number are ignored
- The file can be opened in Excel, Google Sheets, or any text editor

---

## Project Structure

```
store_generator/
├── __init__.py       — add-on registration and bl_info
├── properties.py     — all parameters (dimensions, articles, layout)
├── mesh_builder.py   — geometry: part construction and join
├── operators.py      — operators: add, generate, clear, export
└── panels.py         — UI panel in the N-menu
```

---

## Developer Notes

### Blender 4.x Compatibility

- In Blender 4.x the panel `draw(self, context)` method does **not** expose `context.layout`. Use `self.layout` instead.
- Registration order in `__init__.py` is critical: `bpy.types.Scene.gondola_props` must be assigned **before** calling `panels.register()`, otherwise `draw()` raises an `AttributeError` on first panel render.

### Hardcoded Constants (mesh_builder.py)

Currently not exposed in the UI and not user-configurable:

| Constant | Value | Description |
|---|---|---|
| `UPRIGHT_W` | 0.04 m | Width and depth of vertical uprights |
| `SHELF_T` | 0.025 m | Shelf thickness |
| `CAP_T` | 0.03 m | Top cap thickness |

### Collections (operators.py)

Collection names are hardcoded as constants:
- `COLLECTION_GONDOLAS = "Gondolas"` — for individually added gondolas
- `COLLECTION_LAYOUT = "Store Layout"` — for the generated store layout

BOM export collects data from **both** collections simultaneously.

### Architectural Decisions and Limitations

- **Joined mesh**: all gondola parts (base, uprights, shelves, cap) are merged into **one object** via `bpy.ops.object.join()`. Individual part names are lost after joining. Article numbers and quantities are stored as custom properties on the final object (`obj["base_article"]`, `obj["base_count"]`, etc.).

- **Linked duplicates in Store Layout**: all gondolas in the layout are `linked duplicates` of a single template (`Gondola_Template`). This means all gondolas in the layout **always share the same shape** — resizing one individually is not possible without unlinking.

- **Global articles**: article numbers are defined at the scene level (`scene.gondola_props`), not per object. If different gondolas require different article numbers, the approach needs to be redesigned.

- **`gondola_spacing` dual-use**: this property is used both as the gap between sections within one gondola (in `build_gondola`) and as the gap between gondolas within an aisle (in `generate_layout`). This can be a source of confusion.

### Potential Future Improvements

- Expose `UPRIGHT_W`, `SHELF_T`, `CAP_T` as UI parameters
- Add material support
- Allow per-gondola article number assignment
- Split `gondola_spacing` into two separate parameters
- Add JSON or XLSX export formats
