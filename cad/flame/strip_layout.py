"""WS2812B strip layout on the flame backer (flame-local mm, Fusion doc `Tonie Rocket Flame`).

Reads the cavity from cad/flame/flame-shell-prestretch.3mf (the one-piece shell exported BEFORE the +8 mm stretch; kept here as this script's input, not a print file), fits each strip
segment there (the strips are cut to those lengths), then applies the stretch: everything below
y -72 and every strip moves down DY. Writes:
  strip-layout.svg        page 1: 1:1 wiring guide, seen from the FRONT; print at 100 %
  strip-layout-board.svg  page 2: the bus board end at 2:1 with every wire named
  strip-layout.pdf        both pages (needs the cairosvg CLI and macOS's PDF join tool)
  led_map.csv             chain index -> x, y (flame-local mm, x as Fusion has it) for the firmware
Run: python3 strip_layout.py
"""
import math, csv
from mesh_loops import load, loops_at, area, inside, dist_to_loop

WIDTH = 12.0          # strip width, mm (MEASURE the strip; 144/m strips come 10 or 12 wide)
PITCH = 1000 / 144    # 6.944 mm per LED
CLEAR = 1.0           # strip edge to shell wall / obstacle
OBST = [(62, -40, 4.0), (-62, -40, 4.0), (0, -180, 4.0), (0, -15, 4.0)]  # bosses + drop hole radii
SHELL = 'flame-shell-prestretch.3mf'

V, T = load(SHELL)
CAV = [l for l in loops_at(V, T, 8.0) if 20000 < abs(area(l)) < 22000][0]   # inner wall at the backer face
CORE = loops_at(V, T, -16.0)[0]                                             # raised core cavity

def fits(px, py, ux, uy):
    hw = WIDTH / 2 + CLEAR
    nx, ny = -uy, ux
    k = 0
    while k <= 2 * hw + 1e-9:
        o = -hw + k
        q = (px + nx * o, py + ny * o)
        if not inside(q, CAV) or dist_to_loop(q, CAV) < 0.05:
            return False
        k += 0.5
    for ox, oy, r in OBST:   # distance from obstacle centre to the strip's cross-section line
        dx, dy = ox - px, oy - py
        along = dx * ux + dy * uy
        across = dx * nx + dy * ny
        if abs(along) < r + CLEAR and abs(across) < hw + r:
            return False
    return True

def segment(start, aim, maxn=99):
    """Start at `start` (first LED's leading edge), run toward `aim`; return n LEDs that fit."""
    (sx, sy), (ax, ay) = start, aim
    L = math.hypot(ax - sx, ay - sy); ux, uy = (ax - sx) / L, (ay - sy) / L
    t = 0.0
    while fits(sx + ux * t, sy + uy * t, ux, uy) and t < 400:
        t += 0.5
    n = min(maxn, int((t - 0.5) // PITCH))
    leds = [(sx + ux * PITCH * (i + 0.5), sy + uy * PITCH * (i + 0.5)) for i in range(n)]
    end = (sx + ux * PITCH * n, sy + uy * PITCH * n)
    return dict(start=start, end=end, u=(ux, uy), n=n, leds=leds)

# Segments in chain order, (name, top point = upper edge of the top LED, data direction).
# The two middle tongues below y -135 and the side fins are under 12 mm wide (measured from the
# cavity 2026-12-12), so a 12 mm strip stops at their roots; their tips glow from the LEDs behind.
# Fusion +x is the viewer's LEFT (the front looks along +z): "left" below = +x.
# The four inner columns start one LED low (y -10.4, not -3.5) to leave a wiring channel across
# the top, so no jumper ever lies across a strip; the centre tip goes LAST so nothing comes back
# past it (the tongue is only ~2 mm wider than the strip there).
TOP = -3.5 - PITCH
PLAN = [
    ('L1', 'left inner',   (19, TOP),  'down'),
    ('L2', 'left middle',  (38, TOP),  'up'),
    ('L3', 'left outer',   (57, -46),  'down'),
    ('R1', 'right inner',  (-19, TOP), 'down'),
    ('R2', 'right middle', (-38, TOP), 'up'),
    ('R3', 'right outer',  (-57, -46), 'down'),
    ('C',  'centre',       (0, -21),   'down'),
    ('T',  'centre tip',   (0, -186),  'down'),
]
import os, sys, subprocess
from html import escape as esc
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'kicad'))
import gen_bus_mill as B   # noqa: E402  (board geometry; runs without pcbnew)

