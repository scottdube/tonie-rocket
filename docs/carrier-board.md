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
| LAUNCH console | 4 | button switch, GND, LED +5 V, LED − (switched by the MOSFET; button LED + the 3 backlight LEDs in parallel) |
| Sound switch (Off/Quiet/Loud) | 3 | Quiet, Loud, GND |
| *Optional:* 9 V out to the Toniebox charger plug | 2 | +9 V, GND, unfused (spec: a rocket fault must not stop charging). Puts the split on the board instead of a splice in the bell. **Lead = the male 5.5 × 2.1 plug pigtail, UltraPoE CT-DCCORD-M, #1201, 12 in leads (Scott, 2026-12-12)**: the plug points up in the deck boss on the bell axis, and its leads come down to the board. The plug sits above the board (y 62–75) and the terminals are underneath, so the leads either go round the rim (11 mm gap to the bell wall), through a small wire hole near the center, or to a terminal on the board's top face. 12 in is far more than the ~5 cm needed: trim |

The 3 × 150 Ω backlight resistors stay at the hood, so the console run stays 4 wires.

## On the board

| Block | Parts | Note |
|---|---|---|
| Controller | Seeed XIAO ESP32-S3 | stays a module (USB-C for flashing) |
| Audio | MAX98357A | module (#22) or the chip on a custom board; GAIN floating (9 dB); SD to spare D5 if idle hiss |
| 9 → 5 V | buck, ≥2 A | LM2596 module (#28) is 43 × 21 × 14, the biggest thing on the board; a chip-down buck on a custom board is ~10 × 10 |
| Fuse | PTC resettable, ~2 A hold | **open:** BOM puts it on the 5 V side at 2 A; the wiring draft puts 1.1 A on the 9 V side ahead of the buck. Pick one |
| Button LED driver | AO3400A + 100 Ω gate + 100 k gate→GND | drives button LED + backlight together |
| Flame data | 330 Ω series + 74AHCT1G125 (3.3 → 5 V) | the plan made the buffer conditional ("if LED 1 flickers"); on a custom board just fit it |
| Flame bulk cap | 1000 µF on 5 V at the flame terminal | |
| Decoupling | 100 nF at the buffer; buck in/out caps if chip-down | |

## Decided for the KiCad schematic (Scott, 2026-12-12)

- **Board is ordered from JLCPCB** (2-layer), not milled.
- **Buck = LM2596 module #28 on pin headers**, swappable like the XIAO and amp. A chip-down buck
  was rejected: nothing to swap if it dies, and it needs SMD assembly. The module sets Ø96.
- **Fuse = PTC 1.1 A hold on the 9 V side**, ahead of the buck, so a failed buck trips it too.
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
