# Small modelling kit for the cars, used by the recipes beside it (one1.py): smooth shells from a coarse cage, exact cuts along
# curves, pockets, swept bars and baked shade. Car axes: x forward, y up, z to the right; only the right half (z >= 0) is made.
import numpy as np

def unit(v):
    v = np.asarray(v, float); return v / np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1e-12)

def curve(pts):                                                   # smooth curve through (x, y) pairs without overshoot
    p = np.array(sorted(pts), float); x, y = p[:, 0], p[:, 1]; h = np.diff(x); d = np.diff(y) / h; m = np.zeros(len(x)); m[0], m[-1] = d[0], d[-1]
    for i in range(1, len(x) - 1):
        if d[i - 1] * d[i] > 0: a, b = 2 * h[i] + h[i - 1], h[i] + 2 * h[i - 1]; m[i] = (a + b) / (a / d[i - 1] + b / d[i])
    def f(q):
        q = np.clip(np.asarray(q, float), x[0], x[-1]); i = np.clip(np.searchsorted(x, q) - 1, 0, len(h) - 1); t = (q - x[i]) / h[i]
        return (1 + 2 * t) * (1 - t) ** 2 * y[i] + t * (1 - t) ** 2 * h[i] * m[i] + t * t * (3 - 2 * t) * y[i + 1] + t * t * (t - 1) * h[i] * m[i + 1]
    return f

def smooth_loop(pts, n=8, closed=True):                            # Catmull-Rom through points; a point given twice stays a sharp corner
    p = np.array(pts, float); k = len(p); out = []
    for i in range(k if closed else k - 1):
        a, b = p[i], p[(i + 1) % k]
        if np.allclose(a, b): continue
        z = p[(i - 1) % k] if closed or i else a; c = p[(i + 2) % k] if closed or i + 2 < k else b
        for t in np.linspace(0, 1, n, endpoint=False): out.append(0.5 * (2 * a + (b - z) * t + (2 * z - 5 * a + 4 * b - c) * t * t + (3 * a - z - 3 * b + c) * t ** 3))
    if not closed: out.append(p[-1])
    return np.array(out)

def sdf(poly, u, v):                                               # signed distance to a closed outline, negative inside
    p = np.asarray(poly, float); q = np.stack([u, v], -1).astype(float); best = np.full(len(q), 1e9); ins = np.zeros(len(q), bool)
    for a, b in zip(p, np.roll(p, -1, 0)):
        e = b - a; w = q - a; t = np.clip((w @ e) / max(e @ e, 1e-12), 0, 1); best = np.minimum(best, np.linalg.norm(w - t[:, None] * e, axis=1))
        if a[1] != b[1]: ins ^= ((a[1] > q[:, 1]) != (b[1] > q[:, 1])) & (q[:, 0] < (b[0] - a[0]) * (q[:, 1] - a[1]) / (b[1] - a[1]) + a[0])
    return np.where(ins, -best, best)

# ── subdivision (Catmull-Clark); any number of extra channels rides along ──
def subdivide(V, F):
    V = np.asarray(V, float); n = len(V); fp = np.array([V[f].mean(0) for f in F]); edge = {}
    for k, f in enumerate(F):
        for a, b in zip(f, f[1:] + f[:1]): edge.setdefault((min(a, b), max(a, b)), []).append(k)
    E = list(edge); ei = {e: n + len(F) + i for i, e in enumerate(E)}
    ep = np.array([(V[a] + V[b] + fp[edge[a, b]].sum(0)) / 4 if len(edge[a, b]) == 2 else (V[a] + V[b]) / 2 for a, b in E])
    Fs, Es, val, rim = np.zeros_like(V), np.zeros_like(V), np.zeros(n), {}
    for k, f in enumerate(F):
        for a in f: Fs[a] += fp[k]; val[a] += 1
    for (a, b) in E:
        m = (V[a] + V[b]) / 2; Es[a] += m; Es[b] += m
        if len(edge[a, b]) == 1: rim.setdefault(a, []).append(b); rim.setdefault(b, []).append(a)
    val = np.maximum(val, 1)[:, None]; out = (Fs / val + 2 * Es / val + (val - 3) * V) / val
    for a, nb in rim.items(): out[a] = 0.75 * V[a] + 0.125 * (V[nb[0]] + V[nb[1]]) if len(nb) == 2 else V[a]
    G = []
    for k, f in enumerate(F):
        m = len(f)
        for i, a in enumerate(f): b, z = f[(i + 1) % m], f[i - 1]; G.append([a, ei[min(a, b), max(a, b)], n + k, ei[min(a, z), max(a, z)]])
    return np.vstack([out, fp, ep]), G

