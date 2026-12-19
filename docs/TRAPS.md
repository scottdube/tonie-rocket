# Traps

Surprises and corrections, written the turn they were learned.

## DMA45-4: the 3.0 on the drawing is the front ring, not the flange (2026-12-18)

Scott, holding the speaker, saw that the Bell Floor seat cannot work: part of the driver stands
BELOW (in front of) its own mounting flange. The placeholder `SpeakerDMA45` read the drawing's 3.0
as the flange thickness (frame 46 × 46 × 3, y −25.5..−22.5, nothing in front). Dayton's spec sheet
(`daytonaudio.com/images/resources/295-580--dayton-audio-dma45-4-specification-sheet.pdf`; curl
gets an HTML stub, open it in Chrome) dimensions **3.0 from the flange's front face to the front of
a rounded ring round the cone, Ø ~41 at its base** (scaled off the drawing; Scott measured **Ø36**
the same day, so scaling a catalogue drawing was 5 mm off: measure), and 26.1 behind.
Holes 4 × Ø3.3 on a 35.5 square (Ø50.2 circle), frame 46 × 46. Seated flange-down in the 1.5 pocket,
the ring needs 3.0 below y −25.5, i.e. to −28.5: 1.5 mm through the floor's bottom face and into
the grille. Fix (Scott, 12-18): a raised collar, Bell Floor v4 (`cad/README.md`, BellFloor). Lesson: on a speaker drawing, find which face
each depth dimension starts from before modelling the frame.

## Fusion reference-copy trap, third time: Bell Floor (2026-12-18)

The Bell Floor collar was built in a copy the Assy had loaded (the v2 copy, not the v1 one), every
feature verified, and `doc_save` made no version ("still modified"); `doc_close` on it failed too. It
stays in the session modified: **never save it.** Redone in a `doc_open(lineage,
force_api_open=true)` copy, which saved v3 and v4. The rule above still holds and was skipped: before
the first edit to a linked part doc, open it top-level with force_api_open and prove a save, even when
`doc_get` shows a copy on the latest version that reads saved.

## Milled carrier: the silk IS lasered, so silk DRC matters (2026-12-17)

I told Scott a milled board prints no silk. Wrong: he lasers F.Silkscreen onto the fiberglass
(component) side almost every time, on the F1 Ultra fiber or the P2S CO2 (settings in
`~/code/docs/laser/README.md`; file from `kicad/make_carrier_silk.py`). So a label on a pad or across
another outline comes out broken on the real board. The carrier had six such clashes from before
2026-12-17 (J9 SWITCH across U1, U1's ref on R11, J7/J8 pin labels on R1, R4 and C3 pads);
`gen_pcb_mill.py` `fix_silk_text` now moves every clashing text with KiCad's own shapes, and DRC
must show 0 silk_overlap and no text in silk_over_copper.

## Fusion: a re-import can land in the Assy's reference copy (2026-12-17)

With the Assy open, three `Tonie Rocket Carrier Board` documents were open: the top-level one and
two reference copies the Assy had loaded (one still on v2). `doc_activate` by URN picked a v2
reference copy, the STEP import went into it, and the save failed ("still modified", no new
version); `doc_close` refused it while the Assy referenced it. Fix: `doc_get`, pick the copy whose
`version_number` is the latest and that reads saved, and pass its **session handle** to every
call (`doc_activate`, `expect_document`).

## gen_pcb_mill.py: one module, one namespace (2026-12-17)

Adding `PAD_GAP = 0.25` (silk to pad) near the end of the file replaced the pad grower's
`PAD_GAP = 1.0` (copper between pads) defined above it, because Python reads the module-level
name when `grow_pads` runs. Pads shrank and DRC grew 10 copper clearance violations. Renamed to
`SILK_PAD_GAP`. After any generator edit, compare pads or the B.Cu Gerber against the job's input,
not just the silk.

## Milled boards: a removed pour island is copper, not bare board (2026-12-17)

KiCad's zone island removal (ALWAYS) deletes pour pieces cut off from their net. On a JLCPCB board
that leaves bare FR4; on a milled board it leaves the blank's copper with no isolation pass round it.
The carrier had 13 pcbmill sliver FAILs from it (156, 39, 14, 10 mm² fields beside pads). Milled
boards keep their islands (NEVER): they float, but the V-bit outlines them like any other copper.

## CAM: a "valid" toolpath can still skip holes (2026-12-10)

The plasma 2D Profile ops held **hand-picked contours** from before the flame holes and the
Ø12 wire hole were cut. Regenerating reported both ops valid with no warnings, yet the flame
M4 holes and the Ø12 had no toolpath. Only a top-view screenshot with the flame hidden showed it.
Fix: select by **face + loop type** (inner loops / outer loop) so new holes join on regenerate.
Check after any hole change: screenshot each op isolated, flame hidden, and count the loops
(`cam_select_geometry` reports `curve_paths`: 25 inner, 1 outer as of Fusion v12).

## Edge flange direction follows the edge you pick (2026-12-10)

Making the TopBracket legs (fusion-essentials `sheet_create_flange`, outer height 14): flanges on
the base's **wall-side** edges (z 14) went **away from the plate** (bbox z to 26.1), with
`start_edge` and with `tangent_to_side` alike. Picking the **plate-side** edges (z 12.1) with
`tangent_to_side` put the legs where wanted (bbox z 0–14). Read the bbox after every flange;
`created: true` says nothing about which way it went.

## A component can't be moved to another sheet-metal rule from the MCP (2026-12-11)
Deck and Shelf share rule "Steel (mm)" (Deck was made as a copy of Shelf). fusion-essentials can
copy and edit rules but has no way to change a component's active rule (the API property
Component.activeSheetMetalRule is writable, but script exec is off), and the flange definition
is unreadable to it. So a gauge change on one of them changes both. Fix = in the Fusion browser,
right-click the component's sheet-metal rule entry > Change Rule (or the API property).
The rule "Steel 14ga deck" (1.9 mm) was created for the deck, unattached until that's done.

