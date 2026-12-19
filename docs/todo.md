# Tonie Rocket: to-do to assembly

Started 2026-12-13 from the open items scattered through the spec, `cad/README.md`, `kicad/README.md`,
`docs/carrier-board.md`, `docs/firmware-kickoff.md`, `docs/bom.md` and `docs/order-list.md`.
**This is the one list; tick items here and keep the detail in those docs.** Items marked
*(check)* are ones the docs don't say are done or not done.

**Tick on the page, not here:** private Claude page "Tonie Rocket to-do"
(artifact `64a498ce-5906-4c66-87c1-5fd24684ce9d`, built from this file by `tools/todo_page.py`).
Ticks save in the page's db (`ticks/<id>`). "Sync the to-do page" = Claude reads `ticks` (db_list),
writes `{id: done}` to a scratch JSON, runs `python3 tools/todo_page.py --apply <json>`, commits, and
republishes `tools/todo-page/index.html`. **Sync before rewording an item** (its id is its first line)
and **republish after every edit to this file**, or the page shows the old list.

## 0. Dates: FINISHED by Tue 2026-12-22, Wed 12-23 at the latest (Christmas gift)

**Scott, 2026-12-17: it is a Christmas gift, so the whole rocket is done by Tue 12-22, no later than
Wed 12-23.** This replaces the 12-16 dates (assembly 12-27/28), which had been set from the film
storyboard. **The build and the film are on two different timelines** (Scott, 12-17): film dates live in
`docs/build-video.md` and the storyboard page, not here.

**Paint is no longer the long pole.** The "~5 days to cure" was never a data-sheet figure. SprayMax 2K
Topcoat white (art. 3680223) TDS, read 2026-12-17: dust dry 16 min, dry to touch ~3 h, ready for polishing
~1 day at 68 °F (DIN 53150); pot life ~24 h once activated, so a can's coats all go on the same day.
Bolting up a day after the last coat is the plan; pad the bolt heads and go easy on the nylocks.
**Firmware is the long pole:** not started on 12-17, and nothing runs on the rocket without it.

- [x] **Thu 12-17:** prints start on the H2D overnight (console, CRT parts, binder, bell, bell floor, cord cover,
      flame covers if not done)
