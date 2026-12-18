"""Single-sided, milled variant of the carrier board (carrier-mill/).

Same circuit as V1 (gen_pcb.py), laid out for the SLN Tormach + pcbmill:
  * every track on B.Cu, no vias; THT parts on the bare F face (no SMD since 2026-12-16)
  * shop milled rules: 0.5 clearance, 0.6 signal / 1.0 power tracks, 0.5 edge
  * a crossing the router cannot avoid hops over with a 0 ohm resistor (1/4 W axial,
    7.62 / 10.16 / 15.24 pitch), placed as a real part R11, R12 ... so F8 keeps it.
    Copper also passes between the pads of every 10.16 mm THT resistor, so R1-R6 are
    free crossings too.
  * GND: routed as a tree last (so it is connected whatever the pour does), then a B.Cu
    pour at the milled zone settings (0.6 clearance, 0.5 minimum width, thermals).

Two passes, because the 0R links are schematic parts:
    python3 gen_sch.py carrier-mill --mill          # schematic, no links yet
    kicad-cli sch export netlist ... carrier-mill.net
    $KIPY gen_pcb_mill.py                           # routes, writes carrier-mill/links.json
    python3 gen_sch.py carrier-mill --mill          # now adds R11.. from links.json
    kicad-cli sch export netlist ...
    $KIPY gen_pcb_mill.py                           # same route, links placed on their parts
The route is deterministic, so pass 2 reproduces pass 1 and puts each link footprint on
its schematic part (checked: same count, same lengths).
"""
import json
import math
import re
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
_argv = sys.argv[:]
sys.argv = [sys.argv[0]]
import gen_pcb as g        # noqa: E402  (reuses outline, terminals, helpers)
sys.argv = _argv
import pcbnew              # noqa: E402
import gridroute           # noqa: E402

PROJ = os.path.join(HERE, "carrier-mill")
g.PROJ = PROJ
g.NETFILE = os.path.join(PROJ, "carrier-mill.net")
g.LIBS = {"carrier": os.path.join(PROJ, "carrier.pretty")}
OUT = sys.argv[1] if len(sys.argv) > 1 else os.path.join(PROJ, "carrier-mill.kicad_pcb")
LINKS = os.path.join(PROJ, "links.json")
V, unV, mm = g.V, g.unV, g.mm

SIG_W, PWR_W = 0.6, 1.0
CLEAR = 0.5                    # DRC clearance (deskhack: "what actually gets milled")
gridroute.CLR = 0.55           # router: +0.05 for diagonal corner cuts
LINK_FP = {7.62: "R_Axial_DIN0207_L6.3mm_D2.5mm_P7.62mm_Horizontal",
           10.16: "R_Axial_DIN0207_L6.3mm_D2.5mm_P10.16mm_Horizontal",
           15.24: "R_Axial_DIN0207_L6.3mm_D2.5mm_P15.24mm_Horizontal"}
LINK_REF0 = 11                 # links are R11, R12, ...

# ref: (x, y, rot)   board mm, origin at the board centre, y down (wall side = -y)
PLACE = {
    # unchanged from V1: the module across the front band, XIAO, amp, terminals
    "J3": (0.0, 30.0, -90.0),
    "J4": (-12.38, -7.62, -90.0),
    "J5": (-12.38, 7.62, -90.0),
    "J6": (11.0, -7.62, 0.0),
    "J9": g.terminal_place(3, -56.0),
    "J8": g.terminal_place(3, -33.0),
    "J7": g.terminal_place(4, -8.0),
    "J1": g.terminal_place(2, 24.0),
    # light sensor (2026-12-15): left rim, beside the XIAO's D6/D7 end, inside the GND rail's
    # arc (it ends at -116) so GND taps it from outside like the other terminals
    "J10": g.terminal_place(4, -100.0),
    # T2A square fuse (TE5, bought 12-12), THT on F; origin = pad 1 (+9V_IN, toward J1), pad 2
    # 5.08 below.  Was the 1812 SMD PTC on B until 2026-12-13.  Body clears C4 and H2's keepout.
    "F1": (22.5, -31.4, -90.0),
    # front: bulk + decoupling at the XIAO 5V pin
    "C2": (-12.38, 11.0, 180.0),           # disc P5: pad 1 (+5V) under J5.1, GND pad left
    "C1": (-6.5, 14.9, 180.0),             # 220 uF, GND pad left (toward J3.4)
    # JP1 = unfitted 0R position (V1's open SD jumper) under the XIAO (8.5 mm sockets):
    # it lies across the I2S bundle, pad 1 above it (D5 comes down to it from the wall
    # row), pad 2 below it (to J6.5 under the centre hole).  AMP_SD has to cross the
    # bundle in every topology (SD sits between DIN and GND/VIN on the amp), and on D7
    # it ran under the J5 row and sealed J5.2/C2.2 off from ground (seed search 12-13).
    "JP1": (-18.7, -1.6, -45.0),           # inside the XIAO, across the I2S bundle (see below)
    # switch: R5 QUIET, R6 LOUD stand left of the M3 post (pad 1 at the bottom); the
    # J4 tracks reach them over the row, LOUD (D3, J4.4) outer, QUIET (D4, J4.5) inner
    "R5": (-33.4, -5.14, 90.0),            # pad 2 (-33.4, -15.3) -> J9.1 inside J9.2
    "R6": (-36.6, -5.14, 90.0),            # pad 2 (-36.6, -15.3) -> J9.3
    # flame: DIP-14 on its side above the XIAO, gate C (A = pin 9 right above J4.3,
    # Y = pin 8 at the left end); R4 (7.62) points at J8.2
    "U1": (-6.5, -25.0, -90.0),            # pins 1-7 along y -25 (x -6.5..-21.74), 14-8 at y -17.38
    "R4": (-25.0, -27.6, 33.0),            # standing, parallel to J8's inner edge; pad 2 (-22.87, -28.98)
    "C3": (-14.7, -28.5, 180.0),           # pad 1 +5V (U1.5 side), pad 2 GND (U1.7 side)
    "C4": (9.0, -29.0, 0.0),               # 1000 uF on the wall 5 V rail
    # console (J7 on this board: BTN, CON_DIN, GND, +5V from the right).  Until 2026-12-16 J7.2
    # was LED- switched by Q1 (SOT-23 on B) with R3 pull-down; now the console is a WS2812B
    # chain (CRT 4 + LAUNCH 6) driven by U1 gate D (12 A, 11 Y, 13 OE#) and R2 330R in series.
    "R1": (0.5, -25.54, 90.0),             # pad 2 (0.5, -35.7) -> J7.1
    # R2 lies across the top of U1 (2026-12-16): pad 1 just above U1.11, pad 2 (-3.96, -12.8)
    # east of the chip, so its body bridges CON_IO (J4.2 -> U1.12) the way a 0R link would, and
    # CON_DIN drops down the old LED corridor to J7.2.  Left at (-3, -25.54) upright, U1.11 had
    # to cross CON_IO: best of 96 orders = all routed but 8 links, or BTN_IO failed.
    "R2": (-14.12, -12.8, 0.0),
    # Toniebox out: wire entry faces the centre hole, where the #1201 pigtail comes down. Until
    # 2026-12-13 it was rot 180 with the entry 2 mm from C4 (Scott, 3D preview). Pin order swapped
    # in the mill schematic (1 GND, 2 +9V_IN) so both pads keep their holes and nets.
    "J2": (5.0, -16.5, 0.0),
}
SMD_ON_B = ()
F1_MODEL_ROT = -math.degrees(math.atan2(1.6, 5.1))   # negative: checked in the render 12-13

