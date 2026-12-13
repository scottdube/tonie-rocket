"""Small two-layer grid router for gen_pcb.py (no external autorouter is installed).

Plain A* on a square grid, 8 directions, two copper layers, vias between them.
Every copper item is an obstacle for every other net, inflated by half the track
width plus the clearance; the router never moves anything it has already laid, so the
order of the connections matters (gen_pcb.py sets it).  No numpy in KiCad's python,
so the maps are bytearrays.

Coordinates are board mm (origin at the board centre, y down), the same as gen_pcb.py.
"""
import heapq
import math

G = 0.25              # grid pitch, mm
CLR = 0.25            # routing clearance (DRC rule is 0.20: 0.05 covers diagonal corner cuts)
VIA_COST = 16.0       # in grid steps
# single-sided (milled) mode: one copper layer, no vias; a connection that cannot get
# through hops over it with a 0 ohm resistor (1/4 W axial, DIN0207 body 6.3 x 2.5,
# lying on the component side).  Lengths = the stock KiCad DIN0207 horizontal pitches.
# The hop lands on grid cells, so its length is the pitch to within half a diagonal
# step (<= 0.16 mm); the footprint is centred between the lands, so each pad sits up
# to 0.08 off its land: JP_R carries that on top of the 0.8 pad radius (1.6 pad).
JP_R = 0.9
JUMP_LENGTHS = (7.62, 10.16, 15.24)
JP_BODY = 1.5         # half width of the resistor body + lead bend, for top-side clearance
JUMP_COST = 120.0     # in grid steps: a detour of up to ~30 mm beats a jumper
DIRS = [(1, 0, 1.0), (-1, 0, 1.0), (0, 1, 1.0), (0, -1, 1.0),
        (1, 1, 1.4142), (1, -1, 1.4142), (-1, 1, 1.4142), (-1, -1, 1.4142)]


class Shape:
    """A piece of copper: circle, axis-aligned rect, or a segment with a half width."""

    def __init__(self, kind, net, layers, *g):
        self.kind, self.net, self.layers, self.g = kind, net, layers, g

    def dist(self, x, y):
        k, g = self.kind, self.g
        if k == "circle":
            return math.hypot(x - g[0], y - g[1]) - g[2]
        if k == "rect":
            dx = max(g[0] - x, 0.0, x - g[2])
            dy = max(g[1] - y, 0.0, y - g[3])
            if dx == 0 and dy == 0:
                return -min(x - g[0], g[2] - x, y - g[1], g[3] - y)
            return math.hypot(dx, dy)
        x0, y0, x1, y1, h = g
        vx, vy = x1 - x0, y1 - y0
        L2 = vx * vx + vy * vy
        t = 0.0 if L2 == 0 else max(0.0, min(1.0, ((x - x0) * vx + (y - y0) * vy) / L2))
        return math.hypot(x - x0 - t * vx, y - y0 - t * vy) - h

    def bbox(self):
        k, g = self.kind, self.g
        if k == "circle":
            return g[0] - g[2], g[1] - g[2], g[0] + g[2], g[1] + g[2]
        if k == "rect":
            return g
        x0, y0, x1, y1, h = g
        return min(x0, x1) - h, min(y0, y1) - h, max(x0, x1) + h, max(y0, y1) + h


