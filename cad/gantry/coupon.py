"""Plasma + bend coupon: one gantry side cut from the real deck flat, with a strip of deck.

Clips cad/out/deck-gantry-flat.dxf (run fix_dxf_ocs.py on it first) to the right gantry side
plus STRIP mm of deck past its bend line, and writes cad/out/gantry-coupon.dxf at the origin.
Same lattice, same R16 tip, same bend line (BEND layer) so the relief lines go on the same way.
STRIP 25 (Scott, 2026-12-11: "just the gantry", saving steel): just enough deck to fold; the
gantry side (73 mm) goes under the BB-4816M clamp bar (wants >= 2 in), the strip folds up. No
bell-screw holes (they sit at deck x 185, 51 mm from the bend). Run: uv run -q --with ezdxf --with shapely python cad/gantry/coupon.py
"""
import ezdxf
from pathlib import Path
from shapely.geometry import box, Point, Polygon
from ezdxf import path

OUT = Path(__file__).resolve().parents[1] / "out"
STRIP, BEND_X, Y0, Y1 = 25.0, 236.15, 25.498, 161.698
X0 = BEND_X - STRIP
src = ezdxf.readfile(OUT / "deck-gantry-flat.dxf").modelspace()
doc = ezdxf.new("R2010", setup=True); doc.units = ezdxf.units.MM
msp = doc.modelspace()
for lay in ("OUTER_PROFILES", "INTERIOR_PROFILES", "BEND", "BEND_EXTENT"):
    doc.layers.add(lay)
sx = lambda x: x - X0; sy = lambda y: y - Y0

# Outline: deck edge straight across at X0, the side's own edges (with the R16 tip arc) after.
pts = [(309.498, Y0, 0), (X0, Y0, 0), (X0, Y1, 0), (239.534, Y1, -0.296), (254.135, 152.24, 0), (309.498, 28.69, 0)]
msp.add_lwpolyline([(sx(x), sy(y), 0, 0, b) for x, y, b in pts], format="xyseb", close=True,
                   dxfattribs={"layer": "OUTER_PROFILES"})
region = box(X0, Y0, 400, Y1)
n = {"poly": 0, "circle": 0}
for e in src.query('LWPOLYLINE[layer=="INTERIOR_PROFILES"]'):
    if region.contains(Polygon(list(path.make_path(e).flattening(0.05)))):
        msp.add_lwpolyline([(sx(p[0]), sy(p[1]), *p[2:]) for p in e.get_points()], format="xyseb",
                           close=True, dxfattribs={"layer": "INTERIOR_PROFILES"}); n["poly"] += 1
for c in src.query("CIRCLE"):
    assert c.dxf.extrusion[2] > 0, "run cad/fix_dxf_ocs.py on the deck DXF first"
    if region.contains(Point(c.dxf.center[0], c.dxf.center[1]).buffer(c.dxf.radius)):
        msp.add_circle((sx(c.dxf.center[0]), sy(c.dxf.center[1])), c.dxf.radius,
                       dxfattribs={"layer": "INTERIOR_PROFILES"}); n["circle"] += 1
for l in src.query("LINE"):
    (ax, ay, _), (bx, by, _) = l.dxf.start, l.dxf.end
    if min(ax, bx) >= X0 and abs(ax - bx) < 1e-6:          # the side's bend + extent lines only
        msp.add_line((sx(ax), sy(ay)), (sx(bx), sy(by)), dxfattribs={"layer": l.dxf.layer})
doc.saveas(OUT / "gantry-coupon.dxf")
print(f"gantry-coupon.dxf: {309.498 - X0:.2f} x {Y1 - Y0:.2f} mm, {n['poly']} lattice holes, {n['circle']} circles, bend line at x {sx(BEND_X):.2f}")