# (net, width, pads in join order).  Order = priority: the first nets get the straight
# lines, the later ones go round them or hop.
DEFAULT_ORDER = "23,24,25,15,18,13,8,9,17,12,14,10,11,20,19,22,16,21"
PINNED = 8                                     # ORDER_SEED shuffles only after these
ROUTE_PLAN = [
    ("/+9V_IN", PWR_W, [("J1", "1"), ("F1", "1"), ("J2", "2")]),
    ("/+9V", PWR_W, [("F1", "2"), ("J3", "1")]),
    # pinned order (PINNED): the I2S three INNER first (DIN, BCLK, LRC), each outer one
    # going round the last, then AMP_SD_IO (D7) outside them, over the top of the amp column.  Outer-first
    # let LRC hug the J5 row and box DIN in (seed search 2026-12-12).
    ("/I2S_DIN", SIG_W, [("J5", "4"), ("J6", "3")]),
    ("/I2S_BCLK", SIG_W, [("J5", "5"), ("J6", "2")]),      # D9 = BCLK
    ("/I2S_LRC", SIG_W, [("J5", "6"), ("J6", "1")]),       # D8 = LRC on this board
    ("/AMP_SD_IO", SIG_W, [("J4", "6"), ("JP1", "1")]),    # D5, down into the XIAO
    ("/AMP_SD", SIG_W, [("JP1", "2"), ("J6", "5")]),       # JP1 hops the bundle
    ("/+5V", PWR_W, [("J3", "3"), ("C1", "1"), ("C2", "1"), ("J5", "1"), ("J6", "7")]),
    ("/QUIET_IO", SIG_W, [("J4", "5"), ("R5", "1")]),     # D4
    ("/QUIET", SIG_W, [("R5", "2"), ("J9", "1")]),
    ("/LOUD_IO", SIG_W, [("J4", "4"), ("R6", "1")]),      # D3
    ("/LOUD", SIG_W, [("R6", "2"), ("J9", "3")]),
    ("/FLAME_IO", SIG_W, [("J4", "3"), ("U1", "9")]),
    ("/FLAME_5V", SIG_W, [("U1", "8"), ("R4", "1")]),
    ("/FLAME_DIN", SIG_W, [("R4", "2"), ("J8", "2")]),
    ("/BTN_IO", SIG_W, [("J4", "1"), ("R1", "1")]),
    ("/BTN", SIG_W, [("R1", "2"), ("J7", "1")]),
    ("/CON_IO", SIG_W, [("J4", "2"), ("U1", "12")]),       # D1 (same slots as the old LED nets,
    ("/CON_5V", SIG_W, [("U1", "11"), ("R2", "1")]),       # so DEFAULT_ORDER indices still hold)
    ("/CON_DIN", SIG_W, [("R2", "2"), ("J7", "2")]),
    ("/+5V", PWR_W, [("J8", "1"), ("C3", "1"), ("U1", "5"), ("J7", "4"), ("C4", "1")]),
    ("/+5V", SIG_W, [("U1", "5"), ("U1", "4"), ("U1", "2"), ("U1", "1"), ("U1", "14")]),
    ("/GND", SIG_W, [("J3", "2"), ("J3", "4"), ("C1", "2"), ("C2", "2"), ("J5", "2"),
                     ("J6", "6"), ("J1", "2"), ("J2", "1"), ("J7", "3"), ("J8", "3"),
                     ("J9", "2"), ("C3", "2"), ("C4", "2"),
                     ("U1", "7"), ("U1", "10"), ("U1", "13"), ("J10", "3")]),
    # light sensor (2026-12-15): D6 = SDA, D7 = SCL, the XIAO's 3V3 out
    ("/SDA", SIG_W, [("J4", "7"), ("J10", "1")]),
    ("/SCL", SIG_W, [("J5", "7"), ("J10", "2")]),
    ("/+3V3", SIG_W, [("J5", "3"), ("J10", "4")]),
]
RAIL_R, RAIL_A0, RAIL_A1 = 45.6, 154, 386     # degrees, y down: 270 = straight to the wall
RAIL_TAPS = [("J10", "3"), ("J9", "2"), ("J8", "3"), ("J7", "3"), ("J1", "2")]



# ------------------------------------------------------------------ board
# Module 3D models, exported from Scott's Fusion docs 2026-12-13 into carrier-mill/3d/:
#   max98357a.step  Home Automation > ESP 32 enclosures/Components "MAX98357A_3W_I2S_AMP" v27
#   xiao.step       HOT Projects "hot_info_orbs_xiao", component XIAO ESP32S3 PLUS (same outline as S3)
#   lm2596.step     Electronic Parts "LM2596"
# Offsets measured from the STEP files (stepgeo.py in the session scratchpad), checked by
# exporting each one alone and reading the hole positions back.  KiCad applies the angles
# negated (rotate x -90 = model +Y up), offsets are in the footprint's 3D frame (Y up).
# Heights: 8.5 mm sockets on the 1.5 board; a male header's plastic is 2.5 under each module.
#   amp:  header plastic y -4.08..-1.58 in the model, so model y=0 sits 8.5 + 4.08 = 12.58 up;
#         model pin row x -7.62..7.62 at z 7.0 (pin 1 LRC at -7.62, Adafruit order, by silk
#         order not verified), terminal toward +x.
#   XIAO: PCB y -0.61..0.99, header plastic under it: 8.5 + 2.5 + 0.61 = 11.61; pin rows at
#         model z 1.491 / -13.76, pins x -5.997..9.271; USB-C receptacle (solid 8.94 x 7.3,
#         overhangs the edge 1.5) at model +x, so model +x -> board +x, toward the centre.
#   LM2596: PCB z 0..1.25, pads 39.9 x 16.9 in the model vs 40.5 x 17.75 on the proven
#         footprint (the model is approximate; holes centred); sits on 2.5 header plastic.
#         IN vs OUT end NOT verified: both ends of the model look alike (an 8 mm cap at each).
MODELS = {
    "J6": ("max98357a.step", (7.0, -7.62, 12.58), (-90, 0, 90)),
    "J4": ("xiao.step", (13.75, -9.257, 11.61), (-90, 0, -90)),
    "J3": ("lm2596.step", (-10.0, 21.5, 2.5), (0, 0, 90)),
}


def add_module_model(fp, ref):
    f, off, rot = MODELS[ref]
    m = pcbnew.FP_3DMODEL()
    m.m_Filename = "${KIPRJMOD}/3d/" + f
    m.m_Offset = pcbnew.VECTOR3D(*off)
    m.m_Rotation = pcbnew.VECTOR3D(*rot)
    m.m_Scale = pcbnew.VECTOR3D(1, 1, 1)
    fp.Add3DModel(m)


