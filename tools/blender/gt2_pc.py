"""Porsche 911 GT2 of 2007 (997), black, for a detailed view: written to js/models/pc/gt2.js.

Eleven photos of the road car were lined up with each other (wheels, lamps, window corners, intakes, shut lines), which gives the position of
each point in metres, to a centimetre or two. The curves below go through those points.
"""
import sys
from pathlib import Path
import bpy                                                        # first: mathutils comes with it
import numpy as np
sys.path.insert(0, str(Path(__file__).parent))
from pckit import *

_split = Mesh.split
def split(s, marked, place):                                       # the kit's split, given only the triangles that change: many stripes make a big mesh
    if not marked: return
    n = len(s.P); key = np.array([a * n + b for a, b in marked]); hit = np.zeros(len(s.T), bool)
    for i in range(3): a, b = s.T[:, i], s.T[:, (i + 1) % 3]; hit |= np.isin(np.minimum(a, b) * n + np.maximum(a, b), key)
    T, S = s.T[~hit], s.S[~hit]; s.T, s.S = s.T[hit], s.S[hit]; _split(s, marked, place); s.T = np.vstack([T, s.T]); s.S = np.concatenate([S, s.S])
Mesh.split = split

L, W, MOVE = 4.469, 1.852, 0.                                      # the middle of the car is close to x = 0
FX, RX, FR, RR = 1.175, -1.175, .3235, .339                        # axles and tyre radii
FRONT, REAR = (FX, FR, .728, .235), (RX, RR, .757, .315)           # hub x, y, z and tyre width
def line(pts): P = np.array(sorted(pts), float); return lambda q: np.interp(q, P[:, 0], P[:, 1])

# ── the body in one piece: ten columns from the middle to the widest point, then steps down to the floor. For each column: x, z, y ──
XF, XE, XN, XT = 1.05, -1.18, 2.035, -2.150
XS = [2.035, 1.99, 1.945, 1.89, 1.83, 1.76, 1.68, 1.59, 1.49, 1.38, 1.24, 1.08, .92, .74, .56, .38, .18, -.05, -.30, -.55, -.80, -1.00, -1.18, -1.32, -1.45, -1.56, -1.67, -1.78, -1.88, -1.97, -2.04, -2.10, -2.150]
A = list(range(10)); DOWN = list(range(7)); KK = len(DOWN)
FX_ = [2.035, 2.028, 2.005, 1.975, 1.935, 1.895, 1.845, 1.780, 1.695, 1.470]; RX_ = [-2.150, -2.146, -2.132, -2.108, -2.075, -2.030, -1.930, -1.800, -1.660, -1.425]      # where each column starts and ends
at = lambda z, *rows: [(x, z, y) for x, y in rows]
COL = [at(0, (2.035, .500), (2.01, .506), (1.982, .522), (1.945, .560), (1.905, .600), (1.85, .640), (1.77, .682), (1.65, .727), (1.5, .768), (1.3, .805), (1.1, .831), (.9, .846), (.75, .852), (.6, .860), (.3, .868), (-.6, .868), (-1.1, .90), (-1.4, .955), (-1.55, .962), (-1.65, .940), (-1.78, .885), (-1.9, .825), (-2.0, .765), (-2.08, .705), (-2.125, .662), (-2.150, .640)),
    at(.15, (2.028, .500), (2.00, .507), (1.975, .524), (1.94, .559), (1.90, .597), (1.85, .634), (1.77, .677), (1.65, .723), (1.5, .764), (1.3, .801), (1.1, .828), (.9, .843), (.75, .850), (.6, .858), (.3, .866), (-.6, .866), (-1.1, .898), (-1.4, .953), (-1.55, .960), (-1.65, .938), (-1.78, .883), (-1.9, .823), (-2.0, .763), (-2.08, .702), (-2.122, .661), (-2.146, .640)),
    at(.30, (2.005, .500), (1.98, .507), (1.955, .524), (1.92, .555), (1.88, .588), (1.83, .622), (1.75, .665), (1.65, .705), (1.5, .751), (1.3, .790), (1.1, .820), (.9, .838), (.75, .847), (.6, .853), (.3, .860), (-.6, .860), (-1.1, .892), (-1.4, .945), (-1.55, .952), (-1.65, .930), (-1.78, .876), (-1.9, .818), (-2.0, .757), (-2.07, .701), (-2.110, .660), (-2.132, .640)),
    [(1.975, .405, .500), (1.95, .405, .510), (1.92, .405, .530), (1.88, .405, .560), (1.83, .408, .594), (1.75, .415, .642), (1.65, .425, .687), (1.5, .440, .737), (1.3, .465, .778), (1.1, .500, .807), (.9, .540, .828), (.75, .560, .838), (.6, .580, .842), (.2, .580, .846), (-.6, .565, .850), (-1.1, .520, .886), (-1.4, .455, .930), (-1.55, .435, .935), (-1.65, .430, .915), (-1.78, .430, .868), (-1.9, .430, .813), (-2.0, .430, .752), (-2.06, .430, .698), (-2.090, .430, .660), (-2.108, .430, .640)],
    [(1.935, .470, .500), (1.91, .470, .512), (1.86, .472, .550), (1.80, .474, .592), (1.72, .478, .643), (1.62, .485, .695), (1.5, .497, .737), (1.3, .525, .776), (1.1, .560, .803), (.9, .600, .824), (.75, .625, .832), (.6, .640, .836), (.2, .640, .838), (-.6, .625, .848), (-1.0, .600, .880), (-1.3, .555, .908), (-1.5, .530, .902), (-1.65, .530, .867), (-1.78, .530, .828), (-1.9, .530, .780), (-1.97, .530, .738), (-2.03, .530, .686), (-2.075, .530, .640)],
    [(1.895, .545, .500), (1.87, .545, .515), (1.82, .545, .548), (1.74, .545, .610), (1.66, .545, .670), (1.58, .548, .717), (1.48, .558, .748), (1.3, .582, .783), (1.1, .612, .808), (.9, .645, .826), (.75, .662, .832), (.6, .670, .834), (.2, .675, .834), (-.6, .660, .846), (-.9, .650, .862), (-1.2, .640, .882), (-1.45, .622, .862), (-1.65, .620, .820), (-1.8, .620, .778), (-1.92, .620, .728), (-1.98, .620, .690), (-2.030, .620, .640)],
    [(1.845, .655, .500), (1.83, .652, .515), (1.80, .648, .542), (1.74, .640, .598), (1.68, .632, .650), (1.62, .628, .697), (1.56, .628, .732), (1.48, .633, .757), (1.35, .645, .782), (1.2, .658, .803), (1.05, .670, .817), (.9, .682, .826), (.75, .696, .827), (.6, .703, .825), (.2, .705, .824), (-.5, .700, .830), (-.9, .720, .842), (-1.2, .730, .845), (-1.45, .722, .815), (-1.65, .720, .771), (-1.8, .720, .727), (-1.88, .720, .688), (-1.930, .720, .640)],
    [(1.780, .730, .500), (1.765, .731, .528), (1.73, .734, .575), (1.69, .737, .617), (1.64, .741, .660), (1.57, .747, .702), (1.46, .757, .735), (1.3, .770, .760), (1.1, .775, .776), (.92, .765, .784), (.75, .755, .788), (.5, .750, .788), (.2, .748, .788), (-.4, .745, .792), (-.65, .775, .790), (-.9, .812, .785), (-1.2, .825, .778), (-1.45, .812, .750), (-1.60, .800, .722), (-1.70, .792, .697), (-1.76, .790, .672), (-1.800, .790, .640)],
    [(1.695, .790, .500), (1.675, .791, .540), (1.63, .792, .590), (1.5, .807, .645), (1.3, .830, .690), (1.12, .834, .702), (.95, .820, .707), (.75, .802, .715), (.5, .796, .718), (.2, .794, .718), (-.4, .797, .720), (-.65, .820, .715), (-.95, .872, .703), (-1.2, .890, .700), (-1.4, .877, .688), (-1.55, .860, .665), (-1.660, .845, .640)],
    [(1.470, .8425, .525), (1.44, .845, .545), (1.40, .853, .560), (1.3, .872, .575), (1.175, .885, .582), (1.05, .878, .582), (.9, .853, .580), (.7, .834, .580), (.5, .829, .580), (.2, .828, .580), (-.4, .832, .580), (-.65, .846, .580), (-.85, .888, .580), (-1.0, .912, .580), (-1.175, .926, .580), (-1.33, .914, .575), (-1.425, .902, .565)]]