# ---- the +8 mm stretch (Flame v8) and what moved with it ------------------------------------
DY, CUT_Y = 8.0, -72.0
def stretch(loop):
    return [(x, y - DY if y < CUT_Y else y) for x, y in loop]

HOLE = (0, -15 - DY)                       # Ø8 cord hole, feed comes up from the groove behind
BOSSES = [(62, -40), (-62, -40), (0, -180 - DY)]   # shell screw bosses (shoulders stay above the cut)
G = 47.5                                   # wire channel down the gap between the middle and outer columns

# ---- bus board (kicad/gen_bus_mill.py), copper OUT, in the backer pocket ---------------------
STRIP_TOP = TOP - DY                       # top edge of L1, L2, R1, R2 (-18.44)
BOARD_V0 = STRIP_TOP + 1.34                # board bottom edge (-17.10); 1.34 gap for the G bridges
def bv(x, v):
    """board coordinates (x, height above the bottom edge) -> flame-local."""
    return (x, BOARD_V0 + v)
ROWA, ROWB = B.A0 + B.ROW / 2, B.B0 + B.ROW / 2          # GND rail, 5V rail centre lines
ROWC = B.C0 + B.ROW / 2
TOPV = B.TOP0 + B.TOP_H / 2
PAD = {n: bv(x, ROWC) for n, x in B.ROWC}
PAD.update({n: bv(x, TOPV) for n, x in B.TOPPADS})
LABEL = {'L3OUT_D': '>L3', 'L2_D': 'L2', 'L1_D': 'L1', 'FEED_D': 'F', 'C_D': 'C',
         'R2_D': 'R2', 'R3OUT_D': '>R3', 'L3RET': 'L3<', 'R1_D_TOP': 'R1', 'R3RET': 'R3<'}

def pad_x(xc, direction, sig):
    return B.strip_pad_x(xc, direction, sig)

# LEDs cut off the bottom of a run after fitting (Scott 2026-12-15: L1 and L2 one LED shorter; R1 and R2 too, 12-16).
# The tops stay on the bus board, so the bottom U-turn wire L1->L2 gets one pitch longer each side.
TRIM = {'L1': 1, 'L2': 1, 'R1': 1, 'R2': 1}   # R1, R2: bench counts 17, 16 (2026-12-16 full-flame test)

def build():
    segs = []
    for key, name, top, d in PLAN:
        seg = segment(top, (top[0], -400))          # fitted in the un-stretched cavity (as cut)
        if TRIM.get(key):
            seg = segment(top, (top[0], -400), maxn=seg['n'] - TRIM[key])
        if d == 'up':
            seg['start'], seg['end'] = seg['end'], seg['start']
            seg['u'] = (0.0, 1.0); seg['leds'] = list(reversed(seg['leds']))
        sh = lambda p: (p[0], p[1] - DY)
        seg['start'], seg['end'] = sh(seg['start']), sh(seg['end'])
        seg['leds'] = [sh(p) for p in seg['leds']]
        seg['key'], seg['name'], seg['dir'] = key, name, d
        segs.append(seg)
    return segs

