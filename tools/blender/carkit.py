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
    def pocket(s, mask, shift, wall="dark", floor=None, keep=False, soft=False):  # sink a region: shift(P, N) gives the move for each point. keep: leave the outer skin too; soft: round shading along the wall
        rim = [e for e in s.rim(mask) if abs(s.P[e[0]][2]) + abs(s.P[e[1]][2]) > 1e-6]; low = s.take(mask); low.P = low.P + shift(low.P, low.N); low.N = low.normals()
        if floor: low.S[:] = floor
        a = np.array([e[0] for e in rim], int); b = np.array([e[1] for e in rim], int); d = shift(s.P, s.N); A, B = s.P[a], s.P[b]; A2, B2 = A + d[a], B + d[b]
        n = np.cross(B - A, A2 - A); k = len(a); q = np.arange(k); W = Mesh(np.vstack([A, B, A2, B2]), np.vstack([n] * 4), np.vstack([np.c_[q, q + k, q + 2 * k], np.c_[q + k, q + 3 * k, q + 2 * k]]), wall)
        if soft: at = np.unique(np.round(W.P, 5), axis=0, return_inverse=True)[1].ravel(); N = np.zeros((at.max() + 1, 3)); np.add.at(N, at, n[np.tile(q, 4)]); W.N = unit(N[at])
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

# ── cage: a top grid (nose to tail, centre to shoulder) with a skirt hanging from its edge; the 4th number is how far down the skirt ──
def cage(I, J, K, top, skirt):
    ids, V, F = {}, [], []
    def node(key, p, u, sg):
        if key not in ids: ids[key] = len(V); V.append([p[0], p[1], p[2] * sg, u])
        return ids[key]
    ring = [(0, j) for j in range(J)] + [(i, J) for i in range(I)] + [(I, j) for j in range(J, -1, -1)]
    for i in range(I + 1):
        for j in range(-J, J + 1): node((i, j), top(i, abs(j)), 0, 1 if j >= 0 else -1)
    for i in range(I):
        for j in range(-J, J): F.append([ids[i, j], ids[i, j + 1], ids[i + 1, j + 1], ids[i + 1, j]])
    for sg in (1, -1):
        def at(n, k):
            i, j = ring[n]; return ids[i, sg * j] if k == 0 else node(("s", i, sg * j, k), skirt(i, j, k), k, sg)
        for n in range(len(ring) - 1):
            for k in range(K): q = [at(n, k), at(n, k + 1), at(n + 1, k + 1), at(n + 1, k)]; F.append(q if sg > 0 else q[::-1])
    return np.array(V, float), F
def shell(V, F, level, slot):
    V = fit(V, F)
    for _ in range(level): V, F = subdivide(V, F)
    T = np.array([[f[0], f[1], f[2]] for f in F] + [[f[0], f[2], f[3]] for f in F]); m = Mesh(V[:, :3], None, T, slot, V[:, 3])
    if (m.N[:, 1].sum()) < 0: m.T = m.T[:, ::-1]; m.N = -m.N
    m = m.take(m.P[m.T][:, :, 2].min(1) > -1e-6); c = abs(m.P[:, 2]) < 1e-6; m.P[c, 2] = 0; m.N[c, 2] = 0; m.N = unit(m.N); return m

# ── cutting functions: an outline in the side view (x, y), from above (x, z), from the front or back (z, y) ──
side = lambda poly, x0=-9, x1=9: lambda P: np.maximum.reduce([sdf(poly, P[:, 0], P[:, 1]), .6 - P[:, 2], x0 - P[:, 0], P[:, 0] - x1])
above = lambda poly, y=.40: lambda P: np.maximum(sdf(poly, P[:, 0], P[:, 2]), y - P[:, 1])
front = lambda poly, x=1.6: lambda P: np.maximum(sdf(poly, P[:, 2], P[:, 1]), x - P[:, 0])
back = lambda poly, x=-1.7: lambda P: np.maximum(sdf(poly, P[:, 2], P[:, 1]), P[:, 0] - x)
def arch(x0, y0, R): return lambda P: np.maximum(np.where(P[:, 1] > y0, np.hypot(P[:, 0] - x0, P[:, 1] - y0), abs(P[:, 0] - x0)) - R, .55 - P[:, 2])
move = lambda *d: lambda P, N: np.tile(np.array(d, float), (len(P), 1))