## A flat pattern built inside a since-removed occurrence goes stale for good (2026-12-11)

The Shelf flat pattern was made while Shelf:1 existed; Shelf:1 was later removed
(timeline "RemoveInstance-Shelf:1"). From then on every Shelf:N showed a warning on its
Flat Pattern, the API read `has_flat_pattern: null`, and DXF export said "no readable flat
pattern". **Update Flat Pattern does not fix it.** Fix: right-click the Flat Pattern in the
browser → Delete (the MCP can't: a flat pattern isn't a timeline feature, and a background
Delete key is ignored), then `sheet_create_flat_pattern` on the floor's underside face.
The rebuilt flat matched the hand-made ezdxf DXF to 0.01 mm. The Deck's blue flat-pattern
icon is its normal icon, not a warning (its menu offers no Update).

## `model_revolve axis: "line:N"` counts lines only, in draw order (2026-12-11)
Splines don't count, and a closed_path's segments come first. The first bell revolve went
around the profile's top line, not its x = 0 line: bbox y 3–157, 1208 cm³. Read the ids back
with `find_geometry kind=sketch_line` before revolving; `model_edit_feature` action "axis"
fixes it in place. Also: `target_bodies` takes the qualified name ("Bell:1:Body1"), and
for a join you omit it (join with `target_bodies` errors).

## A sketch on a face picks up the face's edges, so `profile_index: "all"` cuts them too (2026-12-11)
A 16 mm rectangle sketched on the flame tab's top face gave 5 profiles (the face's own
outline is linked into the sketch). "all" cut the whole tab top down 10 mm. Read
`sketch_get` profiles (area + centroid) and pass only the ones inside your shape. A
plane sketch (xy/xz/yz) has no linked edges, so "all" is safe there. Also: sketch_create
puts the sketch in the ACTIVE component, not the face's: activate the owner first.

## `model_hole` on another component's face needs `target_bodies` (2026-12-11)
A hole placed on the Deck's face while root (or another component) was active failed with
NO_TARGET_BODY. Pass `target_bodies: ["Deck:1:Body1"]` (qualified name). Same for cutting the
Toniebox placeholder.

## The interference check doesn't see screws (2026-12-11)
Bell vs deck read clean, but the deck screw at (0, 69) (front of the deck flange into the stud)
would have hit the bell's umbilical block: no screw is modeled. After any part that sits against
another, list the fasteners through that face by hand (README plate holes) and check each one.

## Making the bell bigger (2026-12-11, Fusion v24–v25)

- **Scaling a Bezier bell profile can put a waist in it.** Throat 55 / exit 68–70 with the
  handles scaled in proportion pinched the wall in partway down. Check the profile is monotone
  (radius only grows going down) in `bell_profile.py` before touching Fusion.
- **Reshape a revolve in place, don't rebuild it:** `sketch_move` on the profile's points, then
  compare the profile area with the Python number. Every downstream feature survived.
- **`sketch_move scale_factor` about the origin scales a circle's radius too.** Moving the floor
  inserts from r 57 to r 63 by scaling made them Ø4.42; scale each circle back by the inverse
  about its own new centre.
- **WireGroove and Bosses are sketches in the ROOT component on Flame faces**, while their
  extrudes belong to Flame. After moving Flame:1, `sketch_get` still reported their pre-move
  numbers; `find_geometry` on the resulting faces is the only trustworthy read.
- **Moving an extrude's start plane** (`model_edit_extrude action:start`) puts warnings on the
  cuts that depended on its faces; they clear once those cuts are moved too. Don't undo on the
  first warning.

## Fusion flat-pattern DXFs store their holes mirrored (2026-12-11)
`design_export` dxf_flat_pattern writes every CIRCLE with extrusion (0,0,-1), so the stored
centre x is the negative of the real one (deck: Ø53 at stored x −117, really +117; the outline runs
−75..309, so read naively every hole sits off the part). Full CAD readers apply the extrusion; a
CAM importer that ignores it mirrors the holes. Found while building the gantry coupon, after
deck-gantry-flat.dxf had already been called PASS on hole counts alone. The plate DXF (face
export) was already +Z. Fix: `cad/fix_dxf_ocs.py` on every flat DXF after export, then check each
hole lies inside the outline (counts and sizes are not enough).

## Deleting a Hole feature's sketch points doesn't remove its holes (2026-12-11)
The Hole keeps cutting the old points until a recompute, then drops to a warning. Delete the Hole
feature and make a new one. Deleting a sketch circle used by an extrude cut does drop that hole.

## "No supports" was checked on the walls, not on the lid face (2026-12-12)
The spec said all three printed parts need no supports. The bell's walls do pass lid-down (outer
wall 42° max, bands and floor bosses 45°), but the **Ø64.6 × 3 charger-boss recess in the lid face**
was never looked at in print orientation: the recess opens to the bed, so the 2 mm of plate left
over it (y 75–77, between the Ø12 hole and r 32.3) prints as a 64.6 mm bridge. Scott caught it by
asking. Check every face that points at the bed side, not only the revolved profile.

## Inserting an xref can leave the SOURCE doc active (2026-12-12)