def wires(segs):
    """Every wire: (path in flame-local mm, kind 'G'/'+'/'D', number, from, to)."""
    S = {s['key']: s for s in segs}
    top = lambda k: max(S[k]['start'][1], S[k]['end'][1])
    bot = lambda k: min(S[k]['start'][1], S[k]['end'][1])
    pe = lambda k, y: y - 1.0 if y == top(k) else y + 1.0     # pad row, 1 mm in from the cut
    W = []
    def add(path, kind, frm, to):
        W.append(dict(path=path, kind=kind, n=len(W) + 1, frm=frm, to=to))
    a, b_, c = ROWA, ROWB, ROWC
    hx, hy = HOLE
    # feed from the bell, up out of the cord hole
    add([(hx - 1.5, hy), bv(-8, a)], 'G', 'feed GND (from the hole)', 'GND rail')
    add([(hx - 0.5, hy + 1.5), bv(-12, b_)], '+', 'feed 5V', '5V rail')
    add([(hx + 1.5, hy + 1), PAD['FEED_D']], 'D', 'feed DATA', 'pad F')
    # top ends of the four inner runs: power + data straight up onto the board
    for k, xc in (('L1', 19), ('L2', 38), ('R1', -19), ('R2', -38)):
        d = S[k]['dir']; y = pe(k, top(k))
        end = 'DIN' if d == 'down' else 'DOUT'
        tgt = {'L1': 'L1_D', 'L2': 'L2_D', 'R1': 'R1_D_TOP', 'R2': 'R2_D'}[k]
        add([(pad_x(xc, d, 'G'), y), bv(pad_x(xc, d, 'G'), a)], 'G', k + ' top GND', 'GND rail (bare bridge)')
        add([(pad_x(xc, d, '+'), y), bv(pad_x(xc, d, '+'), b_)], '+', k + ' top 5V', '5V rail')
        add([(pad_x(xc, d, 'D'), y), PAD[tgt]], 'D', '%s top %s' % (k, end), 'pad ' + LABEL[tgt])
    # bottom U-turns: data only (both runs are powered at the top)
    for k1, k2, sgn in (('L1', 'L2', 1), ('R1', 'R2', -1)):
        y1, y2 = pe(k1, bot(k1)), pe(k2, bot(k2))
        x1 = pad_x(S[k1]['start'][0], 'down', 'D'); x2 = pad_x(S[k2]['start'][0], 'up', 'D')
        add([(x1, y1), (26 * sgn, y1 + 1.5), (32 * sgn, y2 - 2.5), (x2, y2)], 'D',
            '%s bottom DOUT' % k1, '%s bottom DIN' % k2)
    # outer runs L3 / R3: 3 wires down the x ±47.5 channel, one data wire back up it
    for k, sgn, out, ret in (('L3', 1, 'L3OUT_D', 'L3RET'), ('R3', -1, 'R3OUT_D', 'R3RET')):
        xc = 57 * sgn; yt = pe(k, top(k)); yb = pe(k, bot(k)); ybay = yt - 2
        for sig, off, src in (('G', -0.9, bv(49.0 * sgn, a)), ('+', 0.0, bv(49.0 * sgn, b_)),
                              ('D', 0.9, PAD[out])):
            gx = G * sgn + off * sgn
            add([src, (gx, BOARD_V0 - 1.2), (gx, ybay + off), (pad_x(xc, 'down', sig), ybay + off),
                 (pad_x(xc, 'down', sig), yt)], sig, k + ' top ' + {'G': 'GND', '+': '5V', 'D': 'DIN'}[sig],
                {'G': 'GND rail end', '+': '5V rail end', 'D': 'pad ' + LABEL[out]}[sig])
        gx = (G - 1.4) * sgn
        add([(pad_x(xc, 'down', 'D'), yb), (pad_x(xc, 'down', 'D'), yb - 1.5), (gx, yb - 1.5),
             (gx, BOARD_V0 - 1.2), PAD[ret]], 'D', k + ' bottom DOUT (up the channel)', 'pad ' + LABEL[ret])
    # centre run C: straight up past the hole onto the board
    yt = pe('C', top('C'))
    add([(pad_x(0, 'down', 'G'), yt), bv(pad_x(0, 'down', 'G') - 1.2, a)], 'G', 'C top GND', 'GND rail')
    add([(pad_x(0, 'down', '+'), yt), bv(pad_x(0, 'down', '+') + 1.5, b_)], '+', 'C top 5V', '5V rail')
    add([(pad_x(0, 'down', 'D'), yt), PAD['C_D']], 'D', 'C top DIN', 'pad C')
    # C -> T round the boss at (0, -188), in the tip field
    yb, yt2 = pe('C', bot('C')), pe('T', top('T'))
    bx, by = BOSSES[2]
    for sig, side in (('G', -1), ('D', -1), ('+', 1)):
        x = pad_x(0, 'down', sig)
        xr = side * (7.0 if sig != 'D' else 5.5)
        add([(x, yb), (xr, yb - 2.5), (xr, yt2 + 2.5), (x, yt2)], sig,
            'C bottom ' + {'G': 'GND', '+': '5V', 'D': 'DOUT'}[sig], 'T top ' + {'G': 'GND', '+': '5V', 'D': 'DIN'}[sig])
    return W

