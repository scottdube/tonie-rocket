"""WS2812B strip layout on the flame backer (flame-local mm, Fusion doc `Tonie Rocket Flame`).

Reads the cavity from cad/out/flame-shell.3mf, fits each strip segment (a straight run from a start
point toward an aim point) as far as a WIDTH strip fits with CLEAR to the wall and the bosses/drop
hole, and writes:
  strip-layout.svg   1:1 template, seen from the FRONT (the side the strips go on); print at 100 %
  led_map.csv        chain index -> x, y (flame-local mm, x as Fusion has it) for the firmware
Run: python3 strip_layout.py
"""
import math, csv
from mesh_loops import load, loops_at, area, inside, dist_to_loop

WIDTH = 12.0          # strip width, mm (MEASURE the strip; 144/m strips come 10 or 12 wide)
PITCH = 1000 / 144    # 6.944 mm per LED
CLEAR = 1.0           # strip edge to shell wall / obstacle
OBST = [(62, -40, 4.0), (-62, -40, 4.0), (0, -180, 4.0), (0, -15, 4.0)]  # bosses + drop hole radii
SHELL = '../out/flame-shell.3mf'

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
HOLE = (0, -15)
CH = -6.5   # wiring channel along the top
# Waypoints of the jumper INTO each segment (from the wire hole, then from the previous end).
G = 47.5    # wire channel down the gap between the middle and outer columns
# Waypoints of the jumper INTO each segment (from the wire hole, then from the previous end).
# These are the centre lines of the wire channels cut into the backer (Flame doc v3, sketch
# WireChannels, 3.6 wide x 2.5 deep); each strip's out-wire leaves at its end and runs in a channel,
# so no wire ever lies under a strip, a shell boss, or over the cord groove on the back.
FEED_PT = (0, -13)  # feed comes up from the cord slot behind, through the open slot below the bus board
DATA_ONLY = ('L1', 'R1', 'C')   # these strips get 5V/GND from the bus; their in-jumper is data only
JUMPS = {
    'L1': [(0, -8), (6, CH), (19, CH)],                       # feed data -> L1 DIN
    'L2': [(26, -134), (32, -131)],
    'L3': [(38, CH), (G, CH), (G, -48), (57, -48)],
    'R1': [(57, -101), (G, -101), (G, CH), (-19, CH)],          # L3 DOUT -> R1 DIN, straight over the bus
    'R2': [(-26, -134), (-32, -131)],
    'R3': [(-38, CH), (-G, CH), (-G, -48), (-57, -48)],
    'C':  [(-57, -101), (-G, -101), (-G, CH), (-3, CH), (-3, -17)],   # R3 DOUT -> C DIN
    'T':  [(0, -171), (9, -171), (9, -188), (0, -188)],
}
BUS = (-10.0, 10.0, -11.42, -3.8)            # 3-strip stripboard, copper up: 5V / empty / GND
POCKET = (-10.8, 10.8, -15.0, -3.0)          # Flame v5 sketch BusPocket, 2.5 deep, open to the cord slot
BUS_LEADS = [[(9, -5.1), (19 + 1.2, -5.1), (19 + 1.2, -10.4)],     # 5V+GND to L1 top
             [(-9, -5.1), (-19 - 1.2, -5.1), (-19 - 1.2, -10.4)],  # to R1 top
             [(2, -10.5), (2, -21)]]                             # to C top

def build():
    segs = []
    for key, name, top, d in PLAN:
        seg = segment(top, (top[0], -400))
        if d == 'up':
            seg['start'], seg['end'] = seg['end'], seg['start']
            seg['u'] = (0.0, 1.0); seg['leds'] = list(reversed(seg['leds']))
        seg['key'], seg['name'] = key, name
        segs.append(seg)
    return segs

def jumper_paths(segs):
    paths, prev = [], FEED_PT
    for s in segs:
        paths.append([prev] + JUMPS.get(s['key'], []) + [s['start']])
        prev = s['end']
    return paths