class Router:
    def __init__(self, r_board, edge_clear, keep_circles, single=False, jumpers=False):
        """keep_circles: [(x, y, r)] no copper of any net inside r.
        single: one copper layer (index 0), no vias.  jumpers: allow wire-jumper hops."""
        self.single = single
        self.jumpers = jumpers
        self.out_jumpers = []     # (net, x1, y1, x2, y2)
        self.top_rects = []       # component-side courtyards (rect Shapes) a jumper body must clear
        self.R = r_board
        self.N = int(round(2 * r_board / G)) + 1
        self.edge = r_board - edge_clear
        self.keep = keep_circles
        self.shapes = []          # Shape
        self.tree = {}            # net -> set of (layer, cell) the net's copper passes through
        self.out_tracks = []      # (net, width, layer, [(x, y), ...])
        self.out_vias = []        # (net, x, y)
        self.pads = {}            # (ref, pin) -> (net, x, y, half-size, layers)

    # -- grid helpers
    def ij(self, x, y):
        return int(round((x + self.R) / G)), int(round((y + self.R) / G))

    def xy(self, i, j):
        return round(i * G - self.R, 4), round(j * G - self.R, 4)

    def add_shape(self, s):
        self.shapes.append(s)

    def add_pad(self, key, net, x, y, kind, size, layers, shape_args):
        if self.single:
            layers = (0,)
        self.pads[key] = (net, x, y, size, layers)
        self.add_shape(Shape(kind, net, layers, *shape_args))

    # -- obstacle maps
    def _mark(self, m, s, d):
        x0, y0, x1, y1 = s.bbox()
        N = self.N
        i0, j0 = self.ij(x0 - d, y0 - d)
        i1, j1 = self.ij(x1 + d, y1 + d)
        i0, j0, i1, j1 = max(i0, 0), max(j0, 0), min(i1, N - 1), min(j1, N - 1)
        if s.kind == "seg":
            # walk the segment, mark disks: cheaper than the bbox of a long diagonal
            sx0, sy0, sx1, sy1, h = s.g
            L = math.hypot(sx1 - sx0, sy1 - sy0)
            n = max(1, int(L / (G * 0.5)))
            rr = h + d
            ri = int(rr / G) + 1
            for k in range(n + 1):
                px, py = sx0 + (sx1 - sx0) * k / n, sy0 + (sy1 - sy0) * k / n
                ci, cj = self.ij(px, py)
                for j in range(max(cj - ri, 0), min(cj + ri, N - 1) + 1):
                    yy = j * G - self.R
                    row = j * N
                    for i in range(max(ci - ri, 0), min(ci + ri, N - 1) + 1):
                        xx = i * G - self.R
                        if (xx - px) ** 2 + (yy - py) ** 2 < rr * rr:
                            m[row + i] = 1
            return
        for j in range(j0, j1 + 1):
            yy = j * G - self.R
            row = j * N
            for i in range(i0, i1 + 1):
                if s.dist(i * G - self.R, yy) < d:
                    m[row + i] = 1

    def _base(self, half):
        cache = self.__dict__.setdefault("_basecache", {})
        if half in cache:
            return cache[half]
        N = self.N
        m = bytearray(N * N)
        lim = self.edge - half
        for j in range(N):
            yy = j * G - self.R
            for i in range(N):
                xx = i * G - self.R
                bad = xx * xx + yy * yy > lim * lim
                if not bad:
                    for kx, ky, kr in self.keep:
                        if (xx - kx) ** 2 + (yy - ky) ** 2 < (kr + half) ** 2:
                            bad = True
                            break
                if bad:
                    m[j * N + i] = 1
        cache[half] = m
        return m

    def blocked(self, net, half):
        base = self._base(half)
        maps = [bytearray(base), bytearray(base)]
        for s in self.shapes:
            if s.net == net:
                continue
            for L in s.layers:
                self._mark(maps[L], s, half + CLR)
        return maps

    def _nopad(self):
        """Cells where a via may not go: inside or touching any pad."""
        if getattr(self, "_nopadcache", None) is not None:
            return self._nopadcache
        N = self.N
        m = bytearray(N * N)
        for (net2, x, y, size, layers) in self.pads.values():
            r = size + 0.35
            ci, cj = self.ij(x, y)
            ri = int(r / G) + 1
            for j in range(cj - ri, cj + ri + 1):
                for i in range(ci - ri, ci + ri + 1):
                    if 0 <= i < N and 0 <= j < N and math.hypot(i * G - self.R - x, j * G - self.R - y) < r:
                        m[j * N + i] = 1
        self._nopadcache = m
        return m

    # -- one connection
    def connect(self, net, width, src_key, layer_pref=None, tgt_keys=None):
        """Route from pad src_key to the net's existing tree (or tgt_keys pads).
        Returns True on success."""
        half = width / 2
        maps = self.blocked(net, half)
        vmaps = self.blocked(net, 0.3)       # via land 0.6
        jmaps = self.blocked(net, JP_R) if self.jumpers else None
        N = self.N
        hops = []
        if self.jumpers:
            for L in JUMP_LENGTHS:
                for di, dj in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                    n = int(round(L / G))
                    hops.append((di * n, dj * n, n))
                for di, dj in ((1, 1), (1, -1), (-1, 1), (-1, -1)):
                    n = int(round(L / (G * math.sqrt(2))))
                    hops.append((di * n, dj * n, n * math.sqrt(2)))
        hop_in = set()
        nopad = self._nopad()

        def pad_cells(key):
            net2, x, y, size, layers = self.pads[key]
            ci, cj = self.ij(x, y)
            cells = []
            rr = max(size * 0.55, G * 0.75)
            ri = int(rr / G) + 1
            for j in range(cj - ri, cj + ri + 1):
                for i in range(ci - ri, ci + ri + 1):
                    if math.hypot(i * G - self.R - x, j * G - self.R - y) <= rr:
                        for L in layers:
                            cells.append((L, j * N + i))
            return cells

        src = [c for c in pad_cells(src_key) if not maps[c[0]][c[1]]]
        if tgt_keys:
            tgt = set()
            for k in tgt_keys:
                tgt.update(pad_cells(k))
        else:
            tgt = set(self.tree.get(net, set()))
        tgt = {c for c in tgt if not maps[c[0]][c[1]]}
        if not src or not tgt:
            return False
        tpts = [(c[1] % N, c[1] // N) for c in tgt]
        # heuristic: distance to the nearest of a thinned set of target points
        tsample = tpts[:: max(1, len(tpts) // 60)]

        def h(i, j):
            return min(math.hypot(i - a, j - b) for a, b in tsample) * 0.95

        openq = []
        best = {}
        prev = {}
        for c in src:
            i, j = c[1] % N, c[1] // N
            best[c] = 0.0
            prev[c] = None
            heapq.heappush(openq, (h(i, j), 0.0, c))
        found = None
        pen = {0: 0.0, 1: 0.0}
        if layer_pref is not None:
            pen[1 - layer_pref] = 0.6
        while openq:
            f, g, c = heapq.heappop(openq)
            if g > best.get(c, 1e18):
                continue
            if c in tgt:
                found = c
                break
            L, idx = c
            i, j = idx % N, idx // N
            for di, dj, w in DIRS:
                ni, nj = i + di, j + dj
                if ni < 0 or nj < 0 or ni >= N or nj >= N:
                    continue
                nidx = nj * N + ni
                if maps[L][nidx]:
                    continue
                nc = (L, nidx)
                ng = g + w * (1.0 + pen[L])
                # discourage turns a little: keeps the polylines short
                p = prev.get(c)
                if p is not None and p[0] == L:
                    pi, pj = p[1] % N, p[1] // N
                    if (i - pi, j - pj) != (di, dj):
                        ng += 0.3
                if ng < best.get(nc, 1e18):
                    best[nc] = ng
                    prev[nc] = c
                    heapq.heappush(openq, (ng + h(ni, nj), ng, nc))
            # wire jumper: both lands must fit, neither on a pad
            if hops and not jmaps[L][idx] and not nopad[idx]:
                for di, dj, steps in hops:
                    ni, nj = i + di, j + dj
                    if ni < 0 or nj < 0 or ni >= N or nj >= N:
                        continue
                    nidx = nj * N + ni
                    if jmaps[L][nidx] or nopad[nidx]:
                        continue
                    if self._hop_hits_keep(i, j, ni, nj):
                        continue
                    nc = (L, nidx)
                    ng = g + JUMP_COST + steps
                    if ng < best.get(nc, 1e18):
                        best[nc] = ng
                        prev[nc] = c
                        hop_in.add(nc)
                        heapq.heappush(openq, (ng + h(ni, nj), ng, nc))
            # via
            if self.single:
                continue
            if not vmaps[0][idx] and not vmaps[1][idx] and not nopad[idx]:
                nc = (1 - L, idx)
                ng = g + VIA_COST
                if ng < best.get(nc, 1e18):
                    best[nc] = ng
                    prev[nc] = c
                    heapq.heappush(openq, (ng + h(i, j), ng, nc))
        if found is None:
            return False
        path = []
        c = found
        while c is not None:
            path.append(c)
            c = prev[c]
        path.reverse()
        # a cell entered by a hop only counts as one if that is how the path got there
        hopped = {k for k in range(1, len(path)) if path[k] in hop_in and prev.get(path[k]) == path[k - 1]
                  and abs(path[k][1] % N - path[k - 1][1] % N) + abs(path[k][1] // N - path[k - 1][1] // N) > 2}
        self._emit(net, width, src_key, path, tgt_keys, hopped)
        return True

    def _topmap(self):
        """Cells a jumper's centre line may not cross: keep circles (centre cutout, post
        screw heads), other parts' component-side courtyards inflated by the body half
        width, and jumpers already laid (marked by _emit).  Built once, on first use."""
        if getattr(self, "_topcache", None) is not None:
            return self._topcache
        m = bytearray(self._base(0.0))     # board edge + keep circles
        for r in self.top_rects:
            self._mark(m, r, JP_BODY)
        self._topcache = m
        return m

    def _hop_hits_keep(self, i, j, ni, nj):
        """A jumper may not cross a keep circle, overlap another part's courtyard on the
        component side, or overlap a jumper already laid."""
        m = self._topmap()
        N = self.N
        n = max(abs(ni - i), abs(nj - j))
        for t in range(n + 1):
            ci = i + (ni - i) * t // n
            cj = j + (nj - j) * t // n
            if m[cj * N + ci]:
                return True
        return False

    def _emit(self, net, width, src_key, path, tgt_keys, hopped=()):
        N = self.N
        half = width / 2
        # split into runs per layer (and at wire jumpers)
        runs = []
        cur = [path[0]]
        for k, c in enumerate(path[1:], 1):
            if k in hopped:
                runs.append(cur)
                a = self.xy(cur[-1][1] % N, cur[-1][1] // N)
                b = self.xy(c[1] % N, c[1] // N)
                self.out_jumpers.append((net, a[0], a[1], b[0], b[1]))
                self._mark(self._topmap(), Shape("seg", net, (0,), a[0], a[1], b[0], b[1], 0.0),
                           2 * JP_BODY)
                for x, y in (a, b):
                    self.add_shape(Shape("circle", net, (c[0],), x, y, JP_R))
                cur = [c]
            elif c[0] != cur[-1][0]:
                runs.append(cur)
                x, y = self.xy(c[1] % N, c[1] // N)
                self.out_vias.append((net, x, y))
                self.add_shape(Shape("circle", net, (0, 1), x, y, 0.3))
                cur = [c]
            else:
                cur.append(c)
        runs.append(cur)
        tree = self.tree.setdefault(net, set())
        sx, sy = self.pads[src_key][1], self.pads[src_key][2]
        for k, run in enumerate(runs):
            L = run[0][0]
            pts = [self.xy(c[1] % N, c[1] // N) for c in run]
            # compress collinear points
            out = [pts[0]]
            for p in pts[1:]:
                if len(out) >= 2:
                    ax, ay = out[-2]
                    bx, by = out[-1]
                    if abs((bx - ax) * (p[1] - by) - (by - ay) * (p[0] - bx)) < 1e-6:
                        out[-1] = p
                        continue
                out.append(p)
            if k == 0 and (abs(out[0][0] - sx) > 1e-6 or abs(out[0][1] - sy) > 1e-6):
                out.insert(0, (sx, sy))
            if k == len(runs) - 1:
                ex, ey = out[-1]
                # end on a pad of the tree: finish at that pad's centre
                for key, (n2, x, y, size, layers) in self.pads.items():
                    if n2 == net and L in layers and math.hypot(ex - x, ey - y) <= max(size * 0.55, G * 0.75) + 1e-6:
                        if (abs(ex - x) > 1e-6 or abs(ey - y) > 1e-6):
                            out.append((x, y))
                        break
            if len(out) >= 2:
                self.out_tracks.append((net, width, L, out))
                for a, b in zip(out, out[1:]):
                    self.add_shape(Shape("seg", net, (L,), a[0], a[1], b[0], b[1], half))
            for c in run:
                tree.add(c)
        # the source pad joins the tree
        net2, x, y, size, layers = self.pads[src_key]
        ci, cj = self.ij(x, y)
        for L in layers:
            tree.add((L, cj * N + ci))

    def seed_tree(self, net, key):
        net2, x, y, size, layers = self.pads[key]
        N = self.N
        ci, cj = self.ij(x, y)
        rr = max(size * 0.55, G * 0.75)
        ri = int(rr / G) + 1
        t = self.tree.setdefault(net, set())
        for j in range(cj - ri, cj + ri + 1):
            for i in range(ci - ri, ci + ri + 1):
                if math.hypot(i * G - self.R - x, j * G - self.R - y) <= rr:
                    for L in layers:
                        t.add((L, j * N + i))

    def add_fixed(self, net, width, pts, L=0):
        """Copper laid before routing (a ground rail): an output track, an obstacle to other
        nets, and part of the net's tree so pads can join it."""
        self.out_tracks.append((net, width, L, list(pts)))
        t = self.tree.setdefault(net, set())
        N = self.N
        for a, b in zip(pts, pts[1:]):
            self.add_shape(Shape("seg", net, (L,), a[0], a[1], b[0], b[1], width / 2))
            n = max(1, int(math.hypot(b[0] - a[0], b[1] - a[1]) / (G / 2)))
            for k in range(n + 1):
                x = a[0] + (b[0] - a[0]) * k / n
                y = a[1] + (b[1] - a[1]) * k / n
                i, j = self.ij(x, y)
                t.add((L, j * N + i))

    def join_pad(self, net, key):
        """After a successful connect the source pad is copper of the tree."""
        self.seed_tree(net, key)