CZ, CY = [[curve(sorted((r[0], r[q]) for r in rows)) for rows in COL] for q in (1, 2)]
def ends(x): return float(np.clip((x - XF) / (XN - XF), 0, 1)), float(np.clip((XE - x) / (XE - XT), 0, 1))
def btop(i, j):
    x = XS[i]; u, v = ends(x); x = XF + (FX_[j] - XF) * u if u else XE + (RX_[j] - XE) * v if v else x; return x, float(CY[j](x)), float(CZ[j](x))
# down the nose and down the tail, for each column: how far x moves, y, and how much z changes
TIPX = np.array([(0, .045, .088, .110, .118, .128, .130), (0, .045, .087, .108, .115, .125, .127), (0, .043, .083, .105, .110, .120, .123), (0, .042, .080, .100, .106, .116, .119), (0, .041, .078, .100, .105, .115, .118), (0, .037, .068, .087, .092, .104, .108), (0, .030, .056, .072, .078, .090, .095), (0, .018, .034, .044, .050, .062, .066), (0, .006, .012, .016, .022, .034, .038), (0, 0, 0, 0, .002, .006, .008)])
TIPY = np.array([(.500, .465, .415, .355, .27, .19, .115)] * 10)
TIPZ = np.array([(1, 1, 1, 1, 1, 1, 1)] * 6 + [(1, 1, 1.002, 1.004, 1.004, 1.01, 1.01), (1, 1, 1.004, 1.008, 1.008, 1.02, 1.02), (1, 1.001, 1.004, 1.008, 1.008, 1.02, 1.02), (1, 1, 1, 1, 1, 1.01, 1.01)])
ENDX = -np.array([(0, .052, .080, .092, .072, .078, .070)] * 4 + [(0, .050, .078, .090, .070, .076, .068), (0, .048, .075, .086, .066, .073, .065), (0, .042, .067, .078, .060, .067, .060), (0, .029, .044, .052, .040, .044, .040), (0, .010, .016, .020, .014, .016, .014), (0, 0, 0, 0, 0, 0, 0)])
ENDY = np.array([(.640, .555, .485, .432, .395, .300, .200)] * 9 + [(.560, .50, .455, .415, .380, .29, .20)])
ENDZ = np.array([(1, 1, 1, 1, 1, .995, .985)] * 5 + [(1, 1.01, 1.015, 1.018, 1.005, 1, .985)] * 4 + [(1, 1.0, 1.0, 1.0, .987, .98, .965)])
LOWY = curve([(1.9, .115), (1.5, .115), (1.2, .120), (.8, .115), (.3, .115), (-.3, .115), (-.8, .115), (-1.2, .15), (-1.52, .195), (-2.0, .200)])
SKZ = [1, 1.004, 1.002, .998, 1.000, 1.010, 1.0]; SKD = [0, .20, .40, .58, .74, .88, 1]
def bskirt(i, j, k):
    x, y, z = btop(i, j); u, v = ends(XS[i]); low = float(LOWY(x)); X, Y, Z = x, y + (low - y) * SKD[k], z * SKZ[k]
    if u: w = u ** 1.6; X += TIPX[j, k] * w ** 1.5; Y += (y + (TIPY[j, k] - TIPY[j, 0]) * (y - TIPY[j, 6]) / (TIPY[j, 0] - TIPY[j, 6]) - Y) * w; Z += (z * TIPZ[j, k] - Z) * w
    if v: w = v ** 1.2; X += ENDX[j, k] * w ** 1.6; Y += (y + (ENDY[j, k] - ENDY[j, 0]) * (y - ENDY[j, 6]) / (ENDY[j, 0] - ENDY[j, 6]) - Y) * w; Z += (z * ENDZ[j, k] - Z) * w
    return float(X), float(Y), float(Z)


LC = np.array([1.696, .629, .625]); LN, LU, LV = np.array([.638, .762, .106]), np.array([-.138, .249, -.959]), np.array([-.757, .597, .264]); LA, LB = .114, .180      # headlamp: middle, direction, two directions across it, half sizes
# ── the cabin on top: a dome that comes down to the windscreen foot, the sides and the foot of the rear window ──
CA = [0, .3, .6, .83, 1]                                           # for each row: x in the middle, how far the row bends, half width, height, fall towards the edge and how late it comes
ROOF = [(.115, -.028, 2, .490, 1.208, .042, 2.6), (-.02, -.010, 2, .500, 1.240, .062, 2.7), (-.20, 0, 2, .505, 1.256, .075, 2.8), (-.42, 0, 2, .500, 1.258, .082, 2.8), (-.62, -.010, 2, .490, 1.238, .084, 2.7), (-.74, -.040, 2, .475, 1.210, .070, 2.6), (-.82, -.080, 2, .460, 1.186, .052, 2.5)]
CX = [r[0] for r in ROOF]
BASE = [curve([(0, .785), (.3, .772), (.6, .745), (.83, .700), (1, .650)]), curve([(0, .848), (.3, .846), (.6, .840), (.83, .830), (1, .820)]), curve([(0, 0), (.3, .210), (.6, .420), (.83, .585), (1, .700)])]
BACK = [curve([(0, -1.600), (.3, -1.597), (.6, -1.585), (.83, -1.560), (1, -1.520)]), curve([(0, .952), (.3, .950), (.6, .942), (.83, .930), (1, .912)]), curve([(0, 0), (.3, .160), (.6, .320), (.83, .440), (1, .520)])]
FOOT = [.650, .40, .10, -.25, -.62, -1.05, -1.520]
SIDEB = curve([(.65, .700), (.4, .705), (0, .702), (-.515, .676), (-.9, .650), (-1.2, .615), (-1.52, .520)])
SIDEY = curve([(.65, .820), (.3, .822), (-.1, .830), (-.515, .845), (-.9, .860), (-1.2, .880), (-1.52, .912)])
def ctop(i, j): a = CA[j]; x, bend, p, h, y, fall, q = ROOF[i]; return x + bend * a ** p, y - fall * a ** q, a * h
def cskirt(i, j, k):
    x, y, z = ctop(i, j); t = [0, .1, .4, .7, 1][k]; a = CA[j]; I = len(CX) - 1
    if i == 0 and j < len(CA): bx, by, bz = (f(a) for f in BASE); b = .022
    elif i == I: bx, by, bz = (f(a) for f in BACK); b = .042 - .014 * a
    else: bx = FOOT[i]; by, bz = SIDEY(bx), SIDEB(bx); b = .022
    s = np.sin(np.pi * t); n = np.array([(bx - x) * (i in (0, I)), bz - z]); n = n / max(np.hypot(*n), 1e-6); return x + (bx - x) * t + n[0] * b * s * .7, y + (by - y) * t + b * s * .6, z + (bz - z) * t + n[1] * b * s

sharp = lambda *p: [q for q in p for _ in (0, 1)]
def opening(x, y, R, a, b): t = np.linspace(-.05, np.pi + .05, 13); return smooth_loop([(b, .0), (b, .0)] + [(x + R * np.cos(q), y + R * np.sin(q)) for q in t] + [(a, .0), (a, .0)], 4)
WELLF = opening(1.172, .305, .362, .800, 1.522); WELLR = opening(-1.155, .322, .368, -1.512, -.795)
def polyline(P, pts):                                              # signed distance to an open path in (u, v): its sign tells the side
    A_, B_ = np.array(pts[:-1], float), np.array(pts[1:], float); d = np.full(len(P), 9.); g = np.full(len(P), 9.)
    for a, b in zip(A_, B_): e = b - a; q = P - a; t = np.clip((q @ e) / max(e @ e, 1e-12), 0, 1); h = np.hypot(*(q - t[:, None] * e).T); n = h < d; d = np.where(n, h, d); g = np.where(n, h * np.where(e[0] * q[:, 1] - e[1] * q[:, 0] < 0, -1, 1), g)
    return g