COL = {'G': '#333333', '+': '#d32f2f', 'D': '#1565c0'}

def svg_head(w, h):
    return ['<svg xmlns="http://www.w3.org/2000/svg" width="%.1fmm" height="%.1fmm" viewBox="0 0 %.1f %.1f" '
            'font-family="Helvetica, Arial, sans-serif">' % (w, h, w, h), '<rect width="100%" height="100%" fill="white"/>']

def pts(P, path):
    return ' '.join('%.2f,%.2f' % P(*p) for p in path)

def draw_strips(w, P, segs, k_scale=1.0, numbers=True):
    k = 0
    for s in segs:
        (sx, sy), (ex, ey) = P(*s['start']), P(*s['end'])
        ang = math.degrees(math.atan2(ey - sy, ex - sx))
        L = math.hypot(ex - sx, ey - sy); sc = L / (s['n'] * PITCH)
        w('<g transform="translate(%.2f,%.2f) rotate(%.2f) scale(%.4f)">' % (sx, sy, ang, sc))
        w('<rect x="0" y="%.2f" width="%.2f" height="%.2f" fill="#fafafa" stroke="#444" stroke-width="%.2f"/>'
          % (-WIDTH / 2, s['n'] * PITCH, WIDTH, 0.3 / sc))
        for i in range(s['n']):
            c = (i + 0.5) * PITCH
            w('<rect x="%.2f" y="-2.5" width="5" height="5" fill="#ffd54f" stroke="#a07800" stroke-width="0.2"/>' % (c - 2.5))
        for c in (0, s['n'] * PITCH):
            w('<line x1="%.2f" y1="%.2f" x2="%.2f" y2="%.2f" stroke="#c00" stroke-width="%.2f"/>'
              % (c, -WIDTH / 2 - 1.5, c, WIDTH / 2 + 1.5, 0.4 / sc))
        w('</g>')
        if numbers:
            for i, (lx, ly) in enumerate(s['leds']):
                x, y = P(lx, ly)
                if i == 0 or (k + i) % 5 == 4 or i == s['n'] - 1:
                    w('<text x="%.2f" y="%.2f" font-size="%.2f" text-anchor="middle" dominant-baseline="central">%d</text>'
                      % (x, y, 2.3 * k_scale, k + i))
        k += s['n']

def draw_board(w, P, sc, labels):
    outline = [(B.HALF_LOW, 0), (B.HALF_LOW, B.CHAMFER_V), (B.HALF_TOP, B.H), (-B.HALF_TOP, B.H),
               (-B.HALF_LOW, B.CHAMFER_V), (-B.HALF_LOW, 0)]
    w('<polygon points="%s" fill="#d7ecd7" stroke="#2e7d32" stroke-width="%.2f"/>' % (pts(P, [bv(*q) for q in outline]), 0.3 * sc))
    CU = '#d08a3a'
    def rect(x0, v0, x1, v1, fill):
        (a, b), (c, d) = P(*bv(x0, v1)), P(*bv(x1, v0))
        w('<rect x="%.2f" y="%.2f" width="%.2f" height="%.2f" fill="%s"/>' % (min(a, c), min(b, d), abs(c - a), abs(d - b), fill))
    rect(B.RAIL_HALF, B.A0, -B.RAIL_HALF, B.A0 + B.ROW, CU)
    rect(B.RAIL_HALF, B.B0, -B.RAIL_HALF, B.B0 + B.ROW, CU)
    for n, x in B.ROWC:
        x0, x1 = B.rowc_span(n, x)
        rect(x1, B.C0, x0, B.C0 + B.ROW, CU)
    for n, x in B.TOPPADS:
        rect(x + 1.25, B.TOP0, x - 1.25, B.TOP0 + B.TOP_H, CU)
    for _, tpts, twd in B.traces():     # one source: kicad/gen_bus_mill.py traces()
        w('<polyline points="%s" fill="none" stroke="%s" stroke-width="%.2f" stroke-linejoin="round"/>'
          % (pts(P, [bv(*q) for q in tpts]), CU, twd * sc))
    if labels:
        fs = 1.0 * sc
        for v, t in ((ROWA, 'GND rail'), (ROWB, '5V rail')):
            for xx in (30, -28):
                x, y = P(*bv(xx, v))
                w('<text x="%.2f" y="%.2f" font-size="%.2f" fill="white" font-weight="bold" text-anchor="middle" dominant-baseline="central">%s</text>' % (x, y, fs * 1.3, t))
        for n, (x0, y0) in PAD.items():
            x, y = P(x0 - 3.3, y0)          # tag on the viewer's right of the pad
            tw = 0.62 * fs * len(LABEL[n]) + 0.8
            w('<rect x="%.2f" y="%.2f" width="%.2f" height="%.2f" rx="0.4" fill="white" stroke="#000" stroke-width="0.2"/>'
              % (x - tw / 2, y - 0.75 * fs, tw, 1.5 * fs))
            w('<text x="%.2f" y="%.2f" font-size="%.2f" fill="#000" font-weight="bold" text-anchor="middle" dominant-baseline="central">%s</text>' % (x, y, fs, esc(LABEL[n])))

