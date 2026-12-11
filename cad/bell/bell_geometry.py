"""Bell housing geometry for Fusion (2026-12-11): outer/inner wall curves, hat-band ribs, key points.

World frame: y up, front = -z, bell axis vertical at x 0, z AXIS_Z. The Fusion component 'Bell' is
placed at z AXIS_Z, so its sketch xy plane holds the profile with sketch x = radius, sketch y = world y.
Run: python3 bell_geometry.py  -> prints checks, writes bell_geometry.json
"""
import json, math
from bell_profile import P, bez, TOP_Y, EXIT_Y, AXIS_Z, R_THROAT, R_EXIT

WALL = 2.4            # wall thickness, normal to the surface
LID_Y = 75.0          # underside of the top plate (plate is LID_Y..TOP_Y)
BAND_H = (26.0, 50.0, 73.0)   # was 20/38/56 on the 77 mm bell; scaled to 107   # hat bands: depth below the deck underside (h) of each band's top
BAND_OUT, BAND_LAND = 3.0, 1.5  # band stands 3 proud; 1.5 vertical land under the 45 deg top face
LIP_H, LIP_OUT = 5.0, 1.5     # exit lip: last 5 mm thickened outward 1.5 (45 deg top face)

N = 400
pts = [bez(i / N, P) for i in range(N + 1)]       # (r, h) outer
def outer_r(h):
    for (r0, h0), (r1, h1) in zip(pts, pts[1:]):
        if h0 <= h <= h1:
            return r0 + (r1 - r0) * (h - h0) / (h1 - h0)
    return pts[-1][0]

def inner_pts():
    out = []
    for i in range(N + 1):
        (r, h) = pts[i]
        a, b = pts[max(i - 1, 0)], pts[min(i + 1, N)]
        dr, dh = b[0] - a[0], b[1] - a[1]
        L = math.hypot(dr, dh)
        # outward normal in (r, h) is (dh, -dr)/L ; inner = minus it
        out.append((r - WALL * dh / L, h + WALL * dr / L))
    return out
inn = inner_pts()
def inner_r(h):
    for (r0, h0), (r1, h1) in zip(inn, inn[1:]):
        if h0 <= h <= h1:
            return r0 + (r1 - r0) * (h - h0) / (h1 - h0)
    return inn[-1][0]

def Y(h): return TOP_Y - h
H_EXIT = TOP_Y - EXIT_Y

def band(h1, out, land):
    # top face at 45 deg (world), from the wall at h1 out to r = outer + out
    e = 0.0
    while outer_r(h1) + e < outer_r(h1 + e) + out:
        e += 0.01
    rb = outer_r(h1) + e
    hb, hc = h1 + e, h1 + e + land
    hc = min(hc, H_EXIT)
    # first point sits 1 mm inside the wall ON the 45 deg line, so the exposed face is exactly 45 deg
    return [(round(outer_r(h1) - 1.0, 3), round(Y(h1) + 1.0, 3)),
            (round(rb, 3), round(Y(hb), 3)),
            (round(rb, 3), round(Y(hc), 3)),
            (round(outer_r(hc) - 1.0, 3), round(Y(hc), 3))]

geo = {
    "axis_z": AXIS_Z,
    "outer_spline": [(round(outer_r(h), 3), round(Y(h), 3)) for h in [0, 2, 5, 9, 14, 20, 28, 37, 47, 57, 67, 77, 87, 97, H_EXIT]],
    "inner_spline": [],
    "bands": [band(h, BAND_OUT, BAND_LAND) for h in BAND_H],
    "lip": band(H_EXIT - LIP_H - LIP_OUT, LIP_OUT, LIP_H),
}
# inner curve from the plate underside down past the exit
hs = [TOP_Y - LID_Y] + [8, 12, 17, 23, 30, 38, 47, 57, 67, 77, 87, 97, H_EXIT]
geo["inner_spline"] = [(round(inner_r(h), 3), round(Y(h), 3)) for h in hs]
geo["inner_exit_r"] = round(inner_r(H_EXIT), 3)

if __name__ == "__main__":
    for h in (0, 5, 10, 20, 25, 30, 40, 50, 60, 70, 80, 90, 100, H_EXIT):
        print(f"y {Y(h):5.1f}: outer r {outer_r(h):5.1f}  inner r {inner_r(h):5.1f}")
    for b in geo["bands"]: print("band", b)
    print("lip", geo["lip"])
    zmax = max(p[0] for b in geo["bands"] + [geo["lip"]] for p in b)
    print(f"max radius with bands {zmax:.2f}: z {AXIS_Z + zmax:.1f} .. {AXIS_Z - zmax:.1f} (deck front -141.9, plate -1.9)")
    json.dump(geo, open("bell_geometry.json", "w"), indent=1)
    print(json.dumps(geo))