def fit(V, F, rounds=6):                                           # move the cage so that the smooth surface passes through the given points
    T = np.asarray(V, float); C = T.copy()
    for _ in range(rounds):
        S, G = subdivide(C, F); S, _ = subdivide(S, G); C += 0.9 * (T - S[:len(T)])
    return C

# ── triangle mesh with a normal per vertex and a slot per triangle ──
class Mesh:
    def __init__(s, P=None, N=None, T=None, slot="paint", U=None):
        s.P = np.zeros((0, 3)) if P is None else np.asarray(P, float); s.T = np.zeros((0, 3), int) if T is None else np.asarray(T, int).reshape(-1, 3)
        s.S = np.array([slot] * len(s.T), object) if isinstance(slot, str) else np.asarray(slot, object)
        s.U = np.zeros(len(s.P)) if U is None else np.asarray(U, float)   # one extra channel that rides along (how far down a skirt)
        s.N = s.normals() if N is None and len(s.P) else np.zeros((0, 3)) if N is None else unit(N)
    def normals(s):
        a, b, c = (s.P[s.T[:, i]] for i in range(3)); n = np.cross(b - a, c - a); N = np.zeros_like(s.P)
        for i in range(3): np.add.at(N, s.T[:, i], n)
        return unit(N)
    def at(s): return np.c_[s.P, s.U]                               # what a cutting function gets: x, y, z, u
    def add(s, o):
        s.T = np.vstack([s.T, o.T + len(s.P)]); s.P = np.vstack([s.P, o.P]); s.N = np.vstack([s.N, o.N]); s.U = np.concatenate([s.U, o.U]); s.S = np.concatenate([s.S, o.S]); return s
    def take(s, mask):                                              # a part of the mesh as its own mesh
        T = s.T[mask]; u, inv = np.unique(T, return_inverse=True); return Mesh(s.P[u], s.N[u], inv.reshape(-1, 3), s.S[mask], s.U[u])
    def mid(s): return s.P[s.T].mean(1)
    def split(s, marked, place):                                   # split marked edges, keeping the mesh closed. marked: dict edge -> None
        ids = {}; P, N, U = [], [], []
        for e in marked: ids[e] = len(s.P) + len(P); p, n, u = place(*e); P.append(p); N.append(n); U.append(u)
        T, S = [], []
        for t, sl in zip(s.T.tolist(), s.S):
            m = [ids.get((min(t[i], t[(i + 1) % 3]), max(t[i], t[(i + 1) % 3]))) for i in range(3)]; k = sum(x is not None for x in m)
            if k == 0: new = [t]
            elif k == 3: new = [[t[0], m[0], m[2]], [m[0], t[1], m[1]], [m[2], m[1], t[2]], m]
            elif k == 1: i = next(i for i in range(3) if m[i] is not None); a, b, c = t[i], t[(i + 1) % 3], t[(i + 2) % 3]; new = [[a, m[i], c], [m[i], b, c]]
            else: i = next(i for i in range(3) if m[i] is None); a, b, c = t[i], t[(i + 1) % 3], t[(i + 2) % 3]; bc, ca = m[(i + 1) % 3], m[(i + 2) % 3]; new = [[bc, c, ca], [a, b, bc], [a, bc, ca]]
            T += new; S += [sl] * len(new)
        if P: s.P = np.vstack([s.P, P]); s.N = np.vstack([s.N, unit(N)]); s.U = np.concatenate([s.U, U])
        s.T = np.array(T, int); s.S = np.array(S, object)
    def edges(s):
        e = np.sort(np.vstack([s.T[:, [0, 1]], s.T[:, [1, 2]], s.T[:, [2, 0]]]), 1); return np.unique(e, axis=0)
    def refine(s, f, size, reach=1.0, rounds=4):                    # shorter edges near the line f = 0, following the curve of the surface
        for _ in range(rounds):
            E = s.edges(); v = f(s.at()); L = np.linalg.norm(s.P[E[:, 0]] - s.P[E[:, 1]], axis=1)
            near = np.minimum(abs(v[E[:, 0]]), abs(v[E[:, 1]])) < reach * L; E = E[(L > size) & near]
            if not len(E): break
            def place(a, b):
                p = (s.P[a] + s.P[b]) / 2; q = [p - ((p - s.P[i]) @ s.N[i]) * s.N[i] for i in (a, b)]; return 0.25 * p + 0.75 * (q[0] + q[1]) / 2, s.N[a] + s.N[b], (s.U[a] + s.U[b]) / 2
            s.split({(a, b): 1 for a, b in E.tolist()}, place)
        return s
    def cut(s, f, inside=None, only=None, size=None):               # split the mesh exactly along f = 0; triangles inside (f < 0) get the slot `inside`
        if size: s.refine(f, size)
        v = f(s.at()); v[abs(v) < 1e-5] = 1e-5; E = s.edges(); E = E[v[E[:, 0]] * v[E[:, 1]] < 0]; at = {}
        def place(a, b): t = v[a] / (v[a] - v[b]); return s.P[a] + t * (s.P[b] - s.P[a]), s.N[a] + t * (s.N[b] - s.N[a]), s.U[a] + t * (s.U[b] - s.U[a])
        n = len(s.P); s.split({(a, b): 1 for a, b in E.tolist()}, place); w = np.concatenate([v, np.zeros(len(s.P) - n)])
        side = w[s.T]; hit = np.where(abs(side).argmax(1)[:, None] == np.arange(3), side, 0).sum(1) < 0
        if inside is not None: s.S[hit if only is None else hit & np.isin(s.S, only)] = inside
        return hit
    def rim(s, mask):                                              # directed edges round a region
        T = s.T[mask]; E = np.vstack([T[:, [0, 1]], T[:, [1, 2]], T[:, [2, 0]]]); have = set(map(tuple, E.tolist())); return [e for e in map(tuple, E.tolist()) if (e[1], e[0]) not in have]
    def pocket(s, mask, shift, wall="dark", floor=None, keep=False):  # sink a region: shift(P, N) gives the move for each point. keep: leave the outer skin too
        rim = [e for e in s.rim(mask) if abs(s.P[e[0]][2]) + abs(s.P[e[1]][2]) > 1e-6]; low = s.take(mask); low.P = low.P + shift(low.P, low.N); low.N = low.normals()
        if floor: low.S[:] = floor
        a = np.array([e[0] for e in rim], int); b = np.array([e[1] for e in rim], int); d = shift(s.P, s.N); A, B = s.P[a], s.P[b]; A2, B2 = A + d[a], B + d[b]
        n = np.cross(B - A, A2 - A); k = len(a); q = np.arange(k); W = Mesh(np.vstack([A, B, A2, B2]), np.vstack([n] * 4), np.vstack([np.c_[q, q + k, q + 2 * k], np.c_[q + k, q + 3 * k, q + 2 * k]]), wall)
        if not keep: s.T = s.T[~mask]; s.S = s.S[~mask]
        return s.add(low).add(W)
    def drop(s, mask): s.T = s.T[~mask]; s.S = s.S[~mask]; return s
    def clean(s): u, inv = np.unique(s.T, return_inverse=True); s.P, s.N, s.U, s.T = s.P[u], s.N[u], s.U[u], inv.reshape(-1, 3); return s

