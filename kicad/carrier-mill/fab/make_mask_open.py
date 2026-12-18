"""Solder-mask opening artwork for the milled carrier, in BLANK coordinates.

Run with KiCad's bundled Python (it has pcbnew):
  /Applications/KiCad/KiCad.app/Contents/Frameworks/Python.framework/Versions/Current/bin/python3 \
      make_mask_open.py [path/to/carrier_drill.ngc]

Writes carrier-mask-open.svg beside this script.

Why blank coordinates and not the board outline: the masked board stays taped in its
150 x 100 blank on the mill fixture, and the blank's straight edges and G54 corner are
a far better datum on the laser than a round board lined up on the camera image (the
P2S camera has put artwork off the pads twice, docs/laser in the shop repo).

How board -> blank is found, not assumed: every plated hole's centre in the .kicad_pcb
is matched to the hole the mill actually drilled (carrier_drill.ngc, G54 inches, the
blank's lower-left corner = 0,0). The fit is a rigid transform with a mirror, solved by
least squares; the script refuses to write if any hole misses by more than 0.05 mm.
So the pads land where the mill put them, including pcbmill's offsets and mirror.

Groups in the SVG (each its own colour, so xTool Studio gives each its own setting):
  ALIGN (grey, do not output): the blank rectangle, the board circle, a G54-corner tag.
  HOLE-CHECK (black): a 5 mm ring round each 1/8 mounting hole, inside its 7 mm copper
    island. Score it at low power first: each ring must sit centred on its hole, which
    also proves the cut-free disc has not moved in its slot.
  PADS-* : the B.Mask pad openings, split by size.
  TEST-* : copies of the real pad shapes in the waste strip left of the board, one row
    per colour, so a settings test runs on this board's own mask and cure first.
"""
import math
import os
import re
import sys

import pcbnew

HERE = os.path.dirname(os.path.abspath(__file__))
PCB = os.path.join(HERE, "..", "carrier-mill.kicad_pcb")
NGC = (sys.argv[1] if len(sys.argv) > 1
       else os.path.expanduser("~/PCBMill/carrier/out/carrier_drill.ngc"))
OUT = os.path.join(HERE, "carrier-mask-open.svg")
BLANK_W, BLANK_H = 150.0, 100.0  # job.json blank 5.906 x 3.937 in
IN = 25.4

mm = pcbnew.ToMM
board = pcbnew.LoadBoard(PCB)

# --- drilled holes from the mill program (G54 inches -> mm) ---
drilled = []
for line in open(NGC):
    m = re.match(r"G0?0 X(-?[\d.]+) Y(-?[\d.]+)\s*$", line.strip())
    if m:
        p = (float(m.group(1)) * IN, float(m.group(2)) * IN)
        if not drilled or math.dist(p, drilled[-1]) > 1e-6:
            drilled.append(p)
drilled = sorted(set((round(x, 4), round(y, 4)) for x, y in drilled))

# --- hole centres in the board file ---
holes = []
for fp in board.GetFootprints():
    for pad in fp.Pads():
        if pad.GetDrillSize().x > 0:
            c = pad.GetPosition()
            holes.append((mm(c.x), mm(c.y)))
holes = sorted(set((round(x, 4), round(y, 4)) for x, y in holes))
if len(holes) != len(drilled):
    raise SystemExit("hole count differs: board %d, drill program %d" % (len(holes), len(drilled)))


def fit(src, dst):
    """Least-squares rigid transform (rotation + optional mirror + shift), Kabsch in 2-D."""
    n = len(src)
    sx = sum(p[0] for p in src) / n; sy = sum(p[1] for p in src) / n
    dx = sum(p[0] for p in dst) / n; dy = sum(p[1] for p in dst) / n
    best = None
    for mirror in (1, -1):
        a = b = 0.0
        for (x, y), (u, v) in zip(src, dst):
            x, y = x - sx, (y - sy) * mirror
            u, v = u - dx, v - dy
            a += x * u + y * v
            b += x * v - y * u
        th = math.atan2(b, a)
        c, s = math.cos(th), math.sin(th)

        def T(p, c=c, s=s, mirror=mirror):
            x, y = p[0] - sx, (p[1] - sy) * mirror
            return (c * x - s * y + dx, s * x + c * y + dy)
        err = max(math.dist(T(p), q) for p, q in zip(src, dst))
        if best is None or err < best[0]:
            best = (err, T, mirror, math.degrees(th))
    return best


