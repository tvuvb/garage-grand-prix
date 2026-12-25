"""Subaru WRX STI, dark grey metallic, for a detailed view: written to js/models/pc/subaru.js.

Ten photos of the car were lined up with each other (wheels, lamps, window corners, openings, shut lines), which gives the position of
each point in metres, to a centimetre or so. The curves below go through those points.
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

L, W, MOVE = 4.595, 1.795, .008                                    # the measured middle of the axles is slid so that the car sits centred
FX, RX, FR, RR = 1.325, -1.325, .322, .322                         # axles and tyre radii
FRONT, REAR = (FX, FR, .758, .245), (RX, RR, .761, .245)           # hub x, y, z and tyre width

# ── body, cabin and deck in one piece: seven columns from the middle out to the shoulder, each from nose to tail: (x, z, y) ──
C0 = [(2.242, 0, .689), (2.19, 0, .754), (2.10, 0, .783), (2.0, 0, .806), (1.9, 0, .827), (1.8, 0, .847), (1.6, 0, .885), (1.4, 0, .920), (1.3, 0, .937), (1.24, 0, .966), (1.0, 0, 1.087), (.75, 0, 1.210), (.491, 0, 1.333), (.42, 0, 1.354), (.3, 0, 1.378), (.15, 0, 1.401), (-.1, 0, 1.424), (-.35, 0, 1.432), (-.6, 0, 1.427), (-.8, 0, 1.411), (-1.0, 0, 1.377), (-1.12, 0, 1.346), (-1.3, 0, 1.284), (-1.5, 0, 1.206), (-1.70, 0, 1.122), (-1.785, 0, 1.086), (-1.9, 0, 1.076), (-2.05, 0, 1.067), (-2.135, 0, 1.058)]
C1 = [(2.213, .25, .684), (2.158, .25, .750), (2.07, .25, .779), (1.97, .25, .803), (1.8, .25, .841), (1.6, .25, .882), (1.4, .25, .917), (1.3, .25, .934), (1.225, .25, .966), (1.0, .245, 1.080), (.75, .24, 1.202), (.452, .235, 1.335), (.38, .235, 1.356), (.28, .235, 1.376), (.13, .235, 1.398), (-.1, .235, 1.420), (-.35, .235, 1.428), (-.6, .235, 1.423), (-.8, .235, 1.406), (-1.0, .235, 1.371), (-1.115, .235, 1.341), (-1.3, .24, 1.278), (-1.5, .245, 1.200), (-1.69, .25, 1.120), (-1.775, .25, 1.084), (-1.9, .25, 1.072), (-2.02, .25, 1.062), (-2.09, .25, 1.053)]
C2 = [(2.180, .41, .668), (2.128, .43, .735), (2.05, .44, .768), (1.95, .45, .795), (1.8, .46, .829), (1.6, .47, .875), (1.4, .48, .912), (1.27, .48, .934), (1.175, .48, .966), (1.0, .47, 1.052), (.75, .45, 1.172), (.390, .415, 1.335), (.30, .41, 1.355), (.2, .41, 1.373), (.05, .41, 1.394), (-.15, .41, 1.409), (-.35, .41, 1.415), (-.6, .41, 1.410), (-.8, .41, 1.392), (-1.0, .41, 1.354), (-1.10, .41, 1.330), (-1.3, .42, 1.265), (-1.5, .435, 1.186), (-1.67, .45, 1.118), (-1.76, .45, 1.080), (-1.9, .45, 1.062), (-2.0, .44, 1.053), (-2.068, .43, 1.043)]
C3 = [(2.118, .52, .655), (2.075, .575, .708), (2.0, .60, .745), (1.9, .625, .782), (1.8, .645, .812), (1.6, .665, .862), (1.4, .675, .902), (1.25, .68, .926), (1.12, .685, .945), (1.021, .682, .967), (.885, .667, 1.031), (.734, .651, 1.101), (.594, .627, 1.173), (.441, .601, 1.249), (.283, .569, 1.328), (.2, .562, 1.349), (.05, .557, 1.374), (-.15, .553, 1.392), (-.35, .551, 1.399), (-.6, .549, 1.394), (-.8, .545, 1.375), (-.97, .538, 1.346), (-1.10, .531, 1.322), (-1.297, .555, 1.260), (-1.427, .576, 1.209), (-1.543, .594, 1.164), (-1.646, .608, 1.122), (-1.74, .610, 1.082), (-1.85, .605, 1.060), (-1.95, .598, 1.048), (-2.062, .580, 1.036)]
C4 = [(2.050, .625, .675), (2.0, .665, .712), (1.92, .690, .752), (1.8, .715, .800), (1.6, .74, .858), (1.4, .738, .902), (1.25, .728, .928), (1.12, .722, .943), (1.0, .720, .960), (.86, .710, 1.020), (.70, .686, 1.103), (.55, .660, 1.190), (.38, .630, 1.272), (.19, .610, 1.325), (-.02, .603, 1.357), (-.25, .599, 1.371), (-.5, .599, 1.370), (-.75, .604, 1.350), (-.95, .609, 1.314), (-1.12, .615, 1.270), (-1.28, .628, 1.206), (-1.45, .640, 1.140), (-1.6, .648, 1.084), (-1.75, .650, 1.048), (-1.9, .642, 1.030), (-2.040, .620, 1.012)]
C5 = [(1.975, .72, .675), (1.9, .753, .722), (1.8, .780, .776), (1.7, .795, .816), (1.55, .800, .860), (1.4, .790, .889), (1.25, .775, .908), (1.1, .766, .914), (1.0, .764, .906), (.9, .764, .902), (.735, .770, .911), (.49, .765, .925), (.22, .756, .938), (-.058, .751, .952), (-.32, .748, .967), (-.60, .744, .985), (-.85, .735, 1.000), (-1.05, .724, 1.012), (-1.27, .717, 1.025), (-1.45, .714, 1.022), (-1.6, .711, 1.012), (-1.75, .704, .999), (-1.9, .690, .981), (-2.005, .672, .965)]
CREST = [(1.870, .802, .690), (1.75, .825, .755), (1.6, .840, .806), (1.45, .840, .835), (1.3, .826, .846), (1.1, .806, .850), (.95, .802, .850), (.75, .803, .856), (.5, .805, .865), (.2, .803, .875), (-.1, .800, .885), (-.35, .800, .895), (-.6, .796, .909), (-.85, .796, .920), (-1.05, .800, .925), (-1.3, .801, .925), (-1.5, .796, .920), (-1.65, .787, .912), (-1.8, .772, .895), (-1.93, .758, .875)]
XF, XE, XN, XT = 1.62, -1.60, 2.242, -2.135
XS = [2.242, 2.18, 2.11, 2.03, 1.95, 1.87, 1.79, 1.70, 1.62, 1.53, 1.43, 1.34, 1.25, 1.15, 1.04, .94, .84, .73, .61, .49, .38, .27, .13, -.03, -.20, -.38, -.56, -.72, -.87, -1.0, -1.12, -1.23, -1.34, -1.45, -1.53, -1.60, -1.67, -1.75, -1.83, -1.91, -1.99, -2.07, -2.135]
_f = lambda c, q: curve(sorted((r[0], r[q]) for r in c)); XM = [1.90, 1.8, 1.7, 1.55, 1.4, 1.25, 1.12, 1.0, .9, .8, .7, .6, .5, .38, .2, 0, -.25, -.5, -.75, -.95, -1.12, -1.28, -1.45, -1.6, -1.75, -1.9]
_b = curve([(-2.1, 0), (-1.6, .002), (-1.3, .008), (-1.0, .014), (-.5, .018), (.2, .018), (.6, .012), (.9, .004), (1.05, 0), (2.1, 0)])
CM = [(2.012, .672, .676)] + [(x, (float(_f(C4, 1)(x)) + float(_f(C5, 1)(x))) / 2 + float(_b(x)), (float(_f(C4, 2)(x)) + float(_f(C5, 2)(x))) / 2 + (.006 if x > 1.05 or x < -1.6 else 0)) for x in XM] + [(-2.024, .647, .990)]
CO = [C0, C1, C2, C3, C4, CM, C5, CREST]; CZ, CY = [[curve(sorted((r[0], r[q]) for r in rows)) for rows in CO] for q in (1, 2)]
FX_ = [c[0][0] for c in CO]; RX_ = [c[-1][0] for c in CO]; KK = 7; J = 7
def ends(x): return max(0., (x - XF) / (XN - XF)), max(0., (XE - x) / (XE - XT))
def btop(i, j):
    x = XS[i]; u, v = ends(x); x = XF + (FX_[j] - XF) * u if u else XE + (RX_[j] - XE) * v if v else x; return x, float(CY[j](x)), float(CZ[j](x))
# down the nose and the tail, from the middle to the corner (x, y, z)
NF = [[(2.252, .60, 0), (2.236, .60, .25), (2.195, .60, .42), (2.125, .595, .53), (2.062, .592, .64), (1.99, .60, .74), (1.875, .625, .818)],
      [(2.258, .50, 0), (2.246, .50, .25), (2.215, .50, .42), (2.185, .50, .535), (2.145, .495, .66), (2.085, .49, .765), (1.935, .49, .835)],
      [(2.268, .43, 0), (2.255, .43, .25), (2.230, .43, .42), (2.205, .43, .54), (2.165, .425, .665), (2.095, .42, .765), (1.965, .42, .838)],
      [(2.268, .345, 0), (2.255, .345, .25), (2.235, .345, .42), (2.21, .345, .55), (2.165, .345, .67), (2.095, .345, .765), (1.985, .345, .835)],
      [(2.262, .262, 0), (2.252, .262, .25), (2.236, .26, .42), (2.205, .262, .56), (2.15, .265, .68), (2.085, .27, .765), (1.98, .27, .838)],
      [(2.279, .212, 0), (2.280, .218, .25), (2.282, .228, .42), (2.262, .237, .573), (2.195, .235, .685), (2.10, .225, .785), (1.93, .200, .845)]]
TF = [[(-2.172, .935, 0), (-2.160, .935, .25), (-2.135, .932, .42), (-2.108, .925, .53), (-2.082, .915, .60), (-2.04, .895, .675), (-1.955, .80, .785)],
      [(-2.168, .79, 0), (-2.158, .79, .25), (-2.148, .79, .42), (-2.125, .79, .53), (-2.100, .785, .62), (-2.055, .78, .715), (-1.972, .72, .800)],
      [(-2.185, .655, 0), (-2.18, .655, .25), (-2.165, .655, .42), (-2.165, .655, .53), (-2.138, .655, .63), (-2.080, .655, .732), (-1.978, .625, .808)],
      [(-2.262, .60, 0), (-2.258, .60, .25), (-2.245, .60, .42), (-2.215, .60, .54), (-2.178, .597, .645), (-2.110, .585, .748), (-1.985, .52, .815)],
      [(-2.292, .434, 0), (-2.291, .435, .25), (-2.275, .434, .42), (-2.24, .434, .56), (-2.19, .432, .66), (-2.11, .42, .745), (-1.985, .38, .815)],
      [(-2.25, .27, 0), (-2.245, .27, .25), (-2.225, .27, .42), (-2.19, .27, .55), (-2.14, .27, .66), (-2.07, .26, .74), (-1.97, .235, .800)]]
# down the side: at each step (x, y, z)
S_ = [[(1.75, .690, .848), (1.6, .735, .870), (1.45, .760, .874), (1.3, .765, .868), (1.1, .765, .846), (.95, .762, .833), (.6, .765, .832), (.2, .775, .833), (-.2, .785, .833), (-.6, .797, .838), (-.85, .807, .848), (-1.05, .815, .860), (-1.3, .820, .863), (-1.5, .815, .857), (-1.65, .808, .838), (-1.8, .803, .812)],
      [(1.75, .600, .866), (1.6, .655, .888), (1.45, .685, .893), (1.3, .690, .892), (1.1, .680, .868), (.95, .670, .845), (.6, .670, .840), (.2, .670, .842), (-.2, .680, .842), (-.6, .690, .846), (-.85, .705, .864), (-1.05, .717, .883), (-1.3, .725, .889), (-1.5, .720, .883), (-1.65, .715, .863), (-1.8, .715, .832)],
      [(1.75, .480, .872), (1.6, .510, .892), (1.45, .520, .896), (1.1, .530, .880), (.95, .530, .853), (.6, .530, .845), (.2, .530, .848), (-.2, .535, .850), (-.6, .540, .853), (-.85, .545, .873), (-1.05, .550, .891), (-1.3, .560, .895), (-1.5, .565, .890), (-1.65, .575, .873), (-1.8, .590, .845)],
      [(1.75, .360, .864), (1.6, .370, .890), (1.45, .380, .895), (1.1, .385, .884), (.95, .385, .855), (.6, .385, .845), (.2, .385, .846), (-.2, .385, .848), (-.6, .385, .852), (-.85, .390, .872), (-1.05, .400, .890), (-1.3, .410, .893), (-1.5, .425, .888), (-1.65, .450, .872), (-1.8, .485, .847)],
      [(1.75, .265, .868), (1.6, .270, .885), (1.1, .280, .872), (.95, .275, .842), (.75, .275, .820), (.5, .278, .818), (.17, .270, .806), (-.15, .266, .802), (-.45, .271, .816), (-.77, .276, .838), (-.95, .285, .865), (-1.3, .295, .886), (-1.5, .305, .880), (-1.65, .325, .864), (-1.8, .350, .843)],
      [(1.75, .205, .866), (1.6, .210, .872), (1.1, .190, .858), (.95, .180, .832), (.80, .182, .845), (.62, .190, .862), (.27, .187, .859), (-.1, .183, .855), (-.5, .184, .856), (-.93, .183, .856), (-1.3, .190, .874), (-1.5, .200, .866), (-1.65, .210, .851), (-1.8, .222, .828)]]
for T_ in NF + TF: T_.insert(5, tuple((a + b) / 2 for a, b in zip(T_[4], T_[5])))
SY, SZ_ = [[curve(sorted((r[0], r[q]) for r in [(1.870, *NF[k][J][1:])] + rows + [(-1.93, *TF[k][J][1:])])) for k, rows in enumerate(S_)] for q in (1, 2)]
def bskirt(i, j, k):
    x, y, z = btop(i, j)
    if k == 0: return x, y, z
    if i == 0: return NF[k - 1][j]
    if i == len(XS) - 1: return TF[k - 1][j]
    u, v = ends(XS[i]); return float(x + (NF[k - 1][J][0] - FX_[J]) * u + (TF[k - 1][J][0] - RX_[J]) * v), float(SY[k - 1](x)), float(SZ_[k - 1](x))
def whole(level=2): return shell(*cage(len(XS) - 1, J, KK - 1, btop, bskirt), level, "paint")
sharp = lambda *p: [q for q in p for _ in (0, 1)]
def opening(pts): return smooth_loop(pts, 4)
WELLF = opening(sharp((.955, .0), (.955, .16)) + [(.962, .36), (.995, .48), (1.06, .585), (1.15, .648), (1.25, .676), (1.36, .680), (1.46, .662), (1.56, .610), (1.635, .520), (1.680, .40), (1.695, .28)] + sharp((1.697, .16), (1.697, .0)))
WELLR = opening(sharp((-1.668, .0), (-1.668, .20)) + [(-1.668, .33), (-1.645, .45), (-1.585, .56), (-1.49, .638), (-1.38, .670), (-1.27, .672), (-1.16, .643), (-1.06, .575), (-.99, .47), (-.955, .35), (-.948, .25)] + sharp((-.945, .14), (-.945, .0)))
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
        h = b.cut(lambda P: np.maximum(side(poly)(P), .72 - P[:, 2]), size=size); E = b.rim(h); rest = b.T[~h]; have = {(int(t[(i + 1) % 3]), int(t[i])) for t in rest for i in range(3)}; b.drop(h); E = np.array([e for e in E if e in have])
        a, c = b.P[E[:, 0]], b.P[E[:, 1]]; k = len(a); q = np.arange(k); inn = np.array([0, 0, -depth]); b.add(Mesh(np.vstack([a, c, a + inn, c + inn]), None, np.vstack([np.c_[q, q + k, q + 2 * k], np.c_[q + k, q + 3 * k, q + 2 * k]]), "black"))
TOPX, TOPZ, SIDEV = [0, 2], [2, 0], [0, 1]
dist = lambda pts, P, uv: abs(polyline(P[:, uv], np.array(pts, float)))
def dent(b, h, shift, wall, floor=None):
    top = b.take(h); n0 = len(b.P); b.pocket(h, shift, wall, floor, soft=False); k = len(top.P); still = np.linalg.norm(b.P[n0:n0 + k] - top.P, axis=1) < 9e-4; b.P[n0:n0 + k][still] = top.P[still]; w = np.arange(len(b.P)) >= n0 + k; m_ = len(b.P) - n0 - k; q = m_ // 4; W = b.P[n0 + k:].reshape(4, q, 3); near = np.linalg.norm(W[2:] - W[:2], axis=2) < 9e-4; W[2:][near] = W[:2][near]; b.P[n0 + k:] = W.reshape(-1, 3); b.N[n0:n0 + k][still] = top.N[still]
    a, c, d = (b.P[b.T[:, q]] for q in range(3)); thin = np.linalg.norm(np.cross(c - a, d - a), axis=1) < 1e-9; b.drop((b.S == wall) & thin); return b
step = lambda t: (lambda q: q * q * (3 - 2 * q))(np.clip(t, 0, 1))


# ── outlines ──
SB = lambda P, poly, uv, ok: np.where(ok(P), sdf(poly, P[:, uv[0]], P[:, uv[1]]), 9.)
FU = lambda P: (P[:, 2] - P[:, 0]) * .70711                        # across the front corner, seen at 45 degrees
RU = lambda P: (P[:, 2] + P[:, 0]) * .70711                        # and across the rear corner
SU = lambda P, poly, ok, f=FU: np.where(ok(P), sdf(poly, f(P), P[:, 1]), 9.)
mirror = lambda H, n=1: smooth_loop([q for q in H + [(-a, b) for a, b in H[-2:0:-1]] for _ in range(2 if n == 1 else 1)], 2 if n == 1 else n)
poly_ = lambda *p: np.array(list(p) + [p[0]], float); lin = lambda *p: (lambda q, A=np.array(sorted(p), float): np.interp(q, A[:, 0], A[:, 1]))
SCREENO = np.array(mirror([(0, 1.300), (.20, 1.296), (.40, 1.270), (.55, 1.215), (.655, 1.125), (.700, 1.035), (.690, .975), (.671, .885), (.655, .734), (.631, .594), (.605, .441), (.574, .285), (.50, .305), (.369, .402), (.183, .450), (0, .482)], 3))      # (z, x)
SFOOT = lin((0, 1.232), (.20, 1.228), (.40, 1.196), (.55, 1.128), (.645, 1.040), (.70, .96))
RWO = np.array(mirror([(0, -1.100), (.25, -1.095), (.42, -1.090), (.49, -1.092), (.532, -1.135), (.556, -1.297), (.577, -1.427), (.595, -1.543), (.608, -1.660), (.598, -1.715), (.54, -1.748), (.30, -1.775), (0, -1.782)], 3))
DOORW = np.array(smooth_loop([(-1.284, 1.048), (-1.262, 1.098), (-1.225, 1.150), (-1.15, 1.205), (-1.063, 1.254), (-.95, 1.294), (-.836, 1.319), (-.70, 1.335), (-.56, 1.342), (-.41, 1.343), (-.25, 1.339), (-.10, 1.330), (.06, 1.314), (.19, 1.292), (.379, 1.236), (.542, 1.157), (.686, 1.073), (.82, .990)] + sharp((.945, .903)) + [(.735, .914), (.49, .926), (.22, .938), (-.058, .952), (-.323, .970), (-.602, .987), (-.85, 1.000), (-1.10, 1.012), (-1.235, 1.021)], 3))
BAR = poly_((-.345, 1.40), (-.262, 1.40), (-.180, .93), (-.263, .93)); QUART = poly_((-1.020, 1.32), (-.994, 1.32), (-.955, .97), (-.981, .97)); SAILP = poly_((.572, 1.25), (.598, 1.25), (.620, .88), (.594, .88)); SAIL = poly_((.835, 1.05), (.97, 1.05), (.97, .88), (.835, .88))
HOODL = path((.673, 1.199), (.690, 1.225), (.722, 1.255), (.750, 1.300), (.778, 1.37), (.792, 1.46), (.797, 1.568), (.793, 1.654), (.786, 1.73), (.777, 1.793), (.768, 1.851), (.758, 1.895), n=3); HOODF = path((.606, 2.074), (.540, 2.097), (.443, 2.123), (.292, 2.151), (.145, 2.168), (0, 2.174), n=3)
LAMP = np.array(smooth_loop(sharp((-.636, .744)) + [(-.726, .755), (-.812, .748), (-.888, .740), (-.955, .725), (-1.019, .711), (-1.079, .687), (-1.133, .650)] + sharp((-1.172, .586)) + [(-1.097, .588), (-1.032, .594)] + sharp((-.975, .590)) + [(-.955, .603), (-.880, .600), (-.815, .603), (-.744, .625), (-.679, .668)], 3))
GRILLE = np.array(mirror([(0, .654), (.20, .654), (.330, .651), (.368, .637), (.382, .610), (.366, .547), (.334, .488), (.305, .466), (.2, .461), (0, .460)], 4)); FRAME = np.array(mirror([(0, .690), (.271, .685), (.355, .676), (.405, .650), (.427, .612), (.405, .535), (.372, .465), (.330, .437), (.2, .430), (0, .429)], 4))
FOG = np.array(smooth_loop(sharp((-.852, .498)) + [(-.930, .500), (-1.054, .482), (-1.145, .462), (-1.172, .438), (-1.155, .395), (-1.10, .325), (-1.040, .276), (-.964, .270), (-.880, .280), (-.836, .310), (-.832, .400)], 3))
INTAKE = np.array(mirror([(0, .358), (.415, .358), (.485, .262), (0, .262)]))
DOORF = path((.906, .902), (.900, .85), (.892, .793), (.876, .671), (.855, .545), (.835, .42), (.812, .30), (.800, .274), n=3); DOORM = path((-.259, .968), (-.258, .90), (-.243, .832), (-.233, .697), (-.229, .56), (-.227, .42), (-.231, .30), (-.235, .266), n=3)
DOORR = path((-1.262, 1.024), (-1.274, .97), (-1.266, .915), (-1.222, .822), (-1.14, .722), (-1.051, .627), (-.978, .532), (-.915, .438), (-.851, .347), (-.805, .293), (-.745, .275), n=3); SILL = path((-.745, .275), (-.449, .271), (-.147, .266), (.174, .270), (.494, .277), (.800, .274), n=3)
FUEL = np.array(smooth_loop([(-1.530 + .072 * np.cos(t), .808 + .074 * np.sin(t)) for t in np.linspace(0, 2 * np.pi, 12, endpoint=False)], 3)); BUMPF = path((1.640, .520), (1.728, .600), (1.800, .655), n=3); BUMPR = path((-1.985, .812), (-1.873, .714), (-1.760, .680), (-1.655, .655), (-1.560, .600), n=3)
TLAMP = np.array(smooth_loop(sharp((-1.166, .782)) + [(-1.142, .845), (-1.112, .905), (-1.068, .945), (-1.005, .967), (-.918, .976), (-.836, .979), (-.772, .962), (-.740, .925), (-.738, .895), (-.772, .842), (-.853, .807), (-.919, .796), (-.984, .795), (-1.044, .792), (-1.104, .787)], 3))
CLEAR = poly_((.40, .775), (.492, .782), (.520, .880), (.580, .903), (.655, .912), (.670, .898), (.662, .876), (.598, .861), (.568, .832), (.545, .780))
BOOT = path((.583, 1.040), (.567, .963), (.521, .905), (.502, .832), (.494, .756), (.480, .686), (.455, .660), (.423, .646), (.30, .640), (0, .637), n=3); BOOTT = path((.583, -2.070), (.600, -1.95), (.618, -1.86), (.622, -1.76), n=3)
RECESS = np.array(mirror([(0, .884), (.334, .884), (.246, .688), (0, .684)])); DIFF = lin((0, .434), (.158, .435), (.331, .438), (.462, .437), (.586, .435), (.687, .429), (.735, .398), (.752, .340), (.757, .10), (.80, .05)); PIPES = poly_((.395, .10), (.415, .290), (.448, .335), (.470, .345), (.600, .345), (.630, .325), (.648, .10)); REFL = poly_((-.058, .395), (.058, .395), (.054, .338), (-.054, .338))
SCOOP = np.array(mirror([(0, 2.058), (.110, 2.046), (.180, 2.030), (.225, 2.010), (.262, 1.965), (.284, 1.905), (.276, 1.868), (.225, 1.884), (.110, 1.895), (0, 1.899)], 3)); SHELL_ = [(.300, 1.44), (.318, 1.60), (.328, 1.74), (.336, 1.83), (.318, 1.92), (.292, 1.99), (.245, 2.045)]
def push(m, f, d, where):                                          # moves the surface by f(x, y) along d (an axis) and turns the normals with it
    x, y = m.P[:, 0].copy(), m.P[:, 1].copy(); e = .002; w = where(m.P); gx, gy = (f(x + e, y) - f(x - e, y)) / 2 / e, (f(x, y + e) - f(x, y - e)) / 2 / e; m.P[:, d] += f(x, y) * w; m.N = unit(m.N - np.c_[gx, gy, 0 * gx] * (np.maximum(m.N[:, 2], 0) * w)[:, None]); return m
def calm(m, near, rounds):                                         # evens out the shading where near is true
    E = m.edges(); E = E[near[E].any(1)]
    for _ in range(rounds):
        t = m.N * .5
        for a, c in ((0, 1), (1, 0)): np.add.at(t, E[:, a], m.N[E[:, c]])
        m.N[near] = unit(t[near])
    return m

flank = lambda P: P[:, 2] > .55; up_ = lambda P: P[:, 1] > .60; fore_ = lambda P: P[:, 0] > 1.95; aft = lambda P: P[:, 0] < -1.95; cab = lambda P: (P[:, 2] > .50) & (P[:, 1] > .86); fa = lambda P: P[:, 0] > 1.60; low_ = lambda P: P[:, 1] < 1.0
_whole = []
def one_piece():
    if _whole: return _whole[0]
    b = whole(); b.refine(lambda P: np.where(P[:, 2] > .6, np.minimum(abs(sdf(WELLF, P[:, 0], P[:, 1]) - .02), abs(sdf(WELLR, P[:, 0], P[:, 1]) - .02)) - .035, 9.), .013); clean = Mesh(b.P, b.N, b.T, b.S, b.U)
    so = lambda P: np.where((P[:, 1] > .90) & (P[:, 0] > .1), sdf(SCREENO, P[:, 2], P[:, 0]), 9.); b.cut(so, "gloss", ["paint"], .016); b.cut(lambda P: np.maximum(so(P) + .013, P[:, 0] - SFOOT(P[:, 2])), "window", ["gloss"], .018)
    rw = lambda P: np.where((P[:, 1] > 1.0) & (P[:, 0] < -.9), sdf(RWO, P[:, 2], P[:, 0]), 9.); b.cut(rw, "gloss", ["paint"], .016); b.cut(lambda P: rw(P) + .022, "window", ["gloss"], .018)
    dw = lambda P: SB(P, DOORW, SIDEV, cab); b.cut(dw, "gloss", ["paint"], .014); b.cut(lambda P: np.maximum.reduce([dw(P) + .017] + [-SB(P, q, SIDEV, cab) for q in (BAR, QUART, SAILP, SAIL)]), "window", ["gloss"], .014)
    _whole.append((b, clean)); return _whole[0]

def scoop_h(x, z):                                                 # how far the air scoop stands above the bonnet
    side_ = 1 - step((abs(z) - .225 - .035 * step((x - 1.45) / .4)) / .072); return .080 * step((x - 1.30) / .56) * side_ * (1 - np.clip((x - 1.892) / .166, 0, 1))
def bodywork():
    b, clean = one_piece(); b = b.take(np.isin(b.S, ["paint"])); flare(b); wells(b); y_, z_ = (lambda P: P[:, 1]), (lambda P: P[:, 2])
    # bonnet scoop: raised out of the bonnet, open at the front
    on_ = lambda P: (P[:, 0] > 1.25) & (P[:, 0] < 2.12) & (P[:, 1] > .70) & (P[:, 2] < .42)
    b.refine(lambda P: np.where(on_(P), np.minimum(abs(P[:, 2] - .285) - .055, abs(P[:, 0] - 1.95) - .12), 9.), .012); b.refine(lambda P: np.where(on_(P) & (P[:, 2] < .33), abs(P[:, 0] - 1.892) - .012, 9.), .007)
    w = on_(b.P) & (b.N[:, 1] > .2); x, z = b.P[:, 0].copy(), b.P[:, 2].copy(); e = .002; gx, gz = (scoop_h(x + e, z) - scoop_h(x - e, z)) / 2 / e, (scoop_h(x, z + e) - scoop_h(x, z - e)) / 2 / e; b.P[:, 1] += scoop_h(x, z) * w; b.N = unit(b.N - np.c_[gx, 0 * gx, gz] * (b.N[:, 1] * w)[:, None])
    b.cut(lambda P: SB(P, SCOOP, (2, 0), lambda P: (P[:, 1] > .70)), "x", ["paint"], .008); b.pocket(b.S == "x", lambda P, N: np.c_[-.120 + 0 * P[:, 0], -.040 - .035 * step((P[:, 1] - .83) / .06), 0 * P[:, 0]], "void", "void"); seam(b, SHELL_, TOPZ, .0014, "seam", up_, .012, ["paint"])
    # grille in its raised frame, lower intake, fog lamp corners
    fr = lambda P: SB(P, FRAME, (2, 1), fore_); 
    for lv in (.004, .0003, -.0035, -.0073, -.011): b.cut(lambda P: fr(P) - lv, "y", ["paint"], .016); b.S[b.S == "y"] = "paint"
    h = (b.P[:, 0] > 1.95) & (b.N[:, 0] > .1); hf = lambda y, z: .014 * step((.004 - sdf(FRAME, z, y)) / .015); y, z = b.P[:, 1].copy(), b.P[:, 2].copy(); e = .001; gy, gz = (hf(y + e, z) - hf(y - e, z)) / 2 / e, (hf(y, z + e) - hf(y, z - e)) / 2 / e; b.P[:, 0] += hf(y, z) * h; b.N = unit(b.N - np.c_[0 * gy, gy, gz] * (b.N[:, 0] * h)[:, None])
    b.cut(lambda P: SB(P, GRILLE, (2, 1), fore_), "x", ["paint"], .010); b.pocket(b.S == "x", move(-.040, 0, 0), "gloss", "mesh"); b.cut(lambda P: SB(P, INTAKE, (2, 1), lambda P: fore_(P) & (P[:, 2] < .6)), "x", ["paint"], .012); b.pocket(b.S == "x", move(-.045, 0, 0), "black", "mesh")
    b.cut(lambda P: SU(P, FOG, lambda P: fa(P) & (P[:, 1] < .56)), "x", ["paint"], .010); b.pocket(b.S == "x", move(-.036, 0, -.026), "black", "black")
    b.cut(lambda P: SU(P, LAMP, lambda P: fa(P) & (P[:, 1] > .54)), "x", ["paint"], .010); h = b.S == "x"; cover = b.take(h); cover.S[:] = "cover"; b.pocket(h, move(-.050, -.012, -.040), "black", "inner"); band(b, lambda P: SU(P, LAMP, lambda P: fa(P) & (P[:, 1] > .54)), .0022, "seam", lambda P: fa(P) & (P[:, 1] > .54), .010, ["paint"])
    seam(b, HOODL, TOPZ, .0022, "seam", up_, .014, ["paint"]); seam(b, HOODF, TOPZ, .0022, "seam", up_, .014, ["paint"])
    # side: doors, fuel flap, bumper joints, marker
    for p in (DOORF, DOORM, DOORR, SILL, BUMPF, BUMPR): seam(b, p, SIDEV, .0021, "seam", lambda P: flank(P) & low_(P) if p is not DOORR else flank(P), .014, ["paint"])
    edge(b, FUEL, (0, 1), .0015, "seam", lambda P: flank(P) & (P[:, 2] > .7), .012, ["paint"])
    # tail: lamps round the corners, boot lid, recess for the plate, dark lower part
    ta = lambda P: (P[:, 0] < -1.70) & (P[:, 1] > .72); b.cut(lambda P: SU(P, TLAMP, ta, RU), "tail", ["paint"], .010); b.cut(lambda P: SB(P, CLEAR, (2, 1), aft), "clear2", ["tail"], .010); b.cut(lambda P: np.where(ta(P), -.905 + .10 * (P[:, 1] - .88) - RU(P), 9.), "tail3", ["tail"], .012); LED = [(-1.075, .925), (-1.00, .938), (-.955, .915), (-.950, .860), (-.985, .826), (-1.07, .818)]
    band(b, lambda P: np.where(ta(P), polyline(np.c_[RU(P), P[:, 1]], LED), 9.), .0065, "led", ta, .008, ["tail"]); band(b, lambda P: SU(P, TLAMP, ta, RU), .0022, "seam", ta, .010, ["paint"])
    seam(b, BOOT, (2, 1), .0026, "seam", lambda P: aft(P) & (P[:, 1] < 1.05), .012, ["paint"]); seam(b, BOOTT, TOPZ, .0022, "seam", lambda P: P[:, 1] > .98, .012, ["paint"])
    b.cut(lambda P: SB(P, RECESS, (2, 1), aft), "x", ["paint"], .012); b.pocket(b.S == "x", lambda P, N: np.c_[.008 + .026 * step((P[:, 1] - .69) / .16), 0 * P[:, 0], 0 * P[:, 0]], "paint", "paint")
    b.cut(lambda P: np.where(P[:, 0] < -1.80, np.maximum(y_(P) - DIFF(z_(P)), z_(P) - .757), 9.), "black", ["paint"], .012)
    b.cut(lambda P: SB(P, PIPES, (2, 1), lambda P: P[:, 0] < -1.85), "x", ["black"], .010); b.pocket(b.S == "x", move(.16, 0, 0), "black", "dark"); calm(b, (b.P[:, 0] < -1.86) & (b.P[:, 2] > .70) & (b.P[:, 1] > .44) & (b.P[:, 1] < .76), 10)
    return b.clean(), cover, clean

def flare(m):                                                      # the rolled lip round the wheel openings
    for poly in (WELLF, WELLR): push(m, lambda x, y: .007 * np.exp(-(np.clip(sdf(poly, x, y), -.01, 9) / .026) ** 2) * step((y - .15) / .2), 2, lambda P: step((P[:, 2] - .60) / .08))
    return m
FAR = LONE = None; LINING = []; DX, DY, SEAT = -.06, .085, .370
def canopy():
    b, clean = one_piece(); c = b.take(np.isin(b.S, ["gloss", "window"])); LINING[:] = [lining(clean.take(clean.P[clean.T][:, :, 1].min(1) > 1.10), lambda p: (p[:, 1] > 1.28) & (p[:, 0] < .40) & (p[:, 0] > -1.10) & (p[:, 2] < .55))]
    return c.clean(), clean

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

def badge(m, c, right, up, out, w, h):                             # blue oval with a bright ring and six stars
    c, right, up, out = [np.array(q, float) for q in (c, right, up, out)]; right, up, out = [unit(q[None])[0] for q in (right, up, out)]; t = np.linspace(0, 2 * np.pi, 41); el = lambda k, d: [c + out * d + right * w / 2 * k * np.cos(a) + up * h / 2 * k * np.sin(a) for a in t]
    m.add(outward(grid([el(1.0, -.006), el(1.0, .003), el(.96, .006), el(.88, .006), el(.86, .003)], "steel"))); m.add(facing(grid([el(.875, .0035), el(.01, .0045)], "badge"), c + out))
    for x, y, r_ in ((-.27, .06, .30), (.10, -.30, .16), (.30, -.10, .16), (.45, .22, .14), (.55, -.04, .14), (.36, -.38, .14)):
        P = [c + out * .0062 + right * (x * w / 2 + r_ * w / 2 * k * np.cos(a)) + up * (y * h / 2 + r_ * w / 2 * k * np.sin(a)) for a, k in ((np.pi / 4 * i, 1 if i % 2 == 0 else .22) for i in range(8))]; P.append(c + out * .0064 + right * x * w / 2 + up * y * h / 2); q = Mesh(np.array(P), None, np.array([[i, (i + 1) % 8, 8] for i in range(8)]), "white"); m.add(facing(q, c + out))

def extras(clean, roof):
    ray = finder(clean, flipz(clean)); body = finder(clean); m, fine, one = Mesh(), Mesh(), Mesh(); top = lambda x, z: ray((x, 3, max(abs(z), .002)), (0, -1, 0))[1]
    near = lambda o, d, e: next((q for a in (0, .0004, -.0004, .0011, -.0011, .003) for q in [body(tuple(np.array(o) + a * np.array(e)), d)] if q is not None), None)
    out = lambda x, y: near((x, y, 3), (0, 0, -1), (1, 1, 0)); fore = lambda y, z: near((4, y, max(z, .002)), (-1, 0, 0), (0, 1, -1))[0]; back = lambda y, z: near((-4, y, max(z, .002)), (1, 0, 0), (0, 1, -1))[0]
    # floor and wheel openings
    m.add(facing(grid([[(x, y, w * z) for w in (0, .5, 1)] for x, y, z in ((2.22, .205, .40), (2.10, .195, .62), (1.90, .185, .76), (1.70, .180, .78), (1.695, .180, .50), (.95, .170, .50), (.945, .170, .80), (0, .172, .82), (-.94, .172, .82), (-.945, .172, .50), (-1.665, .205, .50), (-1.67, .212, .76), (-1.95, .235, .74), (-2.20, .262, .45))], "dark"), (0, -9, 0)))
    for poly, zi in ((WELLF, .56), (WELLR, .56)):
        cx = FX if poly is WELLF else RX; low = .190; arc = [(x + .006 * np.sign(x - cx), max(y, low) + (.006 if y > .3 else 0)) for x, y in poly if y > .02]; arc.sort(key=lambda p: np.arctan2(p[1] - .1, p[0] - cx)); rows = []
        for x, y in arc: q = out(x, y); z1 = (.84 if q is None else float(q[2])) - .012; rows.append([(x, min(y, top(x, z) - .035) if y > .3 else y, z) for z in (z1, (z1 + .70) / 2, .70, .64, zi)])
        m.add(facing(grid(rows, "dark"), (cx, .25, .7))); m.add(facing(grid([[(p[-1][0], low, zi), p[-1]] for p in rows], "dark"), (cx, .3, 3)))
    # grille: bright-edged bar with the red line, badges
    bar = lambda y, d: [(fore(y, z) + d, y, z) for z in np.linspace(0, .315 + (y - .470) * .55, 9)]
    m.add(flat(outward(grid([bar(.468, -.030), bar(.472, -.004), bar(.490, .002), bar(.507, -.004), bar(.511, -.030)], "gloss")), 40)); m.add(tube(bar(.514, -.012), .0042, "red2", 6)); m.add(tube([(fore(.612, z) - .018, .612, z) for z in np.linspace(0, .372, 8)], .0045, "ink", 6))
    badge(one, (fore(.580, 0) + .006, .583, 0), (0, 0, 1), (.05, 1, 0), (1, -.05, 0), .132, .068); words(one, None, "STI", "red2", (fore(.545, .27) + .000, .545, -.268), (.10, 0, -1), (0, 1, 0), .040, wide=1.25, shear=.25, bold=.05)
    # lamps
    global FAR; FAR = Mesh(); fu = lambda u, y: near((3 - u * .70711, y, 3 + u * .70711), (-.70711, 0, -.70711), (.7, 1, -.7)); D = np.array([.70711, 0, .70711])
    c = fu(-.835, .674) - .036 * D; fine.add(beam(c, (.92, -.03, .39), .034)); fine.add(collar(c, (.92, -.03, .39), .038)); FAR.add(ball(c, (.030, .030, .030), "lamp", n=8)); c = fu(-1.030, .645) - .036 * D; fine.add(collar(c, (.95, 0, .3), .027)); fine.add(ball(c - .004 * D, (.016, .022, .022), "lamp", n=8))
    for pts, r_ in (([(-1.075, .670), (-1.00, .702), (-.90, .722), (-.79, .728), (-.735, .715), (-.728, .682), (-.755, .642), (-.82, .619), (-.885, .614), (-.945, .617)], .0085),): m.add(tube([tuple(fu(u, y) - .020 * D) for u, y in path(*pts, n=2)], r_, "lamp", 6, squash=.8))
    # corner openings: fog lamp, indicator, slats
    c = fu(-.905, .328) - .022 * D; fine.add(spin(c, (.90, 0, .43), [(.0385, -.02), (.0385, .010), (.034, .013), (.031, .009)], "steel", 24)); fine.add(ball(c, (.012, .031, .031), "fogl", n=8)); FAR.add(ball(c, (.018, .032, .032), "lamp", n=6))
    P = [fu(u, y) - .020 * D for u, y in ((-.870, .420), (-.935, .418), (-.935, .482), (-.872, .482))]; m.add(facing(Mesh(np.array(P), None, np.array([[0, 1, 2], [0, 2, 3]]), "ind"), (9, .4, 9)))
    m.add(tube([tuple(fu(u, y) - .012 * D) for u, y in ((-.845, .398), (-.95, .396), (-1.06, .392), (-1.135, .390))], .008, "ink", 6))
    for u in (-.985, -1.03, -1.075): m.add(tube([tuple(fu(u, y) - .022 * D) for y in (.415, .468)], .005, "ink", 6))
    # front lip and sills, in body colour
    LP = [(0, 2.288), (.20, 2.290), (.42, 2.290), (.573, 2.268), (.685, 2.200), (.785, 2.105), (.845, 1.99), (.866, 1.88), (.874, 1.715)]
    m.add(flat(outward(grid([[(x - .12 if z < .8 else x - .03, y + .012, z * .93), (x - .004, y + .010, z), (x + .006, y - .002, z + min(.003, z)), (x + .002, y - .016, z + min(.002, z)), (x - .12 if z < .8 else x - .03, y - .018, z * .93)] for z, x in LP for y in [.212 + .022 * np.exp(-((z - .55) / .16) ** 2) - .008 * step((z - .7) / .15)]], "paint", closed=True, caps=True)), 40))
    m.add(flat(outward(grid([[(x, y, z) for y, z in ((.205, .78), (.206, .850), (.196, .862), (.180, .862), (.172, .846), (.172, .78))] for x in (.940, .60, .2, -.2, -.6, -.935)], "paint", closed=True, caps=True)), 40))
    # tail: garnish over the plate, plate, badges, reflector, ribs, four exhausts
    G_ = [(0, 0), (.20, 0), (.300, 0), (.335, .003), (.352, .012)]; rows = []
    for z, e in G_: rows.append([(back(.90, z) + .020, .932 - e, z), (back(.92, z) - .010 + e * .6, .932 - e, z), (back(.91, z) - .024 + e * 1.2, .922 - e, z), (back(.90, z) - .024 + e * 1.2, .890 + e, z), (back(.89, z) - .008 + e * .6, .880 + e, z), (back(.89, z) + .020, .880 + e, z)])
    m.add(flat(outward(grid(rows, "paint", closed=True, caps=True)), 40))
    m.add(flat(outward(grid([[(x, y, z) for y, z in ((.712, 0), (.712, .160), (.718, .166), (.862, .166), (.868, .160), (.868, 0))] for x in (-2.172, -2.150)], "plate", closed=True, caps=True)), 40)); words(one, None, "WRX STI", "white", (-2.1735, .790, 0), (0, 0, 1), (0, 1, 0), .042, wide=1.3, bold=.05)
    badge(one, (back(.985, 0) - .004, .985, 0), (0, 0, 1), (.12, 1, 0), (-1, .12, 0), .118, .060); words(one, None, "STI", "red2", (back(.729, .39) - .006, .729, .372), (.09, 0, 1), (0, 1, 0), .042, wide=1.25, shear=.25, bold=.05)
    m.add(prism([(q, y) for q, y in ((0, .338), (.054, .338), (.058, .395), (0, .395))], lambda u, v, w: (-2.300 + w, v, u), "tail3", .020))
    for z in (.135, .215, .300): m.add(prism([(-2.12, .262), (-2.262, .272), (-2.288, .330), (-2.270, .375), (-2.12, .375)], lambda u, v, w: (u, v, z + w), "black", .010))
    for z in (.482, .575): one_ = spin((-2.190, .274, z), (-1, 0, 0), [(.036, -.16), (.037, .008), (.0355, .012), (.032, .008), (.031, -.09)], "exh", 28); m.add(one_); m.add(facing(grid([[(-2.12, .272 + r_ * np.sin(t), z + r_ * np.cos(t)) for t in np.linspace(0, 2 * np.pi, 21)] for r_ in (.031, .001)], "dark"), (-9, .272, z)))
    # wing: blade, end plates, feet
    W_ = [(0, 1.322, 0), (.15, 1.320, 0), (.30, 1.314, .004), (.42, 1.305, .008), (.52, 1.296, .012), (.592, 1.288, .016)]
    m.add(flat(outward(grid([[(-1.925 - .02 * (z / .6) ** 2, y - .012, z), (-1.955, y - .001, z), (-2.03, y + .006, z), (-2.120, y + .002, z), (-2.150 - .012 * (z / .6) ** 2, y + .004, z), (-2.150 - .012 * (z / .6) ** 2, y - .006, z), (-2.08, y - .022 - e, z), (-1.99, y - .028 - e, z), (-1.94, y - .024 - e, z)] for z, y, e in [(q[0], q[1], q[2]) for q in W_]], "paint", closed=True, caps=True)), 45))
    EP = np.array(smooth_loop([(-2.180, 1.303), (-2.120, 1.309), (-2.060, 1.306), (-1.964, 1.278), (-1.881, 1.229), (-1.832, 1.174)] + sharp((-1.780, 1.112)) + [(-1.877, 1.100), (-1.990, 1.098), (-2.055, 1.108), (-2.107, 1.147), (-2.142, 1.205)], 3))[:-1]
    ez = lambda y: .590 + (1.303 - y) * .24; cen = EP.mean(0); ring = lambda k, d: [(cen[0] + (x - cen[0]) * k, cen[1] + (y - cen[1]) * k, ez(cen[1] + (y - cen[1]) * k) + d) for x, y in EP]
    m.add(flat(outward(grid([ring(.02, .000), ring(.96, .000), ring(1, .004), ring(1, .018), ring(.96, .022), ring(.02, .022)], "paint", closed=True)), 40))
    F_ = [(.375, -1.90, -2.075, 0, -.02), (.40, -1.80, -2.105, .010, -.02), (.455, -1.775, -2.120, .036, -.02), (.52, -1.770, -2.125, .062, -.01), (.575, -1.790, -2.110, .080, .030), (.620, -1.82, -2.08, .088, .050), (.655, -1.84, -2.05, .090, .058)]; rows = []
    for z, xa, xb, h1, h0 in F_: base_ = lambda x: 1.052 + (top(max(x, -2.03), min(z, .56)) - 1.052) * .6; rows.append([(xa, base_(xa) + h0, z), (xa - .02, base_(xa) + max(h1 * .55, h0 + .012), z), ((xa + xb) / 2 + .02, 1.052 + h1, z), (xb + .03, 1.052 + h1 * 1.0, z), (xb, 1.050 + h1 * .75, z), (xb + .012, 1.046 + h0, z)])
    m.add(flat(outward(grid(rows, "paint", closed=True, caps=True)), 40))
    # fin aerial, door handles, mirrors, marker, wipers
    A_ = [(-.86, 0, .000), (-.92, .018, .020), (-.98, .040, .024), (-1.035, .058, .018), (-1.055, .056, .010), (-1.075, .012, .022), (-1.080, 0, .018)]; m.add(outward(grid([[(x, top(x, 0) - .010, w_), (x, top(x, 0) + h_ * .5, w_ * .75), (x, top(x, 0) + h_, w_ * .15), (x, top(x, 0) + h_ + .001, 0)] for x, h_, w_ in A_], "paint")))
    for xa, xb, ya, yb in ((-.194, .037, .816, .804), (-1.176, -.942, .868, .857)):
        rows = []
        for t in np.linspace(0, 1, 9): x, y = xa + (xb - xa) * t, ya + (yb - ya) * t; q = out(x, y); k = .0145 * min(1, 4 * t + .55, 4 * (1 - t) + .55); d = .004 + .024 * min(1, 5 * t, 5 * (1 - t)) ** .6; rows.append([(x, y + k * a, float(q[2]) + d * e) for a, e in ((-1, .55), (-.9, .85), (0, 1), (.9, .85), (1, .55), (0, .35))])
        m.add(flat(outward(grid(rows, "paint", closed=True, caps=True)), 50)); x0, y0 = (xa + xb) / 2 + .01, (ya + yb) / 2 - .006
        t = np.linspace(0, 2 * np.pi, 25); m.add(facing(grid([[(x0 + .060 * k * np.cos(a), y0 + .032 * k * np.sin(a), float(out(x0 + .060 * k * np.cos(a), y0 + .032 * k * np.sin(a))[2]) + .0035) for a in t] for k in (1, .5, .02)], "shade"), (x0, y0, 9)))
    m.add(tube(path((.765, .895, .745), (.710, .945, .800), (.655, .972, .840), n=3), [.034, .032, .030, .028, .026, .024, .022], "ink", 8, squash=.6))
    C_ = np.array([.590, 1.022, .873]); r_ = [(-np.pi * 2 * k / 20) for k in range(20)]; pw = lambda a, e: np.sign(a) * abs(a) ** e
    lay = lambda k, d, e=0: [tuple(C_ + (d, e + .052 * k * pw(np.sin(t), .75), .096 * k * pw(np.cos(t), .75))) for t in r_]
    h = flat(outward(grid([lay(.92, -.052), lay(1, -.044), lay(1.02, -.010), lay(.96, .040), lay(.78, .078, .002), lay(.45, .100, .004), lay(.03, .108, .004)], "paint", closed=True)), 60); h.cut(lambda P: P[:, 1] - (C_[1] - .026 + .10 * (P[:, 0] - C_[0])), "ink", ["paint"], .03); m.add(h); m.add(facing(grid([lay(.90, -.0505), lay(.01, -.0505)], "mirror"), (-9, 1, .9)))
    q = out(.932, .655); m.add(ball((.932, .655, float(q[2]) + .001), (.021, .015, .008), "amber", n=8))
    on = lambda pts, h: [np.array([x, top(x, abs(z)) + h, z]) for x, z in pts]; one.add(tube(on(path((1.250, .10), (1.205, -.25), (1.120, -.55), n=4), .012), .0075, "ink", 6)); one.add(tube(on(path((1.235, .52), (1.235, .30), (1.215, .06), n=4), .012), .0075, "ink", 6))
    i, d = cabin(top); m.add(i); one.add(d); m.P[:, 2] = np.maximum(m.P[:, 2], 0); return m, fine, one

def cabin(top):
    m = Mesh()
    for q in LINING: m.add(q)
    base = lin((-1.40, .985), (-1.0, .975), (-.60, .955), (-.32, .938), (-.05, .920), (.22, .905), (.49, .893), (.735, .880), (.95, .870), (1.24, .86)); rim = path((1.215, 0), (1.205, .30), (1.13, .50), (1.02, .610), (.85, .690), (.60, .705), (.30, .705), (0, .700), (-.35, .695), (-.75, .685), (-1.10, .660), (-1.30, .620), n=3)
    m.add(tub(rim, base, .20)); m.add(facing(grid([[(x, .20, z) for x in (1.2, .1, -1.3)] for z in (0, .3, .70)], "dark"), (0, 2, 0)))
    # rear bench and shelf
    m.add(facing(grid([[(x, y, z) for x, y in ((-.60, .20), (-.60, .50), (-.98, .47), (-1.10, .80), (-1.17, 1.02), (-1.24, 1.03), (-1.70, 1.060))] for z in (0, .2, .4, .56)], "trim"), (1, 3, 0))); 
    for z in (.30,): m.add(ball((-1.185, 1.075, z), (.045, .060, .115), "trim", n=8))
    m.add(dash(lin((0, 1.215), (.30, 1.205), (.50, 1.145), (.62, 1.05), (.70, .96)), (0, .15, .30, .45, .58, .67), .66, .885)); m.add(box((-.45, .20, 0), (.68, .50, .090), "trim"))
    m.add(seat(DX, DY, SEAT, None)); return m, driver(DX, DY, -SEAT, "blue")

def wheel(R, w, hi):                                               # about the hub, outer face towards +z: ten slim spokes, dark, in a brighter rim
    rear = False; n, lip, z = 72 if hi else 28, .2425, w / 2; zr = z - .008; hub = zr - .040; m = Mesh()
    m.add(lathe([(lip - .004, zr - .010), (lip + .005, zr + .002), (lip + .014, z - .002), (R - .028, z + .001), (R - .012, z - .008), (R - .004, z - .024), (R, z - .045), (R, -z + .04), (R - .01, -z + .012), (lip, -z)] if hi else [(lip, zr), (R - .02, z), (R, z - .03), (R, -z + .02), (lip, -z)], "tyre", n))
    m.add(lathe([(lip + .004, zr - .003), (lip + .001, zr + .003), (lip - .005, zr + .003), (lip - .009, zr - .003), (lip - .013, zr - .018), (lip - .020, zr - .026)] if hi else [(lip + .002, zr), (lip - .010, zr), (lip - .020, zr - .03)], "lip", n)); m.add(lathe([(lip - .020, zr - .026), (lip - .026, zr - .085), (lip - .034, zr - .11), (lip - .036, -z + .05)] if hi else [(lip - .020, zr - .03), (lip - .030, -z + .06)], "housing", n)); m.add(lathe([(lip - .03, -z + .05), (.02, -z + .05)], "dark", n // 2))
    r1 = lip - .016; prof = ((-1, -1, 0), (-.94, -.10, 0), (-.55, 0, 0), (.55, 0, 0), (.94, -.10, 0), (1, -1, 0)) if hi else ((-1.1, -1, 0), (-.8, 0, 0), (.8, 0, 0), (1.1, -1, 0))
    for k in range(10):
        a = k * np.pi / 5 + .157; rr = np.linspace(.050, r1, 9 if hi else 3); t_ = (rr - .050) / (r1 - .050); hf = np.interp(t_, [0, .2, .7, .9, 1], [.0165, .0115, .0100, .0120, .0190]); fz = np.interp(t_, [0, .15, .6, .9, 1], [hub, hub + .003, zr - .020, zr - .014, zr - .018]); dp = np.interp(t_, [0, .7, 1], [.034, .024, .018]); rows = []
        for r, h_, f, dd in zip(rr, hf, fz, dp): c, s = np.cos(a), np.sin(a); rows.append([(c * r - s * u * h_, s * r + c * u * h_, f + v * dd + g) for u, v, g in prof])
        m.add(flat(facing(grid(rows, "rim"), (0, 0, 9)), 40))
    m.add(lathe([(.074, hub - .034), (.072, hub - .006), (.066, hub), (.040, hub - .001), (.034, hub - .010)] if hi else [(.072, hub - .02), (.066, hub), (.034, hub - .002)], "rim", 40 if hi else 12)); m.add(lathe([(.0345, hub - .010), (.0335, hub + .004), (.028, hub + .007), (.0005, hub + .008)] if hi else [(.034, hub), (.0005, hub + .006)], "ink", 30 if hi else 12))
    if hi:
        for t in np.arange(5) * 2 * np.pi / 5 + .3: m.add(ball((np.cos(t) * .054, np.sin(t) * .054, hub - .002), (.0085, .0085, .007), "steel", n=6))
        zb = hub - .022; m.add(brake(zb + .060, R=.172, r=.105, grooves=0)); t0 = 0
        m.add(flat(outward(grid([[(q * np.cos(t0 + t), q * np.sin(t0 + t), zb - d) for q, d in ((.094 + g, .100), (.094 + g, .030 + g), (.120, .020 + g), (.165, .020 + g), (.188 - g, .030 + g), (.188 - g, .100))] for t, g in zip((-.50, -.48, -.43, -.22, 0, .22, .43, .48, .50), (.012, .004, 0, 0, 0, 0, 0, .004, .012))], "ink", closed=True, caps=True))))
    return m

MATS = {**PC_MATS, "paint": dict(c="#5b5e64", r=.27, m=.45, paint=1), "shade": dict(c="#3b3e43", r=.4, m=.3), "gloss": dict(c="#08090b", r=.12, m=.0), "disc": dict(c="#54575c", r=.4, m=.4), "black": dict(c="#111214", r=.45, m=.05), "seam": dict(c="#000000", r=.95, m=0), "ink": dict(c="#0c0d0f", r=.4, m=0), "rim": dict(c="#303236", r=.32, m=.5), "lip": dict(c="#7b7e83", r=.24, m=.7), "exh": dict(c="#b9b9b8", r=.20, m=.8), "badge": dict(c="#15398c", r=.18, m=.2), "mirror": dict(c="#aab2ba", r=.05, m=.9), "plate": dict(c="#15161a", r=.45, m=0), "white": dict(c="#e6e7e8", r=.4, m=.1), "clear2": dict(c="#c9ccd0", r=.14, m=.3), "red2": dict(c="#c8161d", r=.35, m=0), "blue": dict(c="#1c4fb4", r=.35, m=0), "inner": dict(c="#83878d", r=.22, m=.55), "led": dict(c="#ff5a3c", r=.3, m=0), "void": dict(c="#040405", r=.95, m=0), "fogl": dict(c="#b4b8bd", r=.10, m=.45), "ind": dict(c="#74787d", r=.16, m=.5), "tail3": dict(c="#8a0d13", r=.25, m=0), "amber": dict(c="#e07a14", r=.25, m=0)}

if __name__ == "__main__":
    build("pc/subaru", "Subaru WRX STI, for a detailed view", dict(L=L, W=W, foot=.70, wsX=1.24 + MOVE, glow=[], mats=MATS), bodywork, canopy, extras, wheel,
        front=FRONT, rear=REAR, hi=(20000, 3000), lo=(5400, 700, 2600), crease=1.7, move=MOVE, clear=True, far=lambda: FAR)
