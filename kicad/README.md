# Carrier board in KiCad

The schematic is GENERATED: edit `gen_sch.py`, not the sheet.

```
cd kicad
python3 gen_sch.py                       # writes carrier/carrier.kicad_sch (+ .kicad_pro the first time)
K=/Applications/KiCad/KiCad.app/Contents/MacOS/kicad-cli
$K sch erc --severity-all -o carrier/erc.rpt carrier/carrier.kicad_sch
$K sch export netlist --format kicadsexpr -o carrier/carrier.net carrier/carrier.kicad_sch
python3 check_netlist.py                 # KiCad's netlist vs what gen_sch.py meant, pin by pin
$K sch export pdf -o carrier/carrier.pdf carrier/carrier.kicad_sch
```

Close KiCad before regenerating (check for `~*.lck` in `carrier/`).

- Pattern is copied from `~/code/deskhack/kicad/gen_sch.py`: symbols are lifted from the
  installed KiCad 10 libraries and embedded, every pin gets a short stub and a net label.
- Derived library symbols (`extends`) are not handled: AO3400A is placed as its parent
  `Q_NMOS_GSD`, 74AHCT1G125 as `74LVC1G125` (same pinout), with the Value set to the real part.
- `check_netlist.py` is the real test. ERC passing does not prove the pins landed where
  intended (see `docs/TRAPS.md`, rotation entry).

State 2026-12-12: rev 0.1 schematic, ERC 0 errors 0 warnings, netlist matches intent
(21 nets + 4 deliberate no-connects: XIAO D6, D7, 3V3, amp GAIN).
**PCB V1 laid out 2026-12-12: DRC 0 violations (errors and warnings), 0 unconnected,
0 schematic-parity issues; every pad checked against carrier.net. Review-ready, NOT ordered.**

LM2596 module = `carrier:LM2596_Module_THT` (from sln-geo-aux-heat, built; 17.75 × 40.5).

## PCB (generated too)

```
cd kicad
P=/Applications/KiCad/KiCad.app/Contents/Frameworks/Python.framework/Versions/Current/bin/python3
$P gen_pcb.py                            # writes carrier/carrier.kicad_pcb, adds the Power net class to .kicad_pro
python3 check_pcb.py                     # every pad's net vs carrier.net, pin by pin: must say PASS
K=/Applications/KiCad/KiCad.app/Contents/MacOS/kicad-cli
cd carrier
$K pcb drc --schematic-parity --severity-all -o drc.rpt carrier.kicad_pcb
$K pcb render --side top    -w 1600 -h 1600 --quality high -o plots/carrier-top.png    carrier.kicad_pcb
$K pcb render --side bottom -w 1600 -h 1600 --quality high -o plots/carrier-bottom.png carrier.kicad_pcb
$K pcb export svg --layers F.Cu,F.Silkscreen,Edge.Cuts --mode-single --fit-page-to-board --exclude-drawing-sheet -o plots/carrier-front-copper-silk.svg carrier.kicad_pcb
$K pcb export svg --layers B.Cu,B.Silkscreen,Edge.Cuts --mode-single --mirror --fit-page-to-board --exclude-drawing-sheet -o plots/carrier-back-copper-silk.svg carrier.kicad_pcb
$K pcb export pdf --layers F.Cu,B.Cu,F.Silkscreen,B.Silkscreen,F.Fab --common-layers Edge.Cuts --mode-multipage --include-border-title -o plots/carrier-plots.pdf carrier.kicad_pcb
```

Run DRC inside `carrier/`, next to the .kicad_sch: elsewhere the parity check is skipped
without a word (TRAPS.md). Hand edits in KiCad are lost at the next `gen_pcb.py` run: move a
part in `PLACE`, re-run, re-check.

- **Fab:** JLCPCB, 2 layers, 1.6 mm, 1 oz. Rules in the board: clearance 0.2, track min 0.2,
  edge 0.5, via 0.6/0.3. Net classes: Default 0.25, Power 1.0 (+9V_IN, +9V, +5V, GND).
- **Outline:** Ø96 circle; Ø12 routed cutout at the centre for the Toniebox pigtail
  (#1201 molding Ø10.1), drawn on Edge.Cuts, so F8 cannot delete it; a Ø16 copper keepout
  round it. 4 × M3 NPTH Ø3.2 at (±28, ±18) = the bell's 56 × 36 posts, Ø7 keepout each (the
  post / an M3 washer; the skill says ~6.5). The holes are the schematic's H1–H4.