# ── simple solids ──
def grid(pts, slot, closed=False, flip=False, caps=False):          # rows x columns of points; closed joins the last column to the first
    G = np.asarray(pts, float); r, c = G.shape[:2]; T = []
    for i in range(r - 1):
        for j in range(c if closed else c - 1): a, b, d, e = i * c + j, i * c + (j + 1) % c, (i + 1) * c + j, (i + 1) * c + (j + 1) % c; T += [[a, d, b], [b, d, e]]
    m = Mesh(G.reshape(-1, 3), None, np.array(T)[:, ::-1] if flip else T, slot)
    if caps:
        for k, sg in ((0, 1), (r - 1, -1)):
            ring = G[k]; cen = ring.mean(0); q = np.arange(c); t = np.c_[q, (q + 1) % c, np.full(c, c)]; t = t if (sg > 0) != flip else t[:, ::-1]; m.add(Mesh(np.vstack([ring, cen]), None, t, slot))
    return m

def box(lo, hi, slot):                                             # flat-shaded box
    lo, hi = np.array(lo, float), np.array(hi, float); m = Mesh()
    for ax in range(3):
        for sg in (0, 1):
            u, v = (ax + 1) % 3, (ax + 2) % 3; q = []
            for a, b in ((0, 0), (1, 0), (1, 1), (0, 1)): p = np.zeros(3); p[ax] = (lo, hi)[sg][ax]; p[u] = (lo, hi)[a][u]; p[v] = (lo, hi)[b][v]; q.append(p)
            m.add(Mesh(q, None, [[0, 1, 2], [0, 2, 3]] if sg else [[0, 2, 1], [0, 3, 2]], slot))
    return m