def seam(m, pts, uv, half, slot, where, size, only=None):
    P0, P1 = np.array(pts[0], float), np.array(pts[-1], float); d0, d1 = np.array(pts[0], float) - pts[1], np.array(pts[-1], float) - pts[-2]; near = lambda P: (abs(polyline(P[:, uv], pts)) < .065) & (((P[:, uv] - P0) @ d0 <= 0) | (np.hypot(*(P[:, uv] - P0).T) > .04)) & (((P[:, uv] - P1) @ d1 <= 0) | (np.hypot(*(P[:, uv] - P1).T) > .04))
    band(m, lambda P: polyline(P[:, uv], pts), half, slot, lambda P: where(P) & near(P), size, only)
def edge(m, loop, uv, half, slot, where, size, only=None): band(m, lambda P: sdf(loop, P[:, uv[0]], P[:, uv[1]]), half, slot, lambda P: where(P) & (abs(sdf(loop, P[:, uv[0]], P[:, uv[1]])) < .03), size, only)
def band(m, g, half, slot, where, size, only=None):              # as in the kit, but leaves the mesh alone where the line is not drawn
    for sg in (half, -half): m.cut(lambda P: np.where(where(P), g(P) + sg, 1.), size=size if sg > 0 else None)
    c = np.c_[m.mid(), np.zeros(len(m.T))]; h = (abs(g(c)) < half) & where(c); m.S[h & np.isin(m.S, only) if only else h] = slot
def wells(b, depth=.05, size=.03):                                 # wheel openings, flatter on top than a circle, with a lip turned inwards
    for poly in (WELLF, WELLR):
        h = b.cut(lambda P: np.maximum(side(poly)(P), .52 - P[:, 2]), size=size); E = b.rim(h); rest = b.T[~h]; have = {(int(t[(i + 1) % 3]), int(t[i])) for t in rest for i in range(3)}; b.drop(h); E = np.array([e for e in E if e in have])
        a, c = b.P[E[:, 0]], b.P[E[:, 1]]; k = len(a); q = np.arange(k); inn = np.array([0, 0, -depth]); b.add(Mesh(np.vstack([a, c, a + inn, c + inn]), None, np.vstack([np.c_[q, q + k, q + 2 * k], np.c_[q + k, q + 3 * k, q + 2 * k]]), "black"))
TOPX, TOPZ, SIDEV = [0, 2], [2, 0], [0, 1]
dist = lambda pts, P, uv: abs(polyline(P[:, uv], np.array(pts, float)))
def dent(b, h, shift, wall, floor=None):
    top = b.take(h); n0 = len(b.P); b.pocket(h, shift, wall, floor, soft=False); k = len(top.P); still = np.linalg.norm(b.P[n0:n0 + k] - top.P, axis=1) < 9e-4; b.P[n0:n0 + k][still] = top.P[still]; w = np.arange(len(b.P)) >= n0 + k; m_ = len(b.P) - n0 - k; q = m_ // 4; W = b.P[n0 + k:].reshape(4, q, 3); near = np.linalg.norm(W[2:] - W[:2], axis=2) < 9e-4; W[2:][near] = W[:2][near]; b.P[n0 + k:] = W.reshape(-1, 3); b.N[n0:n0 + k][still] = top.N[still]
    a, c, d = (b.P[b.T[:, q]] for q in range(3)); thin = np.linalg.norm(np.cross(c - a, d - a), axis=1) < 1e-9; b.drop((b.S == wall) & thin); return b
step = lambda t: (lambda q: q * q * (3 - 2 * q))(np.clip(t, 0, 1))


# ── outlines ──
SB = lambda P, poly, uv, ok: np.where(ok(P), sdf(poly, P[:, uv[0]], P[:, uv[1]]), 9.)
mirror = lambda H: smooth_loop(H + [(-a, b) for a, b in H[-2:0:-1]], 4)
DOORW = smooth_loop(sharp((-.556, .853)) + [(-.20, .836), (.20, .824)] + sharp((.500, .820)) + [(.385, .902), (.255, .998), (.140, 1.080), (.065, 1.124), (-.02, 1.152), (-.14, 1.166), (-.28, 1.170), (-.48, 1.160)] + sharp((-.630, 1.142)), 3)
QUART = smooth_loop(sharp((-.584, .855)) + sharp((-.660, 1.136)) + [(-.83, 1.103), (-.95, 1.069), (-1.066, 1.026), (-1.175, .974), (-1.232, .938), (-1.247, .912), (-1.225, .890), (-1.17, .876), (-1.00, .864), (-.80, .858)], 3)
PILLAR = np.array([(-.600, .853), (-.540, .851), (-.612, 1.143), (-.676, 1.134), (-.600, .853)])
SCREENG = mirror([(0, 1.199), (.20, 1.196), (.36, 1.186), (.45, 1.172), (.488, 1.150), (.520, 1.105), (.560, 1.040), (.605, .965), (.645, .892), (.668, .846), (.655, .830), (.62, .829), (.45, .837), (.25, .845), (0, .850)])
REARG = mirror([(0, 1.180), (.19, 1.176), (.34, 1.162), (.42, 1.146), (.455, 1.128), (.470, 1.10), (.485, 1.05), (.497, .985), (.500, .945), (.480, .932), (.40, .938), (.25, .950), (0, .957)])
DOOR = path((-.520, .847), (-.590, .805), (-.607, .715), (-.592, .624), (-.537, .510), (-.458, .397), (-.369, .305), (-.256, .262), (-.10, .255), (.10, .254), (.40, .256), (.665, .258), (.678, .275), (.680, .362), (.686, .497), (.680, .632), (.655, .744), (.610, .800), (.545, .822), n=4)
HOOD = path((.665, .690), (.80, .640), (1.00, .583), (1.25, .520), (1.50, .465), (1.70, .425), (1.80, .405), (1.86, .400), (1.898, .398), n=4)
SLOT = mirror([(0, 1.970), (.16, 1.964), (.28, 1.946), (.335, 1.922), (.368, 1.898), (.376, 1.906), (.360, 1.934), (.30, 1.984), (.16, 2.017), (0, 2.036)])      # (z, x)
LID = path((-1.56, .470), (-1.70, .475), (-1.85, .468), (-1.99, .452), n=4)
MAIN = mirror([(0, .329), (.20, .329), (.300, .325), (.345, .314), (.366, .296)] + sharp((.374, .172)) + [(.20, .166), (0, .162)])
FOG = smooth_loop([(.745, .350), (.722, .384), (.690, .399), (.640, .405), (.545, .404), (.456, .397), (.402, .384), (.380, .364), (.405, .345), (.440, .335), (.452, .315), (.452, .245)] + sharp((.392, .176)) + [(.475, .170), (.56, .182), (.650, .222), (.705, .285)], 3)
DRL = smooth_loop([(.660, .362), (.648, .370), (.55, .369), (.490, .362), (.476, .352), (.470, .338), (.480, .329), (.54, .325), (.632, .336), (.654, .347)], 3)
MARK = smooth_loop(sharp((1.439, .555)) + sharp((1.600, .541)) + [(1.610, .528)] + sharp((1.606, .513)) + sharp((1.468, .511)), 3)
INTAKE = smooth_loop([(-.970, .765), (-.900, .781), (-.710, .786), (-.655, .755), (-.628, .690), (-.590, .560)] + sharp((-.550, .452)) + [(-.660, .478), (-.770, .553), (-.860, .628), (-.930, .705)], 3)
HOLE1 = smooth_loop([(-.912, .744), (-.860, .756), (-.775, .755), (-.752, .738), (-.748, .705), (-.765, .690), (-.840, .688), (-.890, .705)], 3); HOLE2 = smooth_loop([(-.806, .640), (-.790, .652), (-.705, .651), (-.690, .635), (-.682, .580), (-.692, .564), (-.725, .570)], 3)
TAIL = [(-1.684, .703), (-1.72, .711), (-1.79, .726), (-1.87, .740), (-1.99, .755), (-2.30, .756), (-2.30, .628), (-2.113, .628), (-2.00, .624), (-1.87, .629), (-1.79, .640), (-1.73, .667)]
EXHO = smooth_loop([(.365, .400), (.51, .396), (.62, .388), (.672, .370), (.700, .335)] + sharp((.708, .270)) + [(.53, .272), (.45, .285), (.408, .310), (.396, .352), (.380, .384)], 3)
RECESS = mirror([(0, .508), (.27, .508), (.305, .502), (.318, .488), (.334, .360), (.328, .344), (.305, .338), (0, .338)])
def push(m, f, d, where):                                          # moves the surface by f(x, y) along d (an axis) and turns the normals with it
    x, y = m.P[:, 0].copy(), m.P[:, 1].copy(); e = .002; w = where(m.P); gx, gy = (f(x + e, y) - f(x - e, y)) / 2 / e, (f(x, y + e) - f(x, y - e)) / 2 / e; m.P[:, d] += f(x, y) * w; m.N = unit(m.N - np.c_[gx, gy, 0 * gx] * (np.maximum(m.N[:, 2], 0) * w)[:, None]); return m
