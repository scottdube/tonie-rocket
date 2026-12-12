# tonie-rocket

Flat steel rocket-silhouette wall shelf for my grandson's (grandson, 3½) Toniebox and ~20 Tonies,
with a 3D-printed launch deck and a lit, sounding printed flame. Built at SLN, lives at
my grandson's house: **must be self-sufficient, no Wi-Fi/HA.** Opened 2026-12-09.

- Spec: `docs/specs/2026-12-09-tonie-rocket-design.md` (read first).
- Style reference: `docs/reference/grok-render-v2-flat.webp`.
- State (2026-12-12): steel + bell modeled in Fusion doc "Tonie Rocket" (v27 saved; the 2026-12-12 shelf edits are UNSAVED in Fusion beside Scott's own unsaved CAM work, save waits on his OK; deck 14 ga 1.9 mm, shelves 20 ga 0.0359 in, top bracket 16 ga): plate, deck + **5 half-moon Tonie shelves** (2026-12-12: one arc corner to corner, 100 deep at the centre, 5 Tonies each along the arc = 25 + 1 on the box; S4 added at y 600 in the old hanging zone, its 3 plate holes at y 589 to be DRILLED in the cut plate; flat `cad/out/shelf-flat-20ga-halfmoon.dxf` ×5), deck with tapered lattice gantry sides (cut a coupon side first), flame v2 (shell + backer, tab now notched for the cord), 16 ga hat-channel top bracket. **Shelves and deck BOLTED, not welded (v26–27):** M4 button heads + nylon lock nuts, 3 per shelf, deck 2 + the stud screw; parts painted apart.
  **Bell done in CAD** (spec Launch deck section, `cad/README.md` Bell section), made bigger at v25 (throat Ø100, exit Ø140, 27 mm below the plate; flame dropped 30): nozzle bell with 3 hat bands ("ribs"), 4 M3 inserts for screws down through the deck, 4 board posts, separate charger boss (16.2 over the deck), floor hatch with speaker grille + switch; plate wire hole moved to (0, 46). 3MFs + DXFs in `cad/out/`, nothing printed or cut. Plate CAM regenerated, no machine assigned. **Cutting started 2026-12-11:** fuselage plate cut; gantry coupon (`cad/out/gantry-coupon.dxf`, Fusion doc `Tonie Rocket Gantry Coupon`) for the deck; the 4 Ø3.4 bell-screw holes were too small to plasma, so they get drilled through a printed jig (`Tonie Rocket Deck Drill Jig`, printing 2026-12-11). Flat DXFs had mirrored holes until 2026-12-11 (TRAPS.md).
  Flame diffusion coupon in `cad/coupon/`, not printed. BOM `docs/bom.md`, buy list `docs/order-list.md` (nothing bought; Amazon blocked to Claude). Firmware not started. Open: Tonie height, bend allowance (Fusion default, untested), real plug/speaker/switch fit, LAUNCH button pod (not designed).
- InvenTree: project part #1555, build BO-0024 (`shop-inventory/scripts/tonie_rocket_project.py`). XIAO claimed from SLN B3-R3C4; amp + speaker only at LRD; shopping list in the part note.
- Sound: `sounds/firmware/launch.wav` APPROVED by Scott 2026-12-09 ("goosebumps"); flame cue ~5 s. See `sounds/README.md`.
- Local repo only.