def band(m, g, half, slot, where, size, only=None, deep=False):                 # a thin line of even width along g = 0
    f = lambda sg: lambda P: np.where(where(P), g(P) + sg * half, 1.)
    m.cut(lambda P: g(P) + half, size=size); m.cut(lambda P: g(P) - half); c = np.c_[m.mid(), m.U[m.T].mean(1) if deep else np.zeros(len(m.T))]; h = (abs(g(c)) < half) & where(c)
    if only: h &= np.isin(m.S, only)
    m.S[h] = slot

def finder(*meshes):
    from mathutils.bvhtree import BVHTree
    P, T = [], []
    for m in meshes: T += (m.T + sum(map(len, P))).tolist(); P.append(m.P)
    tree = BVHTree.FromPolygons(np.vstack(P).tolist(), T)
    def ray(o, d): p, n, _, _ = tree.ray_cast(list(map(float, o)), d); return np.array(p) if p else None
    return ray

# ── soft shade: how much of the sky each point sees ──
def shade(meshes, solid):
    from mathutils import Vector
    from mathutils.bvhtree import BVHTree
    P, T, n = [], [], 0
    for m in solid: P.append(m.P); T.append(m.T + n); n += len(m.P)
    P.append(np.array([[-9, 0, -9], [9, 0, -9], [9, 0, 9], [-9, 0, 9]])); T.append(np.array([[0, 1, 2], [0, 2, 3]]) + n); tree = BVHTree.FromPolygons(np.vstack(P).tolist(), np.vstack(T).tolist())
    k = np.arange(48) + .5; r, t = np.sqrt(k / 48), np.pi * (1 + 5 ** .5) * k; D = np.c_[r * np.cos(t), r * np.sin(t), np.sqrt(1 - k / 48)]; out = []
    for m in meshes:
        ao = np.zeros(len(m.P))
        for i, (p, nn) in enumerate(zip(m.P, m.N)):
            a = unit(np.cross(nn, [0, 1, .1] if abs(nn[1]) < .9 else [1, 0, 0])); q = np.c_[a, np.cross(nn, a), nn]; o = Vector(p + nn * .004); see = 0
            for d in (D @ q.T).tolist():
                h, _, _, dist = tree.ray_cast(o, Vector(d), 3.0); see += 1 if h is None else min(1, dist / 1.6) * (.6 if h.y < 1e-4 else .35)
            ao[i] = see / 48
        out.append(np.clip(ao / .93, 0, 1))
    return out
flipz = lambda m: Mesh(m.P * [1, 1, -1], m.N * [1, 1, -1], m.T[:, ::-1], m.S)
shift = lambda m, *d: Mesh(m.P + np.array(d), m.N, m.T, m.S)

def view(parts, path):                                             # plain JSON for a quick look while shaping
    out = []
    for m, one in parts:
        for s in sorted(set(m.S)): q = m.take(m.S == s); out.append(dict(s=s, one=one, P=np.round(q.P, 4).ravel().tolist(), N=np.round(q.N, 3).ravel().tolist(), T=q.T.ravel().tolist()))
    import json; json.dump(out, open(path, "w"))