def prism(poly, place, slot, thick):                               # flat plate: outline in 2D, place(u, v, w) puts it in space with w = 0 and w = thick
    p = np.asarray(poly, float); from mathutils.geometry import tessellate_polygon; t = np.array(tessellate_polygon([[(a, b, 0) for a, b in p]])); m = Mesh()
    A, B = (np.array([place(u, v, w) for u, v in p], float) for w in (0, thick)); c = (A.mean(0) + B.mean(0)) / 2
    def facing(M, d):
        if (M.N.sum(0) @ d) < 0: M.T = M.T[:, ::-1]; M.N = -M.N
        return M
    m.add(facing(Mesh(A, None, t, slot), A[0] - B[0])).add(facing(Mesh(B, None, t, slot), B[0] - A[0])); area = ((p[:, 0] * np.roll(p[:, 1], -1) - np.roll(p[:, 0], -1) * p[:, 1]).sum()) > 0; k = len(p)
    for i in range(k):
        j = (i + 1) % k; q = Mesh([A[i], A[j], B[j], B[i]], None, [[0, 1, 2], [0, 2, 3]], slot); q.edge = i; m.add(q if side_ok(p, i, place, q, thick) else Mesh(q.P, -q.N, q.T[:, ::-1], slot))
    return m
def side_ok(p, i, place, q, thick):
    a, b = p[i], p[(i + 1) % len(p)]; mid = (a + b) / 2; n = np.array([b[1] - a[1], a[0] - b[0]]); s = ((p[:, 0] * np.roll(p[:, 1], -1) - np.roll(p[:, 0], -1) * p[:, 1]).sum()) > 0; n = n if s else -n
    n = n / max(np.hypot(*n), 1e-9) * 1e-3; o = np.array(place(*(mid + n), thick / 2)) - np.array(place(*mid, thick / 2)); return q.N.sum(0) @ o > 0

def tube(path, r, slot, n=8, squash=1, caps=True):                  # round bar along a path; r is one radius or one per point
    p = np.asarray(path, float); r = np.broadcast_to(r, len(p)); d = unit(np.gradient(p, axis=0)); up = np.array([0, 1.0, 0.001]); rows = []
    for q, t, k in zip(p, d, r): a = unit(np.cross(t, up)); b = np.cross(a, t); an = np.linspace(0, 2 * np.pi, n, endpoint=False); rows.append(q + k * (np.cos(an)[:, None] * a * squash + np.sin(an)[:, None] * b))
    return outward(grid(rows, slot, closed=True, caps=caps))
def outward(m):                                                    # turn a closed solid the right way out
    a, b, c = (m.P[m.T[:, i]] for i in range(3))
    if np.einsum("ij,ij->i", a, np.cross(b, c)).sum() < 0: m.T = m.T[:, ::-1]; m.N = -m.N
    return m

def lathe(prof, slot, n=32, flip=False):                           # spin a (radius, z) profile round the wheel's axis
    a = np.linspace(0, 2 * np.pi, n, endpoint=False); return grid([[(r * np.cos(t), r * np.sin(t), z) for t in a] for r, z in prof], slot, closed=True, flip=flip)
def blade(outer, inner, thick, slot):                              # thin plate between two edges given as 3D paths
    o, i = np.asarray(outer, float), np.asarray(inner, float); t = np.array([0, thick / 2, 0]); return outward(flat(grid(np.stack([o + t * .5, i + t, i - t, o - t * .5], 1), slot, closed=True, caps=True)))
def flat(m, angle=40):                                             # split the normals at edges sharper than this
    a, b, c = (m.P[m.T[:, i]] for i in range(3)); fn = np.cross(b - a, c - a); u = unit(fn); key = np.unique(np.round(m.P, 6), axis=0, return_inverse=True)[1].ravel(); at = {}
    for k, t in enumerate(m.T):
        for v in t: at.setdefault(key[v], []).append(k)
    P, N, co = [], [], np.cos(np.radians(angle))
    for k, t in enumerate(m.T):
        for v in t: near = np.array(at[key[v]]); near = near[u[near] @ u[k] > co]; P.append(m.P[v]); N.append(fn[near].sum(0))
    return Mesh(P, unit(np.array(N)), np.arange(len(P)).reshape(-1, 3), m.S)

