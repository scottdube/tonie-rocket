"""Flame diffusion coupon: test tiles + a light jig.

Run with any Python that has trimesh + manifold3d:
    python3 -m venv /tmp/v && /tmp/v/bin/pip install trimesh manifold3d numpy
    /tmp/v/bin/python cad/coupon/build_coupon.py

Writes STLs to cad/coupon/out/. Infill and skins are slicer settings, not geometry:
see cad/coupon/README.md for the per-tile settings.
"""
from pathlib import Path

import numpy as np
import trimesh
from manifold3d import Manifold

OUT = Path(__file__).parent / "out"

TILE = 60.0          # tile is TILE x TILE
NOTCH_W, NOTCH_D = 3.0, 2.0   # ID notches on the front edge, one per tile number
# tile number -> thickness (mm)
TILES = {1: 2.0, 2: 4.0, 3: 4.0, 4: 5.0}

LED_TOP = 2.0        # LED top face above the jig floor (5050 on FPC + tape, ~2 mm)
GAP_NEAR = 18.0      # LED top -> tile underside, outer flame face (spec)
GAP_FAR = 26.0       # core face (spec): add the spacer
CLR = 0.4            # fit clearance per side
WALL = 4.0
FLOOR = 2.0
LEDGE = 3.0          # ledge width the tile rests on
STRIP_W = 10.5       # strip groove width (10 mm FPC)


def box(x0, y0, z0, x1, y1, z1):
    return Manifold.cube([x1 - x0, y1 - y0, z1 - z0]).translate([x0, y0, z0])


def tile(n, t):
    m = box(0, 0, 0, TILE, TILE, t)
    pitch = 6.0
    x = 6.0
    for _ in range(n):
        m = m - box(x, -1, -1, x + NOTCH_W, NOTCH_D, t + 1)
        x += pitch
    return m


def jig():
    inner = TILE + 2 * CLR            # pocket the tile drops into
    outer = inner + 2 * WALL
    ledge_z = FLOOR + LED_TOP + GAP_NEAR
    top_z = ledge_z + 6.0
    m = box(0, 0, 0, outer, outer, top_z)
    # pocket above the ledge
    m = m - box(WALL, WALL, ledge_z, WALL + inner, WALL + inner, top_z + 1)
    # light well below the ledge
    m = m - box(WALL + LEDGE, WALL + LEDGE, FLOOR, WALL + inner - LEDGE, WALL + inner - LEDGE, ledge_z + 0.01)
    # strip groove 0.6 deep along Y, centered
    cx = outer / 2
    m = m - box(cx - STRIP_W / 2, WALL + LEDGE, FLOOR - 0.6, cx + STRIP_W / 2, outer - WALL - LEDGE, FLOOR + 0.01)
    # wire exit through the back wall at floor level
    m = m - box(cx - 7, outer - WALL - LEDGE - 1, FLOOR - 0.6, cx + 7, outer + 1, FLOOR + 5)
    return m, ledge_z, top_z


def spacer():
    """Frame that sits on the ledge and lifts the tile by GAP_FAR - GAP_NEAR."""
    h = GAP_FAR - GAP_NEAR
    o = TILE + 2 * CLR - 2 * CLR      # fits the pocket with CLR per side
    m = box(0, 0, 0, o, o, h)
    return m - box(LEDGE, LEDGE, -1, o - LEDGE, o - LEDGE, h + 1)


def save(m, name):
    mesh = m.to_mesh()
    tm = trimesh.Trimesh(vertices=np.asarray(mesh.vert_properties)[:, :3],
                         faces=np.asarray(mesh.tri_verts), process=True)
    assert tm.is_watertight, name
    tm.export(OUT / f"{name}.stl")
    ext = tm.bounds[1] - tm.bounds[0]
    print(f"{name}: {ext[0]:.1f} x {ext[1]:.1f} x {ext[2]:.1f} mm, vol {tm.volume/1000:.1f} cm3")


def main():
    OUT.mkdir(exist_ok=True)
    for n, t in TILES.items():
        save(tile(n, t), f"tile{n}-{t:g}mm")
    j, ledge_z, top_z = jig()
    save(j, "jig")
    save(spacer(), "spacer-8mm")
    print(f"ledge at z {ledge_z:.1f}: LED top -> tile underside {GAP_NEAR:g} mm; "
          f"with spacer {GAP_FAR:g} mm")


if __name__ == "__main__":
    main()
