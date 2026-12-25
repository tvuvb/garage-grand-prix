"""Mercedes-Benz 300 SL (W 198) coupe of 1957, number 417, for a detailed view: written to js/models/pc/sl300.js.

Ten photos of the car were lined up with each other (wheels, lamps, trim strips, window corners, shut lines), which gives the position of each
point in metres, to a centimetre or two. The curves below go through those points.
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

L, W, MOVE = 4.52, 1.79, .26                                       # MOVE puts the middle of the car at x = 0
FX, RX, FR, RR = 1.20, -1.20, .328, .328                           # axles and tyre radii
FRONT, REAR = (FX, FR, .690, .165), (RX, RR, .722, .165)          # hub x, y, z and tyre width
def line(pts): P = np.array(sorted(pts), float); return lambda q: np.interp(q, P[:, 0], P[:, 1])

# ── the body in one piece: ten columns from the middle to the widest point, then six steps down to the floor. For each column: x, z, y ──
XF, XE, XN, XT = 1.30, -1.58, 1.872, -2.355
XS = [1.872, 1.828, 1.780, 1.72, 1.65, 1.57, 1.47, 1.30, 1.12, .94, .76, .58, .40, .22, .04, -.16, -.38, -.60, -.82, -1.00, -1.18, -1.32, -1.45, -1.58, -1.70, -1.82, -1.93, -2.03, -2.12, -2.20, -2.29, -2.355]
A = list(range(10)); DOWN = list(range(7)); KK = len(DOWN)
FX_ = [1.872, 1.868, 1.862, 1.850, 1.828, 1.826, 1.840, 1.808, 1.740, 1.655]; RX_ = [-2.355, -2.350, -2.343, -2.330, -2.295, -2.245, -2.190, -2.120, -2.030, -1.930]      # where each column starts and ends
at = lambda z, *rows: [(x, z, y) for x, y in rows]
COL = [at(0, (1.872, .555), (1.862, .583), (1.838, .610), (1.80, .633), (1.74, .661), (1.6, .714), (1.4, .772), (1.2, .815), (1.0, .843), (.8, .860), (.6, .869), (.4, .871), (.2, .867), (0, .863), (-.6, .868), (-1.2, .880), (-1.4, .886), (-1.55, .884), (-1.7, .867), (-1.85, .840), (-2.0, .800), (-2.143, .742), (-2.24, .672), (-2.31, .595), (-2.355, .510)),
    at(.14, (1.868, .555), (1.858, .582), (1.834, .609), (1.796, .632), (1.74, .657), (1.6, .706), (1.4, .762), (1.2, .804), (1.0, .833), (.8, .852), (.6, .863), (.4, .867), (.2, .864), (0, .861), (-.6, .866), (-1.2, .878), (-1.4, .885), (-1.55, .882), (-1.7, .864), (-1.85, .836), (-2.0, .795), (-2.143, .736), (-2.24, .666), (-2.31, .588), (-2.350, .507)),
    at(.205, (1.862, .555), (1.852, .581), (1.828, .607), (1.79, .629), (1.73, .652), (1.6, .695), (1.4, .748), (1.2, .790), (1.0, .821), (.8, .843), (.6, .857), (.4, .864), (.2, .863), (0, .860), (-.6, .865), (-1.2, .877), (-1.4, .885), (-1.55, .880), (-1.7, .861), (-1.85, .832), (-2.0, .789), (-2.13, .732), (-2.24, .655), (-2.31, .572), (-2.343, .505)),
    at(.27, (1.850, .555), (1.841, .579), (1.818, .603), (1.78, .624), (1.72, .643), (1.6, .675), (1.4, .721), (1.2, .761), (1.0, .796), (.8, .826), (.6, .846), (.4, .857), (.2, .858), (0, .859), (-.6, .864), (-1.2, .876), (-1.4, .885), (-1.55, .877), (-1.7, .857), (-1.85, .827), (-2.0, .782), (-2.13, .722), (-2.23, .650), (-2.295, .572), (-2.330, .502)),
    at(.38, (1.828, .555), (1.821, .582), (1.80, .607), (1.76, .628), (1.7, .646), (1.6, .669), (1.4, .704), (1.2, .736), (1.0, .767), (.8, .795), (.6, .819), (.4, .838), (.2, .850), (0, .856), (-.6, .862), (-1.2, .875), (-1.4, .884), (-1.55, .868), (-1.7, .845), (-1.85, .811), (-2.0, .757), (-2.12, .692), (-2.21, .625), (-2.27, .545), (-2.295, .497)),
    at(.50, (1.826, .555), (1.822, .592), (1.805, .625), (1.77, .653), (1.7, .678), (1.6, .701), (1.4, .731), (1.2, .759), (1.0, .781), (.8, .803), (.6, .820), (.4, .838), (.2, .850), (0, .854), (-.6, .858), (-1.2, .872), (-1.35, .874), (-1.48, .858), (-1.6, .834), (-1.75, .797), (-1.9, .752), (-2.02, .698), (-2.12, .628), (-2.20, .546), (-2.245, .490)),
    at(.60, (1.840, .555), (1.838, .615), (1.825, .660), (1.79, .699), (1.73, .728), (1.6, .762), (1.4, .793), (1.2, .813), (1.0, .826), (.8, .832), (.6, .836), (.4, .842), (.2, .848), (0, .851), (-.6, .853), (-1.1, .858), (-1.3, .851), (-1.48, .832), (-1.65, .803), (-1.82, .761), (-1.95, .706), (-2.07, .628), (-2.15, .552), (-2.190, .485)),
    at(.69, (1.808, .555), (1.804, .605), (1.785, .650), (1.74, .690), (1.68, .717), (1.6, .741), (1.4, .776), (1.2, .797), (1.0, .807), (.8, .810), (.5, .810), (.2, .810), (-.2, .809), (-.6, .810), (-.9, .816), (-1.1, .820), (-1.3, .817), (-1.5, .797), (-1.7, .757), (-1.85, .709), (-1.98, .642), (-2.08, .560), (-2.120, .485)),
    [(1.740, .748, .550), (1.715, .751, .592), (1.65, .753, .632), (1.58, .755, .662), (1.5, .757, .688), (1.35, .760, .715), (1.2, .763, .729), (1.0, .766, .737), (.7, .769, .738), (.3, .771, .734), (-.2, .773, .732), (-.6, .775, .735), (-.9, .776, .744), (-1.1, .776, .752), (-1.3, .774, .752), (-1.5, .768, .732), (-1.7, .757, .692), (-1.85, .743, .636), (-1.97, .725, .555), (-2.030, .710, .485)],
    [(1.655, .762, .500), (1.58, .774, .513), (1.5, .785, .525), (1.4, .794, .540), (1.2, .806, .552), (.9, .820, .560), (.5, .829, .560), (0, .833, .558), (-.5, .836, .556), (-.9, .836, .558), (-1.2, .830, .560), (-1.5, .812, .550), (-1.72, .787, .525), (-1.930, .748, .485)]]
CZ, CY = [[curve(sorted((r[0], r[q]) for r in rows)) for rows in COL] for q in (1, 2)]
def ends(x): return float(np.clip((x - XF) / (XN - XF), 0, 1)), float(np.clip((XE - x) / (XE - XT), 0, 1))
def btop(i, j):
    x = XS[i]; u, v = ends(x); x = XF + (FX_[j] - XF) * u if u else XE + (RX_[j] - XE) * v if v else x; return x, float(CY[j](x)), float(CZ[j](x))
# down the nose and down the tail, for each column: how far x moves, y, and how much z changes
TIPX = np.array([(0, .012, .010, -.005, -.045, -.115, -.215)] * 4 + [(0, .010, .010, -.004, -.042, -.110, -.210), (0, .006, .006, -.006, -.040, -.105, -.200), (0, .004, .000, -.012, -.045, -.105, -.190), (0, .003, -.002, -.014, -.045, -.095, -.165), (0, .001, -.003, -.010, -.026, -.052, -.086), (0, 0, -.001, -.003, -.007, -.013, -.022)])
TIPY = np.array([(.555, .500, .430, .355, .295, .250, .225)] * 7 + [(.555, .500, .430, .358, .298, .252, .226), (.550, .500, .432, .362, .302, .255, .228), (.500, .455, .400, .345, .298, .255, .228)])
TIPZ = np.array([(1, 1, 1, .99, .97, .93, .88)] * 6 + [(1, 1.004, 1.004, .99, .96, .91, .85), (1, 1.004, 1.003, .985, .95, .90, .84), (1, 1.003, 1.002, .985, .955, .91, .85), (1, 1.002, 1.0, .985, .96, .92, .87)])
ENDX = np.array([(0, -.012, -.010, .002, .030, .085, .180)] * 4 + [(0, -.012, -.010, .002, .030, .082, .170), (0, -.010, -.008, .003, .030, .078, .155), (0, -.007, -.005, .006, .030, .070, .130), (0, -.004, -.002, .008, .028, .060, .105), (0, -.001, .001, .007, .018, .034, .058), (0, 0, .001, .003, .006, .011, .018)])
ENDY = np.array([(.510, .465, .420, .370, .320, .280, .255)] * 4 + [(.497, .455, .412, .365, .318, .280, .255), (.490, .450, .408, .362, .316, .280, .255)] + [(.485, .446, .405, .360, .315, .280, .255)] * 4)
ENDZ = np.array([(1, 1.005, 1.005, 1, .985, .95, .90)] * 6 + [(1, 1.006, 1.004, .99, .97, .93, .87), (1, 1.004, 1.0, .985, .96, .92, .86), (1, 1.002, .997, .98, .955, .915, .86), (1, 1.0, .994, .98, .955, .92, .87)])
LOWY = curve([(1.7, .225), (1.45, .200), (1.2, .186), (.8, .180), (.3, .177), (-.3, .178), (-.8, .184), (-1.2, .200), (-1.57, .220), (-1.9, .248)])
SKZ = [1, 1.004, 1.005, 1.002, .993, .975, .945]; SKD = [0, .20, .40, .58, .74, .88, 1]
def bskirt(i, j, k):
    x, y, z = btop(i, j); u, v = ends(XS[i]); low = float(LOWY(x)); X, Y, Z = x, y + (low - y) * SKD[k], z * SKZ[k]
    if u: w = u ** 1.6; X += TIPX[j, k] * w ** 1.5; Y += (y + (TIPY[j, k] - TIPY[j, 0]) * (y - TIPY[j, 6]) / (TIPY[j, 0] - TIPY[j, 6]) - Y) * w; Z += (z * TIPZ[j, k] - Z) * w
    if v: w = v ** 1.2; X += ENDX[j, k] * w ** 1.6; Y += (y + (ENDY[j, k] - ENDY[j, 0]) * (y - ENDY[j, 6]) / (ENDY[j, 0] - ENDY[j, 6]) - Y) * w; Z += (z * ENDZ[j, k] - Z) * w
    return float(X), float(Y), float(Z)


# ── the cabin on top: a dome that comes down to the windscreen foot, the sides and the foot of the rear window ──
CA = [0, .3, .6, .83, 1]                                           # for each row: x in the middle, how far the row bends, half width, height, fall towards the edge and how late it comes
ROOF = [(-.045, -.090, 2.4, .476, 1.212, .072, 2.6), (-.17, -.060, 2.4, .492, 1.256, .094, 2.7), (-.34, -.025, 2, .500, 1.277, .102, 2.8), (-.57, 0, 2, .502, 1.284, .106, 2.8), (-.79, 0, 2, .495, 1.277, .112, 2.7), (-.98, -.010, 2, .478, 1.252, .114, 2.6), (-1.125, -.030, 2, .452, 1.192, .088, 2.5)]
CX = [r[0] for r in ROOF]
BASE = [curve([(0, .200), (.3, .190), (.6, .165), (.83, .132), (1, .088)]), curve([(0, .868), (.3, .866), (.6, .860), (.83, .853), (1, .846)]), curve([(0, 0), (.3, .188), (.6, .378), (.83, .522), (1, .604)])]
BACK = [curve([(0, -1.592), (.3, -1.582), (.6, -1.552), (.83, -1.495), (1, -1.395)]), curve([(0, .884), (.3, .882), (.6, .876), (.83, .872), (1, .870)]), curve([(0, 0), (.3, .155), (.6, .318), (.83, .447), (1, .528)])]
FOOT = [.088, -.12, -.32, -.58, -.86, -1.12, -1.395]
SIDEB = curve([(.10, .612), (-.1, .630), (-.4, .637), (-.7, .634), (-.95, .612), (-1.2, .572), (-1.4, .526)])
SIDEY = curve([(.10, .840), (-.1, .845), (-.4, .846), (-.8, .847), (-1.1, .853), (-1.3, .861), (-1.4, .866)])
def ctop(i, j): a = CA[j]; x, bend, p, h, y, fall, q = ROOF[i]; return x + bend * a ** p, y - fall * a ** q, a * h
def cskirt(i, j, k):
    x, y, z = ctop(i, j); t = [0, .1, .4, .7, 1][k]; a = CA[j]; I = len(CX) - 1
    if i == 0 and j < len(CA): bx, by, bz = (f(a) for f in BASE); b = .022
    elif i == I: bx, by, bz = (f(a) for f in BACK); b = .032 - .016 * a
    else: bx = FOOT[i]; by, bz = SIDEY(bx), SIDEB(bx); b = .016
    s = np.sin(np.pi * t); n = np.array([(bx - x) * (i in (0, I)), bz - z]); n = n / max(np.hypot(*n), 1e-6); return x + (bx - x) * t + n[0] * b * s * .7, y + (by - y) * t + b * s * .6, z + (bz - z) * t + n[1] * b * s

def bulge(m):                                                      # the two long bulges on the bonnet
    f = lambda x, z: .017 * step((x - .16) / .30) * step((1.66 - x) / .62) * np.exp(-np.clip(abs((abs(z) - np.interp(x, [.2, 1.6], [.225, .205])) / np.interp(x, [.2, 1.2, 1.6], [.052, .046, .026])), 0, 4) ** 2.4); x, z = m.P[:, 0], m.P[:, 2]; e = .004; h = m.P[:, 1] > .55
    gx, gz = (f(x + e, z) - f(x - e, z)) / 2 / e, (f(x, z + e) - f(x, z - e)) / 2 / e; m.P[:, 1] += f(x, z) * h; m.N = unit(m.N - np.c_[gx, 0 * gx, gz] * (np.maximum(m.N[:, 1], 0) * h)[:, None]); return m
sharp = lambda *p: [q for q in p for _ in (0, 1)]
WELLF = smooth_loop([(.795, .0), (.795, .0), (.795, .19), (.812, .28), (.835, .345), (.872, .438), (.915, .525), (.985, .602), (1.09, .640), (1.20, .645), (1.31, .632), (1.395, .598), (1.459, .540), (1.507, .447), (1.535, .325), (1.555, .24), (1.560, .0), (1.560, .0)], 4)
WELLR = smooth_loop([(-1.582, .0), (-1.582, .0), (-1.580, .235), (-1.570, .33), (-1.548, .425), (-1.495, .560), (-1.400, .634), (-1.29, .662), (-1.18, .668), (-1.06, .660), (-.965, .628), (-.895, .570), (-.852, .435), (-.822, .295), (-.800, .20), (-.795, .0), (-.795, .0)], 4)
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
DOORW = smooth_loop([(-.819, 1.141), (-.805, 1.158), (-.76, 1.167), (-.577, 1.178), (-.383, 1.172), (-.245, 1.150), (-.185, 1.115), (-.10, 1.010), (-.050, .930), (-.036, .893), (-.055, .868), (-.117, .860), (-.46, .861), (-.727, .864), (-.768, .870), (-.788, .895), (-.809, 1.009)], 4)
QUART = smooth_loop([(-.916, 1.126), (-.898, 1.112), (-.885, 1.080), (-.858, .986), (-.838, .895), (-.845, .872), (-.88, .866), (-1.05, .871), (-1.225, .879), (-1.280, .892), (-1.286, .925), (-1.245, .972), (-1.18, 1.026), (-1.06, 1.090), (-.96, 1.122)], 4)
SCREENG = mirror([(0, 1.176), (.20, 1.170), (.34, 1.156), (.430, 1.132), (.470, 1.095), (.505, 1.03), (.560, .920), (.578, .884), (.560, .870), (.50, .868), (.3, .874), (.15, .878), (0, .880)])
REARG = mirror([(0, 1.168), (.20, 1.162), (.34, 1.147), (.414, 1.126), (.450, 1.092), (.470, 1.03), (.492, .940), (.490, .907), (.462, .893), (.37, .895), (.2, .902), (0, .906)])
DOOR = path((-.850, .855), (-.823, .762), (-.793, .666), (-.765, .615), (-.720, .580), (-.640, .558), (-.496, .552), (-.256, .548), (-.060, .546), (.030, .558), (.090, .592), (.128, .642), (.141, .693), (.134, .753), (.098, .814), (.050, .850), n=4)
LC = np.array([1.812, .579, .608]); LN = unit(np.array([[1, .04, .03]]))[0]; LU = unit(np.cross([[0, 1, 0]], LN))[0]; LV = np.cross(LN, LU); LAMP = [(.104 * np.cos(t), .104 * np.sin(t)) for t in np.linspace(0, 2 * np.pi, 40, endpoint=False)]
lampf = lambda P: np.maximum(np.maximum(sdf(LAMP, (P[:, :3] - LC) @ LU, (P[:, :3] - LC) @ LV), 1.62 - P[:, 0]), .3 - P[:, 2])
MOUTH = mirror([(0, .537), (.15, .534), (.28, .526), (.362, .513), (.399, .495), (.413, .466), (.410, .425), (.398, .386), (.372, .362), (.30, .352), (.15, .346), (0, .344)])

HOOD = path((.315, -.02), (.315, 0), (.312, .22), (.300, .40), (.290, .515), (.300, .562), (.345, .585), (.50, .573), (.70, .541), (.89, .500), (1.05, .470), (1.20, .447), (1.35, .433), (1.50, .426), (1.62, .426), (1.685, .419), (1.728, .394), (1.757, .340), (1.786, .245), (1.812, .125), (1.821, 0), (1.821, -.02), n=4)
SLOPE = lambda P: np.c_[P[:, 0] + .9 * (P[:, 1] - .8), P[:, 2]]    # the boot lid seen from behind and above
LID = path((-1.534, -.02), (-1.534, 0), (-1.531, .15), (-1.522, .30), (-1.518, .42), (-1.546, .500), (-1.583, .550), (-1.646, .572), (-1.735, .563), (-1.95, .522), (-2.17, .486), (-2.35, .458), (-2.49, .436), (-2.553, .405), (-2.594, .350), (-2.623, .25), (-2.639, .12), (-2.645, 0), (-2.645, -.02), n=4)
VENT = smooth_loop([(.332, .604), (.332, .604), (.45, .606), (.615, .606), (.636, .600), (.641, .578), (.612, .485), (.584, .405), (.570, .388), (.548, .384), (.40, .388), (.262, .392), (.247, .398), (.243, .416), (.285, .500)], 3)
RVENT = smooth_loop([(-1.100, .022), (-1.100, .022), (-1.045, .024), (-1.045, .024), (-1.030, .050), (-1.028, .100), (-1.030, .150), (-1.042, .186), (-1.097, .198), (-1.097, .198), (-1.104, .150), (-1.102, .080)], 3)
ROOFS = [(-.186, .470), (-.196, .43), (-.203, .36), (-.203, .25), (-.205, .15), (-.215, .110), (-.250, .095), (-.60, .092), (-.90, .095), (-.940, .104), (-.958, .135), (-.952, .22), (-.925, .30), (-.892, .38), (-.872, .445), (-.866, .490)]
PILLAR = [(.052, .845), (.030, .892), (-.030, .985), (-.092, 1.075), (-.140, 1.130), (-.190, 1.172)]
REARP = [(-.848, .850), (-.838, .905), (-.846, .990), (-.858, 1.070), (-.866, 1.130), (-.866, 1.172)]

def relax(b, amount, rounds):                                      # evens out the surface where amount(P) > 0
    E = b.edges(); w = amount(b.P); n = len(b.P); near = (w[E] > 0).any(1); E = E[near]; hit = w > 0
    for k_ in range(rounds):
        t = np.zeros((n, 3)); k = np.zeros(n)
        for a, c in ((0, 1), (1, 0)): np.add.at(t, E[:, a], b.P[E[:, c]]); np.add.at(k, E[:, a], 1)
        q = np.flatnonzero(hit & (k > 0)); b.P[q] += (t[q] / k[q][:, None] - b.P[q]) * ((-.53 if k_ % 2 else .5) * w[q])[:, None]
    N = b.normals(); b.N[hit] = unit(b.N[hit] * (1 - np.minimum(1, 4 * w[hit]))[:, None] + N[hit] * np.minimum(1, 4 * w[hit])[:, None]); return b

def bodywork():
    b = shell(*cage(len(XS) - 1, len(A) - 1, KK - 1, btop, bskirt), 2, "paint"); b.refine(lambda P: np.where((P[:, 1] > .55) & (P[:, 0] > .1) & (P[:, 0] < 1.7), abs(P[:, 2] - .215) - .10, 9.), .022); bulge(b); relax(b, lambda P: np.maximum(step((P[:, 0] - 1.42) / .10) * step((P[:, 2] - .715) / .03), step((-1.80 - P[:, 0]) / .08) * step((P[:, 2] - .66) / .04)) * step((.60 - P[:, 1]) / .05) * step((P[:, 1] - .28) / .05), 24); clean = Mesh(b.P, b.N, b.T, b.S, b.U)
    wells(b); flank = lambda P: P[:, 2] > .6
    h = b.cut(lampf, "dark", size=.016)
    nose = lambda poly, x=1.7: lambda P: np.maximum(sdf(poly, P[:, 2], P[:, 1]), x - P[:, 0])
    rolled(b, nose(MOUTH), move(-.085, 0, 0), "dark", "dark", .007, (-.005, 0, 0), .016, "paint")
    seam(b, HOOD, TOPX, .0024, "seam", lambda P: P[:, 1] > .585, .014, ["paint"])
    g = lambda P: polyline(SLOPE(P), LID) * .80; band(b, g, .0022, "seam", lambda P: (P[:, 1] > .46) & (P[:, 0] < -1.3) & (abs(g(P)) < .05), .014, ["paint"])
    rolled(b, lambda P: np.maximum(sdf(VENT, P[:, 0], P[:, 1]), .6 - P[:, 2]), move(0, 0, -.045), "black", "black", .005, (0, 0, -.003), .014, "paint")
    grid_ = lambda P: np.maximum(np.maximum(abs(P[:, 2]) - .245, abs(P[:, 0] - (.268 - .35 * P[:, 2] ** 2)) - .025), .8 - P[:, 1]); b.cut(grid_, "black", ["paint"], .016)
    seam(b, DOOR, SIDEV, .0022, "seam", flank, .014, ["paint"])
    g = lambda P: np.maximum.reduce([-1.36 - P[:, 0] - .15 * np.cos(np.clip(P[:, 2], 0, .5) * 3), P[:, 0] - np.interp(P[:, 2], [0, .19, .385, .535, .7], [.180, .170, .145, .110, .03]), P[:, 2] - SIDEB(np.clip(P[:, 0], -1.4, .1)) + .022, .70 - P[:, 1]]); b.drop(b.cut(g, size=.03))
    return b.clean(), Mesh(), clean

def glaze(m, poly, uv, ok, frame):
    f = lambda P: SB(P, poly, uv, ok); m.cut(lambda P: f(P) - frame, "chrome", ["paint"], .014); m.cut(f, "gloss", ["chrome"], .014); m.cut(lambda P: f(P) + .003, "window", ["gloss"], .018)
FAR = LONE = None; LINING = []; DX, DY, SEAT = -.62, .030, .32
FRONTY = lambda P: P[:, 0] > -.17 - .60 * (P[:, 1] - 1.10)
def canopy():
    c = shell(*cage(len(CX) - 1, len(CA) - 1, 4, ctop, cskirt), 2, "paint"); smooth = Mesh(c.P, c.N, c.T, c.S, c.U)
    side_ = lambda P: P[:, 2] > .38
    glaze(c, SCREENG, (2, 1), lambda P: P[:, 0] > -.24 - .62 * (P[:, 1] - 1.13), .018); glaze(c, REARG, (2, 1), lambda P: P[:, 0] < -1.05, .016); glaze(c, DOORW, SIDEV, side_, .016); glaze(c, QUART, SIDEV, side_, .014)
    c.cut(lambda P: np.where(P[:, 1] > 1.1, sdf(RVENT, P[:, 0], P[:, 2]), 9.), "black", ["paint"], .012)
    seam(c, ROOFS, TOPX, .0022, "seam", lambda P: P[:, 1] > 1.160, .012, ["paint"]); seam(c, PILLAR, SIDEV, .0020, "seam", lambda P: (P[:, 2] > .40) & (P[:, 1] < 1.166) & (P[:, 1] > .852), .010, ["paint"]); seam(c, REARP, SIDEV, .0020, "seam", lambda P: (P[:, 2] > .40) & (P[:, 1] < 1.166) & (P[:, 1] > .852), .010, ["paint", "chrome"])
    LINING[:] = [lining(c, lambda p: p[:, 1] > .955)]
    return c.clean(), smooth

def star(c, n, up, r, slot="chrome", thick=.006, ring_=.10, depth=.018):   # three points in a ring
    n = unit(np.array([n], float))[0]; rt = unit(np.cross([up], n))[0]; up = np.cross(n, rt); c = np.array(c, float); m = Mesh(); at = lambda t, q, h=0: c + q * (np.sin(t) * rt + np.cos(t) * up) + h * n
    m.add(outward(tube([at(t, r) for t in np.linspace(0, 2 * np.pi, 41)], r * ring_, slot, 8, caps=False)))
    for k in range(3):                                             # each point is a ridge
        t = k * 2 * np.pi / 3; tip = at(t, r * .97, thick * .2); a, b_ = at(t + np.pi / 3, r * .19), at(t - np.pi / 3, r * .19); o = at(t, 0, thick)
        for q in ((o, a, tip), (o, tip, b_)): w = np.cross(q[1] - q[0], q[2] - q[0]); q = q if w @ n > 0 else (q[0], q[2], q[1]); w = unit(np.cross(q[1] - q[0], q[2] - q[0])[None])[0]; m.add(Mesh(np.array(q), np.array([w] * 3), np.array([[0, 1, 2]]), slot))
    return m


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


def lathe_x(c, prof, slot, n=36):                                  # spin (radius, x) round an axis along x
    return grid([[(c[0] + x, c[1] + r_ * np.cos(t), c[2] + r_ * np.sin(t)) for r_, x in prof] for t in np.linspace(0, 2 * np.pi, n + 1)], slot, closed=True)
BROWS = [(path((.339, .650), (.471, .680), (.717, .700), (.965, .708), (1.214, .702), (1.465, .667), (1.600, .634), (1.674, .612), n=5), line([(.339, .642), (.57, .640), (.92, .633), (1.22, .625), (1.46, .616), (1.674, .604)]), curve([(.339, .004), (.45, .028), (.65, .052), (.95, .070), (1.22, .072), (1.45, .058), (1.60, .032), (1.674, .003)])),
    (path((-1.880, .600), (-1.800, .621), (-1.722, .640), (-1.558, .674), (-1.371, .704), (-1.159, .717), (-.971, .711), (-.870, .694), (-.808, .674), n=5), line([(-1.88, .592), (-1.67, .613), (-1.42, .636), (-1.18, .648), (-.95, .652), (-.808, .664)]), curve([(-1.880, .003), (-1.80, .020), (-1.65, .042), (-1.42, .056), (-1.18, .060), (-1.0, .052), (-.88, .028), (-.808, .003)]))]
stripy = lambda x: .325 - .0199 * (x - .833)
NUMX, NUMY, NUMR = -.355, .560, .197
def number(o, hit, coarse=False):
    a = np.linspace(0, 2 * np.pi, 30 if coarse else 72, endpoint=False); D = np.vstack([[[0, 0]]] + [np.c_[q * np.cos(a), q * np.sin(a)] for q in ((1,) if coarse else (.5, 1))]); n = len(a); k = np.arange(n); T = [np.c_[0 * k, 1 + k, 1 + (k + 1) % n]]
    if not coarse: T += [np.c_[1 + k, 1 + n + k, 1 + n + (k + 1) % n], np.c_[1 + k, 1 + n + (k + 1) % n, 1 + (k + 1) % n]]
    disc = (np.c_[D, 0 * D[:, 0]] if lettering("4", 0, .01, 2)[0].shape[1] == 3 else D, np.vstack(T))
    for sd in (1, -1):
        at, right, way = (NUMX, NUMY, .8 * sd), (sd, 0, 0), (0, 0, -sd)
        words(o, hit, disc, "white", at, right, (0, 1, 0), NUMR, 1.0, way=way, lift=.008 if coarse else .0040, size=.060 if coarse else .040)
        words(o, hit, "417", "ink", (NUMX, NUMY + .004, .8 * sd), right, (0, 1, 0), .205, .74, way=way, bold=.030, lift=.018 if coarse else .0076, size=.045 if coarse else .040)

def extras(clean, roof):
    ray = finder(clean, flipz(clean)); body = finder(clean); dome = finder(roof, flipz(roof)); m, fine, one = Mesh(), Mesh(), Mesh(); hit = lambda o, d: ray(tuple(o), tuple(d)); deck = lambda x, z: ray((x, 3, max(abs(z), .002)), (0, -1, 0)); top = lambda x, z: deck(x, z)[1]
    out = lambda x, y: next((q for d in (0, .0004, -.0004, .0011) for q in [body((x + d, y + d, 3), (0, 0, -1))] if q is not None), None); back_ = lambda y, z: body((-4, y, max(z, .002)), (1, 0, 0))[0]; fore = lambda y, z: body((4, y, max(z, .002)), (-1, 0, 0))[0]; low = lambda x, z: next(p[1] for q in np.arange(0, .3, .01) for p in [body((x, 3, max(z - q, .002)), (0, -1, 0))] if p is not None)
    # floor and the inside of the wheel openings
    m.add(facing(grid([[(x, float(LOWY(x)) + (.014 if x > -1.5 else .040), w * z) for w in (0, .5, 1)] for x, z in ((1.62, .50), (1.565, .60), (1.56, .45), (.795, .45), (.79, .70), (-.79, .70), (-.795, .45), (-1.58, .45), (-1.585, .64), (-1.95, .58), (-2.15, .40))], "dark"), (0, -9, 0)))
    for poly, zi in ((WELLF, .47), (WELLR, .46)):
        cx = FX if poly is WELLF else RX; arc = [(x + .008 * np.sign(x - cx), max(y, float(LOWY(x)) + .016) + (.006 if y > .3 else 0)) for x, y in poly if y > .02]; arc.sort(key=lambda p: np.arctan2(p[1] - .1, p[0] - cx)); rows = []
        for x, y in arc: q = out(x, y); z1 = (.72 if q is None else float(q[2])) - .010; rows.append([(x, min(y, float(low(x, z)) - .012), z) for z in (z1, (z1 + .64) / 2, .64, .55, zi)])
        m.add(facing(grid(rows, "dark"), (cx, .25, .6))); m.add(facing(grid([[(p[-1][0], float(LOWY(p[-1][0])) + .016, zi), p[-1]] for p in rows], "dark"), (cx, .3, 3)))
    # the brows over the wheels
    for up, lo_, wide in BROWS:
        rows = []
        for x, y1 in up:
            y0, w = float(lo_(x)), float(wide(x)); h = y1 - y0; z = lambda y: float(out(x, y)[2]); a = z(y1); e = z(y0) + w; e2 = a + (e - a) * .52 + .10 * w
            rows.append([(x, y1 + .003, a - .002), (x, y1 - .10 * h, a + (e - a) * .22), (x, y0 + .58 * h, e2), (x, y0 + .24 * h, a + (e - a) * .88 + .02 * w), (x, y0 + .07 * h, e), (x, y0, e - .003), (x, y0 - .001, e - .45 * w - .002), (x, y0 + .004, z(y0) - .035)])
        m.add(flat(outward(grid(rows, "paint")), 48))
    # headlamps, small lamps
    m.add(outward(lathe_x((1.812, .579, .608), [(.108, -.075), (.1105, -.02), (.1095, .018), (.105, .036), (.098, .046), (.091, .049), (.087, .045), (.086, .036)], "chrome", 44)))
    c0 = np.array([1.846, .579, .608]); rows = []
    for k in range(29):                                            # fluted glass
        u = np.sin((k / 28 - .5) * np.pi) * .9985; h = (1 - u * u) ** .5; rows.append([c0 + (.022 * np.clip(1 - u * u - (v * h) ** 2, 0, 1) ** .8 + .0011 * (k % 2), .0875 * v * h, .0875 * u) for v in np.linspace(-1, 1, 7)])
    m.add(facing(grid(rows, "lens"), c0 + (3, 0, 0)))
    p = np.array([fore(.403, .606), .403, .606]); m.add(outward(lathe_x(p, [(.037, -.020), (.0385, .006), (.036, .013), (.030, .015), (.028, .010)], "chrome", 24))); m.add(ball(p + (.008, 0, 0), (.026, .0278, .0278), "amber", n=16))
    # grille: rim, bar, star, badge
    loop = np.array([(fore(b_, a) + .001, b_, a) for a, b_ in MOUTH if a >= -1e-6]); loop = loop[np.argsort(-np.arctan2(loop[:, 1] - .445, loop[:, 2] + 1e-9))]; m.add(outward(tube(loop, .0062, "chrome", 7, caps=False)))
    bar = path((1.890, .441, .088), (1.876, .444, .20), (1.852, .448, .32), (1.822, .451, .435), n=4); m.add(outward(tube(bar, [.0085] * (len(bar) - 1) + [.0065], "chrome", 8))); one.add(star((1.894, .440, 0), (1, .04, 0), (0, 1, 0), .093, thick=.016, ring_=.085)); m.add(facing(grid([[(1.805 - .2 * z * z, y, z) for z in np.linspace(0, .42, 8)] for y in (.34, .55)], "dark"), (9, .44, 0)))
    yb = .601; p = np.array([fore(yb, 0), yb, 0]); n = unit(np.array([[.80, .60, 0]]))[0]; one.add(outward(tube([p - .004 * n, p + .003 * n, p + .005 * n], [.0245, .0245, .0215], "chrome", 24))); one.add(outward(tube([p, p + .0066 * n], [.0195, .0190], "blue", 24))); one.add(star(p + .0068 * n, n, (-.6, .8, 0), .0125, thick=.0016, ring_=.09))
    # bumpers: a blade in plan, thinner at its tips, with two uprights
    def blade_(P, y, h, d):
        P = np.array([(a, 0, b_) for a, b_ in P]); t = unit(np.gradient(P, axis=0)); n = np.c_[t[:, 2], 0 * t[:, 0], -t[:, 0]]; n = n * np.sign((n * (P - P.mean(0) + (0, 0, -.2))).sum(1).sum()); k = np.linspace(0, 1, len(P)); rows = []
        for p, q, u in zip(P, n, k): Y, H, D = float(y(u)), float(h(u)), float(d(u)); rows.append([(*(p + q * D * a)[[0]], Y + H * b_, (p + q * D * a)[2]) for a, b_ in ((-.4, .96), (.25, 1.0), (.68, .74), (1, .10), (.95, -.35), (.55, -.85), (-.4, -1))])
        return outward(grid(rows, "chrome", closed=True, caps=True))
    front_ = blade_(path((1.580, .800), (1.640, .806), (1.740, .796), (1.840, .752), (1.910, .675), (1.955, .570), (1.985, .450), (2.005, .330), (2.018, .180), (2.022, 0), n=4), curve([(0, .334), (.3, .322), (.5, .320), (.75, .326), (1, .330)]), curve([(0, .010), (.06, .026), (.3, .042), (.55, .044), (.8, .038), (1, .038)]), curve([(0, .012), (.08, .028), (.5, .036), (1, .034)])); P = path((1.580, .800), (1.640, .806), (1.740, .796), (1.840, .752), (1.910, .675), (1.955, .570), (1.985, .450), (2.005, .330), (2.018, .180), (2.022, 0), n=4); P = [tuple(p) for p in P]; u2 = lambda f: (lambda u: f(1 - abs(2 * u - 1)))
    one.add(blade_(P + [(a, -b_) for a, b_ in P[-2::-1]], u2(curve([(0, .334), (.3, .322), (.5, .320), (.75, .326), (1, .330)])), u2(curve([(0, .010), (.06, .026), (.3, .042), (.55, .044), (.8, .038), (1, .038)])), u2(curve([(0, .012), (.08, .028), (.5, .036), (1, .034)]))))
    m.add(blade_(path((-1.985, .752), (-2.060, .752), (-2.170, .712), (-2.265, .632), (-2.335, .520), (-2.385, .390), (-2.415, .250), (-2.427, .125), (-2.432, -.02), n=4), curve([(0, .398), (.5, .388), (1, .386)]), curve([(0, .010), (.07, .024), (.3, .036), (1, .037)]), curve([(0, .012), (.08, .026), (.5, .034), (1, .034)])))
    def horn(rows, zc, half, sg):                                  # an upright: rows of (y, how far it stands out)
        rows = path(*rows, n=3); g = [[(x - sg * .055 * k * abs(a) ** 3.2 - (sg * .06 * k ** 2 if abs(a) > 1 else 0), y, zc + half * k * np.clip(a, -1, 1)) for a in (-1.01, -1, -.93, -.8, -.6, -.3, 0, .3, .6, .8, .93, 1, 1.01)] for y, x, k in rows]; return outward(grid(g, "chrome", closed=True, caps=True))
    m.add(horn([(.262, 2.022, .55), (.268, 2.046, .85), (.285, 2.062, .98), (.33, 2.074, 1), (.40, 2.072, 1), (.450, 2.060, .97), (.484, 2.036, .86), (.500, 2.004, .55)], .325, .030, 1)); m.add(horn([(.312, -2.418, .55), (.318, -2.442, .85), (.335, -2.458, .98), (.39, -2.468, 1), (.44, -2.466, 1), (.485, -2.452, .96), (.512, -2.428, .85), (.525, -2.396, .55)], .300, .029, -1))
    # side vents: slats in body colour, two chrome bars
    for t0, t1 in ((.407, .305), (.489, .393), (.568, .476)):
        lip, back = [], []
        for u in np.linspace(.03, .97, 4): x, y = t0 + (t1 - t0) * u, .603 - .213 * u; z = float(out(x, y)[2]); lip.append([(x - .0018, y, z - .001), (x + .0018, y, z - .001)]); back.append([(x + .0018, y, z - .001), (x + .010, y, z - .043)])
        fine.add(facing(grid(lip, "paint"), (.4, .5, 9))); fine.add(facing(grid(back, "paint"), (9, .5, 3)))
    for x0, x1, y0, y1 in ((.250, .659, .534, .528), (.218, .623, .455, .450)): m.add(outward(tube([(x, y0 + (y1 - y0) * k, float(out(x, y0)[2]) + (.009 if 0 < k < 1 else .002)) for k in (0, .03, .25, .5, .75, .97, 1) for x in [x0 + (x1 - x0) * k]], .0048, "chrome", 8)))
    # sill strip, door handle, division in the door window
    m.add(flat(outward(grid([[(x, y + dy, float(out(x, y + dy)[2]) + dz) for dy, dz in ((-.0125, -.003), (-.0110, .006), (-.004, .0105), (.004, .0105), (.0110, .006), (.0125, -.003))] for x in np.linspace(-.795, .795, 13) for y in [stripy(x)]], "chrome", closed=True, caps=True)), 45))
    a, b_ = out(-.655, .712), out(-.570, .712); m.add(outward(tube([a + (0, 0, .001), a + (.006, 0, .012), b_ + (-.02, 0, .013), b_ + (0, 0, .002)], [.004, .0068, .0062, .003], "chrome", 8)))
    side = lambda x, y: dome((x, y, 3), (0, 0, -1)); m.add(outward(tube([side(x, y) + (0, 0, .001) for x, y in ((-.352, 1.166), (-.327, 1.066), (-.302, .966), (-.276, .862))], .0068, "chrome", 6)))
    # mirror on the left front wing
    q = np.array(deck(.150, .655)) * (1, 1, -1); c = q + (0, .098, -.004); one.add(outward(tube([q - (0, .004, 0), q + (0, .006, 0), q + (0, .012, 0), q + (0, .052, -.002)], [.020, .019, .0075, .0065], "chrome", 14)))
    one.add(outward(lathe_x(c, [(.0005, .052), (.016, .049), (.032, .038), (.044, .020), (.0495, .002), (.050, -.014), (.0475, -.017)], "chrome", 26))); one.add(facing(grid([[(c[0] - .015, c[1] + r_ * np.cos(t), c[2] + r_ * np.sin(t)) for t in np.linspace(0, 2 * np.pi, 25)] for r_ in (.0476, .0005)], "steel"), c - (3, 0, 0)))
    # fine slats in front of the windscreen, wipers
    for k in range(17): z = .006 + k * .0142; x = .268 - .35 * z * z; fine.add(outward(tube([(x + .0235, top(x + .0235, z) + .0012, z), (x - .0235, top(x - .0235, z) + .0012, z)], .0026, "chrome", 4)))
    fine.add(outward(tube([(.268 - .35 * z * z, top(.268 - .35 * z * z, z) + .003, z) for z in np.linspace(0, .243, 7)], .0024, "chrome", 5)))
    ws = lambda y, z: dome((4, y, max(abs(z), .002)), (-1, 0, 0))[0]; on = lambda pts, h: [np.array([ws(y, z) + h, y, z]) for z, y in pts]
    for z0, sg in ((-.200, -1), (.290, -1)):
        b0 = np.array([.232, top(.232, z0), z0]); p, q = on([(z0 + sg * .20, .925), (z0 + sg * .10, .912)], .010); one.add(outward(tube([b0 + (0, .010, 0), (b0 + q) / 2 + (.018, .012, 0), q + (.006, 0, 0), p], [.0055, .0045, .0040, .0030], "chrome", 6))); one.add(outward(tube([b0 - (0, .003, 0), b0 + (0, .012, 0), b0 + (0, .018, 0)], [.014, .012, .006], "chrome", 12))); one.add(tube(on([(z0 + sg * .36, .938), (z0 + sg * .20, .925), (z0 + sg * .05, .912)], .0055), .0036, "ink", 5))
    # tail lamps
    def pad(loop, on, n, rows, slot):                               # a raised lens or frame: loop in 2D, on(u, v): the point on the car, n: the way out
        q = np.vstack([np.linspace(a, b_, max(1, int(np.hypot(*(np.array(b_) - a)) / .02)), endpoint=False) for a, b_ in zip(loop, list(loop[1:]) + [loop[0]])]); c = (q.min(0) + q.max(0)) / 2; wide = (q.max(0) - q.min(0)) / 2; n = np.array(n) / np.linalg.norm(n); g = []
        for inset, h in rows: k = 1 - inset / wide; g.append([np.array(on(*(c + (p - c) * k))) + h * n for p in q])
        g.append([np.mean(g[-1], 0)] * len(q)); t = grid(g, slot, closed=True); m.add(flat(t if (t.N @ n).sum() > 0 else Mesh(t.P, -t.N, t.T[:, ::-1], t.S), 38))
    aft = lambda z, y: (back_(y, z), y, z); nt = (-.886, 0, .464); box_ = lambda z0, z1, y0, y1, e=.004: [(z0 + e, y0), (z1 - e, y0), (z1, y0 + e), (z1, y1 - e), (z1 - e, y1), (z0 + e, y1), (z0, y1 - e), (z0, y0 + e)]
    pad(box_(.436, .646, .437, .494, .006), aft, nt, ((0, -.006), (0, .012), (.003, .016)), "chrome"); pad(box_(.452, .530, .4425, .4885), aft, nt, ((0, .012), (.001, .022), (.005, .026)), "amber"); pad(box_(.536, .632, .4425, .4885), aft, nt, ((0, .012), (.001, .022), (.005, .026)), "tail3")
    # boot: star, name, handle; plate, exhaust
    n = unit(np.array([[-.52, .85, 0]]))[0]; p = np.array(deck(-2.137, 0)); one.add(star(p + .004 * n, n, (.85, .52, 0), .052, "chrome", thick=.006, ring_=.055)); w = (.62, -.78, 0); words(one, hit, "300 SL", "chrome", (-2.222, float(top(-2.222, 0)), 0), (0, 0, 1), (.78, .62, 0), .024, 2.3, way=w, shear=.2, bold=.03, lift=.0035, size=.012)
    one.add(outward(tube([np.array(deck(-2.240, z)) * (1, 1, np.sign(z)) + .002 * n for z in np.linspace(-.176, .176, 16)], .0028, "chrome", 6)))
    q = [np.array([back_(y, 0) - h, y, 0]) for y, h in ((.540, .000), (.534, .012), (.515, .014), (.496, .012), (.488, .006))]; one.add(outward(tube(q, [.007, .012, .009, .008, .005], "chrome", 10)))
    xp = -2.4775; one.add(box((xp, .338, -.235), (xp + .010, .446, .235), "white")); words(one, None, "300 SL", "ink", (xp - .0014, .392, 0), (0, 0, 1), (0, 1, 0), .062, 1.15, bold=.02)
    one.add(outward(tube([(-1.60, .235, -.26), (-1.95, .225, -.27), (-2.18, .205, -.28), (-2.345, .195, -.28)], .030, "exh", 18, caps=False))); one.add(facing(grid([[(-2.343, .195 + r_ * np.sin(t), -.28 + r_ * np.cos(t)) for t in np.linspace(0, 2 * np.pi, 19)] for r_ in (.030, .025)], "exh"), (-9, .2, -.28))); one.add(facing(grid([[(-2.300, .197 + r_ * np.sin(t), -.28 + r_ * np.cos(t)) for t in np.linspace(0, 2 * np.pi, 17)] for r_ in (.029, .001)], "dark"), (-9, .2, -.28)))
    number(one, hit); i, d = cabin(top); m.add(i); one.add(d)
    global FAR, LONE; FAR = Mesh().add(front_); LONE = Mesh(); number(LONE, hit, True); LONE.add(star((1.894, .440, 0), (1, .04, 0), (0, 1, 0), .093, thick=.024, ring_=.085)); return m, fine, one

def cabin(top):
    m = Mesh()
    for q in LINING: m.add(q)
    rim = path((.17, 0), (.16, .20), (.13, .40), (.07, .555), (-.05, .610), (-.4, .620), (-.70, .616), (-.755, .58), (-.775, .50), (-.80, .44), (-.92, .43), n=3); shelf = path((-.70, .616), (-.85, .606), (-1.05, .582), (-1.25, .540), (-1.38, .495), n=3)
    m.add(tub(rim, lambda x: float(SIDEY(np.clip(x, -1.4, .1))) - .008, .215)); m.add(tub(shelf, lambda x: float(SIDEY(np.clip(x, -1.4, .1))) - .008, .735)); m.add(facing(grid([[(x, y, z) for x, y in ((.17, .212), (-.4, .212), (-.95, .220))] for z in (0, .3, .58)], "dark"), (0, 2, 0)))
    m.add(facing(grid([[(x, y, z) for x, y in ((-.90, .22), (-.97, .48), (-1.00, .72))] for z in (0, .25, .435)], "trim"), (.4, 1.8, 0)))
    m.add(facing(grid([[(x, y, min(z, w)) for x, y, w in ((-.70, .735, .61), (-1.00, .735, .585), (-1.22, .770, .54), (-1.40, .815, .48), (-1.53, .850, .40))] for z in (.0, .22, .435, .52, .61)], "trim"), (-1, 3, .2))); m.add(dash(line([(0, .200), (.19, .190), (.385, .165), (.535, .130), (.60, .09)]), (0, .13, .27, .40, .50, .59), -.075, .835)); m.add(box((-.90, .215, 0), (.02, .40, .085), "trim")); m.add(outward(tube([(-.33, .39, .0), (-.30, .50, .0)], .008, "chrome", 8))); m.add(ball((-.299, .505, 0), (.017, .017, .017), "ivory", n=8))
    q = seat(DX, DY, SEAT, False); q.S[q.S == "seat"] = "hide"; m.add(q); d = driver(DX, DY, -SEAT, "blue"); d.S[:512] = "ivory"
    for z, r_ in ((-.255, .055), (-.375, .055)):                     # speed and revs
        x, y = -.080, .775; at = lambda q, h: [(x - h, y + q * np.sin(t), z + q * np.cos(t)) for t in np.linspace(0, 2 * np.pi, 25)]
        d.add(facing(grid([at(r_ + .004, -.06), at(r_ + .003, .064), at(r_ - .001, .066)], "chrome"), (-3, y, z))); d.add(facing(grid([at(r_ - .001, .064), at(.001, .064)], "ink"), (-3, y, z)))
        for t in np.linspace(-2.2, 2.2, 9): p = np.array([x - .0652, y + .80 * r_ * np.cos(t), z + .80 * r_ * np.sin(t)]); d.add(ball(p, (.0008, .0022, .0022), "white", n=4))
        d.add(tube([(x - .0656, y, z), (x - .0656, y + .7 * r_ * np.cos(1.9 + 4 * z), z + .7 * r_ * np.sin(1.9 + 4 * z))], .0012, "white", 4))
    return m, d

def wheel(R, w, hi):                                               # about the hub, outer face towards +z: a steel wheel with slots, a chrome cap with the star
    n, lip, z = 64 if hi else 28, .207, w / 2; m = Mesh(); zr = .060
    m.add(lathe([(lip - .004, zr - .006), (lip + .008, zr + .008), (lip + .026, z - .004), (R - .045, z), (R - .018, z - .006), (R - .004, z - .022), (R, z - .045), (R, -z + .04), (R - .01, -z + .012), (lip, -z)] if hi else [(lip, zr), (lip + .03, z - .002), (R - .02, z - .004), (R, z - .035), (R, -z + .02), (lip, -z)], "tyre", n))
    m.add(lathe([(lip + .006, zr - .004), (lip + .004, zr + .003), (lip - .004, zr + .001), (lip - .009, zr - .008)] if hi else [(lip + .002, zr), (lip - .009, zr - .008)], "chrome", n))
    m.add(lathe([(lip - .009, zr - .008), (lip - .012, zr - .034), (lip - .022, zr - .044), (lip - .040, zr - .043), (lip - .050, zr - .030), (lip - .057, zr - .012), (lip - .067, zr - .006), (lip - .078, zr - .010), (lip - .090, zr - .022)] if hi else [(lip - .009, zr - .008), (lip - .020, zr - .042), (lip - .042, zr - .042), (lip - .060, zr - .008), (lip - .090, zr - .020)], "wire", n))
    m.add(lathe([(.122, zr - .020), (.1215, zr - .002), (.116, zr + .008), (.100, zr + .017), (.075, zr + .023), (.056, zr + .025), (.052, zr + .0235), (.030, zr + .0245), (.0005, zr + .025)] if hi else [(.122, zr - .018), (.115, zr + .008), (.06, zr + .024), (.0005, zr + .025)], "chrome", 44 if hi else 14))
    if hi:
        for k in range(10):                                        # slots between the dish and the rim
            t0 = k * 2 * np.pi / 10; m.add(facing(grid([[(q * np.cos(t), q * np.sin(t), zr - h) for t in np.linspace(t0 - .15, t0 + .15, 6)] for q, h in ((lip - .038, .0410), (lip - .025, .0420))], "dark"), (0, 0, 3)))
        m.add(lathe([(.0535, zr + .0252), (.0505, zr + .0252)], "ink", 40)); m.add(star((0, 0, zr + .0252), (0, 0, 1), (0, 1, 0), .047, "steel", thick=.0030, ring_=.03))
    return m

MATS = {**PC_MATS, "paint": dict(c="#5b5f64", r=.26, m=.45, paint=1), "chrome": dict(c="#d3d6da", r=.14, m=.9), "wire": dict(c="#c3c7cc", r=.24, m=.8), "gloss": dict(c="#0d0e10", r=.3, m=.05), "red": dict(c="#9c1420", r=.5, m=.0), "black": dict(c="#121315", r=.5, m=.05), "seam": dict(c="#141517", r=.95, m=0), "ink": dict(c="#0c0d0f", r=.5, m=0), "hide": dict(c="#8f1420", r=.55, m=0), "exh": dict(c="#8d8f92", r=.3, m=.7), "disc": dict(c="#55585d", r=.4, m=.35), "tail3": dict(c="#a01014", r=.12, m=0), "amber": dict(c="#c9520a", r=.12, m=0), "clear": dict(c="#d9dde2", r=.10, m=.2), "lens": dict(c="#d5dce3", r=.10, m=.55), "dash": dict(c="#5b1018", r=.55, m=0), "trim": dict(c="#7c1420", r=.7, m=0), "ivory": dict(c="#e6dcc0", r=.35, m=0), "blue": dict(c="#1c3f8f", r=.35, m=0), "white": dict(c="#eceae4", r=.4, m=0), "steel": dict(c="#aeb2b6", r=.25, m=.7)}

if __name__ == "__main__":
    glow = [[x + MOVE, y, s * z, .05, .03] for x, y, z in ((-2.29, .464, .30), (-2.20, .468, .42)) for s in (1, -1)]
    build("pc/sl300", "Mercedes-Benz 300 SL number 417, for a detailed view", dict(L=L, W=W, foot=.70, wsX=.08 + MOVE, glow=glow, mats=MATS), bodywork, canopy, extras, wheel,
        front=FRONT, rear=REAR, hi=(20000, 4600), lo=(5050, 1000, 2400), crease=1.7, move=MOVE, clear=True, far=lambda: FAR, lone=lambda: LONE)