`doc_insert_occurrence` of "Tonie Rocket" into the new "Tonie Rocket Launch Button" doc left the
source doc (which had Scott's unsaved edits) as the active document. The next `sketch_create`
landed in the MAIN doc (a stray sketch "PodFlat", deleted at once). Every write after an insert
must carry `expect_document` with the target doc's handle/URN, so a switch is refused, not obeyed.

## Launch-button v1 rejected (2026-12-12)

- Pod: a round booster-shaped pod was built; Scott wants a **console** look, with the button where
  the screen would be and LAUNCH lettering below it.
- Raceway: v1 was open on the top against the deck. Scott: that can't be reached once it's
  mounted, and it didn't visibly connect to the umbilical. It must be **open to the bottom with a
  snap-in cover**. Both kept in the Fusion doc history (v1 save), not used.

## On-face sketch: profile "all" includes the face outline (2026-12-12)

A sketch made on a body face carries the face's own outline as a profile. Extruding
`profile_index: "all"` to cut the console's screen bezel took that region too and recessed the
whole sloped face (3641 mm³ removed, 2394 expected). Pick explicit profile indices on an on-face
sketch and check the removed volume against the hand number.

## Sketch text can't be moved with sketch_move (2026-12-12)

`sketch_move` refuses "text:0". Resize with `sketch_set_text` (it needs `text` even when only the
height changes), extrude the letters, then place them with `model_move` on the letter bodies.
Joining the letters into one body does nothing (they don't touch); leave them as separate bodies.

## Interference volume short? Look for existing voids (2026-12-12)

The umbilical wire tunnel overlapped the bell by 1.53 cm³ against ~2.05 expected. The gap was the
bell's Ø16 × 8 deck-screw pocket at (0, 69), already empty; the tunnel passes through it (closed
by the plate behind). Read the part's feature list before trusting a hand estimate.

## Linked insert refused as circular after the xref was already deleted (2026-12-12)

Deleting the main-doc xref from the Launch Button doc and saving was not enough: inserting it back
into the main doc failed with "if you undo or redo recent actions ... it will create a circular
reference". The undo history and a loaded copy of the main doc (v31, no tab, flagged modified)
still held the old link. Closing the Launch Button doc dropped both and the insert went through;
the main doc did not need closing.

## Deleting the only curve of an extrude's sketch breaks the extrude (2026-12-12)

BellFloor Extrude2 cut a Ø40.6 pocket from sketch SpeakerPocket. Drawing a square there and
deleting the circle left Extrude2 with no profile; `model_edit_extrude action=profile` then
refused ("The feature's profile is unreadable"). Deleting the feature and making a new cut with the
same start offset (−25.5) and depth (1.5) worked; the pocket floor area (1952.4 mm², square minus
the 31 grille holes) matched the hand number. To swap a profile, add the new curves first, repoint
the feature, then delete the old curve, or rebuild the cut.

## A sketch on another component's face goes into the ACTIVE component (2026-12-12)

`sketch_create on_face` with root active put the console's CoverBosses sketch in root, not in the
Console component the face belongs to. Activate the component first.

## Fillet tangent chain takes more edges than intended (2026-12-12)

Filleting the cover's bottom front edge with tangent chain rounded all 7 bottom edges, including
the gantry-side one meant to stay square (it is hidden against the steel, so it was kept). Pick
edges one by one when an edge must stay sharp.

## Generated KiCad schematic: rotated parts pass ERC with swapped pins (2026-12-12)

In `kicad/gen_sch.py` the first rotation transform for rot 90 was the wrong sign. Every rotated
resistor and the fuse came out with pin 1 and pin 2 swapped. ERC still read 0 errors, because
labels at the swapped ends are still connected. Only comparing KiCad's exported netlist against
the intent (`kicad/check_netlist.py`) caught it. For KiCad 10, (at x y 90) maps symbol pin
(px, py) to sheet offset (-py, -px). Always run the netlist check after a generator change.

## Backlit letters: full-depth white PLA blocks the light, sparse red PLA glows (2026-12-12)

The LAUNCH mockup front has white letters cut through the full 3.5 mm wall, set in a red wall at
default infill. Lit from behind, the white letters stayed nearly dark while the red wall glowed. White
PLA a few mm thick is close to opaque. A sparse-infill wall is a light pipe. For backlit lettering,
use a thin white skin (well under 1.5 mm) with an open pocket behind it, and a dense or solid surround.

## KiCad PCB scripting: four things that cost a run each (2026-12-12)

Found while generating `kicad/carrier/carrier.kicad_pcb` with `gen_pcb.py` (KiCad 10.0.3):
- `pcbnew.SaveBoard` REWRITES the `.kicad_pro` next to the board: it adds the board design
  settings and leaves only the Default net class. Net classes have to be added to the JSON
  after the save (`gen_pcb.py` `net_classes()`).
- A rule-area keepout with "no pads" set flags the NPTH mounting hole that sits inside it
  (`items_not_allowed`). Hole keepouts must allow pads and forbid tracks, vias and zone fill.
- A GND zone outline drawn past the board edge (r 48.5 on a Ø96 board) gave 2
  `copper_edge_clearance` errors at the outline after a scripted fill. Outline at r 47.5: clean.
- `kicad-cli pcb drc --schematic-parity` run on a board copied to a folder WITHOUT the
  `.kicad_sch` says nothing about parity at all: no error, no "0 issues" line. In the project
  folder it found 32: library footprints carry Datasheet "" and MountingHole/SolderJumper are
  `exclude_from_bom`, while the generated symbols have "~" and `in_bom yes`. Run DRC in the
  project folder, and look for the "schematic parity issues" line.

## Bambu elephant foot compensation SUSPECTED of opening a gap at a face-down two-colour face (2026-12-12)
Default 0.15 mm shrinks layer 1 of every object. Printed face down, layer 1 is the visible face, so the red and each
white letter both pull back from their shared edge: light shone straight through the outlines of the LAUNCH coupon.
Set it to 0 for inlaid multi-colour faces.
**Correction 2026-12-12:** the black-core coupon printed at 0.15 and its edges looked tight, so the outlines on the
thin-letter coupon were light through the red near the pockets, not (or not only) elephant foot. Cause of the gap
unestablished; 0 is still the safer setting. The same print had one opening at the foot of the A (light straight
through, Scott): elephant foot at that seam or under-extrusion, not settled. A Fusion 3MF carries no slicer settings: set it in Bambu Studio.

## Fusion tapered extrude fails on font outlines (2026-12-12)
A 45° outward taper cut from projected letter outlines (to chamfer pocket mouths) built on L but failed on U, C and A
("taper angle is too large" / "sweep could not create a valid body"), also at 30° and 0.5 mm. The font's fixed
splines and the A's small counter can't be offset that far. Pockets were left straight.

## Saving a linked doc that was never opened as a tab (2026-12-12)

- **A doc Fusion loaded only as another doc's reference can be edited through the API, but
  `doc_save` makes no version.** The Launch Button v8 was loaded in the background by the main doc
  (no tab; Scott saw only 3 docs open while doc_get listed 3 "Tonie Rocket Launch Button" copies:
  v5 modified, v6, v8). doc_activate on the v8 copy worked and every edit landed, but doc_save
  returned true and the cloud stayed at v8 with the doc still modified. Closing the main doc did
  NOT drop the background copies, and the save still failed with every other copy closed. What
  worked: close the edited copy (edits lost), `doc_open` the lineage URN with force_api_open, redo
  the edits, save (v9 test, v10 real). So open a linked doc top-level BEFORE editing it. The stale
  "modified" v5 copy was only the old link, with v5's exact timeline.
- **It happened again 2026-12-15** (binder sensor pod). The Launch Button was edited in the copy the
  Assy had loaded (no tab); every feature verified, then `doc_save` returned true with the cloud still
  at v10 and the doc modified. `doc_close` on that copy also failed ("still reads isValid=true"), so it
  stays in the session, modified, and must never be saved. `doc_open` of the lineage URN with
  force_api_open=true gave a separate top-level copy; save test v11, redo, v12. **Before the first edit
  to any linked part doc: `doc_open(lineage, force_api_open=true)`, then a no-op `doc_save` (or one
  feature then save) and check version_confirmed, before building anything long.**

## "Removed components are out of date" warning vs the API update (2026-12-12)

- Opening the main doc after Launch Button v10, Fusion warned: roll the marker before the earliest
  Remove feature (step 18, `RemoveInstance-Shelf:1`, an old shelf) and click Get All Latest. Through
  the API it was the other way round: with the marker rolled back before step 18, `doc_update_xref`
  failed (`InternalValidationError : res`), because the linked occurrence (step 133) wasn't computed.
  With the marker at the END it refreshed v8 → v10 cleanly, 143/143 healthy, Bell volume unchanged.
- The warning dialog is a snapshot taken when the doc opens: after the update it stayed up with the
  same text (Scott: "looks the same"). Close and reopen the doc to see the real state; on reopen it
  was gone and the corner ⚠ with it.

## Moving a local component to its own doc (2026-12-12, Flame)

- `doc_update_xref action=replace` refuses a LOCAL occurrence. Route: `doc_copy occurrence=` (copies
  in the component's local frame, history kept), then `doc_insert_occurrence remove_existing=` at the
  old occurrence's placement. Check box + body volumes against the local copy.
- Root sketches drawn on the component's faces (WireGroove, Bosses) get folded into a Base Feature in
  the copy, and stay behind in the main doc as warnings ("sketch plane is lost"): delete them there.
- A root cut that listed the component's body among its participants (Extrude5, the fifth-shelf plate
  holes) goes to warning "Body 1 missing". The tool can't edit participants or extent on a two-sided
  Through All cut; deleting it and cutting the same profiles again into the plate only worked (plate
  volume identical).
- The copy kept the source occurrence's HIDDEN state as its root light bulb: every export was ~1.7 KB
  (empty) and `view_set show` on the bodies left them invisible. Background clicks on the browser eye
  did not register either; it needs a real click.
- (2026-12-12, all parts) The hidden root does NOT matter in the Assy: `view_set show` on the inserted
  link occurrence makes it visible there. Only exports from the part doc itself need the real click.
- `doc_insert_occurrence remove_existing=` does NOT copy the old placement: the link lands at the
  origin. Re-place it with `assembly_move` (rotation first, then translation; the Shelf/Deck frame
  x→−X, y→−Z, z→−Y is rotate_x −90 then rotate_z 180) and **`assembly_capture_position` before the
  next insert**: an uncaptured move silently reverted to the origin when the next link was inserted.

## A wire channel's mouth must be as wide as the pads it feeds (2026-12-12)
Flame backer v3 had 3.6 mm wire channels running straight into the end of each 12 mm LED strip pocket.
The channel held the 3-wire bundle fine, but the strip's 5V / DIN / GND pads span its whole width, so
there was no way to fan the wires out and solder them (Scott caught it in the model). Fixed in v4 with a
10.6 mm solder bay at every strip end. Check the place a wire lands, not just the run it lies in.
- (2026-12-12) Placing a link through `doc_insert_occurrence` x/y/z holds without a capture (it
  survived the next insert); only `assembly_move` poses need capturing.
- A CombineFeature whose tool bodies came from a link that isn't in the doc can't be re-pointed:
  `model_edit_feature action=tools` refuses ("operand collection is empty"). Insert the link, move it
  ahead of the combine in the timeline, delete the combine and make it again; check the volume.
- A HoleFeature's participant bodies can't be edited through fusion-essentials, and in a doc whose
  root came in hidden (doc_copy) a new `model_hole` fails `InternalValidationError: logicalSelection`
  even with the body bulb on. A sketch circle + `model_extrude` cut with `target_bodies` works.

## One-sided carrier routing: what cost a run each (2026-12-12/13, `kicad/gen_pcb_mill.py`)
- **A 0 Ω resistor is rated by current, not by its wattage size.** I wrote (in chat only) that 0R links
  had to stay off the power nets "because a ¼ W part isn't rated for the flame's current". Scott caught
  it: with no resistance the limit is the lead and the film, typically ~2 A for the ¼ W axial size
  (≤ 50 mΩ). The EAONE kit (#605) has no datasheet, so 2 A is unverified. Power nets may take links.
- **Greedy grid routing of a bundle that fans between two rows: route the INNER line first.** The
  three I2S lines run from the XIAO front row (J5) round to the amp column (J6). Routed outermost first
  (LRC), the first track hugged the J5 row on its shortest path, BCLK had to go under the row and DIN
  was boxed in. Inner first (DIN, BCLK, LRC), each later track goes round the last: three clean
  parallel diagonals. The router's order is pinned for those (`PINNED`).
- **Ground left to the pour alone, or routed last, leaves islands** (18–25 unconnected). A fixed GND
  rail round the wall-side rim, outside the terminals (pads at r 42.4, rail at r 45.6), lets every
  terminal's GND pin tap it outward with no signal crossing; routing GND early made it worse (8–11 fails).
- **On a flipped (B.Cu) footprint the rotation sign runs the other way on screen.** Q1 (SOT-23 on the
  copper side) at −90° put the drain at the bottom; +90° put it at the top. Print the pads after placing.
- **Random route orders plateau.** 39 shuffled orders on one placement ranged from 4 to 17 unconnected;
  the remaining failures were placement (a part's courtyard on a terminal pad, a net whose pins sit in
  crossing order). Fix the order of the pins first (swap MCU pins: the ESP32-S3 routes I2S and GPIO
  anywhere; swap a terminal's pins), then search orders.
- **A line that has to cross a bundle gets a jumper at the crossing, not a new MCP pin.** AMP_SD
  had to cross the I2S bundle in every layout (on the MAX98357A, SD sits between DIN and
  GND/VIN). Moving it to D7 on the front row only moved the crossing: the track ran under the J5 row
  and walled J5.2/C2.2 off from ground. The fix was the board's unfitted 0R position (JP1), placed
  diagonally across the bundle under the XIAO.
- **A SOT-23's pin order is fixed; rotating it does not change which side a pin is on.** Q1's
  source (GND) and R3's GND end ended up in a pocket enclosed by LED_K, +5V and LED_GATE, and no
  rotation of Q1 helped (a mirror image would, but the part only comes one way). Swapping two pins
  on the terminal (J7 GND and LED−) fixed it. When a pocket won't route, look at the terminal's pin order.
- **A greedy router can put a track where a later net needs the only way out.** DIN took the short
  path under the centre hole and boxed in JP1 pad 2. `run_router` now adds a temporary blocker
  under the hole while the I2S nets route, then removes it.
- **KiCad DRC doesn't know a 0R link joins its pads**, so every link showed as unconnected. KiCad 10
  footprints can say `(jumper_pad_groups ("1" "2"))`. The Python API doesn't wrap that vector, so
  `gen_pcb_mill.py` writes it into the saved file (`mark_link_jumpers`).
- **The router's GND tree and the pour don't agree.** R12 joins two points the pour already joins
  (the DRC run before the jumper groups showed only R11 unconnected). Check which links the pour
  makes redundant before calling a link necessary.

## YouTube Studio editing (2026-12-13)

- **Hashtag autocomplete rewrites the last hashtag.** Typing `#BambuLab` then anything into the
  description accepted Studio's suggestion and saved `#bambulabx1c` (wrong printer). Press Escape
  after the last hashtag and read the box back before saving.
- **`scroll_to` + click on the off-screen Tags field left focus in the description**, so the tag list
  was typed onto the end of the description. Focus the Tags input by JS
  (`input[aria-label="Tags"]`.focus()) and check `document.activeElement` before typing.

## Module 3D models into KiCad and the STEP (2026-12-13, `kicad/gen_pcb_mill.py`)

- **kicad-cli hung forever, even `kicad-cli version`.** At start-up it reads every API plugin's
  icon; `~/Documents/KiCad/10.0/3rdparty/plugins/com_github_Steffen-W_impartGUI/icon.png` is an
  iCloud-evicted (dataless) file, the disk was 98 % full and iCloud never delivered it (`brctl
  download` returned 0, file stayed dataless). Found with `sample` (main thread in
  `API_PLUGIN_MANAGER::ReloadPlugins` → `fread`) and `lsof`. Workaround: run the CLI with
  `KICAD10_3RD_PARTY=<an empty folder>`. KiCad GUI may hang the same way at launch.
- **Read which end of a vendor model is which off a part you can identify, not off a box.** I took
  the XIAO's USB-C to be at model −X from one 4 × 3.5 × 11 solid; the receptacle is solid 588
  (8.94 wide, 7.3 deep, overhanging the PCB edge 1.5) at +X. The first export put the USB-C on the
  outside. A `kicad-cli pcb render` top view showed it at once; the models carry their silk
  (amp pin names, LM2596 IN±/OUT±), which is the real check of pin 1 and polarity.
- **KiCad applies 3D model angles negated, and offsets are in the footprint's 3D frame (Y up,
  before the footprint's own rotation).** `rotate (xyz -90 0 90)` = model +Y up, model +X → −Y.
  Worked out on the amp by exporting it alone and reading the hole positions back.
- **`fp.Models()` items are views into the list.** Setting `m_Filename` on one did nothing; holding
  them across `fp.Models().clear()` crashed the generator (wx assert, a 2 KB board left behind).
  Copy the fields into new `FP_3DMODEL`s.
- **The generator's pour fill is not KiCad's.** `ZONE_FILLER` in a bare `BOARD` never sees the
  project's `.kicad_dru` (one-spoke rule), so it removed islands KiCad keeps: 6 pieces vs 9 from a
  KiCad refill (the committed board had 7, from some earlier run). Same tracks, same DRC result.
  The flow now ends with `pcb drc --refill-zones --save-board`, so the saved pour is KiCad's.

## A tall part in front of a terminal's wire entry (2026-12-13, Scott, from the 3D preview)

- **J2 (Toniebox out) faced C4** (1000 µF, Ø10, about 13 tall) with the cap body 2 mm in front of the
  entry: no way to get a wire in. Neither the 2D layout nor DRC shows it (courtyards don't overlap);
  it showed the first time the board was looked at in 3D with every part modelled. Check each
  connector's wire path, insertion and screwdriver in 3D before calling a layout done.
- The rim terminals face out with about 12 mm from the fronts to the bell wall. I flagged that as
  probably impossible to wire; **Scott judged 11 mm "probably doable"**, so they stay. Not tried.

## The fuse spec forked and was "fixed" toward the wrong branch (2026-12-13)

The BOM and order list said a 2 A fuse; `carrier-board.md` said a 1.1 A PTC on the 9 V side
and listed the conflict as open. Scott bought from the order list (uxcell T2A slow-blow square
fuse, 12-12). On 12-13 Claude rewrote the order list to 1.1 A without asking whether it had
been bought. **When two docs disagree on a part, ask whether it is already bought before
editing either; the purchase settles it.**

## A STEP without `--include-pads` shows tracks ending at bare holes (2026-12-13)

`kicad-cli pcb export step --include-tracks --include-zones` exports copper tracks and the pour
but **not the pads**; that takes `--include-pads`. In Fusion every track then stops short at a
bare drill hole, which reads as "the pads don't exist". The board file had them all along.

## Grow pads after routing, not before (2026-12-13)

Scott: larger-than-stock pads for shop-milled boards. Making the pads bigger *before* the grid
router ran (2.6 round, 2.6–3.0 ovals across the 2.54 rows) left five wall-side nets
(QUIET, LOUD, BTN, FLAME, LED_GATE) unrouted: an early pinned net took a path over the J4 row
and sealed it off, and leaving any single part (J4, the four resistors, U1) at stock size did
not fix it. Even 2.2 ovals on just the 2.54 rows failed with the tuned net order.
What works: route on stock pads, then `grow_pads()` grows each plated pad into the room it has
(PAD_GAP 1.0 to other pads, clearance + 0.05 to other nets' tracks, square pin-1 pads checked by
their corners). The tracks stay byte-identical to the stock-pad route.
Also tried: reserving 2.2–2.8 ovals on only the 2.54 rows (J4, J5, J6, U1) before routing, then a
48-seed order search: every seed left 9–13 nets unrouted. Those rows keep their 1.78 pads.

## WS2812B: the factory plug on a cut piece can be the OUTPUT end (2026-12-13)

The 8-LED diffusion-coupon piece came off the reel with the factory JST plug still on, and Scott
wired the XIAO to it: nothing lit, because that plug was the reel's tail, i.e. DOUT. Check the
printed arrows point AWAY from the end you wire, whatever connector is there. The re-soldered
piece then lit only LEDs 1–3: 4.9 V measured at every LED through 8, LED 4 came on once and went
dark on its own, so LED 4 was flaky (cracked joint or heat-damaged), not a power fault. Later
the SAME piece (strip not touched) lit all 8, but on a solid-color hold (`a`, one `show()`, no
refresh) the LEDs were not all the same color: a marginal LED passes corrupted data down the
chain? No: LED 1 was wrong too (purple-white, LED 3 green, where all should be dim orange).
Shorting the 330 R changed nothing. Strip on a separate supply, XIAO on USB. Scott jiggled every
wire, a fresh `o` then `a` was sent, and all 8 came up the same orange: **a loose data or ground
connection**, not the strip and not the 3.3 V data level. Lesson: the strip latches the last
frame, so after touching any wire RESEND the frame before judging; a solid hold with mixed colors
is a connection fault first. (The 3.3 V data into a 4.9 V-supplied WS2812B is still under its
0.7 × VDD threshold on paper; the carrier's AHCT125 covers that.)

## A strip's "thickness" is at the LEDs; its pads are on the bare flex (2026-12-13)

The WS2812B strip measured 12 × 2.2 mm, and the bus-board height was set from that 2.2: strip
pockets 1.4 so "the pads" stood 0.8 proud, level with a 0.8 board lying on the face. Scott caught
it: the solder pads are on the flex (+ tape), a few tenths thick, so they sat ~1.8 mm below the
board's copper. **Height-match to the pad surface, measured on a pad**, never to the strip's
overall thickness.

## Fusion: two coincident bodies make face handles ambiguous (2026-12-13)

Building the flame cover's registration lip, two plug bodies were extruded from the same sketch
profiles, one after the other, and the first was then shelled. `model_shell` refused: the face
handle matched "2 of them at the recorded position". Fusion resolves a face by where it sits, and
two bodies with identical faces in the same place cannot be told apart. **Make a body, shell or cut
it, then make the next coincident one.** Also: a thin-wall extrude pushed outward from a loop with
small jogs (the stretch band) failed with ASM_REM_NO_SOLUTION; a solid plug shelled inward works.

## A print file can also be a script's input (2026-12-13)

`flame-shell.3mf` was removed from `cad/out/` as a stale print file, and that broke
`cad/flame/strip_layout.py`, which measures the cavity from it. Caught the same day; restored as
`cad/flame/flame-shell-prestretch.3mf`. **Before deleting an export, grep the repo for its name.**

## Fusion: four traps from the raceway hose look (2026-12-15)

- **A sketch lands in the root component** unless the target component is activated first
  (`design_activate_component`), even when its geometry is all in that component's space.
- **Joining bodies that don't touch fuses nothing**: the combine "succeeds" and leaves them separate.
  Cut or join each piece where it actually overlaps.
- **A cut can split one body into several.** Cutting the bracket's access holes with a cut that ran
  through more than the bracket left it in 3 bodies; a shorter cut (start at the wall, 4 deep) kept it one.
  Check the body count after every cut.
- **A cut sized for the first patterned copy misses the others.** The band trim was 70 deep and reached
  band 1 only; the pattern ran 56 mm further. Size a cut over the whole pattern span. The miss showed
  up only as Assy interference with the deck gantry plate (19 mm³), so run interference after any band,
  rib or collar change: the gantry plate sits flush with leg 1's inner wall.

## Bambu Studio: set part filaments in the saved project, not the object list (2026-12-15)

Driving Bambu Studio 02.09.02.62 from Claude: in a multi-part object, right-click a part → Change Filament → 3
closed the menu and left the part on 1. Clicking the Fila. cell did nothing. Clicking a row scrolled the list
and selected a different part. What worked: import the plate, Save Project as, then in the unzipped project set
`<metadata key="extruder" value="3"/>` on the parts in `Metadata/model_settings.config`, rezip with
`[Content_Types].xml` first, and reopen. The file then slices and sends normally (Print plate → Send went through
the cloud service to the H2D). A plain trimesh 3MF imports as "not from Bambu Lab, geometry and color only", so
filaments can't be preset in it.

## Bambu Studio CLI and a scripted project (2026-12-16)

Building `cad/out/crt-screen-h2d.3mf` by script for Bambu Studio 02.09.02.62:
- **No `<metadata name="Application">BambuStudio-…</metadata>` (and the BambuStudio xmlns) in
  `3D/3dmodel.model` = the CLI silently ignores `Metadata/project_settings.config`** and slices with generic
  defaults (Cool Plate, 200 °C, 0.2 layers, cubic infill). Grep the G-code header for the bed type and layer height.
- **`--outputdir` must be absolute**: a relative one segfaulted (exit 139) after "the parent path out is not there".
- **Values changed in `project_settings.config` must also be listed in `different_settings_to_system[0]`**
  (semicolon list). Without that the GUI loaded them but showed the preset as modified and one field read
  "23" when the file said 2; with the list it opened clean.
- The running GUI ignores `open -a BambuStudio file.3mf` when a project is already open. File → Open Project
  works (Go to Folder in the panel).
- In the Device tab, the green button top right is **Calibration**, not Print plate (that one is only in
  Prepare/Preview). Clicking it opened the calibration dialog; closed without starting.

## Fusion: 3MF export of a new component's occurrence can be empty (2026-12-16)

`design_export` 3mf with target `CrtScreen:1` (and the other new CRT components) reported success and wrote a
~1.7 KB 3MF with zero vertices. Exporting the body (`CrtScreen:1:Body1`) wrote the real mesh. The Console
occurrence exported fine the same way. Count `<vertex` in `3D/3dmodel.model` after every export. Those
occurrences had also been left hidden after a `fit_to` screenshot, which may be the cause; not proven.

## Launch console: the gantry mount pad blocks anything installed along the slope normal (2026-12-16)

Sketches on the console's slope face also pick up the face's projected edges, which split new profiles into
pieces: choose profiles by area and centroid from `sketch_get`, never by index alone. And the +x mount pad
(x −130 → −124.3, z −129.5 → −101) sits inside the slope's footprint: a part pushed in along the normal from
the opening sweeps through the pad. The CRT carrier first clashed (0.19 cm³) and was notched round it.

## doc_activate by name picks any open copy (2026-12-16)

- With several "Tonie Rocket Launch Button" copies open (the real top-level one plus stale copies the Assy
  loaded as references), `doc_activate(name=...)` landed on a stale v10 reference copy, not the v23 being
  edited. Edits there would be lost (see the save trap above). Activate by the session handle from
  `doc_get` (`session:...`) and confirm the version or timeline length before the first edit.

## Mill carrier: schematic link symbols can short two nets (2026-12-16)

- `gen_sch.py --links` drew the 0R link symbols 15.24 apart; each symbol's label stubs reach the
  next one. Harmless while every link was GND. The first non-GND link (R11, CON_DIN) touched R12 (GND),
  so the netlist merged CON_DIN into GND: ERC `multiple_net_names`, `check_netlist` MISMATCH GND, and
  pass 2 of `gen_pcb_mill.py` died on `assert rt.pads[k][0] == net` at J3.2. Spaced 22.86 now.
- `SEARCH=1` prints `SCORE unconnected failed hops`; `unconnected` counts each hop twice (both pads of a
  future link). `6 0 3` = fully routed with 3 links, not 6 open nets.
- A prune pass for dangling stubs was tried and dropped: the router lays some short pieces twice, so a
  stub's loose end "touches" its twin, and GND ends that meet only the pour look loose before the pour
  exists (it removed a real 3.18 mm GND trace). The 2 dangling +5V stubs (0.7 mm) stay as DRC notes.

## Bench Wi-Fi for the test sketch (2026-12-16)

- The XIAO joins the shop IoT Wi-Fi at once but the DHCP lease took ~30-40 s (events 0 2 4, then 7
  much later). "wifi down, status 0" in the first half-minute is not a failure: `i` again later.
- The laptop on Trusted cannot reach the board on IoT (ping and TCP 80 both refused at the gateway),
  although it reaches the NUC on the same IoT subnet: the zone firewall allows named hosts only.
  `flamelink.py` falls back to USB serial silently, so a key that "worked" may have gone over USB:
  test the network with `curl http://<ip>/`, not with key.py.
- "Blue Bird Cottage" is WPA2/WPA3 transition (scan enc 7); the XIAO was refused there (reason 2,
  then 39) with the password entered twice, while it joined the WPA2-only IoT SSID at once. Unproven
  whether it is the password or the ESP32 trying SAE (WPA3) against UniFi; the SSID's case matters too
  (lower-case gave reason 201, no AP found).
- **Console-to-gantry nylocks go in BEFORE the CRT carrier** (Scott, 2026-12-17). The 2 × M3 nylocks sit
  in hex pockets in the console's gantry-side mount pad, and the installed carrier covers one pocket, so
  once the carrier is in there is no way to seat that nut. The nut needs no access afterwards (the M3 × 12
  is driven from the raceway side), so the fix is order only: nylocks in (a drop of glue), then the carrier.
  Not yet checked: whether the screw tip, through the nut, reaches the carrier. **12-18: plain M3 nuts, not
  nylocks (none on hand)**; thinner, so the tip reaches ~1.6 further in; blue threadlocker on the screw.
  **The pocket was too tight to press a nut in by hand** (it barely entered). What worked (Scott 12-18): an
  M3 screw with a washer through the pad's hole from the gantry side, nut threaded on inside, screw
  tightened to draw the nut down into the pocket. Heat (soldering iron on the nut) was the fallback, not needed.
  **The other pocket was the opposite: too loose** (same print). That nut was hot-glued in its pocket (Scott
  12-18). So the pocket size misses both ways on one part; for any reprint, check each pocket with a nut first.

## FireControl "No Program Speed found" = the tool's cutting feed is 0 (2026-12-18)

The top bracket posted with FireControl Plasma v1.6 (the post the shelves loaded with) and
FireControl refused it. **The post writes the program speed as the last line, `(PS<feed>)`;
the bracket file ended `(PS0)`.** Every other file in the Drive `#Crossfire/Crossfire Pro G-code
files` folder ends `(PS<n>)` with n > 0 (shelves PS250, Gantry Deck PS225, Fuselage PS175).
In the body, every straight cut was `F0.` and only the last 0.27" into each corner and the hole
arcs ran at F56.25 (the reduced corner feed). So tool #2 "Mild Steel - 14 GA" in doc `Tonie Rocket
Top Bracket` has **cutting feedrate 0**; Fusion validates and posts it without a warning.
Check before carrying a file to the table: `tail -1 file.nc` must not read `(PS0)`.
The outline in the file is the flat blank (7.045 × 4.58 in), not the folded part, so the setup's
folded-looking body was not a problem. Fusion quit during a `cam_get` parameters read of that tool
(ECONNRESET, then no Fusion process); whether that read caused it is unknown.

## Rocket firmware: boot lines vanish over USB (2026-12-19)

- The XIAO's serial is native USB: after a flash or reset the port drops and comes back, so the
  boot lines print before anything is listening ("nothing printed" is not a dead board). To see
  them: pulse RTS to reset, then keep reopening the port for ~10 s and read (pyserial loop; worked
  first try). Sending `?` gets a status line from a board that is already running.
- macOS `system_profiler SPAirPortDataType` did not list the board's hotspot while serial said it was
  up: newer macOS hides network names there. Check the hotspot from the board's own log or a phone.
- Later the same day, two reset-and-read passes showed only the first boot line; the hotspot line
  came out as soon as `?` was sent. A missing line can be sitting in the USB buffer: send `?`
  before deciding the board crashed.
- A phone kept asking for a password after the hotspot went open (same SSID, earlier WPA2): it had
  the network remembered as secured. It joined after that cleared ("got it now"). Fix: Forget This
  Network on the phone.
- Hotspot dropping off the phone's list (2026-12-19 10:15): the laptop's scan (CoreWLAN, all
  networks; a scan *by name* returned 0 while scan-all listed it) showed `Rocket-314C` OPEN on ch 1
  at **−68 dBm with the laptop beside the board**. That is weak for under a meter; the XIAO
  ESP32-S3 has no antenna of its own, only the U.FL for the FPC antenna (`kicad/README.md`).
  Check the FPC antenna is clicked on before blaming firmware.
