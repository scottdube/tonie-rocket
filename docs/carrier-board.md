# Carrier board: what has to go on it

Written 2026-12-12. Scott is strongly considering a **custom carrier board** (JLCPCB) instead
of perfboard, and wants the board mocked up in **its own Fusion doc**, not the main one (he
plans to move every major component into its own model and then use the intent-driven design
workflow). Sources: pin map in `docs/plans/2026-12-09-tonie-rocket-build.md` (wiring.md
draft, Task "main.cpp"), power in the spec's Electronics section, parts in `docs/bom.md`.

## Fixed interface (so the bell can print before the board exists)

- Hangs face-down under the deck on the bell's **4 × M3 posts at (±28, z −58 / −94)** =
  **56 × 36 mm hole pattern**, post tops at y 55. A custom board takes this hole pattern; its
  outline is free inside the bell cavity at y 55 (cavity size at that height: measure in CAD).
- USB-C on the XIAO must be reachable for flashing with the floor hatch off (straight plug
  ~20–25 mm long).

## Wires leaving the board: 5 terminals, 6 if the Toniebox split moves onto it

| Terminal | Pos | Wires |
|---|---|---|
| 9 V in (from the wall wart lead) | 2 | +9 V, GND |
| Speaker (Dayton DMA45-4, 4 Ω) | 2 | on the amp breakout's own terminal, not the carrier |
| Flame WS2812B strip | 3 | 5 V, GND, DIN |
| LAUNCH console | 4 | button switch, GND, +5 V, DIN. **CRT microswitch (#748) wired NO (Scott, 2026-12-17): COM → GND, NO → BTN, NC unused.** The board has no pull-up (R1 1k is in series only), so firmware sets D0 INPUT_PULLUP and a press reads LOW. NC rejected: a broken or unplugged lead would read as a held press (a launch at power-up, then stuck); with NO it just reads as never pressed. **Console harness and assembly order: `docs/wiring/console-wiring.svg` (2026-12-17).** **Since 2026-12-16 (mill board) DIN = WS2812B data**: one chain, CRT strip 4 pixels then LAUNCH backlight 6, **cut to 5 (Scott, 2026-12-17)** (Launch Button v27). Before that: LED +5 V and LED − switched by a MOSFET (button LED + 3 backlight LEDs) |
| Sound switch (Off/Quiet/Loud) | 3 | Quiet, Loud, GND |
| *Optional:* 9 V out to the Toniebox charger plug | 2 | +9 V, GND, unfused (spec: a rocket fault must not stop charging). Puts the split on the board instead of a splice in the bell. **Lead = the male 5.5 × 2.1 plug pigtail, UltraPoE CT-DCCORD-M, #1201, 12 in leads (Scott, 2026-12-12)**: the plug points up in the deck boss on the bell axis, and its leads come down to the board. The plug sits above the board (y 62–75) and the terminals are underneath, so the leads either go round the rim (11 mm gap to the bell wall), through a small wire hole near the center, or to a terminal on the board's top face. 12 in is far more than the ~5 cm needed: trim |

The 3 × 150 Ω backlight resistors stay at the hood, so the console run stays 4 wires. (Superseded on the mill board 2026-12-16: the console is WS2812B strips, no resistors.)

## On the board

| Block | Parts | Note |
|---|---|---|
| Controller | Seeed XIAO ESP32-S3 | stays a module (USB-C for flashing) |
| Audio | MAX98357A | module (#22) or the chip on a custom board; GAIN floating (9 dB); SD to spare D5 if idle hiss |
| 9 → 5 V | buck, ≥2 A | LM2596 module (#28) is 43 × 21 × 14, the biggest thing on the board; a chip-down buck on a custom board is ~10 × 10 |
| Fuse | T2A 250 V slow-blow square micro fuse, radial (bought 12-12) | **settled 2026-12-13:** 9 V side ahead of the buck, 2 A slow-blow (the fuse Scott bought; the 1.1 A PTC line below was never reconciled with the order list) |
| Button LED driver | AO3400A + 100 Ω gate + 100 k gate→GND | drives button LED + backlight together. **Mill board since 2026-12-16: gone**, U1's spare gate D buffers the console WS2812B data instead (R2 330R in series) |
| Flame data | 330 Ω series + 74AHCT1G125 (3.3 → 5 V) | the plan made the buffer conditional ("if LED 1 flickers"); on a custom board just fit it |
| Flame bulk cap | 1000 µF on 5 V at the flame terminal | |
| Decoupling | 100 nF at the buffer; buck in/out caps if chip-down | |

## LM2596 module #28, read from Scott's photo (2026-12-12)

`docs/reference/lm2596-module-28-top.jpg`, component side up, no ruler in the frame. It is the common blue
LM2596S-ADJ board: IN- / IN+ pads at one short end, OUT- / OUT+ at the other, **minus on the left, plus on
the right** (seen from the component side). It has two unplated Ø3-ish holes on the diagonal, 100 µF 50 V input cap,
220 µF 35 V output cap, "470" inductor, and a blue W103 multi-turn trimmer reachable from the top.
Proportions from the photo: board about 2.0 : 1; pad centres span about 83 % of the width and 93 % of the length.
If the board is 21 wide, that is about 17 × 39 between pad centres. **That is photo scaling, not a measurement.**
The footprint waits for calipers.
**Resolved the same day (Scott: "we have it saved in the kicad library"):** the carrier uses `sln_geo_aux:LM2596_Module_THT` from sln-geo-aux-heat, copied to `kicad/carrier/carrier.pretty`. That board is built and milled with this module. The footprint is 17.75 × 40.5 between pad centres with a 1.0 drill. Pad 1 is IN+, and IN+/OUT+ are on the right, which matches the photo. The other footprint in the shop, 17.6 × 39.8 (`ratgdo_custom:LM2596`, also in animatronic-eyes), was measured off the RED D-SUN module and does not apply here. Module dimensions vary by seller.

## Decided for the KiCad schematic (Scott, 2026-12-12)

**Schematic rev 0.1 built 2026-12-12:** `kicad/carrier/carrier.kicad_sch` (PDF beside it), generated by `kicad/gen_sch.py`. ERC clean, netlist checked pin by pin. How to regenerate: `kicad/README.md`. Terminals as built: J1 9V IN, J2 TONIEBOX (unfused), J3 = the LM2596 module itself (4 pads), J4/J5 XIAO sockets, J6 amp socket, J7 CONSOLE 4-pos (SW, GND, LED+, LED−), J8 FLAME 3-pos (+5V, DIN, GND), J9 SWITCH 3-pos (Quiet, common GND, Loud).

- **Board is ordered from JLCPCB** (2-layer), not milled.
- **Buck = LM2596 module #28 on pin headers**, swappable like the XIAO and amp. A chip-down buck
  was rejected: nothing to swap if it dies, and it needs SMD assembly. The module sets Ø96.
- **Fuse on the 9 V side**, ahead of the buck, so a failed buck blows it too. Was "PTC 1.1 A hold"; since 2026-12-13 it is the **T2A slow-blow square fuse Scott bought 12-12** (9 V peak at launch ~1.25 A, wall wart 1.5 A, so 2 A slow-blow is the short-circuit backstop, not a load limit).
  The Toniebox leg branches off before the fuse and is never fused. Rejected: 2 A on 5 V (doesn't
  protect against the buck failing).
- **Connectors = 3.5 mm screw terminals** (KF350 2-pos, DB301V 3-pos, on hand). JST XH rejected:
  crimps on every wire, and plugs work loose.
- **Toniebox split on the board**: the #1201 pigtail comes down the Ø12 center hole to a 2-pos
  terminal.
- **OTA: the rocket's own hotspot, on demand** (Scott: "flash it once, never get at it again").
  A button gesture at power-up (e.g. hold LAUNCH) starts a softAP for a few minutes for a
  laptop upload; otherwise the radio stays off. No house Wi-Fi. Joining my grandson's network was
  rejected: a stored password and the radio always on break the spec's self-sufficient rule.
  Board consequences: no copper or pour under the XIAO's antenna end. USB access only matters
  for a dead board, and a **right-angle USB-C adapter is allowed** (Scott) if the plug path is tight.

## Not decided (older list; the first four are settled above)

- Modules on a carrier vs chips down (amp, buck). Modules = parts on hand, bigger board.
- Fuse side and rating (above).
- Whether the Toniebox 9 V split lives on the board.
- Connector type: screw terminals (KF350 3.5 mm on hand, 2-pos; DB301V 3-pos) vs JST XH (kit on hand).

## Real-estate scratch (Fusion, 2026-12-12)

Fusion doc **`Tonie Rocket Carrier Board Scratch`** (Shop / Tonie Rocket, v3), outside the main
doc. A study of how much board area is needed. It is not a layout; the layout happens in KiCad.
Images: `cad/out/carrier-board-scratch-bottom.png` (underside), `-iso.png` (inside the bell ref).

- Frame: origin on the bell axis, y up, z = main-doc z + 76 (+z toward the wall). The
  **Bell (ref)** component is a simplified revolve of `cad/bell/bell_geometry.json` with posts,
  plate, speaker magnet, charger plug and umbilical wire entry. It is for reference only and is
  not the printed bell.
- Board: round, user parameter **`BoardDia` = 96**, 1.6 thick, top face at y 55 against the
  posts, 4 × Ø3.2 on the 56 × 36 post pattern. The bell's inside is about Ø118 at y 55, so the
  board leaves about 11 mm all round.
- Parts are blocks hanging under the board (all modules, chosen from what is on hand). Footprint
  areas:

| Block | Size (mm) | Area mm² |
|---|---|---|
| LM2596 buck module | 43 × 21 × 14 | 903 |
| XIAO ESP32-S3, on sockets | 21 × 17.8 × 4.4, under 8.5 sockets | 374 |
| MAX98357 breakout, on sockets, speaker terminal on it | 19.3 × 17.8 × 11.6, under 8.5 sockets | 344 |
| 5 screw terminals (3.5 mm; 4+3+2+2+3 = 14 ways) | 7.6 deep × 10 tall | 391 |
| Small parts block (fuse, MOSFET, buffer, R, C) | 12 × 10 × 2 | 120 |
| 1000 µF cap | Ø10 × 16 | 79 |
| **Total** | | **2,210 = 31 % of a Ø96 board** |

- **The buck sets the diameter.** Its corners sit at r 45.9, so it needs Ø96. Every other part
  fits inside r 41.5 (Ø87 with a margin). The 4 holes on the post pattern alone need about Ø78.
  A chip-down buck would let the board shrink to about Ø88.
- **XIAO and amp on sockets (Scott, 2026-12-12)**: female headers, parameter `SocketH` = 8.5
  (standard 2.54 mm; low-profile ones are about 5). Sockets let either module be swapped.
  The amp breakout carries its own speaker terminal, so the speaker wires land on the amp and the
  carrier has **5 terminals, not 6**. The socketed amp with its terminal is the deepest part,
  down to y 33 (20 mm under the board).
- **What the socketed amp really looks like** (Scott's photo, `docs/reference/max98357-on-sockets.jpg`,
  2026-12-12): the MAX98357A breakout has **one 1×7 header row** (LRC, BCLK, DIN, GAIN, SD, GND,
  Vin) along one edge. It plugs into a single 1×7 female socket, and the green 2-pos speaker
  terminal sits on the opposite edge with its wire entry facing sideways, out past that edge.
  Three things follow:
  1. The amp needs only a 1×7 socket footprint (about 18 × 2.5) on the carrier. Its body can
     overhang low parts or the board edge, the way the photo shows. The scratch block, 11.6 deep
     across the whole footprint, overstates what it takes.
  2. Under the hanging board, the terminal's screws face down, so a screwdriver reaches them from
     below. The wire entry must face open space, so put the terminal edge toward the rim (in the
     scratch it already sits at x −40, toward the rim).
  3. The space under a socketed module (8.5 mm) holds low parts: under the amp, and between the
     XIAO's two rows.
- **USB-C: no clash on sockets.** v2 had the XIAO soldered flat, and a straight plug's overmold
  (taken as 12 × 7) went 0.7 mm into the board. On 8.5 sockets the overmold clears the board
  by 7.8 mm. The port still faces the center: facing outward leaves 11 mm to the bell wall, and a
  plug needs about 25. Interference check v3: nothing touches the board or the parts.
- **Hole for the Toniebox pigtail leads (2026-12-12, after v3):** the red block in the images is
  not a part. It is the USB-C plug keep-out, x −5.5..19.5, u −6..6, hanging 7.8 mm below the
  board on sockets. With the speaker terminal gone (it moved to the amp), x −20..−6, u −20..−6
  is empty, so a lead hole at about (−10, −12), 15 mm off the axis, clears the plug, the
  small-parts block and the switch terminal. The Toniebox-out terminal can sit beside the hole,
  which frees its slot in the back row. A hole dead center also works on sockets, but the leads
  would hang over the USB plug path. Hole size waits on the #1201 cable OD (not measured).
  **Then (Scott, same day): the #1201 plug has about 25 mm of molded jacket below the barrel**, so
  it probably has to go **dead center, through the board**. Rough stack-up (not measured): the
  barrel sticks 10.6 out of the boss, whose top is 16.2 above the deck. That puts the jacket's
  bottom only about 15 mm above the board top, too short for the cable to bend 90° above the board.
  A center hole means the XIAO's USB plug path has to move off the axis (turn or shift the XIAO);
  there is room. **Photo read (`docs/reference/pigtail-1201-plug-ruler.jpg`, plug lying on the mat beside
  its cm scale, so about ±1 mm; calipers not yet):** barrel about 11.5 out of the body; molded
  body Ø about 10, full diameter for about 15 behind the barrel shoulder, then a taper to a
  slotted strain relief about Ø7.5. The molding is **29 mm long, bottom to top (Scott, calipers, 2026-12-12)**;
  his first tape reading was 30, the photo read about 32. The leads are a red/black zip pair.
  On the rough stack-up (shoulder about 40 above the board top), the molding ends about **10 above the
  board**, so the plug itself may not reach the board. That 10 is inside the stack-up's error,
  so plan a **center hole sized for the strain relief (Ø9)** that works either way. If the Ø10
  body turns out to reach the board, open it to Ø11. Settle with the real deck stack-up in CAD.
  **Widest point Ø10.1 (Scott, measured, 2026-12-12).** On the bell side, the bell's top plate already
  has a Ø12 CableHole on the axis (y 75–80), and the charger boss has a Ø12 bore, so the
  molding passes both with 0.95 mm a side. No change there. CAD stack-up: boss top y 98.1,
  molding 29 long, so its bottom lands at about y 69. That is below the bell plate but about 14
  above the board top (y 55): **by the CAD numbers the molding doesn't reach the board.**
  **Carrier: Ø12 center hole anyway** (matches the bell; costs nothing, lets the zip leads
  drop straight through, and covers the plug sitting lower than the CAD says). The 4 posts
  are 33 from the axis, so no clash. **The USB-C keep-out (x −5.5..19.5) crosses the axis, so the
  XIAO moves** so its plug path misses r 6. The KiCad layout does that; the scratch doc is not changed.
- Not checked: M3 screw heads under the board (they clear every block by at least 3.7 mm in x/u
  on paper), routing area, and heat from the buck.
- The other interference, inside Bell (ref) itself, is the simplified plate disc overlapping the
  revolve's top lip. It has no effect on the board.

## Single-sided, milled at SLN: feasibility (2026-12-12)

Scott wants to keep the board **one-sided if possible, so he can mill it at SLN** (Tormach + pcbmill)
instead of ordering V1 from JLCPCB. V1 as laid out is two-layer: 155 F.Cu + 63 B.Cu segments, 138 vias
(127 of them GND stitching), 0.25 mm signals at 0.2 clearance. Checked the same day:

**Fits the shop:**
- Blank: **PATIKIL single-sided 150 × 100 × 0.8 mm, 5 at SLN RB-06** (InvenTree #1082). The Ø96 board
  fits the 100 side with 2 mm a side: enough against the work stop or probe edge-find (0.5 / 0.15),
  not the 3.0 eyeballed margin. The 7 × 10 cm blanks are too narrow, and the 1.5 mm double-sided 100 × 75 are too short.
  0.8 mm is thinner than V1's 1.6; the LM2596 and terminals hang off it (flag, not measured).
- Drills (snap to nearest of 0.813 / 1.181 / 1.588 / 3.175, annulus gate 0.25): LM2596 2.0/1.0 → 1.181,
  0.41 ✓; terminals 2.4/1.2 → 1.181, 0.61 ✓; CP 1.6/0.8 → 0.813, 0.39 ✓; **sockets 1.70/1.0 → 1.181,
  0.26 (passes by 9.5 µm): go to 1.78 pads**. M3 holes 3.2 → 3.175.
- Ø12 centre cutout: pcbmill's outline pass cuts inner cutouts (CW climb, `outline.py`).

**Doesn't fit as is:**
- **U1 74AHCT1G125 SOT-23-5**: 0.95 pitch, 0.6 pads = **0.35 mm gap**, under the 0.4 floor, and pin 2
  (data in) sits between the two GND pins 1 and 3. The V-bit (0.0073 in effective) can cut it, but there's no margin.
  Options: drop the buffer (the plan had it conditional), a through-hole 74AHCT125 (DIP-14), or mill it and see.
- **V1's placement doesn't route on one layer.** `kicad/trial_single_sided.py` re-routes V1's placement
  with mill rules (one copper layer, no vias, 0.45 router clearance, 0.6 signals, SMD treated as on
  the copper side; it writes to /tmp, not the project):

| Trial | Unrouted |
|---|---|
| V1 order, GND as tracks | 12 |
| V1 order, GND left to a pour | 8 |
| signals before power, GND to a pour | 8 (5 signals + 3 on +5V) |
| signals before power, GND as tracks | 17 |

  The knot: the XIAO's wall-side row (J4) fans out to the wall terminals (J7 BTN, J9 QUIET/LOUD, U1→J8),
  while +5V and GND have to reach both the XIAO's front row (J5 5V) and the same wall terminals (J7 +5V/GND,
  J8 +5V, C4). Changing the route order only moves the failures around. Single-sided needs a **re-placement made for one
  layer** (e.g. +5V to the wall loads around the rim, the switch terminal moved, U1/R/Q near the pins they
  serve), plus a few top-side wire jumpers; the space between the XIAO's rows (8.5 mm under the sockets) takes
  a jumper easily. Jumper count after a re-placement is not measured.

## Mill version laid out (2026-12-13): `kicad/carrier-mill/`

Scott: "Yes, lay it out". It's a separate project made by `kicad/gen_pcb_mill.py`, from the same
`gen_sch.py --mill`. V1 (`kicad/carrier/`, JLCPCB, two layers) is unchanged and stays the fallback.

**Result:** every net routed on B.Cu with a GND pour, no vias, no wire jumpers. There are **2 0R
links, both GND**: R11 (7.62) and R12 (10.16, a stitch; the pour also reaches both its ends). DRC
with schematic parity: 0 unconnected, 0 copper or footprint errors, 13 notes (silk only, plus one
0.25 mm +5V stub). pcbmill consolidation: 83 holes on 0.813/1.181/3.175 bits, every ring ≥ 0.25. ERC
0, `check_netlist.py carrier-mill` 0 mismatches. Not milled. Render: `kicad/carrier-mill/plots/carrier-mill-bottom.png`.

**Different from V1, and the firmware has to follow it:**

| XIAO pin | V1 | Mill board |
|---|---|---|
| D0 | BTN | BTN |
| D1 | LED gate (PWM) | **CONSOLE data (WS2812B, through U1 gate D)** (since 2026-12-16) |
| D2 | FLAME data | FLAME data (through U1 gate C) |
| D3 | QUIET | **LOUD** |
| D4 | LOUD | **QUIET** |
| D5 | AMP SD (via JP1, open) | AMP SD (via JP1, open) |
| D8 | I2S BCLK | **I2S LRC** |
| D9 | I2S LRC | **I2S BCLK** |
| D10 | I2S DIN | I2S DIN |
| D6 | not connected | **SDA, light sensor (J10)** (since 2026-12-15) |
| D7 | not connected | **SCL, light sensor (J10)** (since 2026-12-15) |
| 3V3 | not connected | **J10 power** (since 2026-12-15) |

- **J10 LIGHT (2026-12-15, Scott: "add the sensor terminal to the mill carrier")**: a 4-way 3.5 mm
  terminal on the left rim (`terminal_place(4, -100)`), beside the XIAO's D6/D7 end, inside the GND
  rail's arc. Pins **SDA, SCL, GND, 3V3** (silk says so), which is the VEML7700 breakout's VIN GND
  SCL SDA reversed, so the 4 wires run straight. **3V3 only, never 5 V** (confirmed on the real board 2026-12-17: VIN at 5 V put ~5 V on SDA): the breakout's pull-ups go
  to its VIN and the S3 pins are not 5 V tolerant. No pull-ups on the carrier (the breakout has them).
  I2C on D6/D7 (GPIO43/44, the UART0 pins, free because the XIAO's USB is native) rather than
  an analog photocell: neither D6 nor D7 has an ADC, and freeing one would mean moving the sound
  switch off D3/D4 and re-routing the left side. Route: the sensor nets go first in the tail order
  (`DEFAULT_ORDER` 23,24,25,...); routed last they needed a third link (+3V3). Still **2 links, both
  GND**; DRC 0 unconnected, parity 0, same 134 silk-only notes as before; `check_pcb.py` PASS 88 of
  88 pads; ERC 0. The board title and repo link moved from the left rim (Scott's spot, which J10
  now takes) to the empty right rim, title date 2026-12-15. The V1 (JLCPCB) board has no J10.
  Where the sensor goes is in `docs/firmware-kickoff.md` (Scott 12-15: its own small box on top of
  the console, so the button and LAUNCH sign can't light it).

- **Console on WS2812B (2026-12-16, Scott: "Go ahead")**: J7 CONSOLE is **BTN, DIN, GND, +5V**
  (silk says so). D1 → U1 gate D (A 12, Y 11, OE 13 to GND) → R2 330R → J7.2 → CRT strip (4) →
  LAUNCH backlight strip (6). Q1 (AO3400A) and R3 are gone. Before: BTN, LED−, GND, +5V with the
  MOSFET switching LED−. **R2 lies across the top of U1** (pad 1 by U1.11, pad 2 east of the chip)
  so its body bridges CON_IO (J4.2 → U1.12), the way a 0R link would, and CON_DIN runs down the
  old LED corridor to J7.2. With R2 left where the MOSFET's gate resistor was, U1.11 had to cross
  CON_IO: the best of 96 random route orders was all routed with 8 links; most failed BTN_IO.
  Now **3 links: R11 CON_DIN (15.24), R12 GND (7.62), R13 GND (10.16)**, order `DEFAULT_ORDER`
  23,24,25,15,18,... (BTN_IO 4th; 16 random orders did worse). ERC 0, `check_netlist.py` 0
  mismatches, DRC 0 unconnected, parity 0, 133 notes (silk, plus 2 dangling +5V stubs of 0.7 mm,
  harmless), `check_pcb.py` PASS 85 of 85 pads. pcbmill job `~/PCBMill/carrier` re-fed the same
  day: 89 holes, rings ≥ 0.25, 13 sliver FAILs to look at (was 10). The 3D plots
  (`plots/carrier-mill-3d-*.png`) and the Fusion `Tonie Rocket Carrier Board` doc still show the
  MOSFET board; `carrier-mill.step` is current.
- **U1 = SN74AHCT125N (DIP-14)**: gate C drives the flame (A pin 9 = FLAME_IO, Y pin 8, OE pin 10
  to GND), gate D the console since 2026-12-16 (A 12, Y 11, OE 13 to GND).
  Gates A and B have OE and A tied to +5V, outputs not connected. Ordered from Amazon (Bridgold 10 pcs);
  the order isn't confirmed in InvenTree yet.
- **JP1 lies under the XIAO**, diagonally across the three I2S lines (an axial 0R position, 7.62).
  AMP_SD has to cross the I2S bundle in every layout, because the amp has SD between DIN and GND/VIN.
  JP1 makes that crossing. To fit it, pull the XIAO out of its sockets.
- JP1 uses a 7.62 axial footprint (R3 did too, until 2026-12-16). R4 stands upright (2.54). Q1 was SMD on the copper side (gone 2026-12-16). F1 was too until 2026-12-13 (now THT, below).
- **0R links are KiCad 10 jumper-pad footprints** (`jumper_pad_groups`, written into the file by the
  generator), so DRC treats each link as one conductor. Kit #605 (EAONE, SLN Laser Area L2-D4).

**Ruled out on the way** (what killed each is in `docs/TRAPS.md`):
- Pour-only GND and GND routed last both left islands. The fixed rim rail behind the terminals fixed that.
- Routing the I2S bundle outermost line first boxed DIN in.
- AMP SD on D7 (front row) ran under J5 and sealed J5.2/C2.2 off from ground.
- Random route orders before fixing the pin order: they plateau at 4–6 unconnected whatever the order.

**F1 (2026-12-13):** now the T2A square fuse Scott bought, through-hole on the component face: KiCad `Fuse:Fuse_Littelfuse_395Series` (TE5 body 8.5 × 4, pads 2.0 on 1.0 drill at 5.08, snaps to the 1.181 bit, ring 0.41) at (22.5, −31.4), pad 1 (+9V_IN) toward J1, pad 2 (+9V) below. Same spot the 1812 had; router re-ran, DRC unchanged (11 cosmetic, 0 unconnected, parity 0), still 2 GND links. **Check the lead spacing on the real fuse (or a #494 from A3-R7C3) before milling.** V1 (JLCPCB) keeps the 1812 PTC.
Blank: **Scott ordered 1.5 mm single-sided blanks 2026-12-13** (100 × 150; vendor not recorded), because the 0.8 mm PATIKIL stock flexes about 8× more and the LM2596 and terminals load it. The Ø96 board fits the 100 side with 2 mm a side, the same fit as the 0.8 PATIKIL 150 × 100. Silk is
cosmetic: J9's title clips U1's outline, and a few pin labels touch pads.

**J2 turned (2026-12-13, Scott, from the 3D preview):** its wire entry faced C4 (1000 µF, Ø10) 2 mm
away. Now rot 0 at (5.0, −16.5) with the entry toward the centre hole, where the #1201 pigtail comes
down; **mill J2 pin order is 1 GND, 2 +9V_IN** (V1 unchanged), so both pads kept their holes and nets.
The router re-ran 17 segments near J2/U1 (J2's body moved); DRC 12 cosmetic, 0 unconnected, 0
parity, netlist 0 mismatches. The rim terminals keep facing out: about 12 mm to the bell wall, which
Scott judged "probably doable" (not tried).

**Bigger pads (2026-12-13, Scott: "larger than std pads are helpful on these shop made boards"):**
`grow_pads()` runs after routing, so the tracks are identical to the stock-pad route (283 of 283).
Each plated pad grows into the room it has: round up to 2.6 (or drill + 1.6); where a neighbour is
closer, an oval up to 3.0 long across the row. It keeps 1.0 to other pads and 0.55 to other nets'
tracks, and square pin-1 pads are checked by their corners. Each end of an oval grows on its own, so where a track passes one side of a row the pad
reaches out the other side, and the copper sits offset from the hole (KiCad pad offset; the ring
across the row stays 0.30 on the 1.181 bit). The socket rows are mostly 1.78 × 3.0 now (Scott asked,
same day), the DIP 1.6 × 3.0. 11 plated pads stay under 2.3 where tracks pass on both sides
(J4.1, J4.5, J5.1, J5.3, J6.1, J6.2, J6.6 among them); elsewhere 2.5–2.6 round or ovals to 3.0.
The pads show grey in the STEP: that is KiCad's colour for exposed pads, not a finish; the board is bare copper. Q1's SOT-23 pads stayed stock (tracks too close to lengthen them); Q1 is gone since 2026-12-16.
DRC: 0 clearance, 0 unconnected, parity 0, 134 cosmetic silk notes (silk clipped by the larger pads),
`lib_footprint_mismatch` set to ignore (the pads differ from the library on purpose). Growing the
pads before routing failed: TRAPS.md.
The STEP had no pads at all until this day (`--include-pads` was missing): tracks ended at bare holes.