def place_parts(board, comps, pads, links):
    nets = {}
    for name in sorted(set(pads.values())):
        ni = pcbnew.NETINFO_ITEM(board, name)
        board.Add(ni)
        nets[name] = ni
    fps = {}
    for ref in sorted(comps):
        if ref in links:
            continue              # placed after routing, on the hop the router chose
        c = comps[ref]
        fp = g.load_fp(c["footprint"])
        fp.SetReference(ref)
        fp.SetValue(c["value"])
        fp.SetPath(pcbnew.KIID_PATH("/" + c["uuid"]))
        fp.SetSheetname("/")
        fp.SetSheetfile("carrier-mill.kicad_sch")
        fp.SetField("Datasheet", "~")
        fp.SetExcludedFromBOM(False)
        board.Add(fp)
        if ref.startswith("H"):
            x, y = g.HOLES[int(ref[1:]) - 1]
            rot = 0.0
        else:
            x, y, rot = PLACE[ref]
        fp.SetPosition(V(x, y))
        fp.SetOrientationDegrees(rot)
        if ref in SMD_ON_B:
            fp.Flip(fp.GetPosition(), pcbnew.FLIP_DIRECTION_LEFT_RIGHT)
        if ref in MODELS:
            add_module_model(fp, ref)
        if ref == "F1":
            # KiCad ships no model for the 395 (TE5) footprint.  Stand-in: the BelFuse 0ZRE radial
            # PTC body (8.3 x 3.8, close to TE5's 8.5 x 4), whose own footprint has pad 2 at
            # (5.1, 1.6): turned by that angle so its leads land on these two pads.
            fp.Models().clear()
            m = pcbnew.FP_3DMODEL()
            m.m_Filename = "${KICAD10_3DMODEL_DIR}/Fuse.3dshapes/Fuse_BelFuse_0ZRE_0ZRE0005FF_L8.3mm_W3.8mm.step"
            m.m_Rotation = pcbnew.VECTOR3D(0, 0, F1_MODEL_ROT)
            fp.Add3DModel(m)
        for p in fp.Pads():
            key = (ref, p.GetNumber())
            if key in pads:
                p.SetNet(nets[pads[key]])
        fps[ref] = fp
    return nets, fps


# ---- shop-milled pads (Scott, 2026-12-13): "larger than std pads are helpful on these shop
# made boards".  The router runs on the stock pad sizes (growing them first sealed the J4 row:
# an early net went round over it), then every pad grows into the room it has: round to
# PAD_ROUND (or drill + 1.6), or, where a neighbour pad is too close, an oval up to PAD_LONG
# long across that neighbour.  It keeps PAD_GAP to other pads and CLEAR + 0.05 to other nets'
# tracks; the GND pour is refilled round it afterwards.  Q1's SOT-23 pads grow outward.
PAD_ROUND, PAD_LONG, PAD_GAP = 2.6, 3.0, 1.0
TRACK_KEEP = CLEAR + 0.05


def _dseg(px, py, a, b):
    (ax, ay), (bx, by) = a, b
    L2 = (bx - ax) ** 2 + (by - ay) ** 2 or 1e-12
    t = max(0.0, min(1.0, ((px - ax) * (bx - ax) + (py - ay) * (by - ay)) / L2))
    return math.hypot(px - ax - t * (bx - ax), py - ay - t * (by - ay))


def grow_pads(board, fps):
    segs = [(t.GetNetname(), unV(t.GetStart()), unV(t.GetEnd()), t.GetWidth() / 2e6)
            for t in board.GetTracks()]
    pads = [(ref, p) for ref, fp in fps.items() for p in fp.Pads()
            if p.GetAttribute() != pcbnew.PAD_ATTRIB_NPTH]
    xy = {id(p): unV(p.GetPosition()) for _, p in pads}

    def fits(p, x, y, vx, vy, half_len, r):
        """capsule along (vx, vy), +-half_len, radius r: clear of other nets' tracks?"""
        n = max(2, int(half_len / 0.1) + 1)
        for k in range(-n, n + 1):
            cx, cy = x + vx * half_len * k / n, y + vy * half_len * k / n
            for net, a, b, hw in segs:
                if net != p.GetNetname() and _dseg(cx, cy, a, b) - hw < r + TRACK_KEEP:
                    return False
        return True

    def reach(p, x, y, vx, vy, r, cap):
        """how far (<= cap) a capsule of radius r can run from the hole centre along +v"""
        e = 0.0
        while e + 0.05 <= cap + 1e-9 and fits(p, x + vx * (e + 0.05) / 2, y + vy * (e + 0.05) / 2,
                                                vx, vy, (e + 0.05) / 2, r):
            e += 0.05
        return e

    plan = []
    for ref, p in pads:
        if p.GetAttribute() != pcbnew.PAD_ATTRIB_PTH:
            continue
        x, y = xy[id(p)]
        near = sorted((math.hypot(x2 - x, y2 - y), x2 - x, y2 - y)
                      for _, q in pads if q is not p for x2, y2 in [xy[id(q)]])
        d, ux, uy = near[0]
        sz = p.GetSize(pcbnew.F_Cu)
        w0 = max(sz.x, sz.y) / 1e6
        target = max(PAD_ROUND, p.GetDrillSize().x / 1e6 + 1.6)
        # a square pin-1 pad reaches its corners: check it as a circle through them
        k = math.sqrt(2) if p.GetShape() in (pcbnew.PAD_SHAPE_RECT, pcbnew.PAD_SHAPE_ROUNDRECT) else 1.0
        dia = min(target, d - PAD_GAP)
        while dia > w0 and not fits(p, x, y, 1, 0, 0.0, k * dia / 2):
            dia -= 0.05
        best = ("circle", dia, dia, 0.0) if dia > w0 + 0.01 else None
        if dia < target - 0.01:
            # oval across the nearest neighbour, as wide as the room toward it allows
            wide = max(min(d - PAD_GAP, target), min(sz.x, sz.y) / 1e6)
            ang = math.degrees(math.atan2(uy, ux)) + 90.0
            vx, vy = math.cos(math.radians(ang)), math.sin(math.radians(ang))
            while wide > 0.5 and not fits(p, x, y, vx, vy, 0.0, k * wide / 2):
                wide -= 0.05
            # each end grows on its own as far as tracks allow (tracks often pass one side of a
            # row only), half the gap to a pad that way; the copper is offset from the hole
            ext = []
            for sg in (1, -1):
                way = [dd for dd, ax, ay in near if sg * (ax * vx + ay * vy) > 0.7 * dd]
                cap = (PAD_LONG - wide) if not way else min(PAD_LONG - wide, (way[0] - PAD_GAP - wide) / 2)
                ext.append(reach(p, x, y, sg * vx, sg * vy, k * wide / 2, max(cap, 0.0)))
            room = PAD_LONG - wide
            ep, em = min(ext[0], room / 2), min(ext[1], room / 2)
            left = room - ep - em
            ep, em = ep + min(left, ext[0] - ep), em + min(left - min(left, ext[0] - ep), ext[1] - em)
            L = wide + ep + em
            if L > wide + 0.05 and wide * L > (best[1] ** 2 if best else w0 * w0) * 1.05:
                best = ("oval", wide, L, ang, (ep - em) / 2)
        if best:
            plan.append((p, best))
    for p, (kind, a, b, ang, *off) in plan:
        square = p.GetShape() in (pcbnew.PAD_SHAPE_RECT, pcbnew.PAD_SHAPE_ROUNDRECT)  # pin-1 marks stay square
        if kind == "circle":
            p.SetShape(pcbnew.PAD_SHAPE_RECT if square else pcbnew.PAD_SHAPE_CIRCLE)
            p.SetSize(pcbnew.F_Cu, pcbnew.VECTOR2I(mm(a), mm(a)))
        else:
            p.SetShape(pcbnew.PAD_SHAPE_RECT if square else pcbnew.PAD_SHAPE_OVAL)
            p.SetSize(pcbnew.F_Cu, pcbnew.VECTOR2I(mm(b), mm(a)))   # x = long
            p.SetOrientationDegrees(-ang)   # KiCad angles are CCW on screen, ang is y-down math
            o = off[0] if off else 0.0
            if abs(o) > 0.01:
                # offset is in the pad's own frame: pick the sign that lands the copper along +v
                want = (math.cos(math.radians(ang)) * o, math.sin(math.radians(ang)) * o)
                c0 = unV(p.GetPosition())
                for sgn in (1, -1):
                    p.SetOffset(pcbnew.F_Cu, pcbnew.VECTOR2I(mm(sgn * o), 0))
                    sx, sy = unV(p.ShapePos(pcbnew.F_Cu))
                    if math.hypot(sx - c0[0] - want[0], sy - c0[1] - want[1]) < 0.02:
                        break
                else:
                    raise RuntimeError("pad offset sign: %s" % p.GetParentFootprint().GetReference())
    q1 = fps.get("Q1")
    if q1:
        for p in q1.Pads():
            sz = p.GetSize(pcbnew.F_Cu)
            off = p.GetFPRelativePosition()
            sgn = 1 if off.x > 0 else -1
            for ext in (0.8, 0.6, 0.4, 0.2, 0.0):          # longer outward, as far as tracks allow
                p.SetSize(pcbnew.F_Cu, pcbnew.VECTOR2I(sz.x + mm(ext), sz.y))
                p.SetFPRelativePosition(pcbnew.VECTOR2I(off.x + sgn * mm(ext / 2), off.y))
                x, y = unV(p.GetPosition())
                th = math.radians(-p.GetOrientationDegrees())
                if fits(p, x, y, math.cos(th), math.sin(th), (sz.x / 1e6 + ext) / 2,
                        sz.y / 2e6 + 0.05):
                    break
    return plan



