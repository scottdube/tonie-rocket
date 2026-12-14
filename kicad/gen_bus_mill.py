"""Flame bus board: single-sided, milled at SLN on the 0.8 mm stock (Scott, 2026-12-13).

Sits across the top of the flame backer, above the tops of the four long runs (L2 L1 R1 R2).
Why it exists: wiring run C showed that wires leaving a strip pad will not turn into a channel
(cad/README.md, "Found wiring the printed backer"). With this board every strip that ends at
the top takes 5V and GND straight from it, so the bottom U-turns (L1->L2, R1->R2) carry DATA
ONLY: one wire each instead of three.

Copper (B.Cu, viewed from the FRONT of the flame = looking at the copper face):
  row A  GND rail, full width, nearest the strip ends: each strip's G half-pad bridges to it
         with a bare tinned wire (~2.5 mm).
  row B  5V rail, full width: each strip's + reaches it with a short insulated wire over row A.
  row C  data pads: L3out.D | L2.D | L1.D | FEED.D | C.D | R2.D | R3out.D
         with copper L3out-L2, L1-FEED and R2-R3out (in-row, adjacent pads).
  lanes  T2: R3ret (top right) -> C.D;  T1: L3ret (top left) -> R1.D (a pad at the TOP).
         R1's D wire goes straight up over rows A-C and T2 to its top pad: that wire is the
         crossing, so the copper needs no 0R link.
Planarity: every copper connection is either in-row between neighbours or a top lane; T1 and
T2 overlap in x but T2 sits below T1 and only drops (to C.D), T1 only ends at a top pad.

Coordinates: x = Fusion flame-local x (+x = viewer's LEFT from the front), v = height above
the board's bottom edge. KiCad top view looks at the bare face from BEHIND the flame, where
Fusion +x is on the right, so KiCad x = x, KiCad y = -v (page offset CX, CY).

Strip pad positions across a 12 mm strip, measured by Scott with calipers 2026-12-13: with
the + side on the left, + 3.3 / D 6.3 / G 9.3 mm from that edge. A 'down' strip has its +
edge at +x.

Run: P=/Applications/KiCad/KiCad.app/Contents/Frameworks/Python.framework/Versions/Current/bin/python3
     $P gen_bus_mill.py      -> flame-bus/flame-bus.kicad_pcb
STEP (bare board + copper, origin = centre of the bottom edge, so STEP x = Fusion x, y = v):
     kicad-cli pcb export step --board-only --include-tracks --include-pads --include-zones \
       --user-origin 100x80mm --force -o flame-bus/flame-bus.step flame-bus/flame-bus.kicad_pcb
     In the Flame doc: copper is -z (toward the shell), move (0, -17.1, 9.19) to sit on the 1.9 pocket floor.
     KiCad makes the body 0.71 thick (0.8 minus its copper/mask allowance), copper 0.035 under it.
"""
import os
try:
    import pcbnew
except ImportError:      # geometry only (draw_in_place.py imports this without KiCad)
    pcbnew = None

HERE = os.path.dirname(os.path.abspath(__file__))
PROJ = os.path.join(HERE, "flame-bus")
OUT = os.path.join(PROJ, "flame-bus.kicad_pcb")
CX, CY = 100.0, 80.0
mm = pcbnew.FromMM if pcbnew else None

# ---- geometry (mm) -----------------------------------------------------------------------
THICK = 0.8
HALF_LOW, HALF_TOP = 50.0, 47.5        # board half-width below / at the top (cavity curve, 1+ mm)
EDGE_M = 0.6                           # copper to board edge (rule 0.5)
ROW = 2.5                              # rail / pad height
GAP = 1.2                              # between rows (0.8 until 2026-12-13: Scott wanted more room against a solder short)
SIG_W, PWR_W = 0.6, 1.0
A0 = EDGE_M                            # row A bottom
B0 = A0 + ROW + GAP
C0 = B0 + ROW + GAP
T2_V = C0 + ROW + 0.5 + SIG_W / 2      # lane centre, 0.5 clear of row C
TOP0 = T2_V + SIG_W / 2 + 0.5          # top pads bottom, 0.5 clear of T2
TOP_H = 2.2
H = TOP0 + TOP_H + EDGE_M              # board height
T1_V = TOP0 + TOP_H / 2
T1_LOW = T2_V                          # left of the jog: same height as T2 (T2 is all right of it)
T1_HIGH = T2_V + SIG_W + 0.5           # right of the jog: 0.5 clear over T2
T1_JOG = 1.2                           # 0.9 clear of T2's end at x -0.3
LANE_DROP = 46.45                      # T1/T2 drop from L3RET/R3RET at their outboard side, so no
                                       # field is left between the drop and the end clearing area