def calm(m, near, rounds):                                         # evens out the shading where near is true
    E = m.edges(); E = E[near[E].any(1)]
    for _ in range(rounds):
        t = m.N * .5
        for a, c in ((0, 1), (1, 0)): np.add.at(t, E[:, a], m.N[E[:, c]])
        m.N[near] = unit(t[near])
    return m

def lampf(P): q = P[:, :3] - LC; return np.where((abs(q @ LN) < .16) & (P[:, 2] > .3), (np.hypot((q @ LU) / LA, (q @ LV) / LB) - 1) * LA, 9.)
def flare(m):                                                      # the rolled lip round the wheel openings
    for poly in (WELLF, WELLR): push(m, lambda x, y: .008 * np.exp(-(np.clip(sdf(poly, x, y), -.01, 9) / .022) ** 2) * step((y - .15) / .2), 2, lambda P: step((P[:, 2] - .60) / .08))
    return m

def hollow(m):                                                     # the dished panel in front of the rear wheel: sharp at the back and below, runs out towards the door
    return push(m, lambda x, y: -.036 * step((-sdf(INTAKE, x, y) - .002) / .050) * step((np.interp(y, [.452, .56, .69, .755], [-.55, -.59, -.628, -.655]) - x) / .095) * step((y - .450) / .12), 2, lambda P: step((P[:, 2] - .60) / .08))

def bodywork():
    b = shell(*cage(len(XS) - 1, len(A) - 1, KK - 1, btop, bskirt), 2, "paint"); b.refine(lambda P: np.where(P[:, 2] > .6, np.minimum(abs(sdf(WELLF, P[:, 0], P[:, 1]) - .02), abs(sdf(WELLR, P[:, 0], P[:, 1]) - .02)) - .035, 9.), .014); clean = Mesh(b.P, b.N, b.T, b.S, b.U)
    lines = lambda f, *ds, size=.012: [b.cut(lambda P: f(P) + d, size=size) for d in ds]; fl = lambda P: P[:, 2] > .6
    lines(lambda P: SB(P, INTAKE, (0, 1), fl), .002, .015, .028, .041, .054, size=.010); hollow(b)
    for poly in (WELLF, WELLR): lines(lambda P: SB(P, poly, (0, 1), fl), -.008, -.018, -.030, -.045)
    flare(b); wells(b); flank = lambda P: P[:, 2] > .6; nose = lambda P: P[:, 0] > 1.55; aft = lambda P: P[:, 0] < -1.52
    seam(b, HOOD, TOPX, .0022, "seam", lambda P: P[:, 1] > .50, .014, ["paint"]); seam(b, LID, TOPX, .0022, "seam", lambda P: P[:, 1] > .70, .014, ["paint"])
    # headlamps: a bright ring, clear glass over a bright bowl
    b.cut(lambda P: lampf(P) - .0025, "seam", ["paint"], .014); b.cut(lampf, "ring", ["seam"], .012); h = b.cut(lambda P: lampf(P) + .012, "lampbox", ["ring"], .012); h = b.S == "lampbox"; cover = b.take(h); cover.S[:] = "cover"; b.pocket(h, lambda P, N: np.tile(-.050 * LN, (len(P), 1)), "housing", "housing")
    # nose: slot under the bonnet, the wide opening, the two beside it
    h = b.cut(lambda P: np.where((P[:, 0] > 1.8) & (P[:, 1] > .45), sdf(SLOT, P[:, 2], P[:, 0]), 9.), "x", ["paint"], .012); dent(b, b.S == "x", move(-.045, -.030, 0), "black", "black")
    for poly, d in ((MAIN, (-.07, 0, 0)), (FOG, (-.07, 0, -.02))): b.cut(lambda P: SB(P, poly, (2, 1), nose), "x", ["paint"], .012); b.pocket(b.S == "x", move(*d), "black", "mesh")
    b.cut(lambda P: SB(P, MARK, (0, 1), flank), "seam", ["paint"], .012); b.cut(lambda P: SB(P, MARK, (0, 1), flank) + .003, "clear", ["seam"], .012)
    # side: the shut line of the door, the hollow in front of the rear wheel with its two holes, side lines that start at the wheel openings
    seam(b, DOOR, SIDEV, .0022, "seam", flank, .014, ["paint"])
    for poly in (HOLE1, HOLE2): b.cut(lambda P: SB(P, poly, (0, 1), flank), "x", ["paint"], .012); b.pocket(b.S == "x", move(.02, 0, -.07), "dark", "dark")
    seam(b, [(1.40, .553), (1.44, .552)], SIDEV, .002, "seam", flank, .014, ["paint"])
    seam(b, path((-1.320, .636), (-1.45, .662), (-1.681, .702), n=4), SIDEV, .002, "seam", flank, .014, ["paint"]); band(b, lambda P: P[:, 1] - .661, .0025, "seam", lambda P: (P[:, 0] < -1.99) & (P[:, 2] < .43), .014, ["paint"])
    # tail: lamps, room for the exhausts
    f = lambda P: np.where((P[:, 0] < -1.6) & (P[:, 1] > .5), np.maximum(sdf(TAIL, P[:, 0], P[:, 1]), .429 + np.maximum(P[:, 1] - .66, 0) * .28 - P[:, 2]), 9.); b.cut(lambda P: f(P) - .003, "seam", ["paint"], .010); b.cut(f, "tail3", ["seam"], .010); b.cut(lambda P: np.maximum.reduce([f(P) + .011, .678 - P[:, 1], P[:, 0] + 1.775]), "tailclear", ["tail3"], .010)
    b.cut(lambda P: SB(P, EXHO, (2, 1), aft), "x", ["paint"], .012); b.pocket(b.S == "x", move(.10, 0, 0), "dark", "dark"); rear_ = lambda P: P[:, 0] < -2.0; b.cut(lambda P: SB(P, RECESS, (2, 1), rear_), "x", ["paint"], .010); b.pocket(b.S == "x", move(.022, 0, 0), "paint", "paint", soft=True)
    for a0, a1 in ((-1.948, -1.893), (-1.900, -1.842), (-1.852, -1.790), (-1.804, -1.736)): b.cut(lambda P: SB(P, [(a0, .371), (a0 + .020, .369), (a1 + .034, .258), (a1, .258)], SIDEV, lambda P: P[:, 2] > .55), "x", ["paint"], .012); b.pocket(b.S == "x", move(.02, 0, -.04), "dark", "dark")
    # unpainted lower edge
    LOWB = curve([(2.3, .148), (1.9, .150), (1.52, .150), (.80, .182), (.79, .182), (-.79, .188), (-1.50, .245), (-1.9, .262), (-2.3, .272)]); b.cut(lambda P: P[:, 1] - LOWB(P[:, 0]), "lipblack", ["paint"], .016)
    foot = lambda z: np.interp(z, [0, .21, .42, .585, .70], [.755, .742, .715, .670, .620])
    g = lambda P: np.maximum.reduce([-1.560 - P[:, 0] + .050 * (np.clip(P[:, 2], 0, .52) / .52) ** 3, P[:, 0] - foot(P[:, 2]), P[:, 2] - SIDEB(np.clip(P[:, 0], -1.52, .65)) + .022, .70 - P[:, 1]]); b.drop(b.cut(g, size=.03))
    return b.clean(), cover, clean