def simplify(m, target, worst=.02, bend=.35, fold=.7, line=3):
    """Fewer triangles, same look: folds the least noticeable edges first. Points stay where they were, so shading stays exact,
    and the lines between slots only lose points that lie on a straight run."""
    import heapq
    key = np.unique(np.round(m.P, 5), axis=0, return_inverse=True)[1].ravel(); n = key.max() + 1; X = np.zeros((n, 3)); X[key] = m.P
    tri = [list(map(int, key[t])) for t in m.T]; wed = [list(map(int, t)) for t in m.T]; slot = list(m.S); alive = [len(set(t)) == 3 for t in tri]; ring = [set() for _ in range(n)]
    for k, t in enumerate(tri):
        if alive[k]:
            for v in t: ring[v].add(k)
    N = m.N; stamp = [0] * n; Q = np.zeros((n, 4, 4))
    for k, t in enumerate(tri):
        if not alive[k]: continue
        a, b, c = X[t]; q = np.cross(b - a, c - a); A = np.linalg.norm(q); q = q / max(A, 1e-15); pl = np.append(q, -q @ a); M = np.outer(pl, pl) * A
        for v in t: Q[v] += M
    def edges(v):                                                  # neighbours and whether the edge to each is a line between slots (or an open edge)
        nb = {}
        for k in ring[v]:
            for w in tri[k]:
                if w != v: nb.setdefault(w, []).append(slot[k])
        return {w: len(s) != 2 or s[0] != s[1] for w, s in nb.items()}
    def cost(v, u, nv):
        hard = [w for w in nv if nv[w]]
        if hard:
            if len(hard) != 2 or u not in hard: return None
            w = hard[0] if hard[1] == u else hard[1]; e = X[w] - X[u]; t = np.clip((X[v] - X[u]) @ e / max(e @ e, 1e-15), 0, 1); d = np.linalg.norm(X[v] - X[u] - t * e)
            if (X[v] - X[u]) @ (X[w] - X[v]) <= 0: return None
        else: d = 0
        h = np.append(X[u], 1); area = max(np.trace(Q[v][:3, :3]), 1e-12); e2 = max(h @ Q[v] @ h, 0) / area; turn = 0
        for k in ring[v]:
            if u in tri[k]: i = tri[k].index(v); j = tri[k].index(u); turn = max(turn, 1 - N[wed[k][i]] @ N[wed[k][j]])
        if turn > bend: return None
        return np.sqrt(e2) + line * d + .010 * turn + .004 * np.linalg.norm(X[v] - X[u]) ** 1.0 * .5
    heap = []
    def push(v):
        nv = edges(v)
        for c, u in sorted((c, u) for u in nv for c in [cost(v, u, nv)] if c is not None)[:3]: heapq.heappush(heap, (c, v, u, stamp[v]))
    for v in range(n):
        if ring[v]: push(v)
    left = sum(alive)
    while heap and left > target:
        c, v, u, st = heapq.heappop(heap)
        if st != stamp[v] or not ring[v] or not ring[u]: continue
        if c > worst: break
        go = [k for k in ring[v] if u in tri[k]]; stay = [k for k in ring[v] if u not in tri[k]]; ok = len(set(edges(v)) & set(edges(u))) <= 2; new = []
        for k in stay:
            if not ok: break
            t = [u if w == v else w for w in tri[k]]; i = tri[k].index(v); a, b, d = X[tri[k]]; a, b, d = X[t]; f1 = np.cross(b - a, d - a); l1 = np.linalg.norm(f1)
            ref = N[wed[k]].sum(0); f0 = f1 @ ref / max(np.linalg.norm(ref), 1e-9)
            if l1 < 1e-9 or f0 < fold * l1: ok = False; break
            cand = {wed[j][tri[j].index(u)] for j in ring[u] if slot[j] == slot[k]} or {wed[j][tri[j].index(u)] for j in ring[u]}; w = max(cand, key=lambda q: N[q] @ N[wed[k][i]])
            if 1 - N[w] @ N[wed[k][i]] > bend: ok = False; break
            new.append((k, i, w))
        if not ok: continue
        for k in go: alive[k] = False; left -= 1; [ring[w].discard(k) for w in tri[k]]
        for k, i, w in new: tri[k][i] = u; wed[k][i] = w; ring[u].add(k)
        ring[v] = set(); Q[u] += Q[v]
        for w in set(edges(u)) | {u}: stamp[w] += 1; push(w)
    keep = [k for k in range(len(tri)) if alive[k]]; return Mesh(m.P, m.N, np.array([wed[k] for k in keep]), np.array([slot[k] for k in keep], object), m.U).clean()