def rules(board):
    ds = board.GetDesignSettings()
    ds.SetCopperLayerCount(2)          # 2-layer stackup, B.Cu carries everything
    ds.SetBoardThickness(mm(1.5))   # the 1.5 mm single-sided blanks ordered 12-13
    ds.m_MinClearance = mm(0.4)
    ds.m_TrackMinWidth = mm(0.4)
    ds.m_CopperEdgeClearance = mm(0.5)
    ds.m_HoleClearance = mm(0.25)
    ds.m_HoleToHoleMin = mm(0.25)
    ds.m_MinThroughDrill = mm(0.3)
    ds.m_MinSilkTextHeight = mm(0.8)
    ds.m_MinSilkTextThickness = mm(0.15)
    ds.m_SilkClearance = mm(0.0)


def courtyard_rects(fps):
    rects = []
    for ref, fp in fps.items():
        if fp.IsFlipped():
            continue
        cy = fp.GetCourtyard(pcbnew.F_CrtYd)
        if cy.OutlineCount() == 0:
            continue
        bb = cy.BBox()
        x0, y0 = unV(bb.GetOrigin())
        x1, y1 = unV(bb.GetEnd())
        rects.append(gridroute.Shape("rect", ref, (0,), x0, y0, x1, y1))
    return rects


def run_router(fps):
    keep = [(x, y, g.R_HOLE_KEEP) for x, y in g.HOLES] + [(0.0, 0.0, g.R_CENTRE_KEEP)]
    rt = gridroute.Router(g.R_BOARD, 0.5, keep, single=True, jumpers=True)
    rt.top_rects = courtyard_rects(fps)
    for ref, fp in fps.items():
        for p in fp.Pads():
            if p.GetAttribute() == pcbnew.PAD_ATTRIB_NPTH or not p.GetNetname():
                continue
            x, y = unV(p.GetPosition())
            bb = p.GetBoundingBox()
            x0, y0 = unV(bb.GetOrigin())
            x1, y1 = unV(bb.GetEnd())
            w, h = x1 - x0, y1 - y0
            if abs(w - h) < 0.01 and p.GetShape() in (pcbnew.PAD_SHAPE_CIRCLE, pcbnew.PAD_SHAPE_OVAL):
                rt.add_pad((ref, p.GetNumber()), p.GetNetname(), x, y, "circle", w / 2, (0,),
                           (x, y, w / 2))
            else:
                rt.add_pad((ref, p.GetNumber()), p.GetNetname(), x, y, "rect", min(w, h) / 2, (0,),
                           (x0, y0, x1, y1))
    failed = []
    for net, width, keys in ROUTE_PLAN:
        for k in keys:
            assert rt.pads[k][0] == net, (k, rt.pads[k][0], net)
    # GND rail round the wall-side rim, behind the terminals (their pads sit at r 42.4,
    # the rail at r RAIL_R): every terminal's GND pin taps it from outside, so the signals
    # coming in to the terminals from the board never cross ground.
    rail = [(RAIL_R * math.cos(math.radians(t)), RAIL_R * math.sin(math.radians(t)))
            for t in range(RAIL_A0, RAIL_A1 + 1, 4)]
    rt.add_fixed("/GND", PWR_W, rail)
    idx = list(range(len(ROUTE_PLAN)))         # entries by their ROUTE_PLAN index
    seed = os.environ.get("ORDER_SEED")
    # default tail order (2026-12-16, console on gate D): the 12-13 order with BTN_IO moved up
    # to 4th; every net routed, 3 links (2 GND + 1 CON_DIN 15.24). 16 random orders did worse.
    # Before: ORDER_SEED 11 of the 12-13 search (39 seeds), 2 links, both GND.  ORDER / ORDER_SEED override it for a new search.
    order = os.environ.get("ORDER") or (None if seed else DEFAULT_ORDER)
    if order:                                  # explicit tail order (promotion search)
        head = [int(t) for t in order.split(",") if t]
        idx = idx[:PINNED] + head + [i for i in idx[PINNED:] if i not in head]
    elif seed:                                 # search: shuffle all but the pinned head
        import random
        tail = idx[PINNED:]
        random.Random(int(seed)).shuffle(tail)
        idx = idx[:PINNED] + tail
    plan = ([(None, ("/GND", SIG_W, [k])) for k in RAIL_TAPS]
            + [(i, ROUTE_PLAN[i]) for i in idx])
    print("ORDERUSED", ",".join(str(i) for i in idx[PINNED:]), file=sys.stderr)

    def on_tree(net, key):
        x, y = rt.pads[key][1], rt.pads[key][2]
        i, j = rt.ij(x, y)
        return (0, j * rt.N + i) in rt.tree.get(net, ())

    # the I2S three go over the centre hole together, so JP1 can hop all three: a
    # blocker from the hole down to the board edge stands while they route (DIN alone
    # otherwise goes under the hole and JP1's pad 2 is boxed in: run j0, 2026-12-13).
    i2s = {i for i, e in enumerate(ROUTE_PLAN) if e[0].startswith("/I2S_")}
    blocker = gridroute.Shape("seg", "__block__", (0,), 0.0, g.R_CENTRE_KEEP, 0.0, g.R_BOARD, 0.3)
    for pi, (net, width, keys) in plan:
        if pi in i2s and blocker not in rt.shapes:
            rt.add_shape(blocker)
        elif pi not in i2s and blocker in rt.shapes and pi is not None:
            rt.shapes.remove(blocker)
        first = keys[0]
        if net in rt.tree and not on_tree(net, first):     # join what is already laid
            ok = any(rt.connect(net, w, first) for w in (width, 0.8, SIG_W) if w <= width)
            if not ok:
                failed.append((net, first, "trunk", pi))
            print("route", net, first, "-> trunk", "ok" if ok else "FAILED", file=sys.stderr)
        rt.join_pad(net, first)
        done = {first}
        todo = list(keys[1:])
        while todo:
            def dmin(k):
                px, py = rt.pads[k][1], rt.pads[k][2]
                return min(math.hypot(px - rt.pads[d][1], py - rt.pads[d][2]) for d in done)
            todo.sort(key=dmin)
            k = todo.pop(0)
            ok = False
            for w in (width, 0.8, SIG_W):
                if w <= width and rt.connect(net, w, k):
                    ok = True
                    break
            if ok:
                rt.join_pad(net, k)
                done.add(k)
            else:
                failed.append((net, k, "", pi))
            print("route", net, k, "ok" if ok else "FAILED", file=sys.stderr)
    return rt, failed