def check_jumpers(segs):
    """Every jumper waypoint inside the cavity, and no jumper leg crossing a strip's LEDs."""
    bad = []
    for path in jumper_paths(segs):
        for p in path[1:-1]:
            if not inside(p, CAV):
                bad.append(('outside', p))
        for (x0, y0), (x1, y1) in zip(path, path[1:]):
            for t in [i / 40 for i in range(1, 40)]:
                q = (x0 + (x1 - x0) * t, y0 + (y1 - y0) * t)
                for s in segs:
                    for lx, ly in s['leds'][1:-1]:          # end pads may be crossed
                        if abs(q[0] - lx) < WIDTH / 2 and abs(q[1] - ly) < PITCH / 2:
                            bad.append((s['key'], tuple(round(c, 1) for c in q)))
    return bad

PAGE_W, PAGE_H = 215.9, 279.4          # US Letter, mm
OX, OY = PAGE_W / 2, 34.0               # page position of flame-local (0, 0)

def P(x, y):
    """flame-local -> page mm, seen from the FRONT (Fusion +x is the viewer's left)."""
    return OX - x, OY - y

def poly(loop, **kw):
    d = 'M' + ' L'.join('%.2f,%.2f' % P(x, y) for x, y in loop) + 'Z'
    a = ' '.join('%s="%s"' % (k.replace('_', '-'), v) for k, v in kw.items())
    return '<path d="%s" %s/>' % (d, a)

