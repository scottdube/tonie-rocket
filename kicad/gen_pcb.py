#!/usr/bin/env python3
"""Generate carrier/carrier.kicad_pcb from carrier/carrier.net.

Run with KiCad's own python (pcbnew module):
  /Applications/KiCad/KiCad.app/Contents/Frameworks/Python.framework/Versions/Current/bin/python3 gen_pcb.py [out.kicad_pcb]

Everything below is in BOARD coordinates: origin = board centre = bell axis, mm,
KiCad axes (x right, y DOWN), front view = the component side (F.Cu).  The board is
shifted by CX/CY onto the page when written.

Frame (see kicad/README.md): the board hangs component side DOWN, so KiCad's front
view is what you see lying under the rocket looking UP with the wall at the top of
the picture.  KiCad +x = main-doc world +x; KiCad +y = toward the rocket's FRONT
(away from the wall, main-doc -z); KiCad -y = the WALL side, where the umbilical
brings the 9 V lead, the flame wires and the console wires in.
"""
import math
import os
import sys

import pcbnew

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import sexp  # noqa: E402

PROJ = os.path.join(HERE, "carrier")
NETFILE = os.path.join(PROJ, "carrier.net")
OUT = sys.argv[1] if len(sys.argv) > 1 else os.path.join(PROJ, "carrier.kicad_pcb")
STOCK = "/Applications/KiCad/KiCad.app/Contents/SharedSupport/footprints"
LIBS = {"carrier": os.path.join(PROJ, "carrier.pretty")}

CX, CY = 150.0, 100.0          # page position of the board centre
R_BOARD = 48.0                 # outline Ø96
R_CENTRE = 6.0                 # Ø12 cutout for the Toniebox pigtail (#1201 molding Ø10.1)
R_CENTRE_KEEP = 8.0            # copper keeps 2 mm clear of the cutout
HOLES = [(-28.0, -18.0), (28.0, -18.0), (-28.0, 18.0), (28.0, 18.0)]   # 56 x 36 posts
R_HOLE_KEEP = 3.5              # Ø7 keepout = the bell post / an M3 washer

SIG_W, PWR_W, VIA_D, VIA_DRILL = 0.25, 1.0, 0.6, 0.3

mm = pcbnew.FromMM


def V(x, y):
    return pcbnew.VECTOR2I(mm(CX + x), mm(CY + y))


def unV(v):
    return (round(pcbnew.ToMM(v.x) - CX, 4), round(pcbnew.ToMM(v.y) - CY, 4))


# ------------------------------------------------------------------ netlist
def read_netlist():
    t = sexp.parse(open(NETFILE).read())
    comps = {}
    for c in sexp.find(sexp.first(t, "components"), "comp"):
        ref = sexp.first(c, "ref")[1].strip('"')
        comps[ref] = {
            "value": sexp.first(c, "value")[1].strip('"'),
            "footprint": sexp.first(c, "footprint")[1].strip('"'),
            "uuid": sexp.first(c, "tstamps")[1].strip('"'),
        }
    pads = {}   # (ref, pin) -> net name
    for n in sexp.find(sexp.first(t, "nets"), "net"):
        name = sexp.first(n, "name")[1].strip('"')
        for node in sexp.find(n, "node"):
            ref = sexp.first(node, "ref")[1].strip('"')
            pin = sexp.first(node, "pin")[1].strip('"')
            pads[(ref, pin)] = name
    return comps, pads


# ------------------------------------------------------------------ placement
def terminal_place(n, phi, r_front=46.6):
    """Horizontal Phoenix PT terminal at the rim, wire entry facing radially out.

    phi: compass angle in the KiCad view, 0 = straight up (the wall side), + clockwise.
    The stock footprint has its pins on local y = 0 along +x and the wire entry on
    local +y (body front at y 4.5).  Rotating by a = 180 - phi (KiCad: + = CCW on
    screen) points local +y at the rim.  Returns (x, y, rot) of the footprint origin
    (= pad 1); pad 1 ends up at the clockwise end.
    """
    u = (math.sin(math.radians(phi)), -math.cos(math.radians(phi)))
    a = 180.0 - phi
    t = (-math.cos(math.radians(phi)), -math.sin(math.radians(phi)))   # local +x on the board
    rp = r_front - 4.5
    c = (rp * u[0], rp * u[1])
    off = (n - 1) * 3.5 / 2
    return (round(c[0] - off * t[0], 4), round(c[1] - off * t[1], 4), a)




