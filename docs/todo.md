# Tonie Rocket: to-do to assembly

Started 2026-12-13 from the open items scattered through the spec, `cad/README.md`, `kicad/README.md`,
`docs/carrier-board.md`, `docs/firmware-kickoff.md`, `docs/bom.md` and `docs/order-list.md`.
**This is the one list; tick items here and keep the detail in those docs.** Items marked
*(check)* are ones the docs don't say are done or not done.

## 1. Decisions (Scott's call)

- [ ] **Idle look:** pale sky blue breathing (#22343B, liked on the bench 12-13) instead of "flame off"?
- [ ] **Brightness cap** for 111 LEDs: ~600 mA proposed 12-12, not decided (sets the flame +5V current).
- [ ] **Updates without Wi-Fi:** the rocket starts its own hotspot for OTA. How is it started (e.g. a long
      press) and when does it shut off?
- [ ] **Countdown on the flame:** digits, steps, pulses or none. Decide after seeing it lit on all 111 LEDs.
- [ ] **Quiet / Loud volume levels:** set by ear once it plays through the Dayton.
- [ ] **Which carrier board:** the one-sided mill version cut at SLN (blanks ordered 12-13) or the JLCPCB V1?
      The docs read as "mill", but V1 was never formally dropped.
- [ ] **Shelf and deck color:** the spec says "white overall" and red only on the nose and fins, so white unless you say otherwise.
- [ ] **Edge trim:** length (perimeter not measured) and color (dark grey in the BOM).

## 2. Buy

Arrived: clear PETG, white PETG HF, WS2812B 144/m strip (12-12); LED button, T2A fuses (12-12).
On the way: SN74AHCT125N buffer (12-14), 1.5 mm single-sided blanks (ordered 12-13).

- [ ] Mini toggle ON-OFF-ON (SPDT, center off, 6 mm bushing): the Off / Quiet / Loud switch
- [ ] 9 V 3 A wall supply, 5.5 × 2.1 barrel, center positive, UL listed
- [ ] 5.5 × 2.1 male barrel plug, **long barrel**, for the charger boss (measure before printing the boss)
- [ ] Self-etching primer ×2; SprayMax 2K gloss white ×2, red ×1; silver paint pen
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
- [ ] Top bracket (16 ga hat channel): cut, bend, plug-weld to the plate
- [ ] Drill S4's 3 holes at y 589 in the cut plate
- [ ] Drill the deck's 4 bell-screw holes through the printed jig
- [x] Gantry deck bent
- [ ] Bend the shelves (bend allowance is Fusion's default, untested)

Paint (parts painted apart, bolted on after; needs the primer and 2K from the buy list; respirator for 2K)
- [ ] **Before painting the fuselage:** drill S4's holes and plug-weld the top bracket (it is painted with the plate)
- [ ] Fuselage: degrease, self-etching primer, 2K white; mask, red nose and fins; silver porthole ring
- [ ] Gantry deck: primer + 2K
- [ ] Shelves ×5: primer + 2K (after deburr, blast, bend)

Prints
- [ ] Flame backer (white) + cord cover *(check: printed on flame print day 12-13?)*
- [ ] Flame cover Outer + Core (clear). **Fuzzy skin on the side walls** (Bambu: Contour, outer walls only)
- [ ] Bell, bell floor, charger boss
- [ ] Launch console, bottom cover, backlight hood, raceway covers
- [ ] Deck drill jig *(check: printing 12-11)*

Boards
- [ ] Mill the flame bus board (`kicad/flame-bus/`)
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
- [ ] Tune by eye with the cover on

## 6. Assemble

- [ ] Solder the strips into the backer (`cad/flame/strip-layout.pdf`), then the bus board
- [ ] Carrier: sockets (probe adjacent pins before inserting modules), XIAO, amp, buck set to 5 V
- [ ] Harness and umbilical: flame, button, switch, speaker, 9 V in
- [ ] Bolt shelves and deck to the plate (M4 button heads + nylocks); bell to the deck
- [ ] Flame onto the back of the plate; cord cover glued (CA) after soldering
- [ ] Full test on the bench before it leaves SLN

## 7. Install (at my grandson's house; Scott installs)

- [ ] Find the stud for both keyholes and the deck screw; SnapToggle anchors as the fallback