def draw_outline(w, P, sw=1.0):
    outer = stretch([l for l in loops_at(V, T, 8.0) if abs(area(l)) > 22500][0])
    w('<path d="M%s Z" fill="none" stroke="#000" stroke-width="%.2f"/>' % (' L'.join('%.2f,%.2f' % P(*p) for p in outer), 0.35 * sw))
    w('<path d="M%s Z" fill="none" stroke="#777" stroke-width="%.2f" stroke-dasharray="%.1f %.1f"/>'
      % (' L'.join('%.2f,%.2f' % P(*p) for p in stretch(CAV)), 0.25 * sw, 1.5 * sw, 1 * sw))

def draw_holes(w, P, sc):
    x, y = P(*HOLE)
    w('<circle cx="%.2f" cy="%.2f" r="%.2f" fill="#fde0e0" stroke="#c00" stroke-width="%.2f"/>' % (x, y, 4 * sc, 0.35 * sc))
    for bx, by in BOSSES:
        x, y = P(bx, by)
        w('<circle cx="%.2f" cy="%.2f" r="%.2f" fill="#eee" stroke="#000" stroke-width="%.2f"/>' % (x, y, 4 * sc, 0.3 * sc))
        w('<circle cx="%.2f" cy="%.2f" r="%.2f" fill="none" stroke="#000" stroke-width="%.2f"/>' % (x, y, 1.7 * sc, 0.3 * sc))

def draw_wires(w, P, W, sc, numbers):
    for wi in W:
        dash = ' stroke-dasharray="%.2f %.2f"' % (0.8 * sc, 0.5 * sc) if wi['kind'] == 'G' and 'bare' in wi['to'] else ''
        w('<polyline points="%s" fill="none" stroke="%s" stroke-width="%.2f" stroke-linejoin="round" stroke-linecap="round"%s/>'
          % (pts(P, wi['path']), COL[wi['kind']], 0.45 * sc, dash))
        w('<circle cx="%.2f" cy="%.2f" r="%.2f" fill="%s"/>' % (*P(*wi['path'][0]), 0.5 * sc, COL[wi['kind']]))
        w('<circle cx="%.2f" cy="%.2f" r="%.2f" fill="%s"/>' % (*P(*wi['path'][-1]), 0.5 * sc, COL[wi['kind']]))

PAGE_W, PAGE_H = 215.9, 279.4          # US Letter, mm
OX, OY = PAGE_W / 2, 27.0               # page position of flame-local (0, 0)