- **Routing:** everything is routed, by `gridroute.py` (a small A* grid router written for
  this board: no autorouter is installed). Power: +9V_IN, +9V, +5V, the GND trunk J1/J3/J6/J5/J2
  at 1.0 mm; +5V to U1/C3 and LED_K 0.5; signals 0.25. GND pour on both layers (thermal
  reliefs, 0.6 spokes, 0.3 clearance, islands removed) + 127 stitching vias on a 6.5 mm grid,
  each kept only if both pours reach it. The router never rips up, so `ROUTE_PLAN` order matters.
- **Silk:** function label on every terminal pin, a title per terminal (J1 9V IN, J2 TONIEBOX,
  J7 CONSOLE, J8 FLAME, J9 SWITCH), "Tonie Rocket carrier V1 2026-12-12" on both sides,
  IN+/IN-/OUT+/OUT- at the module (its own footprint text), WALL ^ / FRONT v, "COMPONENT SIDE
  DOWN", "THIS SIDE UP (toward the plate)" on the solder side. XIAO outline on F.Fab only.

### Orientation: how the KiCad view maps to the bell

The board hangs **component side DOWN** from the 4 bell posts (solder face up against the
post ends at bell y 55; component face at y 53.4).

- KiCad's **front (F) view = lying under the rocket looking UP**, wall at the top of the
  picture. No mirroring in that view: KiCad +x = main-doc world +x; KiCad +y (down the
  screen) = toward the rocket's **front** (world −z); KiCad −y = the **wall**. Board centre =
  bell axis (world x 0, z −76). Posts at world (±28, z −58/−94) = KiCad (±28, ∓18).
- Standing in front of the rocket, world +x is on **your left**, so KiCad's right half is on
  your left. The 3D "bottom" render is the solder side seen from above (mirrored).
- The 56 × 36 pattern also fits rotated 180°: nothing keys it. Fit it with the WALL ^ mark
  toward the wall.

**Height below the board** (component side, bell numbers from `cad/README.md`):
~49.8 mm over the speaker (DMA45-4 magnet top at y 3.6, Ø40 centred at KiCad (0, +8));
~77 mm elsewhere to the floor (floor top y −24); the floor bosses at r 63 reach y −16.
Tallest parts: amp on 8.5 sockets + its terminal ~20, LM2596 ~14 + headers, C4 16,
XIAO 8.5 + 4.4. Everything clears by 28 mm or more. Leads poke ~2 mm up out of the solder side:
trim them flush. The bell's inner wall is ~11 mm beyond the board rim (Ø118 at y 55).

**Where the cables come from and where the terminals went** (compass angle in the F view,
0 = toward the wall, + = clockwise = toward KiCad +x):

| Terminal | Pins (silk) | Position | Cable comes from |
|---|---|---|---|
| J1 9V IN | +9V GND | rim, +24° | umbilical (wall side) |
| J7 CONSOLE | BTN GND +5V LED- | rim, −8° | umbilical (wall side) |
| J8 FLAME | +5V DIN GND | rim, −33° | umbilical (wall side) |
| J9 SWITCH | QUIET GND LOUD | rim, −56° | floor-hatch switch |
| J2 TONIEBOX | +9V GND | beside the centre cutout, entry facing it | down the centre hole |

- The 9 V lead, the flame wires and the console wires all arrive through the umbilical
  WireChannel (Ø10, world x 0, z −26 → −3), which opens into the cavity at about KiCad
  (0, −50), ~7 mm below the board. So J1, J7 and J8 sit on the wall arc round it.
- The sound switch is in the floor hatch slot, "toward the wall" (spec). The docs do not say
  left or right: J9 is on the wall arc's left end, next to J8.
- J2 is NOT at the rim on purpose: its cable is the Toniebox pigtail coming down the centre
  hole, so the terminal faces the hole (body front ~5.5 mm from the hole edge).
- Wire entries face out radially; the screws face down (component side).

### Placement notes

