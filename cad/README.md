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
  - **Ø4.5 bolt holes** (M4, since v26, 2026-12-11; were ¼" plug-weld holes 4 per shelf at
    x ±30, ±90) at y = shelfY − 11, the middle of the flange that hangs below the floor:
    **3 per shelf at x 0, ±90** on y 304, 399, 494, 589, 684 (589 added 2026-12-12 for the fifth shelf, own cut Extrude5;
    the plate was already cut, so these 3 get **drilled**), and **2 on the deck row** at x ±90 (v27; ±30 dropped),
    y 69. Moved and shrunk in place (sketch_move: dx, then scale about each centre), the
    +30 circles deleted, so Extrude2 kept its profiles.
  - Deck screw hole Ø5 at (0, 69).
  - Flame mount: Ø4.5 at (±40, 25) for M4 screws into the flame tab, and an Ø12 wire hole
    at (0, 46) (moved from (0, 110) 2026-12-11, Fusion v21, into the bell's umbilical), the only pass-through: power arrives behind the plate and one lead runs
    through it to the deck and Toniebox (Scott, 2026-12-10; a separate Ø16 charge hole,
    Extrude4, was cut and removed the same day). They are cut by their own feature
    (Extrude3, from the same Holes sketch), not by Extrude2.
  - No keyholes: removed 2026-12-10 (Scott: "we don't need the keyholes with the rear
    bracket"). Their curves were deleted from the Holes sketch; Extrude2 rebuilt clean.
- Fillet1: CornerR (6 mm) on the fin tips, nose tip and bottom corners.
- **Holes are plain numbers, not parametric.** If BodyW or the shelf heights
  change, move them by hand.
- Bbox is **366 × 945 × 1.9 mm**. The fin arcs bulge about 5 mm past the
  355 mm tip span, at y ≈ 72.
- `out/plate.dxf` is in mm: **22 circles** plus 1 polyline (the outline), re-exported 2026-12-12.
  `out/plate-front.png` is the screenshot. The top view shows it upside down.

## Top bracket (done 2026-12-10, Fusion v14)

- Component **TopBracket** (sheet metal), **16 ga, 1.5 mm** (Scott, 2026-12-10: "16 is
  more than adequate"; v13 was 14 ga). Its rule is still **named "Steel 14ga (mm) (Convert)"**
  but set to 1.5 mm, bend radius = Thickness, K 0.44 default, not measured: the tool can only
  rename a rule by copying it, and the component keeps its first rule. Read the thickness,
  not the name.
- **Hat channel, 157 wide × 115 tall × 14 deep overall**, y 550..665, centered on x 0
  (clear of the S3 plug holes at y 494 and the top-shelf holes at y 684).
  - The base (x ±60) lies on the wall at z 12.5–14.
  - Two legs at x ±58.5..60 run to the plate back.
  - **Two weld flanges** (Scott, 2026-12-10) fold outward from the leg ends and lie flat on
    the plate back (z 0–1.5) out to x ±78.5. Each has **two ¼" (6.35) plug holes** at
    x ±70, y 575 and 640: weld through them to the plate.
- **Two keyholes on the centerline** for one stud: **Ø14 heads at y 580 and 640, each
  with a 7 mm slot running up 12 mm** (hang it, drop it onto the screws). Sized for a **1/4" lag**
  (Scott 2026-12-18; 6.35 shank, hex head 11.1 AF / ~12.8 across corners, ~4.4 tall in the 12.5 gap
  inside the hat); were Ø10 / 5 mm. Doc `Tonie Rocket Top Bracket` v2, sketch BracketKeyholes now
  dimensioned (d1–d12). The Assy still links v1 (not updated: the Assy has unsaved changes of unknown origin). The
  deck screw at (0, 69) stops it lifting off.
- Interference check over the whole design: none.
- `out/top-bracket-flat.dxf` (mm, bend lines on layer BEND): blank **177.6 × 115**, 4 bends,
  4 plug holes + 2 keyholes (re-exported 2026-12-18 from v2 + `fix_dxf_ocs.py`: keyholes x 81.79–95.79,
  y 23–45.5 and 83–105.5; blank, bends and plug holes unchanged). Rewritten to +Z extrusion 2026-12-11 by `fix_dxf_ocs.py` (TRAPS: flat
  DXFs had mirrored holes), so the holes read right in any importer (x 8.5 and 169.1).
  `out/top-bracket.png` is the iso view.
- **Bend lines (from the flat DXF, 2026-12-18), measured from the left edge of the 177.57 blank:** 18.70,
  30.09, 147.48, 158.88 (centre of each 3.39-wide bend zone; BEND_EXTENT lines at ±1.7). Spans: flange 18.70,
  leg 11.39, base 117.39, leg 11.40, flange 18.69. Inner pair (30.09, 147.48) one way, outer pair the other.
  **Bend order proposed (not yet tried):** inner bends first on the BB-4816M (base under the bar, legs up,
  forms a U with 30 mm walls), then the outer bends in a bench vise gripping each flange at its line and
  pushing the U body over, away from the side the base points. **Scott (12-18) proposes the reverse: both
  outer bends, flip the part, both inner bends.** That gets the bend directions right (outer pair one way,
  inner pair the other); without the flip it makes a C channel. What is not proven is clearance on the
  BB-4816M: after the flip both flanges point down, the near one 11.4 in front of the bar edge (over the
  bending beam) and the far one ~117 behind it (must hang off the back of the bed). Dry-fit a bent scrap
  on the brake before committing the real blank.
  BB-4816M manual (Jan 2021, read 12-18): lists the bars only by name (notched long, narrow, wide long,
  slotted set), **no widths**; Scott recalls ~4 in and ~2 in. Either fits on the 117.4 base (a 4 in bar
  leaves ~15) and meets the 2 in under-the-bar minimum. Its fig. 13-2 shows a down-turned lip hanging at
  the front edge, so the near flange has room with the leaf down; rising, the leaf meets the flange tip at
  ~59° below level and turns the Z with it (the outer bend sees ~3/4 of the inner bend's moment).
  Unmeasured: the magnet bed's depth behind the bending edge; the far Z needs it under ~117.
  The outer bends are ruled out on the magnetic brake: they clamp only 18.7 (it wants 2 in under the bar)
  and the U body collides with the bar. The SWAG's 2 in V-die is far too wide for an 11.4 leg.
- Material is not assigned (mass reads as aluminum); colour not set.

## Keyholes: moved from the plan, then removed

**Removed 2026-12-10**: the top standoff bracket holds the top instead. Kept below for the
reasoning about where a fastener can go behind the top shelf.

They **cannot go behind the top-shelf back flange**: the screw head stands proud
of the plate and the flange is welded flat over that spot. They now sit on the
centerline in the hanging zone under the top shelf, 80 mm apart, so both go into
one stud.

## Shelves (one bend, default K, provisional)

- Component **Shelf** (sheet metal) has one part for all five shelves. The design
  rule is "Steel (mm)", edited to **1.5 mm thick** (16 ga). Bend radius is
  Thickness (1.5) and **K = 0.44**: Fusion's default, *not* measured.
- **Half-moon floor since 2026-12-12** (Scott: "sleek, this is a rocket"; option A of two): one arc from back
  corner to back corner, ShelfW wide (234), **ShelfD = 100 deep at the centre**, 0 at the sides. Sketch
  ShelfFloor = the back line + the arc; arc radius `d231` = (ShelfW²/4 + ShelfD²)/(2·ShelfD) = 118.445,
  centre 18.445 behind the plate. Was a 234 × 75 rectangle (`d48`, deleted with the side and front lines).
- **One bend** (Scott, 2026-12-09: the first version had too many bends). The only
  flange is the back flange, 25 outer, and it **hangs below the floor** against the
  plate, so the shelf top is a clean flat with no lip. Scott said the first version
  (flange up, lip, end returns) was "upside down to my way of thinking".
  The deleted features were EdgeFlange3 (front lip) and EdgeFlange4 (end returns).
- In the assembly each occurrence is rotated 180° about world Z, so the flange
  points −Y. The floor top stays at shelfY + 1.5.
- Flat pattern bend allowance at these settings: BA = π/2·(1.5 + 0.44·1.5)
  = 3.39 mm. Each 90° bend takes 2.61 mm off the sum of the outer dimensions.
- `out/shelf-flat-20ga-halfmoon.dxf` is the shelf flat, **234 × 123.42 mm, ×5** (S1, S2, S3, S4, Top), Fusion's own
  flat-pattern export (2026-12-12), circles flipped to +Z by `fix_dxf_ocs.py`: back flange 24.21 to the
  bend line, arc apex 99.21 past it, 3 × Ø4.5 at x 27/117/207, 13.09 from the back edge, all inside.
  Layers: OUTER_PROFILES, INTERIOR_PROFILES, BEND, BEND_EXTENT. Preview `out/shelf-flat-halfmoon.png`
  (5 Tonies drawn on the arc). `shelf_75.dxf` and `shelf-flat-20ga.dxf` (rectangles) deleted 2026-12-12.
- `out/deck-gantry-flat.dxf` is the deck flat, **385.0 × 161.7 mm at 14 ga** (re-exported 2026-12-11; it was 384.8 × 162.4 at 16 ga), ×1: floor + back flange + two tapered gantry sides with an X-braced lattice (11 holes per side, Fusion v16; `gantry/lattice.py` generates them), 3 bends; it replaced `deck_140.dxf` (234 × 162.4, no sides). Bend allowance is still the Fusion default, untested.
- **The Shelf component's flat pattern is broken** (DERIVED_SOURCE_MISSING: it was
  made on Shelf:1, which was later deleted). Re-creating it failed the same way.
  The shelf flat was exported from **Deck** with DeckD = ShelfD, then DeckD set
  back to 140. Do the same next time, or rebuild the flat pattern on Shelf.
- **2026-12-11: shelves are 20 ga.** Scott moved Shelf to the library rule **"Steel (in) 20 Gauge"**,
  which Fusion ships at **0.0312 in (0.79 mm)**; set to **0.0359 in (0.912 mm)**, mild-steel 20 ga
  (caliper the real sheet). Rule "Steel (mm)" (0.91 mm) is now unused. `out/shelf-flat-20ga.dxf` = **234 × 98.42 mm**, bend line 74.21 from the front
  edge, written with ezdxf from the same rule numbers (R = t, K 0.44), because the Shelf flat
  pattern is still broken and the Deck trick no longer works (the deck now has gantry sides).
  Cross-check: Fusion's folded volume 20975 mm³ / 0.91 / 234 = 98.50 = 98.42 + the 0.09 the
  mid-surface adds in the bend. `shelf_75.dxf` (16 ga, 97.4) is superseded.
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

- The shelves are placed on the plate, each with its floor bottom at its shelf Y: Deck 80, S1 315, S2 410, S3 505,
  **S4 600** (Shelf:6, added 2026-12-12, captured as Position6), Top 695. 95 mm pitch from S1 to Top.
- The back flange hangs from shelfY + 1.5 down to shelfY − 23.5 and covers its row of bolt holes.
- Positions are captured (Position3). Trap: a free move reverts on any recompute (a sketch
  edit did it) until captured, and capture snaps back any occurrence still ground-to-parent.
  Unground first, move, capture straight away.
- **Deck** is its own component, copied from Shelf, with depth = DeckD (140).
- Colors are for review only: plate slate, shelves gold, deck red.
- In Fusion, the shelf side of the plate is −Z, so use the **bottom** view to see it straight on.
- Screenshots: `out/assembly-front.png` and `out/assembly-iso.png`.
- Scott, 2026-12-09: bend radius doesn't need to be exact ("more art than machine").
  The default K = 0.44, R = T flats are good enough to cut, so Task 8's bend
  deduction is now a check, not a blocker.

## Flame (v2, 2026-12-10)

**Own doc since 2026-12-12: Fusion `Tonie Rocket Flame`** (urn:adsk.wipprod:dm.lineage:frA5J-9cTjSe2635oywjIQ),
linked into the main doc v43 as `Tonie Rocket Flame:1` at y −30 (the old Position5 move), so edit the
Flame doc, save, then update the reference in the main doc (same rule as the Launch Button). Made with
doc_copy of Flame:1: 22 steps healthy, Body3 81,695 and Body4 264,390 mm³ (identical to the local copy).
The root sketches WireGroove and Bosses did not come across as sketches: they are folded into **Base
Feature1** (step 0), so the groove and bosses are geometry now, not editable by sketch. The copy's root
light bulb came across OFF (exports empty, flame hidden in the main doc) until Scott clicked it on in the browser;
saved as Flame **v2**, main doc **v39** links v2. Print files: `cad/out/flame-shell.3mf` (Body3, clear PETG, 200.4 × 220 × 26)
and `cad/out/flame-backer.3mf` (Body4, white PETG HF, 200.4 × 298 × 14), exported 2026-12-12 in flame coordinates.

**Wiring guide redrawn 2026-12-13 for backer v10 + the milled bus board:** `cad/flame/strip-layout.pdf`
is now 2 pages: p1 the whole flame at 1:1 (US Letter portrait, strips as cut, shifted for the +8 mm
stretch), p2 the board end at 2:1 (landscape) with all 31 wires numbered and listed. Routes: L1/L2/R1/R2
tops straight up onto the board (G bare to the GND rail, + to 5V, D to its pad); L3/R3 get 3 wires down
the x ±47.5 channels and send one data wire back up; L1→L2 and R1→R2 bottom U-turns are data only;
C's 3 wires go up past the cord hole; C→T 3 wires round the Ø9 boss. `led_map.csv` regenerated with the
−8 mm shift (it was pre-stretch). Text below this paragraph describes the earlier stripboard guide.

**L1 and L2 one LED shorter (Scott, 2026-12-15):** L1 18 → 17 and L2 17 → 16, cut off the
bottom, so the tops stay on the bus board and the L1→L2 U-turn data wire starts and ends one pitch
(6.9 mm) higher. `TRIM` in `strip_layout.py`; the guide, `led_map.csv` and `tools/led-test/src/led_map.h`
are regenerated: **109 LEDs (757 mm)**, chain indices of everything after L2 move down 2 (C now 84–105).
R1/R2 unchanged. Reason not recorded.

**LED strip layout (2026-12-12):** `cad/flame/strip-layout.pdf` (1:1 US Letter, seen from the front; print at
100 % and check the 50 mm bar) is the template for sticking the WS2812B 144/m strip to the white backer's
front face inside the shell. 111 LEDs (771 mm; 109 / 757 mm since 2026-12-15, see below) in 8 vertical runs, chain L1 L2 L3 R1 R2 R3 C T, data in
from the wire hole; `cad/flame/led_map.csv` gives each LED's position for the firmware. Made by
`cad/flame/strip_layout.py`, which fits a 12 mm strip (Scott measured the reel 2026-12-12) + 1 mm clearance into the cavity measured from
`flame-shell.3mf` and checks no jumper crosses a strip. **Rejected:** strips run out along the tongues and
fins: below their roots they are under 12 mm wide, so the tips are lit from behind. At 10 mm the runs were
1.5–2.5 mm longer but held the same whole LEDs, so 12 mm still gives 111.

**Pockets and wire channels in the backer (Flame v3, main doc v40, 2026-12-12; Scott: strip 2.2 mm thick,
no silicone):** on construction plane `BackerFace` (z 8, the face toward the shell): sketch `StripPockets` →
Extrude12, 8 pockets 12.6 wide, strip length + 0.5 at each end, **1.0 deep** (LEDs stand 1.2 proud so light
still spreads across the white face); `WireChannels` → Extrude13, slots **3.6 wide × 2.5 deep** (3.5 mm left
under them; 6 wires of ≤1.1 mm fit two high); `DataArrows` → Extrude14, a 6 × 7 triangle 0.4 below each
pocket floor pointing the data way. Each strip's out-wire leaves at its end and runs up the 6.4 mm gap
between the middle and outer columns (channel at x ±47.5), across the top at y −6.5, and crosses the
centre through the drop hole at y −15, never over the cord groove on the back (x ±4, y −15..68, only 2 mm
of plate there). **Rejected:** the first jumper routes, checked only as thin lines, failed as 3.6 mm
channels: the L3→R1 return crossed L3's top pads beside the boss at (62, −40) (no room outside the boss:
the wall is at x 71) and the top crossing ran over the cord groove. Moving L3/R3 down one LED to make room
was also rejected once the gap-channel route was found, because it cost 2 LEDs. `cad/out/flame-backer.3mf`
re-exported (bbox unchanged; floors measured at z 9.0, 9.4 and 10.5).

**Solder bays (Flame v4, main doc v41, 2026-12-12):** Scott, looking at v3: a 3.6 mm channel meeting the
strip end leaves no room to get three wires onto pads that span the strip's width. Sketch `SolderBays` →
Extrude15: at each of the 15 strip ends a bay **10.6 wide × 2.5 deep** (channel depth), reaching 2 mm under
the strip end and out to meet its channel, so the wires fan out to all three pads. 1 mm of pocket floor is
left each side so the strip edges still rest on it. All 15 checked clear of the wall (≥0.8), the bosses
(≥4.8 from centre) and the cord groove. **Lesson:** size the channel mouth to the pads it serves, not to the
wire bundle.

**Wire sizes (Scott, 2026-12-12), drawn on `strip-layout.pdf`:** the feed from the bell is 3 wires
(5V, GND, data), **22 AWG** (or a 3-core cable ≤ 4 mm) down the cord slot on the back (8 wide, 5.5 deep in the tab under the cover since Flame v6); it steps down
to **26 AWG** at three splices staggered ~8 mm in the slot just above the drop hole, heat-shrunk, because the
front channel from the drop hole to L1 is one of the stretches where 6 wires share a channel. Jumpers 26 AWG,
≤ 1.2 mm over insulation (3 across 3.6, 2 high in 2.5; typical PVC hookup fits, silicone is tight; check with
calipers). 26 AWG is electrically enough everywhere (~0.06 V drop on a 40 cm feed at the 0.6 A cap; fine up
to the ~2 A the 9 V fuse lets through); the 22 AWG feed is for toughness where the cord is handled.

**Found wiring the printed backer (Scott, 2026-12-13): the wire channels are too tight at the turns.** A
wire leaving a strip pad does not turn at once; it runs straight for a few mm before it will bend, so it
will not drop into a channel that turns right at the bay. The v4–v6 bays and channels were sized to the
wire's cross-section (≤ 1.2 mm per wire) and never to its bend. Fix for any reprint (not done): radius
every channel-to-bay and channel-to-channel corner (≥ 4–5 mm on the centreline) and give each bay a
straight run-out before its channel turns. On the printed backer the channels only have to keep wires
out of the light: the shell's cavity leaves ~16 mm over the backer face, so a wire may stand proud in
the gap between strips, but not over a strip, where it would shadow through the shell.

**Backer reprint plan (Scott, 2026-12-13, after wiring run C; not modeled yet):**
- ~~Shorten L1, L2, R1, R2 at the bottom~~ **superseded the same day (Scott): leave every strip as
  cut and lengthen the flame instead.** With the bus board below, the bottom U-turns L1→L2 and
  R1→R2 carry data only (one wire each), because every run ending at the top is powered from it.
- **Stretch: +8 mm.** Cut the outline at y −72, where it runs nearly straight (cavity x 77.5 → 78.5
  from −72 to −80, measured), and move everything below down 8 mm; everything inside the cavity
  (all strips, the wire hole, the cord slot's end) moves down 8 mm too. The shoulder bosses
  (±62, −40) are above the cut and stay, which also gives L3/R3's top wires 14 mm to the boss
  instead of 6. Flame 220 → 228 mm long. Shell and backer both change (the shell is not printed).
  **Modeled 2026-12-13, saved as Fusion `Tonie Rocket Flame` v8 (Assy reference not updated yet):** plane `StretchCut`
  (XZ −72) → Split1/Split2 → Move1 (lower halves −8) → `StretchBand` sketch of the y −72 faces →
  Extrude20/21 join 8 mm back (cover, base single bodies again). Then `CordDropFill` (old Ø8 hole
  at (0, −15) filled z 8 → 10), `CordDropGroove` (back groove slot extended to y −23, 4 deep) and
  `CordDropHole` (Ø8 through at (0, −23)), all placed before `BackerFace`. Front-face sketches
  (StripPockets, WireChannels, DataArrows, SolderBays, BusPocket) moved −8 by sketch move; CoverLedge
  and CordCover bottoms moved −8 (ledge ends −29). 52 features, all healthy. Checks: bbox y −228.42 →
  78 (was −220.42); cover 81,695 → 84,958 mm³ (section 409 × 8 predicts 84,968); base 248,640 →
  255,971 (954 × 8 plus the hole/groove/ledge changes predicts ≈ 255,972); CordCover 1,571.76 →
  1,713.36 (11.8 × 8 × 1.5 exact). Old channels/bays/bus pocket still in; they go with the board.
- **Front-face rework, saved as Flame v9 2026-12-13 (3MF not re-exported yet: Scott reviews the backer first):** strip pockets
  d3 1.0 → **1.4** (Extrude12); data arrows d7 1.4 → **1.8** so they still show below the deeper
  floors (at 1.4 they went flush and Extrude14 warned). **Under the board:** sketch `BoardSeatFill`
  (x ±45.7, y −3..−17.1) joined back into the base, Extrude25 z 8 → 10.5 outside x ±4 and Extrude26
  z 8 → 10 over x ±4, so the back cord groove (floor z 10) stays open. That fills the top channel,
  the L1/L2/R1/R2 top bays and the bus pocket under the board, and stops short of the x ±47.5
  verticals, which still reach under the board ends. Filled instead of deleting the old features
  because each is one multi-profile extrude and the rest of it still carries wires. **Kept** (they
  still carry wires): the x ±47.5 verticals down past L3/R3, the bottom U-turns, the channels and
  the bus-pocket remnant round the drop hole below y −17.1. **Tip:** `TipFill` (Extrude27) fills
  the old dogleg outside the new field (x 6.3–10.85 above y −182.28 and below −193.5); `TipField`
  (Extrude28) cuts x ±10.8, y −182.28..−193.5, 2.5 deep, leaving a **Ø9 boss** round the M3 hole
  at (0, −188) (counterbore Ø6.5 stops at z 10.5, the field floor, so the boss is a 1.25 mm ring).
  **Boss cut to Ø6 (Flame v10, 2026-12-13, Scott: the Ø9 crowded the C→T connectors):**
  Extrude32 adds a 1 mm floor (Ø3.4–Ø6.5, z 10.5→11.5) in the counterbore so it no longer breaks
  into the field, then Extrude33 cuts the boss from Ø9 to Ø6 (z 8→10.5). The screw seat is now at
  z 11.5, 1 mm further from the shell, so the tip screw needs 1 mm more reach. Volume −64.3 mm³,
  exactly the hand sum (+24.1 floor, −88.4 ring). Picture `kicad/flame-bus/plots/tip-boss-d6.png`.
  C's bottom and T's top open straight into the field; section at y −188 shows the field inside
  the shell cavity. 59 features, 0 errors, 0 warnings; base 252,219.7 → 253,021.4 mm³, bbox
  unchanged. Picture: `kicad/flame-bus/plots/backer-v9-front.png`. **Outboard fields not done.**
- **Tip:** drop the dogleg channel into T. The screw at (0, −180) gets a plain round boss with
  its hole, and the C → T wires run round either side of it.
- **Top:** the bus board takes the whole top (it replaces the top channel, the bus pocket and the
  "cut the top 3–4 mm off the channel walls" idea). (Correction: the run tops are ~8 mm below the
  cavity's top wall, y −10.4 vs −2, not against it.)
- **Outboard fields (Scott's marker lines on the backer, 2026-12-13):** lower the land outboard of
  L3 / R3 to channel depth, from the shell boss at (±62, −40) down past the strip to the bottom bay of
  L1/L2 (R1/R2), following the cavity wall: an open field for the L2→L3 and L3→R1 (R3→C) wires. It
  lies inside the shell cavity (L3 outer edge x 63; cavity wall at the backer face x 71–78 from y −40
  to −100, measured from `flame-shell.3mf`), so the shell's seat is untouched; keep a ring round the
  boss hole.
- **Bus board** (`kicad/gen_bus_mill.py` → `kicad/flame-bus/`, DRC 0, laid out 2026-12-13, not
  milled): single-sided on Scott's **0.8 mm** stock, 100 × 14.1 mm, top edge 1 mm under the cavity's
  flat top (y −3; the cavity top is flat at −2 out to x ±48), bottom edge 1.34 mm above the run tops
  (now y −18.44). Rows from the strips up: GND rail (each strip's G half-pad bridges to it with bare
  tinned wire), 5V rail (+ wires hop over GND), data pads, then two top lanes carrying the long
  returns L3→R1 and R3→C in copper. No 0R links. Picture: `kicad/flame-bus/plots/bus-in-place.png`.
  **2026-12-14: two Ø0.81 check holes, never drilled** (Scott: "they're a software ck"): pcbmill takes
  its mirror and frame proofs from the drill program, and a board with no holes gets none, so regen
  stopped. First drawn as NPTH in open copper; since the evening they are 2.0 pads on the rails (H1 GND
  x −30, H2 5V x 3.85), because a hole inside a clearing area makes `pcbmill clear` refuse the area.
  **Floating copper cleared, 2026-12-14 evening:** the isolation pass left 8 fields of loose copper
  (346 mm²) inside the outline; pcbmill's sliver check saw only 4 (its issue 008). Now (a) the row C
  links are full-height bars and the outboard data pads run out to the rails' ends; (b) T1 runs low
  on the left (v 11.3), jogs at x 1.2 and runs 0.5 above T2 on the right, and both lanes drop at
  x ±46.45 on the outboard side of L3RET/R3RET; (c) pads are square (roundrect corners left specks);
  (d) 10 B.Cu rule areas (`CLEAR` in the generator, 0.25 off copper, the top ones run 1.6 mm past the
  edge into waste so the 1/8 end mill fits) are raster-cleared by `pcbmill clear` with T610.
  `kicad/check_bus_islands.py` = 0 islands, end mill ≥ 0.23 from copper. Rejected: a wider
  isolation pass (needs iso ≥ 0.084 in, and the 0.6 lanes would not survive it). Track geometry
  now lives in one place, `traces()` in the generator, which both drawings import. STEP
  re-exported and imported into the Fusion `Tonie Rocket Flame Bus Board` doc, **v2** (same
  origin and outline as v1; the 2 check-hole pads show 0.04 of top copper the real board lacks).
  **Assy v55 links it** (Scott saved v54 first; v55 also carries the Charger Boss reference on v4).
  Picture: `kicad/flame-bus/plots/fusion-bus-copper.png` (copper side).
  Mill job `~/PCBMill/flamebus`; steps in `docs/todo.md`, Boards.
  ~~It sits on the backer face with no pocket; deepen the strip pockets 1.0 → 1.4 so the strip
  pads (2.2 thick strip) are level with the board's copper (0.8).~~ **WRONG (Scott, 2026-12-13):**
  2.2 is the height at the LEDs; the pads are on the flex (flex + tape, a few tenths), so in a 1.4
  pocket they sit ~1 mm below the face while a board on the face has copper 0.8 above it. **The
  board needs a pocket:** depth = 1.4 + 0.8 − t (t = strip thickness at a pad, flex + tape;
  waiting on Scott's caliper reading), ~100.4 × 14.5, open through over the cord groove at x ±4
  (groove floor z 10 would leave a 0.2 skin). Flame v9 does not have it.
  **Flame v10 (saved 2026-12-13), t = 0.3 measured by Scott:** sketch `BusBoardPocket`
  on BackerFace = the board outline + 0.3 (±50.3 from y −17.4 to −7.4, tapering to ±47.8 at −2.8;
  0.8 web to the cavity top, 1.04 to the strip tops); Extrude29 cuts the outer parts **1.9** deep
  (z 8 → 9.9: copper top z 9.1 = strip pad top 8 + 1.4 − 0.3), Extrude30 cuts x ±4 2.5 deep, open
  into the cord groove. Scott: hot glue goes under the board, so **`BusGlueWells`** / Extrude31: four
  10 × 7 wells 1.0 below the pocket floor at x ±12–22 and ±33–43, y −13.5..−6.5 (3.1 left under
  them); the glue sits in the wells and the board presses down onto the floor, so its height does
  not depend on the glue. Volumes 253,021.4 → 250,339.3 (pocket) → 250,059.3 (wells: 280 exact).
  64 features, 0 errors. Section at y −10 checked. Picture `kicad/flame-bus/plots/backer-v10-front.png`. Held by a drop of glue (no
  holes). Strip pad x across the strip, from the + edge: **+ 3.3 / D 6.3 / G 9.3 mm, measured by
  Scott 2026-12-13** (matches the photo estimate, so the board needs no change).
  **Gaps between rows 0.8 → 1.2 (Scott, 2026-12-13: more bare board between GND and 5V, to stay
  clear of a solder short).** Both gaps (A–B and B–C) widened, so the board is 100 × **14.9**, top
  edge y −2.2, chamfer starting at y −6.6; rows A v 0.6–3.1, B 4.3–6.8, C 8.0–10.5, T2 lane 11.3,
  top pads 12.1–14.3. It grew upward only: the bottom edge stays 1.34 over the run tops so the
  G bridges stay short. Pocket points moved up 0.8 (±47.8 at **y −2.0**, ±50.3 to −6.6): the pocket's
  top edge is now flush with the cavity's flat top (was a 0.8 web), so the shell wall still lands
  on solid backer but with no margin. Volume −153.6 (hand sum −156.8; the 3.2 is the centre strip
  over the cord groove). Wiring guide and `flame-bus.kicad_pcb` regenerated (DRC 0 violations, 0 unconnected);
  board corners 0.76 from the cavity line at y −2.2 (was 1.8 at −3).
  **Saved as Flame v10 and `cad/out/flame-backer.3mf` re-exported 2026-12-13** (body Flame Base):
  mesh volume 249,843 mm³ vs the model's 249,841.5 (0.001 %), 200.4 × 306 × 14 mm. The shell
  3MF is still the pre-stretch export; the Assy reference to the Flame doc is on v11 since Assy v50 (2026-12-13).
  **Outboard fields opened, Flame v11 (2026-12-13, Scott before the print: the tight bends between
  the bus board and the L3/R3 bays were hard for no reason):** sketch `OutboardFields` on BackerFace →
  Extrude34, 2.5 deep (floor z 10.5, same as the channels). Each side a quad (±48.5,−17.4) →
  (±50.3,−17.4) → (±63.3,−53.5) → (±48.5,−53.5): from the bus pocket's lower outer corner along Scott's
  diagonal to the bay's outer top corner, merging the x ±47.5 channel and the bay into one open field.
  An r5 circle round each shoulder boss (±62,−40) is left out of the cut, because Scott's straight line
  passed 3.9 from the boss centre, inside the shell boss's r4 bearing; the r5 notch keeps the bearing
  and the Ø6.5 counterbore's wall. Volume −1311.4 = hand sum exactly (2 × 291.16 × 2.5 minus the
  0.8 × 36.1 strip already in the channel). Healthy, 71 features, 0 errors. Saved v11;
  `flame-backer.3mf` re-exported, mesh 248,531 vs model 248,530.1 mm³. The wiring guide is unchanged
  (the cut only removes walls; no pad or wire moved).
  **Bus board fit checked 2026-12-13** (`kicad/flame-bus/flame-bus.step` imported into the Flame doc,
  moved (0, −17.1, 9.19), then deleted again; v11 unchanged): no interference with the backer or the
  shell; it sits flat on the 1.9 pocket floor. Gaps 0.3 to the bottom wall and to each side wall,
  0.26 at the start of the chamfer, 0.2 at the top edge; the shell is 1.2 from the board's top corner.
  Handedness matches the front view (T1 runs from the L3 top corner to R1, L3out–L2 on the viewer's left).
  The real board is 0.8, not the STEP's 0.75, so its copper face sits at z 9.1, 1.1 below the backer face.
  **Feed holes in the board: considered and rejected (Scott, 2026-12-13, "Keep as drawn").** The feed
  (GND, 5V, data) comes up the back groove and out the front through the Ø8 cord hole at (0, −23), whose
  top is ~2 mm below the board's bottom edge, and lies on the copper face like every other wire. The
  x ±4 opening behind the board's centre is a leftover from the stripboard plan, not a feed route.
  Holes would have given strain relief, but needed pad F moved from x 8 to ~2.8 (over that opening),
  a board/guide/STEP regen, and the wires threaded before glue-down.
  **Flame v12 (Scott, 2026-12-13, edited in place from the Assy, saved as Assy v51):** 14 features after
  Extrude34: DeleteFace1–6, OffsetFaces1, Fillet3–9 (Scott: "mostly clean ups to speed up printing";
  each one's detail is not recorded here). Healthy, 85 features. Flame Base 248,530.1 → 248,500.0 mm³, box
  unchanged (200.4 × 306 × 14). **`flame-backer.3mf` re-exported from v12:** one solid, 0 open edges,
  mesh 248,499.1 mm³. A session copy of v11 with stray edits was closed unsaved first, so v12 was not
  overwritten.

**Bus pocket (Flame v5, main doc v42, 2026-12-12; Scott's idea, stripboard):** sketch `BusPocket` → Extrude16,
x ±10.8, y −15..−3, 2.5 deep, merging the island and channels round the wire hole (≥1.1 to the cavity wall,
1.9 to the L1/R1 pockets). It opens through to the cord slot behind over x ±4 (the slot leaves only 2 mm of
plate), so the feed comes straight up under the board; the board spans the slot on two 6.8 mm ledges.
Stripboard ~20 × 7.6 (3 strips), copper up: 5V, empty, GND. **The board carries power only:** a strip is one
net, and the data line is three separate hops (feed→L1, L3→R1, R3→C), so data stays as single wires over
the board. L1, R1 and C take a 26 AWG 5V/GND pair from the bus (power injected at 3 points instead of one
chain), so L3→R1 and R3→C shrink to one data wire each and the 6-wire stretches and the in-slot splices of
the 22→26 plan are gone. `strip-layout.pdf` redrawn: blue = 3-wire jumpers, green dots = data only, purple
solid = bus leads.

**Cord groove cover (Flame v6, main doc v43, 2026-12-12; Scott: "Id like to avoid the wires being exposed"):**
the groove on the back (wall side) was open from the tab-top notch to the drop hole. Sketch `CoverLedge` →
Extrude17, a ledge **12 wide × 1.5 deep** (z 14 → 12.5), x ±6, y −21..68, from the notch down past the drop
hole and the open-through slot under the bus board. Sketch `GrooveDeepen` → Extrude18 takes the groove floor
in the tab (y 0..68, x ±4) from z 10 to **8.5**, so there is still **4 mm of wire room under the cover**
(8.5 mm of tab left; the M4 inserts are at x ±40). It can't go deeper over y −3..0, where the groove crosses
the 6 mm backer plate (2 mm left there, 2.5 mm room). New body **CordCover**, 11.8 × 88.8 × 1.5 (0.1 clearance
each side), sits in the ledge: `cad/out/flame-cord-cover.3mf`, print flat in white, fit with a few dabs of CA
**after** the bus board and feed are soldered, because it also closes the back of the bus pocket and the
drop hole (after that the bus is reached from the front only, with the shell off). The 10 mm cord notch at
the tab top stays open; it sits behind the plate against the wall. Removed volume measured: ledge 568 mm³
(hand figure ~567), deepen 816 (8 × 68 × 1.5). No interference in the Flame doc. `flame-backer.3mf` re-exported.

**Print check (2026-12-13):** `flame-backer.3mf` is one watertight solid (0 non-manifold edges), 200.4 × 298 × 14, exported after the v6 changes. The large flat face (31,255 mm², the wall side) is at the TOP of the file (z 14): flip it face-down in the slicer, so the pockets, bays and channels print open-face up. 298 mm long: H2D only (the X1C bed is 256).
Printed 2026-12-13 on the H2D: **4 walls, 15 % grid, ~4 h** (white PETG HF). Gyroid at 15 % with 4 walls sliced to 5 h; gyroid, not the walls, was the time.
Slicer project: `cad/Flame Base.3mf` (Bambu Studio 2.9.2, H2D 0.4, textured PEI; saved 2026-12-14). It is the **backer** (source `flame-backer.3mf`), not the cover, so the coupon tile 2 recipe does not apply to it. Preset 0.20mm Balanced Strength @BBL H2D; changed from the preset: **4 walls** and **supports on** (normal auto, 30°, interface in filament 2 = Bambu PLA Basic, top Z gap 0, interlaced rectilinear, interface spacing 0), which is why it has a prime tower. Left at the preset: 15 % grid, top 6 / bottom 4 layers, aligned seam, no fuzzy skin. The part is on filament 1, profile Generic PETG @BBL H2D (255 °C, plate 70 °C), not a PETG HF profile. Its Bambu account id was blanked before commit (public repo).
**Shell as one piece has no clean orientation (measured from `flame-shell.3mf`, 2026-12-13):** its front is two flat faces 8 mm apart, the core face (z −18, 7,453 mm², core ±60 × 132) and the outer face (z −10, 13,014 mm²). Face down, only the core touches the bed and the outer face is a 13,000 mm² overhang needing support on the visible front. Back down, both 2 mm roofs (inner ceilings at z −8 and −16) bridge the whole cavity and need support inside a clear part, where every scar shows. Done in Flame v13 (below): split at the core/outer step, so both pieces print face down on textured PEI with no support; all three M3 bosses fall in the outer piece (they sit outside the core outline).

**Flame cover: what Scott chose 2026-12-13, modeled in Flame v13 (Assy v52 links it):** front faces only go 2 → 4 mm, pushed
**outward** (keeps the 18 mm LED gap the coupon was judged at; flame stands 10 / 20 proud instead of
8 / 18); the side walls stay 2 mm. The cover is **split** at the step between the outer face and the
core so both pieces print face down without support, with **registration features** on the split faces.

- **OffsetFaces2** pushes the outer front face and the core front face 2 mm out (outer face now z −12,
  core face z −20). **Split3** at z −12 gives two bodies:
  - **Flame Cover Outer**: 200.4 × 228 × 20 (z −12 … +8), 93,800 mm³, holds the 4 mm front plate, the
    side walls and all three M3 bosses. `cad/out/flame-cover-outer.3mf`.
  - **Flame Cover Core**: 120.2 × 140 × 9.5 (z −20 … −10.5 with the lip), 40,101 mm³, the forward cup.
    `cad/out/flame-cover-core.3mf`.
  - Both files come out of Fusion **already face down** (the front face is the lowest z): print as
    exported, no support, textured PEI. Both fit the X1C as well as the H2D.
- **Registration = lip and groove on the 2 mm mating ring** (the core's side wall cut at z −12, ~524 mm
  round). **Lip on the Core**: 0.8 wide × 1.5 tall, 0.3–1.1 mm in from the core's outer wall (2 perimeters,
  prints on top of the Core). **Groove in the Outer**: 1.0 wide × 1.7 deep, 0.2–1.2 mm in from the same wall,
  so 0.1 mm clearance each side and 0.2 at the bottom. The groove opens on the Outer's bed face; its 1 mm
  roof is a short bridge. The seam stays in the concave corner where the core meets the front plate.
  Measured: Core +628.5 mm³, Outer −891.6 mm³ (ratio 0.705, 0.706 expected); no interference between the
  two, with the backer, or with the bus board (Assy v52). Section at y −40 shows the lip clear in the groove
  on both sides.
  - **Rejected:** a centred tongue and groove (it leaves 0.45 mm walls, one perimeter, in a 2 mm ring);
    an inner rabbet (the step would sit where the light passes and show through clear PETG). Next to the
    outer plate, the groove's thin outer strip is backed by the solid 4 mm plate, not free-standing.
  - Built as plug + shell-inside bodies, then cut / joined: a thin-wall extrude outward failed at the
    stretch-band jogs (ASM_REM_NO_SOLUTION), and two coincident plug bodies made Shell's face handles
    ambiguous, so each plug is shelled before the next is made (TRAPS).
  - **Not proven:** 0.1 mm a side is a guess for clear PETG on the H2D. Glue the two halves (CA or clear
    epoxy at the lip), or print a short ring coupon first if the fit matters.
- `flame-shell.3mf` (one piece, pre-stretch, 2 mm front) left `cad/out/` 2026-12-13: it is not a print
  file any more. It lives on as `cad/flame/flame-shell-prestretch.3mf`, the input `strip_layout.py`
  measures the cavity from (the map regenerates byte for byte from it).

> **PRINT-TIME REMINDER (Scott asked to be reminded, 2026-12-13): turn on FUZZY SKIN for the cover's
> side walls** (Bambu Studio: Quality → Fuzzy skin, *Contour* / outer walls only). It stands in for the
> 4 mm the sides did not get; leave the front faces smooth. Rest of the recipe = coupon tile 2: 2 walls,
> top + bottom shell 4 layers (0.8 mm), gyroid 15 %, clear PETG. Any session that slices or exports
> `flame-cover-*.3mf` says this to Scott before he prints.

Was: component **Flame** (occurrence Flame:1, at the origin). The full description is in the spec's
Flame section. Two bodies:

- **Body3, shell (orange).** Extrude3 FlameOutline z +8 → −10 and Extrude5 core z −10 → −18.
  Shell1 is 2 mm with the back face (z +8) open. Fillet2 is R3 outer / R2.5 core front edges.
  Extrude9 adds 3 Ø8 bosses (z +8 → −8) at (±62, −40) and (0, −180). Hole4 is Ø4.0 × 6 for
  M3 inserts.
- **Body4, backer + tab (white).** Extrude6 FlameOutline z +14 → +8. Extrude7 is the
  FlameTab rectangle (flame-local y 0 → 78, world −30 → 48 since v25), 14 deep. Hole1 is
  2 × Ø5.6 × 9 M4 inserts at flame-local (±40, 55) = world (±40, 25).
  Extrude8 is the wire groove (WireGroove sketch, 8 wide, z +14 → +10). Hole2 is the Ø8 drop
  into the cavity at (0, −15). Hole3 is 3 × M3 counterbored clearance.
- **Trap:** the fillet must come **after** the shell. With R6/R4 before it, Shell1 failed at
  2 mm and at 1.2 mm (ASM_LOP_OFF_NO_SURF).
- Shell, backer and plate were checked for interference with the Deck: none.
- Screenshots: `out/flame-v2-back.png` (wall side: groove, drop hole, counterbores) and
  `out/flame-v2-iso.png`.

## CAM (Manufacture, Setup1, plasma)

- **2D Profile2 = every inner loop** of the plate's back face (z 0): porthole + 24 small
  holes (14 M4 bolt, deck screw, 2 flame M4, Ø12 wire; 20 before v26, 22 at v26). **2D Profile1 = the outer loop only.**
  Holes cut first, the outline last, so the part stays held while the holes are cut.
- Re-selected 2026-12-10 by face + loop type (inside / outside), not by picked edges. Before
  that, Profile2 held hand-picked contours and **missed the flame holes and the Ø12**
  (added after the setup), and Profile1 cut the porthole. A face selection follows new holes
  on regenerate; picked contours don't. "Valid" after regenerate did not catch it: the
  missing contours only showed in a screenshot.
- Regenerated 2026-12-10 (Fusion v12): both valid, no warnings. **Not ready to post:** the
  setup has no machine assigned. Screenshot of Profile2: `out/cam-holes.png`.

## Deck at 14 ga (2026-12-11, Fusion v19)

- Deck on rule **"Steel 14ga deck"**, 1.9 mm, R = t, K 0.44 (assigned by Scott in the UI; the
  MCP can't change a component's rule, see `docs/TRAPS.md`). TopBracket stays on rule
  "Steel 14ga (mm) (Convert)", which is **1.5 mm** despite the name.
- The thicker deck grew outward and up: outside x ±120.8 (was ±120), floor top y 81.9 (was 81.5).
- The two back-corner filler tabs (sketch GantryTabR, Extrude1/Extrude3) were drawn for 1.5 mm
  and came loose as separate bodies at 1.9. Redrawn as 71.2 × 3.8 (2t) and extruded 1.9; the left
  tab's start offset is now -239.7 mm (was -238.5). The deck is one body again, and the lattice
  still cuts through.
- Toniebox placeholder still starts at y 81.5, so it sits 0.4 mm into the deck. Headroom above a
  Tonie to Shelf:2 is now **~33.7 mm** (was 34.1).
- **Shelf flat pattern rebuilt 2026-12-11 (Fusion v20).** The broken one referenced the removed
  Shelf:1 (see `docs/TRAPS.md`). `out/shelf-flat-20ga.dxf` is now Fusion's own export: 234 × 98.42,
  bend line 24.21 from the back edge (= 74.21 from the front), identical to the ezdxf version.

## Bell, charger boss, bell floor (2026-12-11, Fusion v21–v25)

Three printed components, all with their origin at (0, 0, −76) (the bell axis). Sketch frames
inside them: xy plane = world x/y at z −76; xz plane: sketch x = world x, sketch y = −(world z + 76),
start_offset = world y. Design in `docs/specs/` (Launch deck section); profile numbers from
`bell/bell_profile.py`, band points from `bell/bell_geometry.py` (→ `bell_geometry.json`).

- **v25 (bigger bell):** throat Ø100, exit Ø140 at y −27 (was Ø84 / Ø128 at y 3). Reshaped in
  place: `sketch_move` on the revolve profiles' points, each checked by profile area against
  `bell_geometry.json`; no feature rebuilt. Flame:1 moved dy −30 (Position5), its FlameTab top
  edge, Sketch4 insert points and WireGroove top end moved +30 in flame coordinates, so the
  plate-side features stay at world (±40, 25), (0, 46).
- **Bell** (`out/bell.3mf`): BellOuter Revolve1, hat bands Revolve2–5 (bands at 26/50/73 below the
  deck, 45° tops, first point 1 mm inside the wall), BellPlate Extrude1 152 × 116, y 75–80, R20,
  BellUmbilical Extrude2, BellCavity Revolve6, BellEars Extrude3 (4 × Ø9 at (±68, z −51/−101)),
  BellPosts Extrude4 (4 × Ø7 at (±28, z −58/−94), y 55–75), floor bosses Revolve7 + C-Pattern1
  (r 63, y −24..−16; inserts InsertsFloor/Extrude7 from y −24),
  insert holes Extrude5–7 (Ø4 for M3 × 5.7), BossRecess Extrude8 (Ø64.6, y 77–80), CableHole
  Extrude9, WireChannel Extrude10 (Ø10 at y 46, z −26 → −3), Chamfer1 (2.5 on the umbilical's
  top-back edge, clears the deck bend), Extrude11 = DeckScrewPocket Ø16 × 8 at (0, 69).
- **ChargerBoss** (`out/charger-boss.3mf`): one revolve of a closed profile in sketch BossProfile.
  Flange Ø64 × 3 (y 77–80), boss Ø52 to y 98.1 (16.2 over the deck top at 81.9) through v3; **95.1 (13.2) since v4**, below.
  **v2 (2026-12-13), for the #1201 plug pigtail:** its barrel is the same length as the OEM pin
  (Scott), so the molding's top sits FLUSH with the boss top. Bore Ø12 from the top down to y 84.05
  (0.95 a side round the Ø10.1 molding), a 45° cone seat Ø12 → Ø9 at y 84.05 → 82.55, then Ø9 to the
  bottom (strain relief ~Ø7.5 and leads pass). The seat catches the molding where its taper starts,
  taken as 15 mm below the molding top from the photo (±1 mm, not measured): it stops the plug
  pushing down and sets its height. A zip tie on the leads under the bell plate stops it pulling up;
  no glue, so the plug can be swapped. v1 had a Ø6 collar over the molding, which would have sunk
  the tip by the collar's thickness. **If the molding sits proud or low, move the seat** (sketch
  BossProfile, the two points at y 84.05 and 82.55, same amount) and reprint; the boss is its own
  print for exactly this.
  **v3 (2026-12-14), after the first print:** Scott measured the molding at just over Ø9 at the top (not
  the listing's Ø10.1) and found the plug sitting 2 mm low. Bore Ø12 → **Ø10** (top down to y 85.05), seat
  raised 2 mm: 45° Ø10 → Ø9 at y 85.05 → 84.55, Ø9 below. The plug was resting on the Ø9 throat, so the
  throat is kept at Ø9 and moved up 2 mm, which lifts the plug by exactly that (Fusion v3).
  **v4 (2026-12-14): 3 mm shorter above the flange** (Scott measured the print: flange top to boss top was
  3 mm too much). Top y 98.1 → **95.1** (15.1 above the flange, was 18.1; 13.2 over the deck top), chamfer
  and seat moved down with it so the plug still sits flush: Ø10 to y 82.05, 45° to Ø9 at 81.55, Ø9 below.
  Flange unchanged. Volume 40,288.6 mm³. Fusion doc `Tonie Rocket Charger Boss` v4 (v2 was the first print); body ChargerBoss, feature
  BossRevolve (v1's Revolve1 and sketch were deleted and redrawn). Outer envelope unchanged, so the
  fit to bell, deck and Toniebox is as before (interference re-run 12-13 on Assy v53: none).
- **BellFloor** (`out/bell-floor.3mf`): disc r 66.9, y −27..−24. **Speaker on a raised collar since
  Bell Floor v4 (2026-12-18)**: the DMA45-4 has a ring round the cone (Ø36, measured) 3.0 proud of the flange's
  front face (TRAPS), so the v34 seat (46.6 square pocket 1.5 deep, Extrude4, + Hole2 4 × Ø3.4
  through) would have pushed the ring 1.5 through the bottom. Both features and Hole2's Sketch6 are
  deleted. Scott chose the collar, asked for plenty of room and a shape that helps the sound, and
  screws from the top into inserts. Speaker axis at local (x 0, z −8) (Assy z −84). Sketch
  `SpeakerCollar` (YZ plane, axis = construction line at sketch x 8) + **Revolve1** (join): Ø68
  outside, y −24..−6 (18 tall); bore Ø43 from −6 to −14 (ring 1.0 a side, 5 below the ring), then a
  straight 40° flare to Ø60 at y −24 (prints bottom face down with no supports). The collar seals the
  front from the back wave and the bell above is the back volume. Sketch `SpeakerInserts` +
  **Extrude7**: 4 × Ø4.0 holes 7 deep (y −13..−6) at (±17.75, z −8 ± 17.75) for #858 M3 × 5.7
  inserts; wall to the bore 1.6 at the thinnest point, so press slowly and watch for a bulge into the
  bore. Nothing shows on the bottom. Sketch `GrilleExtend` + **Extrude6** (cut y −28..−24, floor
  only): 78 more Ø3 holes on the same 5 / 4.33 hex grid (holes within r 27 of the axis), 109 in all,
  770 mm² open vs the cone's 860 (was 219). Checks: one lump, volume 72,022.7 mm³, insert faces 87.97
  mm² each (full 7 deep, not broken into the flare), collar edge at z +26 (toggle body from ~z 37),
  r 42 from the bell axis (wall r 64, floor bosses r 63), and `out/bell.3mf` sliced y −23..31 has
  nothing nearer the speaker axis than r 50.5. The speaker back (y 23.1, flange taken as 3) is 9
  below the carrier board's lowest part (y 32.1). Placeholder **Speaker DMA45 v4**: front ring Ø36 ×
  3 (y −9..−6; v3 had Ø41 scaled off the drawing), frame 46 × 46 × 3 (y −6..−3), body Ø40 to y 23.1 (was −25.5..3.6, no ring). The
  **v5 (12-18, Scott): Fillet1 = r3 where the collar meets the floor (the hatch gets handled; a cove
  prints clean bottom down) + r1 on the collar's outer top edge (flange corners need only r 32.5; the
  3MF slice reads r 33.6 at 0.2 below the top). Bore and flare left sharp: a 40° kink at these sizes
  does nothing audible.** The Assy still links Bell Floor v1 and Speaker v1: update both references
  when the Assy is next saved.
  **Measured 12-18 (Scott, calipers): ring 3.0 proud, Ø36** (I had scaled ~41 off the drawing), so the
  Ø43 bore clears it by 3.5 a side. Still unmeasured: the flange thickness (screw length).
  Also: the original 31 × Ø3 grille (GrilleAndSwitch; its switch slot 10 × 4 + 2 × Ø2.2 were deleted from the sketch in **Bell Floor v2, 2026-12-18**) + **Ø6.4 toggle hole at local (0, z 45)** (sketch ToggleHole, Extrude5, through all) for the MOM-OFF-MOM sound switch, M6 bushing measured 0.227 in; checked against `out/bell.3mf` by slicing the mesh y −23.5..8: bell wall r 64.3–67.1 at that spot, nothing inside x ±8, z 37–54, so the switch body (reaches r ≤ 53) clears it; speaker frame ends at z 15. No notch for the lock washer's tab: bend the tab flat or leave that washer off. Re-exported `out/bell-floor.3mf`, mesh slice shows the hole at r 3.17–3.20 and no old screw holes. Hole1 3 × M3
  countersink from below.
- **Deck** (re-exported `out/deck-gantry-flat.dxf`, 385.0 × 161.7 unchanged): Hole1 Ø53 at the
  axis for the boss, Hole2 4 × Ø3.4 at (±68, z −51/−101) for the bell screws.
- **Flame:** Extrude11 = 16 × 10 cord notch in the tab top (sketch CordNotch). Plate DXF and CAM
  regenerated (v22), 25 holes, Ø12 at (0, 46).
- **Toniebox placeholder** moved to z center −76 (Position4) with a Ø54 × 17 pocket (Hole1) over
  the boss.
- Interference over Bell, ChargerBoss, BellFloor, Deck, Flame, Toniebox: none (v25; first at v21, after
  Chamfer1). Screws are not modeled, which is how the deck-screw clash at (0, 69) was missed
  by the check and found by reading the README.
- Screenshot: `out/bell-iso-below.png`.
- **Pre-print check of `out/bell.3mf` (2026-12-12, before Scott's 7.3 h print), read off the mesh:** one object,
  211239 mm³ (Fusion said 211392 at v33: tessellation), exported 12:39 after the last Bell change (v33; v34 touched only
  BellFloor, v35 only the console). All 11 M3 insert holes are Ø4.00 (#858 M3 × 5.7): 4 deck ears 8 deep from the
  lid face (y 72–80), 4 board posts 7 deep (y 55–62), 3 floor bosses at r 63.0 (−90°, 30°, 150°) 7 deep (y −24..−17);
  the floor circles are back to Ø4 after the v24 scaling trap. Posts are Ø7, so ~1.2 mm of plastic round an insert:
  print them solid (enough wall loops). Supports only in the Ø64.6 boss recess (bridge, TRAPS).

## Bolted shelves and deck (2026-12-11, Fusion v26)

Scott: screw the shelves on so they paint apart from the plate; bolt the deck too, 3 per shelf.
- Plate Holes sketch: see the plate section (14 × Ø4.5 since v27). `out/plate.dxf` re-exported from the back
  face: **19 circles** at v27, **22 since 2026-12-12** (17 × Ø4.5 bolt; then 14 × Ø4.5 bolt, Ø5 deck screw, 2 × Ø4.5 flame, Ø12 wire, Ø80 porthole) + outline.
- **Shelf** component: Hole1, 3 × Ø4.5 through the back flange at x 0, ±90 (one feature, all four
  instances). `out/shelf-flat-20ga.dxf` re-exported: 234 × 98.42 unchanged, 3 holes 13.09 from the
  back edge.
- **Deck**: Hole5, 2 × Ø4.5 at x ±90, y 69 (v27; replaced Hole3, which had ±30 too and went to a
  warning when its sketch points were deleted, so it was deleted and redone); **Hole4, Ø5 at (0, 69)** for the stud screw. The deck
  flange never had that hole (the screw was only in the plate), found while bolting.
  `out/deck-gantry-flat.dxf` re-exported: 385.0 × 161.7 unchanged.
- Checks: timeline healthy, interference none, plate CAM regenerated (2 ops valid, still no machine).
- Hardware: M4 × 10 button head (1.9 deck or 0.91 shelf + 1.9 plate leaves 6–7 mm for a 5 mm
  nylon-insert nut), lock nut on the wall side. Not modeled.

## Plate hole check before cutting (2026-12-11, v27)

Every plate hole against what goes through it. No hole is missing: the top bracket is welded
on the back, the LAUNCH console hangs off a gantry side with its wires under the deck, and the wall
fixing is the bracket keyholes plus the stud screw.

| Hole | Count | For | Size check |
|---|---|---|---|
| Ø80 porthole | 1 | look-through, ring painted | fine |
| Ø4.5 | 14 | M4 × 10 button heads, shelves + deck | M4 normal clearance. Below the ~6 mm the spec calls the plasma pierce limit: chase each with a 3/16" (4.76) drill. The button head (Ø7.6) covers a ragged hole up to ~6 |
| Ø4.5 | 2 | M4 into the flame tab inserts at (±40, 25) | same; chase with 3/16" |
| Ø5 | 1 | stud screw at (0, 69) | clears a #8 wood screw (4.2); a #10 (4.8) is too tight |
| Ø12 | 1 | 9 V lead + flame LED wires into the bell | fits; deburr hard or add a grommet, the cord rides on the edge |

**Found:** at (0, 69) nothing fills the 14 mm gap behind the plate (the flame tab stops at
y 48, the bracket starts at 550), so the stud screw would pull the plate in and bow it. It needs a
**14 mm spacer** behind the plate there (printed Ø14 × 14, Ø5 bore). Screw length: 1.9 deck + 1.9
plate + 14 gap + 12.7 drywall (assumed ½") + ~30 into the stud ≈ #8 × 2½" pan head (head fits the
bell's Ø16 × 8 pocket).


## Gantry coupon (2026-12-11)
`cad/out/gantry-coupon.dxf` (`cad/gantry/coupon.py`): the right gantry side clipped straight out of
the deck flat, plus 25 mm of deck past the bend line, 98.35 × 136.20 mm (cut down from 60 the same day, Scott:
"just the gantry"). Same 11 lattice holes, R16 tip, bend line (BEND layer, x 25); no deck holes. Tests the small holes and
thin webs (kerf compensation), the relief lines on the bend, and the bend itself (clamp the 73 mm side
under the BB-4816M bar, which wants ≥ 2 in, and fold the strip). Preview `cad/out/gantry-coupon.png`.
Fusion doc **`Tonie Rocket Gantry Coupon`** (Shop / Tonie Rocket): the DXF imported (one sketch per layer) and extruded 1.9 mm, holes cut; no CAM yet (Scott adds it).
**Flat DXFs fixed the same day:** deck, shelf and top-bracket flats had their circles stored
mirrored (TRAPS.md); `cad/fix_dxf_ocs.py` rewrote them, every hole now checked inside its outline.

## Deck drill jig (2026-12-11)
The 4 × Ø3.4 bell-screw holes were too small to plasma (Scott), so they get drilled through a
printed jig: Fusion doc **`Tonie Rocket Deck Drill Jig`** (Shop / Tonie Rocket), `cad/out/deck-drill-jig.3mf`.
Plate 164 × 105.9 × 8 with Ø3.5 guide holes at (±68, ±25) from the Ø53 hole's centre (+y toward
the front edge; numbers from the deck flat DXF: Ø53 at (117, 95.8), screws at x 49/185, y 70.8/120.8,
front edge y 161.7). A ring under it (Ø52.6, 0.2 radial clearance, 3 deep, 0.8 lead-in chamfer)
drops into the Ø53 hole; a fence (150 long, 6 down) bears on the deck's front edge at 65.9 from
that centre and squares it. Front edge, not back: the back is the flange bend, the front is a cut
edge, and the fence (±75) fits between the gantry bends. Ø44 window to see the ring seat.
Print fence-up (top face on the bed), no supports. Ring + fence both locate in y: if the plasma
hole sits off, the ring decides and the fence only squares. Drill 9/64" or 3.5 mm.

## Half-moon shelves and a fifth shelf (2026-12-12)

Scott: add a shelf at 600 (the 190 mm hanging zone between S3 and Top became one more shelf), and make
the shelves "1 long arc from side to side". He picked **A, half-moon, 100 at the centre** over B (arc with
40 mm shoulders at the sides), and pointed out that **5 Tonies fit when set along the arc** (a straight
row fits only 4 on any of the shapes, the 75 rectangle included).
- 5 along the arc, Ø45 base assumed (unmeasured): centres on R 94.9 about the arc centre, at (±81.0, 31.0),
  (±46.4, 64.3), (0, 76.5) from the plate; 3 mm gaps, 1 mm from the edge (the middle one sits ~1 mm in).
- Capacity: **5 shelves × 5 = 25**, plus 1 on the box. Was 4 × 4 standing + ~5 hanging.
- Shelf:6 at floor bottom y 600 (bbox y 575.9..600.9, z −1.9..−101.9, same as the other four).
- Plate: 3 × Ø4.5 at (0/±90, 589) in the Holes sketch, cut by Extrude5. **The plate is already cut:
  drill these 3 (3/16" or 4.5 mm)**, e.g. through a shelf flange clamped at the line as the template.
- Checks: recompute 0 errors, timeline healthy, interference none (15 bodies), CAM 5 of 5 valid.
- Hardware: 3 more M4 × 10 button heads + nylocks (17 in all).
- Open: the arc edge is plasma-cut 20 ga at a kid's height, deburr and round it; a 100 mm cantilever
  of 20 ga with no lip may flex under a hand (test a cut shelf before cutting five).
- Screenshots `out/assembly-front.png`, `out/assembly-iso.png` re-taken.

## Launch console, raceway, umbilical change (2026-12-12, doc `Tonie Rocket Launch Button` v4)

Separate Fusion doc (project Shop, folder Tonie Rocket) holding an xref of the main doc for
reference; every part is drawn in main-doc world coordinates, so it can go into the main doc at
the origin. v1 (pod) is in the v1/v2 history, rejected (TRAPS.md).

- **Console:1** (`out/launch-console.3mf`, red body + 6 white letter bodies): desk profile on the
  yz plane, extruded x −120.8 → −170.8; shell 3.5, open bottom; mount pads with chamfer, 2 × Ø3.4,
  hex nyloc pockets, Ø5 pin, Ø6 wire hole; bezel recess 1.5 and Ø24.2 button hole; LAUNCH 6 mm
  Arial Black inlaid 0.8; r2.5 on the outer side edges. Print open-bottom down.
- **Raceway:1** (`out/launch-raceway.3mf`, `launch-cover-gantry.3mf`, `launch-cover-deck.3mf`):
  leg 1 (sketch RwLeg1Outer, xy) x −118.9 → −109.7, y 69.5–80, z −7 → −128, chamfered for the
  deck bend; leg 2 (RwLeg2Outer, yz) z −7 → −16.2, x −111 → −17. Channels 5.2 / 6.2 wide, 8.5
  deep, open at y 69.5; cover grooves 0.6 × 1.2 each side. RwScrewHoles Ø3.4 and RwDriverAccess
  Ø6.4 at z −109.7 / −123.7. Covers 1.0 thick with a 0.4 lead-in chamfer; CoverGantry has a wire
  notch at z −101 → −107 where the wire turns into the console. Volumes checked against hand
  numbers (outer 20265 vs 20264 mm³, covers 666 / 643).
- **UmbilicalMod:1** (tool bodies, not printed): UmbPadSocket_ADD and UmbPadMirror_ADD (pads
  x −20 → −14 and 14 → 20, y 38–80), UmbWireTunnel_CUT (tunnel x −17.2 → 4, y 70–78, plus the Ø8
  bore at x 0, z −11.6, y 46 → 78 to the Ø10 WireChannel). Applied in the main doc v33: Bell
  Combine1 joins both pads, Combine2 cuts the tunnel, keep tools on, tools reached through the
  link (hidden there along with PodDrillJig). Bell 207446 → 211392 mm³ (+5476 pads, −1530 tunnel).
- **PodDrillJig:1** (`out/launch-drill-jig.3mf`): drills the 2 × Ø3.4 in the gantry flange.
- **Interference (v4, whole design):** only PodDrillJig vs Console (3.51 cm³, same spot, never
  fitted together) and Bell vs UmbilicalMod (1.53 cm³, the tunnel tool inside the umbilical, by
  design). Raceway clears deck, bolt heads, bell and plate.
- **Not checked:** cover snap force (print a 30 mm coupon of channel + cover first); leg 2's
  deck-side wall is only 0.9 mm at the groove. (Button depth under the bezel: measured 29 incl. tabs, 2026-12-15.)
- **Into the main doc (v33, 2026-12-12):** the xref of the main doc was deleted from the Launch
  Button doc (v5) first, because a linked insert back into the main doc would be circular. The
  first insert was still refused ("undo or redo ... circular reference"); closing the Launch
  Button doc (which also dropped the stale v31 copy of the main doc it had loaded) cleared it,
  with no need to close the main doc. Inserted at the origin, bound to v5. To change any launch
  part: edit the Launch Button doc, save, then update the out-of-date reference in the main doc.
- **Bottom cover, Launch Button v6 (2026-12-12, main doc v34 refreshed to it):** Scott: the front
  gantry-side corner was a scratch hazard and the console had no bottom. **BottomCover:1**
  (`out/launch-bottom-cover.3mf`): 3 mm plate under the open bottom, x −170.8 → −120.8,
  z −143 → −88, y 51–54 (hangs 3 below the console); r2.5 round on the bottom edge chain (Fillet1,
  7 edges, including the gantry-side bottom edge, which sits against the steel); 2 × M3
  countersunk (Ø3.4, Ø6.5 × 90°) at (x −128.3 / −163.3, z −95.5). Console: DeleteFace1 healed the
  r2.5 outboard bottom edge so the cover's round makes that corner; Fillet2 r2.5 on the
  gantry-side apron corner and sloped-face edge (the corner Scott marked); CoverBosses Ø8 × 10
  (Extrude12, y 54–64) with Hole1 Ø4 × 7 for M3 × 5.7 inserts, kept back by the rear wall so the
  space behind the apron stays open for a **backlight**. **LAUNCH letters now run through the full
  3.5 wall** (d88 −0.8 → −3.5) so light behind them shows; the inside of the "A" is a loose red
  island, glue it or print it with the letters. Interference (Launch Button v6, then main doc
  v34): only the two known overlaps. Print the cover flat, countersinks down.
  **Front hook, Launch Button v35 + Assy v73 (2026-12-16; Scott objected to screws on the back edge only):**
  a J on the cover's front edge (sketch CoverHook on plane HookMid x −145.8, 32 wide): leg z −139.4 → −137.4
  (0.1 off the apron's inside face) from the plate up to y 57, tip 2.5 forward over the apron's bottom ledge
  (y 55.4–57, 0.2 above the ledge top at 55.2). The pocket behind LAUNCH is NOT empty: BlackCore fills it
  (z −142.2 → −139.5, from y 55.2), so `CoverHookSlot` cuts a groove in BlackCore only, z −142 → −139.5,
  y 55–57.2, 32.6 wide; it stays below the letters (from y 59) and leaves 0.2 black over the red face.
  The hood's bottom wall is notched for the leg (`HoodHookNotch`, z −139.7 → −137.1, 33 wide).
  Fit it by tilting the cover, tip into the groove over the ledge, swing the back up, 2 screws: the
  screws pull the hook closed. Interference: only the two known pairs. `launch-bottom-cover.3mf`,
  `launch-backlight.3mf`, `launch-console.3mf` re-exported. Cover still prints flat, countersinks down
  (the tip's 2.5 overhang is a short bridge-free ledge, no support expected). Groove and fit unproven.
  **Launch Button v36 + Assy v74 (12-16, Scott wanted the slot supported):** the groove's roof is sloped 45°
  instead (`CoverHookSlotSlope`, Extrude21, BlackCore only): from y 57.2 at the back (z −142, still 0.2 over the
  tip) up to y 59.7 at the inside face, so it prints itself upright or face down, nothing to dig out of a 2 mm slot.
  The slope just reaches the bottoms of the letter pockets (y 59–59.7); the cover is unchanged.
- **Backlight hood, Launch Button v8 / main doc v35 (2026-12-12):** **Backlight:1**, white PETG
  box glued to the apron's inside face behind the letters, open toward them: x −166.9 → −124.7,
  y 56–69, z −139.5 → −131, 1.2 walls. Profile drawn on YZ (sketch HoodProfile) and extruded
  across x, ends capped. **The top back corner is cut on a slope parallel to the button axis,
  0.5 mm clear of a Ø24 cylinder** (the button thread). Size taken from Scott's listing photo of
  the Fayelume 24 mm: Ø24 thread ~22 long, ~30 overall below the bezel, nut ~Ø32 × 8 against the
  wall (scaled from the photo's 24 and 27.6 mm marks). **Measured by Scott 2026-12-15: thread Ø24,
  nut 28 across, 29 below the bezel incl. tabs**, so the real button is a little smaller than modeled everywhere. The square v7 hood hit the
  thread by ~2 mm. 3 pockets 5.2 × 2.2 in the short back wall at y 59.7, x −158.8 / −145.8 /
  −132.8, for 2 × 5 × 7 mm white LEDs (#760) aimed at the letters, leads out the back. **LED measured
  by Scott 2026-12-12: 5.0 × 2.0, 7.2 long** — pockets kept at 5.2 × 2.2 (0.1 a side; FDM holes run
  a little small, so expect a snug push fit, file if tight). The cavity is 7.3 deep (front wall to
  hood back wall). **The LED has a ~1 mm shoulder round its back end (Scott)**, so it stops against
  the hood's back face with ~6.2 inside: tip ~2.3 behind the letters, fixed by the shoulder. The
  shoulder (a molding lip ~0.5 out along the two 5 mm sides only, so ~5 × 3) then sits in the 0.2 gap between hood and cap, so the mockup
  cap's lead slots were widened to 7 × 4 (doc v4). **Room behind the hood, checked 2026-12-12**
  (temporary 5 × 3 × 10 blocks behind each pocket in the Launch Button doc, discarded unsaved):
  nothing modeled is in the way (console, raceway, cover, umbilical). The button isn't modeled;
  against a Ø24 × 30 cylinder on its axis (scaled from the listing photo) the two **outer LEDs have
  10 mm+ free**, but the **middle LED (x −145.8) has only ~1.2 mm** before the button's lower end
  (end rim low point ≈ y 58.7, z −128.7): room for the shoulder, then its leads must bend flat
  sideways at once, right where the button's terminals are. Settle it with the real button's length
  under the bezel; the photo figure may be long or short. **Measured by Scott 2026-12-15: 29 mm below
  the bezel including the solder tabs** (photo said ~30), so the end sits ~1 mm further from the middle
  LED than modeled: ~2 mm free instead of ~1.2, still bend its leads flat at once. Volume
  1413.3 mm³ = hand number. Interference clean in the Launch Button doc; main doc v35 shows only
  the two known overlaps. `cad/out/launch-backlight.3mf`. Print back wall down, no supports.
  **Superseded 2026-12-16 (Launch Button v27):** flat top with a window for a 6-pixel WS2812B strip; the
  #760 pockets are unused. See the CRT section, v27.
- **LAUNCH wall to the coupon recipe, Launch Button v10 (2026-12-12; v9 = save test):** the settled
  coupon layering carried into the real console. **0.8 red face** (Body1) round a **BlackCore**
  #202020 at x −167.3..−124.3, y 55.2..69.22, z −142.2..−139.5 (sketch BlackCoreOutline on
  RedFacePlane, XY −142.2; intersected with the old wall so the letter holes stay open, then cut out of
  Body1). Red stays on every outside face: the side walls, the slope above y 69.22 and a 1.2 strip at
  the bottom (y 54–55.2). **Letters** (Body2–7) split at LetterSkinPlane (XY −142.4) and the back
  pieces removed: 0.6 white skins at z −143..−142.4 with open pockets behind for the backlight.
  **A island** split at 0.8: Body13 red face, **IslandCore** black behind. `cad/out/launch-console.3mf`
  re-exported as 10 objects (Body1 red, Body2–7 white, Body13 red, BlackCore + IslandCore black).
  In Bambu Studio: assign colours per object, elephant foot 0, red + black at 100 % infill.
  Main doc **v37** links v10 (143/143 healthy, Bell 211395 mm³ unchanged).
  **Print setup (2026-12-16, Scott):** face down on the smooth Engineering plate. Measured from the 3MF
  (union of the 10 objects, Fusion z up = face down as exported): bed contact 733 mm², one real ceiling,
  the inside of the back wall, 40 × 39 at z −94 (≈ 49 mm up), on tree supports inside the box, removed
  through the open bottom. Bottom down was rejected: less overhang (30 × 28 under the top), but the
  LAUNCH face would print as a vertical wall, which no coupon tested. **Filament layout:** white is only
  in z −143 → −142.4 (3 layers) and black only in z −142.2 → −139.5 (BlackCore + IslandCore, behind the
  red face), red in every layer. So red alone on the left nozzle (AMS HT), white + black on the right AMS:
  one filament swap in the whole job. Rejected: black in the HT with red + white sharing the right
  nozzle (a red/white swap twice in each of the 3 letter layers).
- **LAUNCH backlight mockup (2026-12-12, Fusion doc `Tonie Rocket LAU Mockup` v3, project Shop /
  Tonie Rocket; the doc name is left over from the first, LAU-only version):** cut from a local
  copy of the Launch Button v8 (break_link of an inserted Launch Button), so it has the real letters,
  wall and hood. Three parts:
  - `cad/out/launch-mockup-front.3mf`: the console front wall alone, 50 × 20 × 3.5, red body + 6
    white letters + the A's island as separate objects (paint in Bambu Studio, print face down).
  - `cad/out/launch-mockup-hood.3mf`: the full white hood, 3 LED pockets (x −158.8 / −145.8 / −132.8).
  - `cad/out/launch-mockup-cap.3mf`: **red slip-on cap** (component RedCap) over the hood, 2.5 walls
    (bottom 1.8), 0.2 clearance all round, seats on the back of the front wall; 3 lead slots
    behind the LEDs (7 × 4 since v4, to pass the LED shoulder). Scott's point: without it the hood's sides leak light behind the red and you
    cannot tell letter light from red-wall glow; in the real console the console body boxes the
    hood in red. Tape it on so it comes off, to compare cap on/off and to try white paint inside.
  **Test:** 3 × #760 LEDs, 150 Ω each, 5 V; dim room and daylight: brightness, hot spots behind each
  LED, red glowing around the letters (cap on vs off), the A's island, pink glow through the cap
  walls, how far down a PWM dim still reads as lit. Printing 2026-12-12.
  **First result (Scott, 2026-12-12): FAILS.** He lit one LED straight off the bench supply at 2.7–3.0 V.
  The red wall bleeds a lot of light, and the full-depth white letters block most if not all of it.
  Scott's direction: **the letters must be much thinner**, and print the red console face at **100 % infill**.
  The bench supply's photo shows **2.70 V, 0.018 A (CV)**: one #760 LED ran at 18 mA, MORE than the design point. So
  the failure was not low drive. (I had first guessed that a white LED at 2.7 V runs at only a few mA. Wrong: this #760
  has a low Vf.) At 5 V through 150 Ω it gets (5 − 2.7)/150 ≈ 15 mA, so the design point is fine. Next step: a thin white letter skin flush with the face, an open
  pocket behind each letter, and a red surround at full depth and 100 % infill. A graded-thickness coupon was proposed
  and **rejected by Scott**: the letters are too small to judge a difference between them, so every letter gets the same
  skin and the next print changes it if needed.
- **Thin-letter coupon (2026-12-12, Fusion doc `Tonie Rocket LAU Coupon Thin Letters` v2, project Shop / Tonie Rocket,
  copied from LAU Mockup v4):** every letter is split at z −142.4 (plane LetterSkinPlane) and the back piece removed,
  so each letter is a **0.6 mm white skin** (3 layers at 0.2) flush with the front face, with an open pocket the letter's
  shape behind it, 2.9 deep. The red wall and the A's island stay full depth, 3.5. `cad/out/launch-coupon-thin-front.3mf`
  has 8 objects: red wall, island, 6 letter skins. Print face down, paint the skins white, **red at 100 % infill**. Use the
  same hood and cap (`launch-mockup-hood/cap.3mf`). If hot spots show through, the next step is 0.8. If the red still
  glows at 100 %, the next step is a black core behind a thin red face.
  **Printing 2026-12-12** (Scott; red at 100 % infill set in Bambu Studio, 0.2 layers). Photo `docs/reference/launch-mockup-full-letters-lit.jpg` is the **first, full-depth front** lit
  (Scott, 2026-12-12). **Scott says the camera does not capture it:** in the photo the letters look lit and the red
  glows. By eye the letters were mostly blocked. Don't judge this test from photos.
  **Thin-letter coupon printed and lit (2026-12-12):** photo `docs/reference/launch-coupon-thin-letters-lit.jpg`.
  In the photo every letter is lit, and the red around them looks flat, no longer glowing as in the full-depth photo.
  There are bright rims along the letter edges, where light seems to escape at the seam between skin and red. Scott's
  eye verdict is still to come; photos are not the judge here.
  **Scott by eye (2026-12-12, 3 LEDs in series at 7.7 V, ~2.6 V each, dim):** bright outlines round some letters,
  "shining right through" as if the print did not fill the space between red and white; the red still bleeds.
  Likely cause of the outlines: Bambu **elephant foot compensation 0.15 mm** (Scott found it at 0.15) shrinks layer 1,
  which is the visible face when printed face down, on the red and on every letter: up to 0.3 mm gap at the edge.
  Set it to 0 for these prints.
- **Black-core coupon** (Fusion doc `Tonie Rocket LAU Coupon Black Core` v2, copied from the thin-letter coupon):
  red face 0.8 mm (split at z −142.2, plane RedFacePlane), **black core** behind it (rest of the wall and of the
  A's island, coloured #202020), white skins 0.6 mm unchanged. **Red border** the cap sits inside: 3 mm tall rim on
  the back, 0.2 mm clearance round the cap (cap 47.6 × 17.7 at x −169.6..−122.0, y 54..71.7), walls 1.0 sides /
  1.2 bottom / 2.1 top; the wall grew a 1.4 mm red strip at the bottom because the cap sits flush with that edge.
  Rim + strip + face are one red body. The black core shows on the coupon's side edges (hidden in the real console).
  **45° pocket chamfer dropped:** tapered cut from the letter outlines worked on L but failed on U, C and A (font
  splines; taper 30° and 0.5 mm failed too), so the pockets stay straight. `cad/out/launch-coupon-black-core.3mf`,
  10 objects: red 1 (face+border) and 3 (A island face), black 7 (core) and 9 (island core), white 5/11/13/15/17/19.
  Print face down, three colours, elephant foot 0, red and black at 100 % infill.
  **Printed and lit 2026-12-12** (photos `docs/reference/launch-coupon-black-core-{unlit,lit}-*.jpg`). In the photos:
  unlit, the letter edges look tight, with no visible gap (elephant foot 0); lit, the red face stays dark and the
  letters are white with a red halo hugging each letter. A small white blob at the foot of the A. The 1.4 mm bottom
  strip shows as a lip. Scott's eye verdict still to come. If the halo is real by eye, its likely path: the red face is
  0.8 deep but the skin only 0.6, so 0.2 mm of red pocket wall faces the lit cavity; making the red face 0.6 (= skin)
  puts black on every pocket wall.
  **Scott by eye (2026-12-12): coupon work done, no more coupons.** The halo is still there but much less, and he likes
  it ("more of a 60s, 70s space feel"): keep it, so the red face stays 0.8. **Elephant foot was still 0.15 on this
  print** (he thought the 3MF carried it; a Fusion 3MF carries geometry only), yet the edges look tight, so elephant foot
  is NOT shown to be the cause of the thin-letter outlines; the black core stopped them. The white spot at the foot of
  the A is an OPENING (Scott, 2026-12-12): LED light straight through, underfill or under-extrusion. Candidates:
  elephant foot 0.15 opening layer 1 at that seam (the white skin above it passes light, so a layer-1 gap shows as a
  bright spot), or plain under-extrusion at a narrow spot; not settled. **What bothers him: black showing on the side edges and top.** Settled fix: the
  black core sits inside a red skin all round (red walls, black inside), for the real console. The bottom strip's lip
  is fine. **Settled recipe for the real LAUNCH wall:** 0.8 mm red face, 0.6 mm white letter skins, black core behind,
  red skin round the black on every outside face, elephant foot 0 for the multi-colour face, red/black 100 % infill.
  Photo `docs/reference/launch-mockup-hood-one-led.jpg` (same test, front wall off, looking into the hood in its red cap,
  only LED 1 lit): the light stays as a tight bright patch at its own pocket. The neighbouring pockets and most of the
  sloped roof get little light, so expect hot spots in front of each LED and dim letters between them. No red glow shows
  from inside the cap in this view.


### Binder sensor pod (2026-12-15, Launch Button v12–v15, Assy v56–v58)

The VEML7700 light sensor sits in a printed **closed 3-ring binder** glued on the console top, like the
flight-plan binders on Mission Control consoles (why and what was rejected: `docs/firmware-kickoff.md`,
auto dimming). Component `Binder:1`, built square at world (−145.8, 114, −101.5) on its XZ plane (sketch
x = world x, sketch y = −world z, extrude +y = up), then turned **+6° about y** and captured (Position1).

- **Size 40 × 36 × 9.5** (real-binder proportions at ~2×). The 40 spine runs across the console facing
  the room; the binder hangs ~7 mm past the console's back edge on purpose (Scott: "hanging over is what
  sells it"). Rotated box (v13, no tabs): x −167.6..−124.0, z −121.5..−81.5, so 6.5 past the back edge. Clear of everything in the Assy.
- **Bodies:** Body1 black cover (1.2 covers, hollow between them behind the spine, ends open like a real
  binder, spine edges r1.2); Body2 white pages (x ±18.5, z ±16.5, y 1.2..8.3); Body3 clear window 20 × 12
  in the top cover (also cuts Body1, kept); Body4–7 white **NASA** letters, Arial Black 5, inlaid 0.6 in
  the spine (plain letters only, no logo in this public repo).
- **Tabs dropped (v13, Scott):** v12 had a red and a yellow divider tab (6 × 3 × 0.6, 1.5 past the back
  edge). They only butted against the page edge (a 6 × 0.6 face, no overlap), and printed base down each
  was a 3 mm ledge over air, so they would droop and snap off. Rejected alternative: sink them 3 mm into
  the pages (bonded 6 × 3 top and bottom) with painted support under the overhang; the red one's support
  would sit in a 1.8 mm slot. Scott chose to drop them.
- **Sensor pocket** x ±13.25, local z −14..5 (26.5 × 19), 8.3 up from the base through cover and pages,
  so 1.2 of window over the board. Board size from the listing; measure the real VEML7700 board when
  PO-0332 lands and resize.
- **Board spacer (v14, Scott 12-15):** nothing held the board up in an 8.3 pocket, so a loose printed
  U frame (body `BoardSpacer` in Binder, sketch `BinderSpacer`) stands on the console top inside the
  pocket: 25.9 × 18.4 × **3.5** (0.3 clear of the pocket a side), side walls 1.2, closed wall 1.5,
  open on the long side toward the spine (local z −13.7) so the header solder joints and wires hang
  over no wall; the Ø5 wire hole lands inside the U. Height = 8.3 pocket − 0.2 air − 3.0 VEML7700
  package (datasheet 6.8 × 2.35 × 3.0) − 1.6 board. Gluing the binder down traps board and spacer;
  no glue near the sensor. Rejected: hot glue round the board edge (messy, not undoable). Listing
  numbers: measure the board (thickness, tallest part, header edge) and redo pocket + spacer.
- **Real board measured (Scott, 2026-12-17): 16.35 × 16.72**, against the listing's ~25 × 18 that the
  pocket (26.5 × 19) and spacer (25.9 × 18.4) were sized to. Far smaller and nearly square, so the board
  would slide about ~10 mm in the pocket and the spacer is the wrong size. Still to measure before the redo:
  thickness, the sensor chip's position on the board, the tallest part, which edge the wires leave from.
  **Dropped (Scott, 2026-12-17): no pocket resize, no spacer, no reprint.** The 12-15 test print is used as
  is: the board is hot-glued in the pocket under the window and the binder hot-glued to the console top
  ("I just don't think we're going to get it perfect, and I don't think it matters"). This reverses the
  12-15 rejection of hot glue (messy, not undoable): Scott's call. Keep glue off the sensor chip's face.
  **Then (Scott, same day): the board is hot-glued to the console TOP, inside the binder's footprint, and the
  binder stays loose for now** (glued later or not). The binder's pocket (26.5 × 19 × 8.3) drops over the
  board; with the board flat on the console the chip sits ~4–5 below the window, fine for an ambient
  reading. Position the board with the binder dry-fitted on its 2 pins so the chip lands under the window.
  **Binder hot-glued on too (Scott, later 12-17)** after it seated flat over the glued board.
- **Print support:** none. Base down, the top cover and window bridge the 26.5 × 19 pocket at 8.3
  (19 mm span, short for PETG; the sag is on the window's inside face, toward the sensor); the cover's
  1.5 lip over the pages on the three open edges is a short overhang. If Bambu's auto support is on
  it would grow trees in the pocket: removable from below, but they scar the window's underside.
- **Slice check (2026-12-15, Bambu Studio CLI 02.09.02.62, H2D 0.4, 0.20 Standard, PETG Basic profile on
  all three slots, black / white / clear, one nozzle):** confirms the above. Support off: 48 layers,
  **~37 min, ~9.7 g** (4.9 black, 3.7 white, 1.2 clear, prime tower included; flush waste not trusted,
  the CLI kept the template's flush matrix). The only real bridge is the pocket ceiling at 8.6; the
  clear window lies wholly over the pocket, so **its first layer is a bridge too** (clear strands on
  the face the sensor looks through: haze is a fixed loss for an ambient-light reading, so accepted).
  Tree support on: grows from the plate inside the pocket to interface layers at 7.8–8.2 against the
  ceiling and window, +5 min, +0.9 g, and buys nothing. **The cost driver is colour, not support:** the
  white pages show on three edges, so every layer 1.4–8.4 has black and white = **44 filament changes**,
  and the prime tower is the largest single extrusion (948 mm, outer walls 450). Those numbers are
  already **two nozzles**: Bambu's "Auto For Flush" put black on one and white + clear on the other
  (`filament_nozzle_map = 0,1,1` in the G-code), so 41 of the 44 changes purge nothing and only white →
  clear flushes. **Forced onto one nozzle: 1 h 47 min and ~33 g** (23 black, 8.4 white, 1.7 clear),
  against 37 min and 9.7 g. Keep the default mapping: it gave black `filament_map` 1 = the LEFT nozzle,
  which at SLN is the AMS HT, where the black PETG HF is loaded (white + clear in the AMS, right). Purge figures use the template's flush matrix, so
  treat both as rough; the GUI recalculates them for the real colours. Black PETG on hand: InvenTree
  #1294, PETG HF Black refill 1 kg (a refill: needs a spool), SLN/Garage/WS3. Scratch tools and the sliced
  G-code were in the session scratchpad, not kept.
- **Test print (2026-12-15, H2D, binder + spacer, ~45 min in Bambu Studio):** the outside came out
  well: black and white edges, pin holes round, top cover and its 1.5 lip fine (bridges at 8.6 and 8.8 held).
  **The clear window's first layer FAILED as a bridge:** clear PETG spaghetti loops hang down into the
  pocket from the window's underside (photos from Scott). The black ceiling round it held. So the
  "accepted haze" above was wrong: it is not haze, it is loose strands where the board goes. **Proposed
  fix (not decided): print it upside down, top cover on the plate.** The window then prints first on the
  plate (flat, no bridge), the pocket is open upward (no ceiling bridge at all), and the pin and wire holes
  open upward. The base-cover lip becomes the overhang the top-cover lip is now (it printed fine). Costs:
  the top and window take the plate's finish (textured PEI = binder-vinyl look and a frosted window), and
  the glued base becomes a smooth top surface. Or print it on the **Smooth PEI plate for the H2D** (InvenTree #1302,
  bought from Bambu 2025-11-22, shipped to SLN) for a glossy top and a clearer window; PETG on smooth PEI
  wants glue stick as a release layer. Rejected: support under the window (scars the face the
  sensor looks through); a separate clear window glued in (one more part and a glue line in view).
- **Fixing:** glued, no screws or inserts (Scott). It prints BASE DOWN (the face on the console, for its
  texture), so the 2 locating pins are on the console: **Ø2 × 2 tall** at world (−130.07, −109.689) and
  (−162.889, −106.24), joined to Console:1 Body1 (sketch `BinderMount`); holes **Ø2.4 × 2.6** in the
  binder at local (±16.5, −6.5). **Wire hole Ø5 × 4** down through the console top at (−137.32, −106.916),
  under the part of the binder that sits on the flat, into the pocket.
- **Files:** `cad/out/launch-binder-spacer.3mf` (BoardSpacer alone, prints flat as exported) and
  `cad/out/launch-binder.3mf` (7 objects since v13, exported with the spacer hidden, component-local, model y up: in Bambu turn it so the
  base is on the plate; as imported it stands on its spine). `cad/out/launch-console.3mf` re-exported with
  the pins and hole (10 objects, top now at y 116).
- The window shows the sensor board through it; print it translucent white instead if the board looks
  wrong there (the VEML7700 reads through either; the firmware's dim levels absorb a fixed loss).
- Built twice: the first build went into a background-loaded Launch Button copy that would not save
  (TRAPS, 2026-12-15). v11 = save test, v12 = the binder, v13 = tabs removed, v14 = board spacer, v15 = visibility only.

## Every part in its own doc (2026-12-12, Assy v44–v46)

Main doc renamed **`Tonie Rocket Assy`** (Scott; same URN). It now holds only the plate (root Body1) and
its CAM; every other part is a linked doc in Shop / Tonie Rocket, made by `doc_copy` of the local
component (history kept) and inserted back at the old pose:

| Doc | In the Assy | Pose |
|---|---|---|
| `Tonie Rocket Shelf` (one doc) | Shelf:1–5 at y 315 / 410 / 505 / 695 / 600, z −1.9 | rotate_x −90 + rotate_z 180, captured |
| `Tonie Rocket Deck` | Deck:1 at y 80, z −1.9 | same rotation, captured |
| `Tonie Rocket Top Bracket` | origin | identity |
| `Tonie Rocket Bell` (v2) | z −76 | identity |
| `Tonie Rocket Charger Boss` | z −76 | identity |
| `Tonie Rocket Bell Floor` | z −76 | identity |
| `Tonie Rocket Speaker DMA45` | origin | identity |
| `Tonie Rocket Toniebox Placeholder` | (0, 0.4, −2.6), hidden | identity |
| `Tonie Rocket Flame` (v6), `Tonie Rocket Launch Button` (v10) | as before | |
| `Tonie Rocket Carrier Board` (v4, 2026-12-17; Assy v79) | (0, 55, −76) | rotate_x +90 |
| `Tonie Rocket Flame Bus Board` (v1, 2026-12-13) | (0, −47.1, 9.19) | identity |

- **Check:** every body volume in v46 equals the v44 baseline to the 6th decimal (plate 451,998.455;
  deck 83,099.096; bell 211,392.303; shelf 21,097.491 each; …), boxes identical, assembly healthy.
- **Bell:** its umbilical join/cut used the Launch Button tool bodies. The Bell doc now links the
  Launch Button at z +76 (where it sits relative to the bell in the Assy), moved ahead of the cuts in
  the timeline, and the cuts are redone as **Combine3 (join, keep tools) / Combine4 (cut, keep tools)**.
  So: edit the Launch Button, save, update its reference in the Bell doc, save, then in the Assy.
  The nested Launch Button copy is hidden in both docs and lies exactly on the Assy's own one;
  whole-design mass in the Assy counts the Launch Button twice.
- **Deck doc v2 (2026-12-12):** Hole1/2/4 had warned ("Body 1 missing"): in the main doc they also
  cut the plate. Fusion's hole tools would not re-target them (participants not editable; a new Hole
  failed `logicalSelection`), so they are replaced by sketch cuts scoped to the deck body:
  `DeckFloorHoles` / Extrude5 (Ø53 wire hole at (0, 74.1), 4 × Ø3.4 bell screws at (±68, 49.1 / 99.1),
  cut −1.9 through the floor) and `DeckStudHole` / Extrude6 (Ø5 at x 0, z 11 through the back flange).
  Volume 83,099.096415 unchanged, timeline healthy. Deck v3 deleted the unused Sketch7/8/9/10.
- **CAM Setup2 (2D Profile3–5) lost its model.** Before the swap it selected a "Body4" whose owner
  was never established; after the swap it selects nothing and reads out of date. Setup1 (the
  plate) still reads valid. Setup2 is Scott's; not regenerated or re-pointed.
- Edit a part in its own doc, save, then update its reference in the Assy.

## Carrier board in the Assy (2026-12-13)

`kicad/carrier-mill/carrier-mill.step` (b5f1c7a: big pads, module models) imported into its own doc
**`Tonie Rocket Carrier Board`** (Shop / Tonie Rocket, v1; origin = board centre, KiCad +Z = component
side) and linked into the Assy as `Tonie Rocket Carrier Board:1` at (0, 55, −76), rotate_x +90 (STEP Z
→ world −Y, so the components hang down into the bell).

- **Fit checked:** the four Ø3.2 board holes land on the bell posts (hole at world (28, 55, −58); post
  Ø7 boss y 55–75 with its Ø4 pilot hole y 55–62). Board box x −48..48, y 32.1..59.7, z −124..−28:
  components hang to y 32; the 4.7 mm above the solder face are THT lead tails between the posts.
- **Interference** (board leaf parts vs Bell, Bell Floor, Speaker DMA45, Charger Boss, Deck): none.
  The only two hits are inside the board model itself (the amp model's own bodies; F1's borrowed
  body touching the PCB), both harmless.
- On a STEP change: re-export, open the Carrier Board doc, replace the import, save, update the
  reference in the Assy.
- **v2 (2026-12-17):** the 12-16 board (console on WS2812B, no MOSFET, R2 across U1) with the pour islands kept,
  re-exported and imported in a wrapper component `carrier-mill 1:1` (v1 had 32 loose root parts; now 31 under
  one, so the next swap is one occurrence delete). Assy v76 refreshed only this reference (Launch Button left
  at v36 of 39). Same box in the Assy: x −48..48, y 32.1..59.7, z −124..−28.
  **Interference** (board leaf parts, silkscreen left out, vs Bell, Bell Floor, Speaker DMA45, Charger Boss,
  Deck), run in groups because of the add-in's 20 s budget: every component and module part is clear of all five,
  and the pads are clear too. **New: Bell vs copper, overlap volume 0.0 cm³ (touching).** The copper is a thin plane at the solder
  face (y ≈ 55, r ≤ 48) and the only Bell geometry there is the four Ø7 posts ending at y 55, so these are the post ends
  on copper round the screw holes, which the kept islands now cover (v1 had none there). Printed posts, so
  nothing electrical. Inside-the-model hits as in v1 (amp model bodies, F1's borrowed body on the PCB, LM2596
  pins in their solder cones, XIAO shield). **Not finished:** copper vs Bell Floor, Speaker, Charger Boss and Deck
  (the run timed out), and 87 small-part pairs of the amp/LM2596/XIAO models (budget).
- **v3 (2026-12-17 evening), Assy v78:** the value legend ("R2 330R" beside each passive) and the
  silk clash fixes; copper, drill and outline identical to v2 (`kicad/README.md`, Legend), so the
  interference record above holds (silk was left out of it). **v4 + Assy v79:** J10's title reads
  LIGHT SENSOR (silk only).


## Flame bus board in the Assy (2026-12-13)

`kicad/flame-bus/flame-bus.step` imported into its own doc **`Tonie Rocket Flame Bus Board`**
(Shop / Tonie Rocket, v1; origin = centre of the board's bottom edge, copper −Z toward the shell) and
linked into the Assy (v50) as `Tonie Rocket Flame Bus Board:1` at (0, −47.1, 9.19): the Flame doc pose
(0, −17.1, 9.19) plus the Flame's own −30 in y in the Assy. Opening the Assy also brought the Flame
reference to v11 (it had been on v6).

- **Interference** (board leaf parts vs Flame, Deck, Bell): none; the only hit is copper vs pad inside
  the board model. Gaps and shell clearance as in the Flame doc check (section above).
- On a STEP change: re-export, open the Bus Board doc, replace the import, save, update the reference
  in the Assy.


## Shelf nest CAM (2026-12-13)

**Four shelves plasma cut 2026-12-13 (Scott): one short.** The nest holds four and the design has five
(S4 was added 12-12). Cut the fifth with Setup1 (one shelf, Body4) or the flat `out/shelf-flat-20ga-halfmoon.dxf`.

Fusion doc `Tonie Rocket Shelf` v2, Manufacture: setup **`Shelves x4 (nest)`** cuts four shelves from
the Nesting Study sheet (`Manufacturing Models › Nesting Study.1 › Nest.1 › Sheet.1`). Setup1 (one shelf,
Body4) is left as it was.

- How it was built: New Setup with **Manufacturing Model = Nesting Study.1-Nest.1-Sheet.1** (the dropdown
  under Model; the dialog picked it by default here), Operation type Cutting, the 4 shelf bodies picked in
  the canvas (clicking them in the browser does not select them).
- Stock: Fusion carried over the nest's default sheet, **1000 × 500 mm fixed box**. The parts span
  X 10–261.8, Y 10–457.8 mm (251.8 × 447.8 = 9.9 × 17.6 in, 10 mm frame from the nest), so the stock was
  set to **11 × 18.5 in × 0.0359 in** (20 ga), grounded at the model origin. WCS origin = stock box
  `top 1` = lower-left corner on top of the sheet.
- Ops: `Holes x12` (profile2d, inside loops, 0.07 in lead-in, as Setup1's Profile1), then
  `Outsides x4` (outside loops, 5 mm lead-in, as Profile2). Holes first so no part drops before its holes.
- Tool: the doc's only plasma tool, "Mild Steel - 16 GA", on 20 ga shelves. Fine (Scott, 2026-12-13): the
  tool only carries the speeds, and they suit this cut. No machine assigned (same as Setup1).

## Raceway: umbilical-hose look (2026-12-15, Launch Button v20, Assy v59)

Scott wanted the raceway to look "more like what you'd find under the rocket": a ground umbilical
hose, silver and black to go with the silver bell. Rejected: a plain painted channel (what it was), and
gluing separately printed bands (tiny parts, and the H2D prints both colors in one job anyway).

- **Silver hose** (RacewayChannel, CoverGantry, CoverDeck; appearance #BFC3C8): r1 on the bottom outer
  edges (Fillet2); corrugation ribs 2 wide, 0.8 proud, 4 pitch on the two visible outer walls (leg 1 outer
  face x −109.7 → −108.9, rib centres z −96 … −20; leg 2 deck-side face to z −17.0, centres x −104 … −28;
  RwRib1/2, Extrude10/11, R-Pattern1/2) and across both covers, stopping 1 mm short of the edges
  (CoverRib1/2, Extrude12/13, R-Pattern3/4). Top face flat (it sits on the deck).
- **Black hardware**, separate bodies for the second color (appearance #1A1A1A, names start `Blk`):
  - Clamp bands 4 wide: leg 1 at z −86, −58, −30 (BandLeg1, Extrude14, R-Pattern5 3 × 28), leg 2 at x −90,
    −66 (BandLeg2, Extrude15, R-Pattern6 2 × 24). Each band is cut by the channel and by its cover (keep
    tools), so it is three pieces that read as one ring: `BlkBandNOut` (outside the channel), `BlkBandNIn`
    (the L inside the cover groove line), `BlkBandNCover` (on the cover).
  - `BlkBracket`: block z −128 → −100 round leg 1 (BracketCollar, Extrude16), Ø6.4 access holes cut
    through it (BracketAccess, Extrude19).
  - `BlkCollar` + `BlkCollarCover`: oversize collar x −26 → −20.2 at the umbilical socket (Collar, Extrude17).
  - BandInTrim (Extrude20, 110 deep) trims the leg-1 `BlkBandNIn` pieces back to x −118.9: they first
    poked 0.6 into the deck gantry side plate (Assy interference 19 mm³ on v19).
- **Volumes (mm³):** RacewayChannel 10228.7, CoverGantry 794.3, CoverDeck 803.0, BlkBracket 504.5,
  BlkCollar 136.6, BlkCollarCover 77.4; per band: leg 1 Out 50.59 / In 4.8 / Cover 22.4, leg 2 Out 49.39 /
  In 11.04 / Cover 26.8. Hand checks: BandOut 90.96 − 24 − 16.8 + 0.43 = 50.59; bracket 782.3 − 168 − 115.8
  + 6.0 = 504.5; BandIn 2 × 0.6 × 4 = 4.8; collar hand 138.0 vs 136.6 (socket-end detail, accepted).
- **Interference (Assy v59, Launch Button v20):** raceway, bell, deck, charger boss, console, bell floor:
  0. Ribs and bands clear the deck bolt heads, the bell plate (leg-2 bands vs its r20 arc) and the
  fuselage plate (BlkBand4In 4.5 mm off it); the collar sits 0.2 off the bell, like the channel end.
- **Print files:** `out/launch-raceway.3mf` 13 objects (RacewayChannel + 10 band pieces + BlkBracket +
  BlkCollar), `out/launch-cover-gantry.3mf` 4 (CoverGantry + BlkBand1–3Cover), `out/launch-cover-deck.3mf`
  4 (CoverDeck + BlkBand4–5Cover + BlkCollarCover). Assign every `Blk*` object to the black PLA filament.
  Exported with the other bodies hidden (export takes visible bodies only).
- **Filament:** silver = GIANTARM Silk Metallic Silver PLA 1.75 (on hand, bought 2023; the nozzle bell's).
  Black must be PLA too: PETG does not fuse to PLA. Silk PLA has weaker layer adhesion, so **print the
  30 mm channel + cover coupon first** and check the snap (`docs/todo.md`).
- **Covers still come off (checked 2026-12-15 from body boxes):** every black piece printed with the
  channel stays outside the opening (leg 1 opening x −116.9 → −111.7: BandIn ≤ −116.9, BandOut and
  BlkBracket ≥ −111.7; leg 2 opening z −14.7 → −8.5: BandIn ≥ −8.5, BandOut and BlkCollar ≤ −14.7), and every
  piece printed with a cover sits inside the opening with 0.2 a side (BandCover x −116.7 → −111.9 /
  z −14.5 → −8.7), so it leaves with the cover. Snap engagement unchanged. Only the silk PLA's
  stiffness is unproven: that is what the coupon tests.
- **Snap coupon** `out/launch-raceway-coupon.3mf` (`tools/raceway_coupon.py`, needs trimesh + manifold3d):
  30 mm of leg 1 (z −99 → −69, band 1) and of leg 2 (x −103 → −73, band 4, the 0.9 wall), channel + cover
  each, cut from the three print files and turned to print position: (x, y, z) → (x, z, −y), channel's flat top
  on the bed, cover's inner face on the bed. Volumes: L1 channel 1549, cover 220; L2 channel 1388, cover 261.
  The full raceway 3MFs are in Fusion's Y-up frame like the other exports: lay them flat in the slicer.
- **Whole-raceway plate** `out/launch-raceway-plate.3mf` (`tools/raceway_plate.py`): the three print
  files turned to print position the same way and laid side by side, 8 mm apart (217.9 × 121.6 × 11.9).
  **Bambu project** `out/launch-raceway-plate-h2d.3mf` (Dover H2D, 0.20 Standard, Textured PEI): one object,
  21 parts, the 18 `Blk*` on filament 1 (black, left nozzle), RacewayChannel/CoverGantry/CoverDeck on
  filament 3 (silver, right nozzle). Made by saving the imported plate from Bambu Studio and setting
  `extruder` to 3 on those three parts in `Metadata/model_settings.config`: the part filament menu would
  not apply from the object list. Sliced 1 h 12 m, 19.9 g. **Printed 2026-12-15 night at SLN** (`docs/todo.md`).
  Raised band pieces (`BlkBand4In`/`5In` from z 8.0) rest on the channel wall: 71 % of their underside is
  on the channel, the rest on the band itself.
- Render: `out/launch-raceway-hose.png`.


## CRT LAUNCH button (Launch Button v27, Assy v65, 2026-12-16)

Replaces the Fayelume 24 mm button (dropped for terrible quality, Scott 12-16). Green-screen "CRT" from the 1968 Mission Control console photo
Scott picked (S68-55742). All in the Launch Button doc; the slope face's sketch frame is the reference:
origin (0, 67.28, −144.27), sketch x = (0, −0.906, −0.423) (more negative = higher up the slope),
sketch y = world −x, normal (0, 0.423, −0.906) outward; "w" below = offset along that normal, 0 = outer face.
Sizes are given along the slope (u, sketch x) × across (v, sketch y).

**v24 widened the screen (Scott 12-16: "the crt could be wider and the bezel narrower")**: faceplate outside
unchanged, its window 20 × 22 → **24 × 31**, so the black bezel is 6.8 / 5.3 wide instead of 8.8 / 9.8. Before
building, a temporary slab envelope over the full 2 mm travel was checked for interference: it touched only
the console wall ring the wider opening removes (0.578 cm³ = exactly that ring), nothing else. The 31 wide slab
clears the pillar by ~0.57 at its clipped corners; going wider means notching the slab round the pillar.
**v25 rounded the screen's corners** (Scott 12-16): nose corners r2.7, faceplate window corners r3, so the
0.3 gap stays even all round. Only the visible parts were rounded; the slab and console opening stay clipped.
Screen to window gap 0.3 a side (Scott 12-16: good). If it rubs, file the faceplate window, never the
screen: the clear PETG edges are what shows, the window's inner wall is not.

- **Console:** bezel recess 38 × 42 × 1.5 (2.0 of the 3.5 wall left); window cut through, 28.4 × 35 with 3.4 corner clips (Extrude19; the v23 24.4 × 26 cut is still in the
  timeline, inside it), centre
  sketch (−27.27, 145.8) = world x −145.8; 4 × Ø2.4 screw holes at sketch (−11.97 / −42.57, 128 / 163.6).
  **Pillar** Ø6.5 at (−11.97, 128) from w −3.4 to −13.4 bridging the wall to the gantry mount pad, with a
  Ø3.2 × 4 bore for an M2 × 3.0 insert, pressed from outside before the faceplate goes on.
- **CrtFaceplate** (black): 37.6 × 41.6 × 2 (w −1.5 → +0.5, 0.5 proud), window 24 × 31 (FpWindowWide cut) with r3 corners, 4 × Ø2.4.
- **CrtScreen** (clear PETG, tile 2 diffuser recipe, black mask on the front): nose 23.4 × 30.4 with r2.7 corners to w +2.5
  (2 proud of the faceplate, 0.3 a side in its window), slab 27.6 × 34.2 with 3.2 corner clips, 4 thick
  (w −1.5 → −5.5), behind the faceplate (the hard stop outward; 1.8 / 1.6 of ledge), clips clear the pillar, switch tab on the low side, **2 guide pins Ø3.6** at sketch y 134.0 / 157.6 from w −5.5 to −19.
- **CrtCarrier** (black): plate 39.9 × 41 at w −16 → −18 with pin holes Ø4.0, 4 LED holes Ø5.1 for the green
  5 mm LEDs (#762) at ±5 along × ±8 across (±6 across before v24; 0.56 from an LED flange to a stop post), 3 bosses Ø6.5 with Ø3.2 insert bores (#855), 4 stop posts Ø4 topped at w −7.5 (the screen
  slab lands on them: the toddler load goes into the carrier, never the switch), switch mount plate on the
  low side. **Notched** over sketch x −5.5 → −33, y < 131.3 so it clears the gantry mount pad.
- **CrtSwitchPlaceholder:** #747 roller-lever microswitch body 6.4 × 19.8 × 10.2 + roller, a guess until
  measured. **Mismatch found 12-16:** 19.8 × 6.4 × 10.2 is the SS-5 size, i.e. #748 (Taiss SS-5GL2, 5 A), not
  #747, which InvenTree calls sub-miniature mouse-switch size (smaller). Both are in SLN B3-R1C6. The screen's
  tab position (already in the 12-16 test print) depends on which switch it is and where its roller sits.
  **#747 confirmed as the switch (Scott, photo 12-16, now the part's image in InvenTree):** marked 1A 125V AC,
  C / NO / NC pins, 2 through mounting holes, long lever pivoting at the C end with the roller above the body
  near the NC end. Its proportions (hole spacing half the body length) match the common 12.8 × 6.5 × 5.8
  sub-miniature with Ø2.3 holes 6.5 apart; the photo's scale is not good enough to size it. Caliper it before remodeling.
  **Design switches to #748 (Scott 12-16: bigger, better click).** Photo 12-16: black body, red roller, pins NC / NO / C,
  lever pivots at the C end, roller over the NC end ~1 mm in from it and ~8 above the body top. Proportions match
  the standard SS-5: 19.8 × 10.2 × 6.4, 2 holes ~9.5 apart (the mat scale reads ~12 % large on both photos, so
  ratios only). The placeholder is already this size; still to check: its roller end and height vs the photo.
  **Mounting holes measured Ø0.097" = 2.46 mm (Scott, 12-16):** M2 screws (M2.5 will not pass), into M2 inserts in the carrier. Outer edges ~12 apart (Scott) = **centres 9.5**.
  **Placeholder checked against #748 (12-16): wrong actuator.** Its box is right (6.4 along the slope × 19.8 across
  × 10.2 deep, sketch SwBody x −40.77…−47.17, y 135.9…155.7), but the "roller" is a 2 × 3 × 2 nub at the body's
  centre (y 144.3…147.3) standing 2 above it, like a plunger. The real roller sits at one end (~1 in from the NC
  end, ~9 off centre across) with its centre ~8 above the body. So the screen's tab, aimed at the centre nub,
  misses the roller, and the body would sit ~8 too close. Fix: model body + lever + roller, put the roller under
  the tab, move the body back; needs the caliper roller height and the travel to the click.
  **Measured (Scott 12-16): roller top 19.5 above the case bottom at rest** = 9.3 above the 10.2 body top. **Clicks at 17.5** (2.0 of roller travel). The screen
  travels 2.0 to its stop posts, so the tab must start pressed on the roller (~0.5 preload) to click with margin
  before the posts land. **Bottoms out at 15.2** (4.3 total travel). Plan: tab meets the roller 0.5 down (19.0 above
  the case bottom) at rest; clicks after 1.5 of press (17.5); stop posts land at 2.0 (17.0), still 1.8 above
  bottom-out. #748 numbers: body 19.8 × 10.2 × 6.4, holes Ø2.46 at 9.5, roller top 19.5 / 17.5 click / 15.2 bottom. The screen's tab presses the roller.
  **Remodeled for #748, Launch Button v26 + Assy v64 (2026-12-16):** the stand-in (now component
  `Switch748Placeholder`) is the 19.8 × 10.2 × 6.4 body at w −14.3 → −24.5 plus lever and a 3 × 4.8 roller block, drawn
  pressed 0.5 by the screen tab (roller top at w −5.5). The screen's tab moved over the roller:
  ScrBody tab now x −39.07 → −46.0, y 149.3 → 155.3 (was y 142.8 → 148.8). Travel as planned: click after 1.5,
  posts land at 2.0, 1.8 short of bottom-out. **Carrier switch wall** thickened to 4 mm (x −47.17 → −51.17,
  w −10 → −24.5, CarSwWall/Extrude8; started at w −6 it cut 0.6 into the console's back wall, so the top 4 mm
  stay 2 thick) with **2 × Ø3.2 × 3.5 M2 insert holes** from the switch side at y 141.05 / 150.55 (9.5 apart),
  w −19.4. **Hole height on #748 measured 12-16 (Scott: pin in the hole, 4.0 from the case bottom to the top of the pin): centre 2.77 above the case bottom; holes moved there in Launch Button v29 + Assy v67** (were mid-body 5.1, a guess). Only ~1.2 of wall is left between each Ø3.2 insert hole and the wall end: watch for bulging when the inserts go in. **Screw access BLOCKED (found 12-16, Scott asked):** a Ø3.8 path (M2 head) along each screw axis, out from the switch, runs into the carrier itself (~11 mm of it on each line; even the 2 mm head space overlaps on one hole), so the screws cannot be placed or driven once the switch is in. The carrier is NOT printable as is; switch mount to be redesigned.
  **Fixed with a separate switch bracket, Launch Button v30 + Assy v68 (12-16, Scott chose "Separate bracket"):** the carrier's switch wall is cut away (0.2 clearance) and replaced by a black printed `SwitchBracket` (`cad/out/crt-switch-bracket.3mf`): the old wall shape plus two tabs that sit on the back face of the carrier plate. **The switch has no screws:** two printed Ø2.3 × 6.2 pegs on the bracket go into the #748's Ø2.46 holes, and once installed the strip tray box (0.37 away) traps the switch on them. The bracket bolts to the carrier with **2 × M2 × 6 from the screen side** through Ø2.4 plate holes into M2 inserts (Ø3.2 × 3.5) in the tabs, at x −159.9 / −131.7 (tabs widened 1 mm outward to leave 1.5 of wall round each insert). **Assembly, all on the bench:** switch onto the pegs, bracket + switch into the carrier from behind (it slides through the plate opening and the new notch), 2 screws from the front, then the carrier into the console. Clearances: screw holes 11 mm from the screen, 5.4 from the console. Interference: none with the console, screen, faceplate, backlight or switch; a 0.1 mm³ bracket/carrier contact was not located (below print resolution). The switch placeholder now has its Ø2.46 holes. Old switch screws (2 × M2 into carrier inserts) are gone. **Launch Button v31 + Assy v69 (12-16):** the Ø2.4 plate holes broke out the wing edge by 0.3, so Scott extended both wings 2 mm (OffsetFaces1) and `BrkScrewSlots` cuts 2.4-wide through slots along the screen's up axis, centers ±0.5 from the old hole (1.2 wall to the new edge); interference unchanged (the 0.2 mm³ bracket/carrier contact only). `crt-carrier.3mf` re-exported. **Launch Button v32 + Assy v70 (12-16):** the real #748 lever arm is longer than the placeholder's, so the screen's switch tab was stretched 3 mm toward the lens end (OffsetFaces on its −x face; tab now x −158.3 to −149.3); interference unchanged. `crt-screen.3mf` re-exported; `crt-screen-h2d.3mf` (sliced plate) is stale. **Launch Button v33 + Assy v71 (12-16):** both guide posts 3 mm longer at the back end (Scott, more spring guidance; OffsetFaces2 on the two Ø5.6 post ends). Checked clear at rest and with the posts a further 2.5 longer as a stand-in for the 2.0 press travel (test features removed before saving). `crt-screen.3mf` re-exported. **Launch Button v34 + Assy v72 (12-16):** the carrier's two bracket-screw slots are opened through the wing edge (Scott: closed slots don't suit the assembly order; `BrkSlotOpen` sketch + Extrude18, 2.4 wide cut from the slot to past the edge); interference unchanged. `crt-carrier.3mf` re-exported.
- **Springs:** 2 × the **7.14 OD × 12.7 free** spring from the L2-D3 "200PC Spring Assortment" (20 sizes, 10 of
  this one; lid photo 12-16; Scott: ID ~6; nothing in B2-R7C1 came close). Next size down in the kit if this one
  goes solid: 6.35 × 10.31, but it needs the rest gap cut to ~9 and thinner pins (its ID is ~5.3, under the Ø5.6 pins). Rate measured by Scott: **130–140 g at 3–4 mm** each = ~0.38 N/mm. Guide pins Ø3.6 → **Ø5.6**
  (ScrPins2), carrier bores Ø4.0 → **Ø6.0** (CarMods). Rest gap screen → carrier 10.5 (w −5.5 → −16): preload
  2.2 = ~0.8 N each, ~1.7 N for the pair; at the stops (2.0 in) 4.2 = ~1.6 N each, ~3.2 N pair. Compressed
  length at the stops 8.5: check the spring is not solid by then. A Ø7.2 spring envelope on both pins hit nothing
  (interference, stand-in deleted). Old plan (#1002, 4.8 OD) dropped: no stock spring near that size.
- **Why the 4th screw goes into the console:** the console's +x mount pad (x −130 → −124.3, holds the gantry
  nyloc pockets, cannot move) sat where the carrier's lower-right boss was. A straight install along the
  normal drags the pad through anything in front of it, so the carrier lost that corner and the screw lands
  in the pillar instead. Moving the CRT up the slope was not tried: the window is centred under LAUNCH.
- **Checks (v24, rerun v25):** interference among CrtScreen, Console, CrtCarrier, CrtSwitchPlaceholder, CrtFaceplate = 0.
  Volumes: faceplate 1604, screen 6838, carrier 4482, one lump each. The Assy pass below was not rerun for v24.
- **Checks (v23):** interference in the Launch Button doc = only the old PodDrillJig pairs (never fitted together).
  Assy v61: the one new pair is CrtScreen vs the Bell's nested, older copy of the Console (the Bell links the
  Launch Button only for the umbilical cut tools). Volumes: faceplate 2212, screen 4405, carrier 4482, one lump each.
- **Print files:** `out/crt-faceplate.3mf`, `out/crt-screen.3mf`, `out/crt-carrier.3mf` (exported by BODY:
  exporting the new occurrences wrote empty 3MFs, see TRAPS), `out/launch-console.3mf` re-exported (10 objects).
- **Screen test print (sent 2026-12-16 11:47, Dover H2D, Scott: "print the screen first as a test"):**
  `out/crt-screen-h2d.3mf`, a Bambu project made from `crt-screen.3mf`, laid nose face down: the whole 705 mm² front
  face (the 30.4 × 23.2 nose) on the smooth PEI plate (Bambu "High Temp Plate", glue stick), pins straight up,
  21.5 tall, no supports. Overhangs it has to bridge: the slab's 1.8 / 1.6 ledge at z 4 and the switch tab's
  underside (~6 × 2.7, a cantilever) at z 6.5. Clear PETG (PolyLite PETG profile, AMS A1, right nozzle),
  0.12 Fine, 2 walls, 7 top / 7 bottom layers (0.8), gyroid 15 % (tile 2 recipe); 179 layers, 29 m 25 s, 4.0 g.
  Elephant foot compensation left at the template's 0.15. Check: face clarity, the 0.3 gap in the window,
  the pins' roundness, the ledge and tab undersides. Built from the raceway's H2D project settings by script,
  sliced in the GUI (TRAPS: Bambu CLI).
  **Result (Scott, photo 12-16):** the face and pins came out fine. The shoulder ledge and the tab's underside
  printed unsupported and came out frothy, and the loose strands round the slab are that overhang falling
  (Scott: not ordinary stringing, so drying the PETG is not the fix). Both of those
  undersides do a job: the shoulder seats on the faceplate at rest, the tab presses the roller. Rough edges
  there would shift the rest position and could catch on return. **They need support** (Scott).
  **Green diffusion test (12-16, photo):** the screen laid on R1's bottom 3 WS2812B at pure green, cap 90 (a stand-in
  for the 4 × #762, which sit farther back in the carrier). The whole face glows evenly, with only two faint brighter
  patches over the LEDs. The gyroid's wavy diamond pattern and the face's fine crosshatch both show through.
  **Not the real geometry:** in that test the strip LEDs sat ~15 below the screen's back (Scott). In the model the
  #762 flanges rest on the carrier plate (w −16), so a standard 8.6-tall 5 mm LED puts its dome tip near w −8:
  ~2.5 behind the screen's back at rest, ~0.5 when pressed to the stops, ~10.5 behind the face. And #762 is a
  CLEAR lens (narrow beam), not a wide flat SMD. Expect four hot spots; the test above is the optimistic case.
  **Brightness (Scott, same rig):** 90 → 70 not visible, 30 clearly dimmer; **40 of 255 pure green is the starting
  point** ("a glow instead of a brightness"). Tune again in the real carrier. Proposed here, then **built in v27
  (below, Scott 12-16: "Go ahead")**.
- **v27 (Assy v65, 2026-12-16): strips instead of discrete LEDs** (Scott: one 4-LED strip, not 2 × 2, to save
  soldering; console and CRT on one data chain so each can run its own pattern). **CrtCarrier:** the 4 #762 holes
  filled (Extrude11); a box behind the plate (Extrude13) holds a **4-pixel WS2812B piece** (144/m, the flame's
  12 × 2.2 strip) in a 28.2 × 12.4 pocket with slots at both ends for the leads (Extrude14, sketch CarStripTray).
  **12-16: the pocket runs ~2 mm past the screen's bottom edge (screen 23.4 tall, 4 px = 27.8, centred 2 low), so Scott
  cuts the strip to 2–3 pixels; the pocket is left as is (Scott: "ready to print as is"). Turning it across was ruled out:
  the guide posts leave ~17 mm between them.**
  The strip lies ~15 behind the screen's back, the distance of the good bench test, centred 2 off the screen centre.
  **Backlight hood (Body2), v27 (superseded by v38 below):** sloped roof filled flat at z −131 (Extrude8; the Fayelume thread it dodged is gone),
  cavity re-cut with a 1.2 top (Extrude9), an 8 × 39.8 window in the top (Extrude10) for a **6-pixel strip lying
  face down over the letters** (**cut to 5 pixels, Scott 2026-12-17**: 5 at 144/m is ~34.7 long in the 39.8 window, ~2.5 spare
  each end; window and notches unchanged), and both end walls notched 2 × 8, 2.2 deep for its leads (Extrude12, sketch
  BlStripEnds). The 3 × #760 pockets are no longer used. **Room above the hood is tight:** a dummy strip on the
  window ledges cleared the console at 1.2 tall but hit it at 2.2 (0.0115 cm³) at the back corner (x −125.9,
  y 67.8). The real strip is 2.2 thick but sits partly down in the window; check it at the dry fit, and sand
  the strip's back corner side of the hood top if it binds. Interference in the Launch Button doc after v27: only the old
  PodDrillJig vs Console pair. Files: `out/crt-carrier.3mf`, `out/launch-backlight.3mf` (both exported by body
  after unhiding; see TRAPS). Data chain: carrier board D1 → U1 gate D → R2 330R → J7.2 → CRT strip (2–3, was 4) →
  LAUNCH strip (6, cut to 5); +5 V and GND from J7.3/J7.4.
  **Backlight hood closed at the back, Launch Button v38 (2026-12-17, Scott "Redesign the hood"):** the v27 hood
  was open to the console behind the strip, so any gap round a strip lying in the window would leak light, and
  a strip caught only on two ledges would work loose. Now the strip sticks **by its own tape to the inside face
  of a solid back wall**, LEDs facing the letters. Box x −166.9..−124.7, y 55.0..69.0, z −139.5..−131
  (Extrude14, sketch HoodV37Outer), open on the letter side; cavity 39.8 × 12.4 (for the 12-wide strip), back
  wall 1.2, top and bottom walls 0.8, end walls 1.2 (Extrude15, HoodV37Cavity). **Wire bays** (Extrude17,
  HoodV37WireBays): both back corners cut open 4.05 wide × 12.4 tall and 4.5 deep (z −131..−135.5), through the
  end walls, so the solid back runs x −163.15..−128.45 = 34.7, exactly the 5-pixel strip; its end pads sit at
  the bay edge and the leads leave the pads straight back and arc out into the console without being bent at
  the pad (Scott: the wires are stiff and the pads delicate). Light out of the bays gets hot glue or caulk
  (Scott). Hook notch re-cut in the bottom wall (Extrude16, HoodV37HookNotch, z −137.1..−139.7, 33 wide).
  The v27 window and end notches (Extrude10, Extrude12) are suppressed. The whole hood sits 0.4 lower than
  v27 at the top: the first build (top at 69.4) touched the console (0.0003 cm³), so everything moved down
  0.4 (sketch moves, same features). Checks: 1 body, 1 lump, 1145.9 mm³; interference none for the hood;
  1.55 to the CRT carrier (unchanged), 0.3 to the bottom cover's hook leg; back face 430.3 mm² = 34.7 × 12.4
  (no hole in it). `out/launch-backlight.3mf` re-exported by body (40 vertices, bbox matches); view
  `out/backlight-hood-v38-back.png`. Print back wall down, no supports. **Assy v77 (2026-12-17) links Launch
  Button v39** (was v36). Interference, button parts vs Deck, Bell, Flame, Charger Boss, Top Bracket, Toniebox:
  only Bell vs UmbilicalMod 5.48 cm³ (= the +5476 mm³ pad tool bodies joined into the Bell, by design),
  PodDrillJig vs Console 3.55 cm³ (never fitted together), CrtCarrier vs SwitchBracket 0.0002 cm³ (touch).
  Open: the LEDs are now on the back wall, about 5 mm from the letters' back face (strip 2.2 thick), so
  check for hot spots at the dry fit.
- Renders: `out/crt-button-iso.png` (outside), `out/crt-button-face.png` (straight at the screen),
  `out/crt-button-inside.png` (carrier, console hidden).
- **Open:** spring solid length, the carrier's real install path past the pad (dry fit), hot spots from the backlight strip on the hood's back wall (v38, dry fit). The 12-16 screen test print predates v26 (tab moved, pins Ø5.6): reprint **with supports under the shoulder ledge and the tab**, re-sliced from the new `crt-screen.3mf` (copied to Downloads as `crt-screen-v26.3mf` 12-16 for Scott to open). The
  photo's side handles are skipped: too small at this scale (Scott 12-16).