- [x] **Thu 12-17: are the amp and the Dayton at SLN?** InvenTree (read 12-17) has all 3 MAX98357A (#22: LRD RB-04
      ×1, LRD F1-R2C6 ×2) and the only DMA45-4 (#52, LRD RB-04) at LRD. If not here, order today. Also never
      bought: the 9 V 3 A wall supply (buy list), which the buck test and the final test both need
      **Answered 12-17 (Scott): amp and speaker ARE at SLN**; InvenTree still shows them at LRD (not corrected).
- [ ] **Fri 12-18, steel day:** cut the fifth shelf; deburr, blast and bend all five; cut, bend and plug-weld
      the top bracket; drill S4's holes in the plate; deck bell-screw and console holes through the jigs
- [ ] **Fri 12-18:** primer + 2K **bought locally** (no time for shipping); carrier job fixed (outline on; **no keepout clear: never generated, skipped 12-18 (Scott), isolation already rings each keepout**,
      slivers reviewed) and the **carrier milled**; firmware session started (`docs/firmware-kickoff.md`)
- [ ] **Fri 12-18:** firmware v1 scope settled (proposed: launch on the button with countdown off, idle
      sky-blue breathing, Off/Quiet/Loud, brightness cap; OTA hotspot and auto dimming after delivery)
- [ ] **Sat 12-19, paint day:** primer on everything; 2K white on the fuselage (one can, all coats that day);
      2K black on the shelves and deck. Carrier stuffed and powered (buck set to 5.0 V first). Flame strips
      soldered into the backer + bus board; whole flame lit in the dark on `tools/led-test` (no firmware needed)
- [ ] **Sun 12-20:** mask on the touch-dry white, red nose and fins, silver porthole ring; flame covers on.
      Firmware running the launch on the carrier
- [ ] **Mon 12-21: assembly**, hung on a shop wall, full bench test from the real 9 V adapter
- [ ] **Tue 12-22: DONE.** Fix day; it leaves SLN finished
- [ ] **Wed 12-23:** last-resort slack only

## 1. Decisions (Scott's call)

- [ ] **Idle look:** pale sky blue breathing (#22343B, liked on the bench 12-13) instead of "flame off"?
      2026-12-15 (Scott): after the launch, no more flame: it goes to the sky blue. The bench launch now
      fades into the blue breathing (`tools/led-test`).
- [ ] **Brightness cap** for 109 LEDs: ~600 mA proposed 12-12, not decided (sets the flame +5V current).
- [x] **Updates without Wi-Fi:** the rocket starts its own hotspot for OTA. How is it started (e.g. a long
      press) and when does it shut off? **Decided, Scott 12-19: on by itself for 10 min after power-up; sound
      switch held up ~3 s brings it back; stays on while a phone is connected; password-protected**
      (`docs/firmware-kickoff.md` item 2).
- [ ] **All off until the next launch** (idea, Scott 2026-12-19): long press or multi-press turns light and
      sound off; next press wakes it with a launch. Which gesture (long press may be the hotspot's), how
      toddler-proof, and whether off survives a power cut (`docs/firmware-kickoff.md`). Scott 12-19: modes
      could live on the sound switch (holds, switch + LAUNCH), which keeps LAUNCH to launch + nightlight hold (decided 12-19); proposed
      gesture map in the kickoff doc.
- [ ] **Countdown on the flame:** digits, steps, pulses or none. Decide after seeing it lit on all 109 LEDs.
- [ ] **Quiet / Loud volume levels:** set by ear once it plays through the Dayton.
- [ ] **Auto dimming:** by time (clock set from the phone), by a light sensor, or none? A sensor needs a
      terminal, now on the mill carrier (J10, 12-15), so the board no longer waits on this
      (`docs/firmware-kickoff.md`).
- [ ] **Which carrier board:** the one-sided mill version cut at SLN (blanks ordered 12-13) or the JLCPCB V1?
      The docs read as "mill", but V1 was never formally dropped.
- [x] **LAUNCH button: printed green-screen CRT** (Scott, 2026-12-16; chosen over the stock unlit button.
      Fayelume dropped for terrible quality (Scott 12-16); InvenTree #1562 shows NO STOCK because it was
      probably never received there). From the 1968 Mission Control console Scott picked (S68-55742; crop kept locally in
      `docs/reference/nasa-consoles/`, not in git). **Modeled 2026-12-16, Launch Button v23, Assy v61**
      (`cad/README.md`, CRT button): black faceplate in a 1.5 recess, clear PETG screen plunger (tile 2
      diffuser, black mask on the front) on 2 guide pins, black carrier behind with 4 green LEDs (#762), side
      roller-lever microswitch #747 pressed by a tab, 2 × #1002 springs cut to ~12 (~2 N), stop posts that
      take a toddler's weight so the switch never does. Fixing: 4 × M2 × 8 through the faceplate, 3 into
      M2 × 3.0 inserts (#855, SLN AT-D1) in the carrier bosses, 1 into an insert in a console pillar (the
      gantry mount pad blocks the fourth carrier boss). Side handles from the photo skipped: too small at this scale (Scott 12-16).
      **Widened the same day (Launch Button v24, Assy v62):** window 22 × 20 → 31 across × 24 along the slope, bezel
      narrower, faceplate outside unchanged, LEDs spread to ±8 across (Scott: wider screen, narrower bezel).
      **v27 (Assy v65, 12-16, Scott "Go ahead"):** the 4 × #762 and the 3 × #760 backlight LEDs are replaced
      by WS2812B strip pieces on one data chain from D1: 4 pixels in a tray on the carrier, 6 pixels lying
      face down in a window in the backlight hood's top. U1's spare gate D drives the line instead of the MOSFET.
      Screen corners rounded in v25 (Assy v63): nose r2.7, window r3.
- [x] **Shelf and deck color: black** (Scott, 2026-12-13). Fuselage stays white with a red nose and fins.
- [x] **Charger post: how the barrel plug is held** (Scott approved, modeled 2026-12-13, Charger Boss v2).
      The #1201 pigtail's barrel matches the OEM pin, so the molding sits FLUSH with the post top in a
      Ø10 bore (v3: molding just over Ø9); a cone seat lower down catches the molding's taper (no push-down, sets the height);
      a zip tie on the leads under the bell plate stops pull-up. No glue. Detail: `cad/README.md`, ChargerBoss.
      Seat height is from the photo (±1 mm): test-fit the printed boss, move the seat if needed.
- [ ] **Edge trim:** length (perimeter not measured) and color (dark grey in the BOM).

## 2. Buy

Arrived: clear PETG, white PETG HF, WS2812B 144/m strip (12-12); LED button, T2A fuses (12-12).
Arrived 2026-12-16 (Scott): 1.5 mm single-sided blanks (ordered 12-13).
On the way: SN74AHCT125N buffer (12-14).

- [x] Mini toggle ON-OFF-ON (SPDT, center off, 6 mm bushing): the Off / Quiet / Loud switch
      **Not bought, not needed (Scott 2026-12-18):** the MOM-OFF-MOM toggle from SLN B3-R1C4 is used, Off/Quiet/Loud latched in firmware (`docs/bom.md`, `docs/firmware-kickoff.md` item 5).
- [x] 9 V 3 A wall supply, 5.5 × 2.1 barrel, center positive, UL listed
      **ORDERED 2026-12-17 (Scott)**, 5.5 × 2.5; arrival date not recorded (needed for the Mon 12-21 full test).
      **2.5 is fine (12-17):** every 9 V 3 A supply Scott found is 5.5 × 2.5. The supply's plug never meets the
      Toniebox (that is the #1201 2.1 pigtail off the carrier), so cut the plug and land the cord on the 9 V terminal,
      or use a 2.5 female pigtail. Check center + with a meter before it touches the board.
- [x] ~~Long-barrel plug~~ not needed: the #1201 pigtail's barrel matches the OEM pin length (Scott, 2026-12-13)
- [ ] Self-etching primer ×2; SprayMax 2K gloss white ×2, red ×1, **black ×1–2** (5 shelves + deck); silver paint pen
- [ ] Rubber U-channel edge trim for 1.5–2 mm sheet, ~3 m
- [ ] M4 nylock ×17 (25 pack)
- [ ] M3 × 8 pan/socket ×3 (backer to cover); M3 × 12 button ×2 + M3 nut ×2 (console; plain nuts since 12-18, no nylocks on hand)
- [ ] Check stock, else buy: M3 × 8 button ×4 (bell to deck), M3 × 8 flat ×5 (bell floor, console
      cover), M3 × 6 pan ×4 (board to posts), M3 × 6 or × 8 pan ×4 (speaker, from the top into collar inserts since
      Bell Floor v4, 12-18; length = measured flange + 5–6)
- [ ] CRT button fasteners for SLN: M2 × 8 button head ×4 (M2 on record are socket heads at LRD only)
      (faceplate: 3 into carrier inserts, 1 into the console pillar) + **M2 × 6 ×2** for the switch bracket
      (screen side, through the carrier's open slots into 2 #855 inserts in the bracket tabs; since v30 the
      switch itself has no screws, it sits on the bracket's 2 pegs; the old M2 × 10 through the switch body is
      gone, corrected 12-17). #855 inserts: 6 total (3 carrier, 2 bracket, 1 pillar). Switch #748 and the
      7 × 12.7 springs (L2-D3 assortment) are on hand

## 3. Make

Steel
- [x] Fuselage plate cut (12-11)
- [x] Four shelves plasma cut (12-13)
- [ ] **Cut the fifth shelf** (the 4-up nest was one short): Setup1 in doc `Tonie Rocket Shelf`, or `cad/out/shelf-flat-20ga-halfmoon.dxf`
- [x] Gantry deck cut
- [x] Fuselage plate and gantry deck deburred and bead blasted (by 12-13)
- [ ] Shelves (all five): deburr (round the arc edges, kid height) and bead blast
- [ ] Top bracket (16 ga hat channel, `cad/out/top-bracket-flat.dxf`, blank 177.6 × 115, 4 bends, keyholes for a 1/4" lag since 12-18,
      4 × ¼" plug holes + 2 keyholes): **cut**
- [ ] Top bracket: deburr and bead blast
- [ ] Top bracket: **bend** (hat channel 157 × 115 × 14 deep; flanges fold outward flat on the plate back)
- [ ] Top bracket: plug-weld to the plate back through the 4 holes, then clean the welds for paint
- [ ] Drill S4's 3 holes at y 589 in the cut plate
- [ ] Drill the deck's 4 bell-screw holes through the printed jig
- [x] Gantry deck bent
- [ ] Bend the shelves (bend allowance is Fusion's default, untested)

Paint (parts painted apart, bolted on after; needs the primer and 2K from the buy list; respirator for 2K)
- [ ] **Before painting the fuselage:** drill S4's holes and plug-weld the top bracket (it is painted with the plate)
- [ ] **Before painting the deck:** drill its 4 bell-screw holes (deck drill jig) and the 2 console holes in the gantry flange (launch drill jig)
- [ ] Fuselage: degrease, self-etching primer, 2K white; mask, red nose and fins; silver porthole ring
- [ ] Gantry deck: primer + 2K **black**
- [ ] Shelves ×5: primer + 2K **black** (after deburr, blast, bend)

Prints (files in `cad/out/`, PETG on the H2D)
- [x] Flame diffusion coupon (12-13), LAUNCH mockup and letter coupons (12-12)
- [x] Flame backer, white PETG HF (12-13, 4 walls, 15 % grid, ~4 h)
- [x] Flame cover Outer `flame-cover-outer.3mf` + Core `flame-cover-core.3mf`, clear, face down.
      **Fuzzy skin on the side walls** (Bambu: Contour, outer walls only)
- [ ] Flame cord cover `flame-cord-cover.3mf` (CA'd on after the soldering)
- [x] Bell `bell.3mf` (lid down, no support)
- [ ] Bell floor `bell-floor.3mf` (speaker pocket, switch)
      **Bell Floor v2 (2026-12-18): a Ø6.4 hole for the toggle's M6 bushing replaces the slide slot; `bell-floor.3mf` re-exported, ready to print.**
      **Bell Floor v4 (2026-12-18, Scott): raised speaker collar (the DMA45-4's front ring stands 3.0 proud of its flange, so the
      pocket could not work), 4 M3 inserts from the top, grille 109 × Ø3; `bell-floor.3mf` re-exported. Print bottom face down, no
      supports. Ring measured 12-18 (Scott): 3.0 proud, Ø36, so the Ø43 × 8 bore
      clears it. Still to measure: the flange thickness (screw length).** v5 (12-18): r3 fillet at the collar base, r1 on its top edge.
- [x] Charger boss `charger-boss.3mf`: v2 printed 12-14 (bore too loose, plug 2 mm low); **v4** = Ø10 bore, seat up 2 mm, 3 mm shorter above the flange. Reprint and check the plug is flush
- [ ] Launch console `launch-console.3mf` (10 objects: red face, black core, white letter skins; re-exported 12-16 v36 for the cover-hook groove, re-slice)
      **Set up 2026-12-16 (Scott), UPRIGHT on the open bottom** (decided 21:22; face down with supports put a
      support strip on the visible top face above LAUNCH, and its PETG interface still left it matte): only
      supports are under the back-wall ceiling inside; ~4 h 29 m sliced (face down was 3 h 56 m). Elephant foot 0,
      red + black 100 % infill; red alone on the left nozzle (AMS HT), white and black in the right AMS (they
      swap every layer through the letter band upright). The cover-hook groove has a 45° roof (v36), so no support in it.
- [ ] Launch console bottom cover `launch-bottom-cover.3mf`
      **Front hook added 12-16 (Launch Button v35):** a J on the front edge hooks over the apron's bottom ledge into a
      groove in the console's black core; tilt it in, then the 2 back screws pull it closed. Flat, countersinks down.
      **Console changed too (the groove): re-slice `launch-console.3mf`** before printing it.
- [ ] Binder sensor pod `launch-binder.3mf` (7 objects since v13: black cover, white pages and NASA letters,
      clear window). In Bambu turn it so the BASE (the pocket face) is on the plate; as imported it stands on
      its spine. Glue it to the console top over the 2 pins, wires up through the Ø5 hole. `launch-console.3mf`
      carries the pins and hole since 12-15 (Launch Button v12; tabs dropped v13).
      No support (the top over the pocket is a 19 mm bridge). With it: board spacer `launch-binder-spacer.3mf`
      (black, flat), under the board, open side toward the header pins.
      **Test print 2026-12-15** (binder + spacer on one plate, H2D: black PETG HF left nozzle / AMS HT, white
      + clear right; Bambu said ~45 min) as a fit check. Pocket and spacer are from the listing: **measure
      the VEML7700 when it lands, then resize and reprint if it differs**. Result: outside good, but the clear
      window's bridge failed (strands in the pocket); reprint upside down (top on the plate) proposed, see
      `cad/README.md` binder section. **Scott 12-17: no resize, no spacer, no reprint.** The real board is
      16.35 × 16.72 (listing implied ~25 × 18); hot-glue it in the pocket under the window, then hot-glue the
      binder onto the console ("not going to get it perfect, and I don't think it matters")
- [ ] LAUNCH backlight hood `launch-backlight.3mf` (white; v38 12-17: closed back, the 5-pixel strip sticks to it by its tape, wire bays open at both back corners; print back wall down)
- [ ] Cut and wire the console strips from the flame's spare WS2812B: 2–3 pixels (CRT carrier; 4 overhang the screen, Scott 12-16, pocket unchanged) + 5 pixels (Scott 12-17; was 6)
      (backlight), CRT first in the chain; CRT leads out the tray's end slots, backlight leads straight back off the pads into the hood's corner bays (don't bend at the pad)
- [ ] CRT button (Launch Button v27): faceplate `crt-faceplate.3mf` (black), carrier `crt-carrier.3mf` (black,
      v30 12-16: switch wall cut out; **printing in black PETG**, Scott 12-16: plenty on hand) + **switch bracket `crt-switch-bracket.3mf` (black, new v30)**: switch on its 2 pegs, bracket into
      the carrier from behind, 2 × M2 × 6 from the screen side into 2 M2 inserts in the bracket tabs (both in
      Downloads as `-v30`; `cad/README.md` CRT section; **carrier v31 12-16: wings +2 mm (Scott) and the
      2 screw holes are now through slots 2.4 × 3.4, ±0.5 travel, 1.2 wall to the edge: `crt-carrier-v31.3mf`**; **carrier v34 12-16: slots now OPEN through the wing edge (Scott: the assembly needs them open): `crt-carrier-v34.3mf` supersedes v31**; **screen v32 12-16: switch tab +3 mm toward the lens end (Scott: the #748 arm is longer than modeled): `crt-screen-v32.3mf`; **v33: guide posts +3 mm too (Scott), clear at full press: `crt-screen-v33.3mf` supersedes v32**; re-slice, the old `crt-screen-h2d.3mf` plate is stale**),
      screen plunger `crt-screen.3mf` (clear PETG, tile 2 recipe: 4 mm faces, gyroid 15 %; black mask on
      the front). `launch-console.3mf` carries the opening, screw holes and the pillar for the 4th insert
      (re-exported 12-16 for v24, so re-slice the console if it was already set up). Press the pillar's M2 insert
      from outside before the faceplate goes on. **Screen test sent 2026-12-16 11:47** (`crt-screen-h2d.3mf`,
      face down, 0.12 Fine, ~29 min): judge it before printing the black parts. **v26 (12-16) moved the tab
      over the #748 roller and widened the pins to Ø5.6: reprint the screen** (re-slice from the new `crt-screen.3mf`, copied to Downloads as `crt-screen-v26.3mf`)
      **with supports under the shoulder ledge and the tab** (the 12-16 test came out frothy there)
- [ ] **Raceway coupon first:** 30 mm of ribbed channel + ribbed cover, in the silk silver, to test the cover
      snap (silk PLA is weaker between layers than PETG). File `cad/out/launch-raceway-coupon.3mf` (2026-12-15):
      gantry leg + deck leg (its 0.9 wall at the groove is the weak one), each a channel and a cover piece with
      one black band, already laid flat (channel top down, cover inner face down). Black = the `Blk` parts.
- [ ] Raceway `launch-raceway.3mf` + snap covers `launch-cover-deck.3mf`, `launch-cover-gantry.3mf`:
      **two colors in one job** (H2D both nozzles): silver = GIANTARM Silk Metallic Silver PLA (on hand, the
      nozzle bell's filament), black = **black PLA** (PETG won't fuse to PLA). The black objects in each 3MF
      (names start `Blk`) are the clamp bands, bracket and collar: printed in place, **no glue** (2026-12-15).
      **PRINTING 2026-12-15 23:38 on the SLN H2D, whole raceway on one plate, coupon skipped** (Scott: "print
      what we have so far"): `cad/out/launch-raceway-plate-h2d.3mf`, 1 h 12 m, 19.9 g, 59 layers, finish ~00:50.
      Black = the AMS HT spool (left nozzle), RFID reads **Bambu PLA-CF Lava Gray** after a refill-spool mix-up;
      **ID what is really in it** (Scott 12-15). Silver = AMS A2 (right nozzle), set as Generic PLA. Check the
      cover snap on this print as the coupon would have
- [x] Deck drill jig `deck-drill-jig.3mf` *(check: was printing 12-11)*
- [x] Launch drill jig `launch-drill-jig.3mf` (the gantry flange's 2 × Ø3.4)
- [ ] **14 mm stud spacer** behind the plate at the deck screw (Ø14 × 14, Ø5 bore): no print file yet

Boards
- [x] **Mill the flame bus board: CUT 2026-12-15 at SLN, came out good** (Scott: "All cuts done came out
      good"). pcbmill job `~/PCBMill/flamebus`. What it actually ran with, for the next 0.8 mm board:
      - Blank 0.8 mm PATIKIL 150 × 100, 150 side along X, G54 at its lower-left corner; **calipered 0.0335 in**
        (`blank.thickness_in` 0.0335, outline `cam.zcut_outline` −0.042: 3 passes of 0.014; Scott: "much more
        than 40 thou is a waste").
      - **G54 Z0 set by PathPilot's Probe-tab Z probe (T99) before the probe map**: the map is recorded in
        whatever Z frame is active, and nobody had set one (pcbmill `docs/TRAPS.md`). Map span 0.0085 in,
        plane residual rms 0.0005.
      - T600 and T610 touched off electrically on the tool offsets page at X0.37 Y0.87, z −0.0039. Validation
        read 0.0015 high at the far corner (−0.0109 vs −0.0124), cause not established, so **isolation
        `cam.zwork` −0.0035** (was −0.002) and **clear depth −0.0045** (was −0.003). Drill program skipped.
      - Probe run 3.5 min (measured); estimated cutting: isolation ~20 min, clear ~3, outline ~1.5.
      - ETS bias with T610 (planned): not reported, still unmeasured.
- [ ] Mill the carrier (`kicad/carrier-mill/`): blanks here since 2026-12-16
      Job made 2026-12-16: `~/PCBMill/carrier` (files `kicad/carrier-mill/fab/`, 89 holes on 4 bits, annulus
      all ≥ 0.25). Set like the flame bus (iso width 0.03, zwork −0.0035); blank 150 × 100, 150 along X;
      thickness 0.059 nominal (**caliper it**), outline −0.066 in 5 passes. Ø96 board on a 100 blank leaves
      ~0.8 mm a side past the outline cutter: hold it by the 150 ends. **Board changed 2026-12-16** (console
      on WS2812B: MOSFET gone, U1 gate D + R2 over U1, 3 links R11 CON_DIN 15.24, R12/R13 GND); job re-fed
      the same day.
      **Job fixed 2026-12-17:** the 13 sliver FAILs were GND-pour islands KiCad deleted (cut off from GND by
      tracks), which on a milled board are blank copper with no isolation round them. Pour now keeps its
      islands (`gen_pcb_mill.py`, island removal NEVER; they float, DRC lists 11 isolated_copper), and
      **isolation width 0.036** (was 0.030) eats the 9 specks left at pads (≤ 0.29 mm wide): verify 9 now
      0 FAIL / 0 WARN / 5 PLANNED (the Ø12 centre and 4 post keepouts, floating, left on; no clear program,
      the post keepouts hold the hole pads and the centre ring is 2.9 mm from any pad). Toolpath measured
      against the copper: deepest overlap 0.057 mm (raster rounding), none past 0.1 mm, so the wider passes
      cut no copper. **Outline ON**: `out/carrier_outline.ngc`, **T615 fishtail 0.0945 (G37), 3 ramped laps of 0.021 to −0.063 since 12-18** (was T610 1/8 in, 5 laps: T610 was only pcbmill's default, issue 006; Scott: 3 passes).
      Drill and Edge.Cuts files unchanged. Check 2 (mirror) still FAILs, same details as before = the known
      false alarm (pcbmill issue 009, holes 89/89). Left for the mill: caliper the blank, probe map, then regen.
      **SLN parts check (InvenTree, 2026-12-17 evening):** in stock at SLN: XIAO (B3-R3C4, claimed), LM2596 (A3-R7C2), C1 220uF 10V
  + 1k/330R/0R (L2-D4 kits), 100nF (BOJACK kit), 2-pos KF350 + 3-pos DB301V 3.5 mm terminals (RB-12). **Not at SLN:**
  C4 1000uF (LRD only: it came in the ALLECIN 0.1–1000uF kit, LRD Cab2-D3; SLN's Xuansn kit stops at 470uF, all 109
  capacitor parts searched 12-17; same-can stand-in at SLN = #660 470uF 35V 10x16, L2-D4; **1000uF ORDERED by Scott 12-17 evening**, Amazon:
  the overnight mail sweep makes its stub PO, so no PO by hand; fit the 470 to test if it hasn't landed). **MAX98357A, 3 × 1x7 female sockets, 2 × 4-pos 3.5 mm terminals (J7, J10) and the
  single-row male header for the LM2596 are IN HAND at SLN (Scott 12-18)**: the amp is a spare from a VA project, the terminals and
  headers come from SLN bulk drawers that InvenTree has never catalogued (same gap as the 12-11 header Akro). **Female headers running
  light: restock** (Scott 12-18). **On placed POs, not received:** U1 (PO-0327), F1 (PO-0329), 1.5 mm blank
  (PO-0330, in hand: calipered), VEML7700 (PO-0332, in hand: tested). Ask Scott which of U1/F1 are in hand.

**Staged 2026-12-17 evening for the morning:** probe program on the share as `carrier_probe.ngc`
      (182 points, 13 × 14, X 1.03–4.87, Y 0.08–3.85; `probe.inset` 0.08 because the Ø96 copper comes within
      0.095 of the 100 edges, flame bus ran at 0.05). Pictures of the board: `kicad/carrier-mill/plots/fusion-v2-*.png`.
      **Machine time (estimated 12-18 from the G-code: path length ÷ feed, rapids at the 1100MX spec 300 ipm X/Y, 230 Z):** probe **~4–5 min**
      (182 points; scaled from the flame bus's MEASURED 3.5 min for 168 points, the path model said 15 and was wrong), isolation **~59 min** (521 in at F9), drill ~1.5 min (89 holes, 3 bits, G37 each), outline ~2 min
      (3 laps, T615); ≈ 1 h 10 min plus tool changes. The probe-map compensation doesn't change it (flame bus: 20.6 min both ways).
      **Checked against the flame bus's MEASURED times** (SLN HA `binary_sensor.tormach_cycle_running`, 12-15 EST): probes
      10:57:38–11:01:06 and 11:51:02–11:54:33 (3.5 min each), isolation 12:18:08–12:39:23 = **21.3 min vs 20.6 estimated (+3 %)**,
      clear 12:40:32–12:43:43 = 3.2 vs 2.7, outline 12:44:26–12:46:29 = 2.0 vs 1.3 (includes its G37). So the isolation
      model holds: carrier isolation **~60 min**; the whole carrier job ≈ 70 min of cycle time plus tool changes.
      Morning, in order:
      0. **12-18: PO-0327 U1 ×10 and PO-0329 F1 ×10 RECEIVED into SLN RB-12** (Scott: they're in RB-12; stock 1371, 1372). PO-0330 blanks ×5 were already in SLN RB-06 (received earlier 12-18, stock 1369). PO-0332 VEML7700 ×2 received into SLN/Florida Staging (stock 1373), 1 taken out as installed (console binder), 1 spare left in the going-to-FL box, label rendered. Left: the LRD half of the chips and fuses once bagged.
         Was: **REMIND SCOTT first thing: receive the 4 carrier POs** (he confirmed U1 + F1 in hand 12-17 evening; blank and
         VEML7700 in hand). Ask which RB holds the AHCT125s, the fuses and the spare VEML7700; blank → RB-06.
         PO-0327 U1 ×10, PO-0329 F1 ×10, PO-0330 blank ×5, PO-0332 VEML7700 ×2 (1 glued in the binder = installed,
         not stock). **Scott splits the extras: half go to LRD, BAGGED AND TAGGED** (Scott 12-17): once the LRD half is
         physically in its own bag, split it into its own StockItem in `SLN/Florida Staging` (loc 503, the 09-20
         precedent: a bag off the shelf is not an earmark), then a label per bag with
         `shop-inventory/scripts/print_part_label.py --stockitem` (template 12): render, look, then `--print` on the
         SLN QL-810W. SLN halves stay in the RB, one label each if the RB has none. Leave what this build uses at SLN.
      1. ~~Caliper the blank~~ **0.056 in** (Scott, 2026-12-17 evening): `blank.thickness_in` 0.056, outline
         `cam.zcut_outline` −0.063 (0.007 past, as planned at 0.059), 3 passes of 0.021 with T615 (12-18); drill stays −0.075.
         Regenerated: same verify state (only map-dependent FAILs + the known check-2 false alarm); probe
         program unchanged, the share copy still matches.
      2. Clamp by the 150 ends only, 150 along X; G54 X/Y at the blank's lower-left corner.
      3. T99: G54 Z0 with PathPilot's Probe-tab Z probe on the copper, **before** the map (flame bus trap).
      4. Run `carrier_probe.ngc` (~4 min); leave G54 alone after.
      5. Claude imports the map, regens, verifies, deploys isolation, drill and outline.
         **Done 12-18:** probe 09:28:36–09:35:12 (6:36 vs 6:35 estimated), 182/182, span 0.0063, map −0.0029..−0.0093
         (picture `~/PCBMill/carrier/probe/probe-map.svg`). The high node reads −0.0029 where Scott set Z0 (pcbmill TRAPS).
         Force-deployed 09:45 (Scott): checks 1/6 = 28 isolation points up to 0.008 past the map's top row, 2 = issue 009.
         Touch-off: T600 at X1.6730 Y1.5300, TOUCH Z −0.0029 (tool page); validate X4.2330 Y0.0800 → −0.0093,
         X2.9530 Y2.1100 → −0.0054. **Read (Scott 12-18): −0.0085 (0.0008 high, the far low corner again, as on the flame bus) and −0.0054 (exact).**
         Kept zwork −0.0035: worst spot still cuts 0.0027 below copper, more than the flame bus's 0.0020 that came out good.
      6. Touch off T600 electrically (T615 and the drills are measured by G37 in their programs), cut isolation → drill (89 holes, 3 bits: T605/606/607) → outline.
         **Done 12-18:** isolation 10:18–11:18 (59:51 vs 58:45 est), drill done 12:43 (9:48 wall clock with 3 tool changes;
         the 1/8 came up as T607 although the library has T608: pcbmill issue 010, fixed for new jobs), outline 12:47–12:50
         (2:40 vs 2:26). UV mask applied between isolation and drill (board off the fixture, back on the work stop);
         mask beaded away in spots after Scotch-Brite + IPA, mostly outside the circle; touch up the cluster by the IC pads.
         No keepout clear (never generated; skipped, the isolation rings each keepout).
      6b. **Open the mask on the pads, board still in its blank on the MDF fixture** (Scott 12-18): P2S, artwork
         `kicad/carrier-mill/fab/carrier-mask-open.svg` (`make_mask_open.py`) in BLANK coordinates, 150 × 100, G54 corner
         bottom-left as on the mill. Pads fitted to the 89 drilled holes (worst 0.002 mm) and checked over the isolation
         toolpath. Order: Mode = the bed in the machine, focus = calipered fixture + board; ALIGN layer off; score
         HOLE-CHECK at low power (each ring centred on its 1/8 hole = disc hasn't moved); TEST rows in the waste strip,
         one setting per row, tin each with the iron; then PADS-large + PADS-mid. Settings are guesses from the 12-08
         test (6 % / 80 mm/s cleared but barely took solder; `docs/laser/co2-mask-test` in the shop repo).
         **Then the acid clean, OFF the fixture** (Scott 12-15 plan, fab guide §7 in sln-ha-config; MDF can't take a dip):
         ferric chloride (InvenTree #1569, SLN WS2-S3) 5–10 s dip, water rinse, citric or vinegar dip for the ferric film,
         rinse, IPA, dry, tin. Try it first on the blank's waste strip (tin one TEST row as lasered, dip the others), then
         pop the disc and dip it. Touch up the bare spots inside the circle with mask first, or the acid etches them too.
         **12-19 test rows (Scott):** first run left only pad outlines = focus (Mode was slats, fixture on the honeycomb;
         Honeycomb + remeasured cleared them). **Neither lasered row tinned well**; a fiberglass pen on a pad made it take
         solder well, scratching with the iron while heating made it take "good enough". So a film is left on the copper.
         More power helped: 12 % tinned better, **15 % / 80 better again but still needed the pen, then took solder really
         well. Decided (Scott 12-19): PADS at 15 % / 80, Honeycomb, then fiberglass pen on every pad.** Ferric dip not
         needed for this board.
      7. Legend on the fiberglass side: `kicad/carrier-mill/fab/carrier-silk.svg` (also in the job's `out/`),
         component side up, not mirrored. **Score, never Engrave**; grey = align only. P2S CO2 15 % / 175 mm/s
         / 1 pass, or F1 Ultra 85 % / 300 mm/s / 30 kHz / 4 passes run twice (shop laser log). Line it up
         on the holes with a jig, not the P2S camera (reads 2–3 % small). Values are on it since 12-17.
- [x] Re-import `kicad/carrier-mill/carrier-mill.step` into Fusion doc `Tonie Rocket Carrier Board` (done 2026-12-17:
      STEP re-exported with the kept pour islands, Carrier Board **v2**, Assy **v76**; same place, no new clash with
      a neighbour; the Bell posts now sit on copper; detail `cad/README.md`, Carrier board in the Assy).

## 4. Test and fit

- [ ] One cut shelf under a hand: does a 100 mm cantilever of 20 ga flex too much?
- [ ] Measure a Tonie's height against the shelf spacing
- [ ] Cover Outer/Core lip-and-groove fit (0.1 mm a side, unproven)
- [ ] Real barrel plug, speaker and switch fit in the bell
- [ ] Buck holds up on ~0.8 A peaks into the 4 Ω speaker
      Off the board, on jumpers (12-17): LM2596 module fed 9 V (bench supply, then the real adapter), set to
      5.0 V on a meter. Load test first: ~6 Ω power resistor across the output, ~0.8 A and ~4.2 W, so a 10 W
      part or short bursts. Then the real load: XIAO + amp + Dayton playing `launch.wav` on Loud, plus flame
      LEDs at the brightness cap; watch the 5 V rail on the Rigol for droop or a XIAO reset at the peaks.
      No amp needed for the worst case: the flame alone (`tools/led-test -e full`, `w`), cap raised until the
      5 V side reads ~1.9 A (the launch worst case in `docs/bom.md`; flame-full-test drew ~1 A at cap 40).
      XIAO on the buck's 5 V with USB unplugged, keys over the shop Wi-Fi (`bench_net.h`). No power resistors
      in InvenTree (RX24 10R 10 W #719 has no stock). Pass: ≥ 4.75 V at the flame, ripple < 100 mV p-p, no
      reset, module touchable after 30 s; note the 9 V input current (T2A fuse, 3 A supply).
- [ ] 22 AWG bends in the ~11 mm from the carrier terminals to the bell wall
- [ ] LAUNCH backlight verdict (bench mockup)
- [ ] CRT button measurement before printing the carrier: spring length when solid (must be under 8.5, its length
      at the stops). Done 12-16: #748 hole centre 2.77 above the case bottom (carrier v29); spring rate 130–140 g at
      3–4 mm; LED Vf no longer needed (strips since v27)
- [ ] CRT button dry fit: does the carrier go in past the gantry mount pad (notched for it, path not proven),
      does the plunger slide on its pins, does the tab trip the lever before the stop posts land,
      do the backlight leads clear the console out of the hood's corner bays, any hot spots through the letters (strip on the back wall since v38)
- [ ] Console bench test before sealing (`docs/console-test.md`, sketch `tools/console-test`, 12-17): sensor
      5 V check first, then button, both strips, sensor, launch flash, wiggle, cross-talk. Hood v38 printed and
      VEML7700 arrived 12-17
- [ ] Countdown styles seen lit through the cover (needs all 109 LEDs wired)

## 5. Firmware (start from `docs/firmware-kickoff.md`, fresh session)

- [ ] Flame and launch on the full 109-LED map (the bench sketch still assumes run C at index 0)
- [ ] Launch sequence synced to `launch.wav` (cue times in `sounds/README.md`)
- [ ] Hold-2 s nightlight, sound switch, button LED glow
- [ ] OTA hotspot (after the decision above)
- [ ] Settings page on that hotspot: brightness limit and Quiet/Loud volume limits, saved in flash,
      under a hard ceiling in firmware (Scott 2026-12-15; `docs/firmware-kickoff.md`)
- [ ] Test launch button on the settings page: full launch at the levels just set (Scott 2026-12-15)
- [ ] Nightlight is a setting on that page, off unless turned on; color, level, timeout there (Scott 2026-12-15)
- [ ] Tune by eye with the cover on

## 6. Assemble

- [ ] Cut L1 and L2 one LED shorter at the bottom (Scott 2026-12-15): L1 18 → 17, L2 17 → 16; tops stay
      at the bus board. The guide and `led_map.csv` already show 109.
- [ ] Solder the strips into the backer (`cad/flame/strip-layout.pdf`), then the bus board
- [ ] Light test, left side + centre (before the right is wired): `tools/flame-left-test`. Needs a
      temporary jumper R1's top data pad → pad C (C is fed from R3 in the full chain); 66 LEDs.
      2026-12-15: jumper on; walk (`w`) lit every LED one at a time. Segments looked dark on a
      bench supply reading 43 mA, which Scott took for the supply's current limit. **With the limit raised,
      `s` PASSED (photo 2026-12-15):** every run its own color, every white entry LED at the right end
      (L1, L3, C, T top; L2 bottom), so the order, direction and the counts L1 17 / L2 16 / L3 8 / C 22 / T 3
      all match `led_map.csv`. **2026-12-16: jumper removed and R1 wired in (Scott)**, so the chain is L1 L2 L3 R1
      (59) and C / T get no data until R2 and R3 are in; `tools/led-test` env `left-r1` drives that chain.
      **R1 is 17 LEDs on the bench, not 18** (CRT green test 12-16: the map's last R1 LED, index 58, does not
      exist; Scott: shortened like L1). **Fixed 2026-12-16:** `TRIM` R1 1 in `strip_layout.py`, map + guide +
      `led_map.h` regenerated. **R2 is 16** (full-flame test below), trimmed the same way: **107 LEDs**
      (C 82..103, T 104..106); the sketches now take run starts from `RUNS` in `led_map.h`.
- [x] **Full-flame test, all 8 runs, PASSED 2026-12-16** (photo): all 8 runs light, every white entry LED
      where it belongs (L1 L3 R1 R3 C T at the top, L2 R2 at the bottom); only fault was R2's count (16, not
      the map's 17: its 17th yellow sat on R3's first LED). The first boot showed nothing because the picture
      was sent once before the flame's 5V was up; the sketch now resends it every 200 ms. Sketch `tools/flame-full-test`, `pio run -t upload`): starts in
      segments (L1 red, L2 green, L3 blue, R1 cyan, R2 yellow, R3 purple, C amber, T pink, first LED of each
      white); `n` one run alone with its last LED dim white to count it; `w` walk; `f` flame; `1`..`8` then
      `[` `]` fixes a run's count live. 5V from the bench supply (~1 A white at cap 40). Then
      `tools/led-test -e full` for the looks, launch and countdown on the whole flame.
- [ ] Carrier: sockets (probe adjacent pins before inserting modules), XIAO, amp, buck set to 5 V
- [ ] Harness and umbilical: flame, button, switch, speaker, 9 V in
- [ ] Bolt shelves and deck to the plate (M4 button heads + nylocks); bell to the deck
- [ ] Charger plug: leads down through the boss until the molding seats; zip tie on the leads under the bell plate
- [ ] Flame onto the back of the plate; cord cover glued (CA) after soldering
- [ ] Full test on the bench before it leaves SLN

## 7. Install (at my grandson's house; Scott installs)

- [ ] Find the stud for both keyholes and the deck screw; SnapToggle anchors as the fallback