# ── from the recipe's shapes to the game's file ──
PHONE = dict(hi=(11000, 2400, 8500, 2100), lo=(4300, 800, 1900))   # triangles for the phone: right half of the body, the canopy and the parts, one wheel; the same for the light model
def build(name, title, head, bodywork, canopy, extras, wheel, front, rear, hi, lo, crease=1, move=0, clear=False, far=None, lone=None, phone=PHONE):
    """front, rear: hub x, hub y, hub z, tyre width. hi: triangles for the right half of the body and the canopy. lo: the same and the parts.
    move: slides the finished car along x. crease: above 1 darkens the shade on the paint, so that white cars show their folds.
    clear: the slot "window" is see-through on the player's car (plain glass on the others), and light falls through it onto the cabin.
    far() -> parts for the light model only (the right half); lone() -> the same, not mirrored
    --phone on the command line writes the phone's version of the same car instead: js/models/<id>.js, with the triangles in `phone`.
    bodywork() -> body, lamp covers, smooth skin; canopy() -> canopy, smooth skin; extras(skins) -> parts, parts for the player's car only, unmirrored parts"""
    import multiprocessing, sys, carpack
    from pathlib import Path
    small = "--phone" in sys.argv
    if small: name, title, hi, lo = name.replace("pc/", ""), title.replace("for the PC version", "for the phone"), phone["hi"], phone["lo"]
    b, cover, clean = bodywork(); c, roof = canopy(); ex, fine, one = extras(clean, roof); xtra = far() if far else Mesh(); alone = lone() if lone else Mesh(); print("raw", len(b.T), len(c.T), len(ex.T), len(one.T))
    if move:                                                       # slide the finished car along x, wheels too
        for q in (b, cover, c, ex, fine, one) + ((xtra,) if far else ()) + ((alone,) if lone else ()): q.P = q.P + [move, 0, 0]
        front, rear = (front[0] + move, *front[1:]), (rear[0] + move, *rear[1:])
    hubs = dict(f=list(front[:3]), r=list(rear[:3])); global _make
    def _make(lod):
        full = lod == "hi"; c.S[c.S == "window"] = "window" if full else "glass"; b.S[b.S == "window"] = "window" if full else "glass"; B, C, X = (simplify(b, hi[0], line=6), simplify(c, hi[1]), Mesh().add(ex).add(fine)) if full else (simplify(b, lo[0], .06, 1.2, .3), simplify(c, lo[1], .06, 1.2, .3), simplify(ex, lo[2], .08, 1.9, -.2).add(xtra)); out = []
        if full and small: X = simplify(X, hi[2], .012, .6, .5)
        wf, wr = wheel(front[1], front[3], full), wheel(rear[1], rear[3], full)
        if full and small: wf, wr = simplify(wf, hi[3], .008, .6, .5), simplify(wr, hi[3], .008, .6, .5)
        wh = [shift(wf, *hubs["f"]), shift(wr, *hubs["r"])]
        body = Mesh().add(B).add(C).add(X); solid = [body, flipz(body)] + wh + [flipz(q) for q in wh]; cast = [Mesh(q.P, q.N, q.T[q.S != "window"], q.S[q.S != "window"]) for q in solid] if clear else solid; solo = one if full or not lone else alone; ao = shade([body, solo] + wh, cast + ([one] if clear and full else []))
        seen = np.array([ao[0][t].max() > .02 for t in body.T]); k = np.flatnonzero(~seen); T = body.T[k]
        if len(k) and crease > 1: seen[k] = shade([Mesh(body.P[T].mean(1), body.N[T].sum(1), [])], cast)[0] > .10                       # corners in the dark, but a middle that shows (white cars only: the others stay as they were)
        body = Mesh(body.P, body.N, body.T[seen], body.S[seen])   # what nobody can see is left out
        for at, sym, m, a in [("body", 1, body, ao[0]), ("wf", 0, wf, ao[2]), ("wr", 0, wr, ao[3])] + ([("body", 0, one, ao[1]), ("body", 1, cover, np.ones(len(cover.P)))] if full else [("body", 0, alone, ao[1])] if lone else []):
            for s in sorted(set(m.S)): u, inv = np.unique(m.T[m.S == s], return_inverse=True); out.append(dict(lod=lod, at=at, slot=s, sym=sym, pos=np.maximum(m.P[u], [-9, -9, 0 if sym else -9]), nor=m.N[u], ao=a[u] * 0 + 1 if s in ("tail", "tail2", "lamp", "white") else a[u] ** crease if s == "paint" else a[u] ** .3 if s == "inner" or clear and s in ("disc", "bell", "housing") else a[u] ** .6 if clear and s in ("trim", "dash", "seat", "cage", "suit") else a[u], tri=inv.reshape(-1, 3)))
        print(lod, "body", 2 * len(B.T), "canopy", 2 * len(C.T), "parts", 2 * len(X.T), "wheel", len(wf.T), "seen", 2 * len(body.T), flush=True)
        if "--view" in sys.argv: view([(body, 0), (one, 1), (cover, 0), (wh[0], 0), (wh[1], 0)], sys.argv[sys.argv.index("--view") + 1] + ("" if full else ".lo"))
        return out
    with multiprocessing.get_context("fork").Pool(2) as pool: out = sum(pool.map(_run, ("hi", "lo")), [])
    carpack.write(Path(__file__).resolve().parents[2] / f"js/models/{name}.js", title, dict(L=head["L"], W=head["W"], foot=head["foot"], wsX=head["wsX"], hubs=hubs, glow=head["glow"], mats=head["mats"]), out)
def _run(lod): return _make(lod)