def glaze(m, poly, uv, ok, frame, k=1.):                                 # poly: the outer edge of the black frame
    poly = np.array(poly) * (1, k); f = lambda P: np.where(ok(P), sdf(poly, P[:, uv[0]], P[:, uv[1]] * k), 9.); m.cut(f, "gloss", ["paint"], .014); m.cut(lambda P: f(P) + frame, "window", ["gloss"], .016)
FAR = LONE = None; LINING = []; DX, DY, SEAT = -.10, .0, .36
def canopy():
    c = shell(*cage(len(CX) - 1, len(CA) - 1, 4, ctop, cskirt), 2, "paint"); smooth = Mesh(c.P, c.N, c.T, c.S, c.U)
    side_ = lambda P: P[:, 2] > .43
    glaze(c, DOORW, SIDEV, side_, .016); glaze(c, QUART, SIDEV, side_, .016); c.cut(lambda P: SB(P, PILLAR, SIDEV, side_), "post", ["paint"], .014)
    glaze(c, SCREENG, (2, 1), lambda P: P[:, 0] > np.interp(P[:, 1], [.82, 1.15, 1.3], [.40, .055, .055]), .018, 1.6); glaze(c, REARG, (2, 1), lambda P: P[:, 0] < -.80, .022, 2.6)
    seam(c, path((-.905, .486), (-.70, .506), (-.40, .516), (-.10, .514), (.078, .502), n=4), TOPX, .0020, "seam", lambda P: P[:, 1] > 1.10, .014, ["paint"])
    LINING[:] = [lining(c, lambda p: p[:, 1] > .93)]
    return c.clean(), smooth

def words(m, hit, text, slot, at, right, up, h, wide=1., way=None, shear=0, bold=.02, lift=.006, size=.022):
    P, T = lettering(text, shear, bold, 2 if h < .05 else 4) if isinstance(text, str) else text; lo, hi = P.min(0), P.max(0); P = (P - (lo + hi) / 2) / (.70 if isinstance(text, str) else 1); at, right, up = np.array(at, float), unit(np.array([right], float))[0], unit(np.array([up], float))[0]
    q = Mesh(at + (P[:, :1] * wide) * h * right + P[:, 1:] * h * up, None, T, slot); 
    if way is not None:
        way = unit(np.array([way], float))[0]; q.refine(lambda P: 0 * P[:, 0], size, rounds=5); far = [hit(p - way * .6, way) for p in q.P]; good = [i for i, f in enumerate(far) if f is not None]
        if not good: print("missed the car:", text, at); return
        G = q.P[good]; depth = np.array([np.dot(np.array(far[g]) - q.P[g], way) for g in good])
        far = [p + way * (depth[((G - p) ** 2).sum(1).argmin()] - lift) for p in q.P]
        q.P = np.array(far)
    q.N = q.normals(); m.add(q if (q.N @ np.cross(right, up)).sum() > 0 else Mesh(q.P, -q.N, q.T[:, ::-1], q.S))

def spin(c, n, prof, slot, k=40):                                  # spin (radius, along n) round the axis n through c
    n = unit(np.array([n], float))[0]; u = unit(np.cross([[0, 1, 0]], n))[0] if abs(n[1]) < .9 else np.array([0, 0, 1.]); v = np.cross(n, u); return outward(grid([[np.array(c) + x * n + r_ * (np.cos(t) * u + np.sin(t) * v) for r_, x in prof] for t in np.linspace(0, 2 * np.pi, k + 1)], slot, closed=True))