def add_tracks(board, nets, rt):
    for net, width, L, pts in rt.out_tracks:
        for a, b in zip(pts, pts[1:]):
            t = pcbnew.PCB_TRACK(board)
            t.SetStart(V(*a))
            t.SetEnd(V(*b))
            t.SetWidth(mm(width))
            t.SetLayer(pcbnew.B_Cu)
            t.SetNet(nets[net])
            board.Add(t)


def link_list(rt):
    """The router's hops as 0R links: snap each to its pitch, centre it on the hop."""
    out = []
    for net, x1, y1, x2, y2 in rt.out_jumpers:
        L = math.hypot(x2 - x1, y2 - y1)
        pitch = min(LINK_FP, key=lambda p: abs(p - L))
        assert abs(pitch - L) < 0.2, (net, L)
        ang = math.degrees(math.atan2(-(y2 - y1), x2 - x1))     # KiCad: + = CCW on screen
        cx, cy = (x1 + x2) / 2, (y1 + y2) / 2
        ux, uy = (x2 - x1) / L, (y2 - y1) / L
        px, py = cx - ux * pitch / 2, cy - uy * pitch / 2       # pad 1 (footprint origin)
        out.append({"net": net, "pitch": pitch, "x": round(px, 4), "y": round(py, 4),
                    "rot": round(ang, 3), "footprint": "Resistor_THT:" + LINK_FP[pitch]})
    for k, d in enumerate(out):
        d["ref"] = "R%d" % (LINK_REF0 + k)
    return out


def place_links(board, nets, comps, links):
    fps = {}
    for d in links:
        c = comps[d["ref"]]
        assert c["footprint"] == d["footprint"], (d["ref"], c["footprint"], d["footprint"])
        fp = g.load_fp(c["footprint"])
        fp.SetReference(d["ref"])
        fp.SetValue(c["value"])
        fp.SetPath(pcbnew.KIID_PATH("/" + c["uuid"]))
        fp.SetSheetname("/")
        fp.SetSheetfile("carrier-mill.kicad_sch")
        fp.SetField("Datasheet", "~")
        fp.SetExcludedFromBOM(False)
        board.Add(fp)
        fp.SetPosition(V(d["x"], d["y"]))
        fp.SetOrientationDegrees(d["rot"])
        for p in fp.Pads():
            p.SetNet(nets[d["net"]])
        fps[d["ref"]] = fp
    return fps


def mark_link_jumpers(path):
    """KiCad 10 jumper pad groups: a 0R link's two pads are one conductor, so DRC and the
    ratsnest stop asking for copper between them.  The Python API cannot set the group
    (the vector is unwrapped), so it is written into the saved file."""
    t = open(path).read()
    parts = re.split(r"(?m)^(?=\t\(footprint )", t)
    for i, p in enumerate(parts):
        if '"0R link"' in p:
            q = p.replace("(duplicate_pad_numbers_are_jumpers no)",
                          '(duplicate_pad_numbers_are_jumpers no)\n\t\t(jumper_pad_groups ("1" "2"))', 1)
            assert q != p
            parts[i] = q
    open(path, "w").write("".join(parts))


def add_gnd_pour(board, ni):
    z = pcbnew.ZONE(board)
    z.SetLayer(pcbnew.B_Cu)
    z.SetNet(ni)
    z.SetLocalClearance(mm(0.6))
    z.SetMinThickness(mm(0.5))         # >= the isolation width: no slivers the V-bit leaves
    z.SetPadConnection(pcbnew.ZONE_CONNECTION_THT_THERMAL)
    z.SetThermalReliefGap(mm(0.5))
    z.SetThermalReliefSpokeWidth(mm(0.5))
    # NEVER, not ALWAYS (2026-12-17): on a milled board a removed island is not bare FR4, it is
    # blank copper with no isolation pass round it (pcbmill sliver FAILs: 156, 39, 14, 10 mm2 fields
    # next to pads). Kept, each island is drawn copper the V-bit outlines like any other; it floats.
    z.SetIslandRemovalMode(pcbnew.ISLAND_REMOVAL_MODE_NEVER)
    z.SetZoneName("GND_B")
    o = z.Outline()
    o.NewOutline()
    for x, y in g.circle_poly(0, 0, g.R_BOARD - 0.5, 96):
        o.Append(V(x, y))
    board.Add(z)
    pcbnew.ZONE_FILLER(board).Fill(board.Zones())


TERM_LABELS = dict(g.TERM_LABELS)
TERM_LABELS["J7"] = ("CONSOLE", ["BTN", "DIN", "GND", "+5V"])
TERM_LABELS["J10"] = ("LIGHT SENSOR", ["SDA", "SCL", "GND", "3V3"])
TERM_LABELS["J2"] = (g.TERM_LABELS["J2"][0], list(reversed(g.TERM_LABELS["J2"][1])))   # pins swapped on the mill board


