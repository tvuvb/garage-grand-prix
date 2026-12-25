"""Porsche 911 of 1971, silver, for a detailed view: written to js/models/pc/p911.js.

Eleven photos of cars from 1969 to 1973 were lined up with each other (wheels, lamps, trim strips, window corners, shut lines), which gives the
position of each point in metres, to a centimetre or two. The curves below go through those points.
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

L, W, MOVE = 4.163, 1.61, 0.                                       # the middle of the car is already close to x = 0
FX, RX, FR, RR = 1.134, -1.134, .315, .315                         # axles and tyre radii
FRONT, REAR = (FX, FR, .690, .185), (RX, RR, .677, .185)           # hub x, y, z and tyre width
def line(pts): P = np.array(sorted(pts), float); return lambda q: np.interp(q, P[:, 0], P[:, 1])

# ── the body in one piece: ten columns from the middle to the widest point, then steps down to the floor. For each column: x, z, y ──
XF, XE, XN, XT = 1.30, -1.45, 1.955, -2.085
XS = [1.955, 1.925, 1.89, 1.85, 1.80, 1.74, 1.68, 1.60, 1.50, 1.38, 1.24, 1.08, .92, .74, .56, .38, .18, -.05, -.30, -.55, -.80, -1.00, -1.18, -1.32, -1.45, -1.56, -1.66, -1.76, -1.85, -1.93, -1.99, -2.03, -2.06, -2.085]
A = list(range(10)); DOWN = list(range(7)); KK = len(DOWN)
FX_ = [1.955, 1.954, 1.950, 1.943, 1.937, 1.905, 1.825, 1.735, 1.650, 1.560]; RX_ = [-2.085, -2.082, -2.072, -2.060, -2.045, -2.000, -1.915, -1.800, -1.700, -1.580]      # where each column starts and ends
at = lambda z, *rows: [(x, z, y) for x, y in rows]
COL = [at(0, (1.955, .432), (1.945, .456), (1.915, .492), (1.87, .527), (1.825, .558), (1.72, .613), (1.62, .660), (1.5, .705), (1.3, .761), (1.07, .812), (.9, .840), (.75, .858), (.6, .872), (.3, .880), (-.6, .880), (-1.0, .905), (-1.3, .952), (-1.46, .950), (-1.56, .915), (-1.66, .875), (-1.82, .797), (-1.95, .722), (-2.036, .653), (-2.07, .616), (-2.085, .585)),
    at(.13, (1.954, .432), (1.943, .455), (1.913, .490), (1.87, .524), (1.82, .557), (1.72, .610), (1.62, .657), (1.5, .702), (1.3, .757), (1.07, .809), (.9, .836), (.75, .854), (.6, .869), (.3, .877), (-.6, .877), (-1.0, .902), (-1.3, .950), (-1.46, .948), (-1.56, .912), (-1.66, .871), (-1.82, .792), (-1.95, .717), (-2.03, .652), (-2.066, .615), (-2.082, .585)),
    at(.25, (1.950, .432), (1.940, .453), (1.910, .487), (1.86, .524), (1.80, .558), (1.70, .605), (1.60, .650), (1.5, .688), (1.3, .744), (1.07, .799), (.9, .827), (.75, .845), (.6, .861), (.3, .867), (-.6, .867), (-1.0, .896), (-1.3, .946), (-1.46, .944), (-1.56, .905), (-1.66, .862), (-1.82, .778), (-1.95, .702), (-2.02, .646), (-2.055, .612), (-2.072, .585)),
    at(.34, (1.943, .432), (1.934, .452), (1.905, .483), (1.86, .517), (1.80, .549), (1.70, .594), (1.60, .636), (1.5, .674), (1.3, .732), (1.07, .787), (.9, .816), (.75, .837), (.6, .854), (.3, .856), (-.6, .856), (-1.0, .888), (-1.3, .940), (-1.45, .940), (-1.56, .898), (-1.66, .853), (-1.82, .763), (-1.95, .684), (-2.01, .636), (-2.045, .608), (-2.060, .585)),
    [(1.937, .390, .432), (1.928, .391, .452), (1.90, .394, .480), (1.85, .400, .512), (1.75, .405, .563), (1.62, .418, .617), (1.5, .432, .660), (1.3, .462, .722), (1.07, .505, .777), (.92, .530, .801), (.7, .570, .832), (.5, .600, .846), (.2, .600, .840), (-.6, .590, .840), (-.9, .540, .865), (-1.2, .490, .915), (-1.42, .435, .936), (-1.5, .430, .914), (-1.563, .430, .888), (-1.65, .430, .845), (-1.741, .430, .793), (-1.85, .430, .725), (-1.95, .430, .658), (-2.02, .430, .605), (-2.045, .430, .585)],
    [(1.905, .480, .432), (1.89, .484, .462), (1.86, .495, .496), (1.80, .502, .535), (1.755, .507, .585), (1.715, .512, .640), (1.675, .515, .685), (1.62, .517, .712), (1.5, .527, .737), (1.3, .545, .772), (1.07, .575, .803), (.92, .590, .818), (.7, .615, .838), (.5, .630, .846), (.2, .632, .840), (-.6, .622, .840), (-.9, .590, .858), (-1.2, .560, .895), (-1.4, .530, .905), (-1.5, .530, .876), (-1.6, .530, .833), (-1.74, .530, .757), (-1.85, .530, .688), (-1.93, .530, .632), (-2.000, .530, .585)],
    [(1.825, .610, .432), (1.805, .610, .485), (1.785, .610, .520), (1.760, .610, .570), (1.718, .611, .660), (1.684, .612, .735), (1.655, .613, .764), (1.62, .613, .776), (1.5, .617, .790), (1.3, .628, .813), (1.07, .640, .827), (.92, .645, .833), (.7, .655, .842), (.5, .660, .846), (.2, .662, .840), (-.6, .655, .838), (-.9, .642, .846), (-1.2, .628, .864), (-1.4, .615, .848), (-1.5, .612, .822), (-1.6, .610, .783), (-1.74, .608, .706), (-1.83, .610, .643), (-1.915, .610, .585)],
    [(1.735, .685, .432), (1.728, .687, .500), (1.712, .690, .585), (1.690, .693, .665), (1.665, .696, .712), (1.625, .698, .738), (1.5, .702, .762), (1.3, .705, .785), (1.07, .710, .798), (.92, .708, .804), (.7, .704, .810), (.5, .702, .812), (.2, .704, .808), (-.6, .702, .806), (-.9, .702, .804), (-1.2, .700, .800), (-1.4, .695, .770), (-1.5, .692, .741), (-1.6, .690, .701), (-1.70, .687, .646), (-1.800, .686, .580)],
    [(1.650, .736, .432), (1.642, .738, .510), (1.625, .741, .590), (1.58, .746, .648), (1.47, .756, .686), (1.3, .766, .708), (1.07, .773, .725), (.92, .767, .732), (.7, .756, .742), (.5, .752, .746), (.2, .753, .742), (-.6, .752, .738), (-.9, .758, .728), (-1.2, .764, .711), (-1.4, .757, .680), (-1.5, .748, .650), (-1.6, .736, .610), (-1.700, .724, .560)],
    [(1.560, .766, .432), (1.50, .773, .480), (1.42, .781, .530), (1.3, .792, .560), (1.13, .799, .575), (.92, .794, .580), (.7, .786, .580), (.5, .783, .580), (.2, .782, .578), (-.6, .784, .572), (-.9, .793, .568), (-1.13, .801, .560), (-1.3, .793, .548), (-1.45, .776, .528), (-1.580, .755, .500)]]
CZ, CY = [[curve(sorted((r[0], r[q]) for r in rows)) for rows in COL] for q in (1, 2)]
def ends(x): return float(np.clip((x - XF) / (XN - XF), 0, 1)), float(np.clip((XE - x) / (XE - XT), 0, 1))
def btop(i, j):
    x = XS[i]; u, v = ends(x); x = XF + (FX_[j] - XF) * u if u else XE + (RX_[j] - XE) * v if v else x; return x, float(CY[j](x)), float(CZ[j](x))
# down the nose and down the tail, for each column: how far x moves, y, and how much z changes. The bumpers are separate and cover the lower part
TIPX = np.array([(0, -.010, -.030, -.036, -.045, -.070, -.120)] * 6 + [(0, -.008, -.026, -.030, -.040, -.060, -.100), (0, -.006, -.020, -.024, -.032, -.050, -.080), (0, -.004, -.012, -.016, -.022, -.034, -.055), (0, -.002, -.005, -.008, -.012, -.018, -.030)])
TIPY = np.array([(.432, .420, .390, .350, .310, .270, .240)] * 10)
TIPZ = np.array([(1, .995, .985, .975, .96, .93, .88)] * 10)
ENDX = np.array([(0, .012, .034, .040, .045, .055, .080)] * 4 + [(0, .006, .012, .030, .040, .055, .080), (0, .000, .002, .030, .045, .060, .090), (0, -.002, .000, .026, .040, .055, .080), (0, -.002, .000, .022, .034, .046, .066), (0, -.001, .000, .014, .024, .034, .050), (0, 0, .001, .006, .012, .018, .030)])
ENDY = np.array([(.585, .550, .500, .460, .400, .340, .300)] * 7 + [(.580, .548, .500, .460, .400, .340, .300), (.560, .535, .495, .458, .400, .340, .300), (.500, .480, .460, .435, .390, .340, .300)])
ENDZ = np.array([(1, 1, 1, .99, .98, .96, .92)] * 6 + [(1, 1.004, 1.006, .975, .96, .94, .90)] * 2 + [(1, 1.004, 1.005, .98, .965, .945, .90), (1, 1.0, .998, .985, .97, .945, .90)])
LOWY = curve([(1.7, .240), (1.45, .228), (1.2, .212), (.8, .205), (.3, .203), (-.3, .205), (-.8, .212), (-1.2, .235), (-1.57, .280), (-1.9, .300)])
SKZ = [1, 1.002, 1.002, .998, .990, .976, .940]; SKD = [0, .20, .40, .58, .76, .92, 1]
def bskirt(i, j, k):
    x, y, z = btop(i, j); u, v = ends(XS[i]); low = float(LOWY(x)); X, Y, Z = x, y + (low - y) * SKD[k], z * SKZ[k]
    if u: w = u ** 1.6; X += TIPX[j, k] * w ** 1.5; Y += (y + (TIPY[j, k] - TIPY[j, 0]) * (y - TIPY[j, 6]) / (TIPY[j, 0] - TIPY[j, 6]) - Y) * w; Z += (z * TIPZ[j, k] - Z) * w
    if v: w = v ** 1.2; X += ENDX[j, k] * w ** 1.6; Y += (y + (ENDY[j, k] - ENDY[j, 0]) * (y - ENDY[j, 6]) / (ENDY[j, 0] - ENDY[j, 6]) - Y) * w; Z += (z * ENDZ[j, k] - Z) * w
    return float(X), float(Y), float(Z)


LC = np.array([1.716, .650, .621]); LN = unit(np.array([[1, .49, -.05]]))[0]; LU = unit(np.cross([[0, 1, 0]], LN))[0]; LV = np.cross(LN, LU)      # headlamp: middle, direction, two directions across it
# ── the cabin on top: a dome that comes down to the windscreen foot, the sides and the foot of the rear window ──
CA = [0, .3, .6, .83, 1]                                           # for each row: x in the middle, how far the row bends, half width, height, fall towards the edge and how late it comes
ROOF = [(.088, .010, 2, .518, 1.259, .050, 2.6), (-.04, 0, 2, .521, 1.281, .076, 2.7), (-.22, 0, 2, .523, 1.291, .088, 2.8), (-.44, 0, 2, .518, 1.286, .092, 2.8), (-.65, 0, 2, .506, 1.268, .096, 2.7), (-.82, 0, 2, .488, 1.236, .086, 2.6), (-.905, .015, 2, .472, 1.208, .060, 2.5)]
CX = [r[0] for r in ROOF]
BASE = [curve([(0, .545), (.3, .525), (.6, .455), (.83, .365), (1, .285)]), curve([(0, .870), (.3, .864), (.6, .852), (.83, .842), (1, .838)]), curve([(0, 0), (.3, .200), (.6, .402), (.83, .557), (1, .675)])]
BACK = [curve([(0, -1.475), (.3, -1.472), (.6, -1.462), (.83, -1.445), (1, -1.410)]), curve([(0, .944), (.3, .942), (.6, .936), (.83, .930), (1, .918)]), curve([(0, 0), (.3, .150), (.6, .300), (.83, .415), (1, .500)])]
FOOT = [.285, .06, -.18, -.46, -.78, -1.12, -1.410]
SIDEB = curve([(.285, .675), (.08, .677), (-.2, .675), (-.53, .660), (-.9, .625), (-1.18, .585), (-1.41, .500)])
SIDEY = curve([(.285, .838), (0, .838), (-.53, .838), (-.9, .848), (-1.18, .870), (-1.41, .925)])
def ctop(i, j): a = CA[j]; x, bend, p, h, y, fall, q = ROOF[i]; return x + bend * a ** p, y - fall * a ** q, a * h
def cskirt(i, j, k):
    x, y, z = ctop(i, j); t = [0, .1, .4, .7, 1][k]; a = CA[j]; I = len(CX) - 1
    if i == 0 and j < len(CA): bx, by, bz = (f(a) for f in BASE); b = .018
    elif i == I: bx, by, bz = (f(a) for f in BACK); b = .030 - .014 * a
    else: bx = FOOT[i]; by, bz = SIDEY(bx), SIDEB(bx); b = .014
    s = np.sin(np.pi * t); n = np.array([(bx - x) * (i in (0, I)), bz - z]); n = n / max(np.hypot(*n), 1e-6); return x + (bx - x) * t + n[0] * b * s * .7, y + (by - y) * t + b * s * .6, z + (bz - z) * t + n[1] * b * s

sharp = lambda *p: [q for q in p for _ in (0, 1)]
WELLF = smooth_loop([(.752, .0), (.752, .0), (.752, .27), (.777, .412), (.830, .520), (.905, .594), (1.016, .635), (1.130, .647), (1.245, .638), (1.345, .600), (1.410, .535), (1.455, .455), (1.478, .390), (1.490, .30), (1.490, .0), (1.490, .0)], 4)
WELLR = smooth_loop([(-1.480, .0), (-1.480, .0), (-1.475, .30), (-1.455, .400), (-1.430, .466), (-1.385, .547), (-1.300, .600), (-1.188, .622), (-1.060, .622), (-.950, .590), (-.860, .520), (-.795, .435), (-.755, .327), (-.742, .25), (-.740, .0), (-.740, .0)], 4)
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
DOORW = smooth_loop(sharp((-.536, .838)) + [(-.21, .843), (.08, .844)] + sharp((.306, .846)) + [(.213, .970), (.143, 1.042), (.065, 1.125), (.005, 1.160), (-.06, 1.172), (-.28, 1.170), (-.51, 1.152)] + sharp((-.654, 1.136)) + [(-.595, .995)], 3)
QUART = smooth_loop(sharp((-.588, .840)) + [(-.630, .970)] + sharp((-.684, 1.122)) + [(-.815, 1.093), (-.975, 1.037), (-1.115, .966), (-1.182, .918), (-1.190, .898), (-1.175, .880), (-1.10, .862), (-.97, .848), (-.78, .841)], 3)
SCREENG = mirror([(0, 1.248), (.20, 1.244), (.36, 1.236), (.45, 1.220), (.498, 1.198), (.530, 1.165), (.550, 1.120), (.588, 1.050), (.616, .980), (.642, .900), (.662, .858), (.652, .844), (.62, .844), (.455, .851), (.25, .867), (0, .875)])
REARG = mirror([(0, 1.208), (.19, 1.205), (.34, 1.192), (.43, 1.173), (.476, 1.155), (.488, 1.130), (.491, 1.08), (.490, 1.01), (.481, .956), (.462, .941), (.40, .942), (.25, .951), (0, .957)])
DOOR = path((-.548, .836), (-.586, .800), (-.577, .745), (-.550, .645), (-.505, .540), (-.462, .437), (-.415, .357), (-.350, .314), (-.300, .306), (0, .305), (.40, .304), (.590, .303), (.598, .312), (.601, .37), (.609, .52), (.608, .70), (.588, .758), (.550, .796), (.47, .812), (.33, .834), n=4)
HOOD = path((.30, .672), (.365, .630), (.50, .611), (.71, .583), (.925, .546), (1.07, .525), (1.275, .493), (1.56, .447), (1.74, .415), (1.83, .405), (1.89, .398), (1.937, .389), n=4)
LID = path((-1.512, -.02), (-1.512, 0), (-1.509, .20), (-1.500, .36), (-1.496, .44), (-1.506, .492), (-1.65, .479), (-1.80, .460), (-1.94, .444), (-2.03, .430), (-2.046, .427), n=4)
GRILLE = mirror([(0, -1.566), (.20, -1.562), (.36, -1.552), (.42, -1.556), (.445, -1.580), (.447, -1.65), (.437, -1.72), (.420, -1.744), (.33, -1.757), (.15, -1.772), (0, -1.776)])      # (z, x)
SLOT = [(.244, .758), (.262, .737), (.15, .736), (0, .736)]; SLOT = [(0, .762), (.15, .762)] + SLOT; SLOT = SLOT + [(-a, b) for a, b in SLOT[-2:0:-1]]      # (z, x)
FLASH = [(.390, .430), (.391, .492), (.55, .493), (.70, .493), (.742, .490), (.752, .431), (.60, .426)]      # front lamps with the grille beside them, (z, y)
GRID = [(.396, .4345), (.396, .4875), (.522, .4880), (.522, .4335)]
TAIL = [(.431, .496), (.431, .581), (.55, .580), (.676, .573), (.692, .486), (.56, .487)]

def relax(b, amount, rounds):                                      # evens out the surface where amount(P) > 0
    E = b.edges(); w = amount(b.P); n = len(b.P); near = (w[E] > 0).any(1); E = E[near]; hit = w > 0
    for k_ in range(rounds):
        t = np.zeros((n, 3)); k = np.zeros(n)
        for a, c in ((0, 1), (1, 0)): np.add.at(t, E[:, a], b.P[E[:, c]]); np.add.at(k, E[:, a], 1)
        q = np.flatnonzero(hit & (k > 0)); b.P[q] += (t[q] / k[q][:, None] - b.P[q]) * ((-.53 if k_ % 2 else .5) * w[q])[:, None]
    N = b.normals(); b.N[hit] = unit(b.N[hit] * (1 - np.minimum(1, 4 * w[hit]))[:, None] + N[hit] * np.minimum(1, 4 * w[hit])[:, None]); return b

def crease(m):                                                     # the middle of the bonnet dips a little towards the air slot
    f = lambda x, z: -.017 * step((1.42 - x) / .62) * step((np.interp(x, [.74, 1.42], [.252, .222]) - abs(z)) / .020) * (x > .742); x, z = m.P[:, 0], m.P[:, 2]; e = .003; h = m.P[:, 1] > .55
    gx, gz = (f(x + e, z) - f(x - e, z)) / 2 / e * (x > .75), (f(x, z + e) - f(x, z - e)) / 2 / e; m.P[:, 1] += f(x, z) * h; m.N = unit(m.N - np.c_[gx, 0 * gx, gz] * (np.maximum(m.N[:, 1], 0) * h)[:, None]); return m

def push(m, f, d, where):                                          # moves the surface by f(x, y) along d (an axis) and turns the normals with it
    x, y = m.P[:, 0].copy(), m.P[:, 1].copy(); e = .002; w = where(m.P); gx, gy = (f(x + e, y) - f(x - e, y)) / 2 / e, (f(x, y + e) - f(x, y - e)) / 2 / e; m.P[:, d] += f(x, y) * w; m.N = unit(m.N - np.c_[gx, gy, 0 * gx] * (np.maximum(m.N[:, 2], 0) * w)[:, None]); return m
def flare(m):                                                      # the rolled lip round the wheel openings; behind the bumpers the body steps in
    for poly, sg in ((WELLF, 1), (WELLR, -1)):
        push(m, lambda x, y: .009 * np.exp(-(np.clip(sdf(poly, x, y), -.01, 9) / .026) ** 2) * step((y - .33) / .12) * (1 - step((sg * x - 1.36) / .06) * step((.56 - y) / .08)), 2, lambda P: step((P[:, 2] - .60) / .08))
    for x0, y0, sg in ((1.40, .417, 1), (-1.38, .476, -1)): push(m, lambda x, y: -.040 * step((sg * x - sg * x0) / .05) * step((y0 + .012 - y) / .030), 2, lambda P: step((P[:, 2] - .60) / .08))
    return m
def calm(m, near, rounds):                                         # evens out the shading where near is true
    E = m.edges(); E = E[near[E].any(1)]
    for _ in range(rounds):
        t = m.N * .5
        for a, c in ((0, 1), (1, 0)): np.add.at(t, E[:, a], m.N[E[:, c]])
        m.N[near] = unit(t[near])
    return m
def reach(m):                                                      # the wing swells out to the rim of the headlamp ring
    a = unit(np.array([[1, -.12, -.02]]))[0]; q = m.P[:, :3] - LC + .012 * LN; s = (q @ LN) / float(a @ LN); o = q - s[:, None] * a; rad = np.linalg.norm(o, axis=1); d = .1245 - .055 * np.clip((-s - .03) / .30, 0, 1) ** 1.3 - rad; k = .012; g = np.where(d > k, d, np.where(d < -k, 0, (d + k) ** 2 / 4 / k)); w = step((-s - .004) / .016) * (1 - step((-s - .08) / .17)) * (rad > .03) * (m.P[:, 2] > .3) * (s < 0)
    m.P[:, :3] += (g * w / np.maximum(rad, .03))[:, None] * o; near = (rad < .155) & (s > -.17) & (s < .05) & (m.P[:, 2] > .3); N = m.normals(); f_ = near & (g * w > .0004); m.N[f_] = N[f_]; return calm(m, near, 8)
def behind(m):                                                     # whatever would show through the headlamp glass goes back behind it
    q = m.P[:, :3] - LC; h = q @ LN; rad = np.linalg.norm(q - h[:, None] * LN, axis=1); m.P[:, :3] -= (np.maximum(h + .016 - 90 * np.maximum(rad - .130, 0) ** 2, 0) * (rad < .150) * (m.P[:, 2] > .3))[:, None] * LN; return m

def bodywork():
    b = shell(*cage(len(XS) - 1, len(A) - 1, KK - 1, btop, bskirt), 2, "paint"); b.refine(lambda P: np.where(P[:, 2] > .3, np.linalg.norm(P[:, :3] - LC + .05 * LN, axis=1) - .20, 9.), .016); b.refine(lambda P: np.where(P[:, 2] > .3, abs(np.linalg.norm(P[:, :3] - LC + ((P[:, :3] - LC) @ -LN)[:, None] * LN, axis=1) - .130) - .022 + 9 * (abs((P[:, :3] - LC) @ LN) > .09), 9.), .009); reach(b); behind(b); b.refine(lambda P: np.where((P[:, 1] > .55) & (P[:, 0] > .70) & (P[:, 0] < 1.45), abs(abs(P[:, 2]) - np.interp(P[:, 0], [.74, 1.42], [.242, .212])) - .02, 9.), .012); cr = lambda P: np.where((P[:, 1] > .55) & (abs(P[:, 2]) < .27), P[:, 0] - .742, 9.); b.cut(cr, size=.016); b.refine(lambda P: np.where(P[:, 2] > .6, np.minimum(abs(sdf(WELLF, P[:, 0], P[:, 1]) - .02), abs(sdf(WELLR, P[:, 0], P[:, 1]) - .02)) - .035, 9.), .014); crease(b); clean = Mesh(b.P, b.N, b.T, b.S, b.U)
    flare(b); wells(b); flank = lambda P: P[:, 2] > .6
    seam(b, HOOD, TOPX, .0024, "seam", lambda P: P[:, 1] > .430, .014, ["paint"])
    seam(b, LID, TOPX, .0024, "seam", lambda P: (P[:, 1] > .575) & (P[:, 0] < -1.4), .014, ["paint"])
    h = b.cut(lambda P: np.where((P[:, 0] < -1.4) & (P[:, 1] > .7), sdf(GRILLE, P[:, 2], P[:, 0]), 9.), "black", ["paint"], .014); dent(b, h, move(.010, -.022, 0), "black", "black")
    h = b.cut(lambda P: np.where((P[:, 0] > .5) & (P[:, 1] > .7), sdf(SLOT, P[:, 2], P[:, 0]), 9.), "black", ["paint"], .012)
    front_ = lambda P: (P[:, 0] > 1.55) & (P[:, 2] > .3); rear_ = lambda P: (P[:, 0] < -1.72) & (P[:, 2] > .3)
    b.cut(lambda P: SB(P, FLASH, (2, 1), front_), "chrome", ["paint"], .012); b.cut(lambda P: SB(P, GRID, (2, 1), front_), "black", ["chrome"], .012); b.cut(lambda P: SB(P, TAIL, (2, 1), rear_), "chrome", ["paint"], .012)
    band(b, lambda P: P[:, 1] - .584, .0028, "seam", lambda P: (P[:, 0] < -1.99) & (P[:, 2] < .43), .014, ["paint"])
    seam(b, DOOR, SIDEV, .0022, "seam", flank, .014, ["paint"])
    foot = lambda z: np.interp(z, [0, .20, .40, .555, .66], [.530, .510, .440, .350, .270])
    g = lambda P: np.maximum.reduce([-1.435 - P[:, 0] + .050 * (np.clip(P[:, 2], 0, .5) / .5) ** 3, P[:, 0] - foot(P[:, 2]), P[:, 2] - SIDEB(np.clip(P[:, 0], -1.41, .285)) + .022, .70 - P[:, 1]]); b.drop(b.cut(g, size=.03))
    return b.clean(), Mesh(), clean

def glaze(m, poly, uv, ok, frame, k=1.):                                 # poly: the outer edge of the chrome frame
    poly = np.array(poly) * (1, k); f = lambda P: np.where(ok(P), sdf(poly, P[:, uv[0]], P[:, uv[1]] * k), 9.); m.cut(lambda P: f(P) - .0028, "seam", ["paint"], .014); m.cut(f, "bright", ["seam"], .014); m.cut(lambda P: f(P) + frame, "gloss", ["bright"], .014); m.cut(lambda P: f(P) + frame + .006, "window", ["gloss"], .018)
FAR = LONE = None; LINING = []; DX, DY, SEAT = -.36, .030, .33
def canopy():
    c = shell(*cage(len(CX) - 1, len(CA) - 1, 4, ctop, cskirt), 2, "paint"); smooth = Mesh(c.P, c.N, c.T, c.S, c.U)
    side_ = lambda P: P[:, 2] > .43
    glaze(c, DOORW, SIDEV, side_, .013); glaze(c, QUART, SIDEV, side_, .013)
    glaze(c, SCREENG, (2, 1), lambda P: P[:, 0] > np.interp(P[:, 1], [.84, 1.17, 1.3], [.22, .06, .06]), .015, 1.5); glaze(c, REARG, (2, 1), lambda P: P[:, 0] < -.80, .015, 2.3)
    LINING[:] = [lining(c, lambda p: p[:, 1] > .92)]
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
def sweep(plan, prof, slot, ends_=True):                           # a profile of (out, y) carried along a path of (x, z); out is measured away from the car
    P = np.array(plan, float); t = unit(np.c_[np.gradient(P[:, 0]), 0 * P[:, 0], np.gradient(P[:, 1])]); n = np.c_[t[:, 2], 0 * P[:, 0], -t[:, 0]]; n = n * np.sign((n[:, 0] * (P[:, 0] - np.sign(P[:, 0].mean()) * 1.3) + n[:, 2] * P[:, 1]).sum())
    n[-1] = (np.sign(P[0, 0]), 0, 0) if P[-1, 1] < .01 else n[-1]; k = np.linspace(0, 1, len(P)); f = prof if callable(prof) else (lambda u: prof); return grid([[(p[0] + q[0] * d, y, p[1] + q[2] * d) for d, y in f(u)] for p, q, u in zip(P, n, k)], slot, closed=False)
def solid(g, away): return facing(g, away)
FBUMP = path((1.462, .750), (1.55, .762), (1.65, .768), (1.75, .752), (1.83, .705), (1.885, .632), (1.925, .535), (1.952, .420), (1.965, .30), (1.972, .15), (1.975, 0), n=5)
RBUMP = path((-1.452, .742), (-1.55, .733), (-1.65, .716), (-1.76, .690), (-1.86, .652), (-1.94, .603), (-2.00, .540), (-2.035, .470), (-2.047, .420), (-2.050, .385), n=5)

def extras(clean, roof):
    ray = finder(clean, flipz(clean)); body = finder(clean); dome = finder(roof, flipz(roof)); m, fine, one = Mesh(), Mesh(), Mesh(); hit = lambda o, d: ray(tuple(o), tuple(d)); deck = lambda x, z: ray((x, 3, max(abs(z), .002)), (0, -1, 0)); top = lambda x, z: deck(x, z)[1]
    near = lambda o, d, e: next((q for a in (0, .0004, -.0004, .0011, -.0011, .003) for q in [body(tuple(np.array(o) + a * np.array(e)), d)] if q is not None), None)
    out = lambda x, y: near((x, y, 3), (0, 0, -1), (1, 1, 0)); back_ = lambda y, z: near((-4, y, max(z, .002)), (1, 0, 0), (0, 1, -1))[0]; fore = lambda y, z: near((4, y, max(z, .002)), (-1, 0, 0), (0, 1, -1))[0]; low = lambda x, z: next(p[1] for q in np.arange(0, .3, .01) for p in [body((x, 3, max(z - q, .002)), (0, -1, 0))] if p is not None)
    # floor and the inside of the wheel openings
    m.add(facing(grid([[(x, float(LOWY(x)) + .020, w * z) for w in (0, .5, 1)] for x, z in ((1.84, .40), (1.70, .50), (1.50, .60), (1.495, .45), (.752, .45), (.74, .70), (-.735, .70), (-.742, .45), (-1.48, .45), (-1.485, .60), (-1.75, .55), (-1.96, .40))], "dark"), (0, -9, 0)))
    for poly, zi in ((WELLF, .47), (WELLR, .44)):
        cx = FX if poly is WELLF else RX; arc = [(x + .008 * np.sign(x - cx), max(y, float(LOWY(x)) + .016) + (.006 if y > .3 else 0)) for x, y in poly if y > .02]; arc.sort(key=lambda p: np.arctan2(p[1] - .1, p[0] - cx)); rows = []
        for x, y in arc: q = out(x, y); z1 = (.72 if q is None else float(q[2])) - .010; rows.append([(x, min(y, float(low(x, z)) - .012), z) for z in (z1, (z1 + .62) / 2, .62, .54, zi)])
        m.add(facing(grid(rows, "dark"), (cx, .25, .6))); m.add(facing(grid([[(p[-1][0], float(LOWY(p[-1][0])) + .016, zi), p[-1]] for p in rows], "dark"), (cx, .3, 3)))
    # bumpers: painted, with a rubber strip in a bright frame, and two guards at each end
    fp = [(-.060, .4270), (-.034, .4285), (-.012, .4285), (-.003, .425), (0, .414), (0, .335), (-.003, .318), (-.014, .285), (-.034, .250), (-.055, .230), (-.110, .224)]; m.add(flat(solid(sweep(FBUMP, fp, "paint"), (3, .4, 3)), 42)); m.add(solid(sweep(FBUMP, [(-.060, .4320), (-.030, .4300)], "seam"), (2, 3, .5)))
    def rp(u): lo = .262 + .058 * min(1, u * 1.6); return [(-.060, .4750), (-.030, .4765), (-.010, .4765), (-.002, .472), (0, .460), (0, .385), (-.005, lo + .062), (-.016, lo + .032), (-.040, lo + .008), (-.110, lo)]
    m.add(flat(solid(sweep(RBUMP, rp, "paint"), (-3, .4, 3)), 42)); m.add(solid(sweep(RBUMP, [(-.060, .4800), (-.028, .4780)], "seam"), (-2, 3, .5)))
    def strip(plan, y, a, b_):                                     # rounded at the open end
        P = np.array(plan); s = np.r_[0, np.cumsum(np.hypot(*np.diff(P, axis=0).T))]; q = np.r_[a + np.array([0, .003, .008, .014, .021]), np.linspace(a + .05, b_, 22)]; P = np.c_[np.interp(q, s, P[:, 0]), np.interp(q, s, P[:, 1])]; K = [.05, .50, .78, .93, 1] + [1] * 22; w = np.sign(P[0, 0]); far_ = (3 * w, .4, 3)
        for slot, h, d in (("bright", .0285, .0060), ("rubber", .0205, .0125)): m.add(flat(solid(sweep(P, lambda u: [(-.004, y + h * K[round(u * 26)]), (d * .75, y + h * K[round(u * 26)]), (d, y + .82 * h * K[round(u * 26)]), (d, y - .82 * h * K[round(u * 26)]), (d * .75, y - h * K[round(u * 26)]), (-.004, y - h * K[round(u * 26)])], slot), far_), 50))
    length = lambda plan: float(np.hypot(*np.diff(np.array(plan), axis=0).T).sum()); strip(FBUMP, .372, .022, length(FBUMP)); strip(RBUMP, .422, .030, length(RBUMP))
    def guard(rows, zc, half, sg):                                  # rows of (y, how far it stands out, width)
        rows = path(*rows, n=3); a_ = (-1.01, -1, -.93, -.8, -.6, -.3, 0, .3, .6, .8, .93, 1, 1.01); g = [[(x - sg * .050 * k * abs(a) ** 3.2 - (sg * .075 * k ** 2 if abs(a) > 1 else 0), y, zc + half * k * np.clip(a, -1, 1)) for a in a_] for y, x, k in rows]; m.add(outward(grid(g, "chrome", closed=True, caps=True)))
        b_ = (-.80, -.78, -.70, -.4, 0, .4, .70, .78, .80); g = [[(x + sg * ((.0005 if abs(a) > .79 else .007 if abs(a) > .75 else .010) if 0 < i < len(rows) - 1 else -.002) - sg * .050 * k * abs(a) ** 3.2, y, zc + half * k * a) for a in b_] for i, (y, x, k) in enumerate(rows[3:-4])]; m.add(flat(facing(grid(g, "rubber"), (9 * sg, .4, zc)), 50))
    guard([(.246, 1.950, .60), (.252, 1.975, .88), (.275, 1.996, .98), (.33, 2.010, 1), (.40, 2.012, 1), (.445, 2.004, .97), (.474, 1.986, .88), (.489, 1.955, .62)], .338, .036, 1)
    guard([(.330, -2.050, .60), (.336, -2.074, .88), (.36, -2.092, .98), (.42, -2.104, 1), (.51, -2.106, 1), (.565, -2.100, .97), (.594, -2.084, .88), (.606, -2.056, .62)], .388, .036, -1)
    # headlamps
    m.add(spin(LC, LN, [(.118, -.050), (.1262, -.020), (.1270, -.004), (.1245, .006), (.117, .013), (.107, .018), (.099, .019), (.0955, .015), (.0945, .006)], "chrome", 48))
    back = unit(np.array([[-1, .12, .02]]))[0]; T_ = np.linspace(0, 2 * np.pi, 49); m.add(outward(grid([[LC - .016 * LN + s * back + .1235 * k * (np.cos(t) * LU + np.sin(t) * LV) for s, k in ((0, 1), (.006, 1), (.03, .985), (.09, .95), (.20, .86))] for t in T_], "paint", closed=True)))
    c0, rows = LC + .007 * LN, []
    for k in range(33):                                            # fluted glass
        u = np.sin((k / 32 - .5) * np.pi) * .9985; h = (1 - u * u) ** .5; rows.append([c0 + (.026 * np.clip(1 - u * u - (v * h) ** 2, 0, 1) ** .8 + .0012 * (k % 2)) * LN + .0935 * v * h * LV + .0935 * u * LU for v in np.linspace(-1, 1, 7)])
    m.add(facing(grid(rows, "lens"), c0 + 3 * LN))
    ff = lambda z, y: (fore(y, z), y, z); aft = lambda z, y: (back_(y, z), y, z)
    def lens(on, sx, z0, z1, y0, y1, slot, h=.010):                 # a lens that follows the car round its corner: z0, z1 its ends, each (bottom, top); y0(z), y1(z) its edges
        U = [0, .012, .05] + list(np.linspace(.12, .88, 7)) + [.95, .988, 1]; V = [0, .05, .18, .5, .82, .95, 1]; g = []
        for a, u in enumerate(U):
            row = []
            for c, v in enumerate(V):
                z = (z0[0] + (z1[0] - z0[0]) * u) * (1 - v) + (z0[1] + (z1[1] - z0[1]) * u) * v; y = y0(z) + (y1(z) - y0(z)) * v; p, p1, p2 = (np.array(on(z + e, y)) for e in (0, .006, -.006)); t = p1 - p2; n = unit(np.array([[t[2], 0, -t[0]]]))[0]; n = n * np.sign(n[0] * sx); rim = a in (0, len(U) - 1) or c in (0, len(V) - 1); near_ = a in (1, len(U) - 2) or c in (1, len(V) - 2); row.append(p + n * (-.002 if rim else h * .7 if near_ else h))
            g.append(row)
        m.add(flat(facing(grid(g, slot), (6 * sx, .5, 5)), 50))
    fb = line([(.39, .4335), (.602, .4325), (.68, .4315), (.752, .4345)]); ft = line([(.39, .4890), (.70, .4890), (.752, .4865)])
    lens(ff, 1, (.606, .606), (.7455, .7365), fb, ft, "amber"); lens(ff, 1, (.531, .531), (.602, .602), fb, ft, "clear")
    q = lambda z, y, d: np.array(ff(z, y)) + (d * .8, 0, d * .6)
    for y in (.4425, .4520, .4615, .4710, .4800): fine.add(outward(tube([q(z, y, .0055) for z in np.linspace(.396, .522, 7)], .0019, "chrome", 5)))
    m.add(outward(tube([q(.526, y, .004) for y in (.430, .46, .491)], .0030, "chrome", 6)))
    tb = line([(.43, .5000), (.56, .4915), (.69, .4910)]); tt = line([(.43, .5770), (.55, .5765), (.68, .5690)])
    lens(aft, -1, (.436, .436), (.503, .503), tb, tt, "tail3"); lens(aft, -1, (.506, .506), (.530, .530), tb, tt, "clear"); lens(aft, -1, (.533, .533), (.685, .670), tb, tt, "amber")
    m.add(box((-2.070, .398, .432), (-2.030, .447, .520), "black")); m.add(box((-2.073, .404, .440), (-2.060, .438, .512), "tail3"))
    # sill: rubber on top, bright metal below; door handle, division in the door window
    X = np.linspace(-.752, .748, 13); on_ = lambda x, y, d: (x, y, float(out(x, max(y, .262))[2]) + d)
    m.add(flat(outward(grid([[on_(x, y, d) for y, d in ((.306, -.004), (.305, .007), (.300, .0105), (.292, .0105), (.287, .007), (.286, -.004))] for x in X], "rubber", closed=True, caps=True)), 45)); m.add(flat(outward(grid([[on_(x, y, d) for y, d in ((.286, -.004), (.285, .006), (.280, .008), (.246, .004), (.234, -.004), (.232, -.020))] for x in X], "sill", closed=True, caps=True)), 45))
    h_ = lambda x, y, d: out(x, y) + (0, 0, d); m.add(outward(tube([h_(-.533, .724, -.004), h_(-.532, .724, .020), h_(-.505, .724, .029), h_(-.44, .7235, .029), h_(-.375, .7225, .023), h_(-.352, .722, .004)], [.0165, .0175, .0145, .0120, .0105, .0070], "bright", 10))); m.add(outward(tube([h_(-.495, .728, .0400), h_(-.44, .7275, .0380), h_(-.385, .7265, .0305)], [.0055, .0060, .0050], "ink", 6)))
    m.add(facing(grid([[h_(-.440 + .044 * k * np.cos(t), .722 + .034 * k * np.sin(t), d) for t in np.linspace(0, 2 * np.pi, 29)] for k, d in ((1, .0006), (.86, .0032), (.001, .0032))], "dish"), (-.44, .72, 4)))
    side = lambda x, y: dome((x, y, 3), (0, 0, -1)); m.add(outward(tube([side(x, y) + (0, 0, .001) for x, y in ((-.030, 1.166), (.006, 1.066), (.043, .956), (.080, .848))], .0072, "bright", 6)))
    # rain gutter over the side windows
    m.add(outward(tube([side(x, y) + (0, .001, .002) for x, y in ((.100, 1.130), (.062, 1.156), (.020, 1.177), (-.06, 1.190), (-.28, 1.187), (-.51, 1.169), (-.70, 1.137), (-.84, 1.100))], [.0020] + [.0048] * 6 + [.0020], "bright", 6)))
    # engine grille
    for k in range(12):
        x0 = -1.578 - .0168 * k; w = .438 - .0006 * k; fine.add(outward(tube([(x, top(x, z) + .001, z) for z in np.linspace(0, w, 9) for x in [x0 + .013 * (z / .44) ** 2]], .0042, "chrome", 5)))
    for z in (.075, .225, .375): fine.add(outward(tube([(x, top(x, z) - .010, z) for x in np.linspace(-1.562, -1.760, 5)], .0045, "wire", 4)))
    # writing on the tail, badge on the nose
    n = unit(np.array([[-.50, .87, 0]]))[0]; w = tuple(-n); u_ = (.87, .50, 0)
    for k, ch in enumerate("PORSCHE"): z = -.315 + .105 * k; words(one, hit, ch, "bright", (-2.004, float(top(-2.004, z)), z), (0, 0, 1), u_, .021, 1.9, way=w, bold=.05, lift=.0035, size=.012)
    words(one, hit, "911", "bright", (-1.818, float(top(-1.818, 0)), 0), (0, 0, 1), u_, .024, 1.7, way=w, bold=.05, lift=.0035, size=.012)
    p = np.array(deck(1.826, 0)); n = unit(np.array([[.40, .92, 0]]))[0]; u_ = np.array([-.92, .40, 0]); r_ = np.array([0, 0, 1.]); shield = [(-.50, .42), (-.25, .47), (0, .55), (.25, .47), (.50, .42), (.47, .10), (.36, -.22), (.18, -.42), (0, -.52), (-.18, -.42), (-.36, -.22), (-.47, .10), (-.50, .42)]
    def plate(poly, slot, h, k=1.): P = np.array(poly) * k; c = P[:-1].mean(0); at_ = lambda q: p + .042 * q[0] * r_ + .053 * q[1] * u_ + h * n; one.add(facing(grid([[at_(q) for q in P], [at_(c)] * len(P)], slot), p + 3 * n))
    plate(shield, "gold", .0045); plate([(-.42, .06), (-.42, .36), (-.06, .42), (-.06, .06), (-.42, .06)], "gold2", .0080); plate([(.42, .06), (.42, .36), (.06, .42), (.06, .06), (.42, .06)], "red", .0080); plate([(-.40, -.02), (-.06, -.02), (-.06, -.40), (-.30, -.22), (-.40, -.02)], "red", .0080); plate([(.40, -.02), (.06, -.02), (.06, -.40), (.30, -.22), (.40, -.02)], "gold2", .0080); plate([(-.15, .20), (.15, .20), (.12, -.08), (0, -.18), (-.12, -.08), (-.15, .20)], "ink", .0112)
    # wipers and washer jets
    ws = lambda y, z: dome((4, y, max(abs(z), .002)), (-1, 0, 0))[0]; on = lambda pts, h: [np.array([ws(y, z) + h, y, z]) for z, y in pts]
    for z0, arm, blade in ((.176, (.455, .925), ((.330, .900), (.455, .925), (.585, .945))), (-.192, (.215, .912), ((.070, .902), (.215, .912), (.375, .905)))):
        xb = .572 - .35 * z0 * z0; b0 = np.array([xb, top(xb, z0), z0]); q = on([arm], .012)[0]; one.add(outward(tube([b0 - (0, .003, 0), b0 + (0, .012, 0), b0 + (0, .020, 0)], [.013, .012, .007], "ink", 12))); one.add(outward(tube([b0 + (0, .014, 0), b0 * .6 + q * .4 + (.016, .008, 0), q], [.0058, .0048, .0032], "ink", 6))); one.add(tube(on(blade, .006), .0040, "ink", 5))
    for z in (.300, -.300): q = np.array([.575, top(.575, z), z]); one.add(ball(q, (.009, .007, .009), "chrome", n=8))
    # fuel cap on the left front wing
    L_ = [np.array(deck(.775 + .098 * np.cos(t) * (1 + .12 * np.cos(t)), .700 + .038 * np.sin(t))) * (1, 1, -1) + (0, .0004, -.0004) for t in np.linspace(0, 2 * np.pi, 41)]; one.add(tube(L_, .0014, "seam", 4, caps=False))
    one.add(tube([np.array(deck(-1.512, z)) + (0, .0006, 0) for z in (-.045, -.02, .0, .02, .045)], .0016, "seam", 4, caps=False))
    # number plate, exhaust
    xp = -2.062; one.add(box((xp, .412, -.225), (xp + .012, .520, .225), "white")); words(one, None, "911", "ink", (xp - .0014, .466, 0), (0, 0, 1), (0, 1, 0), .066, 1.25, bold=.03)
    one.add(outward(tube([(-1.72, .262, -.40), (-1.95, .250, -.42), (-2.075, .246, -.42)], .029, "exh", 18, caps=False))); one.add(facing(grid([[(-2.074, .246 + r_ * np.sin(t), -.42 + r_ * np.cos(t)) for t in np.linspace(0, 2 * np.pi, 19)] for r_ in (.029, .025)], "exh"), (-9, .2, -.42))); one.add(facing(grid([[(-2.030, .247 + r_ * np.sin(t), -.42 + r_ * np.cos(t)) for t in np.linspace(0, 2 * np.pi, 17)] for r_ in (.028, .001)], "dark"), (-9, .2, -.42)))
    i, d = cabin(top); m.add(i); one.add(d); return m, fine, one

def cabin(top):
    m = Mesh()
    for q in LINING: m.add(q)
    side_y = lambda x: float(SIDEY(np.clip(x, -1.41, .285))) - .008
    rim = path((.50, 0), (.485, .20), (.42, .40), (.33, .555), (.20, .640), (-.10, .652), (-.45, .642), (-.72, .625), (-.80, .60), (-.82, .50), (-.86, .44), (-.98, .43), n=3); shelf = path((-.72, .625), (-.90, .600), (-1.10, .570), (-1.28, .515), (-1.395, .450), n=3)
    m.add(tub(rim, side_y, .215)); m.add(tub(shelf, side_y, .60)); m.add(facing(grid([[(x, y, z) for x, y in ((.50, .216), (-.3, .216), (-1.0, .224))] for z in (0, .3, .60)], "dark"), (0, 2, 0)))
    m.add(facing(grid([[(x, y, min(z, w)) for x, y, w in ((-.70, .235, .60), (-.735, .45, .60), (-.90, .47, .59), (-1.02, .44, .58), (-1.12, .74, .565), (-1.20, .80, .54), (-1.40, .895, .44))] for z in (.0, .20, .40, .50, .60)], "trim"), (-.2, 3, .2))); m.add(dash(line([(0, .530), (.20, .510), (.40, .440), (.555, .350), (.66, .270)]), (0, .13, .27, .40, .52, .62), .250, .830)); m.add(box((-.60, .215, 0), (.30, .33, .075), "trim")); m.add(outward(tube([(.02, .32, .0), (-.02, .50, .0)], .007, "chrome", 8))); m.add(ball((-.021, .505, 0), (.018, .018, .018), "ink", n=8))
    q = seat(DX, DY, SEAT, False); q.S[q.S == "seat"] = "hide"; m.add(q); d = driver(DX, DY, -SEAT, "blue")
    for z, r_ in ((-.10, .038), (-.205, .046), (-.33, .058), (-.455, .046), (-.555, .036)):       # the five round dials
        x, y = .246, .775; at = lambda q, h: [(x - h, y + q * np.sin(t), z + q * np.cos(t)) for t in np.linspace(0, 2 * np.pi, 25)]
        d.add(facing(grid([at(r_ + .004, -.05), at(r_ + .003, .012), at(r_ - .001, .014)], "chrome"), (-3, y, z))); d.add(facing(grid([at(r_ - .001, .012), at(.001, .012)], "ink"), (-3, y, z))); d.add(tube([(x - .0140, y, z), (x - .0140, y + .7 * r_ * np.cos(1.9 + 4 * z), z + .7 * r_ * np.sin(1.9 + 4 * z))], .0012, "white", 4))
    d.add(box((.045, 1.150, -.085), (.062, 1.196, .085), "ink")); d.add(outward(tube([(.055, 1.19, 0), (.085, 1.225, 0)], .005, "ink", 6)))
    return m, d

def wheel(R, w, hi):                                               # about the hub, outer face towards +z: forged wheel, five bright petals over a black centre
    n, lip, z = 64 if hi else 28, .206, w / 2; m = Mesh(); zr = .076
    m.add(lathe([(lip - .004, zr - .006), (lip + .008, zr + .006), (lip + .026, z - .003), (R - .045, z), (R - .018, z - .006), (R - .004, z - .022), (R, z - .045), (R, -z + .04), (R - .01, -z + .012), (lip, -z)] if hi else [(lip, zr), (lip + .03, z - .002), (R - .02, z - .004), (R, z - .035), (R, -z + .02), (lip, -z)], "tyre", n))
    m.add(lathe([(lip + .004, zr - .006), (lip + .003, zr + .002), (lip - .003, zr + .002), (lip - .008, zr - .004), (lip - .014, zr - .010), (lip - .022, zr - .016), (lip - .025, zr - .022)] if hi else [(lip + .002, zr), (lip - .010, zr - .006), (lip - .024, zr - .020)], "chrome", n))
    m.add(lathe([(lip - .025, zr - .022), (lip - .028, zr - .062), (lip - .045, zr - .070), (.070, zr - .062), (.040, zr - .040)] if hi else [(lip - .024, zr - .020), (lip - .03, zr - .062), (.040, zr - .045)], "rimblack", n))
    # one petal: across it (v) and outwards (r): narrow at the hub, wide at the rim, rounded corners
    r0 = [.034, .050, .070, .100, .130, .150, .160, .1655, .167]; hw = [.0135, .0140, .0175, .0255, .0340, .0395, .0410, .0385, .0320]; zz = [-.020, -.0235, -.0225, -.0195, -.0165, -.0150, -.0150, -.0165, -.0200]
    if not hi: r0, hw, zz = r0[::2], hw[::2], zz[::2]
    F_ = line(list(zip(r0, zz)))
    for k in range(5):
        t0 = np.pi / 2 + k * 2 * np.pi / 5; c_, s_ = np.cos(t0), np.sin(t0); at_ = lambda r_, v, h: (r_ * c_ - v * s_, r_ * s_ + v * c_, h)
        a_ = (-1, -.93, -.6, 0, .6, .93, 1) if hi else (-1, 0, 1); rows = [[at_(r_ - .010 * abs(a) ** 2 * (r_ > .155), h * a, zr + z_ - (.0035 * abs(a) ** 8) + .002 * (1 - a * a)) for a in a_] for r_, h, z_ in zip(r0, hw, zz)]; m.add(facing(grid(rows, "petal"), (0, 0, 9)))
        edge_ = [rows[i][0] for i in range(len(rows))] + (rows[-1][1:-1] if hi else [rows[-1][1]]) + [rows[i][-1] for i in range(len(rows) - 1, -1, -1)]; mid = np.array(at_(.10, 0, 0)); wall = grid([[e, (e[0] + (e[0] - mid[0]) * .06, e[1] + (e[1] - mid[1]) * .06, zr - .064)] for e in edge_], "rimblack"); m.add(flat(outward(wall), 50))
        if hi: q = at_(.066, 0, 0); q = (.066 * np.cos(t0 + np.pi / 5), .066 * np.sin(t0 + np.pi / 5)); m.add(outward(tube([(*q, zr - .066), (*q, zr - .040), (*q, zr - .037)], [.0105, .0100, .007], "nut", 6)))
    m.add(lathe([(.0400, zr - .045), (.0395, zr - .016), (.036, zr - .0115), (.030, zr - .0105), (.0285, zr - .0120), (.012, zr - .0112), (.0005, zr - .0108)] if hi else [(.040, zr - .03), (.034, zr - .011), (.0005, zr - .011)], "petal", 36 if hi else 12))
    return m

MATS = {**PC_MATS, "paint": dict(c="#9b9ea3", r=.27, m=.5, paint=1), "chrome": dict(c="#d3d6da", r=.14, m=.9), "bright": dict(c="#e2e5e8", r=.24, m=.45), "petal": dict(c="#c9ccd0", r=.22, m=.8), "rimblack": dict(c="#111214", r=.45, m=.1), "dish": dict(c="#84878b", r=.3, m=.5), "nut": dict(c="#3a3c40", r=.35, m=.6), "rubber": dict(c="#141517", r=.55, m=0), "sill": dict(c="#c6c9cc", r=.25, m=.8), "wire": dict(c="#8f9297", r=.35, m=.7), "gloss": dict(c="#0d0e10", r=.3, m=.05), "red": dict(c="#8a1218", r=.4, m=0), "gold": dict(c="#c9973a", r=.3, m=.7), "gold2": dict(c="#e0b04c", r=.4, m=.3), "black": dict(c="#121315", r=.5, m=.05), "seam": dict(c="#141517", r=.95, m=0), "ink": dict(c="#0c0d0f", r=.5, m=0), "hide": dict(c="#1b1c1f", r=.55, m=0), "exh": dict(c="#8d8f92", r=.3, m=.7), "tail3": dict(c="#a01014", r=.12, m=0), "amber": dict(c="#c4640c", r=.12, m=0), "clear": dict(c="#d9dde2", r=.10, m=.2), "lens": dict(c="#d5dce3", r=.10, m=.55), "dash": dict(c="#17181a", r=.6, m=0), "trim": dict(c="#1a1b1e", r=.75, m=0), "blue": dict(c="#1c3f8f", r=.35, m=0), "white": dict(c="#eceae4", r=.4, m=0), "steel": dict(c="#aeb2b6", r=.25, m=.7)}

if __name__ == "__main__":
    glow = [[x + MOVE, y, s * z, .05, .03] for x, y, z in ((-2.05, .538, .465), (-1.95, .535, .575)) for s in (1, -1)]
    build("pc/p911", "Porsche 911 of 1971, for a detailed view", dict(L=L, W=W, foot=.70, wsX=.44 + MOVE, glow=glow, mats=MATS), bodywork, canopy, extras, wheel,
        front=FRONT, rear=REAR, hi=(20000, 4600), lo=(5400, 1000, 2400), crease=1.7, move=MOVE, clear=True)