def extras(clean, roof):
    ray = finder(clean, flipz(clean)); body = finder(clean); dome = finder(roof, flipz(roof)); m, fine, one = Mesh(), Mesh(), Mesh(); hit = lambda o, d: ray(tuple(o), tuple(d)); deck = lambda x, z: ray((x, 3, max(abs(z), .002)), (0, -1, 0)); top = lambda x, z: deck(x, z)[1]
    near = lambda o, d, e: next((q for a in (0, .0004, -.0004, .0011, -.0011, .003) for q in [body(tuple(np.array(o) + a * np.array(e)), d)] if q is not None), None)
    out = lambda x, y: near((x, y, 3), (0, 0, -1), (1, 1, 0)); back_ = lambda y, z: near((-4, y, max(z, .002)), (1, 0, 0), (0, 1, -1))[0]; fore = lambda y, z: near((4, y, max(z, .002)), (-1, 0, 0), (0, 1, -1))[0]; low = lambda x, z: next(p[1] for q in np.arange(0, .3, .01) for p in [body((x, 3, max(z - q, .002)), (0, -1, 0))] if p is not None)
    # floor and the inside of the wheel openings
    m.add(facing(grid([[(x, float(LOWY(x)) + .012, w * z) for w in (0, .5, 1)] for x, z in ((2.08, .30), (1.90, .60), (1.53, .78), (1.525, .50), (.800, .50), (.79, .80), (-.785, .80), (-.795, .50), (-1.512, .50), (-1.52, .80), (-1.80, .72), (-2.10, .45))], "dark"), (0, -9, 0)))
    for poly, zi in ((WELLF, .47), (WELLR, .44)):
        cx = FX if poly is WELLF else RX; arc = [(x + .006 * np.sign(x - cx), max(y, float(LOWY(x)) + .012) + (.006 if y > .3 else 0)) for x, y in poly if y > .02]; arc.sort(key=lambda p: np.arctan2(p[1] - .1, p[0] - cx)); rows = []
        for x, y in arc: q = out(x, y); z1 = (.80 if q is None else float(q[2])) - .012; rows.append([(x, min(y, float(low(x, z)) - .012), z) for z in (z1, (z1 + .66) / 2, .66, .55, zi)])
        m.add(facing(grid(rows, "dark"), (cx, .25, .6))); m.add(facing(grid([[(p[-1][0], float(LOWY(p[-1][0])) + .010, zi), p[-1]] for p in rows], "dark"), (cx, .3, 3)))
    # wing: the blade, its ends that drop forwards, two uprights on a broad base with scoops at its ends
    Z_ = [0, .10, .20, .30, .40, .48, .534]; foil = [(0, 0), (.02, .5), (.10, .92), (.30, 1.0), (.60, .80), (.85, .42), (1, 0), (.93, -.30), (.60, -.42), (.25, -.45), (.05, -.30)]     # along the chord from the front, height
    def rib(z): u = z / .534; xf, xr = -1.800 + .025 * u ** 2, -2.138 + .038 * u ** 2; yf, yr = 1.022 - .028 * u ** 2, 1.026 - .011 * u ** 2; return [(xf + (xr - xf) * a, yf + (yr - yf) * a + h * .026, z) for a, h in foil]
    m.add(flat(facing(grid([rib(z) for z in Z_], "paint", closed=True), (-1.95, 9, 0)), 40)); r0 = rib(.534); g_ = grid([rib(z) for z in Z_], "paint", closed=True); m.T = m.T[:len(m.T) - len(g_.T)]; m.S = m.S[:len(m.T)]; m.add(flat(outward(grid([rib(z) for z in Z_], "paint", closed=True, caps=True)), 40))
    ear = [[(-2.099, 1.015, .534), (-2.083, .994, .574), (-2.058, .970, .604), (-2.027, .950, .624)], [(-2.00, 1.020, .548), (-1.985, .988, .592), (-1.960, .955, .628), (-1.930, .925, .648)], [(-1.88, 1.014, .566), (-1.862, .978, .610), (-1.84, .940, .648), (-1.815, .902, .672)], [(-1.79, .996, .590), (-1.768, .960, .628), (-1.742, .918, .664), (-1.712, .880, .688)]]
    E_ = np.array(ear); n_ = unit(np.cross(E_[-1, 0] - E_[0, 0], E_[0, -1] - E_[0, 0])[None])[0]; n_ = n_ * np.sign(n_[2]); m.add(flat(outward(grid([[tuple(p) for p in r] + [tuple(p - .016 * n_) for p in r[::-1]] for r in E_], "paint", closed=True, caps=True)), 45))
    def base(z):                                                   # section of the base at z: from its rear foot over the top to its front foot
        k = float(np.clip((z - .43) / .135, 0, 1)); s = (1 - k ** 2.2) ** .5 if k < 1 else 0.; c = np.array([-1.945, .845]); P = [(-1.90, .73), (-2.045, .728), (-2.042, .765), (-2.058, .798), (-2.090, .827), (-2.118, .845), (-2.122, .866), (-2.110, .886), (-2.070, .899), (-1.98, .911), (-1.86, .920), (-1.72, .914), (-1.70, .860)]; e_ = [(-1.92, .800), (-1.955, .800), (-1.98, .803), (-2.00, .811), (-2.015, .826), (-2.022, .840), (-2.022, .855), (-2.012, .869), (-1.98, .881), (-1.94, .885), (-1.88, .879), (-1.84, .862), (-1.84, .815)]; w = float(np.clip((z - .37) / .10, 0, 1)); w = w * w * (3 - 2 * w); return [tuple(c + (np.array(a) * (1 - w) + np.array(b) * w - c) * max(s, .02)) + (z,) for a, b in zip(P, e_)]
    m.add(flat(outward(grid([base(z) for z in (0, .10, .20, .30, .36, .40, .43, .46, .49, .515, .535, .55, .560, .565)], "paint", closed=True, caps=True)), 50))
    m.add(flat(outward(grid([[(x0 + a * hw, y, zc + b * hz) for a, b in ((-1, .3), (-.8, .8), (-.3, 1), (.4, .9), (1, 0), (.4, -.9), (-.3, -1), (-.8, -.8), (-1, -.3))] for y, x0, hw, zc, hz in path((.872, -1.985, .110, .400, .100), (.890, -1.988, .100, .412, .072), (.910, -1.992, .086, .425, .050), (.935, -1.997, .076, .435, .037), (.97, -2.00, .073, .443, .031), (1.018, -2.00, .080, .447, .034), n=3)], "paint", closed=True)), 50))
    m.add(facing(grid([[(back - .0, y, z) for z in (0, .09, .186)] for y, back in ((.850, -2.1255), (.866, -2.1265))], "tail3"), (-9, .86, 0)))
    for k in range(4): x = -2.02 + .066 * k; m.add(outward(tube([(x, .899 + .0045 * k, z) for z in (0, .17, .33)], .0125, "black", 6, squash=.6)))
    # black lip under the nose, slats in the openings
    lip = path((2.150, 0), (2.146, .12), (2.128, .26), (2.095, .38), (2.050, .48), (1.985, .585), (1.905, .670), (1.790, .755), (1.66, .815), (1.525, .848), n=3); P_ = np.array(lip); t_ = np.gradient(P_, axis=0); n2 = np.c_[t_[:, 1], -t_[:, 0]]; n2 /= np.linalg.norm(n2, axis=1)[:, None]; n2 *= np.sign(n2[:, 0].sum()); n2[0] = (1, 0)
    m.add(flat(facing(grid([[(p[0] + n[0] * d * k, y, p[1] + n[1] * d * k) for d, y in ((-.02, .160), (.006, .158), (.026, .147), (.036, .133), (.037, .118), (.028, .108), (-.05, .104))] for p, n, k in zip(P_, n2, np.interp(P_[:, 0], [1.525, 1.62, 1.90], [.25, .45, 1]))], "lipblack"), (5, .5, 3)), 50))
    ff = lambda z, y: np.array((fore(y, z), y, z))
    for y in (.205, .250, .292): fine.add(outward(tube([ff(z, y) - (.030, 0, 0) for z in np.linspace(0, .372, 7)], .0055, "black", 6)))
    for y, z1 in ((.225, .455), (.265, .47), (.305, .47)): fine.add(outward(tube([ff(z, y) - (.030, 0, .008) for z in np.linspace(z1, .70, 7)], .0055, "black", 6)))
    DR = np.array(DRL); cz, cy = DR.mean(0); m.add(facing(grid([[ff(cz + (z - cz) * k, cy + (y - cy) * k) + (h, 0, h * .5) for z, y in list(DR) + [DR[0]]] for k, h in ((1, -.028), (1, -.002), (.93, .002), (.5, .003), (.001, .003))], "clear"), (9, .4, 2)))
    for k in range(6): z = .492 + .027 * k; fine.add(cup(ff(z, .3510 + .002 * k / 5) + (.0025, 0, .001), (1, .05, .35), .0105))
    for x, y in ((2.010, .488), (1.985, .480)): fine.add(outward(tube([(x - .055 * (z / .34) ** 2 - .004, y, z) for z in np.linspace(0, .34, 7)], .0045, "black", 6)))
    # inside the headlamps
    look = unit(np.array([LN * .75 + (.60, .02, .12)]))[0]; at_ = lambda u, v, d: LC + LU * LA * u + LV * LB * v + LN * d
    c = at_(.02, -.10, -.030); fine.add(facing(spin(c, look, [(.082, -.004), (.0805, .004), (.078, .004), (.070, -.008), (.052, -.020), (.030, -.026), (.0135, -.027)], "bowl", 40), tuple(c + 5 * look))); fine.add(ball(tuple(c - .012 * look), (.0135, .0135, .0135), "lamp", n=10))
    c = at_(.05, .52, -.022); fine.add(beam(c, look, .034)); fine.add(collar(c, look, .034))
    for k in range(6): v = -.60 - .055 * k; w_ = .86 * (1 - (v / .97) ** 2) ** .5; fine.add(outward(tube([at_(u, v - .05 * (1 - (u / w_) ** 2), -.020 - .012 * (u / w_) ** 2) for u in np.linspace(-w_, w_, 7)], .0030, "steel", 5)))
    global FAR; FAR = Mesh(); el = lambda q, d: [tuple(at_(q * np.cos(t), q * np.sin(t), d)) for t in np.linspace(0, 2 * np.pi, 17)]
    FAR.add(facing(grid([el(q, -.030) for q in (.97, .55, .01)], "housing"), tuple(LC + 5 * LN))); FAR.add(facing(spin(at_(.02, -.10, -.016), look, [(.078, 0), (.0005, .001)], "bowl", 13), tuple(LC + 5 * look))); FAR.add(facing(spin(at_(.05, .52, -.012), look, [(.034, 0), (.0005, .001)], "lens", 11), tuple(LC + 5 * look)))
    # mirrors
    mc = np.array([.305, .887, .832]); rz, ry = .116, .059
    mir = lambda dx, k: [(mc[0] + dx - .10 * max(0, k * b) ** 2 * .6 * (dx + .06) / .145, mc[1] + ry * k * a, mc[2] + rz * k * b) for a, b in ((np.sign(np.sin(t)) * abs(np.sin(t)) ** .85, np.cos(t)) for t in np.linspace(0, 2 * np.pi, 28, endpoint=False))]
    m.add(outward(grid([mir(.085, .10), mir(.080, .38), mir(.062, .66), mir(.034, .88), mir(-.002, .99), mir(-.035, 1.0), mir(-.052, .95)], "paint", closed=True, caps=True))); m.add(facing(grid([[(p[0] - .0015, p[1], p[2]) for p in mir(-.052, .88) + mir(-.052, .88)[:1]], [(mc[0] - .054, mc[1], mc[2])] * 29], "mirror"), (-9, .9, .9)))
    m.add(outward(tube([(.470, .820, .655), (.42, .841, .725), (.36, .856, .765), (.31, .868, .80)], [.034, .030, .030, .036], "paint", 10)))
    # sill: a rounded step under the door
    X = np.r_[-.772, -.765, np.linspace(-.74, .74, 13), .770, .778]; k_ = lambda x: float(np.clip(min(x + .774, .780 - x) / .02, .05, 1)); on_ = lambda x, y, d: (x, y, float(out(x, y)[2]) + d)
    m.add(flat(outward(grid([[on_(x, .213 + (y - .213) * k_(x) + .018 * step((x + .1) / .9), d if d < 0 else d * k_(x)) for y, d in ((.242, -.004), (.239, .004), (.232, .0095), (.222, .0120), (.206, .0125), (.194, .0110), (.188, .006), (.186, -.004))] for x in X], "paint", closed=True, caps=True)), 45))
    # door handle
    h_ = lambda x, y, d: out(x, y) + (0, 0, d); m.add(facing(grid([[h_(-.457 + .106 * k * np.cos(t), .668 + .043 * k * np.sin(t), d) for t in np.linspace(0, 2 * np.pi, 29)] for k, d in ((1, .0006), (.90, .0040), (.001, .0040))], "paint"), (-.45, .72, 4))); m.add(outward(tube([h_(x, y, d) for x, y, d in ((-.548, .671, .010), (-.51, .672, .021), (-.43, .670, .021), (-.375, .667, .010))], [.012, .015, .014, .009], "paint", 10)))
    # exhausts
    c = np.array([-2.150, .336, .480]); T_ = np.linspace(0, 2 * np.pi, 25); ring = lambda x, r_: [(x, c[1] + r_ * np.sin(t), c[2] + r_ * np.cos(t)) for t in T_]
    m.add(facing(grid([ring(-2.05, .046), ring(-2.145, .046), ring(-2.150, .0445), ring(-2.148, .041), ring(-2.09, .040)], "exh"), (-2.1, 5, .48))); m.add(facing(grid([ring(-2.09, .0405), ring(-2.09, .001)], "dark"), (-9, .33, .48)))
    for z in (.565, .600, .635, .668): x = back_(.33, z); fine.add(blade([(x + .030, y, z) for y in (.278, .33, .383)], [(x + .085, y, z - .02) for y in (.278, .33, .383)], .004, "black"))
    xp = back_(.43, .10) + .018 - .0225 + .0; one.add(box((xp, .372, -.258), (xp + .010, .484, .258), "plate")); words(one, None, "GT 2", "ink", (xp - .0014, .428, 0), (0, 0, 1), (0, 1, 0), .070, 1.35, bold=.03, shear=.22)
    n = unit(np.array([[-.69, .72, 0]]))[0]; words(one, hit, "GT2", "script", (-2.080, float(top(-2.080, 0)), 0), (0, 0, 1), (.72, .69, 0), .030, 1.75, way=tuple(-n), bold=.03, shear=.25, lift=.003, size=.012)
    # badge on the bonnet
    p = np.array(deck(1.905, 0)); n = unit(np.array([[.70, .71, 0]]))[0]; u_ = np.array([-.71, .70, 0]); r_ = np.array([0, 0, 1.]); shield = [(-.50, .42), (-.25, .47), (0, .55), (.25, .47), (.50, .42), (.47, .10), (.36, -.22), (.18, -.42), (0, -.52), (-.18, -.42), (-.36, -.22), (-.47, .10), (-.50, .42)]
    def crest(poly, slot, h, k=1.): P = np.array(poly) * k; c = P[:-1].mean(0); at_ = lambda q: p + .052 * q[0] * r_ + .056 * q[1] * u_ + h * n; one.add(facing(grid([[at_(q) for q in P], [at_(c)] * len(P)], slot), p + 3 * n))
    crest(shield, "gold", .0045); crest([(-.42, .06), (-.42, .36), (-.06, .42), (-.06, .06), (-.42, .06)], "gold2", .0080); crest([(.42, .06), (.42, .36), (.06, .42), (.06, .06), (.42, .06)], "red", .0080); crest([(-.40, -.02), (-.06, -.02), (-.06, -.40), (-.30, -.22), (-.40, -.02)], "red", .0080); crest([(.40, -.02), (.06, -.02), (.06, -.40), (.30, -.22), (.40, -.02)], "gold2", .0080); crest([(-.15, .20), (.15, .20), (.12, -.08), (0, -.18), (-.12, -.08), (-.15, .20)], "ink", .0112)
    # wipers
    ws = lambda y, z: dome((4, y, max(abs(z), .002)), (-1, 0, 0))[0]; on = lambda pts, h: [np.array([ws(y, z) + h, y, z]) for z, y in pts]
    for z0, arm, blade_ in ((.52, (.30, .884), ((.55, .868), (.40, .877), (.20, .886), (.04, .890))), (.02, (-.24, .888), ((.01, .888), (-.15, .889), (-.35, .882), (-.52, .870)))):
        xb = .800 - .30 * z0 * z0; b0 = np.array([xb, top(xb, z0), z0]); q = on([arm], .013)[0]; one.add(outward(tube([b0 - (0, .003, 0), b0 + (0, .012, 0), b0 + (0, .020, 0)], [.014, .013, .008], "ink", 12))); one.add(outward(tube([b0 + (0, .014, 0), b0 * .6 + q * .4 + (.014, .006, 0), q], [.0070, .0060, .0040], "ink", 6))); one.add(tube(on(blade_, .007), .0050, "ink", 5))
    i, d = cabin(top); m.add(i); one.add(d); m.P[:, 2] = np.maximum(m.P[:, 2], 0); return m, fine, one

