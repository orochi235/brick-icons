# LDraw parts as CAD solids: ldraw2solid against brick-icons

**Verdict: use ldraw2solid.** On the eight mating parts the two tools pass the same five. Where
their solids differ there, ldraw2solid's is the better one, and it needs no upkeep here. Ours wins
only on cones.

2026-12-23. ldraw2solid `ac8ec5c`, with manifold3d held at 3.5.5 (see below).

| part | ldraw2solid | ours |
|---|---|---|
| 32523 Technic Beam 3 | pass | pass, pocket corners faceted |
| 32316 Technic Beam 5 | pass | pass, pocket corners faceted |
| 2780 Technic Pin with Friction and Slots | **fail**, crashes | **fail**, will not close |
| 3705 Technic Axle 4 | pass | pass, same shape |
| 3713 Technic Bush with Two Flanges | **fail**, wrong shape | **fail**, will not close |
| 3647 Technic Gear 8 Tooth | **fail**, never finishes | **fail**, will not close |
| 3001 Brick 2 x 4 | pass | pass, same volume |
| 3020 Plate 2 x 4 | pass | pass, same volume |
| 4589 Cone 1 x 1 | **fail**, crashes | pass, true cone |
| 4740 Dish 2 x 2 Inverted | pass, faceted, 3% less volume | pass, five true cones |
| 5848 Brick 1x1x1 Round Quarter Dome | pass, faceted | pass, dome faceted, two true cylinders |
| 85543 Rubber Belt Round 15/1.6 | pass, faceted | pass, faceted |
| 2583 Bar 1 x 8 x 3 | pass, faceted | **fail**, wrong at 17 of 1,409 points |
| | **9 of 13** | **9 of 13** |

Every measurement is in [table.md](table.md) and `results.json`. Its third tool, `strict`, is ours
without the snapping and the faceted fallback described below: 6 of 13.

The STEP files are not in git: they come to about 11 MB, and `scripts/cad/bench.py` remakes them (see
the end). Git ignores any put in `ldraw2solid/` and `ours/` here.

## What a pass means

The STEP file is read back, and has to be one closed, BRepCheck-valid solid with no free edges, the
same bounding box as LDraw's mesh, and a surface within 0.16 mm of it. It also has to agree with
the mesh on whether each of about 1,500 random points is inside. 0.16 mm is how far a true circle
stands off LDraw's 16-sided one at the largest radius here. Seconds in the table are medians of
three runs on one fleet Mac; nothing that finished took more than 5 s, except ours on 2583 and 2780.

## Why the solids differ

- **Beams** (0.45 and 0.90 mm³): ldraw2solid keeps the small rounds in the pockets between holes.
  Ours fell back to flats there, up to 0.024 mm away. The pin holes are true cylinders in both.
  [pocket-32523.png](pocket-32523.png), [diff-beam-belt.png](diff-beam-belt.png)
- **4740** (7.5 mm³): ldraw2solid recovers cylinders only, so the dish stays 16-sided.
  [diff-curved.png](diff-curved.png)
- **5848** (1.0 mm³): two walls at the foot are cylinders in ours and flat in ldraw2solid. Neither
  tool makes the dome a sphere.

No bounding boxes disagree.

## Why parts failed

- **2780**: ldraw2solid stops with an `IndexError` in `_cancel_self_contact` (`mesh.py`): it stores a
  new vertex's index in the wrong table. With that fixed in a scratch copy, the mesh still does not
  close. Ours is left with 650 free edges, even fully faceted.
- **3713**: LDraw's own points disagree by 0.003 LDU, over the 0.001 LDU both tools allow.
  ldraw2solid writes a closed, valid solid, and says itself that it is wrong: 42 internal caps are
  left in, 67 probe points are wrong, and its surface is up to 1.3 mm off LDraw's.
- **3647**: ldraw2solid ran past the 60 s cap. Given longer, it was stopped after about 7 minutes
  with the job at 145 GB of memory. Ours does not close where the axle hole's edge is split.
- **4589**: the same `IndexError`. With it fixed, ldraw2solid's mesh closes but its STEP solid does not.
- **2583**: ours closes with the wrong inside. ldraw2solid passes every check here, though it exits
  with an error and says NOT VALID, because the volume is 0.0026 mm³ from the one it expected.

[one-tool-only.png](one-tool-only.png) shows 3713, 2583, and 4589.

## Before using ldraw2solid

- **Install with `manifold3d<4`.** Its `requirements.txt` accepts 4.0.0, which dropped a call it needs.
- **Believe its NOT VALID**, then check: it was right about 3713 and overcautious about 2583.
- It is GPL-3.0-or-later. Running it puts no terms on this repository; copying its code in would.

## How ours was closed

`occt.build_shape` returns open skins, never a solid, so `scripts/cad/ours.py` adds a closing step
outside the engine. It moves points by at most 0.001 LDU (0.0004 mm), the limit ldraw2solid uses.
Where a curved wall will not close, it uses LDraw's own flat facets. Nothing in `brick_icons/`
changed.

In 4589, a program that meshes the STEP file with OpenCASCADE may show a dent in the cone, up to
0.11 mm deep. The solid is exact: the face has the full cone's area. The mesher makes the dent, at
every setting tried.

## connectors.json

Kind, position, and outward axis in mm for the eight mating parts, in the STEP files' frame: Z up,
`(x, z, -y) * 0.4` of LDraw's. Both tools write that frame.

| part | connectors | checked against |
|---|---|---|
| 32523 | 3 pin holes | both solids |
| 32316 | 5 pin holes | both solids |
| 3705 | 1 axle | both solids |
| 3001, 3020 | 8 studs, 8 stud sockets each | both solids, studs only |
| 2780 | 2 pin ends, 1 bar hole | our open faces, pin ends only |
| 3713 | 1 axle hole | our open faces |
| 3647 | 1 axle hole | our open faces |

Every connector that was checked matches. Stud sockets and the bar hole have no check. The last
three parts have no passing solid, so they were checked against `build_shape`'s unclosed faces.

The connectors come from the [LDCad shadow library](https://github.com/RolandMelkert/LDCadShadowLibrary/)
(`9b1131f`) by Roland Melkert and contributors, under CC BY-SA 4.0. `connectors.json` is adapted
from it and carries the same license.

## Running it again

    python scripts/cad/bench.py --out out/cad-bench          # clones ldraw2solid; about 6 minutes
    python scripts/cad/compare.py out/cad-bench --out DIR
    python scripts/cad/diffsheet.py OUT.png PART=theirs.step,ours.step
    python scripts/cad/connectors.py --shadow LDCadShadowLibrary --solids solids.json --out DIR