def render(segs, path):
    out = []
    w = out.append
    w('<svg xmlns="http://www.w3.org/2000/svg" width="%.1fmm" height="%.1fmm" viewBox="0 0 %.1f %.1f" '
      'font-family="Helvetica, Arial, sans-serif">' % (PAGE_W, PAGE_H, PAGE_W, PAGE_H))
    w('<rect width="100%" height="100%" fill="white"/>')
    w('<text x="8" y="9" font-size="4.2" font-weight="bold">Tonie Rocket flame: LED strip layout on the backer, 1:1</text>')
    w('<text x="8" y="14" font-size="2.8">Seen from the FRONT. The backer has a 1 mm pocket for each strip and 2.5 mm channels '
      'for the wires (the blue dashes). Wiring guide, drawn 1:1.</text>')
    w('<text x="8" y="18.2" font-size="2.8">%d LEDs on %.0f mm strip (144/m, %.0f mm wide). '
      'Numbers = chain order; arrows = data direction (match the arrows printed on the strip).</text>'
      % (sum(s['n'] for s in segs), sum(s['n'] for s in segs) * PITCH, WIDTH))
    # outlines
    outer = [l for l in loops_at(V, T, 8.0) if abs(area(l)) > 22500][0]
    w(poly(outer, fill='none', stroke='#000', stroke_width='0.35'))
    w(poly(CAV, fill='none', stroke='#666', stroke_width='0.25', stroke_dasharray='1.5 1'))
    w(poly(CORE, fill='#fff3d6', stroke='#d9a441', stroke_width='0.25'))
    # bosses + drop hole
    for ox, oy, r in OBST:
        x, y = P(ox, oy)
        if oy == -15:
            w('<circle cx="%.2f" cy="%.2f" r="4" fill="none" stroke="#c00" stroke-width="0.35"/>' % (x, y))
        else:
            w('<circle cx="%.2f" cy="%.2f" r="4" fill="#eee" stroke="#000" stroke-width="0.3"/>' % (x, y))
            w('<circle cx="%.2f" cy="%.2f" r="1.7" fill="none" stroke="#000" stroke-width="0.3"/>' % (x, y))
    # jumpers (start of chain from the wire hole, then end -> next start)
    for s_, jp in zip(segs, jumper_paths(segs)):
        if s_['key'] in DATA_ONLY:
            w('<polyline points="%s" fill="none" stroke="#2e7d32" stroke-width="0.4" stroke-dasharray="0.5 0.7" stroke-linejoin="round"/>'
              % ' '.join('%.2f,%.2f' % P(*p) for p in jp))
        else:
            w('<polyline points="%s" fill="none" stroke="#1565c0" stroke-width="0.45" stroke-dasharray="1.2 0.8" stroke-linejoin="round"/>'
              % ' '.join('%.2f,%.2f' % P(*p) for p in jp))
    for lead in BUS_LEADS:
        w('<polyline points="%s" fill="none" stroke="#7b1fa2" stroke-width="0.5" stroke-linejoin="round"/>'
          % ' '.join('%.2f,%.2f' % P(*p) for p in lead))
    # bus pocket + stripboard, and the feed cord on the BACK coming up through the slot under the board
    FEED = '#7b1fa2'
    xc, ytop = P(0, 13.0)
    _, yf = P(*FEED_PT)
    x0, y0 = P(POCKET[1], POCKET[3]); x1, y1 = P(POCKET[0], POCKET[2])
    w('<line x1="%.2f" y1="%.2f" x2="%.2f" y2="%.2f" stroke="%s" stroke-width="2.4" stroke-dasharray="2.4 1" opacity="0.8"/>' % (xc, ytop, xc, y0, FEED))
    w('<rect x="%.2f" y="%.2f" width="%.2f" height="%.2f" fill="#f3e5f5" stroke="#7b1fa2" stroke-width="0.3"/>' % (x0, y0, x1 - x0, y1 - y0))
    bx0, by0 = P(BUS[1], BUS[3]); bx1, by1 = P(BUS[0], BUS[2])
    w('<rect x="%.2f" y="%.2f" width="%.2f" height="%.2f" fill="#c8e6c9" stroke="#2e7d32" stroke-width="0.25"/>' % (bx0, by0, bx1 - bx0, by1 - by0))
    for i, (lab, col) in enumerate((('5V', '#e53935'), ('', None), ('GND', '#333'))):
        if col:
            yy = by0 + 2.54 * i
            w('<rect x="%.2f" y="%.2f" width="%.2f" height="2.0" fill="%s" opacity="0.75"/>' % (bx0 + 0.3, yy + 0.27, bx1 - bx0 - 0.6, col))
            w('<text x="%.2f" y="%.2f" font-size="1.6" fill="white" text-anchor="middle" font-weight="bold">%s</text>' % ((bx0 + bx1) / 2, yy + 1.85, lab))
    w('<line x1="%.2f" y1="%.2f" x2="%.2f" y2="%.2f" stroke="%s" stroke-width="2.4" opacity="0.5"/>' % (xc, by1 + 0.2, xc, yf, FEED))
    w('<path d="M%.2f,%.2f l-1.6,2.6 h3.2 z" fill="%s"/>' % (xc, ytop - 1.2, FEED))
    w('<line x1="%.2f" y1="%.2f" x2="%.2f" y2="%.2f" stroke="%s" stroke-width="0.25"/>' % (xc + 2, P(0, 9.0)[1], 121, 23.6, FEED))
    for i, t in enumerate(['FEED, on the BACK in the cord slot: 3 x 22 AWG (5V, GND, data)',
                           'from the bell, up the slot below the bus board. Glue back cover last.',
                           'BUS: 3-strip stripboard ~20 x 7.6 mm, copper up, in the pocket:',
                           'top strip 5V, middle strip empty, bottom strip GND. Feed 5V + GND',
                           'solder to it; feed data goes straight on to L1 (green dots).']):
        w('<text x="122" y="%.1f" font-size="2.3" fill="%s">%s</text>' % (21.6 + 2.75 * i, FEED, t))
    # strips
    k = 0
    for s in segs:
        (sx, sy), (ex, ey) = P(*s['start']), P(*s['end'])
        ang = math.degrees(math.atan2(ey - sy, ex - sx))
        L = s['n'] * PITCH
        w('<g transform="translate(%.2f,%.2f) rotate(%.2f)">' % (sx, sy, ang))
        w('<rect x="0" y="%.2f" width="%.2f" height="%.2f" fill="#fafafa" stroke="#444" stroke-width="0.3"/>' % (-WIDTH / 2, L, WIDTH))
        for i in range(s['n']):
            c = (i + 0.5) * PITCH
            w('<rect x="%.2f" y="-2.5" width="5" height="5" fill="#ffd54f" stroke="#a07800" stroke-width="0.2"/>' % (c - 2.5))
            if i < s['n'] - 1:
                w('<line x1="%.2f" y1="%.2f" x2="%.2f" y2="%.2f" stroke="#bbb" stroke-width="0.15"/>' % ((i + 1) * PITCH, -WIDTH / 2, (i + 1) * PITCH, WIDTH / 2))
        for c in (0, L):   # cut lines
            w('<line x1="%.2f" y1="%.2f" x2="%.2f" y2="%.2f" stroke="#c00" stroke-width="0.4"/>' % (c, -WIDTH / 2 - 1.5, c, WIDTH / 2 + 1.5))
        w('</g>')
        for i, (lx, ly) in enumerate(s['leds']):
            x, y = P(lx, ly)
            if i == 0 or (k + i) % 5 == 4 or i == s['n'] - 1:
                w('<text x="%.2f" y="%.2f" font-size="2.3" text-anchor="middle" dominant-baseline="central">%d</text>' % (x, y, k + i))
        # arrow beside the strip, mid-length
        mx, my = P(*s['leds'][s['n'] // 2])
        ux, uy = (ex - sx) / L, (ey - sy) / L
        nx, ny = -uy, ux
        ax, ay = mx + nx * (WIDTH / 2 + 2.2), my + ny * (WIDTH / 2 + 2.2)
        w('<path d="M%.2f,%.2f L%.2f,%.2f M%.2f,%.2f L%.2f,%.2f L%.2f,%.2f" stroke="#1565c0" stroke-width="0.4" fill="none"/>' % (
            ax - ux * 4, ay - uy * 4, ax + ux * 4, ay + uy * 4,
            ax + ux * 4 - ux * 1.6 + nx * 1.2, ay + uy * 4 - uy * 1.6 + ny * 1.2, ax + ux * 4, ay + uy * 4,
            ax + ux * 4 - ux * 1.6 - nx * 1.2, ay + uy * 4 - uy * 1.6 - ny * 1.2))
        lab = '%s  %d' % (s['key'], s['n'])
        if s['key'] in ('C', 'T'):
            bx, by = P(*s['start'])
            w('<text x="%.2f" y="%.2f" font-size="2.6" font-weight="bold" fill="#1565c0">%s</text>' % (bx + 6.5, by + 4, lab))
        else:
            bot = min((s['start'], s['end']), key=lambda p: p[1])
            bx, by = P(*bot)
            w('<text x="%.2f" y="%.2f" font-size="2.6" font-weight="bold" fill="#1565c0" text-anchor="middle">%s</text>' % (bx, by + 4.6, lab))
        k += s['n']
    # scale bar + legend
    w('<g transform="translate(8,266)"><rect width="50" height="2" fill="#000"/><text x="25" y="5.6" font-size="2.6" text-anchor="middle">50 mm: measure this</text></g>')
    for i, line in enumerate([
            'Red ticks = cut here, across the copper pads. Blue dashes = 3-wire jumpers (5V, GND, data out to data in), 26 AWG.',
            'Green dots = data-only wires. Purple solid = 5V + GND pair from the bus to the tops of L1, R1 and C (26 AWG).',
            'Wire up to 1.2 mm over insulation (PVC hookup fits). Purple dashed = feed on the back. Red circle = wire hole.',
            'Dashed grey = inside of the shell wall. Pale yellow = raised core (the diffuser is 8 mm further away there).',
            'Tongue and fin tips are narrower than the strip: lit from behind, not strip-filled.']):
        w('<text x="66" y="%.1f" font-size="2.4">%s</text>' % (259.6 + 3.4 * i, line))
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

if __name__ == '__main__':
    segs = build()
    for s in segs:
        print(f"{s['key']:3s}{s['name']:14s} {s['n']:2d} LEDs  {tuple(round(c,1) for c in s['start'])} -> {tuple(round(c,1) for c in s['end'])}")
    print('total', sum(s['n'] for s in segs))
    bad = check_jumpers(segs)
    print('jumper problems:', bad[:10] if bad else 'none')
    render(segs, 'strip-layout.svg')
    write_map(segs, 'led_map.csv')