def cabin(top):
    m = Mesh()
    for q in LINING: m.add(q)
    side_y = lambda x: float(SIDEY(np.clip(x, -1.52, .65))) - .010
    rim = path((.73, 0), (.715, .20), (.67, .42), (.60, .565), (.50, .665), (.10, .680), (-.40, .660), (-.72, .640), (-.80, .62), (-.82, .50), (-.86, .44), (-.98, .43), n=3); shelf = path((-.72, .640), (-.90, .625), (-1.15, .595), (-1.35, .545), (-1.500, .470), n=3)
    m.add(tub(rim, side_y, .175)); m.add(tub(shelf, side_y, .60)); m.add(facing(grid([[(x, y, z) for x, y in ((.70, .175), (-.3, .175), (-1.0, .19))] for z in (0, .3, .62)], "dark"), (0, 2, 0)))
    m.add(facing(grid([[(x, y, min(z, w)) for x, y, w in ((-.52, .20, .62), (-.60, .55, .62), (-.80, .60, .61), (-1.05, .72, .60), (-1.20, .80, .575), (-1.35, .86, .54), (-1.52, .905, .46))] for z in (.0, .20, .40, .50, .62)], "trim"), (-.2, 3, .2))); m.add(dash(line([(0, .760), (.21, .745), (.42, .715), (.585, .670), (.68, .62)]), (0, .13, .27, .40, .52, .64), .440, .800)); m.add(box((-.45, .175, 0), (.45, .36, .085), "trim")); m.add(outward(tube([(.16, .36, .0), (.14, .47, .0)], .008, "steel2", 8))); m.add(ball((.139, .485, 0), (.020, .024, .020), "ink", n=8))
    q = seat(DX, DY, SEAT, False); q.S[q.S == "seat"] = "hide"; m.add(q); d = driver(DX, DY, -SEAT, "blue")
    for z, r_ in ((-.21, .044), (-.285, .048), (-.36, .058), (-.435, .048), (-.51, .044)):       # the five round dials
        x, y = .432, .772 + .010 * (1 - abs(z + .36) / .15); at = lambda q, h: [(x - h, y + q * np.sin(t), z + q * np.cos(t)) for t in np.linspace(0, 2 * np.pi, 25)]
        d.add(facing(grid([at(r_ + .004, -.05), at(r_ + .003, .012), at(r_ - .001, .014)], "steel2"), (-3, y, z))); d.add(facing(grid([at(r_ - .001, .012), at(.001, .012)], "ink"), (-3, y, z))); d.add(tube([(x - .0140, y, z), (x - .0140, y + .7 * r_ * np.cos(1.9 + 4 * z), z + .7 * r_ * np.sin(1.9 + 4 * z))], .0012, "white", 4))
    d.add(box((.115, 1.105, -.085), (.132, 1.150, .085), "ink")); d.add(outward(tube([(.125, 1.15, 0), (.150, 1.180, 0)], .006, "ink", 6)))
    return m, d

