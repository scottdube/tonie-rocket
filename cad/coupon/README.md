# Flame diffusion coupon (2026-12-10)

Settles the spec's open flame question before printing the shell: do the LEDs show as dots
through clear PETG, and is 60/m or 144/m needed? Built by `build_coupon.py` (trimesh +
manifold3d; run instructions in its docstring). STLs in `out/`. **Printed by 2026-12-13 (Scott).**
Strip for the test: **8 LEDs** of the 144/m strip (6.94 mm pitch, 55.5 mm) fill the 54.8 mm light
well, input end toward the back-wall slot. The strip on hand measures 12 mm wide, so it sits on top
of the 10.5 mm groove rather than in it: LED → tile gap is ~17.4 mm, not 18.

## Parts

| STL | Size | Print in | Slicer settings (Bambu Studio, per object) |
|---|---|---|---|
| `tile1-2mm` (1 notch) | 60 × 60 × 2 | clear PETG | Solid: 100% infill. The shell today. **Flip it** to see the textured-plate face |
| `tile2-4mm` (2 notches) | 60 × 60 × 4 | clear PETG | 2 walls, top + bottom shell 4 layers (0.8 mm), **gyroid 15%** |
| `tile3-4mm` (3 notches) | 60 × 60 × 4 | clear PETG | same, **gyroid 30%** |
| `tile4-5mm` (4 notches) | 60 × 60 × 5 | clear PETG | same as tile 2 (gyroid 15%), 1 mm thicker |
| `jig` | 68.8 × 68.8 × 28 | black PETG HF (have) | defaults |
| `spacer-8mm` | 60 × 60 × 8 frame | black PETG HF | defaults |

Tile numbers are the notch count on one edge. Print the tiles on the textured PEI plate.
Optional: a second tile 1 printed cooler and faster (cloudier PETG, no geometry change).
Fuzzy skin was left out: Bambu applies it to walls, not top surfaces, so it would not frost
the face of a shell printed lying down.

## Jig

The strip lies in the 10.5 mm groove on the floor, wires out the back-wall slot. The tile drops
onto the ledge: LED top → tile underside **18 mm** (flame outer face, per spec). Put the spacer
frame on the ledge first for **26 mm** (core face). The jig is black, the real backer is white:
lay white paper on the floor to stand in for it.

## Test

Dim room. Strip lit warm orange at one fixed brightness; then every other LED only (≈72/m,
stands in for 60/m). Phone photo of each tile at 18 and 26 mm with exposure locked.
Pick the thinnest/lightest-infill tile that shows no dots at 18 mm with every other LED lit.
Also look at the tiles **unlit** in room light against white: that is how the flame looks most
of the day.

## Results (2026-12-13, SLN, 8 LEDs of the 144/m strip, cap 90, warm orange 255/100/0)

| Tile | Gap | LEDs | What the photo shows |
|---|---|---|---|
| 1 (2 mm solid, top face up) | 18 | all 8 | No separate dots: one soft band along the strip, mild blotches along it, one brighter spot at the wire end. The diagonal print lines of the top face show plainly. (A first shot was overexposed, band center white: re-shot with exposure locked low.) |
| 3 (4 mm, gyroid 30%) | 18 | all 8 | Even glow over nearly the whole tile, only a faint wider band down the strip; no dots, no hot spot. Crosshatch of the top skin visible. (Phone exposure/white balance not the same as tile 1's shot: compare shape, not brightness. A first shot was out of focus.) |
| 4 (5 mm, gyroid 15%) | 18 | all 8 | Even glow over the whole tile, no band, no dots, about as even as tile 3. The coarser 15% infill diamonds show through more than tile 3's. Notched edge printed ragged (hard to count; Scott identified it). |
| 4 (5 mm, gyroid 15%) | 26 (spacer) | all 8 | Even, a soft brighter patch in the middle, no band, no dots. Slightly soft focus. More even than at 18, as expected. |
| 3 (4 mm, gyroid 30%) | 26 (spacer) | all 8 | The most even yet: uniform over the whole tile, a barely brighter middle, fine crosshatch texture, no dots. |
| 2 (4 mm, gyroid 15%) | 26 (spacer) | all 8 | Out of focus (bokeh circles), so dots can't be judged. Shows a brighter patch through the middle, less even than tile 3 at 26; coarse texture. |
| 1 (2 mm solid) | 26 (spacer) | all 8 | Sharp. Fairly even, a soft brighter band along the strip, no dots. Much better than at 18. The diagonal print lines dominate the look. |

**Decision (Scott, 2026-12-13, by eye at the bench): tile 2 at 18 mm looked best**, i.e. the shell
gets the tile 2 recipe: **4 mm, 2 walls, top + bottom shell 4 layers (0.8 mm), gyroid 15%**, clear
PETG. The every-other-LED round (60/m stand-in) was not run: the 144/m strip is already bought and
the backer is laid out for it (111 LEDs), so the density question no longer decides anything.
Not done: the unlit room-light look, the textured-plate face of tile 1.
**Consequence for the shell (open):** it is hollowed 2 mm today. Going to 4 mm either moves the
inner faces 2 mm closer to the LEDs (keeps the outside, loses diffusion distance) or moves the
outer faces 2 mm out (keeps the tested gap, flame 10 / 20 mm proud instead of 8 / 18).
