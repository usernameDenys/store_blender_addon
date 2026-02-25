# Gondola Structure — Reference Specification

This document is the ground truth for the mesh builder and BOM exporter.
All dimensions are in millimetres. Blender units = metres (1 BU = 1 m).

---

## Coordinate convention

| Axis | Direction |
|------|-----------|
| X    | Along the gondola run (element width) |
| Y    | Depth (front ↔ back, perpendicular to aisle) |
| Z    | Vertical (floor = Z 0) |

---

## Gondola type and sides

| Type | Sides | Description |
|------|-------|-------------|
| **Wall** (single-sided) | A only | Side A extends in Y+. Placed against a wall. |
| **Island** (double-sided) | A and B | Side A extends in Y+, side B extends in Y−. Stands free in the aisle. |

Each side has an independent depth parameter:

| Parameter | Default | Applies to |
|-----------|---------|------------|
| `depth_A` | 400 mm | Base support length, bracket length, shelf depth on side A |
| `depth_B` | 400 mm | Base support length, bracket length, shelf depth on side B (island only) |

**Total gondola depth (island):** `depth_A + 100 (leg) + depth_B`

If both sides are equal (e.g., `depth_A = depth_B = 400`) the same article is
used for both sides. If they differ, each side produces its own article.

---

## Element (Bay)

One gondola element is a bay between two adjacent legs.

| Property | Value |
|----------|-------|
| Element width (X) | **1330 mm** |
| Leg layout | Legs sit strictly at the outer edges of the 1330 mm span. N elements = N + 1 legs. Adjacent elements share the centre leg. |

---

## Parts and Article Numbers

Article format: `PART-LENGTHxWIDTH` — two key plan dimensions only, no thickness.

---

### 1. Leg — `LEG-100x2230`

Vertical upright. Shared between adjacent elements.

| Property | Value |
|----------|-------|
| Article | `LEG-100x2230` |
| Cross-section (X × Y) | 30 × 100 mm |
| Height (Z) | 2230 mm |
| X position | 0 mm for first leg, then every 1330 mm |
| Y position | centred at Y = 0 (leg spans Y −50 to Y +50) |
| Count | N elements → **N + 1** |

---

### 2. Leg Insert — `LEG-INSERT-100x10`

Reinforcing insert at the very bottom of each leg, identical cross-section to the leg.

| Property | Value |
|----------|-------|
| Article | `LEG-INSERT-100x10` |
| Cross-section (X × Y) | 30 × 100 mm |
| Height (Z) | 10 mm |
| Z position | 0 mm (floor level, inside/under the leg) |
| Count | 1 per leg → **N + 1** |

---

### 3. Base Support — `BASE-SUPPORT-80x{depth}`

Horizontal foot bracket. Rests on the floor, attaches to the leg.
Carries the base shelf. Length equals the depth of its side.

| Side | Article | Length (Y) |
|------|---------|-----------|
| A | `BASE-SUPPORT-80x{depth_A}` | depth_A |
| B (island only) | `BASE-SUPPORT-80x{depth_B}` | depth_B |

| Property | Value |
|----------|-------|
| Cross-section (Z × X) | 30 × 80 mm |
| Z position | 0 mm (floor level) |
| Side A Y range | Y +50 to Y +(50 + depth_A) |
| Side B Y range | Y −50 to Y −(50 + depth_B) |

**Count:**
| Type | Side A | Side B | Total |
|------|--------|--------|-------|
| Wall | N + 1 | — | **N + 1** |
| Island | N + 1 | N + 1 | **2 × (N + 1)** |

*(If depth_A = depth_B the same article is counted together.)*

---

### 4. Back Panel — `BACK-PANEL-1330x2230`

Single flat panel per element. Centred on the leg (Y = 0).
Shared by both sides on island gondolas.

| Property | Value |
|----------|-------|
| Article | `BACK-PANEL-1330x2230` |
| Width (X) | 1330 mm |
| Height (Z) | 2230 mm |
| Thickness (Y) | 10 mm |
| Y position | centred on leg (Y = 0) |
| Count | 1 per element → **N total** |

---

### 5. Shelf — `SHELF-1300x{depth}`

Used as both the base shelf (resting on supports) and hanging shelves (resting on
brackets). Identical physical part — one article per depth per side.

| Side | Article | Length (X) | Depth (Y) |
|------|---------|-----------|-----------|
| A | `SHELF-1300x{depth_A}` | 1300 mm | depth_A |
| B (island only) | `SHELF-1300x{depth_B}` | 1300 mm | depth_B |

| Property | Value |
|----------|-------|
| Thickness (Z) | 20 mm |
| Base shelf Z | 30 mm (top of base support) |
| Hanging shelf Z | evenly distributed above base shelf up to gondola top |

**Count per side:**
| Role | Count |
|------|-------|
| Base shelf | N (one per element) |
| Hanging shelves | S × N (S levels × N elements) |
| **Total per side** | **N × (S + 1)** |

---

### 6. Bracket — `BRACKET-{depth}x80`

Tapered bracket slotting into the leg. Length equals the depth of its side.
Profile is a trapezoid: 80 mm tall at the leg, tapering to 20 mm at the free end.

| Side | Article | Length (Y) |
|------|---------|-----------|
| A | `BRACKET-{depth_A}x80-20` | depth_A |
| B (island only) | `BRACKET-{depth_B}x80-20` | depth_B |

| Property | Value |
|----------|-------|
| Thickness (X) | 10 mm |
| X position | centred on leg |
| Side A Y start | 40 mm from leg front face (leg centre 50 mm − bracket thickness 10 mm) |
| Side B Y start | symmetric (−40 mm from leg back face) |
| Z spacing | usable height ÷ (S + 1), evenly spaced |

**Count per side:**
| Type | Per shelf level | Total (S levels, N elements) |
|------|----------------|------------------------------|
| Wall (A only) | N + 1 | **S × (N + 1)** |
| Island (A and B) | N + 1 per side | **S × (N + 1) × 2** |

*(If depth_A = depth_B the same article is counted together.)*

---

## BOM Summary Logic

Quantities for **N elements**, **S hanging shelf levels**:

| Article | Part | Wall quantity | Island quantity |
|---------|------|--------------|----------------|
| `LEG-100x2230` | Leg | N + 1 | N + 1 |
| `LEG-INSERT-100x10` | Leg Insert | N + 1 | N + 1 |
| `BASE-SUPPORT-80x{dA}` | Base Support A | N + 1 | N + 1 |
| `BASE-SUPPORT-80x{dB}` | Base Support B | — | N + 1 |
| `BACK-PANEL-1330x2230` | Back Panel | N | N |
| `SHELF-1300x{dA}` | Shelf side A | N × (S + 1) | N × (S + 1) |
| `SHELF-1300x{dB}` | Shelf side B | — | N × (S + 1) |
| `BRACKET-{dA}x80` | Bracket side A | S × (N + 1) | S × (N + 1) |
| `BRACKET-{dB}x80` | Bracket side B | — | S × (N + 1) |

`{dA}` = depth_A, `{dB}` = depth_B.
If `depth_A = depth_B`, the A and B rows for supports, shelves and brackets
collapse into one article with doubled quantity.

---

## Open Questions / To Clarify

1. **Bracket slot pitch** — fixed grid in the leg (e.g., every 32 mm or 50 mm),
   or freely positioned? Currently: evenly distributed.
2. **Price rail / label strip** — any front edge detail on shelves?
3. **Multiple element widths** — will there be elements with widths other than 1330 mm
   in the same run?
