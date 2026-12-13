"""Boundary loops of the flat faces of a 3MF mesh at a given z (flame-local mm)."""
import zipfile, re, collections, math

def load(path):
    z = zipfile.ZipFile(path)
    s = z.read([n for n in z.namelist() if n.endswith('.model')][0]).decode()
    V = [tuple(map(float, v)) for v in re.findall(r'<vertex x="([-\d.e]+)" y="([-\d.e]+)" z="([-\d.e]+)"', s)]
    T = [tuple(map(int, t)) for t in re.findall(r'<triangle v1="(\d+)" v2="(\d+)" v3="(\d+)"', s)]
    return V, T

def loops_at(V, T, zval, tol=1e-3):
    """Boundary loops (lists of (x,y)) of triangles lying flat at z = zval."""
    key = lambda i: (round(V[i][0], 3), round(V[i][1], 3))
    edges = collections.Counter()
    for t in T:
        if all(abs(V[i][2] - zval) < tol for i in t):
            for a, b in ((t[0], t[1]), (t[1], t[2]), (t[2], t[0])):
                ka, kb = key(a), key(b)
                if ka != kb:
                    edges[(ka, kb)] += 1
    bnd = [(a, b) for (a, b) in edges if (b, a) not in edges]
    nxt = collections.defaultdict(list)
    for a, b in bnd:
        nxt[a].append(b)
    loops, used = [], set()
    for a, b in bnd:
        if (a, b) in used:
            continue
        loop, cur = [a], (a, b)
        while cur not in used:
            used.add(cur)
            loop.append(cur[1])
            cands = [c for c in nxt[cur[1]] if (cur[1], c) not in used]
            if not cands:
                break
            cur = (cur[1], cands[0])
        loops.append(loop)
    return loops

def area(loop):
    return 0.5 * sum(x0 * y1 - x1 * y0 for (x0, y0), (x1, y1) in zip(loop, loop[1:] + loop[:1]))

def inside(pt, loop):
    x, y = pt; c = False
    for (x0, y0), (x1, y1) in zip(loop, loop[1:] + loop[:1]):
        if (y0 > y) != (y1 > y) and x < x0 + (y - y0) * (x1 - x0) / (y1 - y0):
            c = not c
    return c

def dist_to_loop(pt, loop):
    best = 1e9
    for (x0, y0), (x1, y1) in zip(loop, loop[1:] + loop[:1]):
        dx, dy = x1 - x0, y1 - y0
        L = dx * dx + dy * dy
        u = 0 if L == 0 else max(0, min(1, ((pt[0] - x0) * dx + (pt[1] - y0) * dy) / L))
        best = min(best, math.hypot(pt[0] - x0 - u * dx, pt[1] - y0 - u * dy))
    return best
