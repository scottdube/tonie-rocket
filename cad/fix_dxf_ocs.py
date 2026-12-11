"""Rewrite DXF circles drawn with extrusion (0,0,-1) as plain +Z circles.

Fusion's flat-pattern DXF export writes its circles with extrusion -Z, so their stored centre
x is the negative of where they really are. A full CAD reader places them right; a CAM importer
that ignores the extrusion puts every hole mirrored across x = 0, off the part (found 2026-12-11
on deck-gantry-flat.dxf and shelf-flat-20ga.dxf; plate.dxf was already +Z).
Run: uv run -q --with ezdxf python cad/fix_dxf_ocs.py <in.dxf> [out.dxf]   (default: in place)
"""
import sys, ezdxf
src = sys.argv[1]; dst = sys.argv[2] if len(sys.argv) > 2 else src
doc = ezdxf.readfile(src); n = 0
for e in doc.modelspace().query("CIRCLE ARC"):
    if tuple(e.dxf.get("extrusion", (0, 0, 1)))[2] < 0:
        c = e.dxf.center
        e.dxf.center = (-c[0], c[1], -c[2]); e.dxf.extrusion = (0, 0, 1)
        if e.dxftype() == "ARC":   # mirrored in x: angles go a -> 180 - a, start/end swap
            s, t = e.dxf.start_angle, e.dxf.end_angle
            e.dxf.start_angle, e.dxf.end_angle = 180 - t, 180 - s
        n += 1
doc.saveas(dst); print(f"{src}: {n} entities flipped to +Z -> {dst}")
