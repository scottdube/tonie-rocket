"""Front view of the top of the flame with the bus board in place, after the +8 mm stretch.

Needs pillow (any venv): python draw_in_place.py -> plots/bus-in-place.png
Flame-local coordinates (Fusion +x = viewer's LEFT). Stretch: everything inside the cavity
(strips, wire hole) moves down DY; the outline is cut at y -72 (old), where it runs nearly
straight (cavity x 77.5..78.5 from -72 to -80), and the part below moves down DY too.
The shoulder bosses at (+-62, -40) are above the cut and stay.
"""
import os
import sys
from PIL import Image, ImageDraw, ImageFont

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
import gen_bus_mill as b   # noqa: E402

DY = 8.0
S = 9.0                                   # px per mm
X0, X1, Y0, Y1 = -72, 72, 4, -62          # window, flame-local mm
W, Hh = int((X1 - X0) * S), int((Y0 - Y1) * S)
STRIP_TOP = -10.44 - DY
BOARD_V0 = STRIP_TOP + 1.34               # board bottom edge (gap for the G bridges)

# cavity at the backer face (measured from cad/flame/flame-shell-prestretch.3mf; above the cut, so unchanged)
CAV = [(0, -2.0), (48, -2.0), (52, -5.1), (56, -10.0), (60, -15.5), (62.8, -20), (67.8, -30),
       (71.1, -40), (73.5, -50), (75.6, -60), (76.3, -64)]


def P(x, y):
    return ((X1 - x) * S, (Y0 - y) * S)


def board(x, v):
    return P(x, BOARD_V0 + v)


im = Image.new("RGB", (W, Hh), "white")
d = ImageDraw.Draw(im)
try:
    F = ImageFont.truetype("/System/Library/Fonts/Supplemental/Arial.ttf", 15)
    FS = ImageFont.truetype("/System/Library/Fonts/Supplemental/Arial.ttf", 12)
except OSError:
    F = FS = ImageFont.load_default()

ring = [(x, y) for x, y in CAV] + [(-x, y) for x, y in reversed(CAV)]
d.polygon([P(*q) for q in ring], fill=(246, 246, 240), outline=(120, 120, 120))

# strips: 12 wide, tops at STRIP_TOP (L3/R3 at -46-DY, C at -21-DY)
for name, xc, top in (("L2", 38, STRIP_TOP), ("L1", 19, STRIP_TOP), ("R1", -19, STRIP_TOP),
                      ("R2", -38, STRIP_TOP), ("C", 0, -21 - DY), ("L3", 57, -46 - DY),
                      ("R3", -57, -46 - DY)):
    d.rectangle([P(xc + 6, top), P(xc - 6, Y1)], fill=(235, 235, 255), outline=(90, 90, 160))
    k = 0
    while top - 6.944 * (k + 1) > Y1:
        cy = top - 6.944 * (k + 0.5)
        d.rectangle([P(xc + 2.5, cy + 2.5), P(xc - 2.5, cy - 2.5)], outline=(150, 150, 150))
        k += 1
    d.text(P(xc + 2, top - 9), name, fill=(40, 40, 120), font=F)

# shoulder bosses, wire hole
for bx, by, r in ((62, -40, 4), (-62, -40, 4), (0, -15 - DY, 4)):
    d.ellipse([P(bx + r, by + r), P(bx - r, by - r)], outline=(0, 0, 0), width=2)

# board outline + copper
outline = [(b.HALF_LOW, 0), (b.HALF_LOW, b.CHAMFER_V), (b.HALF_TOP, b.H), (-b.HALF_TOP, b.H),
           (-b.HALF_LOW, b.CHAMFER_V), (-b.HALF_LOW, 0)]
d.polygon([board(*q) for q in outline], fill=(214, 236, 214), outline=(0, 110, 0))
CU = (200, 120, 40)
for v0 in (b.A0, b.B0):
    d.rectangle([board(b.RAIL_HALF, v0 + b.ROW), board(-b.RAIL_HALF, v0)], fill=CU)
cv = b.C0 + b.ROW / 2
pos = {}
for name, x in b.ROWC:
    d.rectangle([board(x + 1.25, b.C0 + b.ROW), board(x - 1.25, b.C0)], fill=CU)
    pos[name] = (x, cv)