def wheel(R, w, hi):                                               # about the hub, outer face towards +z: five pairs of slim spokes that meet between the bolts
    rear = w > .28; n, lip, z = 72 if hi else 28, .2565, w / 2; zr = z - .008; hub = zr - (.062 if rear else .030); m = Mesh()
    m.add(lathe([(lip - .006, zr - .010), (lip + .004, zr + .004), (lip + .016, z), (R - .024, z + .001), (R - .010, z - .008), (R - .003, z - .024), (R, z - .045), (R, -z + .04), (R - .01, -z + .012), (lip, -z)] if hi else [(lip, zr), (R - .02, z), (R, z - .03), (R, -z + .02), (lip, -z)], "tyre", n))
    m.add(lathe([(lip + .002, zr - .004), (lip, zr + .002), (lip - .006, zr + .003), (lip - .014, zr - .002), (lip - .019, zr - .014), (lip - .021, zr - .040)] if hi else [(lip + .002, zr), (lip - .010, zr), (lip - .022, zr - .05), (lip - .034, -z + .06)], "rim", n)); m.add(lathe([(lip - .03, -z + .05), (.02, -z + .05)], "dark", n // 2))
    if hi: m.add(lathe([(lip - .021, zr - .040), (lip - .027, zr - .085), (lip - .036, zr - .10), (lip - .040, -z + .05)], "barrel", n))
    A0, A1 = .115, .275                                            # half the angle between the two spokes of a pair, at the hub and at the rim
    for k in range(5):
        for sg in (1, -1):
            t0 = np.pi / 2 + k * 2 * np.pi / 5; rows = []
            for r, half, th in (((.050, .0160, .030), (.075, .0150, .032), (.100, .0142, .032), (.135, .0140, .031), (.170, .0146, .029), (.200, .0160, .027), (.218, .0185, .025), (.229, .0230, .022), (.2385, .0330, .016)) if hi else ((.050, .0140, .03), (.130, .0120, .03), (.236, .0170, .02))):
                q = (r - .05) / .1865; t = t0 + sg * (A0 + (A1 - A0) * min(1, q * 1.15) ** .8); zf = hub + (zr - .010 - hub) * q ** 1.7; c, s = np.cos(t), np.sin(t); rows.append([(r * c - a * half * s, r * s + a * half * c, zf + b * th) for a, b in ((-1.15, -1), (-1, -.30), (-.72, -.05), (0, .03), (.72, -.05), (1, -.30), (1.15, -1))])
            g = grid(rows, "rim", closed=True); g = g if (g.N[:, 2] * (g.P[:, 2] - zr + .045)).sum() > 0 else Mesh(g.P, -g.N, g.T[:, ::-1], g.S); m.add(flat(g, 62))
    m.add(lathe([(.088, hub - .040), (.087, hub - .012), (.081, hub - .003), (.070, hub + .0005), (.044, hub + .001), (.040, hub - .002), (.0385, hub + .002), (.034, hub + .004), (.0005, hub + .006)] if hi else [(.080, hub - .03), (.066, hub), (.0005, hub + .004)], "rim", 40 if hi else 12)); m.add(lathe([(.0215, hub + .0062), (.0005, hub + .0070)], "gold", 20 if hi else 8))
    if hi:
        for k in range(5): t = np.pi / 2 + np.pi / 5 + k * 2 * np.pi / 5; c, s = .065 * np.cos(t), .065 * np.sin(t); m.add(facing(grid([[(c + r_ * np.cos(a), s + r_ * np.sin(a), hub + h) for a in np.linspace(0, 2 * np.pi, 13)] for r_, h in ((.0145, .0010), (.0130, .0022), (.0125, -.0005), (.0085, -.0005), (.0080, .0040), (.0005, .0040))], "nut"), (c, s, 9)))
        zb = hub + .004; Rb = .190; m.add(brake(zb + .012, R=Rb, r=.105, grooves=0)); t0 = np.pi * (not rear)
        m.add(flat(outward(grid([[(q * np.cos(t0 + t), q * np.sin(t0 + t), zb - d) for q, d in ((.100 + g, .150), (.100 + g, .070 + g), (.130, .058 + g), (.185, .058 + g), (.206 - g, .070 + g), (.206 - g, .150))] for t, g in zip((-.48, -.46, -.42, -.25, 0, .25, .42, .46, .48), (.012, .004, 0, 0, 0, 0, 0, .004, .012))], "caliper", closed=True, caps=True))))
    return m

MATS = {**PC_MATS, "paint": dict(c="#0b0b0d", r=.14, m=.0, paint=1), "gloss": dict(c="#08080a", r=.35, m=.0), "post": dict(c="#060607", r=.55, m=0), "tailclear": dict(c="#a58587", r=.12, m=.15), "plate": dict(c="#d8dadc", r=.4, m=.1), "script": dict(c="#8d9197", r=.25, m=.6), "bowl": dict(c="#c8cdd3", r=.16, m=.55), "lipblack": dict(c="#17181a", r=.55, m=.05), "red": dict(c="#8a1218", r=.4, m=0), "black": dict(c="#0e0f11", r=.5, m=.05), "seam": dict(c="#000000", r=.95, m=0), "ink": dict(c="#0c0d0f", r=.4, m=0), "ring": dict(c="#b4b8bd", r=.30, m=.45), "rim": dict(c="#c3c6ca", r=.27, m=.45), "barrel": dict(c="#74777c", r=.42, m=.4), "steel2": dict(c="#73767b", r=.3, m=.6), "hide": dict(c="#1b1c1f", r=.6, m=0), "housing": dict(c="#a0a5ab", r=.30, m=.45), "nut": dict(c="#5d6065", r=.35, m=.5), "exh": dict(c="#a9abae", r=.2, m=.6), "caliper": dict(c="#e0a012", r=.35, m=.05), "mirror": dict(c="#20242a", r=.10, m=.6), "disc": dict(c="#46494d", r=.4, m=.35), "tail3": dict(c="#a01014", r=.12, m=0), "clear": dict(c="#c3c8ce", r=.12, m=.35), "gold": dict(c="#c9973a", r=.3, m=.7), "gold2": dict(c="#e0b04c", r=.4, m=.3), "blue": dict(c="#1c3f8f", r=.35, m=0), "white": dict(c="#eceae4", r=.4, m=0)}

if __name__ == "__main__":
    glow = [[x + MOVE, y, s * z, .06, .03] for x, y, z in ((-2.10, .68, .55), (-1.95, .68, .68)) for s in (1, -1)]
    build("pc/gt2", "Porsche 911 GT2 of 2007, for a detailed view", dict(L=L, W=W, foot=.70, wsX=.60 + MOVE, glow=glow, mats=MATS), bodywork, canopy, extras, wheel,
        front=FRONT, rear=REAR, hi=(21000, 4400), lo=(5400, 1000, 2400), crease=1, move=MOVE, clear=True, far=lambda: FAR)
