# Tonie Rocket Shelf — design spec

2026-12-09. Built at SLN, given to my grandson (3½) for his Tonies and his room.
Style reference: `docs/reference/grok-render-v2-flat.webp` (Grok render from Scott's
prompt). Proportions from Etsy listing 4331083636 (TwohysWorkshop, plywood, 41"×15"×6").
`grok-render-v1-3d-rejected.png` is kept only to show what it is NOT.

## Hard requirements

1. **Self-sufficient.** No Wi-Fi, no app, no Home Assistant. Plug in USB-C and it works.
   **Amended 2026-12-12 (Scott): OTA updates through the rocket's own on-demand hotspot** (button
   gesture at power-up, a few minutes, then off). Still no house Wi-Fi, app or HA; the radio is off
   in normal use. Details: `docs/carrier-board.md`.
   Firmware flashed once at SLN; Wi-Fi disabled in firmware.
2. **Toddler-safe.** No sharp steel edge anywhere a child can reach; can't be lifted off the wall.
3. **Holds a Toniebox + charger and ~20 Tonies.**

## Form

A **flat** rocket silhouette **stood off the wall on a bracket** (Scott, 2026-12-10: gives it depth
and room behind the plate for the flame mount and wiring), with shelves protruding from its
face. Not a three-dimensional rocket body (rejected 2026-12-09, Scott: "a flat rocket with
shelves that protrude off of it").

Bottom to top, ~914 mm (36") overall including the flame (the Etsy 41" also includes its flame):

| Zone | Height | Contents |
|---|---|---|
| Flame (printed, lit) | ~150 mm | LED spine |
| Launch deck | ~170 mm bay | Printed housing on a steel shelf; Toniebox + charger on top; LAUNCH button on front. Fins flank this zone. |
| Tonie shelves ×5 (S1–S4, Top) | 95 mm pitch, floor bottoms 315/410/505/600/695 | 5 Tonies each, set along the arc (2026-12-12) |
| ~~Top shelf underside~~ | — | Hanging zone dropped 2026-12-12: S4 at 600 took its place |
| Nose cone | ~250 mm | Porthole cut-out with a ring |

Body ~254 mm (10") wide, ~355 mm (14") across the fins. Depth: Tonie shelves ~75 mm,
launch deck ~140 mm.

**Toniebox: the ORIGINAL (v1), not Toniebox 2** (Scott, 2026-12-09). 120×120×120 mm, ~600 g
per two retail listings (digitec.ch, yohohongkong), not measured. **Charger base:** no published
size found; take its pocket from MakerWorld 1018178 (NdreiD "Tonie Box Bed Shelf", the shelf
Scott showed; 57 ratings at 5.0, so the fit is proven). **Still unmeasured:** Tonie height and base diameter (assumed ~80 mm
tall, ~45 mm base). Shelf pitch and the 5-per-row count are estimates until then.

## Steel

- **Back plate:** one plasma-cut silhouette (nose, body, fins), 14 ga (~1.9 mm).
  Porthole cut out, ring painted with the silver paint pen (order list #12), so no rivet holes.
- **Gauges CHANGED (Scott, 2026-12-11):** plate AND deck/gantry 14 ga, both from one
  48 × 19.5 in sheet he has (plate 14.40 × 37.15 in along the length, deck 15.15 × 6.39 crosswise
  at the end); the 5 Tonie shelves **20 ga**; top bracket stays 16 ga. 14 ga is over the magnetic
  brake's full-width rating (16 ga): bend the deck on the SWAG press brake.
- **Shelves:** brake-formed (was 16 ga, now 20 ga), **one bend** (Scott, 2026-12-09): a flat floor with a
  25 mm back flange that hangs DOWN against the plate. No front lip, no end returns.
  **Half-moon floor (Scott, 2026-12-12):** one arc from back corner to back corner, 234 wide, **100 deep at
  the centre** ("this is a rocket"). Rejected: B, the arc with 40 mm straight shoulders at the sides (same
  4-in-a-row count, less sleek); keeping the 75 rectangle. 5 Tonies fit set along the arc (Scott's catch),
  so **25 Tonies on 5 shelves + 1 on the box**.
- **Attachment: bolted, not welded (Scott, 2026-12-11; Fusion v26).** Shelves and the launch deck are
  painted apart from the plate and bolted on after: welding them on first made the finish "a real
  hassle". **M4 × 10 button heads from the front** through the flange and the plate into **M4
  nylon-insert lock nuts** on the back, in the 14 mm standoff gap. Ø4.5 holes in plate and flanges:
  - **Shelves (S1–S4, Top): 3 per shelf** at x 0, ±90, y = shelfY − 11 (304, 399, 494, 589, 684; 589 drilled
    in the already-cut plate, 2026-12-12)
    (Scott: "3 per shelf is plenty"). A 20 ga shelf with a few Tonies is far inside three M4s.
  - **Launch deck: 2 bolts** at x ±90, y 69, plus the **Ø5 deck screw at (0, 69)** that goes through the
    deck flange and the plate into the stud: 3 fasteners, like a shelf (Scott, v27: "I dont think we need
    5 on the deck"; v26 had 4 bolts at ±30, ±90 + the screw). The deck flange lacked the Ø5 until v26.
  - The heads under each shelf read as rivets. Nuts and threads stay on the wall side.
  - The **top bracket stays plug-welded** (it is behind the plate and painted with it).
  - Rejected: **weld nuts** on the plate back (proposed first; welding to do and threads to mask for
    paint; a lock nut does the same job loose); **plug welds** (the old way, ¼" holes 4 per shelf:
    shelves had to be painted on the plate); rivnuts + flat heads from behind (more parts, weaker).
- **Launch shelf:** deeper welded steel shelf that carries the load; the printed housing sits on it.
- **Perimeter:** plasma edge ground round, then push-on rubber U-channel edge guard
  (dark grey) around the whole outline.
- Weight ~5 kg (estimate, calculated not weighed).

## Finish

Paint, not powder coat (powder coat is expensive locally, more so multi-color).
Degrease, scuff (plate probably too big for the Eastwood cabinet), self-etching primer,
2K urethane aerosol (e.g. SprayMax 2K; isocyanate, wear a respirator). White overall, nose
and fins masked and shot red; the edge trim hides the color break. Silver porthole ring,
yellow button. **Shelves and gantry deck black** (Scott, 2026-12-13), painted apart from the plate.

## Launch deck (printed housing)

**Placement decided (Scott, 2026-12-11): the housing HANGS UNDER the steel deck** (option B; the build plan's correction 4). The Toniebox sits on a thin printed seat on top of the steel; screws go from the seat down through the deck into the housing. Rejected: housing on top (the Tonie on the box would hit S1, so every shelf would move up ~50 mm). Scott's ideas, same day, design not yet approved: the housing shaped like a rocket **nozzle extension (bell)**; the deck's sides **bent down like the launch-pad gantry** to stiffen it. Shape reference (Scott, 2026-12-11): `docs/reference/gusset-shelf-bracket-example.jpg`, a sheet-metal shelf whose sides bend down as triangular gussets (deep at the wall, tapering to the front) with a triangular lightening cutout.

**Gantry sides as modeled (Fusion, 2026-12-11; Scott: "front 10-20mm and the back full height like the pic"):** 16 ga
edge flanges bent DOWN off both deck edges, **75 mm deep at the wall (`GantryH`), tapering in a straight line to 15 mm
at the front (`GantryFront`)**, with a triangular cutout (wall side 43 mm tall, 96 mm long, ~10 mm web all round). A
3 mm tab carries each side back to the plate so its back edge bears on the plate as a gusset (welded until
2026-12-11; now the deck is bolted, so the edge just bears). Deck outer width is now
**240 mm** (was 234). Flat blank **385 × 162 mm**, 3 bends (`cad/out/deck-gantry-flat.dxf`). Bend it as a pan on the
Baileigh: back flange and both sides, with corner reliefs. The gussets carry the deck's load into the plate in shear,
so the back-flange bolts don't carry it alone (the bearing edges take the tipping load).

**Lattice CHOSEN (Scott, 2026-12-11: option B, "X-braced bays"); modeled in Fusion v16:** three posts at
42 / 76 / 108 mm from the wall. The two deep bays are X-braced; the two shallow front bays get one diagonal each,
because an X there would leave 2–4 mm holes. The front ~10 mm stays solid. **Member widths as cut:**
bend strip 12 mm from the deck top (bend plus 9 mm flat), bottom chord 6, back post 8 (the weld edge),
posts 5, diagonals 4. That leaves 11 holes per side; the smallest are ~6 mm across, the largest ~15.
Generator: `cad/gantry/lattice.py` (shapely), rerun if the widths change. **Plasma caveats, unmeasured:**
(1) the widths hold only if FireControl's kerf compensation is on; without it every web loses about a
kerf width; (2) the ~6 mm holes are near the limit of what a pierce plus lead-in fits; (3) thin webs in
16 ga may warp from heat. All three get settled with a coupon of one side cut from scrap, not by a number.
**Front tips rounded R16 (Scott, 2026-12-11, "make it safer"), Fusion v17:** the bottom-front corner of
each side, the point a child's head finds, is a 16 mm radius. That is about the largest that fits: the
front edge below the bend is 12 mm long and the round uses 10.4 of it. Break every plasma edge on the
deck after cutting anyway; dross and the pierce marks are sharper than any corner.

**Nozzle bell profile (Scott, 2026-12-11, from the J-2 engine drawing):** the sides **bow OUTWARD**: they flare fast
just below the throat (the deck), then run nearly straight down to the wide exit, like a real bell nozzle. My first
sketch had the opposite curve (a trumpet: narrow, then flaring only at the rim). That was wrong; don't repeat it. The
outward bow also leaves more room inside near the top for the electronics.

**Headroom (modeled 2026-12-11, Fusion v18, component `Toniebox`):** a 120 mm cube sitting
straight on the steel deck (top y 81.5) tops out at y 200.9; the shelf above (Shelf:2) is at
y 315, so **114 mm over the box**, and **34 mm over an 80 mm Tonie** set on top (Tonie height
still assumed). Sitting the charger base ON the deck would eat into that; under it does not.

**Scott's revision (2026-12-11):** the bell is standalone, no button on it. It holds ALL the
electronics, including our OWN printed charger boss (Ø52, upward 5.5×2.1 barrel plug, poking up
through a hole in the deck at whatever height puts the plug right; my grandson's base is not used),
and hangs from the deck on 4 screws down through the deck. The LAUNCH button moves to a pod on
a bracket off the outside of a gantry side (there is no room beside the box: 58.8 mm each side
for a 60 mm button), facing forward or slightly up (settle once the mounting height is known).
No charger-base dimensions are needed: we build the boss.

**Launch console (v2, 2026-12-12; Fusion doc `Tonie Rocket Launch Button` v4).** v1 (round booster
pod, raceway open on top) was rejected by Scott: he wants a console look and a raceway he can
reach. v2:
- **Console:** a red PETG desk console off the outside of the right gantry (x −120.8 to −170.8),
  apron at z −143, screen face sloped 25°, flat top back to z −88, 3.5 mm shell, **open bottom**
  (prints on it, and the button's nut goes in from below). The button sits where the screen would
  be, in a 1.5 mm bezel recess; **LAUNCH** below it in white, **inlaid flush** 0.8 deep (6 mm
  Arial Black, white from the H2D's second nozzle). Raised letters rejected: Scott, printing face
  down makes them hard.
- **Button:** Fayelume 24 mm illuminated push button, 5 V LED, micro switch (bought 2026-12-12),
  Ø24.2 hole. Replaces the 60 mm arcade button. **The LED is dimmed in firmware**: PWM from a XIAO
  pin through an N-MOSFET, LED on the 5 V rail; soft glow when idle, full on a press, and it
  follows Off/Quiet/Loud.
- **Mount:** 2 × M3 × 12 button heads through the raceway leg, the gantry flange (2 × Ø3.4
  drilled with the printed PodDrillJig at y 74.5, z −109.7 / −123.7) and into M3 nylocks captured
  in hex pockets in the console pad; a Ø5 pin in the gantry's front opening takes the turning
  load, so the screws aren't the only thing holding against a 3-year-old.
- **Raceway:** a printed U channel, **open to the bottom**, with two snap-in covers (1.0 thick in
  1.2 mm grooves, 0.4 engagement each side). Leg 1 runs down the gantry flange's inner face, leg 2
  along under the deck (z −7 to −16.2, between the deck bolt heads and the bell top plate) to the
  bell's umbilical. The covers come off from below with the rocket on the wall.
  **Look (2026-12-15, Scott: "more like what you'd find under the rocket"):** a ground-umbilical
  hose in silver and black, to go with the silver bell. Silver hose with corrugation ribs on the
  two outer side walls and across the covers; black clamp bands (3 on the gantry leg, 2 under the
  deck), a black mounting-bracket block at the console end carrying the access holes, and a black
  disconnect collar at the umbilical socket. Two-color print (silk silver PLA + black PLA), bands
  fused in place, not glued. Size, snap, path and holes unchanged.
- **Umbilical change (cut into the Bell in main doc v33, 2026-12-12):** a side pad on the umbilical with a socket
  for the raceway end, a wire tunnel 6.2 × 8 through it, and a Ø8 bore down to the existing Ø10
  wire channel at y 46. Modeled as ADD/CUT tool bodies in the Launch Button doc; the Bell's
  Combine1 (join) and Combine2 (cut) use them through the link, so they follow that doc.

**Bell as modeled (Fusion v25, 2026-12-11; `cad/bell/bell_profile.py` and `bell_geometry.py`):**
a round bell (revolved, axis vertical at x 0, z −76) hanging from the deck underside (y 80) to an
exit at **y −27, 27 mm below the plate's bottom edge**. **Throat Ø100, exit Ø140** (outer Ø141.8
at the lip), outward bow. Scott, 2026-12-11: "I think the bell could be bigger", then "fatter and
longer"; the first bell (v23) was throat Ø84, exit Ø128, exit at y 3. The flame moved down 30 mm
with it (Flame section). Rejected on the way: throat 55 / exit 136–140 with the Bezier handles
scaled to match: the wall pinched in (a waist) or a band ended up 1.6 mm off the plate. Kept the
v23 handle lengths (25, 40) with throat 50 / exit 70 radius, which is monotone (no waist). Open-topped: the steel deck is its lid. No LAUNCH button on it (see above).
Three printed parts, PETG on the H2D. The bell's walls, bands and bosses need no support lid-down
(outer wall 42° max from vertical at the lid, ~8° at the exit; band and boss undersides 45°), **but the
Ø64.6 × 3 boss recess in the lid face does** (found 2026-12-12): the 2 mm ring of plate between the Ø12
hole and the recess wall is a 64.6 mm bridge over the open recess. See `cad/out/bell-print-section.png`.

- **Bell** (`cad/out/bell.3mf`, 207 cm³). Prints **lid-down** (the flat top plate on the bed).
  - **Hat bands** (Scott's "ribs" from the pictures; on the J-2 these are the stiffener rings
    around the nozzle): three raised rings at 26, 50 and 73 mm below the deck, each with a 45°
    top so it prints without support. The other reading, ribs running top to bottom, was not
    modeled; say if that's what the pictures meant.
  - **Top plate** 152 × 116 × 5 (y 75–80), corners R20, the face that meets the deck.
  - **Deck fixing: 4 M3 heat-set inserts** in ears at (±68, z −51 / −101), **outside** the
    Toniebox footprint, so the box can't sit on a screw head. Screws come down through 4 × Ø3.4
    holes in the steel deck (M3 × 8 button head: 1.9 deck + 5.7 insert).
  - **Board posts:** 4 × Ø7 posts with M3 inserts at (±28, z −58 / −94), y 55–75, for a 40 × 60
    perfboard (XIAO ESP32-S3, MAX98357 amp, buck, polyfuse) hanging upside-down under the deck.
  - **Floor bosses:** 3 with M3 inserts at r 63: (0, z −139) and (±54.6, z −44.5), y −24..−16.
  - **Umbilical** block at the back, x ±14, from the bell to the deck flange (z −3.8), y 38–80.
    A Ø10 wire channel runs through it from the plate hole at (0, 46) into the bell. Its
    top-back edge is chamfered 2.5 to clear the deck's inside bend radius (the one clash the
    interference check found). A **Ø16 × 8 pocket** in its back face at (0, 69) clears the head
    of the deck screw into the stud: that screw goes in first, the bell after.
  - **Boss recess** Ø64.6 × 3 in the top plate, centered on the axis, for the charger-boss flange.
- **Charger boss** (`cad/out/charger-boss.3mf`), separate so the plug height can be reprinted
  without the bell. Flange Ø64 × 3 sits in the bell's recess and is clamped between bell and
  deck; the Ø52 boss comes up through a **Ø53 hole in the deck** and stands **13.2 above the
  deck top** since v4 (was 16.2 from my grandson's base; Scott measured the v2 print 3 mm too tall from
  the flange up, 2026-12-14), 1 mm chamfer. The barrel tip must stand 10.55 above
  the boss top; the #1201 pigtail's barrel matches the OEM pin (Scott, 2026-12-13), so its molding
  sits flush with the top in a Ø10 bore (v3; the molding measured just over Ø9), resting on a cone seat lower down; a zip tie on the
  leads under the bell plate holds it down. No glue (v2, `cad/README.md` ChargerBoss).
- **Floor / service hatch** (`cad/out/bell-floor.3mf`), a 3 mm disc Ø133.8 in the exit (y −27..−24), 3
  countersunk M3 screws from below into the floor bosses. The **Dayton DMA45-4** speaker (Scott
  2026-12-12; 46 × 46 frame, 4 × Ø3.3 holes on a Ø50.2 circle, a Ø36 ring round the cone (measured 12-18) standing
  3.0 proud of the flange's front face) sits face down on a **raised collar** (Bell Floor v4,
  2026-12-18; Scott asked for a raised collar with plenty of room, shaped for more sound, and screws from
  the top into inserts with nothing showing below): Ø68 round, 18 tall, flange on its top face at y −6;
  inside, a Ø43 bore 8 deep round the ring, then a 40° flare to Ø60 at the floor, so the front wave
  is sealed from the back and opens to a hex grille of 109 × Ø3 holes (770 mm² open; the cone is
  860 mm²; was 31 holes, 219 mm², in a 1.5 pocket the ring could not fit). 4 M3 heat-set inserts in
  the collar top, M3 screws down through the flange; magnet body Ø40 up to y 23.1. A **Ø6.4 hole for
  the Off/Quiet/Loud switch** (a MOM-OFF-MOM mini toggle, M6 bushing, latched in firmware; was a 10 × 4 slide-switch slot until 2026-12-18), toward the wall. Take it off to
  reach the XIAO's USB-C.

**Wire path:** the 9 V lead comes up behind the plate (the wall wart feeds the flame behind the
fuselage), through the **Ø12 plate hole, moved to (0, 46)** (it was at (0, 110), above the deck,
where the bell can't reach it), through the umbilical channel into the bell, to the board and up
through the charger boss. The hole overlaps the flame tab (world y −30–48), so the **tab has a
16 × 10 notch at the top** (x ±8, y 38–48, full depth) to let the cord through. The bell covers the
flame's two M4 screws at (±40, 25): take the bell off first to service the flame.

**Checked in CAD:** bell, boss, floor, deck, flame and Toniebox placeholder: no interference
(v21, again at v25 after the bell grew). Bell back to the plate's front face: 3.2 mm. The rocket
is now 30 mm taller overall (flame tip at y −250). Toniebox placeholder moved onto the bell axis (z −76) with a Ø54 × 17 pocket over the boss.
Not checked: the fit of the real plug, speaker, switch and board; that the bands read as the
pictures do.

Front edges rounded: the most-grabbed edges are plastic, not steel.

## Flame

**Material (Scott, 2026-12-10): white backer, clear shell; the color comes from the LEDs**, not
the filament (replaces translucent yellow→orange PETG, two-color on the H2D). So the firmware
paints the yellow-root → red-tip gradient and the flicker, and the print is one color per part.
Open: (1) clear PETG at 2 mm diffuses weakly and the LEDs sit only 18 mm (outer face) and 26 mm
(core face) behind it, so each LED may show as a dot, and a spine of ~20 LEDs may leave the fin
tips dark; (2) unlit, which is most of the time, it reads as a frosted-white flame, not orange.
Settle both with a coupon (2 mm clear flat over a lit strip at 18 and 26 mm) before printing
the shell. Original: ~20 WS2812B LEDs on a spine inside.
**Coupon result (Scott, 2026-12-13):** tile 2 (4 mm clear PETG, gyroid 15%) at 18 mm looked best:
no dots with the 144/m strip. The shell goes to 4 mm on that recipe (`cad/coupon/README.md`,
where the 2 → 4 mm geometry question is open).

**Mount (Scott, 2026-12-10):** the flame assembly sits on the **back** of the rocket, in the
standoff gap: its printed mounting tab lies against the back of the plate's bottom edge, and
machine screws go **through the front of the plate into heat-set inserts** in the tab. The
flame body hangs below the plate. Comes off from the front for an LED repair.
**Flame v2 modeled 2026-12-10** (Fusion component `Flame`, v9; `cad/out/flame-v2-*.png`). Scott
approved the v1 shape ("Works"). ~200 wide × 220 long below the plate, two printed parts:
- **Shell** (orange): outer layer z +8 → −10 (8 mm proud of the plate face), raised core
  8 mm further to −18 (the yellow in a two-color print), hollowed 2 mm with the back open.
  Front edges R3 outer / R2.5 core, rounded *after* the shell: R6 before the shell made the
  2 mm shell fail (ASM_LOP_OFF_NO_SURF), and R6 over a 2 mm wall would leave ~0.3 mm.
  Tips rounded (no points for a toddler). Three Ø8 bosses inside at (±62, −40) and (0, −180)
  with Ø4.0 × 6 holes for M3 heat-set inserts.
- **Backer** (white): 6 mm plate in the flame outline, z +8 → +14, bearing on the wall; the LED
  strip goes on its front face, inside the shell. Joined to it, the **tab** 120 × 78 × 14
  (world y −30 → 48) fills the standoff gap behind the plate. Two Ø5.6 × 9 holes for M4 heat-set
  inserts in the tab's front face at world (±40, 25). **Moved 2026-12-11 (v25):** the whole flame
  dropped 30 mm to sit under the bigger bell; the tab grew 30 mm downward so the screws, notch
  and wire hole stay where the plate has them (plate DXF unchanged). Flame-local numbers below
  (bosses, drop hole) are world y − 30 now: bosses at (±62, −70) and (0, −210), drop at (0, −45). Three M3 counterbored holes (Ø3.4, Ø6.5 × 3.5)
  screw the backer to the shell bosses from the wall side.
- **Wire path:** an 8 mm groove 4 deep down the tab's back face from its top edge, ending in
  an Ø8 hole into the cavity at (0, −15).
- **Plate holes for it:** Ø4.5 at (±40, 25) for the M4 screws and an Ø12 wire hole at
  (0, 46), behind the bell's umbilical (moved from (0, 110) on 2026-12-11). The tab has a
  16 × 10 notch at its top (x ±8, y 38–48) where the hole overlaps it.

Repair order: take out the two M4s from the front and lift the rocket off the flame, then the
three M3s from the back to open it. Still proposed: M4 button heads. The tab stays below
y ≈ 50, clear of the deck's flange and plug holes at y 56.5–81.5.
Rejected: flame on the underside of the deck housing (written when the housing sat on top of the
steel deck; since 2026-12-11 it hangs under, so revisit if the nozzle idea goes ahead).

## Electronics

- Seeed XIAO (ESP32-S3 family, as the orbs; PlatformIO). Wi-Fi off.
- WS2812B ×~20, brightness capped in firmware: total draw under ~1 A.
- MAX98357 I2S amp + Dayton DMA45-4 (4 Ω, 10 W, 46 mm square frame; Scott 2026-12-12). Clips stored in the controller's flash (no SD card).
- **One wall wart for everything** (Scott, 2026-12-09). The original Toniebox charger is
  **9 V DC, 1.5 A, center +** (my grandson's adapter label), into the box through a **5.5 × 2.1 mm
  barrel** (the base's upward plug: 0.090" pin gauge no-go, Scott 2026-12-10; listings had said 2.5). So: one 9 V 3 A barrel supply, its cord runs up the standoff gap to the flame behind the
  fuselage, and one lead goes through the Ø12 hole into the deck box, split there: (1) short barrel jumper to the charger base sitting in the deck pocket,
  (2) 9→5 V buck behind a polyfuse for XIAO/LEDs/amp, so a rocket fault can't stop charging.
  One cord on the wall. My grandson's original adapter becomes the spare.
  Rejected: Tonies' own USB charging station for v1 (5 V ≥1.5 A) to run all-5 V USB-C:
  costs money and replaces his charger to save a buck converter.
  **Preferred if the charger base is passive:** the Toniebox drops onto an upward barrel
  pin in the base (Scott). Drop the base: build an upward barrel plug into the printed deck
  at the base's pin height, wired straight to leg 1, in a round seat with a lead-in. No base,
  no jumper; my grandson's base + adapter become spares. **Checks at my grandson's (meter + calipers):**
  (a) continuity cord-barrel → upright pin, center↔center and sleeve↔sleeve, nothing between
  (any electronics = keep the base in a pocket as above); (b) upright pin OD/ID and height
  above the seat (may not be 5.5×2.5); (c) the adapter label below.
  **2026-12-10:** (b) done: plug 5.5 × 2.1, Ø52 boss 16.2 mm high, plug tip 10.55 above the boss top (Scott; boss height re-measured 2026-12-11, the 10.55 was the plug). (a) can't be done as
  written: the cord is molded into both the base and the wall wart, no barrel between. Substitute:
  wall wart plugged in, meter on the upward plug reads ~9 V center + (= the label).
  **Gate before buying:** photo of the label on my grandson's actual adapter: volts, amps,
  and polarity (center + or −).

## Behavior

- **Idle:** button LED breathes slowly; flame off.
  **Idle look tried on the bench 2026-12-13 (through coupon tile 2):** Scott wants off the red at
  idle, toward a dim white or light blue. Tried sky/azure/royal blue (royal "too blue") and dim
  white, ice white, pale sky blue, warm white; **he liked pale sky blue #22343B (#87CEEB at ~25%,
  cap 90) breathing** (5 s, floor 35%, squared swell), once dithered: undithered, the dim end
  stepped visibly ("mechanical"). Not yet decided whether this replaces "flame off" at idle.
  Bench keys in `tools/led-test` (`#RRGGBB`, `p`).
- **Press:** 5 s countdown (button blinks, small flicker, "3… 2… 1…" voice) → ~15 s full
  roaring flame + rumble ("liftoff!") → ~5 s taper → off. Presses during a launch are ignored.
- **Hold 2 s:** dim steady amber nightlight, silent, auto-off after 30 min; a press ends it early.
  **Amended 2026-12-15 (Scott): the nightlight is a setting on the rocket's settings page, not
  assumed.** Off unless turned on there; with it off, a 2 s hold does nothing (or whatever else the
  hold is given). Its color, level and timeout belong on the same page.
  **Confirmed 2026-12-19 (Scott): the long press on LAUNCH starts the nightlight**; the launch then
  fires on the release of a short press so a hold never launches first (`docs/firmware-kickoff.md`).
- **Sound switch:** Off / Quiet / Loud. Nightlight always silent.
- Known conflict: a launch with sound plays over a Tonie story on the box above. The Off/Quiet setting covers it.

## Mounting

**Standoff (Scott, 2026-12-10): 13–15 mm off the wall** (modeled at 14) for a shadow line.
**The flame assembly is the bottom standoff:** its tab fills the gap behind the plate's
bottom edge and bears on the wall. **The top bracket** (drawn 2026-12-10, Scott approved the
design) is a 16 ga hat channel, 157 × 115 × 14 deep, behind the plate at y 550–665: its base lies
on the wall with two keyholes (Ø10 + 5 mm slot up 12) at y 580 and 640, both in one stud; its two
legs end in outward flanges flat on the plate back, plug-welded through two ¼" holes each. The deck screw at (0, 69) stops it lifting off. Rejected:
Z-clips (each offset would be ~7 mm, too short to bend in 14 ga) and a 25 mm gap (too deep). This replaces the two
keyhole slots, which were removed from the CAD on 2026-12-10 (Scott: not needed with the rear bracket).
The gap also hides the lock nuts, the bracket's plug welds, the flame wiring and the power cord. Fallback if studs don't line up:
SnapToggle anchors. Scott installs it.

## Open items

- Measure Toniebox, charger base, and a Tonie (above).
- Exact silhouette curve and nose profile: draw from the v2 render.
- Sound clips: source or record.