# ref: (x, y, rot)   rot = KiCad orientation in degrees, + = CCW on screen
PLACE = {
    # LM2596 module across the front band, IN end on the right: rot -90 (CW) puts
    # IN+ (pad 1) at front-right, OUT+ at front-left.  Corners at r 45.9: this part
    # is what sets the Ø96.
    "J3": (0.0, 30.0, -90.0),
    # XIAO ESP32-S3 centred at (-20, 0), rows along x, USB-C end toward the centre (+x).
    # J4 = D0..D6 row on the wall side (y -7.62), J5 = 5V..D7 row on the front side
    # (y +7.62).  Socket pin 1 sits at the USB end (x -12.38); rot -90 runs the pins
    # toward -x.  Row pitch 15.24 (600 mil).
    "J4": (-12.38, -7.62, -90.0),
    "J5": (-12.38, 7.62, -90.0),
    # MAX98357A breakout on a 1x7 socket at x 11, LRC (pin 1) on the wall side.  The
    # breakout body and its own speaker terminal stand out toward +x (Scott's photo:
    # header on one edge, terminal on the opposite edge).
    "J6": (11.0, -7.62, 0.0),
    "JP1": (14.6, -1.3, -90.0),        # under the amp body, on the SD lane
    # Toniebox out: beside the centre cutout, wire entry facing the cutout
    "J2": (-1.75, -16.5, 0.0),
    # rim terminals, wire entry facing out, all on the wall half where the cables arrive
    "J9": terminal_place(3, -56.0),    # SWITCH
    "J8": terminal_place(3, -33.0),    # FLAME
    "J7": terminal_place(4, -8.0),     # CONSOLE
    "J1": terminal_place(2, 24.0),     # 9V IN
    # power path
    "F1": (22.5, -28.5, -90.0),        # pad 1 (+9V_IN) toward J1
    "C1": (-8.5, 14.5, 0.0),           # 220 uF, pad 1 (+) on the +5V lane
    "C2": (-12.38, 11.3, -90.0),       # 100 nF right under the XIAO 5V pin
    # sound switch inputs
    "R5": (-20.0, -12.6, 90.0),        # QUIET, pad 1 toward J4.4
    "R6": (-22.54, -12.6, 90.0),       # LOUD, pad 1 toward J4.5
    # flame data
    "U1": (-21.0, -22.0, 180.0),       # A (pin 2) on the right, Y (4) upper left, VCC (5) lower left
    "C3": (-22.14, -18.6, -90.0),      # at U1 VCC
    "R4": (-21.0, -27.3, 90.0),
    "C4": (-12.5, -30.5, -90.0),       # 1000 uF at J8, pad 1 (+) on the J8 side
    # console
    "R2": (-5.5, -21.5, 90.0),
    "R3": (-3.0, -24.5, 0.0),
    "Q1": (-5.0, -30.5, 90.0),         # drain (3) toward J7.4
    "R1": (-1.0, -28.0, 90.0),
}


# ------------------------------------------------------------------ board
def load_fp(fpid):
    lib, name = fpid.split(":", 1)
    path = LIBS.get(lib, os.path.join(STOCK, lib + ".pretty"))
    fp = pcbnew.FootprintLoad(path, name)
    if fp is None:
        raise SystemExit("footprint not found: " + fpid)
    fp.SetFPID(pcbnew.LIB_ID(lib, name))
    return fp