def match(T):
    """Pair each board hole with the nearest drilled hole under T."""
    return [min(drilled, key=lambda q: math.dist(T(p), q)) for p in holes]


# Initial guess: pair by nearest after centring, for both mirror senses and 90-degree turns.
best = None
cx = sum(p[0] for p in holes) / len(holes); cy = sum(p[1] for p in holes) / len(holes)
ux = sum(p[0] for p in drilled) / len(drilled); uy = sum(p[1] for p in drilled) / len(drilled)
for mirror in (1, -1):
    for k in range(4):
        th = k * math.pi / 2
        c, s = math.cos(th), math.sin(th)

        def T0(p, c=c, s=s, mirror=mirror):
            x, y = p[0] - cx, (p[1] - cy) * mirror
            return (c * x - s * y + ux, s * x + c * y + uy)
        pairs = match(T0)
        err, T, mir, deg = fit(holes, pairs)
        for _ in range(3):
            pairs = match(T)
            err, T, mir, deg = fit(holes, pairs)
        if best is None or err < best[0]:
            best = (err, T, mir, deg, len(set(pairs)))
err, T, mir, deg, uniq = best
if err > 0.05 or uniq != len(holes):
    raise SystemExit("hole fit failed: worst %.3f mm, %d/%d unique pairs" % (err, uniq, len(holes)))


def to_svg(p_mm_board):
    """Board mm -> blank mm (G54, Y up) -> SVG (Y down)."""
    X, Y = T(p_mm_board)
    return X, BLANK_H - Y


# --- pad openings ---
GROUPS = [  # id, colour, rule on min pad dimension (mm), description
    ("PADS-large", "#00a000", lambda d: d >= 2.2, "pads 2.2 mm and over"),
    ("PADS-mid", "#0000ff", lambda d: d < 2.2, "pads under 2.2 mm (smallest 1.6)"),
]
paths = {g[0]: [] for g in GROUPS}
counts = {g[0]: 0 for g in GROUPS}
shapes_by_size = {}
skipped_npth = 0
for fp in board.GetFootprints():
    for pad in fp.Pads():
        if not pad.IsOnLayer(pcbnew.B_Mask):
            continue
        if pad.GetAttribute() == pcbnew.PAD_ATTRIB_NPTH:
            skipped_npth += 1
            continue
        sz = pad.GetSize()
        dmin = min(mm(sz.x), mm(sz.y))
        gid = next(g[0] for g in GROUPS if g[2](dmin))
        poly = pcbnew.SHAPE_POLY_SET()
        pad.TransformShapeToPolygon(poly, pcbnew.B_Mask, 0, pcbnew.FromMM(0.005),
                                    pcbnew.ERROR_INSIDE)
        for i in range(poly.OutlineCount()):
            ol = poly.Outline(i)
            board_pts = [(mm(ol.CPoint(k).x), mm(ol.CPoint(k).y)) for k in range(ol.PointCount())]
            pts = [to_svg(p) for p in board_pts]
            paths[gid].append("M" + " L".join("%.4f %.4f" % p for p in pts) + " Z")
            c = pad.GetPosition()
            key = (round(mm(sz.x), 2), round(mm(sz.y), 2), int(pad.GetShape()))
            if key not in shapes_by_size:
                ctr = to_svg((mm(c.x), mm(c.y)))
                shapes_by_size[key] = [(x - ctr[0], y - ctr[1]) for x, y in pts]
        counts[gid] += 1

# --- mounting-hole check rings: the 1/8 (3.175) holes ---
mount = []
for fp in board.GetFootprints():
    for pad in fp.Pads():
        if pad.GetAttribute() == pcbnew.PAD_ATTRIB_NPTH and mm(pad.GetDrillSize().x) > 3.0:
            c = pad.GetPosition()
            mount.append(to_svg((mm(c.x), mm(c.y))))

# --- board circle (Edge.Cuts) for reference ---
circles = []
for d in board.GetDrawings():
    if d.GetLayer() == pcbnew.Edge_Cuts and d.GetShape() == pcbnew.SHAPE_T_CIRCLE:
        c = d.GetCenter()
        circles.append((to_svg((mm(c.x), mm(c.y))), mm(d.GetRadius())))

