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
CHAMFER_V = C0 + ROW                   # full width up to the top of row C, then taper
RAIL_HALF = HALF_LOW - EDGE_M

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
    p.SetShape(pcbnew.PAD_SHAPE_ROUNDRECT); p.SetRoundRectRadiusRatio(0.15)
    p.SetAttribute(pcbnew.PAD_ATTRIB_SMD)
    p.SetSize(pcbnew.VECTOR2I(mm(w), mm(h)))
    p.SetNumber("1")
    ls = pcbnew.LSET(); ls.AddLayer(pcbnew.B_Cu); p.SetLayerSet(ls)
    p.SetPosition(V(x, v)); p.SetNet(net)
    fp.Add(p)
    fp.SetLayer(pcbnew.B_Cu)
    board.Add(fp)
    return fp


# Two NPTH holes, for the mill and nothing else (Scott, 2026-12-14): pcbmill takes its mirror
# proof (verify check 2) and its frame proof (check 12) from the drill program, and a board
# with no holes gets no drill program, so regen stops. Off-centre on purpose: a symmetric pair
# could not tell mirrored from not. 0.8128 = the 0.032 in bit, so consolidation moves nothing.
# Rejected: teaching pcbmill a no-drill path (new code in its safety checks the night before
# the cut). Places: top band right of R1_D_TOP's pad (T1 ends at x -20.6), and the row C gap
# between C_D and FEED_D.
HOLE_D = 0.8128
HOLES = [(-30.0, None), (3.85, None)]       # v filled in main(): T1_V, row C centre


def npth(board, name, x, v, d):
    fp = pcbnew.FOOTPRINT(board)
    fp.SetReference(name); fp.Reference().SetVisible(False); fp.Value().SetVisible(False)
    fp.SetPosition(V(x, v))
    p = pcbnew.PAD(fp)
    p.SetShape(pcbnew.PAD_SHAPE_CIRCLE)
    p.SetAttribute(pcbnew.PAD_ATTRIB_NPTH)
    p.SetSize(pcbnew.VECTOR2I(mm(d), mm(d)))
    p.SetDrillSize(pcbnew.VECTOR2I(mm(d), mm(d)))
    p.SetNumber("")
    p.SetLayerSet(pcbnew.PAD.UnplatedHoleMask())
    p.SetPosition(V(x, v))
    fp.Add(p)
    board.Add(fp)
    return fp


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
        pad_fp(board, name, x, cv, 2.5, ROW, nets[NETOF[name]]); pos[name] = (x, cv)
    for name, x in TOPPADS:
        pad_fp(board, name, x, TOP0 + TOP_H / 2, 2.5, TOP_H, nets[NETOF[name]])
        pos[name] = (x, TOP0 + TOP_H / 2)

    npth(board, "H1", HOLES[0][0], T1_V, HOLE_D)
    npth(board, "H2", HOLES[1][0], cv, HOLE_D)

    B = pcbnew.B_Cu
    for a, b in (('L3OUT_D', 'L2_D'), ('L1_D', 'FEED_D'), ('R2_D', 'R3OUT_D')):
        seg(board, B, pos[a], pos[b], SIG_W, nets[NETOF[a]])
    # T2: R3RET down to the lane, along to above C.D, down into C.D
    r3 = pos['R3RET']; cd = pos['C_D']
    seg(board, B, r3, (r3[0], T2_V), SIG_W, nets['D_R3_C'])
    seg(board, B, (r3[0], T2_V), (cd[0], T2_V), SIG_W, nets['D_R3_C'])
    seg(board, B, (cd[0], T2_V), cd, SIG_W, nets['D_R3_C'])
    # T1: L3RET along the top to R1_D_TOP
    seg(board, B, pos['L3RET'], pos['R1_D_TOP'], SIG_W, nets['D_L3_R1'])

    pcbnew.SaveBoard(OUT, board)
    print("board %.1f x %.1f mm, %.1f thick; rows A %.1f B %.1f C %.1f T2 %.2f top %.1f..%.1f"
          % (2 * HALF_LOW, H, THICK, A0, B0, C0, T2_V, TOP0, TOP0 + TOP_H))
    for name in [n for n, _ in ROWC] + [n for n, _ in TOPPADS]:
        print("  %-9s x %6.1f  %s" % (name, pos[name][0], NETOF[name]))


if __name__ == "__main__":
    main()
