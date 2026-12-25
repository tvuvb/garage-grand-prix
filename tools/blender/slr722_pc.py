"""Mercedes-Benz 300 SLR (W 196 S) of 1955, number 722, for a detailed view: written to js/models/pc/slr722.js.

Eleven photos of these cars were lined up with each other (wheels, lamps, badges, trim, shut lines), which gives the position of each point in
metres, to a centimetre or two. The curves below go through those points.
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

L, W, MOVE = 4.27, 1.70, .23                                       # MOVE puts the middle of the car at x = 0
FX, RX, FR, RR = 1.185, -1.185, .335, .345                         # axles and tyre radii
FRONT, REAR = (FX, FR, .672, .160), (RX, RR, .685, .178)          # hub x, y, z and tyre width
def line(pts): P = np.array(sorted(pts), float); return lambda q: np.interp(q, P[:, 0], P[:, 1])

# ── the body in one piece: ten columns from the middle to the widest point, then six steps down to the floor. For each column: x, z, y ──
XF, XE, XN, XT = 1.30, -1.62, 1.885, -2.345
XS = [1.885, 1.86, 1.825, 1.78, 1.73, 1.67, 1.60, 1.52, 1.42, 1.30, 1.16, 1.02, .86, .70, .54, .38, .22, .06, -.10, -.26, -.42, -.58, -.74, -.90, -1.04, -1.18, -1.32, -1.46, -1.57, -1.68, -1.80, -1.92, -2.03, -2.13, -2.22, -2.29, -2.345]
A = list(range(10)); DOWN = list(range(7)); KK = len(DOWN)
FX_ = [1.835, 1.835, 1.836, 1.837, 1.840, 1.848, 1.862, 1.855, 1.800, 1.690]; RX_ = [-2.335, -2.335, -2.334, -2.332, -2.325, -2.295, -2.250, -2.190, -2.110, -2.030]      # where each column starts and ends
at = lambda z, *rows: [(x, z, y) for x, y in rows]
COL = [at(0, (1.835, .500), (1.815, .532), (1.79, .565), (1.76, .597), (1.70, .632), (1.6, .680), (1.5, .722), (1.35, .768), (1.2, .802), (1.0, .830), (.8, .842), (.5, .847), (.3, .848), (.1, .848), (-.1, .851), (-.4, .860), (-.7, .872), (-.95, .880), (-1.2, .882), (-1.44, .872), (-1.65, .853), (-1.85, .819), (-2.0, .776), (-2.14, .714), (-2.26, .637), (-2.335, .570)),
    at(.11, (1.835, .500), (1.815, .532), (1.79, .564), (1.76, .596), (1.70, .630), (1.6, .677), (1.5, .718), (1.35, .764), (1.2, .798), (1.0, .827), (.8, .839), (.5, .844), (.3, .845), (.1, .846), (-.1, .849), (-.4, .858), (-.7, .870), (-.95, .878), (-1.2, .879), (-1.44, .869), (-1.65, .850), (-1.85, .816), (-2.0, .773), (-2.14, .711), (-2.26, .635), (-2.335, .568)),
    at(.21, (1.836, .500), (1.815, .532), (1.79, .562), (1.76, .593), (1.70, .627), (1.6, .672), (1.5, .710), (1.35, .754), (1.2, .787), (1.0, .815), (.8, .826), (.5, .832), (.3, .835), (.1, .839), (-.1, .844), (-.4, .853), (-.7, .865), (-.95, .872), (-1.2, .873), (-1.44, .862), (-1.65, .842), (-1.85, .806), (-2.0, .763), (-2.14, .702), (-2.26, .628), (-2.334, .562)),
    at(.31, (1.837, .500), (1.815, .532), (1.79, .560), (1.76, .588), (1.70, .621), (1.6, .663), (1.5, .697), (1.35, .735), (1.2, .762), (1.0, .787), (.8, .799), (.5, .809), (.3, .817), (.1, .827), (-.1, .835), (-.4, .844), (-.7, .855), (-.95, .860), (-1.2, .860), (-1.44, .846), (-1.65, .824), (-1.85, .787), (-2.0, .745), (-2.14, .686), (-2.26, .613), (-2.332, .550)),
    at(.405, (1.840, .500), (1.82, .532), (1.79, .565), (1.76, .590), (1.70, .622), (1.6, .656), (1.5, .682), (1.35, .710), (1.2, .729), (1.0, .747), (.8, .760), (.5, .776), (.3, .790), (.1, .804), (-.1, .814), (-.4, .822), (-.7, .833), (-.95, .839), (-1.2, .836), (-1.44, .820), (-1.65, .797), (-1.85, .761), (-2.0, .719), (-2.14, .661), (-2.25, .590), (-2.325, .525)),
    at(.495, (1.848, .498), (1.83, .528), (1.80, .570), (1.76, .612), (1.70, .656), (1.6, .698), (1.5, .714), (1.35, .732), (1.2, .745), (1.0, .758), (.8, .767), (.5, .779), (.3, .788), (.1, .796), (-.1, .801), (-.4, .805), (-.7, .810), (-.95, .814), (-1.2, .812), (-1.44, .797), (-1.65, .780), (-1.85, .747), (-2.0, .712), (-2.12, .665), (-2.22, .595), (-2.295, .505)),
    at(.580, (1.862, .478), (1.845, .518), (1.80, .592), (1.74, .652), (1.68, .691), (1.6, .717), (1.5, .737), (1.35, .757), (1.2, .772), (1.0, .785), (.8, .791), (.5, .795), (.3, .795), (.1, .793), (-.1, .789), (-.4, .786), (-.7, .788), (-.95, .796), (-1.2, .812), (-1.4, .811), (-1.6, .795), (-1.8, .760), (-1.95, .711), (-2.1, .634), (-2.2, .550), (-2.250, .485)),
    [(1.855, .650, .458), (1.83, .652, .510), (1.78, .655, .585), (1.72, .656, .643), (1.66, .656, .682), (1.6, .656, .704), (1.5, .656, .723), (1.35, .656, .746), (1.2, .656, .764), (1.0, .656, .781), (.8, .656, .791), (.5, .660, .796), (.3, .668, .794), (.1, .682, .789), (-.1, .694, .784), (-.4, .702, .782), (-.7, .702, .785), (-.95, .695, .796), (-1.2, .682, .815), (-1.4, .675, .814), (-1.6, .672, .795), (-1.8, .665, .752), (-1.95, .655, .693), (-2.08, .640, .614), (-2.190, .620, .480)],
    [(1.800, .698, .458), (1.76, .703, .505), (1.69, .711, .575), (1.62, .718, .627), (1.5, .726, .672), (1.35, .730, .702), (1.2, .732, .724), (1.0, .735, .743), (.8, .738, .753), (.5, .746, .758), (.2, .758, .751), (-.1, .771, .742), (-.4, .780, .738), (-.7, .786, .743), (-.95, .788, .760), (-1.2, .788, .782), (-1.4, .783, .782), (-1.6, .770, .758), (-1.8, .745, .708), (-1.95, .718, .645), (-2.110, .675, .478)],
    [(1.690, .738, .458), (1.62, .750, .520), (1.5, .760, .566), (1.35, .766, .588), (1.1, .771, .600), (.8, .776, .600), (.5, .782, .600), (.2, .788, .590), (-.1, .796, .585), (-.4, .805, .585), (-.7, .815, .592), (-.95, .828, .615), (-1.2, .840, .625), (-1.4, .842, .620), (-1.6, .828, .600), (-1.8, .795, .568), (-1.95, .752, .525), (-2.030, .715, .476)]]
CZ, CY = [[curve(sorted((r[0], r[q]) for r in rows)) for rows in COL] for q in (1, 2)]
def ends(x): return float(np.clip((x - XF) / (XN - XF), 0, 1)), float(np.clip((XE - x) / (XE - XT), 0, 1))
def btop(i, j):
    x = XS[i]; u, v = ends(x); x = XF + (FX_[j] - XF) * u if u else XE + (RX_[j] - XE) * v if v else x; return x, float(CY[j](x)), float(CZ[j](x))
# down the nose and down the tail, for each column: how far x moves, y, and how much z changes
TIPX = np.array([(0, .017, .017, .003, -.035, -.105, -.215)] * 5 + [(0, .020, .024, .010, -.030, -.100, -.210), (0, .026, .034, .016, -.026, -.096, -.200), (0, .022, .028, .010, -.032, -.100, -.190), (0, .014, .016, .000, -.030, -.080, -.150), (0, .006, .006, -.006, -.026, -.060, -.105)])
TIPY = np.array([(.500, .430, .340, .270, .220, .185, .165)] * 5 + [(.498, .430, .345, .275, .225, .190, .170), (.478, .418, .345, .280, .232, .195, .175), (.458, .405, .345, .285, .240, .203, .180), (.458, .405, .345, .288, .245, .208, .184), (.458, .405, .345, .290, .248, .212, .186)])
TIPZ = np.array([(1, 1, 1, .99, .97, .93, .88)] * 6 + [(1, 1.004, 1.004, .99, .965, .92, .87), (1, 1.006, 1.006, .99, .96, .915, .86), (1, 1.006, 1.006, .99, .96, .915, .86), (1, 1.006, 1.006, .99, .96, .92, .87)])
ENDX = np.array([(0, -.020, -.024, -.030, -.018, .045, .190)] * 4 + [(0, -.020, -.026, -.030, -.016, .045, .180), (0, -.018, -.026, -.028, -.010, .045, .165), (0, -.014, -.020, -.018, .002, .048, .145), (0, -.010, -.014, -.008, .010, .048, .125), (0, -.004, -.004, .004, .020, .050, .110), (0, .000, .004, .014, .030, .055, .100)])
ENDY = np.array([(.570, .500, .425, .345, .280, .235, .212)] * 3 + [(.550, .490, .420, .345, .280, .236, .214), (.525, .475, .412, .343, .281, .240, .220), (.505, .460, .405, .342, .284, .246, .228), (.485, .448, .400, .343, .292, .258, .242), (.480, .444, .398, .345, .300, .270, .256), (.478, .442, .396, .345, .303, .276, .262), (.476, .440, .394, .345, .303, .276, .262)])
ENDZ = np.array([(1, 1.01, 1.02, 1.01, .99, .95, .90)] * 6 + [(1, 1.012, 1.015, 1.0, .975, .94, .89), (1, 1.012, 1.012, .995, .965, .93, .88), (1, 1.008, 1.006, .99, .96, .925, .88), (1, 1.004, 1.0, .985, .955, .92, .88)])
LOWY = curve([(1.8, .180), (1.55, .172), (1.2, .168), (.8, .168), (.3, .164), (-.4, .165), (-.9, .170), (-1.3, .182), (-1.62, .198), (-1.9, .230)])
SKZ = [1, 1.004, .999, .988, .968, .935, .875]; SKD = [0, .24, .46, .65, .81, .93, 1]
def bskirt(i, j, k):
    x, y, z = btop(i, j); u, v = ends(XS[i]); low = float(LOWY(x)); X, Y, Z = x, y + (low - y) * SKD[k], z * SKZ[k]
    if u: w = u ** 1.6; X += TIPX[j, k] * w ** 1.5; Y += (y + (TIPY[j, k] - TIPY[j, 0]) * (y - TIPY[j, 6]) / (TIPY[j, 0] - TIPY[j, 6]) - Y) * w; Z += (z * TIPZ[j, k] - Z) * w
    if v: w = v ** 1.2; X += ENDX[j, k] * w ** 1.6; Y += (y + (ENDY[j, k] - ENDY[j, 0]) * (y - ENDY[j, 6]) / (ENDY[j, 0] - ENDY[j, 6]) - Y) * w; Z += (z * ENDZ[j, k] - Z) * w
    return float(X), float(Y), float(Z)

sharp = lambda *p: [q for q in p for _ in (0, 1)]
WELLF = smooth_loop([(.790, .0), (.790, .0), (.796, .20), (.806, .285), (.826, .378), (.876, .492), (.956, .590), (1.070, .648), (1.180, .660), (1.295, .648), (1.440, .600), (1.535, .490), (1.590, .345), (1.618, .22), (1.622, .0), (1.622, .0)], 4)
WELLR = smooth_loop([(-1.572, .0), (-1.572, .0), (-1.572, .22), (-1.568, .322), (-1.546, .462), (-1.477, .564), (-1.370, .640), (-1.237, .684), (-1.106, .685), (-.977, .645), (-.875, .571), (-.805, .455), (-.766, .334), (-.745, .21), (-.742, .0), (-.742, .0)], 4)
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
OPEN = [(-.975, 0), (-.975, .16), (-.975, .30), (-.962, .42), (-.905, .510), (-.780, .556), (-.540, .566), (-.330, .552), (-.225, .505), (-.170, .42), (-.115, .30), (-.080, .15), (-.075, 0)]; OPEN = smooth_loop(OPEN + [(a, -b) for a, b in OPEN[-2:0:-1]], 4)
MOUTH = [(0, .466), (.14, .461), (.253, .452), (.329, .437), (.383, .412), (.413, .377), (.421, .343), (.411, .305), (.378, .270), (.32, .245), (.25, .231), (.14, .222), (0, .219)]; MOUTH = smooth_loop(MOUTH + [(-a, b) for a, b in MOUTH[-2:0:-1]], 4)
HOODL = path((.235, -.02), (.235, 0), (.235, .20), (.236, .40), (.250, .49), (.310, .532), (.55, .562), (.87, .596), (1.10, .628), (1.32, .648), (1.45, .638), (1.55, .605), (1.625, .565), (1.70, .524), (1.745, .485), (1.762, .445), (1.760, .40), (1.757, .34), (1.763, .26), (1.768, .15), (1.766, 0), (1.766, -.02), n=4)
SLOPE = lambda P: np.c_[P[:, 0] + .9 * (P[:, 1] - .8), P[:, 2]]     # the boot lid seen from behind and above
LIDL = path((-1.397, -.02), (-1.397, 0), (-1.408, .20), (-1.430, .31), (-1.500, .415), (-1.597, .478), (-1.690, .505), (-1.889, .502), (-2.095, .498), (-2.340, .468), (-2.470, .444), (-2.600, .410), (-2.655, .355), (-2.670, .285), (-2.685, 0), (-2.685, -.02), n=4)
DOOR = path((-.950, .830), (-.953, .725), (-.924, .670), (-.865, .623), (-.775, .593), (-.646, .583), (-.441, .582), (-.237, .586), (-.173, .613), (-.139, .684), (-.129, .755), (-.133, .830), n=4)
PANEL = smooth_loop([(.195, .432), (.224, .550), (.262, .608), (.340, .627), (.55, .634), (.790, .641), (.850, .628), (.852, .590), (.788, .470), (.752, .424), (.700, .414), (.47, .411), (.25, .409), (.200, .413)], 4); PANEL = np.vstack([PANEL, PANEL[:1]])
VENT = smooth_loop([(-.113, .428), (-.113, .428), (-.097, .602), (-.085, .640), (-.055, .662), (.018, .670), (.155, .669), (.178, .660), (.181, .635), (.159, .428), (.159, .428)], 3)
VENT2 = smooth_loop([(-.162, .349), (-.162, .349), (-.115, .354), (.099, .353), (.121, .345), (.127, .322), (.125, .255), (.097, .244), (-.067, .242), (-.105, .250), (-.120, .264)], 3)
RINGL = np.array([(1.660, .700, .645), (1.690, .693, .610), (1.740, .660, .568), (1.790, .610, .538), (1.830, .560, .527), (1.862, .510, .536), (1.884, .472, .560), (1.878, .452, .590), (1.850, .451, .622), (1.808, .474, .655), (1.745, .520, .690), (1.690, .577, .712), (1.652, .632, .715), (1.643, .670, .700), (1.645, .692, .675)])
LC = RINGL.mean(0); LN = unit(np.linalg.svd(RINGL - LC)[2][2:3])[0]; LN = LN * np.sign(LN[0]); LU = unit(np.cross([[0, 1, 0]], LN))[0]; LV = np.cross(LN, LU); LAMP = smooth_loop([((p - LC) @ LU, (p - LC) @ LV) for p in RINGL], 4)
lampf = lambda P: np.maximum(np.maximum(sdf(LAMP, (P[:, :3] - LC) @ LU, (P[:, :3] - LC) @ LV), 1.5 - P[:, 0]), .3 - P[:, 2])
SB = lambda P, poly, uv, far: np.maximum(sdf(poly, P[:, uv[0]], P[:, uv[1]]), far(P))

def bodywork():
    b = shell(*cage(len(XS) - 1, len(A) - 1, KK - 1, btop, bskirt), 2, "paint"); clean = Mesh(b.P, b.N, b.T, b.S, b.U)
    wells(b); flank = lambda P: P[:, 2] > .6; top = lambda P: P[:, 1] > .5
    h = b.cut(lambda P: lampf(P) - .002, "x", size=.014); cover = b.take(h); cover.S[:] = "cover"; cover.P = cover.P - .003 * cover.N; b.drop(h)
    rolled(b, lambda P: np.maximum(sdf(MOUTH, P[:, 2], P[:, 1]), 1.70 - P[:, 0]), move(-.16, 0, 0), "dark", "mesh", .006, (-.006, 0, 0), .018, "paint")
    # cockpit: a rolled edge, open below
    f = lambda P: SB(P, OPEN, (0, 2), lambda P: .7 - P[:, 1]); h = b.cut(lambda P: f(P) - .012, "x", size=.018); b.pocket(h, move(0, -.012, 0), "paint", "paint", soft=True); b.drop(b.cut(f, "x", size=.018))
    # air outlets in the side: deep at the front edge
    b.pocket(b.cut(lambda P: SB(P, VENT, (0, 1), lambda P: .6 - P[:, 2]), "x", size=.014), lambda P, N: np.c_[0 * P[:, 0], 0 * P[:, 0], -.012 - .055 * np.clip((P[:, 0] + .12) / .29, 0, 1)], "paint", "paint")
    b.pocket(b.cut(lambda P: SB(P, VENT2, (0, 1), lambda P: .6 - P[:, 2]), "x", size=.014), lambda P, N: np.c_[0 * P[:, 0], 0 * P[:, 0], -.012 - .050 * np.clip((P[:, 0] + .15) / .27, 0, 1)], "paint", "paint")
    seam(b, HOODL, TOPX, .0024, "seam", top, .014, ["paint"]); g = lambda P: polyline(SLOPE(P), LIDL); band(b, g, .0024, "seam", lambda P: (P[:, 0] < -1.2) & (P[:, 1] > .36) & (P[:, 2] < .58) & (abs(g(P)) < .06), .013, ["paint"])
    seam(b, DOOR, SIDEV, .0022, "seam", flank, .014, ["paint"])
    ray = finder(clean); cover.add(screens(lambda x, z: float(ray((x, 3, max(z, .002)), (0, -1, 0))[1]))); return b.clean(), cover, clean

# ── two small windscreens ──
SCREEN = (.255, .168)                                              # middle and half width
def screen(a, t, deck):                                            # a: -1 inner end .. 1 outer end; t: 0 foot .. 1 top
    x = .050 - .165 * max(a, 0) ** 2.4 - .035 * max(-a, 0) ** 2; z = SCREEN[0] + SCREEN[1] * a * (1 - .10 * t); y0 = deck(x, z) + .004; return x - .050 * t, y0 + (1.030 - y0) * t, z
def round_top(a): q = min(1., max(0, (abs(a) - .76) / .24)); return 1 - .20 * (1 - (1 - q * q) ** .5)
ACROSS = np.sin(np.linspace(-1, 1, 33) * np.pi / 2)
def screens(deck, na=33, nt=7, slot='cover'):
    c = Mesh(); g = grid([[screen(a, t * round_top(a), deck) for t in np.linspace(0, 1, nt)] for a in (ACROSS if na == 33 else np.sin(np.linspace(-1, 1, na) * np.pi / 2))], slot); g = g if (g.N[:, 0].mean() > 0) else Mesh(g.P, -g.N, g.T[:, ::-1], g.S)
    c.add(g); c.add(Mesh(g.P - .003 * g.N, -g.N, g.T[:, ::-1], g.S)); return c
def canopy():
    b = shell(*cage(len(XS) - 1, len(A) - 1, KK - 1, btop, bskirt), 2, "paint"); ray = finder(b); deck = lambda x, z: float(ray((x, 3, max(z, .002)), (0, -1, 0))[1]); c = Mesh()
    foot = [np.array(screen(a, 0, deck)) for a in np.linspace(-1.03, 1.03, 25)]
    c.add(flat(outward(grid([[p + (dx, dy, 0) for dx, dy in ((.012, -.006), (.012, .002), (.005, .014), (-.007, .014), (-.012, .002), (-.012, -.006))] for p in foot], "steel", closed=True, caps=True)), 40)); return c, Mesh(b.P, b.N, b.T, b.S, b.U)

LINING = []; DX, DY, SEAT = -.875, .045, .25
TOPL = curve([(-2.262, .626), (-2.252, .650), (-2.225, .688), (-2.17, .732), (-2.09, .778), (-1.99, .834), (-1.88, .900), (-1.796, .950), (-1.605, 1.025), (-1.43, 1.068), (-1.254, 1.082), (-1.094, 1.078), (-.90, 1.066)])
WIDEL = curve([(-2.262, .022), (-2.252, .046), (-2.225, .073), (-2.16, .100), (-2.05, .123), (-1.90, .138), (-1.70, .153), (-1.40, .168), (-1.10, .174), (-.90, .174)])
MIDL = curve([(-2.262, .270), (-1.9, .262), (-1.4, .252), (-.9, .247)])
SHAPE = [(-1.22, 0), (-1.08, .035), (-1.0, .12), (-.955, .27), (-.915, .45), (-.850, .64), (-.745, .80), (-.58, .915), (-.36, .975), (-.12, .998)]; SHAPE = SHAPE + [(0, 1.)] + [(-a, b) for a, b in SHAPE[::-1]]
def fairing(clean, fine=True):                                     # the headrest behind the driver, on the left
    from mathutils.bvhtree import BVHTree
    b = Mesh().add(clean).add(flipz(clean)); tree = BVHTree.FromPolygons(b.P.tolist(), b.T.tolist()); shape = path(*SHAPE, n=2 if fine else 1); ray = finder(clean, flipz(clean)); deck = lambda x, z: float(ray((x, 3, z), (0, -1, 0))[1])
    front = lambda q: -.972 - .088 * q ** 1.3; xs = list(np.r_[-2.262, -2.254, -2.24, -2.215, -2.18, -2.13, np.linspace(-2.07, -1.12, 20 if fine else 9)]); rows = []
    def ring(x, k=1., push=0., lean=0.):
        w, y1, zc = float(WIDEL(x)), float(TOPL(x)), float(MIDL(x)); out = []
        for a, q in shape:
            xx = x if not lean else x + (front(q) - x) * lean; xx = max(xx, -2.262); z = -zc + a * w * k; y0 = deck(min(xx, -.99), z); y = y0 + (float(TOPL(xx)) - y0) * (q * k if k < 1 else q); out.append((xx + push, y, z))
        return out
    for x in xs: rows.append(ring(x))
    rows.append(ring(-1.045, 1, 0, .6)); rows.append(ring(-1.0, 1, 0, 1)); s = grid(rows, "paint"); s = s if (s.N[:, 1].mean() > 0) else Mesh(s.P, -s.N, s.T[:, ::-1], s.S)
    for q in range(len(s.P)):                                      # its foot runs smoothly into the body
        p, n, _, d = tree.find_nearest(s.P[q].tolist()); k = max(0., 1 - d / .012); n = np.array(n) * np.sign(n[1] or 1); s.N[q] = unit((s.N[q] * (1 - k) + n * k)[None])[0]
    e = np.array(rows[-1]); c = e.mean(0) - (0, .06, 0); f = [e] + [np.array([(p[0] + dx, c[1] + (p[1] - c[1]) * k, c[2] + (p[2] - c[2]) * k) for p in e]) for k, dx in ((.965, .007), (.90, .010), (.55, .006), (.02, .002))]
    s.add(flat(facing(grid(f, "paint"), (3, .95, c[2])), 50)); return s, e

def plaid(rows, across):                                           # tartan cloth: rows of points, coloured by the stripes
    g = grid(rows, "cloth"); nu, nv = len(rows) - 1, len(rows[0]) - 1; G = np.array(rows, float); mid = g.P[g.T].mean(1); C = (G[:-1, :-1] + G[1:, :-1] + G[:-1, 1:] + G[1:, 1:]).reshape(-1, 3) / 4
    from scipy.spatial import cKDTree
    k = cKDTree(C).query(mid)[1]; v, u = k % nv, k // nv; g.S[:] = np.where(np.isin(v % 8, (2,)), "stripe", np.where(np.isin(v % 8, (5, 6)), "navy", np.where(u % 5 == 2, "navy", "cloth"))); return g

def cabin():
    m = Mesh(); loop = [(x, z) for x, z in OPEN if z >= -1e-6]; y1 = lambda x, z: float(np.interp(x, [-.98, -.78, -.54, -.30, -.17, -.07], [.858, .800, .781, .783, .800, .838])) + (.025 if x > -.9 else 0) * max(0, 1 - z / .5)
    m.add(facing(grid([[(x + (.02 if x < -.9 else 0) * t, .20 + (y1(x, z) - .012 - .20) * (1 - t), z * (1 - .04 * t)) for t in (0, .08, .5, 1)] for x, z in loop], "trim"), (-.5, .5, 0)))
    m.add(facing(grid([[(x, .20, z) for x in (.30, -.4, -.98)] for z in (0, .3, .56)], "dark"), (-.4, 3, .2)))
    # dash under the edge, with two round dials
    rows = [[(x, y, z) for x, y in ((-.05 - d, .835 - s), (-.135 - d, .815 - s), (-.165 - d, .790 - s), (-.160 - d, .70 - s), (-.10 - d, .60 - s))] for z, d, s in ((0, 0, 0), (.15, .004, .003), (.30, .035, .010), (.42, .085, .020), (.50, .140, .03))]; m.add(facing(grid(rows, "metal"), (-1, .9, .2)))
    # seats
    zs = np.linspace(.035, .475, 34); hug = lambda z: .055 * abs((z - .255) / .22) ** 3
    back = [[(x + hug(z), y - .015 * abs((z - .255) / .22) ** 4 * (y > .8), z) for z in zs] for x, y in path((-.72, .385), (-.76, .43), (-.800, .52), (-.850, .66), (-.905, .79), (-.930, .838), (-.955, .846), n=3)]; m.add(facing(plaid(back, 0), (3, 2, .25)))
    base = [[(x, y + .6 * hug(z), z) for z in zs] for x, y in path((-.73, .385), (-.60, .365), (-.45, .372), (-.33, .390), (-.295, .365), (-.29, .25), n=2)]; m.add(facing(plaid(base, 0), (-.2, 3, .25)))
    d = driver(DX, DY, -SEAT, "red"); d.S[:512] = "wood"
    for z, r_ in ((-.255, .047), (-.150, .030), (-.360, .030)):
        a = abs(z); x = float(np.interp(a, [0, .15, .30, .42], [-.1625, -.1665, -.1975, -.2475])) - .001; y = .742 - float(np.interp(a, [.15, .30, .42], [.003, .010, .020])); at = lambda q, h: [(x - h, y + q * np.sin(t), z + q * np.cos(t)) for t in np.linspace(0, 2 * np.pi, 25)]
        d.add(facing(grid([at(r_ + .004, -.004), at(r_ + .003, .005), at(r_ - .001, .006)], "chrome"), (-3, y, z))); d.add(facing(grid([at(r_ - .001, .005), at(.001, .005)], "ink"), (-3, y, z)))
        for t in np.linspace(-2.2, 2.2, 9): c, s_ = np.cos(t), np.sin(t); p = np.array([x - .0062, y + .80 * r_ * c, z + .80 * r_ * s_]); d.add(ball(p, (.0008, .0022, .0022), "white", n=4))
        t = -1.2 + 3 * a; d.add(tube([(x - .0066, y, z), (x - .0066, y + .7 * r_ * np.cos(t), z + .7 * r_ * np.sin(t))], .0012, "white", 4))
    return m, d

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


def star(c, n, up, r, slot="chrome", thick=.006, ring_=.10, depth=.018):   # three points in a ring
    n = unit(np.array([n], float))[0]; rt = unit(np.cross([up], n))[0]; up = np.cross(n, rt); c = np.array(c, float); m = Mesh(); at = lambda t, q, h=0: c + q * (np.sin(t) * rt + np.cos(t) * up) + h * n
    m.add(outward(tube([at(t, r) for t in np.linspace(0, 2 * np.pi, 41)], r * ring_, slot, 8, caps=False)))
    for k in range(3):                                             # each point is a ridge
        t = k * 2 * np.pi / 3; tip = at(t, r * .97, thick * .2); a, b_ = at(t + np.pi / 3, r * .19), at(t - np.pi / 3, r * .19); o = at(t, 0, thick)
        for q in ((o, a, tip), (o, tip, b_)): w = np.cross(q[1] - q[0], q[2] - q[0]); q = q if w @ n > 0 else (q[0], q[2], q[1]); w = unit(np.cross(q[1] - q[0], q[2] - q[0])[None])[0]; m.add(Mesh(np.array(q), np.array([w] * 3), np.array([[0, 1, 2]]), slot))
    return m

FAR = LONE = None
def extras(clean, roof):
    ray = finder(clean, flipz(clean)); body = finder(clean); m, fine, one = Mesh(), Mesh(), Mesh(); hit = lambda o, d: ray(tuple(o), tuple(d)); deck = lambda x, z: ray((x, 3, max(abs(z), .002)), (0, -1, 0)); top = lambda x, z: deck(x, z)[1]
    low = lambda x, z: next(p[1] for q in np.arange(0, .3, .01) for p in [body((x, 3, max(z - q, .002)), (0, -1, 0))] if p is not None); out = lambda x, y: next((q for d in (0, .0004, -.0004, .0011) for q in [body((x + d, y + d, 3), (0, 0, -1))] if q is not None), None); back_ = lambda y, z: body((-4, y, max(z, .002)), (1, 0, 0))[0]; fore = lambda y, z: body((4, y, max(z, .002)), (-1, 0, 0))
    m.add(facing(grid([[(x, float(LOWY(x)) + (.014 if x > -1.5 else .035), w * z) for w in (0, .5, 1)] for x, z in ((1.66, .50), (1.64, .60), (1.625, .48), (.79, .48), (.78, .64), (-.735, .66), (-.74, .48), (-1.575, .48), (-1.58, .66), (-1.95, .55))], "dark"), (0, -9, 0)))
    for poly, zi in ((WELLF, .47), (WELLR, .48)):                     # inside the wheel openings
        cx = FX if poly is WELLF else RX; arc = [(x + .008 * np.sign(x - cx), max(y, float(LOWY(x)) + .016) + (.006 if y > .3 else 0)) for x, y in poly if y > .1 or abs(x - cx) > .37]; rows = []
        for x, y in arc: q = out(x, y); z1 = (.70 if q is None else float(q[2])) - .010; rows.append([(x, min(y, float(low(x, z)) - .012), z) for z in (z1, (z1 + .62) / 2, .62, .54, zi)])
        m.add(facing(grid(rows, "dark"), (cx, .25, .6))); m.add(facing(grid([[(p[-1][0], float(LOWY(p[-1][0])) + .016, zi), p[-1]] for p in rows], "dark"), (cx, .3, 3)))
    # headlamps: black rubber ring, bowl, round lamp
    ring = np.array([LC + a * LU + b_ * LV for a, b_ in LAMP]); far = [body(tuple(p + .3 * LN), tuple(-LN)) for p in ring]; ring = np.array([q if q is not None else p for p, q in zip(ring, far)]); m.add(outward(tube(np.vstack([ring, ring[:1]]) + .001 * LN, .0068, "gloss", 7, caps=False)))
    flat_ = np.array(LAMP) - np.mean(LAMP, 0); mid = np.mean(LAMP, 0); inn = lambda q, d: [LC + (mid[0] + q * a) * LU + (mid[1] + q * b_) * LV - d * LN for a, b_ in flat_]
    m.add(facing(grid([[p for p in ring], inn(.985, .022), inn(.96, .050), inn(.88, .078), inn(.70, .096), inn(.40, .104), inn(.001, .106)], "bowl", closed=True), LC + 3 * LN))
    c0, look = np.array([1.672, .612, .634]), np.array([1, -.02, .02]); lk, rt, ov = frame(look); disc = lambda d, q: [c0 + d * lk + q * (np.cos(t) * rt + np.sin(t) * ov) for t in np.linspace(0, 2 * np.pi, 28, endpoint=False)]
    m.add(outward(grid([disc(-.05, .060), disc(-.012, .072), disc(-.002, .073), disc(.002, .068), disc(-.004, .064)], "chrome", closed=True))); rows = []
    for k in range(29):                                            # fluted glass
        u = np.sin((k / 28 - .5) * np.pi) * .9985; h = (1 - u * u) ** .5; rows.append([c0 + (.0125 * np.clip(1 - u * u - (v * h) ** 2, 0, 1) ** .8 - .002 + .0011 * (k % 2)) * lk + .065 * (u * rt + v * h * ov) for v in np.linspace(-1, 1, 7)])
    m.add(facing(grid(rows, "lens"), c0 + 3 * lk))
    q = np.array(fore(.395, .575)); m.add(outward(tube([q - (.01, 0, 0), q + (.006, 0, .001), q + (.009, 0, .001)], [.021, .021, .018], "chrome", 18))); m.add(outward(tube([q, q + (.013, 0, .002), q + (.017, 0, .002)], [.0165, .0155, .009], "clear", 16)))
    # mouth: chrome edge, bar, star
    edge_ = [(fore(y + .004 * np.sign(y - .34), z)) for z, y in ((a * 1.012, b_) for a, b_ in MOUTH) if z >= -1e-6]; e = [p for p in edge_ if p is not None]; m.add(outward(tube([(p[0] + .002, p[1], max(p[2], 0)) for p in sorted(e, key=lambda p: np.arctan2(p[1] - .343, p[2]))], .0078, "chrome", 7, caps=False)))
    m.add(outward(tube([(1.822, .345, .098), (1.822, .345, .25), (1.818, .345, .411)], [.0065, .0065, .0055], "chrome", 8, 1.3))); one.add(star((1.824, .345, 0), (1, .06, 0), (0, 1, 0), .100, thick=.026, ring_=.055)); one.add(outward(lathe_x((1.824, .345, 0), [(.103, .000), (.103, -.045), (.094, -.045), (.094, .0)], "chrome")))
    n = np.array([.80, .60, 0]); p = np.array(deck(1.797, 0)); one.add(star(p + .0035 * n, n, (-.6, .8, 0), .050, "ink", thick=.0030, ring_=.045))
    # eyebrows over the front wheels
    lowe = curve([(.47, .650), (.70, .656), (.93, .661), (1.16, .660), (1.35, .646), (1.50, .628), (1.63, .619)]); uppe = curve([(.47, .652), (.72, .692), (.955, .716), (1.12, .722), (1.28, .716), (1.37, .698), (1.47, .666), (1.63, .621)]); amp = curve([(.47, .001), (.60, .013), (.76, .026), (.95, .038), (1.18, .042), (1.38, .034), (1.52, .019), (1.63, .001)]); rows = []
    for x in np.linspace(.47, 1.63, 44):
        yl, yu, a_ = float(lowe(x)), float(uppe(x)), float(amp(x)); yt = yu + .018 * min(1, a_ / .012); r_ = []
        for t in (0, .1, .2, .3, .4, .5, .6, .7, .8, .9, 1): y = yt + (yl - yt) * t; r_.append(np.array(out(x, y)) + (0, 0, a_ * (.30 * t ** 1.5 + .70 * t * t * (3 - 2 * t)) - .0004 * (t == 0)))
        z0 = out(x, yl - .003)[2]; r_ += [r_[-1] + (0, -.0035, -.002), np.array((x, yl - .005, z0 + a_ * .45)), np.array((x, yl - .004, z0 - .006))]; rows.append(r_)
    g = grid(rows, "paint"); g = g if (g.N[:, 2].mean() > 0) else Mesh(g.P, -g.N, g.T[:, ::-1], g.S); g = flat(g, 48)
    for q in range(len(g.P)):                                      # no edge where it leaves the body
        x, y, z = g.P[q]; yt = float(uppe(x)) + .018; k = float(np.clip((y - (yt - .022)) / .02, 0, 1)); f_ = body((x, y, 3), (0, 0, -1))
        if k > 0: h_ = .004; o0 = np.array(f_); du, dv = np.array(out(x + h_, y)) - o0, np.array(out(x, y + h_)) - o0; nb = unit(np.cross(du, dv)[None])[0]; nb = nb * np.sign(nb[2]); g.N[q] = unit((g.N[q] * (1 - k) + nb * k)[None])[0]
    m.add(g)
    # trim along the side
    rows = []
    for x in np.linspace(-.800, .808, 40): h_ = .0215 - .0065 * (x + .8) / 1.6; y0 = .390 + .013 * (x + .8) / 1.6; rows.append([np.array(out(x, y0 + v * h_)) + (0, 0, d) for v, d in ((1, -.003), (1, .004), (.75, .010), (.3, .013), (-.3, .013), (-.75, .010), (-1, .004), (-1, -.003))])
    m.add(flat(outward(grid(rows, "chrome", caps=True, closed=True)), 45))
    p = np.array(out(-.070, .562)); m.add(facing(grid([[p + (r_ * np.cos(t), r_ * np.sin(t), -.0135) for t in np.linspace(0, 2 * np.pi, 17)] for r_ in (.018, .001)], "dark"), p + (0, 0, 3)))
    # exhausts and engine panel, on the right only
    for y, x0 in ((.468, -.250), (.288, -.275)):
        for dy in (0,):
            P = path((.165, y, .735), (.10, y, .775), (.02, y, .800), (x0, y, .815), n=4); one.add(outward(tube(P, .0290, "exh", 18, 1., caps=False))); q = np.array(P[-1]); one.add(facing(grid([[q + (0, r_ * np.sin(t), r_ * np.cos(t)) for t in np.linspace(0, 2 * np.pi, 15)] for r_ in (.0290, .0262)], "exh"), q - (3, 0, 0))); one.add(facing(grid([[q + (.02, r_ * np.sin(t), r_ * np.cos(t)) for t in np.linspace(0, 2 * np.pi, 15)] for r_ in (.0280, .001)], "dark"), q - (3, 0, 0)))
    one.add(tube([np.array(out(x, y)) - (0, 0, .0010) for x, y in PANEL], .0024, "seam", 5, caps=False))
    # headrest
    s, e = fairing(clean); one.add(s); one.add(outward(tube([p + (.002, .001, 0) for p in path(*[tuple(p) for p in e[4:-4]], n=1)], .0040, "badge", 6)))
    # windscreens: frame and foot
    for sg in (1,):
        edge2 = [screen(a, round_top(a), top) for a in ACROSS]; side1 = [screen(1, t, top) for t in np.linspace(.78, 0, 7)]; side0 = [screen(-1, t, top) for t in np.linspace(0, .78, 7)]; m.add(outward(tube(np.array(side0[:-1] + edge2 + side1[1:]) - (.0015, 0, 0), .0036, "edge", 6)))
        for a in (-.7, 0, .7): p = np.array(screen(a, 0, top)); fine.add(ball(p + (.011, .006, 0), (.005, .005, .005), "badge", n=5))
    # tail: lamps on their ledges, plate, badge and name
    zz = np.linspace(.395, .640, 14); face = curve([(.395, -2.366), (.45, -2.361), (.50, -2.345), (.55, -2.318), (.60, -2.276), (.640, -2.232)]); rows = []
    zz = np.r_[np.linspace(.360, .400, 7), np.linspace(.415, .730, 23)]; slope = lambda z: (float(face(z + .004)) - float(face(z - .004))) / .008; ease = lambda t: (lambda q: q * q * (3 - 2 * q))(min(1., max(0., t)))
    FZ = np.array([(float(face(np.clip(z, .395, .640))), z) for z in zz]); side_ = []
    for q, z in enumerate(zz):
        z_ = float(np.clip(z, .395, .640)); sl = slope(np.clip(z_, .40, .635)); n = unit(np.array([[-1., 0, sl]]))[0]; c = np.array([float(face(z_)) + sl * (z - z_), 0, z]); k = ease((z - .362) / .036) * ease((.722 - z) / .078); r_ = []
        for y in (.520, .500, .480, .462, .446, .432, .420, .410, .401, .394, .388, .322, .312, .303, .294, .284):
            o = c + (0, y, 0); h_ = body(tuple(o + .3 * n), tuple(-n)); h_ = np.array(h_) if h_ is not None else o; d = (o - h_) @ n; w = ease((.505 - y) / .110) ** 1.7 if y > .39 else 1. if y > .315 else ease((y - .284) / .03) ** .6; r_.append(h_ + n * (max(d, 0) * k * w - .0012 * (1 - min(1, 30 * k * w * max(d, 0)))))
        rows.append(r_)
    g = grid(rows, "paint"); g = g if (g.N[:, 0].mean() < 0) else Mesh(g.P, -g.N, g.T[:, ::-1], g.S); m.add(flat(g, 55)); on = lambda z, y, d: (float(face(z)) - d * .93, y, z + d * .35)
    m.add(flat(outward(grid([[on(z, y, d) for y, d in ((.390, -.002), (.390, .004), (.324, .004), (.324, -.002))] for z in np.linspace(.418, .622, 11)], "chrome", closed=True, caps=True)), 45))
    for a, b_ in ((.424, .484), (.490, .550), (.556, .616)): m.add(flat(outward(grid([[on(z, y, d) for y, d in ((.384, .002), (.383, .009), (.379, .011), (.335, .011), (.331, .009), (.330, .002))] for z in np.linspace(a, b_, 5)], "tail3", closed=True, caps=True)), 45))
    xp = min(back_(.418, 0), back_(.318, 0)) ; one.add(box((xp - .008, .312, -.205), (xp + .03, .420, .205), "metal")); 
    for s_ in (1, -1): one.add(outward(tube([(xp - .010, .366 - .036 * s_, -.185), (xp - .010, .366 + .036 * s_, .185)], .0035, "steel", 6)))
    m.add(ball((xp + .006, .366, .236), (.034, .050, .027), "chrome", n=14))
    p = np.array(deck(-2.138, 0)); n = unit(np.array([[-.52, .85, 0]]))[0]; one.add(star(p + .004 * n, n, (-.85, -.52, 0) if False else (.85, .52, 0), .060, "chrome", thick=.006, ring_=.055)); w = (.62, -.78, 0); words(one, hit, "300 SLR", "chrome", (-2.243, float(top(-2.243, .0)), -.008), (0, 0, 1), (.78, .62, 0), .024, 2.5, way=w, shear=.2, bold=.03, lift=.0035, size=.012)
    one.add(outward(tube([np.array(deck(-2.262, z)) * (1, 1, np.sign(z)) + .002 * n for z in np.linspace(-.188, .168, 16)], .0028, "chrome", 6)))
    for x in (-2.343,): 
        q = lambda y: back_(y, .296) - .005
        m.add(outward(tube([(q(.468), .468, .296), (q(.425), .425, .296), (q(.392), .392, .296)], .0042, "chrome", 8))); m.add(outward(tube([(q(.468) - .004 * np.sin(t), .468 + .011 * np.cos(t), .296 + .011 * np.sin(t)) for t in np.linspace(0, 2 * np.pi, 17)], .0028, "chrome", 6, caps=False))); m.add(ball((q(.388), .388, .296), (.006, .013, .010), "chrome", n=8))
    # numbers: black behind red
    def number(o, coarse=False):
        P, T = lettering("722", 0, .01, 2 if coarse else 4); wide = np.ptp(P[:, 0]) / np.ptp(P[:, 1]); size = .036 if coarse else .017
        for slot, grow, lift, bold in (("ink", 1.0, .0045, .026), ("red", 1, .0078, .008)):
            for at, right, up, h_, w_, way in (((-.478, .594, -.8), (-1, 0, 0), (0, 1, 0), .325, .700, (0, 0, 1)), ((-.568, .594, .8), (1, 0, 0), (0, 1, 0), .325, .590, (0, 0, -1)), ((1.465, .72, 0), (0, 0, -1), (-1, .42, 0), .335, .700, (-.35, -1, 0))): words(o, hit, "722", slot, at, right, up, h_ * grow, w_ / (h_ * wide), way=way, shear=0, bold=bold, lift=lift + .0015 * (at[2] == 0) + (.007 if coarse and at[2] else 0), size=size * (1.3 if at[2] == 0 else 1.25))
    number(one)
    i, d = cabin(); m.add(i); one.add(d)
    global FAR, LONE; FAR = screens(top, 9, 3, 'screen'); LONE = Mesh().add(fairing(clean, False)[0]); number(LONE, True); LONE.add(star((1.824, .345, 0), (1, .06, 0), (0, 1, 0), .100, thick=.026, ring_=.055)); return m, fine, one

def lathe_x(c, prof, slot, n=36):                                  # spin (radius, x) round an axis along x
    return grid([[(c[0] + x, c[1] + r_ * np.cos(t), c[2] + r_ * np.sin(t)) for r_, x in prof] for t in np.linspace(0, 2 * np.pi, n + 1)], slot, closed=True)

def wheel(R, w, hi):                                               # about the hub, outer face towards +z: wire wheels, a three-eared nut
    n, lip, z = 64 if hi else 28, .217, w / 2; m = Mesh(); zr = .056
    m.add(lathe([(lip - .004, zr - .006), (lip + .008, zr + .008), (lip + .026, z - .004), (R - .045, z), (R - .018, z - .006), (R - .004, z - .022), (R, z - .045), (R, -z + .04), (R - .01, -z + .012), (lip, -z)] if hi else [(lip, zr), (lip + .03, z - .002), (R - .02, z - .004), (R, z - .035), (R, -z + .02), (lip, -z)], "tyre", n))
    m.add(lathe([(lip + .006, zr - .004), (lip + .004, zr + .003), (lip - .004, zr + .001), (lip - .010, zr - .010), (lip - .013, zr - .022), (lip - .030, zr - .034), (lip - .036, 0), (lip - .030, -z + .03)] if hi else [(lip + .002, zr), (lip - .010, zr - .010), (lip - .034, zr - .040), (lip - .034, -z + .05)], "wire", n)); m.add(lathe([(lip - .03, -z + .028), (.02, -z + .028)], "dark", n // 2))
    hub = [(.030, .062), (.043, .056), (.046, .036), (.042, .022), (.042, -.015), (.055, -.030), (.055, -.045)]; m.add(outward(lathe(hub if hi else hub[::2], "wire", 20 if hi else 8)))
    def spokes(count, r0, z0, r1, z1, lean, off, thick):
        for k in range(count):
            t = (k + off) * 2 * np.pi / count; a = t + lean * (1 if k % 2 else -1); A_, B_ = np.array([r0 * np.cos(a), r0 * np.sin(a), z0]), np.array([r1 * np.cos(t), r1 * np.sin(t), z1]); d = unit((B_ - A_)[None])[0]; e = unit(np.cross(d, [[0, 0, 1]]))[0]; f = np.cross(d, e); an = np.array([np.pi / 2, np.pi / 2 + 2.1, np.pi / 2 - 2.1]); f = f * np.sign(f[2])
            m.add(outward(grid([[p + thick * (np.cos(q) * e + np.sin(q) * f) for q in an] for p in (A_, B_)], "wire", closed=True)))
    if hi: spokes(32, .043, .046, lip - .028, zr - .030, .62, 0, .0022); spokes(32, .052, -.036, lip - .020, zr - .026, .62, .5, .0022)
    else: spokes(14, .040, .042, lip - .028, zr - .034, .5, 0, .0030)
    m.add(outward(tube([(0, 0, .050), (0, 0, .070), (0, 0, .080), (0, 0, .083)], [.034, .033, .029, .014], "chrome", 24 if hi else 8)))
    for q in (0, 2 * np.pi / 3, 4 * np.pi / 3): c, s_ = np.cos(q + .5), np.sin(q + .5); m.add(outward(tube([(.018 * c, .018 * s_, .070), (.040 * c, .040 * s_, .078), (.058 * c, .058 * s_, .084), (.066 * c, .066 * s_, .084)], [.013, .012, .009, .004], "chrome", 8 if hi else 4, .55)))
    if hi:
        for k in range(3): t = np.pi / 2 + k * 2 * np.pi / 3; tip, a, b_ = [(.022 * np.cos(t), .022 * np.sin(t), .0845)], (.0055 * np.cos(t + 1.05), .0055 * np.sin(t + 1.05), .0845), (.0055 * np.cos(t - 1.05), .0055 * np.sin(t - 1.05), .0845); m.add(facing(Mesh(np.array([(0, 0, .0850), b_, tip[0], a]), np.array([(0, 0, 1.)] * 4), np.array([[0, 1, 2], [0, 2, 3]]), "ink"), (0, 0, 3)))
        m.add(lathe([(.150, -.052), (.150, -.040), (.05, -.040)], "disc", 32))
    return m

SILVER = "#b4b7ba"
MATS = {**PC_MATS, "paint": dict(c=SILVER, r=.30, m=.45, paint=1), "bowl": dict(c="#8f9396", r=.4, m=.3), "badge": dict(c="#dfe1e3", r=.25, m=.6), "chrome": dict(c="#d3d6da", r=.14, m=.9), "screen": dict(c="#9fabb4", r=.12, m=.2), "steel": dict(c="#b9bdc1", r=.25, m=.8), "metal": dict(c="#9a9da0", r=.42, m=.45), "wire": dict(c="#bcc0c5", r=.26, m=.75), "gloss": dict(c="#0d0e10", r=.4, m=.05), "red": dict(c="#c4201c", r=.42, m=0), "ink": dict(c="#101114", r=.5, m=0), "black": dict(c="#121315", r=.5, m=.05), "seam": dict(c="#1a1b1d", r=.95, m=0), "exh": dict(c="#9b9da0", r=.24, m=.8), "disc": dict(c="#55585d", r=.4, m=.35), "tail3": dict(c="#8e1410", r=.14, m=0), "clear": dict(c="#d9dde2", r=.10, m=.2), "lens": dict(c="#d5dce3", r=.10, m=.55), "cloth": dict(c="#2c4a78", r=.9, m=0), "navy": dict(c="#16243f", r=.9, m=0), "stripe": dict(c="#b5432e", r=.9, m=0), "wood": dict(c="#7a3f17", r=.35, m=0)}

if __name__ == "__main__":
    glow = [[x + MOVE, y, s * z, .05, .03] for x, y, z in ((-2.35, .357, .47), (-2.27, .357, .58)) for s in (1, -1)]
    build("pc/slr722", "Mercedes-Benz 300 SLR number 722, for a detailed view", dict(L=L, W=W, foot=.70, wsX=.05 + MOVE, glow=glow, mats=MATS), bodywork, canopy, extras, wheel,
        front=FRONT, rear=REAR, hi=(18600, 700), lo=(4600, 160, 2600), crease=1.25, move=MOVE, clear=True, far=lambda: FAR, lone=lambda: LONE)