def place_parts(board, comps, pads):
    nets = {}
    for name in sorted(set(pads.values())):
        ni = pcbnew.NETINFO_ITEM(board, name)
        board.Add(ni)
        nets[name] = ni
    fps = {}
    holes = iter(HOLES)
    for ref in sorted(comps):
        c = comps[ref]
        fp = load_fp(c["footprint"])
        fp.SetReference(ref)
        fp.SetValue(c["value"])
        fp.SetPath(pcbnew.KIID_PATH("/" + c["uuid"]))
        fp.SetSheetname("/")
        fp.SetSheetfile("carrier.kicad_sch")
        # keep schematic parity: gen_sch.py writes Datasheet "~" and in_bom yes on
        # every symbol, holes and the solder jumper included
        fp.SetField("Datasheet", "~")
        fp.SetExcludedFromBOM(False)
        board.Add(fp)
        if ref.startswith("H"):
            x, y = HOLES[int(ref[1:]) - 1]
            rot = 0.0
        else:
            x, y, rot = PLACE[ref]
        fp.SetPosition(V(x, y))
        fp.SetOrientationDegrees(rot)
        for p in fp.Pads():
            key = (ref, p.GetNumber())
            if key in pads:
                p.SetNet(nets[pads[key]])
        for t in list(fp.GraphicalItems()) + [fp.Reference(), fp.Value()]:
            if isinstance(t, pcbnew.PCB_TEXT) and t.GetLayer() in (pcbnew.F_SilkS, pcbnew.B_SilkS):
                if pcbnew.ToMM(t.GetTextThickness()) < 0.15:
                    t.SetTextThickness(mm(0.15))
        fps[ref] = fp
    return nets, fps


def pad_xy(fps, ref, pin):
    for p in fps[ref].Pads():
        if p.GetNumber() == pin:
            return unV(p.GetPosition())
    raise KeyError((ref, pin))


def add_circle(board, layer, x, y, r, width=0.1):
    s = pcbnew.PCB_SHAPE(board)
    s.SetShape(pcbnew.SHAPE_T_CIRCLE)
    s.SetLayer(layer)
    s.SetCenter(V(x, y))
    s.SetEnd(V(x + r, y))
    s.SetWidth(mm(width))
    board.Add(s)


def circle_poly(x, y, r, n=48):
    return [(x + r * math.cos(2 * math.pi * i / n), y + r * math.sin(2 * math.pi * i / n))
            for i in range(n)]


def add_keepout(board, pts, name):
    z = pcbnew.ZONE(board)
    z.SetIsRuleArea(True)
    z.SetLayerSet(pcbnew.LSET.AllCuMask())
    z.SetDoNotAllowTracks(True)
    z.SetDoNotAllowVias(True)
    z.SetDoNotAllowPads(False)       # the NPTH hole itself sits in it
    z.SetDoNotAllowZoneFills(True)
    z.SetDoNotAllowFootprints(False)
    z.SetZoneName(name)
    o = z.Outline()
    o.NewOutline()
    for x, y in pts:
        o.Append(V(x, y))
    board.Add(z)


def outline(board):
    ec = pcbnew.Edge_Cuts
    add_circle(board, ec, 0, 0, R_BOARD)
    add_circle(board, ec, 0, 0, R_CENTRE)          # routed cutout, not a footprint: F8-proof
    for i, (x, y) in enumerate(HOLES):
        add_keepout(board, circle_poly(x, y, R_HOLE_KEEP, 32), "post%d" % (i + 1))
    add_keepout(board, circle_poly(0, 0, R_CENTRE_KEEP, 48), "pigtail")


def rules(board):
    ds = board.GetDesignSettings()
    ds.SetCopperLayerCount(2)
    ds.SetBoardThickness(mm(1.6))
    ds.m_MinClearance = mm(0.2)
    ds.m_TrackMinWidth = mm(0.2)
    ds.m_CopperEdgeClearance = mm(0.5)
    ds.m_HoleClearance = mm(0.25)
    ds.m_HoleToHoleMin = mm(0.25)
    ds.m_MinThroughDrill = mm(0.3)
    ds.m_ViasMinSize = mm(0.6)
    ds.m_ViasMinAnnularWidth = mm(0.13)
    ds.m_MinSilkTextHeight = mm(0.8)
    ds.m_MinSilkTextThickness = mm(0.15)
    ds.m_SilkClearance = mm(0.0)