def render(segs, W, path):
    P = lambda x, y: (OX - x, OY - y)
    out = svg_head(PAGE_W, PAGE_H); w = out.append
    n = sum(s['n'] for s in segs)
    w('<text x="8" y="8.5" font-size="4.2" font-weight="bold">Tonie Rocket flame: wiring guide, 1:1 (backer v10, bus board)</text>')
    w('<text x="8" y="13.2" font-size="2.7">Seen from the FRONT. %d LEDs, strips as cut; the flame is 8 mm longer than the first guide. '
      'Numbers = chain order.</text>' % n)
    w('<text x="8" y="17.2" font-size="2.7">Page 2 has the board end at 2:1 with every wire listed. Black = GND, red = 5V, blue = data. '
      'Dashed black = bare bridge.</text>')
    draw_outline(w, P)
    core = stretch(CORE)
    w('<path d="M%s Z" fill="#fff3d6" stroke="#d9a441" stroke-width="0.25"/>' % ' L'.join('%.2f,%.2f' % P(*p) for p in core))
    draw_holes(w, P, 1.0)
    draw_strips(w, P, segs)
    draw_board(w, P, 1.0, False)
    draw_wires(w, P, W, 1.0, False)
    for s in segs:
        lab = '%s  %d' % (s['key'], s['n'])
        if s['key'] in ('C', 'T'):
            bx, by = P(*s['start'])
            w('<text x="%.2f" y="%.2f" font-size="2.6" font-weight="bold" fill="#1565c0">%s</text>' % (bx + 7.5, by + 6, lab))
        else:
            botp = min((s['start'], s['end']), key=lambda p: p[1])
            bx, by = P(*botp)
            w('<text x="%.2f" y="%.2f" font-size="2.6" font-weight="bold" fill="#1565c0" text-anchor="middle">%s</text>' % (bx, by + 4.6, lab))
        # data-direction arrow beside the strip
        mx, my = P(*s['leds'][s['n'] // 2]); (sx, sy), (ex, ey) = P(*s['start']), P(*s['end'])
        L = math.hypot(ex - sx, ey - sy); ux, uy = (ex - sx) / L, (ey - sy) / L; nx, ny = -uy, ux
        ax, ay = mx + nx * (WIDTH / 2 + 2.2), my + ny * (WIDTH / 2 + 2.2)
        w('<path d="M%.2f,%.2f L%.2f,%.2f M%.2f,%.2f L%.2f,%.2f L%.2f,%.2f" stroke="#1565c0" stroke-width="0.4" fill="none"/>' % (
            ax - ux * 4, ay - uy * 4, ax + ux * 4, ay + uy * 4,
            ax + ux * 2.4 + nx * 1.2, ay + uy * 2.4 + ny * 1.2, ax + ux * 4, ay + uy * 4,
            ax + ux * 2.4 - nx * 1.2, ay + uy * 2.4 - ny * 1.2))
    w('<g transform="translate(8,262)"><rect width="50" height="2" fill="#000"/>'
      '<text x="25" y="5.6" font-size="2.6" text-anchor="middle">50 mm: measure this</text></g>')
    for i, t in enumerate(['Red ticks = strip cut lines. Grey dashes = shell wall.',
                           'Pale yellow = raised core. Red circle = cord hole.',
                           'L1>L2 and R1>R2 at the bottom: one data wire.']):
        w('<text x="8" y="%.1f" font-size="2.3">%s</text>' % (247.5 + 3.3 * i, t))
    for i, t in enumerate(['Wires to L3 / R3 run in the x 47.5 channels,',
                           '3 down and 1 back up. C to T: 3 wires round',
                           'the boss, in the tip field. 26 AWG jumpers.']):
        w('<text x="140" y="%.1f" font-size="2.3">%s</text>' % (247.5 + 3.3 * i, t))
    w('</svg>')
    open(path, 'w').write('\n'.join(out))

LW, LH = 279.4, 215.9                  # landscape letter
def render_board(segs, W, path):
    sc = 2.0
    X1, Y0 = 68.0, 2.0
    P = lambda x, y: (6 + (X1 - x) * sc, 20 + (Y0 - y) * sc)
    out = svg_head(LW, LH); w = out.append
    w('<text x="6" y="8.5" font-size="4.2" font-weight="bold">Flame wiring, page 2: the bus board end at 2:1, front view</text>')
    w('<text x="6" y="13.5" font-size="2.8">Board %.0f x %.1f x %.1f, rails %.1f wide with %.1f bare between, copper OUT, '
      'in its 1.9 mm pocket over hot glue in the 4 wells. '
      'Traces: F-L1, L2-&gt;L3, R2-&gt;R3, L3&lt;-R1, R3&lt;-C.</text>'
      % (2 * B.HALF_LOW, B.H, B.THICK, B.ROW, B.GAP))
    w('<text x="6" y="17.6" font-size="2.8">Pads: F = feed data in. &gt;L3 / &gt;R3 = data out to L3 / R3. '
      'L3&lt; / R3&lt; = data back up from their bottoms. L1, L2, R1, R2, C = those runs\' top data pads.</text>')
    w('<clipPath id="win"><rect x="6" y="20" width="%.1f" height="%.1f"/></clipPath>' % (2 * X1 * sc, 64 * sc))
    w('<g clip-path="url(#win)">')
    draw_outline(w, P, sc)
    draw_holes(w, P, sc)
    draw_strips(w, P, segs, k_scale=1.4)
    draw_board(w, P, sc, True)
    draw_wires(w, P, W, sc, True)
    near = [wi for wi in W if max(p[1] for p in wi['path']) > -62]
    for wi in near:     # number tag at the strip end of each wire
        x0, y0 = wi['path'][0]
        if y0 < -62:
            continue
        x, y = P(x0, y0)
        w('<circle cx="%.2f" cy="%.2f" r="2.1" fill="white" stroke="%s" stroke-width="0.35"/>' % (x, y + 4.2, COL[wi['kind']]))
        w('<text x="%.2f" y="%.2f" font-size="2.3" text-anchor="middle" dominant-baseline="central" fill="%s">%d</text>'
          % (x, y + 4.2, COL[wi['kind']], wi['n']))
    w('</g>')
    w('<rect x="6" y="20" width="%.1f" height="%.1f" fill="none" stroke="#999" stroke-width="0.3"/>' % (2 * X1 * sc, 64 * sc))
    # wire table
    y0 = 20 + 64 * sc + 7
    w('<text x="6" y="%.1f" font-size="3" font-weight="bold">Every wire (number = tag at its strip end; G/+/D = the strip pad)</text>' % (y0 - 1))
    rows = W
    per = (len(rows) + 2) // 3
    for i, wi in enumerate(rows):
        col, r = divmod(i, per)
        x, y = 6 + col * 91, y0 + 4.5 + r * 3.55
        w('<circle cx="%.2f" cy="%.2f" r="1.4" fill="%s"/>' % (x + 1.4, y - 0.9, COL[wi['kind']]))
        w('<text x="%.2f" y="%.2f" font-size="2.45"><tspan font-weight="bold">%d</tspan>  %s  &#8594;  %s</text>'
          % (x + 4, y, wi['n'], esc(wi['frm']), esc(wi['to'])))
    w('</svg>')
    open(path, 'w').write('\n'.join(out))

def write_map(segs, path):
    with open(path, 'w', newline='') as f:
        c = csv.writer(f)
        c.writerow(['index', 'segment', 'x_mm', 'y_mm', 'y_world_mm'])
        k = 0
        for s in segs:
            for lx, ly in s['leds']:
                c.writerow([k, s['key'], round(lx, 2), round(ly, 2), round(ly - 30, 2)])
                k += 1

def make_pdf():
    """Both SVGs into one PDF at true size through headless Chrome (cairo is not installed)."""
    html = ('<html><head><style>@page p1 {size: 215.9mm 279.4mm; margin: 0} '
            '@page p2 {size: 279.4mm 215.9mm; margin: 0} body {margin: 0} '
            '.a {page: p1; break-after: page} .b {page: p2} .a svg, .b svg {display: block}</style></head><body>'
            '<div class="a">%s</div><div class="b">%s</div></body></html>'
            % (open('strip-layout.svg').read(), open('strip-layout-board.svg').read()))
    open('_guide.html', 'w').write(html)
    chrome = '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome'
    subprocess.run([chrome, '--headless', '--disable-gpu', '--no-pdf-header-footer',
                    '--print-to-pdf=' + os.path.abspath('strip-layout.pdf'),
                    'file://' + os.path.abspath('_guide.html')], check=True, capture_output=True)
    os.remove('_guide.html')

if __name__ == '__main__':
    segs = build()
    for s in segs:
        print(f"{s['key']:3s}{s['name']:14s} {s['n']:2d} LEDs  {tuple(round(c,1) for c in s['start'])} -> {tuple(round(c,1) for c in s['end'])}")
    print('total', sum(s['n'] for s in segs))
    W = wires(segs)
    print(len(W), 'wires')
    render(segs, W, 'strip-layout.svg')
    render_board(segs, W, 'strip-layout-board.svg')
    write_map(segs, 'led_map.csv')
    make_pdf()