CHAMFER_V = C0 + ROW                   # full width up to the top of row C, then taper
RAIL_HALF = HALF_LOW - EDGE_M

OUTER_PADS = ('L3OUT_D', 'R3OUT_D')    # run out to the rails' ends (2026-12-14): the 1.75 between a
                                       # 2.5 pad and the edge left floating copper too narrow to mill


def rowc_span(name, x):
    """(x0, x1) of a row C pad's copper."""
    if name in OUTER_PADS:
        return (x - 1.25, RAIL_HALF) if x > 0 else (-RAIL_HALF, x + 1.25)
    return (x - 1.25, x + 1.25)


PITCH_OFF = {'+': -2.7, 'D': 0.3, 'G': 3.3}   # from strip centre, 'down' strip, toward -x


def strip_pad_x(xc, direction, sig):
    off = PITCH_OFF[sig]
    return xc - off if direction == 'down' else xc + off


STRIPS = {'L2': (38, 'up'), 'L1': (19, 'down'), 'R1': (-19, 'down'), 'R2': (-38, 'up'),
          'C': (0, 'down')}
ROWC = [('L3OUT_D', 47.0), ('L2_D', strip_pad_x(38, 'up', 'D')),
        ('L1_D', strip_pad_x(19, 'down', 'D')), ('FEED_D', 8.0),
        ('C_D', strip_pad_x(0, 'down', 'D')), ('R2_D', strip_pad_x(-38, 'up', 'D')),
        ('R3OUT_D', -47.0)]
TOPPADS = [('L3RET', 45.5), ('R1_D_TOP', strip_pad_x(-19, 'down', 'D')), ('R3RET', -45.5)]
NETOF = {'L3OUT_D': 'D_L2_L3', 'L2_D': 'D_L2_L3', 'L1_D': 'D_FEED_L1', 'FEED_D': 'D_FEED_L1',
         'C_D': 'D_R3_C', 'R3RET': 'D_R3_C', 'R2_D': 'D_R2_R3', 'R3OUT_D': 'D_R2_R3',
         'L3RET': 'D_L3_R1', 'R1_D_TOP': 'D_L3_R1'}


def pad_centres():
    """{pad name: (x, v)} for row C and the top pads (board frame)."""
    pos = {name: (x, C0 + ROW / 2) for name, x in ROWC}
    pos.update({name: (x, TOP0 + TOP_H / 2) for name, x in TOPPADS})
    return pos


def traces():
    """Every copper track as (net, [(x, v), ...], width), board frame. The one source for the
    KiCad board and the drawings (kicad/flame-bus/draw_in_place.py, cad/flame/strip_layout.py)."""
    pos = pad_centres()
    out = []
    # links as full-height bars (pad height): a 0.6 track left a slot above and below it that
    # isolation could not clear and the end mill could not enter (2026-12-14)
    for a, b in (('L3OUT_D', 'L2_D'), ('L1_D', 'FEED_D'), ('R2_D', 'R3OUT_D')):
        out.append((NETOF[a], [pos[a], pos[b]], ROW))
    # T2: R3RET down to the lane, along to above C.D, down into C.D
    r3, cd = pos['R3RET'], pos['C_D']
    out.append(('D_R3_C', [r3, (-LANE_DROP, r3[1]), (-LANE_DROP, T2_V), (cd[0], T2_V), cd], SIG_W))
    # T1: L3RET down to the low lane (0.5 over row C), along to the jog, up over T2's end, along
    # 0.5 above T2 into R1_D_TOP. Until 2026-12-14 it ran straight along the top pads' centre
    # line, which left a 0.66 strip of floating copper along the top edge and a 2.1 band over
    # T2, both too narrow for the end mill.
    l3, r1 = pos['L3RET'], pos['R1_D_TOP']
    out.append(('D_L3_R1', [l3, (LANE_DROP, l3[1]), (LANE_DROP, T1_LOW), (T1_JOG, T1_LOW), (T1_JOG, T1_HIGH),
                            (r1[0], T1_HIGH)], SIG_W))
    return out


def V(x, v):
    return pcbnew.VECTOR2I(mm(CX + x), mm(CY - v))


def seg(board, layer, a, b, w, net=None):
    t = pcbnew.PCB_TRACK(board) if net else pcbnew.PCB_SHAPE(board)
    t.SetStart(V(*a)); t.SetEnd(V(*b)); t.SetWidth(mm(w)); t.SetLayer(layer)
    if net:
        t.SetNet(net)
    board.Add(t)