# ------------------------------------------------------------------ routing
# (net, width, pads in the order they join, layer preference 0 = F, 1 = B, None)
# The first pad seeds the tree; each next pad routes to the nearest copper of the net.
ROUTE_PLAN = [
    ("/+9V_IN", PWR_W, [("J1", "1"), ("F1", "1"), ("J2", "1")], 0),
    ("/+9V", PWR_W, [("F1", "2"), ("J3", "1")], 0),
    ("/GND", PWR_W, [("J3", "2"), ("J3", "4"), ("J1", "2"), ("J6", "6"), ("J5", "2"),
                     ("J2", "2")], 1),
    ("/+5V", PWR_W, [("J3", "3"), ("C1", "1"), ("C2", "1"), ("J5", "1"), ("J6", "7")], 0),
    ("/+5V", PWR_W, [("J7", "3"), ("C4", "1"), ("J8", "1")], 1),
    ("/+5V", 0.5, [("U1", "5"), ("C3", "1")], None),
    ("/I2S_LRC", SIG_W, [("J5", "5"), ("J6", "1")], None),
    ("/I2S_BCLK", SIG_W, [("J5", "6"), ("J6", "2")], None),
    ("/I2S_DIN", SIG_W, [("J5", "4"), ("J6", "3")], None),
    ("/AMP_SD_IO", SIG_W, [("J4", "6"), ("JP1", "1")], None),
    ("/AMP_SD", SIG_W, [("JP1", "2"), ("J6", "5")], None),
    ("/FLAME_IO", SIG_W, [("J4", "3"), ("U1", "2")], None),
    ("/FLAME_5V", SIG_W, [("U1", "4"), ("R4", "1")], None),
    ("/FLAME_DIN", SIG_W, [("R4", "2"), ("J8", "2")], None),
    ("/LED_GATE_IO", SIG_W, [("J4", "2"), ("R2", "1")], None),
    ("/LED_GATE", SIG_W, [("R2", "2"), ("R3", "1"), ("Q1", "1")], None),
    ("/LED_K", 0.5, [("Q1", "3"), ("J7", "4")], None),
    ("/BTN_IO", SIG_W, [("J4", "1"), ("R1", "1")], None),
    ("/BTN", SIG_W, [("R1", "2"), ("J7", "1")], None),
    ("/QUIET_IO", SIG_W, [("J4", "4"), ("R5", "1")], None),
    ("/QUIET", SIG_W, [("R5", "2"), ("J9", "1")], None),
    ("/LOUD_IO", SIG_W, [("J4", "5"), ("R6", "1")], None),
    ("/LOUD", SIG_W, [("R6", "2"), ("J9", "3")], None),
    ("/GND", 0.5, [("J3", "2"), ("C1", "2"), ("C2", "2"), ("J7", "2"), ("Q1", "2"), ("R3", "2"),
                   ("U1", "1"), ("U1", "3"), ("C3", "2"), ("C4", "2"), ("J8", "3"), ("J9", "2")], None),
]
# the 5 V branch to the wall-side loads hangs off the XIAO's 5V pin: join it to the trunk
JOIN_TRUNK = {("J7", "3"): ("J5", "1"), ("U1", "5"): ("C4", "1")}