- **XIAO ESP32-S3** on two 1×7 sockets J4/J5, centred at (−20, 0), rows 15.24 apart (600 mil:
  measure the real XIAO before ordering), USB-C end toward the centre cutout. The XIAO plugs in
  front side down (away from the board). **USB-C is not reachable when fitted, on purpose:**
  firmware is OTA (the rocket's on-demand hotspot); pull the XIAO to flash it by cable.
- **Antenna:** the XIAO ESP32-S3 (non-Sense) has no PCB or ceramic antenna, only a U.FL
  connector ("U.FL-R-SMT1", bottom-left of the front, Seeed wiki) and an FPC antenna in the
  box. So no keepout is needed and the pour runs under the XIAO. The U.FL sits at the XIAO
  corner near KiCad (−30, −8) (silk "<- U.FL"), toward H1. **Stick the FPC antenna on the
  printed bell's inner wall on the KiCad-left / wall-left side, below the board level, away
  from the steel plate and steel deck above.** Check the antenna's pigtail reaches (~15–25 mm).
- **MAX98357A** on a 1×7 socket J6 at x 11, LRC at the wall end; the breakout and its own
  speaker terminal stand out toward +x (between H2 and H4). JP1 (SD jumper) sits under it.
- **LM2596 module** across the front band, IN end on the right (IN+ front-right, fed from F1
  around the right rim outside H2/H4), OUT+ front-left. Its corners reach r 45.9: it sets the Ø96.
- C2 (100 nF) 2.7 mm from the XIAO 5V pin, C1 (220 µF) next to it; C3 at U1 VCC; C4 (1000 µF)
  between J8 and J7 on the flame +5V; F1 between J1 and IN+.

### Open before ordering (for Scott)

- XIAO row pitch 15.24 is taken from the XIAO family drawing, not measured on the S3.
- Amp breakout: confirm its body and speaker terminal stand toward +x when LRC is at the wall
  end (read off `docs/reference/max98357-on-sockets.jpg`), and that the speaker leads reach.
- Nothing keys the 180° fit (WALL ^ silk only). An offset post or a notch would.
- H1–H4 and JP1 are `in_bom yes` in the schematic (gen_sch.py); the board follows it for
  parity. Probably want `in_bom no` there (a schematic change: not made).
- Socket pads are the stock 1.70 mm (fine at JLCPCB; the milled-board 1.78 rule does not apply).
- The flame +5V runs on 1.0 mm tracks (~2 A on 1 oz); the flame's real current is not set yet.
- ~11 mm from the terminal wire entries to the bell wall: enough to bend 22 AWG? Try it.
- Nothing printed or fitted yet: board outline and posts not yet checked against the bell
  model by DXF export.

## One-sided mill version (`carrier-mill/`, 2026-12-13)

Same schematic generator with `--mill` (different pin map, DIP-14 buffer, J7 = BTN, DIN, GND, +5V with
the console on WS2812B through U1 gate D since 2026-12-16 (no MOSFET), and since
2026-12-15 a fifth terminal **J10 LIGHT** = SDA (D6), SCL (D7), GND, 3V3 for a VEML7700 on the left rim:
see `docs/carrier-board.md`, "Mill version laid out"). The board is `gen_pcb_mill.py`: placement in `PLACE`,
route order in `ROUTE_PLAN` (the first `PINNED` entries fixed, the rest in `DEFAULT_ORDER`), the
single-layer router is `gridroute.py` in jumper mode. Links come out of the route, so it is two passes:

```
cd kicad
P=/Applications/KiCad/KiCad.app/Contents/Frameworks/Python.framework/Versions/Current/bin/python3
K=/Applications/KiCad/KiCad.app/Contents/MacOS/kicad-cli
python3 gen_sch.py carrier-mill --mill            # pass 1 schematic (no links)
(cd carrier-mill && $K sch erc --severity-all -o erc.rpt carrier-mill.kicad_sch \
  && $K sch export netlist --format kicadsexpr -o carrier-mill.net carrier-mill.kicad_sch)
python3 check_netlist.py carrier-mill
$P gen_pcb_mill.py                                 # routes, writes carrier-mill/links.json
python3 gen_sch.py carrier-mill --mill --links     # pass 2: the links become R11.. "0R link"
# ERC + netlist + check_netlist again, then:
$P gen_pcb_mill.py                                 # same route (deterministic), links placed
(cd carrier-mill && $K pcb drc --schematic-parity --severity-all --refill-zones --save-board \
  -o drc.rpt carrier-mill.kicad_pcb)                # refill with the project's rules and save
```

If `kicad-cli` hangs (even `$K version`), prefix it with `KICAD10_3RD_PARTY=<empty folder>`: an
iCloud-evicted plugin icon in `~/Documents/KiCad/10.0/3rdparty` blocks its start-up (TRAPS.md).

Search a new order after a placement change: `SEARCH=1 ORDER_SEED=n $P gen_pcb_mill.py /tmp/x.kicad_pcb`
prints `SCORE unconnected failed hops`. Give a scratch path: every run without `SEARCH` rewrites
`carrier-mill/links.json`. `NOPOUR=1` skips the pour (faster renders). **`unconnected` counts each hop
twice** (a hop is two pads joined only by a future link), so `6 0 3` is fully routed with 3 links.
`SAVEB=<path>` saves the search board, for a `kicad-cli pcb drc` look at what is open.
Link symbols are spaced 22.86 on the sheet (were 15.24 until 2026-12-16: two links of different
nets touched there and shorted CON_DIN to GND in the netlist; ERC calls it multiple_net_names).

**Legend (2026-12-17):** the silk is lasered onto the fiberglass side (Scott, nearly every board),
so it is a real layer. Every R, C and F carries "R2 330R" beside its body (`value_labels`, links read
"R11 link", F1 "F1 T2A"; J10's title reads "J10 LIGHT SENSOR", Scott 12-17), and `fix_silk_text` moves any text that clashes with a pad or other silk
(KiCad's exact shapes; filled courtyards via `GetCourtyard`, since an outline's shape is only its border).
DRC must show 0 silk_overlap and no text in silk_over_copper; the 120 left are part outlines crossing pads.
Laser file: `python3 kicad/make_carrier_silk.py` → `carrier-mill/fab/carrier-silk.svg` (copied to the
pcbmill job's `out/`): black = Score, grey outline + holes = align only. Settings in
`~/code/docs/laser/README.md` (P2S CO2 15 % / 175 mm/s; F1 fiber 85 % / 300 mm/s / 30 kHz / 4 passes, twice).
Copper and drill unchanged by any of it (B.Cu Gerber compared at 1000 dpi: 0 px).

**Pour islands kept (2026-12-17):** `add_gnd_pour` uses island removal NEVER (was ALWAYS): a removed
island is un-isolated blank copper on a milled board (`docs/TRAPS.md`). The job runs at isolation 0.036.
Fab files: `kicad-cli pcb export gerbers --layers B.Cu,Edge.Cuts --no-protel-ext -o fab/` and
`kicad-cli pcb export drill --format excellon --drill-origin absolute --excellon-units in -o fab/` (merged PTH/NPTH).
The STEP below was re-exported after the pour change (2026-12-17) and is in Fusion as Carrier Board v2.

STEP for Fusion: `carrier-mill/carrier-mill.step` (2026-12-13, re-exported 2026-12-15 with J10 and
2026-12-16 for the console strips, 2026-12-17 for the kept pour islands and again for the value legend;
the Fusion doc `Tonie Rocket Carrier Board` v4 holds the legend one), origin = board centre (`--user-origin 150x100mm`),
1.5 mm board, tracks, pour and silk included (silk since 2026-12-13: without `--include-silkscreen` the STEP has none; pads since the same day: without `--include-pads` every track ends at a bare hole, which Scott read as missing pads). KiCad's +Z is the component side, so flip it in Fusion: the
board hangs component side down. **The modules are in it** (since 2026-12-13): the MAX98357A, XIAO
ESP32S3 PLUS and LM2596 models exported from Scott's Fusion docs into `carrier-mill/3d/` (sources and
offsets in `MODELS` in `gen_pcb_mill.py`), each on its socket/header height, checked against the model
silk in `plots/carrier-mill-3d-top.png` / `-iso.png`. F1 (TE5 square fuse, `Fuse_Littelfuse_395Series`, since 12-13) has no KiCad model;
it borrows the BelFuse 0ZRE radial PTC body, turned onto its pads (`F1_MODEL_ROT`). Known model quirks: the LM2596 model's pads are 39.9 × 16.9 vs the proven footprint's
40.5 × 17.75 (model centred); the XIAO model (from the Info Orbs doc) has a solid hanging 7.5 mm under
its USB-C end that a bare XIAO doesn't have, clear of every carrier part.
In Fusion it is the linked doc `Tonie Rocket Carrier Board`, placed in the Assy at (0, 55, −76), rotate_x +90
(`cad/README.md`, Carrier board in the Assy).
```
$K pcb export step --subst-models --include-tracks --include-pads --include-zones --include-silkscreen --no-dnp --force \
  --user-origin 150x100mm -o carrier-mill/carrier-mill.step carrier-mill/carrier-mill.kicad_pcb
```