def silk(board, fps):
    for ref, (title, labels) in TERM_LABELS.items():
        x0, y0, rot = PLACE[ref]
        ang = rot + 90.0
        fps[ref].Reference().SetVisible(False)
        if ref == "J1":
            # inward of J1 is C4's outline: pin labels beside the row ends, title beyond
            for lx, lab in ((-3.4, labels[0]), (6.9, labels[1]), (9.0, ref + " " + title)):
                bx, by = g.local_to_board(x0, y0, rot, lx, 0.0)
                g.add_text(board, lab, bx, by, ang, 0.9 if lx < 8 else 0.8, just=-1)
            continue
        for k, lab in enumerate(labels):
            bx, by = g.local_to_board(x0, y0, rot, k * 3.5, -3.8)
            g.add_text(board, lab, bx, by, ang, 0.9, just=-1)
        if ref == "J2":
            g.add_text(board, "J2 " + title, 10.6, -16.5, 0.0, 0.9, just=-1)
            continue
        n = len(labels)
        # J7/J8/J9: title beyond pin 1 (the other end has R4 and R5 standing there)
        lx = -3.1 if ref in ("J7", "J8", "J9") else (n - 1) * 3.5 + 3.1
        bx, by = g.local_to_board(x0, y0, rot, lx, -3.8)
        g.add_text(board, ref + " " + title, bx, by, ang, 0.8, just=-1)
    for h in ("H1", "H2", "H3", "H4"):
        fps[h].Reference().SetVisible(False)
    fps["J6"].Reference().SetVisible(False)           # the MAX98357A text names it
    fps["R4"].Reference().SetPosition(V(-27.0, -29.6))   # left of its body, clear of J8
    for ref, fp in fps.items():
        r = fp.Reference()
        if r.GetLayer() in (pcbnew.F_SilkS, pcbnew.B_SilkS):
            r.SetTextSize(pcbnew.VECTOR2I(mm(0.8), mm(0.8)))
            r.SetTextThickness(mm(0.15))
        pads = list(fp.Pads())
        if ref[0] in "RCJ" and len(pads) == 2 and not fp.IsFlipped():
            (ax, ay), (bx, by) = (unV(p.GetPosition()) for p in pads)
            if math.hypot(bx - ax, by - ay) > 6.0:       # axial body between the pads
                a = math.degrees(math.atan2(-(by - ay), bx - ax))
                a = (a + 90.0) % 180.0 - 90.0                # keep it readable
                r.SetPosition(V((ax + bx) / 2, (ay + by) / 2))
                r.SetTextAngleDegrees(a)
                r.SetKeepUpright(False)
    value_labels(board, fps)
    # title + repo link: on the left rim (Scott's spot, 12-13) until J10 took it 2026-12-15;
    # now the same pair on the empty right rim, outboard of the amp, between H2 and H4
    g.add_text(board, "Tonie Rocket carrier V1-mill 2026-12-15", 39.5, 0.0, 90.0, 1.2)
    g.add_text(board, "github.com/scottdube/tonie-rocket", 42.0, 0.0, 90.0, 1.0)
    g.add_text(board, "XIAO ESP32-S3  USB-C ->", -20.0, -5.0, 0.0, 0.9)
    g.add_text(board, "MAX98357A", 15.2, -11.0, 0.0, 0.9)
    fix_silk_text(board)


VALUE_SKIP = ()          # refs that keep only their reference


def _box(bb, grow=0.0):
    g_ = mm(grow)
    return (bb.GetLeft() - g_, bb.GetTop() - g_, bb.GetRight() + g_, bb.GetBottom() + g_)


def _hit(a, b):
    return not (a[2] <= b[0] or b[2] <= a[0] or a[3] <= b[1] or b[3] <= a[1])


def _courtyard(fp):
    xs, ys = [], []
    for it in fp.GraphicalItems():
        if it.GetLayer() == pcbnew.F_CrtYd:
            bb = it.GetBoundingBox()
            xs += [bb.GetLeft(), bb.GetRight()]
            ys += [bb.GetTop(), bb.GetBottom()]
    if not xs:
        return _box(fp.GetBoundingBox(False))
    return (min(xs), min(ys), max(xs), max(ys))


VALUE_SHORT = {"0R link": "link", "T2A slow-blow TE5": "T2A"}
# no single-line spot clears J8, J9's labels and U1 round R4: two lines where its reference was,
# checked by eye on a render (2026-12-17); the box test overstates angled text
VALUE_STACKED = {"R4": (-27.0, -29.6, 33.0, 0.8)}