# --- test rows in the waste strip left of the board ---
board_left = min(c[0] - r for c, r in circles) if circles else 27.0
TEST_ROWS = [("TEST-row1", "#ff0000"), ("TEST-row2", "#ff8000"), ("TEST-row3", "#00c0c0")]
# one of each pad kind, smallest to largest: 5 picks spread across the sizes
uniq = {}
for k, pts in shapes_by_size.items():
    uniq.setdefault((min(k[0], k[1]), max(k[0], k[1]), k[2]), pts)
allk = sorted(uniq, key=lambda k: k[0] * k[1])
n = len(allk)
keys = [allk[i] for i in sorted(set([0, n // 4, n // 2, 3 * n // 4, n - 1]))]
span = lambda pts: (min(x for x, _ in pts), max(x for x, _ in pts))
widths = [span(uniq[k])[1] - span(uniq[k])[0] for k in keys]
gap = 1.5
total = sum(widths) + gap * (len(keys) - 1)
strip_w = board_left - 4.0  # keep 2 mm off the blank edge and the board circle
x_start = 2.0 + (strip_w - total) / 2
test_paths = {r[0]: [] for r in TEST_ROWS}
for ri, (rid, _) in enumerate(TEST_ROWS):
    cy_ = 42.0 + ri * 8.0
    x = x_start
    for k, w in zip(keys, widths):
        lo, _hi = span(uniq[k])
        pts = [(x - lo + px, cy_ + py) for px, py in uniq[k]]
        test_paths[rid].append("M" + " L".join("%.4f %.4f" % p for p in pts) + " Z")
        x += w + gap
if x_start < 2.0:
    raise SystemExit("test pads do not fit the waste strip (%.1f mm needed)" % total)

L = [
    '<?xml version="1.0" standalone="no"?>',
    '<svg xmlns="http://www.w3.org/2000/svg" version="1.1" width="%.3fmm" height="%.3fmm" '
    'viewBox="0 0 %.3f %.3f">' % (BLANK_W, BLANK_H, BLANK_W, BLANK_H),
    "<title>carrier: solder-mask openings in BLANK coordinates (150 x 100, copper side up, "
    "G54 corner bottom-left)</title>",
    '<g id="ALIGN-do-not-output" fill="none" stroke="#999999" stroke-width="0.15">',
    '<rect x="0.075" y="0.075" width="%.3f" height="%.3f"/>' % (BLANK_W - 0.15, BLANK_H - 0.15),
]
L += ['<circle cx="%.4f" cy="%.4f" r="%.4f"/>' % (c[0], c[1], r) for c, r in circles]
L += ['<path d="M0.5 %.3f L8 %.3f M0.5 %.3f L0.5 %.3f"/>' % (BLANK_H - 0.5, BLANK_H - 0.5,
                                                          BLANK_H - 0.5, BLANK_H - 8),
      '<text x="1.5" y="%.3f" font-size="3" fill="#999999" stroke="none">G54 corner</text>'
      % (BLANK_H - 2), "</g>",
      '<g id="HOLE-CHECK" fill="none" stroke="#000000" stroke-width="0.2">'
      "<desc>5 mm rings round the 1/8 holes: score at low power, each must be centred</desc>"]
L += ['<circle cx="%.4f" cy="%.4f" r="2.5"/>' % p for p in mount]
L.append("</g>")
for gid, colour, _, desc in GROUPS:
    L.append('<g id="%s" fill="%s" stroke="none"><desc>%s, %d pads</desc>'
             % (gid, colour, desc, counts[gid]))
    L += ['<path d="%s"/>' % d for d in paths[gid]]
    L.append("</g>")
for rid, colour in TEST_ROWS:
    L.append('<g id="%s" fill="%s" stroke="none"><desc>waste strip, one setting per row</desc>'
             % (rid, colour))
    L += ['<path d="%s"/>' % d for d in test_paths[rid]]
    L.append("</g>")
L.append("</svg>")
open(OUT, "w").write("\n".join(L) + "\n")

print("hole fit: %d holes, worst %.4f mm, mirror %s, rotation %.3f deg"
      % (len(holes), err, "yes" if mir < 0 else "no", deg))
for gid, colour, _, desc in GROUPS:
    print("%-11s %s %3d pads  %s" % (gid, colour, counts[gid], desc))
print("NPTH left out: %d; mounting rings: %d; test shapes per row: %d %s"
      % (skipped_npth, len(mount), len(keys), [(round(k[0], 2), round(k[1], 2)) for k in keys]))
print("->", OUT)
