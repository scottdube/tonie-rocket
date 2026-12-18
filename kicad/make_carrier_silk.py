"""Silk (legend) laser file for the milled carrier, component side up, NOT mirrored.

Run with any python3, from anywhere:  python3 kicad/make_carrier_silk.py
Plots F.Silkscreen and Edge.Cuts of carrier-mill/carrier-mill.kicad_pcb with kicad-cli and
merges them into carrier-mill/fab/carrier-silk.svg (also copied to ~/PCBMill/carrier/out/):
- black = silk. KiCad silk is stroked paths: use SCORE, never Engrave (Engrave rasters fills
  only and burned nothing, shop laser log 2026-09-26).
- grey = board outline + every drilled hole, alignment only: set to not output.
Settings for plain FR-4 (shop laser log): P2S CO2 Score 15 % / 175 mm/s / 1 pass;
F1 Ultra fiber Score 85 % / 300 mm/s / 30 kHz / 4 passes, run twice.
Adapted from the desklrd legend script (2026-12-10), which handles the two known traps:
KiCad's hidden <text> copies (xTool would burn them as font text) and drill dots on the silk.
"""
import os
import re
import shutil
import subprocess
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
KICAD_CLI = "/Applications/KiCad/KiCad.app/Contents/MacOS/kicad-cli"
PCB = os.path.join(HERE, "carrier-mill", "carrier-mill.kicad_pcb")
OUT = os.path.join(HERE, "carrier-mill", "fab", "carrier-silk.svg")
JOB_OUT = os.path.expanduser("~/PCBMill/carrier/out/carrier-silk.svg")
W, H = 96.0, 96.0  # outline centerline: the Ø96 board


def plot(layer, tmp, drills):
    out = os.path.join(tmp, layer + ".svg")
    subprocess.run([KICAD_CLI, "pcb", "export", "svg", "--layers", layer,
                    "--exclude-drawing-sheet", "--page-size-mode", "2",
                    "--black-and-white", "--drill-shape-opt", drills, "-o", out, PCB],
                   check=True, capture_output=True)
    s = open(out).read()
    body = s[s.index(">", s.index("<svg")) + 1: s.rindex("</svg>")]
    body = re.sub(r"<(title|desc)>.*?</\1>", "", body, flags=re.S)
    return re.sub(r"<text\b.*?</text>", "", body, flags=re.S)


with tempfile.TemporaryDirectory() as tmp:
    silk = plot("F.Silkscreen", tmp, "0")
    edge = plot("Edge.Cuts", tmp, "2")
    # stroked circles are real silk (C1, C4 and the standing R4's outlines); a drill mark
    # would be a filled one
    for c in re.findall(r"<g [^>]*>\s*(?:<circle[^>]*>\s*)+", silk):
        assert "fill:none" in c, "drill marks leaked into the silk"
    assert "<text" not in silk + edge, "hidden KiCad text survived"

edge = re.sub(r"#000000|black", "#999999", edge, flags=re.I)
edge = re.sub(r"fill:#999999; fill-opacity:1.0000; stroke:none;",
              "fill:none; stroke:#999999; stroke-width:0.1;", edge)
holes = edge.count("<circle")
svg = "\n".join([
    '<?xml version="1.0" standalone="no"?>',
    '<svg xmlns="http://www.w3.org/2000/svg" version="1.1" width="%.4fmm" height="%.4fmm" '
    'viewBox="-0.05 -0.05 %.4f %.4f">' % (W + 0.1, H + 0.1, W + 0.1, H + 0.1),
    "<title>Tonie Rocket carrier: F.Silkscreen legend, component (fiberglass) side up, NOT "
    "mirrored. Black = Score. Grey = align only, do not output.</title>",
    '<g id="ALIGN-ONLY-holes-and-outline-do-not-burn">', edge, "</g>",
    '<g id="SILK-score">', silk, "</g>",
    "</svg>", ""])
os.makedirs(os.path.dirname(OUT), exist_ok=True)
open(OUT, "w").write(svg)
if os.path.isdir(os.path.dirname(JOB_OUT)):
    shutil.copy(OUT, JOB_OUT)
print("silk + %d holes drawn for alignment -> %s" % (holes, OUT))
