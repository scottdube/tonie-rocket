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

## Shelves (default bend, provisional)

- Component **Shelf** (sheet metal) has one part for all five shelves. The design
  rule is "Steel (mm)", edited to **1.5 mm thick** (16 ga). Bend radius is
  Thickness (1.5) and **K = 0.44**: Fusion's default, *not* measured.
- The floor is ShelfW × ShelfD (234 × 75). The sketch dimension `d48` drives the depth.
- Flanges are outer heights, bent up:
  - Back flange 25 (plug-welded to the plate).
  - Front lip 15.
  - End returns 15, with straight relief.
- Flat pattern bend allowance at these settings: BA = π/2·(1.5 + 0.44·1.5)
  = 3.39 mm. Each 90° bend takes 2.61 mm off the sum of the outer dimensions.
- `out/shelf_75.dxf` is the **258.8 × 109.8 mm** flat, ×4 (S1–S3, Top).
  Layers: OUTER_PROFILES, BEND, BEND_EXTENT.
- `out/deck_140.dxf` is the **258.8 × 174.8 mm** flat, ×1. It was exported with
  `d48` set to DeckD and then put back to ShelfD.
- `out/shelf-iso.png` is the folded part.
- **Redo the shelf DXFs after the Task 8 test bend.** Update the rule's K-factor
  (or bend radius) from the measured flange, then re-export both depths the same
  way.

## Not done

- Bend deduction (Task 8). The shelf flats use Fusion's default.
- **All Toniebox and Tonie sizes are estimates** (BoxH, TonieH, TonieBase). The
  DXFs are **provisional** until those are measured.
- Not cut yet.

## Assembly (2026-12-09)

- The shelves are placed on the plate, each with its floor bottom at its shelf Y: Deck 80, S1 315, S2 410, S3 505, Top 695.
- The back flange sits on the plate face and covers its row of plug holes.
- **Deck** is its own component, copied from Shelf, with depth = DeckD (140).
- Colors are for review only: plate slate, shelves gold, deck red.
- In Fusion, the shelf side of the plate is −Z, so use the **bottom** view to see it straight on.
- Screenshots: `out/assembly-front.png` and `out/assembly-iso.png`.
- Scott, 2026-12-09: bend radius doesn't need to be exact ("more art than machine").
  The default K = 0.44, R = T flats are good enough to cut, so Task 8's bend
  deduction is now a check, not a blocker.
