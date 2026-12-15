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

## 1. Decisions (Scott's call)

- [ ] **Idle look:** pale sky blue breathing (#22343B, liked on the bench 12-13) instead of "flame off"?
- [ ] **Brightness cap** for 111 LEDs: ~600 mA proposed 12-12, not decided (sets the flame +5V current).
- [ ] **Updates without Wi-Fi:** the rocket starts its own hotspot for OTA. How is it started (e.g. a long
      press) and when does it shut off?
- [ ] **Countdown on the flame:** digits, steps, pulses or none. Decide after seeing it lit on all 111 LEDs.
- [ ] **Quiet / Loud volume levels:** set by ear once it plays through the Dayton.
- [ ] **Auto dimming:** by time (clock set from the phone), by a light sensor, or none? A sensor needs a
      terminal, now on the mill carrier (J10, 12-15), so the board no longer waits on this
      (`docs/firmware-kickoff.md`).
- [ ] **Which carrier board:** the one-sided mill version cut at SLN (blanks ordered 12-13) or the JLCPCB V1?
      The docs read as "mill", but V1 was never formally dropped.
- [x] **Shelf and deck color: black** (Scott, 2026-12-13). Fuselage stays white with a red nose and fins.
- [x] **Charger post: how the barrel plug is held** (Scott approved, modeled 2026-12-13, Charger Boss v2).
      The #1201 pigtail's barrel matches the OEM pin, so the molding sits FLUSH with the post top in a
      Ø10 bore (v3: molding just over Ø9); a cone seat lower down catches the molding's taper (no push-down, sets the height);
      a zip tie on the leads under the bell plate stops pull-up. No glue. Detail: `cad/README.md`, ChargerBoss.
      Seat height is from the photo (±1 mm): test-fit the printed boss, move the seat if needed.
- [ ] **Edge trim:** length (perimeter not measured) and color (dark grey in the BOM).

## 2. Buy

Arrived: clear PETG, white PETG HF, WS2812B 144/m strip (12-12); LED button, T2A fuses (12-12).
On the way: SN74AHCT125N buffer (12-14), 1.5 mm single-sided blanks (ordered 12-13).

- [ ] Mini toggle ON-OFF-ON (SPDT, center off, 6 mm bushing): the Off / Quiet / Loud switch
- [ ] 9 V 3 A wall supply, 5.5 × 2.1 barrel, center positive, UL listed
- [x] ~~Long-barrel plug~~ not needed: the #1201 pigtail's barrel matches the OEM pin length (Scott, 2026-12-13)
- [ ] Self-etching primer ×2; SprayMax 2K gloss white ×2, red ×1, **black ×1–2** (5 shelves + deck); silver paint pen
- [ ] Rubber U-channel edge trim for 1.5–2 mm sheet, ~3 m
- [ ] M4 nylock ×17 (25 pack)
- [ ] M3 × 8 pan/socket ×3 (backer to cover); M3 × 12 button ×2 + M3 nylock ×2 (console)
- [ ] Check stock, else buy: M3 × 8 button ×4 (bell to deck), M3 × 8 flat ×5 (bell floor, console
      cover), M3 × 6 pan ×4 (board to posts), M3 × 8 pan + nut ×4 (speaker)

## 3. Make

Steel
- [x] Fuselage plate cut (12-11)
- [x] Four shelves plasma cut (12-13)
- [ ] **Cut the fifth shelf** (the 4-up nest was one short): Setup1 in doc `Tonie Rocket Shelf`, or `cad/out/shelf-flat-20ga-halfmoon.dxf`
- [x] Gantry deck cut
- [x] Fuselage plate and gantry deck deburred and bead blasted (by 12-13)
- [ ] Shelves (all five): deburr (round the arc edges, kid height) and bead blast
- [ ] Top bracket (16 ga hat channel, `cad/out/top-bracket-flat.dxf`, blank 177.6 × 115, 4 bends,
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
- [ ] Flame cover Outer `flame-cover-outer.3mf` + Core `flame-cover-core.3mf`, clear, face down.
      **Fuzzy skin on the side walls** (Bambu: Contour, outer walls only)
- [ ] Flame cord cover `flame-cord-cover.3mf` (CA'd on after the soldering)
- [ ] Bell `bell.3mf` (lid down, no support)
- [ ] Bell floor `bell-floor.3mf` (speaker pocket, switch)
- [ ] Charger boss `charger-boss.3mf`: v2 printed 12-14 (bore too loose, plug 2 mm low); **v4** = Ø10 bore, seat up 2 mm, 3 mm shorter above the flange. Reprint and check the plug is flush
- [ ] Launch console `launch-console.3mf` (10 objects: red face, black core, white letter skins)
- [ ] Launch console bottom cover `launch-bottom-cover.3mf`
- [ ] LAUNCH backlight hood `launch-backlight.3mf` (white)
- [ ] Raceway `launch-raceway.3mf` + snap covers `launch-cover-deck.3mf`, `launch-cover-gantry.3mf`
- [ ] Deck drill jig `deck-drill-jig.3mf` *(check: was printing 12-11)*
- [ ] Launch drill jig `launch-drill-jig.3mf` (the gantry flange's 2 × Ø3.4)
- [ ] **14 mm stud spacer** behind the plate at the deck screw (Ø14 × 14, Ø5 bore): no print file yet

Boards
- [ ] **Mill the flame bus board TOMORROW 2026-12-15 at SLN** (Scott: the flames wait on it). pcbmill job
      `~/PCBMill/flamebus` is built and passes everything that can run before probing; the probe program
      `flamebus_probe.ngc` is already on the Tormach share. At the mill:
      1. Blank: a 0.8 mm PATIKIL 150 × 100 (SLN RB-06), **150 side along X**, waxed. **Caliper its thickness**;
         the job assumes 0.0315 in and profiles to −0.050 (re-set `blank.thickness_in` and `cam.zcut_outline`
         if it is over ~0.035). G54 X0 Y0 = the blank's **lower-left corner**. The probe grid's bottom row is 0.12 in above that edge (was 0.05, moved 12-15 so a blank skewed up to ~1.5° toward +X still has every probe on copper). The job uses only the bottom
         115 × 24 mm band, so the rest of the blank stays whole.
      2. Probe (T99), `pcbmill probe-import --from-mill`, `touchoff`, `regen`, then
         `pcbmill clear all --tool 0.125 --depth -0.003 --tool-number 610 --electrical` (one program for all
         10 areas, ONE tool change; `--tool-number 610` always, the default is the outline tool;
         `--electrical` = no G37, no bias, plunge exactly −0.003: 0.0014 of 1 oz copper + 0.0015, the worst
         probe-map point pcbmill accepts; was −0.005, margin for the ETS error the electrical touch-off
         removes, Scott 2026-12-14; a speck left → rerun the clear at −0.004 BEFORE the outline), then `verify`, `deploy`. Deploy ships
         `flamebus_clear_comp.ngc` with the rest, and refuses it if it is older than the probe map.
      3. **Touch off T600 (V-bit) AND T610 (1/8 end mill) electrically, both before any cutting**, at the
         node `pcbmill touchoff` names, typing its z (Scott 2026-12-14: the end mill too, not G37). Do T610
         now because after isolation the copper under the node may be cut off from the meter clip. The
         TTS holder keeps the length when tools swap.
         **Measure the ETS bias while T610 is in** (Scott: the ETS would be better if we got it right; the
         0.0041 in pcbmill has no recorded measurement): note H610 from the tool table, MDI `G37 H610`
         3 times noting each new H610, then type the touched-off value back in (or touch off again).
         Bias = G37 reading − electrical; the scatter of the 3 says whether the ETS can be trusted.
      4. Run in this order: **`flamebus_back_comp` (isolation, T600) → `flamebus_clear_comp` (T610, about
         3 min) → `flamebus_outline_comp` (T615, 0.0945 fishtail, G37 in-program as usual; lap 1 at F15,
         laps 2–3 at F30 since 2026-12-14)**. Clearing goes before the outline so the board is still held.
         **Skip the drill program:** its 2 holes (H1 in the GND rail, H2 in the 5V rail) exist only so
         pcbmill's mirror and frame checks have something to prove (`kicad/gen_bus_mill.py`, HOLES).
         Cutting ≈ 31 min (isolation 26, clear 3, outline 1.5); about 2 h at the mill with probing.
      5. Check: no floating copper should be left (`kicad/check_bus_islands.py` = 0 islands, end mill ≥ 0.23
         from copper; picture `kicad/flame-bus/plots/islands-cleared.png`). Verify's 3 "PLANNED" sliver lines
         and its 10 rule-area lint warnings are these clearings, expected.
- [ ] Mill the carrier (`kicad/carrier-mill/`) when the blanks arrive

## 4. Test and fit

- [ ] One cut shelf under a hand: does a 100 mm cantilever of 20 ga flex too much?
- [ ] Measure a Tonie's height against the shelf spacing
- [ ] Cover Outer/Core lip-and-groove fit (0.1 mm a side, unproven)
- [ ] Real barrel plug, speaker and switch fit in the bell
- [ ] Buck holds up on ~0.8 A peaks into the 4 Ω speaker
- [ ] 22 AWG bends in the ~11 mm from the carrier terminals to the bell wall
- [ ] LAUNCH backlight verdict (bench mockup)
- [ ] Countdown styles seen lit through the cover (needs all 111 LEDs wired)

## 5. Firmware (start from `docs/firmware-kickoff.md`, fresh session)

- [ ] Flame and launch on the full 111-LED map (the bench sketch still assumes run C at index 0)
- [ ] Launch sequence synced to `launch.wav` (cue times in `sounds/README.md`)
- [ ] Hold-2 s nightlight, sound switch, button LED glow
- [ ] OTA hotspot (after the decision above)
- [ ] Settings page on that hotspot: brightness limit and Quiet/Loud volume limits, saved in flash,
      under a hard ceiling in firmware (Scott 2026-12-15; `docs/firmware-kickoff.md`)
- [ ] Test launch button on the settings page: full launch at the levels just set (Scott 2026-12-15)
- [ ] Nightlight is a setting on that page, off unless turned on; color, level, timeout there (Scott 2026-12-15)
- [ ] Tune by eye with the cover on

## 6. Assemble

- [ ] Solder the strips into the backer (`cad/flame/strip-layout.pdf`), then the bus board
- [ ] Carrier: sockets (probe adjacent pins before inserting modules), XIAO, amp, buck set to 5 V
- [ ] Harness and umbilical: flame, button, switch, speaker, 9 V in
- [ ] Bolt shelves and deck to the plate (M4 button heads + nylocks); bell to the deck
- [ ] Charger plug: leads down through the boss until the molding seats; zip tie on the leads under the bell plate
- [ ] Flame onto the back of the plate; cord cover glued (CA) after soldering
- [ ] Full test on the bench before it leaves SLN

## 7. Install (at my grandson's house; Scott installs)

- [ ] Find the stud for both keyholes and the deck screw; SnapToggle anchors as the fallback