def value_labels(board, fps):
    """"R2 330R" on F.Silk beside each passive's body (2026-12-17, Scott: no values on the silk).
    The legend is lasered onto the fiberglass side, and the STEP is what he assembles from. The
    reference on the body centre is hidden by the part, so it is hidden and the label goes on the
    spot nearest the part (along its axis, then across) that clears, by KiCad's exact shapes, every
    other part's courtyard, the part's own courtyard by 0.25, every pad and every silk text.
    Exact shapes, not boxes: a box round a 45 degree part is far bigger than the part and pushed
    R12's label 5 mm away (Scott's screenshot, 2026-12-17). Where nothing clears, the reference
    stays as it was (or VALUE_STACKED)."""
    def bb(item, layer):
        r = item.GetEffectiveShape(layer).BBox()
        return (r.GetLeft(), r.GetTop(), r.GetRight(), r.GetBottom())

    parts = [r for r in sorted(fps) if r[0] in "RCF" and r not in VALUE_SKIP]
    obst = []               # (item, layer, gap, owner ref)
    for ref, fp in fps.items():
        for it in fp.GraphicalItems():
            if it.GetLayer() == pcbnew.F_SilkS:
                obst.append((it, pcbnew.F_SilkS, SILK_GAP, ref))
        for pd in fp.Pads():
            obst.append((pd, pcbnew.F_Cu, SILK_PAD_GAP, ref))
        r = fp.Reference()
        if r.IsVisible() and r.GetLayer() == pcbnew.F_SilkS and ref not in parts:
            obst.append((r, pcbnew.F_SilkS, SILK_GAP, ref))
    for d in board.GetDrawings():
        if d.GetLayer() == pcbnew.F_SilkS:
            obst.append((d, pcbnew.F_SilkS, SILK_GAP, ""))
    obst = [(it, ly, gp, o, bb(it, ly)) for it, ly, gp, o in obst]
    # filled courtyards: an outline rectangle's shape is only its border, so a label wholly
    # inside a part would not touch it; sample the label against the polygon instead
    crt = []
    for ref, fp in fps.items():
        cp = fp.GetCourtyard(pcbnew.F_CrtYd)
        if cp.OutlineCount():
            r = cp.BBox()
            crt.append((ref, cp, (r.GetLeft(), r.GetTop(), r.GetRight(), r.GetBottom())))

    def samples(t):
        a0 = t.GetTextAngleDegrees()
        t.SetTextAngleDegrees(0.0)
        r = t.GetEffectiveShape(pcbnew.F_SilkS).BBox()
        hl, hh = r.GetWidth() / 2e6, r.GetHeight() / 2e6
        t.SetTextAngleDegrees(a0)
        th = math.radians(a0)
        ux, uy, nx, ny = math.cos(th), -math.sin(th), -math.sin(th), -math.cos(th)
        c = t.GetEffectiveShape(pcbnew.F_SilkS).BBox().Centre()
        cx, cy = c.x / 1e6, c.y / 1e6
        return [pcbnew.VECTOR2I(mm(cx + ux * hl * i + nx * hh * j), mm(cy + uy * hl * i + ny * hh * j))
                for i in (-1, -0.5, 0, 0.5, 1) for j in (-1, 0, 1)]

    def clear(t, ref):
        ts = t.GetEffectiveShape(pcbnew.F_SilkS)
        tb = bb(t, pcbnew.F_SilkS)
        corners = [(tb[0], tb[1]), (tb[2], tb[1]), (tb[0], tb[3]), (tb[2], tb[3])]
        rr = [math.hypot(px / 1e6 - g.CX, py / 1e6 - g.CY) for px, py in corners]
        if max(rr) > g.R_BOARD - 1.2 or min(rr) < 7.5:
            return False
        pts = None
        for o, cp, cb in crt:
            gm = mm(0.25 if o == ref else 0.0)
            if not _hit(tb, (cb[0] - gm, cb[1] - gm, cb[2] + gm, cb[3] + gm)):
                continue
            pts = pts or samples(t)
            if any(cp.Contains(q, -1, gm) for q in pts):
                return False
        for it, ly, gp, o, ib in obst:
            if o == ref and ly == pcbnew.F_SilkS:
                continue                    # its own outline: its courtyard (above) is outside it
            gm = mm(gp)
            if not _hit(tb, (ib[0] - gm, ib[1] - gm, ib[2] + gm, ib[3] + gm)):
                continue
            if ts.Collide(it.GetEffectiveShape(ly), gm):
                return False
        return True

    placed, missed = [], []
    for ref in parts:
        fp = fps[ref]
        val = fp.GetValue()
        t = g.add_text(board, "%s %s" % (ref, VALUE_SHORT.get(val, val)), 0.0, 0.0, 0.0, 0.8)
        t.SetKeepUpright(False)
        pads = [unV(p.GetPosition()) for p in fp.Pads()]
        mx = sum(p[0] for p in pads) / len(pads)
        my = sum(p[1] for p in pads) / len(pads)
        (ax, ay), (bx, by) = pads[0], pads[-1]
        axis = math.degrees(math.atan2(-(by - ay), bx - ax)) if len(pads) > 1 else 0.0
        tries = []
        for ang in (axis, axis + 90.0, 0.0, 90.0):
            ang = (ang + 90.0) % 180.0 - 90.0           # readable
            th = math.radians(ang)
            ux, uy = math.cos(th), -math.sin(th)        # text direction on the board
            nx, ny = -uy, ux
            for k in range(0, 41):                      # 0 .. 10 mm from the pads' centre
                d = k * 0.25
                for sgn in (1, -1):
                    for sl in (0.0, 0.75, -0.75, 1.5, -1.5):
                        tries.append((d + abs(sl) * 0.5 + (0.0 if ang == (axis + 90.0) % 180.0 - 90.0 else 0.3),
                                      ang, mx + sgn * nx * d + ux * sl, my + sgn * ny * d + uy * sl))
        tries.sort(key=lambda c: c[0])
        ok = False
        for _, ang, x, y in tries:
            t.SetTextAngleDegrees(ang)
            t.SetPosition(V(x, y))
            if clear(t, ref):
                ok = True
                break
        if ok:
            obst.append((t, pcbnew.F_SilkS, SILK_GAP, ref, bb(t, pcbnew.F_SilkS)))
            fp.Reference().SetVisible(False)
            placed.append(ref)
        elif ref in VALUE_STACKED:
            board.Remove(t)
            x, y, ang, size = VALUE_STACKED[ref]
            t = g.add_text(board, "%s\n%s" % (ref, VALUE_SHORT.get(val, val)), x, y, ang, size)
            t.SetKeepUpright(False)
            fp.Reference().SetVisible(False)
            placed.append(ref + " (2 lines)")
        else:
            board.Remove(t)
            missed.append(ref)
    print("value labels:", " ".join(placed), "| no room:", " ".join(missed) or "-")


SILK_GAP, SILK_PAD_GAP, TEXT_MOVE_MAX, TEXT_SLIDE_MAX = 0.15, 0.25, 2.5, 4.0


def _silk_texts(board):
    """Every visible F.Silk text: board texts, footprint fields and footprint texts."""
    out = []
    for d in board.GetDrawings():
        if d.GetClass() == "PCB_TEXT" and d.GetLayer() == pcbnew.F_SilkS:
            out.append((d, None))
    for fp in board.GetFootprints():
        for f in fp.GetFields():
            if f.IsVisible() and f.GetLayer() == pcbnew.F_SilkS:
                out.append((f, fp))
        for it in fp.GraphicalItems():
            if it.GetClass() == "PCB_TEXT" and it.GetLayer() == pcbnew.F_SilkS:
                out.append((it, fp))
    return out


