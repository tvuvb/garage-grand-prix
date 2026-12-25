"""Porsche 918 Spyder with its roof off, for a detailed view: written to js/models/pc/p918.js.

Sixteen photos of the road car were lined up with each other (wheels, lamp corners, shut lines, exhausts), which gives the position of each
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

L, W, MOVE = 4.58, 1.94, -.095                                     # MOVE puts the middle of the car at x = 0
FX, RX, FR, RR = 1.365, -1.365, .340, .358                        # axles and tyre radii
FRONT, REAR = (FX, FR, .812, .265), (RX, RR, .800, .325)          # hub x, y, z and tyre width
def line(pts): P = np.array(sorted(pts), float); return lambda q: np.interp(q, P[:, 0], P[:, 1])

# ── one body from nose to tail: behind the seats it climbs over two humps. Between the seats and the windscreen its middle is only there to
#    keep the curves smooth: the cockpit is cut out of it ──
XS = [2.370, 2.330, 2.26, 2.16, 2.03, 1.88, 1.70, 1.52, 1.35, 1.16, .97, .76, .52, .26, .02, -.18, -.32, -.42, -.54, -.68, -.84, -1.02, -1.20, -1.38, -1.56, -1.70, -1.82, -1.94, -2.045]
A = [0, .15, .28, .42, .56, .69, .80, .89, .955, 1]
NOSE = curve([(0, 0), (.15, .010), (.28, .035), (.42, .075), (.56, .135), (.69, .195), (.80, .252), (.89, .310), (.955, .360), (1, .402)])
NW = [1, .99, .93, .82, .64, .43, .23, .10, 0]
TAIL = curve([(0, 0), (.25, .008), (.5, .034), (.69, .078), (.80, .118), (.89, .160), (.955, .205), (1, .250)]); TW = {28: 1, 27: .80, 26: .45, 25: .18}
HALF = curve([(2.4, .845), (2.03, .848), (1.9, .872), (1.66, .912), (1.35, .930), (.95, .892), (.5, .873), (0, .873), (-.36, .885), (-.62, .900), (-1.0, .925), (-1.365, .938), (-1.62, .925), (-1.82, .885), (-2.05, .868)])
LOWZ = curve([(2.4, .840), (2.03, .842), (1.9, .868), (1.66, .922), (1.35, .952), (.95, .900), (.5, .912), (0, .930), (-.5, .945), (-1.0, .960), (-1.365, .970), (-1.62, .952), (-1.82, .880), (-2.05, .850)])
LINES = [curve(p) for p in (
    [(2.37, .440), (2.345, .475), (2.28, .515), (2.2, .547), (2.09, .578), (1.9, .622), (1.7, .672), (1.5, .720), (1.35, .752), (1.2, .783), (1.05, .797), (.8, .815), (.5, .90), (.1, 1.04), (-.2, 1.09), (-.36, 1.100), (-.62, 1.070), (-.9, .995), (-1.35, .885), (-1.6, .835), (-1.8, .799), (-2.05, .789)],
    [(2.36, .440), (2.335, .475), (2.27, .514), (2.19, .546), (2.09, .575), (1.9, .621), (1.7, .671), (1.5, .719), (1.35, .751), (1.2, .782), (1.05, .797), (.8, .815), (.5, .90), (.1, 1.04), (-.2, 1.09), (-.36, 1.104), (-.62, 1.074), (-.9, .997), (-1.35, .884), (-1.6, .834), (-1.8, .798), (-2.05, .789)],
    [(2.335, .440), (2.31, .474), (2.25, .512), (2.17, .544), (2.09, .568), (1.9, .618), (1.7, .669), (1.5, .718), (1.35, .750), (1.2, .781), (1.05, .797), (.8, .815), (.5, .90), (.1, 1.04), (-.2, 1.09), (-.36, 1.106), (-.62, 1.078), (-.9, .997), (-1.35, .880), (-1.6, .832), (-1.8, .797), (-2.05, .788)],
    [(2.295, 0.440), (2.275, 0.470), (2.216, 0.507), (2.14, .537), (2.09, .555), (1.9, .610), (1.7, .664), (1.5, .715), (1.35, .748), (1.2, .780), (1.05, .796), (.8, .813), (.5, .89), (.1, 1.02), (-.2, 1.08), (-.36, 1.098), (-.62, 1.068), (-.9, .985), (-1.35, .875), (-1.6, .831), (-1.8, .797), (-2.05, .787)],
    [(2.235, 0.435), (2.217, 0.462), (2.155, 0.500), (2.09, .530), (2.03, .562), (1.9, .607), (1.7, .668), (1.5, .720), (1.35, .752), (1.2, .776), (1.05, .792), (.6, .84), (.1, .95), (-.2, 1.02), (-.36, 1.055), (-.45, 1.055), (-.62, 1.030), (-.9, .955), (-1.35, .872), (-1.6, .832), (-1.8, .798), (-2.03, .784)],
    [(2.175, 0.41), (2.16, 0.442), (2.1, 0.489), (2.03, 0.528), (1.95, 0.58), (1.87, 0.635), (1.735, 0.7), (1.5, 0.757), (1.35, 0.78), (1.2, 0.789), (1, 0.781), (0.8, 0.77), (0.2, 0.785), (-0.2, 0.86), (-0.36, 0.93), (-0.45, 0.94), (-0.62, 0.945), (-0.9, 0.918), (-1.35, 0.876), (-1.6, 0.84), (-1.8, 0.8), (-2.01, 0.778)],
    [(2.118, 0.385), (2.106, 0.425), (2.055, 0.476), (1.98, 0.522), (1.891, 0.58), (1.8, 0.65), (1.735, 0.695), (1.6, 0.762), (1.453, 0.806), (1.3, 0.812), (1.15, 0.802), (1, 0.788), (0.8, 0.772), (0.5, 0.767), (0, 0.769), (-0.2, 0.773), (-0.36, 0.792), (-0.45, 0.815), (-0.62, 0.872), (-0.9, 0.898), (-1.35, 0.884), (-1.6, 0.842), (-1.8, 0.795), (-2, 0.765)],
    [(2.06, 0.37), (2.05, 0.41), (2.003, 0.465), (1.92, 0.518), (1.8, 0.605), (1.7, 0.682), (1.55, 0.757), (1.4, 0.789), (1.25, 0.788), (1.1, 0.772), (0.95, 0.755), (0.7, 0.743), (0.3, 0.741), (0, 0.745), (-0.36, 0.772), (-0.6, 0.82), (-1, 0.866), (-1.35, 0.866), (-1.6, 0.833), (-1.8, 0.782), (-1.95, 0.75)],
    [(2.01, 0.355), (2.002, 0.395), (1.955, 0.455), (1.85, 0.533), (1.7, 0.64), (1.55, 0.725), (1.4, 0.757), (1.25, 0.755), (1.1, 0.737), (0.95, 0.72), (0.7, 0.712), (0.3, 0.712), (0, 0.716), (-0.36, 0.745), (-0.6, 0.775), (-1, 0.818), (-1.35, 0.833), (-1.6, 0.8), (-1.8, 0.744), (-1.9, 0.728)],
    [(1.968, 0.345), (1.96, 0.385), (1.9, 0.445), (1.8, 0.521), (1.66, 0.612), (1.5, 0.692), (1.35, 0.717), (1.2, 0.71), (1, 0.69), (0.7, 0.675), (0.3, 0.676), (0, 0.682), (-0.36, 0.715), (-0.6, 0.728), (-1, 0.758), (-1.35, 0.778), (-1.6, 0.745), (-1.8, 0.69), (-1.9, 0.69)])]
DOWN = [0, .08, .20, .38, .58, .78, .92, 1]; KK = len(DOWN)
LOW = curve([(2.4, .165), (1.7, .148), (.95, .118), (-1.0, .120), (-1.72, .180), (-2.05, .190)])
END_X = [(0, .025, -.022, -.098, -.056, -.040, -.075, -.03), (0, -.008, -.020, -.030, -.040, -.030, 0, .05)]      # below the edge of the spoiler: how far each step lies ahead of it, in the middle and at the corner
END_Y = [(.789, .745, .700, .595, .470, .425, .345, .190), (.715, .690, .660, .620, .550, .420, .300, .185)]
def btop(i, j):
    a = A[j]; x = XS[i] - (NOSE(a) * NW[i] if i < 9 else 0) + (TAIL(a) * TW[i] if i in TW else 0); return x, float(LINES[j](x)), a * HALF(x)
def bskirt(i, j, k):
    x, y, z = btop(i, j); d = DOWN[k]; I, J = len(XS) - 1, len(A) - 1; a = A[j]; q = float(np.clip((a - .80) / .20, 0, 1)); side = [0, .35, .75, 1, 1, .98, .95, .92][k]; zz = z + (float(LOWZ(x)) - z) * min(side, 1) - .02 * (k == KK - 1)
    if i == I: t = float(np.clip((a - .15) / .80, 0, 1)); t = t * t * (3 - 2 * t); f = lambda E: E[0][k] * (1 - t) + E[1][k] * t; w = y - (END_Y[0][0] * (1 - t) + END_Y[1][0] * t); return x + f(END_X), f(END_Y) + w * (1 - d), z + (zz - z) * q
    if i == 0: return x + [0, .004, -.012, -.034, -.044, -.036, -.018, -.008][k] * (1 - .9 * q), y + (float(LOW(x)) - y) * d, z + (zz - z) * q
    return x, y + (float(LOW(x)) - y) * d, zz

# ── canopy: only the windscreen and its frame are left of it ──
CX = [.56, .46, .36, .26, .14]
CA = [0, .3, .6, .83, 1]
SWEEP = [-.085, -.065, -.045, -.03, 0]                            # rows bend: the top of the windscreen is an arc
CHALF = curve([(.60, .530), (.45, .552), (.3, .560), (.1, .562)])
CY = curve([(.60, 1.104), (.45, 1.130), (.30, 1.143), (.1, 1.150)])
EDGE = curve([(.6, .066), (.3, .080), (.1, .082)])                # how far the roof falls towards its edge
ROUND = curve([(0, 0), (.3, .06), (.6, .26), (.83, .58), (1, 1)])
BASE = [curve([(0, 1.300), (.3, 1.255), (.6, 1.125), (.83, .925), (1, .755)]), curve([(0, .772), (.6, .770), (1, .762)]), curve([(0, 0), (.3, .23), (.6, .46), (.83, .620), (1, .705)])]
FOOT = [.755, .56, .40, .27, .14]
def ctop(i, j): a = CA[j]; x = CX[i] + a * a * SWEEP[i]; return x, CY(x) - ROUND(a) * EDGE(CX[i]), a * CHALF(x)
def cskirt(i, j, k):
    x, y, z = ctop(i, j); t = [0, .1, .4, .7, 1][k]; a = CA[j]; I = len(CX) - 1
    if i == I: return x - .012 * t, y - .05 * t, z * (1 + .02 * t)
    if i == 0 and j < len(CA) - 1: bx, by, bz = (f(a) for f in BASE); b = .030
    else: bx, by, bz = FOOT[i], .762, .705; b = .026
    s = np.sin(np.pi * t); n = np.array([(bx - x) * (i == 0), bz - z]); n = n / max(np.hypot(*n), 1e-6); return x + (bx - x) * t + n[0] * b * s * .5, y + (by - y) * t + b * s * .6, z + (bz - z) * t + n[1] * b * s

# ── outlines: side view (x, y), from above (x, z), from the front or back (z, y); a point given twice is a sharp corner ──
sharp = lambda *p: [q for q in p for _ in (0, 1)]
WELLF = smooth_loop([(.979, .0), (.979, .0), (.979, .15), (.990, .29), (1.028, .435), (1.10, .560), (1.21, .650), (1.366, .699), (1.505, .690), (1.62, .600), (1.685, .468), (1.714, .30), (1.714, .14), (1.706, .0), (1.706, .0)], 5)
WELLR = smooth_loop([(-1.712, .0), (-1.712, .0), (-1.716, .21), (-1.725, .371), (-1.697, .533), (-1.615, .660), (-1.50, .728), (-1.37, .742), (-1.225, .710), (-1.108, .636), (-1.026, .505), (-.988, .32), (-.988, .12), (-.988, .0), (-.988, .0)], 5)
LAMP = smooth_loop([(1.722, .690), (1.740, .750), (1.795, .778), (1.880, .752), (1.965, .682), (2.045, .592), (2.090, .522), (2.094, .496), (2.070, .488), (1.985, .505), (1.880, .543), (1.780, .590), (1.732, .632)], 5)      # from above
GRILLE = smooth_loop([(.312, .345), (.312, .345), (.52, .368), (.700, .394), (.742, .392), (.752, .365), (.728, .290), (.692, .232), (.650, .213), (.55, .200), (.44, .186), (.402, .186), (.370, .225), (.335, .310)], 5)
CENTRE = smooth_loop([(0, .272), (.27, .270), (.305, .258), (.335, .225), (.395, .152), (.395, .152), (.395, .05), (.395, .05), (-.395, .05), (-.395, .05), (-.395, .152), (-.395, .152), (-.335, .225), (-.305, .258), (-.27, .270)], 4)
HAUNCH = smooth_loop([(-.520, .800), (-.540, .742), (-.528, .650), (-.480, .540), (-.400, .400), (-.315, .306), (-.225, .268), (-.05, .250), (.20, .228), (.49, .190), (.65, .166), (.866, .137)], 5, False)      # the edge of the big opening beside the door
SIDEBAY = [tuple(p) for p in HAUNCH] + [(.880, .137), (.835, .215), (.784, .32), (.784, .738), (.60, .752), (0, .765), (-.36, .785)]
DOOR = smooth_loop([(-.455, .780), (-.440, .728), (-.415, .660), (-.372, .545), (-.312, .425), (-.240, .352), (-.100, .308), (.185, .280), (.488, .263), (.735, .256), (.735, .256), (.768, .345), (.783, .470), (.780, .580), (.752, .655), (.690, .712), (.655, .755)], 5, False)
SCOOP = [(x, float(q)) for x, q in zip(np.linspace(-.409, .735, 24), curve([(-.409, .436), (-.1, .431), (.2, .412), (.4, .386), (.55, .350), (.66, .305), (.735, .256)])(np.linspace(-.409, .735, 24)))]      # the lower panel of the door turns inwards below this line
VENT = smooth_loop([(.790, .700), (.912, .708), (1.025, .708), (1.058, .697), (1.045, .672), (1.000, .640), (.930, .624), (.850, .626), (.790, .632)], 5)
DECK = smooth_loop(sharp((-.10, -.112), (-.10, .112)) + [(-.45, .118), (-.560, .134), (-.612, .160), (-.592, .205), (-.572, .270), (-.572, .340), (-.592, .405), (-.640, .446), (-.72, .458), (-1.00, .446), (-1.35, .420), (-1.775, .378), (-1.775, .378), (-1.800, .19), (-1.806, 0), (-1.800, -.19), (-1.775, -.378), (-1.775, -.378), (-.72, -.458), (-.572, -.30), (-.612, -.16), (-.45, -.118)], 5)      # from above: the open deck, with the way between the humps
SPOILER = smooth_loop([(-1.812, -.05), (-1.812, .30), (-1.800, .52), (-1.800, .52), (-1.770, .60), (-1.760, .70), (-1.782, .79), (-1.835, .860), (-1.86, .90)], 5, False)
BAND = smooth_loop(sharp((-.48, .716), (.48, .716), (.48, .768), (-.48, .768)), 2)
REARL = smooth_loop([(.425, .738), (.430, .710), (.455, .682), (.520, .668), (.62, .660), (.79, .653), (.832, .662), (.846, .695), (.842, .735), (.842, .735), (.60, .756), (.45, .764)], 5)
REARV = smooth_loop([(.500, .565), (.555, .582), (.660, .594), (.828, .612), (.828, .612), (.835, .570), (.797, .492), (.732, .446), (.640, .432), (.562, .456), (.510, .512)], 5)
DIFF = smooth_loop([(0, .345), (.30, .342), (.450, .332), (.500, .305), (.522, .262), (.545, .195), (.552, .10), (.552, .10), (-.2, .10), (-.2, .10), (-.2, .345)], 5)
def polyline(P, pts):                                              # signed distance to an open path in (u, v): its sign tells the side
    A_, B_ = np.array(pts[:-1], float), np.array(pts[1:], float); d = np.full(len(P), 9.); g = np.full(len(P), 9.)
    for a, b in zip(A_, B_): e = b - a; q = P - a; t = np.clip((q @ e) / max(e @ e, 1e-12), 0, 1); h = np.hypot(*(q - t[:, None] * e).T); n = h < d; d = np.where(n, h, d); g = np.where(n, h * np.where(e[0] * q[:, 1] - e[1] * q[:, 0] < 0, -1, 1), g)
    return g
def seam(m, pts, uv, half, slot, where, size, only=None):
    P0, P1 = np.array(pts[0], float), np.array(pts[-1], float); d0, d1 = np.array(pts[0], float) - pts[1], np.array(pts[-1], float) - pts[-2]; near = lambda P: (abs(polyline(P[:, uv], pts)) < .03) & (((P[:, uv] - P0) @ d0 <= 0) | (np.hypot(*(P[:, uv] - P0).T) > .04)) & (((P[:, uv] - P1) @ d1 <= 0) | (np.hypot(*(P[:, uv] - P1).T) > .04))
    band(m, lambda P: polyline(P[:, uv], pts), half, slot, lambda P: where(P) & near(P), size, only)
def edge(m, loop, uv, half, slot, where, size, only=None): band(m, lambda P: sdf(loop, P[:, uv[0]], P[:, uv[1]]), half, slot, lambda P: where(P) & (abs(sdf(loop, P[:, uv[0]], P[:, uv[1]])) < .03), size, only)
def band(m, g, half, slot, where, size, only=None):              # as in the kit, but leaves the mesh alone where the line is not drawn
    for sg in (half, -half): m.cut(lambda P: np.where(where(P), g(P) + sg, 1.), size=size if sg > 0 else None)
    c = np.c_[m.mid(), np.zeros(len(m.T))]; h = (abs(g(c)) < half) & where(c); m.S[h & np.isin(m.S, only) if only else h] = slot
def wells(b, depth=.05, size=.03):                                 # wheel openings, flatter on top than a circle, with a lip turned inwards
    for poly in (WELLF, WELLR):
        h = b.cut(lambda P: np.maximum(side(poly)(P), .84 - P[:, 2]), size=size); E = b.rim(h); rest = b.T[~h]; have = {(int(t[(i + 1) % 3]), int(t[i])) for t in rest for i in range(3)}; b.drop(h); E = np.array([e for e in E if e in have])
        a, c = b.P[E[:, 0]], b.P[E[:, 1]]; k = len(a); q = np.arange(k); inn = np.array([0, 0, -depth]); b.add(Mesh(np.vstack([a, c, a + inn, c + inn]), None, np.vstack([np.c_[q, q + k, q + 2 * k], np.c_[q + k, q + 3 * k, q + 2 * k]]), "black"))
TOPX, TOPZ, SIDEV = [0, 2], [2, 0], [0, 1]
dist = lambda pts, P, uv: abs(polyline(P[:, uv], np.array(pts, float)))
def dent(b, h, shift, wall, floor=None):
    top = b.take(h); n0 = len(b.P); b.pocket(h, shift, wall, floor, soft=False); k = len(top.P); still = np.linalg.norm(b.P[n0:n0 + k] - top.P, axis=1) < 9e-4; b.P[n0:n0 + k][still] = top.P[still]; w = np.arange(len(b.P)) >= n0 + k; m_ = len(b.P) - n0 - k; q = m_ // 4; W = b.P[n0 + k:].reshape(4, q, 3); near = np.linalg.norm(W[2:] - W[:2], axis=2) < 9e-4; W[2:][near] = W[:2][near]; b.P[n0 + k:] = W.reshape(-1, 3); b.N[n0:n0 + k][still] = top.N[still]
    a, c, d = (b.P[b.T[:, q]] for q in range(3)); thin = np.linalg.norm(np.cross(c - a, d - a), axis=1) < 1e-9; b.drop((b.S == wall) & thin); return b
step = lambda t: (lambda q: q * q * (3 - 2 * q))(np.clip(t, 0, 1))

FLOORM = line([(-.10, .955), (-.36, .950), (-.457, .938), (-.645, .892), (-.9, .872), (-1.2, .832), (-1.5, .795), (-1.8, .778), (-1.9, .77)]); FLOORD = line([(-.10, .14), (-.56, .130), (-.70, .105), (-.90, .070), (-1.10, .030), (-1.30, .012), (-1.9, .008)])      # the deck: height in the middle, depth below the skin at the sides
HREAR = line([(.5, -.36), (.80, -.350), (1.05, -.328), (1.2, -.312)])                                  # front edge of the humps, over the height
SCREEN = curve([(0, 1.300), (.23, 1.255), (.46, 1.125), (.62, .925), (.705, .755)])                    # foot of the windscreen, over z
def bodywork():
    b = shell(*cage(len(XS) - 1, len(A) - 1, KK - 1, btop, bskirt), 2, "paint"); clean = Mesh(b.P, b.N, b.T, b.S, b.U)
    wells(b); up = lambda P: P[:, 1] > .36; flank = lambda P: P[:, 2] > .6
    # the engine deck sinks between the humps, which are open to the back
    h = b.cut(lambda P: np.maximum(sdf(DECK, P[:, 0], P[:, 2]), .6 - P[:, 1]), "x", size=.018)
    def sink(P, N): w = step((P[:, 2] - .10) / .10); v = np.where(P[:, 0] > -.66, 1 - step((P[:, 2] - .022) / .092) * step((P[:, 0] + .66) / .05), 1.); return np.c_[0 * P[:, 0], np.minimum(((FLOORM(P[:, 0]) - P[:, 1]) * (1 - w) - FLOORD(P[:, 0]) * w) * v, -.001), 0 * P[:, 0]]
    b.refine(lambda P: np.where((sdf(DECK, P[:, 0], P[:, 2]) < .004) & (P[:, 1] > .6) & (P[:, 0] > -.70) & (P[:, 0] < -.28) & (P[:, 2] < .13), 0., 9.), .014); h = b.S == "x"; dent(b, h, sink, "wall", "mesh"); m = b.mid(); w = b.S == "wall"; b.S[w] = np.where((m[w][:, 0] > -.640) & (m[w][:, 2] < .150), "paint", "black"); b.cut(lambda P: np.maximum.reduce([-.655 - P[:, 0], P[:, 2] - .15]), "paint", ["mesh"], .02)
    # open cockpit
    open_ = lambda P: np.maximum.reduce([HREAR(P[:, 1]) - P[:, 0], P[:, 0] - SCREEN(P[:, 2]) + .010, P[:, 2] - .692, .5 - P[:, 1]]); b.drop(b.cut(open_, "gone", size=.022))
    b.cut(lambda P: np.maximum.reduce([np.interp(P[:, 1], [.80, 1.03, 1.10], [-.462, -.372, -.352]) - P[:, 0], P[:, 0] + .25, .792 - P[:, 1], .15 - P[:, 2]]), "gloss", ["paint"], .016)
    # nose
    h = b.cut(lambda P: np.where((P[:, 0] > 1.6) & (P[:, 1] > .40), sdf(LAMP, P[:, 0], P[:, 2]) - .004, 9.), "seam", size=.014); h = b.cut(lambda P: np.where((P[:, 0] > 1.6) & (P[:, 1] > .40), sdf(LAMP, P[:, 0], P[:, 2]), 9.), "lampbox", size=.014); cover = b.take(h); cover.S[:] = "cover"; b.pocket(h, move(-.045, -.058, 0), "black", "black")
    nose = lambda poly, r=0.: lambda P: np.maximum.reduce([sdf(poly, P[:, 2], P[:, 1]) - r, 1.90 - P[:, 0]])
    h = b.cut(nose(GRILLE), "x", size=.014); b.pocket(h, lambda P, N: np.c_[-.10 + .05 * np.clip((.45 - P[:, 2]) / .14, 0, 1), 0 * P[:, 0], 0 * P[:, 0]], "well", "dark", soft=True); w = b.S == "well"; m = b.mid()[w]; b.S[w] = np.where((m[:, 2] < .50) | (m[:, 1] < .235), "paint", "black")
    h = b.cut(nose(CENTRE, .016), "black", ["paint"], .014); h = b.cut(nose(CENTRE), "x", size=.014); b.pocket(h, move(-.20, .02, 0), "black", "dark", soft=True)
    lid = smooth_loop([(2.205, -.05), (2.202, .08), (2.182, .20), (2.135, .315), (2.090, .376), (2.090, .376), (2.058, .45), (2.032, .512)], 5, False); seam(b, lid, TOPX, .0018, "seam", up, .014, ["paint"]); seam(b, [(1.925, .572), (1.88, .579), (1.80, .584)], SIDEV, .0022, "seam", lambda P: P[:, 2] > .73, .014, ["paint"])
    b.cut(lambda P: np.maximum(sdf(smooth_loop(sharp((1.816, .583), (1.684, .584), (1.684, .559), (1.816, .559)), 2), P[:, 0], P[:, 1]), .6 - P[:, 2]), "black", ["paint"], .012)
    # doors: they lie deeper and deeper behind the edge of the haunch; dark air intake between the two
    def hollow(P, N): go = step((.784 - P[:, 0]) / 1.24) ** .8; room = np.interp(P[:, 0], [-.52, -.36, 0, .60, .784], [.800, .785, .765, .752, .738]) - P[:, 1]; high = step((room - .004) / .10); low_ = step((np.interp(P[:, 0], *np.array(SCOOP).T) - P[:, 1]) / .035) * step((.784 - P[:, 0]) / .34); return np.c_[0 * P[:, 0], 0 * P[:, 0], -.115 * go * np.maximum(high, step((-.28 - P[:, 0]) / .20) * step((room - .004) / .045)) - .050 * low_]
    h = b.cut(lambda P: np.maximum(sdf(SIDEBAY, P[:, 0], P[:, 1]), .72 - P[:, 2]), "x", size=.017); crease = lambda P, d: np.maximum.reduce([sdf(SIDEBAY, P[:, 0], P[:, 1]) - .02, .68 - P[:, 2], P[:, 1] - np.interp(P[:, 0], *np.array(SCOOP).T) + d]); [b.cut(lambda P, d=d: crease(P, d), "x", ["x"], size=.013) for d in (.001, .018, .036)]; h = b.S == "x"; dent(b, h, hollow, "wall", "door"); w = b.S == "wall"; m = b.mid()[w]; b.S[w] = np.where(m[:, 0] < -.27, "black", "paint")
    b.cut(lambda P: np.maximum.reduce([np.interp(P[:, 0], [.60, .735, .87], [.17, .250, .137]) * 0 + P[:, 1] - np.interp(P[:, 0], [.60, .735, .88], [.170, .252, .130]), .60 - P[:, 0], P[:, 0] - .88]), "black", ["door"], .012); b.S[b.S == "door"] = "paint"
    seam(b, DOOR, SIDEV, .0022, "seam", lambda P: P[:, 2] > .70, .014, ["paint"]); seam(b, [(1.055, .586), (.90, .587), (.783, .587)], SIDEV, .0018, "seam", flank, .016, ["paint"])
    h = b.cut(lambda P: np.maximum(sdf(smooth_loop([(-.462, .748), (-.462, .748), (-.405, .742), (-.405, .742), (-.375, .672), (-.352, .640), (-.372, .636), (-.410, .672)], 4), P[:, 0], P[:, 1]), .7 - P[:, 2]), "x", ["paint", "seam"], .010) & (b.S == "x"); b.S[h] = "black"
    h = b.cut(lambda P: np.maximum(sdf(VENT, P[:, 0], P[:, 1]), .7 - P[:, 2]), "x", ["paint"], .014) & (b.S == "x"); b.cut(lambda P: np.maximum.reduce([sdf(VENT, P[:, 0], P[:, 1]) - .02, .850 + 1.5 * (.700 - P[:, 1]) - P[:, 0], .68 - P[:, 2]]), "y", ["x"], .012); h = np.isin(b.S, ["x", "y"])
    dent(b, h, lambda P, N: np.c_[0 * P[:, 0], -.004 * step((P[:, 0] - .80) / .2), -.055 * step((P[:, 0] - .795) / .20)], "wall"); w = b.S == "wall"; b.S[w] = np.where(b.mid()[w][:, 0] > .90, "dark", "paint"); b.S[b.S == "x"] = "paint"; b.S[b.S == "y"] = "dark"
    # shut lines of the rear clam, beside the spoiler, and from the arch to the tail lamp
    seam(b, smooth_loop([(-.612, 1.075), (-.655, 1.02), (-.735, .92), (-.790, .865), (-.790, .82), (-.800, .775), (-.845, .705), (-.905, .650), (-.960, .622), (-1.075, .618)], 5, False), SIDEV, .0022, "seam", lambda P: P[:, 2] > .46, .015, ["paint"]); seam(b, [(-1.60, .672), (-1.70, .668), (-1.85, .660)], SIDEV, .0022, "seam", lambda P: P[:, 2] > .84, .015, ["paint"]); seam(b, SPOILER, TOPX, .0026, "seam", lambda P: P[:, 1] > .70, .015, ["paint"])
    # tail: lamps joined by a black band, large vents, room for the diffuser
    rear = lambda poly, x=-1.76, r=0.: lambda P: np.maximum(sdf(poly, P[:, 2], P[:, 1]) - r, P[:, 0] - x + .6 * np.maximum(P[:, 2] - .8, 0))
    b.cut(lambda P: np.maximum(rear(BAND, -1.98)(P), -P[:, 1] + .70), "black", ["paint"], .014); h = b.cut(rear(REARL, -1.80, .005), "black", ["paint"], .014); b.cut(rear(REARL, -1.80), "tail2", ["black"], .014)
    h = b.cut(rear(REARV, -1.80, .004), "black", ["paint"], .014); h = b.cut(rear(REARV, -1.80), "x", size=.014); b.pocket(h, move(.075, .0, -.015), "dark", "mesh", soft=True)
    b.drop(b.cut(rear(DIFF, -1.70), "gone", size=.016))
    return b.clean(), cover, clean

PILLAR = line([(1.062, .528), (1.02, .556), (.90, .626), (.80, .672), (.76, .688)])
OPENF = curve([(.70, .690), (.755, .640), (.857, .540), (.986, .405), (1.04, .362), (1.09, .340), (1.2, .335)])      # rear edge of the frame, over the height
LINING = []; DY, SEAT = -.020, .345
def canopy():
    c = shell(*cage(len(CX) - 1, len(CA) - 1, 4, ctop, cskirt), 2, "paint"); smooth = Mesh(c.P, c.N, c.T, c.S, c.U)
    c.drop(c.cut(lambda P: P[:, 0] - OPENF(P[:, 1]), "gone", size=.02)); c.cut(lambda P: np.maximum(P[:, 0] - OPENF(P[:, 1]) - .026, 0 * P[:, 0] - 1), "black", ["paint"], .012)
    top_ = lambda P: .548 - .30 * P[:, 2] ** 2 - P[:, 0]; head = lambda P: np.maximum.reduce([top_(P), P[:, 2] - PILLAR(P[:, 1])]); c.cut(head, "gloss", size=.02); c.cut(lambda P: np.maximum.reduce([head(P) + .014, P[:, 0] - SCREEN(P[:, 2]) + .030]), "window", size=.025)
    tri = lambda P: np.maximum.reduce([P[:, 0] - np.interp(P[:, 1], [.76, .80, .89, 1.0], [.690, .660, .560, .42]), .5 - P[:, 2]]); c.cut(tri, "black", ["paint"], .014)
    LINING[:] = [lining(c, lambda p: p[:, 1] > .74, n=900)]; return c.clean(), smooth

def cabin(top, clean):
    m = Mesh()
    for q in LINING: m.add(q)
    P = clean.mid(); h = clean.take((P[:, 0] < HREAR(P[:, 1]) + .01) & (P[:, 0] > -.52) & (P[:, 1] > .72) & (P[:, 2] < .74) & (P[:, 2] > .13)); m.add(simplify(Mesh(h.P - .014 * h.N, -h.N, h.T[:, ::-1], "trim"), 700, .05, 1.2, .3))      # the humps from inside
    rim = path((1.27, 0), (1.22, .22), (1.09, .45), (.90, .61), (.74, .675), (.5, .688), (.2, .688), (-.1, .688), (-.40, .688), n=4); m.add(tub(rim, lambda x: .748)); m.add(facing(grid([[(x, y, z) for y, z in ((.690, .640), (.752, .655), (.766, .674), (.762, .694))] for x in (.70, .5, .3, .1, -.1, -.3, -.42)], "trim"), (.4, 2, 0)))
    m.add(facing(grid([[(1.27, .16, z), (.5, .16, z), (-.46, .16, z)] for z in (0, .3, .68)], "dark"), (.4, 2, 0)))
    m.add(facing(grid([[(-.42 - .05 * t, .16 + (min(1.09, (float(FLOORM(-.45)) if z < .115 else top(-.46, z)) - .018) - .16) * t, z) for t in (0, .5, 1)] for z in (0, .06, .110, .125, .2, .3, .4, .48, .55, .62, .69)], "trim"), (.6, .6, 0)))
    hoop = [(HREAR(y) - .035, y, z) for z, y in [tuple(q) for q in smooth_loop([(.150, .80), (.150, .93), (.165, 1.020), (.215, 1.066), (.31, 1.076), (.41, 1.062), (.480, 1.010), (.530, .93), (.565, .80)], 4, False)]]; m.add(outward(tube(hoop, .021, "black", 10)))
    m.add(dash(SCREEN, (0, .15, .3, .42, .54, .62), .73, .710)); m.add(box((-.25, .16, 0), (.74, .37, .10), "dash")); m.add(tube([(.30, .36, .0), (.31, .43, .0)], .007, "steel", 6))
    q = seat(0, DY, SEAT, "black"); q.S[q.S == "seat"] = "hide"; m.add(q); m.add(ball((-.265, .930, SEAT), (.060, .105, .125), "hide", n=12))
    return m, driver(0, DY, -SEAT, "lime").add(wiper(top, path((1.215, -.02), (1.190, .16), (1.105, .38)), path((1.235, -.06), (1.180, .20), (1.055, .46))))

# ── lettering: every point is thrown onto the car along `way`, then lifted a little. at: the middle of the word ──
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
CREST = np.array([(-.40, .52), (0, .58), (.40, .52), (.42, .05), (.30, -.32), (0, -.58), (-.30, -.32), (-.42, .05)], float)
def shield(m, hit, at, right, up, h, way, k=1., lift=.003):      # the crest: a gold shield, red bars and black antlers in its quarters, a dark middle
    fan = np.array([(0, i, i + 1) for i in range(1, 7)]); r, u = unit(np.array([right], float))[0], unit(np.array([up], float))[0]; bit = lambda pts, s, d: words(m, hit, (np.array(pts, float) - np.mean(pts, 0), np.array([(0, i, i + 1) for i in range(1, len(pts) - 1)])), s, np.array(at) + r * np.mean(pts, 0)[0] * h + u * np.mean(pts, 0)[1] * h, right, up, h, 1, way, lift=lift + d, size=.04)
    words(m, hit, (CREST, fan), "gold", at, right, up, h, 1, way, lift=lift, size=.03)
    for s in (1, -1):
        for y in (0, .12): bit([(s * a, b) for a, b in ((.04, .08 + y), (.36, .08 + y), (.36, .14 + y), (.04, .14 + y))] if s > 0 else [(-a, b) for a, b in ((.04, -.12 - y), (.28 - y * .6, -.12 - y), (.28 - y * .6, -.18 - y), (.04, -.18 - y))], "red", .0012)
        for y in (0, .12): bit([(-s * a, b) for a, b in ((.06, .10 + y), (.34, .13 + y), (.34, .16 + y), (.06, .14 + y))] if s > 0 else [(a, b) for a, b in ((.05, -.12 - y), (.27 - y * .6, -.10 - y), (.27 - y * .6, -.13 - y), (.05, -.16 - y))], "ink", .0012)
    bit([(-.13, .16), (.13, .16), (.13, -.06), (0, -.20), (-.13, -.06)], "gold", .0020); bit([(-.05, .10), (.06, .08), (.05, -.08), (-.04, -.10)], "ink", .0030); bit([(-.34, .40), (.34, .40), (.34, .46), (0, .51), (-.34, .46)], "ink", .0012)

# ── parts bolted on ──
def extras(clean, roof):
    ray = finder(clean, roof, flipz(clean), flipz(roof)); body = finder(clean); top = lambda x, z: ray((x, 3, max(abs(z), .002)), (0, -1, 0))[1]; low = lambda x, z: body((x, 3, max(z, .002)), (0, -1, 0))[1]; m, fine, one = Mesh(), Mesh(), Mesh()
    hit = lambda o, d: ray(tuple(o), tuple(d)); sq = lambda w, h: (np.array([(-w, -h), (w, -h), (w, h), (-w, h)], float) / 2, np.array([(0, 1, 2), (0, 2, 3)])); out = lambda x, y: ray((x, y, 3), (0, 0, -1))[2]; T_ = np.linspace(0, 2 * np.pi, 25)
    # splitter: along each front corner, then up and over the middle opening; a thin blade below
    e3 = path((2.392, 0, .262), (2.386, .14, .260), (2.366, .250, .256), (2.348, .298, .238), (2.326, .340, .200), (2.306, .380, .168), (2.284, .425, .158), (2.250, .485, .159), (2.190, .575, .160), (2.120, .675, .158), (2.045, .765, .155), (1.965, .822, .151), (1.85, .868, .150), (1.708, .908, .150), n=3); S = lambda dx, dy, k=0: np.c_[e3[:, 0] + dx - k * .10, e3[:, 2] + dy, e3[:, 1] * (1 - .035 * k)]
    m.add(outward(grid(np.stack([S(0, .016, 1), S(-.010, .014), S(.008, .006), S(.012, -.004), S(.006, -.018), S(0, -.020, 1)], 1), "gloss", closed=True, caps=True)))
    m.add(outward(grid([[(xf + dx, y + dy, z) for dx, dy in ((-.09, .010), (-.008, .010), (.006, .002), (.004, -.010), (-.09, -.012))] for z, xf, y in ((0, 2.400, .152), (.15, 2.388, .152), (.28, 2.350, .152), (.36, 2.318, .154), (.41, 2.290, .156))], "gloss", closed=True, caps=True)))
    for y in (.200, .235): m.add(outward(grid([[(xf - .06 + dx, y + dy, z) for dx, dy in ((-.03, .004), (.004, .003), (.004, -.003), (-.03, -.004))] for z, xf in ((0, 2.33), (.15, 2.32), (.29 if y > .22 else .33, 2.27))], "black", closed=True)))
    for k in range(4):                                             # slats in the outer openings
        y = .235 + .040 * k; m.add(outward(grid([[(float(np.interp(z, [.36, .55, .74], [2.215, 2.120, 2.015])) + dx, y + .10 * (z - .36) + dy, z) for dx, dy in ((-.05, .010), (0, .004), (0, -.004), (-.05, .002))] for z in np.linspace(.385 + .022 * (3 - k), .690 + .014 * k, 5)], "black", closed=True)))
    m.add(facing(grid([[(x, y, z) for x, y in ((q, .125), (.3, .110), (-1.60, .120), (-1.85, .200))] for z, q in ((0, 2.20), (.4, 2.18), (.7, 2.00), (.80, 1.70))], "dark"), (0, -9, 0)))
    # engine deck: silver slatted cover, exhausts in black fairings, frames in the mesh
    deck = lambda x, z: float(FLOORM(x)) if z < .10 else (low(x, z) - float(FLOORD(x)) if z > .20 else float(FLOORM(x)) * (1 - (z - .1) * 10) + (low(x, z) - float(FLOORD(x))) * (z - .1) * 10)
    wid = curve([(-.895, .070), (-.93, .104), (-1.0, .116), (-1.25, .102), (-1.44, .080), (-1.505, .056), (-1.522, .030), (-1.530, .002)]); cov = lambda x, t: (x, float(FLOORM(x)) + .012 + .030 * np.sqrt(max(0, 1 - (t * .97) ** 2)) * min(1, (x + 1.53) / .10, (-.885 - x) / .05), t * float(wid(x)))
    m.add(facing(grid([[cov(x, t) for t in (0, .25, .5, .75, .92, 1)] + [(x, float(FLOORM(x)) - .004, float(wid(x)))] for x in (-.895, -.915, -.95, -1.0, -1.1, -1.2, -1.3, -1.4, -1.46, -1.50, -1.522, -1.530)], "plenum"), (-1.2, 9, 0)))
    for k in range(5): t = .10 + .19 * k; m.add(facing(grid([[np.array(cov(x, t + s)) + [0, .0016, 0] for s in (-.042, .042)] for x in (-.965, -1.05, -1.15, -1.25, -1.35, -1.42)], "dark"), (-1.2, 9, 0)))
    pod = lambda x, z0, w, h: [(x, deck(x, z0) + h * max(np.sin(t), 0) ** .7 - .012 * (np.sin(t) <= 0.01), z0 + w * np.cos(t)) for t in np.linspace(0, np.pi, 11)]
    m.add(facing(grid([pod(x, z, w, h) for x, z, w, h in ((-.66, .335, .030, .012), (-.70, .333, .050, .050), (-.78, .327, .062, .076), (-.86, .319, .068, .092), (-.905, .315, .068, .092))], "gloss"), (-1, 9, .3)))
    m.add(facing(grid([[(x, deck(x, z0) + dy, z0 + w * q) for q, dy in ((-1, -.006), (-.98, .012), (-.80, .012), (-.70, .004), (0, .002), (.70, .004), (.80, .012), (.98, .012), (1, -.006))] for x, z0, w in ((-.955, .310, .068), (-.98, .307, .069), (-1.12, .296, .066), (-1.27, .283, .060), (-1.32, .279, .054))], "tray"), (-1, 9, .3))); m.add(facing(grid([[(x, deck(x, .279) + dy, .279 + .054 * q) for q in (-1, -.5, 0, .5, 1)] for x, dy in ((-1.315, .012), (-1.335, .010), (-1.337, -.008))], "tray"), (-3, 9, .3)))
    ax = unit(np.array([(-1, .42, -.05)], float))[0]; e1 = unit(np.array([np.cross(ax, (0, 1, 0))]))[0]; e2 = np.cross(e1, ax); at = np.array([-.905, .957, .314]); ring = lambda d, r: [at + ax * d + r * (np.cos(t) * e1 * 1.0 + np.sin(t) * e2 * 1.05) for t in T_[:-1]]
    m.add(outward(grid([ring(.004, .049), ring(.016, .049), ring(.024, .052), ring(.026, .056), ring(.018, .061), ring(-.02, .062), ring(-.02, .055)], "steel", closed=True))); m.add(facing(grid([ring(.006, .0492) + [ring(.006, .0492)[0]], ring(-.08, .0480) + [ring(-.08, .0480)[0]]], "dark"), tuple(at))); m.add(facing(grid([[at - ax * .06 + r * (np.cos(t) * e1 + np.sin(t) * e2) for r in (.001, .050)] for t in T_], "dark"), tuple(at + ax * 3)))
    for a, b_, w in (((-.665, .150), (-1.80, .125), .007), ((-1.02, .432), (-1.77, .366), .005)): m.add(outward(tube([(x, deck(x, z) + .002, z) for x, z in (np.array(a) * (1 - t) + np.array(b_) * t for t in np.linspace(0, 1, 9))], w, "black", 6)))
    # tail: lamp, letters, plate, reflector
    back = lambda y, z: body((-4, y, max(z, .002)), (1, 0, 0))[0]
    for y0, y1, z0, z1, s in ((.692, .728, .452, .812, "gloss"), (.668, .680, .490, .826, "tail")): fine.add(facing(grid([[(back(y, z) - .005, y, z) for y in (y0, .5 * (y0 + y1), y1)] for z in np.linspace(z0, z1, 12)], s), (-9, .7, 1.2)))
    fine.add(facing(grid([[(back(y, z) - .004, y, z) for y in (.745, .755)] for z in np.linspace(-.17, .17, 9)], "tail2"), (-9, .8, 0)))
    for k, ch in enumerate("PORSCHE"): z = (3 - k) * -.077; words(one, hit, ch, "silver", (-3, .690, z), (0, 0, 1), (0, 1, 0), .018, 2.3, (1, 0, 0), bold=.02, lift=.004)
    words(one, hit, "918 Spyder", "lime", (-3, .660, .0), (0, 0, 1), (0, 1, 0), .027, 1.35, (1, 0, 0), shear=.35, bold=.012, lift=.004)
    lo_, hi_ = (min(back(y, z) for z in (0, .12, .24)) - .008 for y in (.430, .540)); mid_ = min(back(.485, z) for z in (0, .12, .24)) - .006; bow = min(0, mid_ - .5 * (lo_ + hi_)); lo_ += bow; hi_ += bow
    m.add(outward(prism([(lo_ + .03, .430), (lo_, .430), (hi_, .540), (hi_ + .03, .540)], lambda u, v, w: (u, v, w), "black", .235))); words(one, None, "918", "white", (.5 * (lo_ + hi_) - .0035, .485, 0), (0, 0, 1), ((hi_ - lo_) / .11, 1, 0), .062, 1.35, bold=.03)
    m.add(outward(prism([(2.300, .270), (2.352, .270), (2.352, .372), (2.300, .372)], lambda u, v, w: (u, v, w), "black", .165))); words(one, None, "918", "white", (2.3555, .321, 0), (0, 0, -1), (0, 1, 0), .058, 1.35, bold=.03)
    # diffuser: a rolled carbon edge, three pairs of fins, a clear light in the middle
    prof = [(0, -2.124, .345), (.20, -2.118, .344), (.36, -2.104, .340), (.450, -2.088, .332), (.500, -2.074, .305), (.522, -2.062, .262), (.545, -2.036, .180)]
    m.add(facing(grid([[(x + .02, y + .004, z), (x - .012, y + .001, z), (x - .016, y - .012, z), (x + .01, y - .030 * (y > .3), z - .016 * (y <= .31))] for z, x, y in prof], "gloss"), (-9, .1, 0))); m.add(facing(grid([[(x + .01, y - .030, z), (x + .16, y - .05, z), (-1.75, .17, z), (-1.60, .12, z)] for z, x, y in prof], "dark"), (-3, -2, 0)))
    m.add(outward(prism([(-2.066, .30), (-2.034, .172), (-1.70, .150), (-1.70, .24), (-1.95, .30)], lambda u, v, w: (u, v, .530 + w), "black", .014)))
    for z, x0 in ((.362, -2.090),): m.add(outward(prism([(x0, .325), (x0 + .045, .176), (-1.75, .125), (-1.75, .24)], lambda u, v, w: (u, v, z + w), "black", .008)))
    m.add(outward(grid([[(x, y, z) for x, y in ((-1.75, .190), (xr, .254), (xr - .006, .248), (xr, .240), (-1.75, .176))] for z, xr in ((0, -2.086), (.36, -2.074), (.52, -2.044))], "black", closed=True)))
    fine.add(outward(grid([[(-2.127 + 2 * z * z * .2 + dx, .327 + y * h, z) for dx, y in ((.03, 1), (-.004, 1), (-.008, 0), (-.004, -1), (.03, -1))] for z, h in ((0, .016), (.10, .015), (.145, .010), (.158, .004))], "lens", closed=True, caps=True)))
    # wheel-well walls
    for poly, zi in ((WELLF, .54), (WELLR, .50)):
        cx = FX if poly is WELLF else RX; arc = [(x + .012 * np.sign(x - cx), max(y, float(LOW(x)) + .012) + (.010 if y > .3 else 0)) for x, y in poly]; rows = [[(x, min(y, float(low(x, z)) - .016), z) for x, y in arc] for z in (.90, .80, .70, .60, zi)]; m.add(grid(rows, "dark")); m.add(grid([[(x, min(y, float(LOW(x)) + .012), zi) for x, y, _ in rows[-1]], rows[-1]], "dark"))
    # mirrors
    mc = np.array([.545, .813, .920]); mr = lambda x, q: [(x + .22 * (np.cos(t) * .088) * q, mc[1] + .058 * q * np.sign(np.sin(t)) * abs(np.sin(t)) ** .8 + .10 * np.cos(t) * .088 * q, mc[2] + .092 * q * np.sign(np.cos(t)) * abs(np.cos(t)) ** .85) for t in T_[:-1]]
    m.add(outward(grid([mr(x, q) for x, q in ((.650, .10), (.642, .38), (.620, .68), (.588, .88), (.545, .99), (.500, 1.0), (.484, .94))], "paint", closed=True, caps=True))); m.add(facing(grid([[tuple(np.array(p) - [.003, 0, 0]) for p in mr(.484, .84) + mr(.484, .84)[:1]], [(.481, mc[1], mc[2])] * 25], "mirror"), (-9, .82, .93)))
    m.add(outward(grid([[(x + a * w, y, z + b * .5 * w) for a, b in ((1, 0), (.5, 1), (-.5, 1), (-1, 0), (-.5, -1), (.5, -1))] for x, y, z, w in ((.565, .795, .885, .030), (.610, .772, .855, .024), (.660, .748, .822, .024), (.692, .715, .790, .034))], "paint", closed=True, caps=True)))
    # lamps: four round lights in a bright frame above a black lower part with its small slats
    pit = lambda x, z, d: (x, float(low(x, z)) - d, z); tilt = .42
    disc = lambda c, r, u: [(c[0] + r * np.sin(q) + tilt * u, c[1] + u - tilt * r * np.sin(q) * .9, c[2] + r * np.cos(q)) for q in T_]
    fr = smooth_loop([(1.731, .655), (1.730, .720), (1.762, .763), (1.832, .753), (1.910, .703), (1.950, .635), (1.950, .550), (1.890, .543), (1.800, .575), (1.746, .614)], 4); c0 = fr.mean(0) if hasattr(fr, "mean") else np.mean(fr, 0); fr = np.array([tuple(q) for q in fr] + [tuple(fr[0])])
    fine.add(facing(grid([[pit(c0[0] + (x - c0[0]) * q, c0[1] + (z - c0[1]) * q, d) for x, z in fr] for q, d in ((1.0, .016), (.97, .014), (.90, .020), (.86, .040), (.4, .046), (.01, .046))], "housing"), (3, 6, .7)))
    for x, z in ((1.805, .625), (1.770, .702), (1.885, .592), (1.850, .668)):
        c = pit(x, z, .036); fine.add(facing(grid([disc(c, .0285, -.006), disc(c, .0280, .010), disc(c, .0235, .010), disc(c, .0220, .004)], "steel"), (c[0] + 3, c[1] + 6, z))); fine.add(facing(grid([disc(c, .0220, .004), disc(c, .015, .010), disc(c, .0005, .013)], "lamp"), (c[0] + 3, c[1] + 6, z)))
    for k in range(3): fine.add(facing(grid([[pit(1.990 + .020 * k + dx, z, .034) for dx in (0, .010)] for z in (.565 - .010 * k, .600 - .012 * k, .632 - .016 * k)], "amber" if k == 0 else "steel2"), (3, 6, .6)))
    # small things: side lights, round badge, crest, script
    strip = lambda x0, x1, y0, y1, s: fine.add(outward(grid([[(x, y, max(out(x, y), out(x, .5 * (y0 + y1))) + d) for y, d in ((y0, -.01), (y0 + .003, .004), (y1 - .003, .004), (y1, -.01))] for x in np.linspace(x0, x1, 9)], s, closed=True, caps=True))); strip(1.690, 1.812, .563, .579, "amber")
    shield(one, hit, (2.085, 3, 0), (0, 0, -1), (-1, 0, .0), .070, (0, -1, 0), lift=.003)
    bx, by = -.515, .951; P0 = np.array([bx, by, out(bx, by)]); q1, q2 = (np.array([x, y, out(x, y)]) - P0 for x, y in ((bx + .03, by), (bx, by + .03))); u1 = unit(np.array([q1]))[0]; nn = unit(np.array([np.cross(q1, q2)]))[0]; u2 = np.cross(nn, u1); circ = lambda r, d: [P0 + nn * d + r * (np.cos(t) * u1 + np.sin(t) * u2) for t in T_]
    fine.add(facing(grid([circ(.066, -.012), circ(.066, .005), circ(.060, .009), circ(.050, .008), circ(.047, .003)], "steel"), tuple(P0 + nn * 5))); fine.add(facing(grid([circ(.047, .003), circ(.001, .003)], "black"), tuple(P0 + nn * 5))); fine.add(facing(Mesh(np.array([P0 + nn * .008 + a * u1 + b_ * u2 for a, b_ in ((-.050, -.013), (.050, -.013), (.050, .013), (-.050, .013))]), None, np.array([(0, 1, 2), (0, 2, 3)]), "steel"), tuple(P0 + nn * 5)))
    for d in (1, -1): words(one, hit, "e-hybrid", "lime", (.905, .563, 1.2 * d), (d, 0, 0), (0, 1, 0), .026, 1.45, (0, 0, -d), shear=.35, bold=.014, lift=.003)
    inside, his = cabin(top, clean); fine.add(inside); one.add(his)
    # the light model: no roof, so it needs seats and a wall behind them; plain lamps
    global FAR; FAR = simplify(inside, 420, .08, 1.9, -.2)
    FAR.add(facing(grid([[pit(c0[0] + (x - c0[0]) * q, c0[1] + (z - c0[1]) * q, .040) for x, z in fr[::4]] for q in (1.0, .01)], "housing"), (3, 6, .7)))
    for x, z in ((1.805, .625), (1.770, .702), (1.885, .592), (1.850, .668)): FAR.add(facing(grid([[tuple(p) for p in disc(pit(x, z, .026), q, 0)[::3]] for q in (.026, .0005)], "lens"), (x + 3, 7, z)))
    m.P[:, 2] = np.maximum(m.P[:, 2], 0); return m, fine, one

def clamp(z, R, rear):                                             # a long brake caliper, at the back of the front disc and the front of the rear one
    a = np.linspace(-.66, .66, 13) + (0 if rear else np.pi); mid = 0 if rear else np.pi; full = lambda t: .72 + .28 * np.clip((.66 - abs(t - mid)) / .16, 0, 1) - .06 * (abs(t - mid) < .06)
    return flat(outward(grid([[(r_ * np.cos(t), r_ * np.sin(t), z + q) for r_, q in ((R - .062 * full(t), -.155), (R - .062 * full(t), -.088), (R - .040 * full(t), -.074), (R + .004, -.074), (R + .022 * full(t), -.090), (R + .022 * full(t), -.155))] for t in a], "caliper", closed=True, caps=True)))
def wheel(R, w, hi):                                               # about the hub, outer face towards +z: ten pairs of thin spokes that open out before the rim
    rear = w > .3; n, lip, z = 72 if hi else 28, .282 if rear else .270, w / 2; back = z - .018; m = Mesh()
    m.add(lathe([(lip - .004, z - .014), (lip + .008, z - .003), (R - .022, z), (R - .010, z - .008), (R - .003, z - .024), (R, z - .05), (R, -z + .04), (R - .01, -z + .012), (lip, -z)] if hi else [(lip, z - .008), (R - .02, z), (R, z - .03), (R, -z + .02), (lip, -z)], "tyre", n))
    m.add(lathe([(lip + .003, z - .008), (lip - .002, z - .002), (lip - .009, z - .004), (lip - .012, z - .012)] if hi else [(lip + .002, z - .006), (lip - .012, z - .006)], "rim", n)); m.add(lathe([(lip - .012, z - .012), (lip - .018, z - .034), (lip - .024, z - .090), (lip - .034, -z + .05)] if hi else [(lip - .012, z - .006), (lip - .024, z - .06), (lip - .034, -z + .06)], "black", n)); m.add(lathe([(lip - .03, -z + .05), (.02, -z + .05)], "dark", n // 2))
    k_ = lip / .270; rows_ = ((.048, .0065, .0050, -.026, .020), (.075, .0100, .0052, -.020, .020), (.120, .0135, .0052, -.016, .020), (.165, .0165, .0052, -.013, .020), (.192, .0190, .0054, -.011, .019), (.208, .0275, .0066, -.010, .018), (.222, .0385, .0066, -.009, .017), (.270, .0400, .0054, -.006, .014)) if hi else ((.048, .0065, .0055, -.026, .018), (.180, .0180, .0060, -.012, .018), (.222, .0385, .0070, -.009, .016), (.270, .0400, .0060, -.006, .014))
    for k in range(10):
        t0 = k * 2 * np.pi / 10 + np.pi / 2; c, s = np.cos(t0), np.sin(t0)
        for sg in (1, -1):
            rows = []
            for r, off, half, dz, th in rows_: r *= k_; o = sg * off * k_; rows.append([(r * c - (o + a * half) * s, r * s + (o + a * half) * c, back + dz + b * th) for a, b in ((-1.2, -1), (-1, 0), (1, 0), (1.2, -1))])
            g = grid(rows, "rim", closed=True); g = g if (g.N[:, 2] * (g.P[:, 2] - back + .02)).sum() > 0 else Mesh(g.P, -g.N, g.T[:, ::-1], g.S); m.add(flat(g, 50))
    m.add(outward(tube([(0, 0, back - .07), (0, 0, back - .030), (0, 0, back - .024)], [.060, .058, .050], "black", 30 if hi else 10))); m.add(lathe([(.048, back - .026), (.046, back - .012), (.038, back - .010), (.036, back - .016), (.002, back - .016)], "rim" if hi else "black", 30 if hi else 10)); m.add(lathe([(.033, back - .0155), (.032, back - .012), (.001, back - .011)], "black", 24 if hi else 9))
    if hi: m.add(facing(Mesh(np.array([(0, 0, back - .0095)] + [(u * .036, v * .036, back - .0095) for u, v in CREST]), None, np.array([(0, i + 1, (i + 1) % 8 + 1) for i in range(8)]), "gold"), (0, 0, 9))); m.add(facing(Mesh(np.array([(u * .036, v * .036, back - .0085) for u, v in ((-.13, .16), (.13, .16), (.13, -.06), (0, -.20), (-.13, -.06))]), None, np.array([(0, 1, 2), (0, 2, 3), (0, 3, 4)]), "ink"), (0, 0, 9)))
    if hi:
        zb = back + .010; Rb = .205 if not rear else .198; m.add(brake(zb, R=Rb, r=.11, grooves=0)); m.add(clamp(zb, Rb, rear))
    return m

MATS = {**PC_MATS, "paint": dict(c="#65696c", r=.24, m=.55, paint=1), "gloss": dict(c="#0d0e10", r=.22, m=.05), "red": dict(c="#B01018", r=.38, m=.0), "black": dict(c="#121315", r=.46, m=.05), "seam": dict(c="#16181a", r=.6, m=0), "ink": dict(c="#0c0d0f", r=.4, m=0), "gold": dict(c="#d9a427", r=.35, m=.3), "lime": dict(c="#a6d608", r=.35, m=0), "rim": dict(c="#c4c7cb", r=.28, m=.6), "hide": dict(c="#17181b", r=.7, m=0), "housing": dict(c="#6a6f76", r=.25, m=.5), "amber": dict(c="#ee7d0c", r=.2, m=0), "lens": dict(c="#eceff2", r=.15, m=0), "plenum": dict(c="#c4c7ca", r=.35, m=.55), "caliper": dict(c="#a4d40a", r=.35, m=.05), "tray": dict(c="#4b4e52", r=.42, m=.35), "silver": dict(c="#b4b8bd", r=.4, m=.25), "mirror": dict(c="#20242a", r=.10, m=.6), "disc": dict(c="#55585d", r=.4, m=.35)}

if __name__ == "__main__":
    glow = [[-1.93 + MOVE, .69, s * .64, .05, .19] for s in (1, -1)]
    build("pc/p918", "Porsche 918 Spyder, for a detailed view", dict(L=L, W=W, foot=.70, wsX=1.29 + MOVE, glow=glow, mats=MATS), bodywork, canopy, extras, wheel,
        front=FRONT, rear=REAR, hi=(23000, 3000), lo=(5150, 700, 2400), crease=1.3, move=MOVE, clear=True, far=lambda: FAR)