def run_router(fps):
    import gridroute
    keep = [(x, y, R_HOLE_KEEP) for x, y in HOLES] + [(0.0, 0.0, R_CENTRE_KEEP)]
    rt = gridroute.Router(R_BOARD, 0.5, keep)
    for ref, fp in fps.items():
        for p in fp.Pads():
            if p.GetAttribute() == pcbnew.PAD_ATTRIB_NPTH or not p.GetNetname():
                continue
            x, y = unV(p.GetPosition())
            bb = p.GetBoundingBox()
            x0, y0 = unV(bb.GetOrigin())
            x1, y1 = unV(bb.GetEnd())
            w, h = x1 - x0, y1 - y0
            layers = (0, 1) if p.GetAttribute() == pcbnew.PAD_ATTRIB_PTH else (0,)
            if abs(w - h) < 0.01 and p.GetShape() in (pcbnew.PAD_SHAPE_CIRCLE, pcbnew.PAD_SHAPE_OVAL):
                rt.add_pad((ref, p.GetNumber()), p.GetNetname(), x, y, "circle", w / 2, layers,
                           (x, y, w / 2))
            else:
                rt.add_pad((ref, p.GetNumber()), p.GetNetname(), x, y, "rect", min(w, h) / 2, layers,
                           (x0, y0, x1, y1))
    failed = []
    done = set()
    for net, width, keys, pref in ROUTE_PLAN:
        first = keys[0]
        if first in JOIN_TRUNK:
            # route this pad to the trunk pad first, at this width
            if not rt.connect(net, width, first, pref, tgt_keys=None if (net in rt.tree) else [JOIN_TRUNK[first]]):
                failed.append((net, first, "trunk"))
        rt.join_pad(net, first)
        done.add(first)
        todo = [k for k in keys[1:] if k not in done or net == "/GND"]
        while todo:
            # nearest pad to anything already in this group
            def dmin(k):
                px, py = rt.pads[k][1], rt.pads[k][2]
                return min(math.hypot(px - rt.pads[d][1], py - rt.pads[d][2])
                           for d in done if rt.pads[d][0] == net)
            todo.sort(key=dmin)
            k = todo.pop(0)
            ok = False
            for w in (width, 0.5, SIG_W):
                if w > width:
                    continue
                if rt.connect(net, w, k, pref):
                    ok = True
                    break
            if ok:
                rt.join_pad(net, k)
                done.add(k)
            else:
                failed.append((net, k, ""))
            print("route", net, k, "ok" if ok else "FAILED", file=sys.stderr)
    return rt, failed


def add_tracks(board, nets, rt):
    lay = {0: pcbnew.F_Cu, 1: pcbnew.B_Cu}
    for net, width, L, pts in rt.out_tracks:
        for a, b in zip(pts, pts[1:]):
            t = pcbnew.PCB_TRACK(board)
            t.SetStart(V(*a))
            t.SetEnd(V(*b))
            t.SetWidth(mm(width))
            t.SetLayer(lay[L])
            t.SetNet(nets[net])
            board.Add(t)
    for net, x, y in rt.out_vias:
        add_via(board, nets[net], x, y)


def add_via(board, ni, x, y):
    v = pcbnew.PCB_VIA(board)
    v.SetPosition(V(x, y))
    v.SetWidth(mm(VIA_D))
    v.SetDrill(mm(VIA_DRILL))
    v.SetNet(ni)
    board.Add(v)
    return v


# ------------------------------------------------------------------ pour
def add_gnd_zone(board, ni, layer):
    z = pcbnew.ZONE(board)
    z.SetLayer(layer)
    z.SetNet(ni)
    z.SetLocalClearance(mm(0.3))
    z.SetMinThickness(mm(0.25))
    z.SetPadConnection(pcbnew.ZONE_CONNECTION_THERMAL)
    z.SetThermalReliefGap(mm(0.5))
    z.SetThermalReliefSpokeWidth(mm(0.6))
    z.SetIslandRemovalMode(pcbnew.ISLAND_REMOVAL_MODE_ALWAYS)
    z.SetZoneName("GND_" + ("F" if layer == pcbnew.F_Cu else "B"))
    o = z.Outline()
    o.NewOutline()
    for x, y in circle_poly(0, 0, R_BOARD - 0.5, 96):
        o.Append(V(x, y))
    board.Add(z)
    return z


STITCH_PITCH = 6.5