def fix_silk_text(board):
    """The legend is lasered from F.Silkscreen onto the fiberglass side (Scott, 2026-12-17), so a
    text on a pad or across another silk item comes out broken. Each clashing text moves the
    smallest distance (along itself or across, up to TEXT_MOVE_MAX) that clears every silk item
    by SILK_GAP, every pad by SILK_PAD_GAP and the rim and centre hole. Uses KiCad's own shapes."""
    def bb(item, layer):
        r = item.GetEffectiveShape(layer).BBox()
        return (r.GetLeft(), r.GetTop(), r.GetRight(), r.GetBottom())

    texts = _silk_texts(board)
    statics = []            # (item, layer, gap, owner footprint)
    for fp in board.GetFootprints():
        for it in fp.GraphicalItems():
            if it.GetLayer() == pcbnew.F_SilkS and it.GetClass() != "PCB_TEXT":
                statics.append((it, pcbnew.F_SilkS, SILK_GAP, fp))
        for pd in fp.Pads():
            statics.append((pd, pcbnew.F_Cu, SILK_PAD_GAP, fp))
    for d in board.GetDrawings():
        if d.GetLayer() == pcbnew.F_SilkS and d.GetClass() != "PCB_TEXT":
            statics.append((d, pcbnew.F_SilkS, SILK_GAP, None))
    statics = [(it, ly, gp, o, bb(it, ly)) for it, ly, gp, o in statics]

    def clashes(t, owner):
        ts = t.GetEffectiveShape(pcbnew.F_SilkS)
        tb = bb(t, pcbnew.F_SilkS)
        for it, ly, gp, o, ib in statics:
            if o is not None and o is owner and ly == pcbnew.F_SilkS:
                continue                      # a field against its own footprint's outline
            if not _hit(tb, (ib[0] - mm(gp), ib[1] - mm(gp), ib[2] + mm(gp), ib[3] + mm(gp))):
                continue
            if ts.Collide(it.GetEffectiveShape(ly), mm(gp)):
                return it
        for u, _o in texts:
            if u is t or not u.IsVisible():
                continue
            ub = bb(u, pcbnew.F_SilkS)
            if _hit(tb, (ub[0] - mm(SILK_GAP), ub[1] - mm(SILK_GAP), ub[2] + mm(SILK_GAP), ub[3] + mm(SILK_GAP))) \
                    and ts.Collide(u.GetEffectiveShape(pcbnew.F_SilkS), mm(SILK_GAP)):
                return u
        corners = [(tb[0], tb[1]), (tb[2], tb[1]), (tb[0], tb[3]), (tb[2], tb[3])]
        rr = [math.hypot(px / 1e6 - g.CX, py / 1e6 - g.CY) for px, py in corners]
        if max(rr) > g.R_BOARD - 0.8 or min(rr) < 6.5:
            return "rim"
        return None

    # along the text (a) up to TEXT_SLIDE_MAX: a pin label reads outward from its pin, so it stays
    # in line with it; across (b) up to TEXT_MOVE_MAX
    sa = [k * 0.25 for k in range(-int(TEXT_SLIDE_MAX * 4), int(TEXT_SLIDE_MAX * 4) + 1)]
    sb = [k * 0.25 for k in range(-int(TEXT_MOVE_MAX * 4), int(TEXT_MOVE_MAX * 4) + 1)]
    offs = sorted(((a, b) for a in sa for b in sb
                   if math.hypot(a, b) <= TEXT_MOVE_MAX + 1e-9 or b == 0),
                  key=lambda ab: (math.hypot(ab[0], ab[1]), abs(ab[1])))
    moved, stuck = [], []
    for t, owner in texts:
        if not t.IsVisible() or clashes(t, owner) is None:
            continue
        x0, y0 = unV(t.GetPosition())
        th = math.radians(t.GetDrawRotation().AsDegrees())
        ux, uy, nx, ny = math.cos(th), -math.sin(th), -math.sin(th), -math.cos(th)
        size0 = t.GetTextHeight()
        sizes = [size0] + ([mm(0.8)] if size0 > mm(0.8) else [])     # 0.8 = the board's minimum
        found = False
        for sz in sizes:
            t.SetTextSize(pcbnew.VECTOR2I(sz, sz))
            for a, b in offs:
                t.SetPosition(V(x0 + a * ux + b * nx, y0 + a * uy + b * ny))
                if clashes(t, owner) is None:
                    moved.append("%s %.2f%s" % (t.GetText().replace("\n", "/"), math.hypot(a, b),
                                                "" if sz == size0 else " at 0.8"))
                    found = True
                    break
            if found:
                break
        if not found:
            t.SetTextSize(pcbnew.VECTOR2I(size0, size0))
            t.SetPosition(V(x0, y0))
            stuck.append("%s (%s)" % (t.GetText().replace("\n", "/"), clashes(t, owner).__class__.__name__))
            continue
    print("silk text moved:", "; ".join(moved) or "-")
    print("silk text still clashing:", "; ".join(stuck) or "-")


def net_classes(pro):
    d = json.load(open(pro))
    ns = d.setdefault("net_settings", {})
    cls = [c for c in ns.get("classes", []) if c.get("name") not in ("Power",)]
    for c in cls:
        if c.get("name") == "Default":
            c.update({"clearance": CLEAR, "track_width": SIG_W})
    base = dict(cls[0]) if cls else {"name": "Default"}
    pw = dict(base)
    pw.update({"name": "Power", "track_width": PWR_W, "clearance": CLEAR, "priority": 0})
    ns["classes"] = cls + [pw]
    ns["netclass_patterns"] = [{"netclass": "Power", "pattern": n} for n in g.POWER_NETS]
    # grow_pads changes every footprint's pads on purpose: not a library drift
    d.setdefault("board", {}).setdefault("design_settings", {}).setdefault(
        "rule_severities", {})["lib_footprint_mismatch"] = "ignore"
    json.dump(d, open(pro, "w"), indent=2)
    open(pro, "a").write("\n")


def score(board, nets, rt):
    """Search mode: hops as F.Cu stand-ins, pour, count what the connectivity says is open."""
    for net, x1, y1, x2, y2 in rt.out_jumpers:
        t = pcbnew.PCB_TRACK(board)
        t.SetStart(V(x1, y1))
        t.SetEnd(V(x2, y2))
        t.SetWidth(mm(0.6))
        t.SetLayer(pcbnew.F_Cu)
        t.SetNet(nets[net])
        board.Add(t)
    add_gnd_pour(board, nets["/GND"])
    board.BuildConnectivity()
    if os.environ.get("SAVEB"):
        pcbnew.SaveBoard(os.environ["SAVEB"], board)
    return board.GetConnectivity().GetUnconnectedCount(False)



def main():
    if os.environ.get("PLACE_JSON"):
        PLACE.update({k: tuple(v) for k, v in json.loads(os.environ["PLACE_JSON"]).items()})
    comps, pads = g.read_netlist()
    link_refs = {r for r, c in comps.items() if c["value"] == "0R link"}
    board = pcbnew.NewBoard(OUT)
    rules(board)
    nets, fps = place_parts(board, comps, pads, link_refs)
    g.outline(board)
    rt, failed = run_router(fps)
    add_tracks(board, nets, rt)
    if os.environ.get("SEARCH"):
        u = score(board, nets, rt)
        print("SCORE %d %d %d" % (u, len(failed), len(rt.out_jumpers)))
        print("FAILIDX", ",".join(sorted({str(f[3]) for f in failed if f[3] is not None})))
        return
    links = link_list(rt)
    json.dump(links, open(LINKS, "w"), indent=1)
    if link_refs:
        if len(link_refs) != len(links):
            raise SystemExit("schematic has %d links, the route made %d: rerun gen_sch.py"
                             % (len(link_refs), len(links)))
        fps.update(place_links(board, nets, comps, links))
    for f in failed:
        print("UNROUTED", f)
    print("links:", len(links), [(d["ref"], d["net"], d["pitch"]) for d in links])
    grow_pads(board, fps)
    if not os.environ.get("NOPOUR"):
        add_gnd_pour(board, nets["/GND"])
    silk(board, fps)
    pcbnew.SaveBoard(OUT, board)
    mark_link_jumpers(OUT)
    net_classes(os.path.splitext(OUT)[0] + ".kicad_pro")
    with open(os.path.splitext(OUT)[0] + ".kicad_dru", "w") as f:
        # a pad the router already reaches by track may take one pour spoke (J5.2 has a
        # track to C2.2 and room for one spoke; KiCad's default asks for two)
        f.write('(version 1)\n(rule "one spoke"\n  (constraint min_resolved_spokes 1))\n')
    print("wrote", OUT, "(links in schematic: %d)" % len(link_refs))


if __name__ == "__main__":
    main()