def pad_fp(board, name, x, v, w, h, net):
    fp = pcbnew.FOOTPRINT(board)
    fp.SetReference(name); fp.Reference().SetVisible(False); fp.Value().SetVisible(False)
    fp.SetPosition(V(x, v))
    p = pcbnew.PAD(fp)
    p.SetShape(pcbnew.PAD_SHAPE_RECT)   # square corners (roundrect until 2026-12-14): a rounded
                                        # pad corner pulled the isolation band off the clearing
                                        # areas' corners and left specks there
    p.SetAttribute(pcbnew.PAD_ATTRIB_SMD)
    p.SetSize(pcbnew.VECTOR2I(mm(w), mm(h)))
    p.SetNumber("1")
    ls = pcbnew.LSET(); ls.AddLayer(pcbnew.B_Cu); p.SetLayerSet(ls)
    p.SetPosition(V(x, v)); p.SetNet(net)
    fp.Add(p)
    fp.SetLayer(pcbnew.B_Cu)
    board.Add(fp)
    return fp


# Two holes, for the mill's software checks and nothing else (Scott, 2026-12-14: "they're a
# software ck", never drilled). pcbmill takes its mirror proof (verify check 2) and frame proof
# (check 12) from the drill program, and a board with no holes gets no drill program, so regen
# stopped. Off-centre on purpose: a symmetric pair could not tell mirrored from not. 0.8128 = the
# 0.032 in bit, so consolidation moves nothing. They sit IN the rails as THT pads on the rail's
# net (first version: bare NPTH in empty fields, 2026-12-14): pcbmill refuses to clear a rule
# area with a footprint inside, and the empty fields are now cleared (CLEAR below).
# Rejected: teaching pcbmill a no-drill path the night before the cut (pcbmill issues/007).
HOLE_D = 0.8128
HOLES = [("H1", -30.0, 'GND'), ("H2", 3.85, '+5V')]


def rail_hole(board, name, x, v, d, net):
    fp = pcbnew.FOOTPRINT(board)
    fp.SetReference(name); fp.Reference().SetVisible(False); fp.Value().SetVisible(False)
    fp.SetPosition(V(x, v))
    p = pcbnew.PAD(fp)
    p.SetShape(pcbnew.PAD_SHAPE_CIRCLE)
    p.SetAttribute(pcbnew.PAD_ATTRIB_PTH)
    p.SetSize(pcbnew.VECTOR2I(mm(2.0), mm(2.0)))
    p.SetDrillSize(pcbnew.VECTOR2I(mm(d), mm(d)))
    p.SetNumber("1")
    p.SetLayerSet(pcbnew.PAD.PTHMask())
    p.SetPosition(V(x, v)); p.SetNet(net)
    fp.Add(p)
    board.Add(fp)
    return fp


# Copper-free fields the isolation pass would leave as floating copper (2026-12-14: 8 islands,
# 346 mm2; verify saw 4, pcbmill issues/008). Each is a B.Cu rule area with only the pour
# forbidden, which is what `pcbmill clear` rasters with the 1/8 in end mill (T610). Rectangles
# (clear needs convex), 0.3 from copper, at least 3.5 tall (cutter 3.175), and the top ones run
# 1.6 past the board edge into the waste so the cutter fits above the lanes. (x0, x1, v0, v1)
# in the board frame. Narrow slots the cutter cannot enter were designed out instead: the row C
# links are full-height bars, and T1 runs low on the left and just over T2 on the right.
CLEAR_TOP = 16.5
M = 0.25        # rule area to copper. 0.3 left specks in the corners: the cutter's r1.59 corner
                # only meets the two isolation bands if each reaches >= 0.465 past the area edge,
                # and the band reaches iso 0.737 - M (2026-12-14, check_bus_islands.py)
_V_ROWB_TOP = B0 + ROW
_V_LANE_BOT = T2_V - SIG_W / 2
_V_LANE_TOP = T2_V + SIG_W / 2
CLEAR = [
    ("row C gap L2-L1",   19.95 + M,  37.05 - M, _V_ROWB_TOP + M, _V_LANE_BOT - M),
    ("row C gap FEED-C",   0.95 + M,   6.75 - M, _V_ROWB_TOP + M, _V_LANE_BOT - M),
    ("row C gap C-R2",   -36.45 + M,  -1.55 - M, _V_ROWB_TOP + M, _V_LANE_BOT - M),
    ("top band left",    T1_JOG + SIG_W / 2 + M, 44.25 - M, _V_LANE_TOP + M, CLEAR_TOP),
    ("top band middle",  -18.05 + M,   4.0,  T1_HIGH + SIG_W / 2 + M, CLEAR_TOP),  # overlaps left
    ("top band right",   -44.25 + M, -20.55 - M, _V_LANE_TOP + M, CLEAR_TOP),
    ("right end",        -51.5, -(LANE_DROP + SIG_W / 2 + M), C0 + ROW + M, CLEAR_TOP),
    ("left end",          LANE_DROP + SIG_W / 2 + M, 51.5, C0 + ROW + M, CLEAR_TOP),
    # past the rails' ends, into the waste: the board corners and the gaps between rails meet
    # the edge more than one isolation band from copper
    ("right side",       -53.2, -(RAIL_HALF + M), -1.5, C0 + ROW + M + 0.5),
    ("left side",         RAIL_HALF + M, 53.2, -1.5, C0 + ROW + M + 0.5),
]


