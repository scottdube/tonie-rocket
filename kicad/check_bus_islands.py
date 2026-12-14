"""Floating copper left on the flame bus board after isolation + end-mill clearing.

pcbmill's sliver check (verify 9) drops every left-over field that reaches the copper's outer
edge, assuming it is the blank outside the board; on this board such fields sit INSIDE the
outline (pcbmill docs/issues/008, found 2026-12-14). This masks with the board outline instead,
subtracts what the 1/8 in end mill clears in each CLEAR rule area (rectangle inset by the cutter
radius, swept by the cutter = the rectangle with r-rounded corners), and also checks the cutter
stays clear of copper.

Run (pcbmill's venv has gerbv glue, numpy, scipy, PIL):
  ~/code/pcbmill/.venv/bin/python check_bus_islands.py [gerber] [iso_in] [png]
"""
import os
import sys

import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage

sys.path.insert(0, os.path.expanduser("~/code/pcbmill"))
from pcbmill import sliver          # noqa: E402
import gen_bus_mill as B            # noqa: E402  (geometry only, no pcbnew)

HERE = os.path.dirname(os.path.abspath(__file__))
GERBER = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, "flame-bus/fab/flame-bus-B_Cu.gbr")
ISO_IN = float(sys.argv[2]) if len(sys.argv) > 2 else 0.030
PNG = sys.argv[3] if len(sys.argv) > 3 else os.path.join(HERE, "flame-bus/plots/islands-cleared.png")
R_MILL = 0.125 * 25.4 / 2           # 1/8 in end mill, T610
MIN_TO_COPPER = 0.2                 # cutter edge to copper, mm (areas are drawn 0.25 off; raster rounding)

bbox = sliver.gerber_bbox_mm(GERBER)
cu, meta = sliver.rasterise(GERBER, bbox, 1000)
px = meta["px_mm"]


def to_px(x, v):
    """board frame (x, v) -> (col, row). KiCad = (CX + x, CY - v); Gerber y = -KiCad y."""
    return ((B.CX + x - meta["x0_mm"]) / px, (meta["y1_mm"] + (B.CY - v)) / px)


def mask(draw_fn):
    im = Image.new("1", (cu.shape[1], cu.shape[0]), 0)
    draw_fn(ImageDraw.Draw(im))
    return np.array(im, dtype=bool)


outline = [(B.HALF_LOW, 0), (B.HALF_LOW, B.CHAMFER_V), (B.HALF_TOP, B.H), (-B.HALF_TOP, B.H),
           (-B.HALF_LOW, B.CHAMFER_V), (-B.HALF_LOW, 0)]
inside = mask(lambda d: d.polygon([to_px(*q) for q in outline], fill=1))

cleared = np.zeros_like(cu)
for name, x0, x1, v0, v1 in B.CLEAR:
    if x1 - x0 < 2 * R_MILL or v1 - v0 < 2 * R_MILL:
        sys.exit("CLEAR %r is narrower than the cutter" % name)
    (c0, r0), (c1, r1) = to_px(x0, v1), to_px(x1, v0)
    rad = R_MILL / px
    cleared |= mask(lambda d: d.rounded_rectangle([c0, r0, c1, r1], radius=rad, fill=1))

dist = ndimage.distance_transform_edt(~cu) * px
eff = ISO_IN * 25.4 - px            # same one-pixel conservative shrink as pcbmill
left = (~cu) & (dist > eff) & inside & ~cleared

bad = 0
near = cleared & (dist < MIN_TO_COPPER)
if near.any():
    bad += 1
    print("FAIL: end mill comes within %.2f mm of copper (closest %.3f mm)"
          % (MIN_TO_COPPER, float(dist[cleared].min())))
else:
    print("end mill to copper: closest %.3f mm (>= %.2f)" % (float(dist[cleared].min()), MIN_TO_COPPER))

lab, n = ndimage.label(left)
total = 0.0
for i, sl in enumerate(ndimage.find_objects(lab), 1):
    comp = lab[sl] == i
    a = comp.sum() * px * px
    total += a
    if a < 0.01:
        continue
    rr, cc = np.nonzero(comp)
    x = meta["x0_mm"] + (sl[1].start + cc.mean()) * px - B.CX
    v = B.CY - ((sl[0].start + rr.mean()) * px - meta["y1_mm"])
    print("  island at x %6.1f v %5.1f: %.2f mm2" % (x, v, a))
    bad += 1
print("floating copper left inside the outline: %.2f mm2 in %d island(s) >= 0.01 mm2"
      % (total, bad - (1 if near.any() else 0)))

img = np.full(cu.shape + (3,), 255, np.uint8)
img[cleared & inside] = (200, 225, 250)
img[cu] = (150, 40, 30)
img[left] = (240, 150, 30)
ys, xs = np.nonzero(inside)
crop = img[ys.min():ys.max(), xs.min():xs.max()]
Image.fromarray(crop).resize((crop.shape[1] // 3, crop.shape[0] // 3)).save(PNG)
print("picture:", PNG)
sys.exit(1 if bad else 0)