for name, x in b.TOPPADS:
    d.rectangle([board(x + 1.25, b.TOP0 + b.TOP_H), board(x - 1.25, b.TOP0)], fill=CU)
    pos[name] = (x, b.TOP0 + b.TOP_H / 2)
w = int(b.SIG_W * S)
for a, c in (("L3OUT_D", "L2_D"), ("L1_D", "FEED_D"), ("R2_D", "R3OUT_D")):
    d.line([board(*pos[a]), board(*pos[c])], fill=CU, width=w)
r3, cd = pos["R3RET"], pos["C_D"]
d.line([board(*r3), board(r3[0], b.T2_V), board(cd[0], b.T2_V), board(*cd)], fill=CU, width=w)
d.line([board(*pos["L3RET"]), board(*pos["R1_D_TOP"])], fill=CU, width=w)
d.text(board(b.RAIL_HALF - 1, b.A0 + 2.2), "GND", fill="white", font=FS)
d.text(board(b.RAIL_HALF - 1, b.B0 + 2.2), "5V", fill="white", font=FS)

# wires: bare G bridges (grey), + (red), data (blue), feed from the hole
BARE, RED, BLU = (110, 110, 110), (210, 30, 30), (30, 80, 220)
for name, (xc, dirn) in b.STRIPS.items():
    if name == "C":
        continue
    gx, px, dx = (b.strip_pad_x(xc, dirn, s) for s in "G+D")
    d.line([P(gx, STRIP_TOP), board(gx, b.A0 + 1.2)], fill=BARE, width=4)
    d.line([P(px, STRIP_TOP), board(px, b.B0 + 1.2)], fill=RED, width=3)
for xc, dirn, tgt in ((38, "up", "L2_D"), (19, "down", "L1_D"), (-38, "up", "R2_D")):
    dx = b.strip_pad_x(xc, dirn, "D")
    d.line([P(dx, STRIP_TOP), board(*pos[tgt])], fill=BLU, width=3)
r1d = b.strip_pad_x(-19, "down", "D")
d.line([P(r1d, STRIP_TOP), board(*pos["R1_D_TOP"])], fill=BLU, width=3)
ctop = -21 - DY                           # C: 3 wires straight up (over the hole)
for sg, v, col in (("G", b.A0 + 1.2, BARE), ("+", b.B0 + 1.2, RED), ("D", cv, BLU)):
    x = b.strip_pad_x(0, "down", sg)
    d.line([P(x, ctop), board(x, v)], fill=col, width=3)
hx, hy = 0, -15 - DY                      # feed: 3 wires up out of the hole
d.line([P(hx - 2, hy), board(-9, b.A0 + 1.2)], fill=BARE, width=3)
d.line([P(hx - 1, hy + 1), board(-11, b.B0 + 1.2)], fill=RED, width=3)
d.line([P(hx + 1, hy + 1), board(*pos["FEED_D"])], fill=BLU, width=3)
# L3 / R3: 3 wires from the board end down the open field to the strip top
for sgn, dn in ((1, "L3OUT_D"), (-1, "R3OUT_D")):
    top = -46 - DY
    sx = 57 * sgn
    d.line([board(48.5 * sgn, b.A0 + 1.2), P(sx - 3.3 * sgn, top)], fill=BARE, width=3)
    d.line([board(48.5 * sgn, b.B0 + 1.2), P(sx + 2.7 * sgn, top)], fill=RED, width=3)
    d.line([board(*pos[dn]), P(sx - 0.3 * sgn, top)], fill=BLU, width=3)
    # return from the strip bottom comes up the field to the top pad
    ret = pos["L3RET" if sgn > 0 else "R3RET"]
    d.line([P(66 * sgn, Y1), P(66 * sgn, -30), board(*ret)], fill=BLU, width=3)

d.text((10, 8), "Flame top, front view, +%.0f mm stretch. Board %.0f x %.1f mm, 0.8 thick."
       % (DY, 2 * b.HALF_LOW, b.H), fill="black", font=F)
d.text((10, 28), "grey = bare bridge to GND rail, red = + wire to 5V rail, blue = data wire",
       fill="black", font=FS)
os.makedirs(os.path.join(os.path.dirname(__file__), "plots"), exist_ok=True)
out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "plots", "bus-in-place.png")
im.save(out)
print(out)