def clear_area(board, x0, x1, v0, v1):
    z = pcbnew.ZONE(board)
    z.SetIsRuleArea(True)
    z.SetLayer(pcbnew.B_Cu)
    z.SetDoNotAllowZoneFills(True)
    z.SetDoNotAllowTracks(False); z.SetDoNotAllowVias(False)
    z.SetDoNotAllowPads(False); z.SetDoNotAllowFootprints(False)
    ol = z.Outline(); ol.NewOutline()
    for x, v in ((x0, v0), (x1, v0), (x1, v1), (x0, v1)):
        ol.Append(mm(CX + x), mm(CY - v))
    board.Add(z)


def text(board, s, x, v, size=1.0):
    t = pcbnew.PCB_TEXT(board)
    t.SetText(s); t.SetLayer(pcbnew.B_SilkS); t.SetMirrored(True)
    t.SetTextSize(pcbnew.VECTOR2I(mm(size), mm(size))); t.SetTextThickness(mm(0.15))
    t.SetPosition(V(x, v))
    board.Add(t)


def main():
    os.makedirs(PROJ, exist_ok=True)
    board = pcbnew.NewBoard(OUT)
    ds = board.GetDesignSettings()
    ds.SetCopperLayerCount(2)
    ds.SetBoardThickness(mm(THICK))
    ds.m_MinClearance = mm(0.4); ds.m_TrackMinWidth = mm(0.4)
    ds.m_CopperEdgeClearance = mm(0.5)
    ds.m_MinSilkTextHeight = mm(0.8); ds.m_MinSilkTextThickness = mm(0.15)

    nets = {}
    for n in ['GND', '+5V'] + sorted(set(NETOF.values())):
        ni = pcbnew.NETINFO_ITEM(board, n); board.Add(ni); nets[n] = ni

    # outline
    pts = [(HALF_LOW, 0), (HALF_LOW, CHAMFER_V), (HALF_TOP, H), (-HALF_TOP, H),
           (-HALF_LOW, CHAMFER_V), (-HALF_LOW, 0)]
    for a, b in zip(pts, pts[1:] + pts[:1]):
        seg(board, pcbnew.Edge_Cuts, a, b, 0.1)

    # rails as pads (solder anywhere along them)
    pad_fp(board, "GND", 0, A0 + ROW / 2, 2 * RAIL_HALF, ROW, nets['GND'])
    pad_fp(board, "5V", 0, B0 + ROW / 2, 2 * RAIL_HALF, ROW, nets['+5V'])
    cv = C0 + ROW / 2
    pos = {}
    for name, x in ROWC:
        x0, x1 = rowc_span(name, x)
        pad_fp(board, name, (x0 + x1) / 2, cv, x1 - x0, ROW, nets[NETOF[name]]); pos[name] = (x, cv)
    for name, x in TOPPADS:
        pad_fp(board, name, x, TOP0 + TOP_H / 2, 2.5, TOP_H, nets[NETOF[name]])
        pos[name] = (x, TOP0 + TOP_H / 2)

    rails_v = {'GND': A0 + ROW / 2, '+5V': B0 + ROW / 2}
    for name, x, net in HOLES:
        rail_hole(board, name, x, rails_v[net], HOLE_D, nets[net])
    for _, x0, x1, v0, v1 in CLEAR:
        clear_area(board, x0, x1, v0, v1)

    for net, pts_, width in traces():
        for p0, p1 in zip(pts_, pts_[1:]):
            seg(board, pcbnew.B_Cu, p0, p1, width, nets[net])

    pcbnew.SaveBoard(OUT, board)
    print("board %.1f x %.1f mm, %.1f thick; rows A %.1f B %.1f C %.1f T2 %.2f top %.1f..%.1f"
          % (2 * HALF_LOW, H, THICK, A0, B0, C0, T2_V, TOP0, TOP0 + TOP_H))
    for name in [n for n, _ in ROWC] + [n for n, _ in TOPPADS]:
        print("  %-9s x %6.1f  %s" % (name, pos[name][0], NETOF[name]))


if __name__ == "__main__":
    main()
