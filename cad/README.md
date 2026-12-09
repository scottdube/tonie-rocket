# CAD

Fusion doc **`Tonie Rocket`**, project Shop, folder `Tonie Rocket`
(`urn:adsk.wipprod:dm.lineage:LMtRQJTGQXi7RAcg7U68_Q`). Version 2 saved 2026-12-09.

The plan named a `build_steel.py` script. It was not written: no Fusion script-exec
tool was available that session, so the model was built with the fusion-essentials
typed tools. The record is the doc's timeline and its 32 user parameters.

## Plate (done)

- Sketch **Outline** on XY: x across, y up, y = 0 at the plate bottom. It is
  symmetric about a construction centerline and has 7 driving dimensions:
  - BodyW, PlateH, TopY, FinTop, FinLow, and FinSpan/2 at the fin tip.
  - The fin arc radius is FinSpan·1.384.
  - The ogive nose arcs are tangent to the body sides.
- Extrude1 is −PlateT.
- Sketch **Holes**, cut through as Extrude2:
  - Porthole Ø80 at (0, 800).
  - 6 × Ø4 plug holes per shelf at x = ±20, ±60, ±100 and y = shelfY + BackFlange/2.
    Those y values are 92.5, 327.5, 422.5, 517.5 and 707.5.
  - Deck screw hole Ø5 at (0, 92.5).
  - 2 keyholes at x = 0: Ø10 heads at y = 585 and 665, and 5 mm slots running up 12 mm.
- Fillet1: CornerR (6 mm) on the fin tips, nose tip and bottom corners.
- **Holes are plain numbers, not parametric.** If BodyW or the shelf heights
  change, move them by hand.
- Bbox is **366 × 945 × 1.9 mm**. The fin arcs bulge about 5 mm past the
  355 mm tip span, at y ≈ 72.
- `out/plate.dxf` is in mm: 32 circles plus 3 polylines (the outline and 2 keyholes).
  `out/plate-front.png` is the screenshot. The top view shows it upside down.

## Keyholes: moved from the plan

They **cannot go behind the top-shelf back flange**: the screw head stands proud
of the plate and the flange is welded flat over that spot. They now sit on the
centerline in the hanging zone under the top shelf, 80 mm apart, so both go into
one stud.

## Not done

- **Shelves.** The flat pattern needs the bend deduction from the Task 8 test
  bend, so it comes after that.
- **All Toniebox and Tonie sizes are estimates** (BoxH, TonieH, TonieBase). The
  plate DXF is **provisional** until those are measured.
- Not cut yet.
