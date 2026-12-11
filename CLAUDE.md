# tonie-rocket

Flat steel rocket-silhouette wall shelf for my grandson's (grandson, 3½) Toniebox and ~20 Tonies,
with a 3D-printed launch deck and a lit, sounding printed flame. Built at SLN, lives at
my grandson's house: **must be self-sufficient, no Wi-Fi/HA.** Opened 2026-12-09.

- Spec: `docs/specs/2026-12-09-tonie-rocket-design.md` (read first).
- Style reference: `docs/reference/grok-render-v2-flat.webp`.
- State (2026-12-11): steel modeled in Fusion doc "Tonie Rocket" (v19; deck 14 ga 1.9 mm, shelves 20 ga 0.0359 in, top bracket 16 ga): plate, 5 shelves, deck with tapered gantry sides (2026-12-11, 75→15 mm, X-braced lattice per `cad/gantry/lattice.py`, front tips R16; cut a coupon side first; housing hangs under, shaped as a nozzle bell whose sides bow OUTWARD),
  flame v2 (shell + backer), 16 ga hat-channel top bracket with plug-weld flanges; plate CAM
  regenerated; flat DXFs in `cad/out/`. Flame diffusion coupon (tiles + jig) in `cad/coupon/`,
  not printed. BOM `docs/bom.md`, buy list `docs/order-list.md` (nothing bought; Amazon blocked to
  Claude, see anthropics/claude-code#114233). Firmware not started. Charger boss Ø52 × 16.2 high (measured
  2026-12-11). Open: deck boss not modeled yet, Toniebox/Tonie dimensions, bend allowance (Fusion default, untested).
- InvenTree: project part #1555, build BO-0024 (`shop-inventory/scripts/tonie_rocket_project.py`). XIAO claimed from SLN B3-R3C4; amp + speaker only at LRD; shopping list in the part note.
- Sound: `sounds/firmware/launch.wav` APPROVED by Scott 2026-12-09 ("goosebumps"); flame cue ~5 s. See `sounds/README.md`.
- Local repo only.