def stitch_and_fill(board, nets, rt):
    zf = add_gnd_zone(board, nets["/GND"], pcbnew.F_Cu)
    zb = add_gnd_zone(board, nets["/GND"], pcbnew.B_Cu)
    # candidate stitching vias on a grid, where a GND via fits the router's maps
    import gridroute
    vm = rt.blocked("/GND", 0.3 + 0.2)     # extra 0.2 so the pour can reach round it
    nopad = rt._nopad()
    N, G = rt.N, gridroute.G
    vias = []
    n = int(R_BOARD // STITCH_PITCH)
    for a in range(-n, n + 1):
        for b in range(-n, n + 1):
            x, y = a * STITCH_PITCH, b * STITCH_PITCH + STITCH_PITCH / 2
            i, j = rt.ij(x, y)
            if not (0 <= i < N and 0 <= j < N):
                continue
            idx = j * N + i
            if vm[0][idx] or vm[1][idx] or nopad[idx]:
                continue
            vias.append(add_via(board, nets["/GND"], *rt.xy(i, j)))
    filler = pcbnew.ZONE_FILLER(board)
    filler.Fill(board.Zones())
    # keep only vias that both pours actually reach
    dropped = 0
    for v in vias:
        p = v.GetPosition()
        if not (zf.HitTestFilledArea(pcbnew.F_Cu, p) and zb.HitTestFilledArea(pcbnew.B_Cu, p)):
            board.Remove(v)
            dropped += 1
    filler.Fill(board.Zones())
    print("stitching vias: %d placed, %d dropped" % (len(vias) - dropped, dropped))


# ------------------------------------------------------------------ silk
def add_text(board, text, x, y, angle=0.0, size=1.0, layer=pcbnew.F_SilkS, just=0, thick=0.15):
    t = pcbnew.PCB_TEXT(board)
    t.SetText(text)
    t.SetLayer(layer)
    t.SetPosition(V(x, y))
    t.SetTextSize(pcbnew.VECTOR2I(mm(size), mm(size)))
    t.SetTextThickness(mm(thick))
    t.SetTextAngleDegrees(angle)
    if just < 0:
        t.SetHorizJustify(pcbnew.GR_TEXT_H_ALIGN_LEFT)
    elif just > 0:
        t.SetHorizJustify(pcbnew.GR_TEXT_H_ALIGN_RIGHT)
    if layer == pcbnew.B_SilkS:
        t.SetMirrored(True)
    board.Add(t)
    return t


# terminal: (title, pin labels in pin order)
TERM_LABELS = {
    "J1": ("9V IN", ["+9V", "GND"]),
    "J2": ("TONIEBOX", ["+9V", "GND"]),
    "J7": ("CONSOLE", ["BTN", "GND", "+5V", "LED-"]),
    "J8": ("FLAME", ["+5V", "DIN", "GND"]),
    "J9": ("SWITCH", ["QUIET", "GND", "LOUD"]),
}


def local_to_board(x0, y0, rot, lx, ly):
    a = math.radians(rot)
    return (x0 + lx * math.cos(a) + ly * math.sin(a), y0 - lx * math.sin(a) + ly * math.cos(a))


# reference designators of the small parts, board coords + angle
REF_AT = {
    "R5": (-18.4, -12.6, 90.0), "R6": (-24.2, -12.6, 90.0),
    "U1": (-21.0, -24.9, 0.0), "C3": (-23.9, -18.6, 90.0), "R4": (-19.3, -27.3, 90.0),
    "Q1": (-5.0, -32.9, 0.0), "R1": (0.7, -28.0, 90.0), "R3": (-3.0, -25.9, 0.0),
    "R2": (-7.2, -21.5, 90.0), "C2": (-10.8, 11.3, 90.0), "C4": (-15.2, -30.5, 0.0),
}


def silk(board, fps):
    for ref, (title, labels) in TERM_LABELS.items():
        x0, y0, rot = PLACE[ref]
        n = len(labels)
        # labels read along the terminal's axis toward the wire entry, starting just
        # behind the body (local -y is the side away from the wire entry)
        ang = rot + 90.0
        for k, lab in enumerate(labels):
            bx, by = local_to_board(x0, y0, rot, k * 3.5, -3.8)
            add_text(board, lab, bx, by, ang, 0.9, just=-1)
        fps[ref].Reference().SetVisible(False)
        if ref == "J2":
            add_text(board, "J2 " + title, -4.6, -16.5, 0.0, 0.9, just=1)
            continue
        # the title is one more column, one pitch past the end pin that has room
        lx = -3.1 if ref == "J7" else (n - 1) * 3.5 + 3.1
        bx, by = local_to_board(x0, y0, rot, lx, -3.8)
        add_text(board, ref + " " + title, bx, by, ang, 0.8, just=-1)
    for ref, (x, y, a) in REF_AT.items():
        r = fps[ref].Reference()
        r.SetPosition(V(x, y))
        r.SetTextAngleDegrees(a)
        r.SetTextSize(pcbnew.VECTOR2I(mm(0.8), mm(0.8)))
        r.SetTextThickness(mm(0.15))
    for h in ("H1", "H2", "H3", "H4"):
        fps[h].Reference().SetVisible(False)
    # title, version, frame
    add_text(board, "Tonie Rocket carrier V1 2026-12-12", -39.0, 0.0, 90.0, 1.2)
    add_text(board, "WALL ^", 31.0, -9.0, 0.0, 1.2)
    add_text(board, "FRONT v", 31.0, 9.0, 0.0, 1.2)
    add_text(board, "COMPONENT SIDE DOWN", 41.0, 0.0, 90.0, 1.0)
    add_text(board, "XIAO ESP32-S3  USB-C ->", -20.0, 1.0, 0.0, 0.9)
    add_text(board, "<- U.FL", -29.6, -5.3, 0.0, 0.9, just=-1)
    # XIAO outline (21 x 17.8, USB-C end toward +x) on F.Fab: documentation only,
    # on silk it would sit on the socket outlines
    xa, xb, ya, yb = -30.5, -9.5, -8.9, 8.9
    for a, b in (((xa, ya), (xb, ya)), ((xb, ya), (xb, yb)), ((xb, yb), (xa, yb)), ((xa, yb), (xa, ya))):
        ln = pcbnew.PCB_SHAPE(board)
        ln.SetShape(pcbnew.SHAPE_T_SEGMENT)
        ln.SetLayer(pcbnew.F_Fab)
        ln.SetStart(V(*a))
        ln.SetEnd(V(*b))
        ln.SetWidth(mm(0.1))
        board.Add(ln)
    add_text(board, "MAX98357A", 15.2, 6.0, 90.0, 0.9)
    # solder side (faces the steel plate when fitted): title mirrored
    add_text(board, "Tonie Rocket carrier V1 2026-12-12", 0.0, 44.0, 0.0, 1.2, layer=pcbnew.B_SilkS)
    add_text(board, "THIS SIDE UP (toward the plate)", 0.0, -12.0, 0.0, 1.0, layer=pcbnew.B_SilkS)


def main():
    comps, pads = read_netlist()
    board = pcbnew.NewBoard(OUT)
    rules(board)
    nets, fps = place_parts(board, comps, pads)
    outline(board)
    if not os.environ.get("NOROUTE"):
        rt, failed = run_router(fps)
        add_tracks(board, nets, rt)
        for f in failed:
            print("UNROUTED", f)
        if not os.environ.get("NOPOUR"):
            stitch_and_fill(board, nets, rt)
    silk(board, fps)
    pcbnew.SaveBoard(OUT, board)
    net_classes(os.path.splitext(OUT)[0] + ".kicad_pro")
    print("wrote", OUT)


POWER_NETS = ["/+9V_IN", "/+9V", "/+5V", "/GND"]


def net_classes(pro):
    """SaveBoard rewrites the .kicad_pro with a Default class only: add Power so
    interactive routing in KiCad starts these nets at 1.0 mm."""
    import json
    d = json.load(open(pro))
    ns = d.setdefault("net_settings", {})
    cls = [c for c in ns.get("classes", []) if c.get("name") != "Power"]
    base = dict(cls[0]) if cls else {"name": "Default", "clearance": 0.2, "track_width": 0.25}
    pw = dict(base)
    pw.update({"name": "Power", "track_width": PWR_W, "clearance": 0.2, "priority": 0})
    for c in cls:
        if c.get("name") == "Default":
            c.update({"via_diameter": VIA_D, "via_drill": VIA_DRILL})
    pw.update({"via_diameter": VIA_D, "via_drill": VIA_DRILL})
    ns["classes"] = cls + [pw]
    ns["netclass_patterns"] = [{"netclass": "Power", "pattern": n} for n in POWER_NETS]
    json.dump(d, open(pro, "w"), indent=2)
    open(pro, "a").write("\n")


if __name__ == "__main__":
    main()
