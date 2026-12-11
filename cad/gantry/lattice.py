"""Gantry side lattice for the deck flanges (Scott chose X-braced bays, 2026-12-11).

Flange coords: x = mm forward from the plate (z = -1.9), y = mm down from the deck top (y_world 81.5).
Prints the cut-out holes as Fusion sketch points for the right flange outer face
(sketch frame there: sx = y - 1.5, sy = x). Rerun after a plasma coupon changes the widths.
Run: python -I lattice.py   (needs shapely)
"""
import json
from shapely.geometry import Polygon, LineString
from shapely.ops import unary_union
from shapely import maximum_inscribed_circle

L, D0, D1, XFULL = 140.0, 75.0, 15.0, 6.1   # depth 75 back to XFULL, straight taper to 15 at the front
TOP, BOT, BACK, VERT, DIAG = 12.0, 6.0, 8.0, 5.0, 4.0   # bend strip, bottom chord, back post, posts, diagonals
POSTS, XBAYS = [42.0, 76.0, 108.0], [0, 1]             # bays 0,1 X-braced; the shallow front bays one diagonal

def d(x): return D0 if x <= XFULL else D0 - (D0 - D1) * (x - XFULL) / (L - XFULL)
def chord(x): return d(x) - BOT
xm = XFULL + (D0 - BOT - TOP) * (L - XFULL) / (D0 - D1)   # where the chord meets the bend strip

def holes():
    inner = Polygon([(BACK, TOP), (xm, TOP), (BACK, chord(BACK))])
    mem = [LineString([(x, 0), (x, D0)]).buffer(VERT / 2, cap_style=2) for x in POSTS]
    xs = [BACK] + POSTS
    for i, (a, b) in enumerate(zip(xs, POSTS + [xm])):
        mem.append(LineString([(a, TOP), (b, max(chord(b), TOP))]).buffer(DIAG / 2, cap_style=2))
        if i in XBAYS:
            mem.append(LineString([(b, TOP), (a, chord(a))]).buffer(DIAG / 2, cap_style=2))
    h = inner.difference(unary_union(mem))
    return sorted([g.simplify(0.6) for g in getattr(h, 'geoms', [h]) if g.area > 1], key=lambda g: g.centroid.x)

if __name__ == "__main__":
    hs = holes()
    for g in hs:
        print(f"hole at x {g.centroid.x:5.1f}: inscribed dia {2*maximum_inscribed_circle(g).length:4.1f} mm")
    paths = [[[round(y - 1.5, 3), round(x, 3)] for x, y in list(g.exterior.coords)[:-1]] for g in hs]
    json.dump(paths, open("lattice_sketch.json", "w"))
    print(len(paths), "holes -> lattice_sketch.json")
