"""Koenigsegg Gemera, silver-grey metallic with black trim, for a detailed view: written to js/models/pc/gemera.js.

Twelve photos of the car were lined up with each other (wheels, lamps, window corners, openings, shut lines), which gives the position of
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

L, W, MOVE = 4.975, 1.988, 0.                                      # the measured middle of the axles is already the middle of the car
FX, RX, FR, RR = 1.5, -1.5, .352, .374                             # axles and tyre radii
FRONT, REAR = (FX, FR, .806, .295), (RX, RR, .795, .315)           # hub x, y, z and tyre width

# ── body, cabin and deck in one piece: seven columns from the middle out to the crest of the wings, each from nose to tail: (x, z, y) ──
C0 = [(2.462, 0, 0.470), (2.4, 0, 0.515), (2.326, 0, 0.556), (2.2, 0, 0.604), (2, 0, 0.672), (1.8, 0, 0.729), (1.6, 0, 0.768), (1.45, 0, 0.786), (1.3, 0, 0.858), (1.1, 0, 0.967), (0.9, 0, 1.072), (0.75, 0, 1.146), (0.6, 0, 1.186), (0.4, 0, 1.222), (0.2, 0, 1.246), (0, 0, 1.258), (-0.2, 0, 1.262), (-0.4, 0, 1.258), (-0.7, 0, 1.240), (-1, 0, 1.205), (-1.25, 0, 1.160), (-1.5, 0, 1.106), (-1.75, 0, 1.045), (-2, 0, 0.980), (-2.2, 0, 0.928), (-2.3, 0, 0.904), (-2.4, 0, 0.884)]
C1 = [(2.44, 0.22, 0.474), (2.36, 0.22, 0.530), (2.25, 0.23, 0.578), (2.1, 0.24, 0.633), (1.9, 0.25, 0.697), (1.7, 0.26, 0.753), (1.55, 0.26, 0.776), (1.425, 0.25, 0.790), (1.2, 0.25, 0.905), (1, 0.25, 1.010), (0.71, 0.25, 1.146), (0.5, 0.25, 1.192), (0.25, 0.25, 1.225), (0, 0.25, 1.241), (-0.25, 0.25, 1.244), (-0.5, 0.25, 1.237), (-0.8, 0.25, 1.212), (-1.1, 0.25, 1.171), (-1.4, 0.25, 1.114), (-1.7, 0.25, 1.042), (-2, 0.24, 0.962), (-2.25, 0.23, 0.902), (-2.39, 0.22, 0.880)]
C2 = [(2.372, 0.42, 0.48), (2.3, 0.42, 0.526), (2.2, 0.42, 0.572), (2.05, 0.43, 0.62), (1.9, 0.44, 0.664), (1.7, 0.47, 0.73), (1.5, 0.47, 0.775), (1.335, 0.42, 0.798), (1.15, 0.42, 0.888), (0.95, 0.43, 0.992), (0.66, 0.42, 1.143), (0.45, 0.43, 1.176), (0.2, 0.43, 1.2), (0, 0.43, 1.211), (-0.25, 0.43, 1.212), (-0.5, 0.43, 1.203), (-0.8, 0.42, 1.176), (-1.1, 0.4, 1.139), (-1.3, 0.38, 1.106), (-1.5, 0.38, 1.062), (-1.7, 0.38, 1.008), (-1.9, 0.38, 0.948), (-2.1, 0.39, 0.894), (-2.25, 0.4, 0.87), (-2.345, 0.41, 0.862)]
C3 = [(2.315, 0.54, 0.487), (2.235, 0.53, 0.548), (2.14, 0.53, 0.602), (2, 0.54, 0.644), (1.85, 0.56, 0.685), (1.65, 0.585, 0.745), (1.45, 0.6, 0.784), (1.25, 0.635, 0.803), (1.05, 0.665, 0.807), (0.9, 0.695, 0.812), (0.766, 0.713, 0.824), (0.68, 0.69, 0.866), (0.59, 0.665, 0.919), (0.52, 0.65, 0.975), (0.459, 0.636, 1.026), (0.37, 0.612, 1.086), (0.281, 0.588, 1.14), (0.15, 0.578, 1.158), (0, 0.575, 1.166), (-0.25, 0.572, 1.166), (-0.5, 0.565, 1.155), (-0.75, 0.555, 1.132), (-1, 0.54, 1.106), (-1.2, 0.52, 1.088), (-1.4, 0.508, 1.068), (-1.55, 0.5, 1.038), (-1.7, 0.5, 0.996), (-1.85, 0.5, 0.95), (-2, 0.51, 0.908), (-2.15, 0.52, 0.87), (-2.285, 0.53, 0.842)]
C4 = [(2.235, 0.655, 0.495), (2.172, 0.655, 0.557), (2.08, 0.655, 0.617), (1.985, 0.66, 0.654), (1.85, 0.675, 0.708), (1.7, 0.69, 0.755), (1.5, 0.7, 0.797), (1.3, 0.715, 0.814), (1.1, 0.735, 0.816), (0.9, 0.755, 0.82), (0.77, 0.757, 0.838), (0.68, 0.735, 0.88), (0.59, 0.708, 0.93), (0.45, 0.672, 1.022), (0.3, 0.64, 1.098), (0.2, 0.628, 1.12), (0, 0.622, 1.137), (-0.25, 0.62, 1.138), (-0.5, 0.615, 1.125), (-0.75, 0.606, 1.1), (-1, 0.598, 1.062), (-1.18, 0.594, 1.03), (-1.35, 0.592, 1.01), (-1.55, 0.6, 0.985), (-1.7, 0.605, 0.955), (-1.85, 0.61, 0.922), (-2, 0.62, 0.886), (-2.1, 0.63, 0.858), (-2.235, 0.64, 0.816)]
C5 = [(2.15, 0.755, 0.505), (2.09, 0.755, 0.565), (2.005, 0.76, 0.622), (1.92, 0.765, 0.664), (1.8, 0.775, 0.715), (1.65, 0.785, 0.765), (1.45, 0.795, 0.807), (1.3, 0.8, 0.822), (1.1, 0.805, 0.826), (0.95, 0.805, 0.828), (0.8, 0.8, 0.835), (0.56, 0.79, 0.856), (0.35, 0.778, 0.87), (0.15, 0.765, 0.882), (-0.05, 0.757, 0.892), (-0.26, 0.75, 0.902), (-0.45, 0.742, 0.914), (-0.6, 0.733, 0.925), (-0.8, 0.705, 0.946), (-0.99, 0.668, 0.972), (-1.18, 0.645, 0.992), (-1.4, 0.665, 0.975), (-1.6, 0.69, 0.944), (-1.8, 0.71, 0.912), (-1.95, 0.725, 0.886), (-2.08, 0.735, 0.85), (-2.18, 0.745, 0.812)]
CREST = [(2.03, 0.835, 0.515), (1.985, 0.835, 0.573), (1.915, 0.84, 0.632), (1.82, 0.85, 0.69), (1.7, 0.855, 0.742), (1.55, 0.858, 0.786), (1.4, 0.86, 0.806), (1.25, 0.862, 0.812), (1.1, 0.862, 0.808), (0.9, 0.86, 0.806), (0.7, 0.855, 0.812), (0.45, 0.845, 0.826), (0.2, 0.832, 0.842), (-0.05, 0.822, 0.854), (-0.3, 0.815, 0.867), (-0.6, 0.8, 0.889), (-0.85, 0.79, 0.91), (-1.05, 0.78, 0.926), (-1.25, 0.78, 0.934), (-1.45, 0.79, 0.93), (-1.65, 0.81, 0.914), (-1.8, 0.83, 0.894), (-1.92, 0.845, 0.868), (-2.01, 0.85, 0.836), (-2.09, 0.85, 0.8)]
XF, XE, XN, XT = 1.80, -1.75, 2.462, -2.40
XS = [2.462, 2.40, 2.32, 2.23, 2.14, 2.05, 1.96, 1.88, 1.80, 1.70, 1.60, 1.50, 1.40, 1.30, 1.18, 1.05, .93, .82, .72, .62, .52, .41, .29, .15, 0, -.18, -.36, -.54, -.70, -.85, -.99, -1.12, -1.25, -1.38, -1.50, -1.62, -1.75, -1.85, -1.95, -2.05, -2.14, -2.23, -2.32, -2.40]
CO = [C0, C1, C2, C3, C4, C5, CREST]; CZ, CY = [[curve(sorted((r[0], r[q]) for r in rows)) for rows in CO] for q in (1, 2)]
FX_ = [c[0][0] for c in CO]; RX_ = [c[-1][0] for c in CO]; KK = 7; J = 6
def ends(x): return max(0., (x - XF) / (XN - XF)), max(0., (XE - x) / (XE - XT))
def btop(i, j):
    x = XS[i]; u, v = ends(x); x = XF + (FX_[j] - XF) * u if u else XE + (RX_[j] - XE) * v if v else x; return x, float(CY[j](x)), float(CZ[j](x))
# the front and the back, from the top edge down: (x, y, z) in each column
NF = [[(2.470, .430, 0), (2.452, .432, .22), (2.378, .438, .42), (2.324, .440, .54), (2.258, .438, .66), (2.180, .430, .755), (2.055, .425, .840)],
      [(2.405, .325, 0), (2.390, .325, .22), (2.335, .325, .42), (2.285, .325, .54), (2.232, .325, .66), (2.165, .325, .755), (2.066, .335, .850)],
      [(2.350, .250, 0), (2.335, .250, .22), (2.262, .250, .42), (2.222, .245, .54), (2.180, .242, .66), (2.140, .250, .755), (2.072, .270, .856)],
      [(2.330, .200, 0), (2.310, .200, .22), (2.245, .200, .42), (2.210, .195, .54), (2.170, .190, .66), (2.130, .200, .755), (2.080, .225, .864)],
      [(2.310, .165, 0), (2.290, .165, .22), (2.230, .165, .42), (2.195, .165, .54), (2.155, .165, .66), (2.115, .170, .755), (2.090, .185, .860)],
      [(2.290, .140, 0), (2.270, .140, .22), (2.210, .140, .42), (2.175, .140, .54), (2.135, .140, .66), (2.095, .145, .75), (2.070, .165, .850)]]
TF = [[(-2.420, .800, 0), (-2.412, .800, .22), (-2.385, .800, .41), (-2.340, .795, .53), (-2.290, .778, .64), (-2.225, .768, .745), (-2.125, .750, .860)],
      [(-2.495, .728, 0), (-2.498, .732, .22), (-2.482, .736, .41), (-2.435, .738, .53), (-2.365, .730, .64), (-2.270, .712, .745), (-2.145, .680, .868)],
      [(-2.455, .620, 0), (-2.455, .620, .22), (-2.430, .620, .41), (-2.375, .618, .53), (-2.305, .612, .64), (-2.225, .600, .745), (-2.130, .570, .872)],
      [(-2.425, .500, 0), (-2.420, .500, .22), (-2.380, .500, .41), (-2.322, .500, .53), (-2.255, .500, .64), (-2.182, .495, .745), (-2.105, .475, .872)],
      [(-2.400, .400, 0), (-2.392, .400, .22), (-2.330, .400, .41), (-2.272, .400, .53), (-2.212, .400, .64), (-2.145, .400, .745), (-2.080, .405, .868)],
      [(-2.360, .320, 0), (-2.350, .320, .22), (-2.285, .322, .41), (-2.225, .325, .53), (-2.165, .330, .64), (-2.105, .338, .745), (-2.050, .355, .858)]]
# down the side: at each step (x, y, z)
S_ = [[(2.0, .545, .862), (1.9, .592, .888), (1.8, .655, .908), (1.65, .725, .928), (1.5, .757, .945), (1.3, .758, .937), (1.1, .745, .925), (.9, .735, .915), (.7, .737, .912), (.45, .745, .908), (.2, .755, .902), (0, .762, .898), (-.3, .775, .890), (-.6, .79, .885), (-.85, .81, .885), (-1.05, .835, .888), (-1.25, .855, .900), (-1.45, .858, .912), (-1.6, .85, .918), (-1.8, .82, .912), (-1.95, .79, .900)],
      [(2.0, .46, .875), (1.9, .505, .922), (1.8, .575, .944), (1.65, .655, .958), (1.5, .695, .972), (1.3, .685, .965), (1.1, .655, .948), (.9, .64, .935), (.7, .64, .930), (.2, .65, .920), (-.3, .66, .912), (-.6, .67, .910), (-.85, .705, .918), (-1.05, .745, .940), (-1.25, .775, .965), (-1.45, .79, .978), (-1.6, .785, .980), (-1.8, .745, .968), (-1.95, .70, .942)],
      [(2.0, .36, .896), (1.9, .38, .940), (1.8, .42, .962), (1.65, .47, .975), (1.5, .50, .976), (1.3, .50, .970), (1.1, .50, .955), (.9, .505, .938), (.7, .505, .925), (.2, .52, .900), (-.3, .53, .895), (-.6, .545, .903), (-.85, .57, .930), (-1.05, .60, .958), (-1.25, .62, .978), (-1.45, .63, .986), (-1.6, .63, .986), (-1.8, .60, .974), (-1.95, .57, .948)],
      [(2.0, .285, .900), (1.9, .29, .938), (1.7, .30, .968), (1.3, .34, .968), (1.1, .345, .955), (.9, .35, .940), (.7, .35, .925), (.2, .37, .895), (-.3, .385, .895), (-.6, .41, .915), (-.85, .43, .940), (-1.05, .45, .962), (-1.25, .46, .975), (-1.6, .46, .975), (-1.8, .455, .960), (-1.95, .455, .935)],
      [(2.0, .225, .918), (1.9, .225, .948), (1.7, .225, .96), (1.1, .23, .955), (.7, .235, .938), (.2, .25, .925), (-.3, .27, .925), (-.6, .30, .94), (-.9, .33, .955), (-1.3, .34, .965), (-1.6, .35, .955), (-1.95, .385, .925)],
      [(2.0, .185, .91), (1.9, .185, .94), (1.7, .185, .95), (1.1, .175, .945), (.7, .18, .935), (.2, .19, .93), (-.3, .205, .93), (-.6, .25, .94), (-.9, .29, .95), (-1.3, .305, .95), (-1.6, .32, .94), (-1.95, .345, .91)]]
SY, SZ_ = [[curve(sorted((r[0], r[q]) for r in [(2.06, *NF[k][J][1:])] + rows + [(-2.09, *TF[k][J][1:])])) for k, rows in enumerate(S_)] for q in (1, 2)]
def bskirt(i, j, k):
    x, y, z = btop(i, j)
    if k == 0: return x, y, z
    if i == 0: return NF[k - 1][j]
    if i == len(XS) - 1: return TF[k - 1][j]
    u, v = ends(XS[i]); return float(x + (NF[k - 1][J][0] - FX_[J]) * u + (TF[k - 1][J][0] - RX_[J]) * v), float(SY[k - 1](x)), float(SZ_[k - 1](x))
def whole(level=2): return shell(*cage(len(XS) - 1, J, KK - 1, btop, bskirt), level, "paint")
sharp = lambda *p: [q for q in p for _ in (0, 1)]
def opening(pts): return smooth_loop(pts, 4)
WELLF = opening(sharp((1.150, .0), (1.150, .14)) + [(1.131, .30), (1.136, .42), (1.170, .53), (1.235, .625), (1.335, .697), (1.45, .731), (1.56, .735), (1.67, .714), (1.77, .660), (1.855, .570), (1.908, .455), (1.925, .33)] + sharp((1.905, .14), (1.905, .0)))
WELLR = opening(sharp((-1.915, .0), (-1.915, .22)) + [(-1.938, .37), (-1.930, .48), (-1.900, .585), (-1.835, .678), (-1.735, .742), (-1.62, .770), (-1.49, .772), (-1.36, .738), (-1.245, .660), (-1.160, .545), (-1.118, .42), (-1.108, .30)] + sharp((-1.120, .14), (-1.120, .0)))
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
mirror = lambda H, n=1: smooth_loop([q for q in H + [(-a, b) for a, b in H[-2:0:-1]] for _ in range(2 if n == 1 else 1)], 2 if n == 1 else n)
poly_ = lambda *p: np.array(list(p) + [p[0]], float); lin = lambda *p: (lambda q, A=np.array(sorted(p), float): np.interp(q, A[:, 0], A[:, 1]))
SCREEN = mirror([(0, 1.448), (.12, 1.436), (.28, 1.390), (.40, 1.338), (.51, 1.262), (.595, 1.150), (.655, 1.010), (.695, .885), (.722, .775), (.706, .690), (.672, .560), (.638, .430), (.606, .310), (.584, .290), (.550, .329), (.521, .370), (.496, .418), (.474, .472), (.454, .527), (.435, .584), (.416, .639), (.392, .688), (.360, .722), (.31, .737), (.22, .737), (.10, .746), (0, .745)], 3)      # (z, x)
DOORW = np.array(smooth_loop(sharp((-1.195, 1.008)) + [(-1.08, 1.024), (-.94, 1.047), (-.82, 1.076), (-.65, 1.102), (-.50, 1.119), (-.25, 1.133), (0, 1.140), (.18, 1.138)] + [(.268, 1.120), (.36, 1.066), (.46, .996), (.58, .912)] + sharp((.700, .836)) + [(.45, .855), (.15, .871), (-.10, .884), (-.35, .902), (-.615, .918), (-.80, .930), (-.987, .950), (-1.10, .978)], 3))
BAR = poly_((-.690, 1.25), (-.720, 1.25), (-.800, .85), (-.770, .85))
ROOFG = mirror([(0, -.62), (.12, -.63), (.170, -.68), (.180, -.80), (.195, -.93), (.240, -1.05), (.290, -1.10), (.335, -1.145), (.345, -1.170), (.20, -1.172), (0, -1.172)], 2)
COVER = mirror([(0, -1.172), (.20, -1.170), (.330, -1.160), (.395, -1.215), (.445, -1.300), (.476, -1.420), (.484, -1.55), (.468, -1.68), (.432, -1.82), (.377, -1.96), (.302, -2.09), (.212, -2.20), (.11, -2.27), (0, -2.295)], 3)
PANEL = path((-1.174, .262), (-1.40, .257), (-1.62, .246), (-1.80, .228), (-1.93, .200), (-2.02, .155), (-2.068, .09), (-2.082, 0), n=3)
HOLLOW = np.array(smooth_loop([(-1.250, .372), (-1.32, .412), (-1.42, .444), (-1.55, .456), (-1.68, .440), (-1.79, .400), (-1.86, .345), (-1.80, .325), (-1.62, .318), (-1.42, .322), (-1.30, .340)], 3))
HOODL = path((1.10, .640), (1.23, .610), (1.45, .575), (1.68, .535), (1.879, .492), (2.02, .458), (2.14, .425), (2.250, .375), (2.32, .305), (2.370, .205), (2.394, .10), (2.402, 0), n=4)
VENT = np.array(smooth_loop(sharp((1.722, .335)) + [(1.625, .435), (1.50, .487)] + sharp((1.368, .495), (1.430, .300)) + [(1.58, .312)], 2))
LAMP = np.array(smooth_loop(sharp((1.918, .846)) + [(1.962, .783), (2.008, .727), (2.043, .664), (2.092, .611), (2.145, .563)] + sharp((2.208, .512)) + [(2.203, .592), (2.172, .665), (2.128, .732), (2.060, .785), (1.985, .824)], 3))
GRILLE = np.array(mirror([(0, .432), (.14, .430), (.26, .425), (.362, .422), (.440, .427), (.516, .432), (.587, .433), (.653, .428), (.715, .417), (.774, .390), (.808, .335), (.818, .262), (.800, .208), (.726, .200), (.653, .197), (.582, .201), (.500, .214), (.440, .185), (.40, .12), (.20, .12), (0, .12)], 2))
DOORF = path((1.045, .822), (1.020, .780), (.995, .715), (.975, .620), (.945, .50), (.905, .375), (.850, .295), (.760, .240), (.660, .213), n=3); SILL = path((.32, .243), (.40, .238), (.50, .226), (.660, .213), n=3); DOORB = path((-1.045, .745), (-1.030, .800), (-.990, .850), (-.920, .895), (-.840, .935), n=3)
DOORT = path((.240, .600), (.215, .540), (.150, .480), (.02, .448), (-.20, .432), (-.45, .440), (-.66, .468), (-.770, .510), (-.815, .560), (-.830, .610), n=3); DOORC = path((.700, .728), (.800, .770), (.930, .815), (1.030, .855), n=3)
STEP = np.array(smooth_loop(sharp((-1.150, .742)) + [(-1.0, .727), (-.85, .710), (-.50, .675), (-.14, .636), (.28, .576), (.514, .528), (.700, .475), (.735, .43), (.62, .365), (.40, .322), (.10, .300)] + sharp((-.240, .296)) + [(-.380, .318), (-.500, .362), (-.605, .435), (-.710, .535), (-.800, .620), (-.920, .690)], 3)); LIP_ = lin((-1.15, .742), (-1.0, .727), (-.85, .710), (-.50, .675), (-.14, .636), (.28, .576), (.514, .528), (.70, .475), (.80, .44))
XC = lin((.296, -.24), (.318, -.38), (.362, -.50), (.435, -.605), (.535, -.71), (.620, -.80), (.690, -.92), (.742, -1.15)); MOUTH = np.array(smooth_loop(sharp((-1.150, .742)) + [(-.97, .705), (-.78, .655), (-.60, .575), (-.475, .485), (-.410, .410)] + sharp((-.385, .318)) + [(-.500, .362), (-.605, .435), (-.710, .535), (-.800, .620), (-.920, .690)], 3))
FUEL = path((-1.385, .487), (-1.29, .535), (-1.205, .572), n=2); FLAP = path((-1.205, .585), (-1.27, .588), (-1.36, .600), (-1.44, .620), (-1.490, .650), (-1.500, .690), n=3)
SLOT = np.array(mirror([(0, .802), (.14, .802), (.27, .803), (.40, .806), (.465, .811), (.490, .818), (.45, .828), (.30, .850), (.14, .860), (0, .862)], 2))
TLAMP = np.array(smooth_loop(sharp((-2.235, .562)) + [(-2.111, .615), (-2.011, .715), (-1.948, .805)] + [(-1.908, .868), (-1.965, .872), (-2.060, .838), (-2.125, .795), (-2.185, .730), (-2.225, .650)], 3))
UNDER = np.array(mirror([(0, .612), (.12, .613), (.22, .610), (.285, .585), (.325, .525), (.365, .455), (.410, .400), (.470, .362), (.60, .352), (.80, .356), (.95, .362), (.95, .0), (0, .0)], 1)); NMESH = np.array(smooth_loop([(.492, .430), (.500, .530), (.535, .605), (.600, .650), (.700, .672), (.790, .672), (.850, .630), (.876, .540), (.874, .440), (.840, .385), (.740, .362), (.620, .352), (.525, .360)], 4))
def push(m, f, d, where):                                          # moves the surface by f(x, y) along d (an axis) and turns the normals with it
    x, y = m.P[:, 0].copy(), m.P[:, 1].copy(); e = .002; w = where(m.P); gx, gy = (f(x + e, y) - f(x - e, y)) / 2 / e, (f(x, y + e) - f(x, y - e)) / 2 / e; m.P[:, d] += f(x, y) * w; m.N = unit(m.N - np.c_[gx, gy, 0 * gx] * (np.maximum(m.N[:, 2], 0) * w)[:, None]); return m
def calm(m, near, rounds):                                         # evens out the shading where near is true
    E = m.edges(); E = E[near[E].any(1)]
    for _ in range(rounds):
        t = m.N * .5
        for a, c in ((0, 1), (1, 0)): np.add.at(t, E[:, a], m.N[E[:, c]])
        m.N[near] = unit(t[near])
    return m

flank = lambda P: P[:, 2] > .60; up_ = lambda P: P[:, 1] > .45; aft = lambda P: P[:, 0] < -1.98; fa = lambda P: P[:, 0] > 1.92; high = lambda P: P[:, 1] > .85
_whole = []
def one_piece():
    if _whole: return _whole[0]
    b = whole(); b.refine(lambda P: np.where(P[:, 2] > .6, np.minimum(abs(sdf(WELLF, P[:, 0], P[:, 1]) - .02), abs(sdf(WELLR, P[:, 0], P[:, 1]) - .02)) - .035, 9.), .016)
    soft = lambda P: ((P[:, 0] > 1.86) & (P[:, 2] > .62)) | ((P[:, 0] < -1.90) & (P[:, 2] > .66) & (P[:, 1] < .92)); E = b.edges(); near = soft(b.P); at = near[E].any(1); E = E[at]; edge_ = np.zeros(len(b.P), bool)      # rounds the corners of the cage
    for turn in range(26):
        s = np.zeros_like(b.P[:, :3]); c = np.zeros(len(b.P))
        for u, v in ((0, 1), (1, 0)): np.add.at(s, E[:, u], b.P[E[:, v], :3]); np.add.at(c, E[:, u], 1)
        w = near & (c > 0) & (b.P[:, 1] > .2) & ((turn < 12) | (b.P[:, 0] > 0)); b.P[w, :3] += .5 * (s[w] / c[w][:, None] - b.P[w, :3])
    N = b.normals(); b.N[near] = N[near]; calm(b, near, 16); clean = Mesh(b.P, b.N, b.T, b.S, b.U)
    b.refine(lambda P: np.where((P[:, 2] > .6), np.where(abs(sdf(STEP, P[:, 0], P[:, 1])) < .03, -1., 9.), 9.), .015)
    sc = lambda P: np.where(P[:, 1] > .74, sdf(SCREEN, P[:, 2], P[:, 0]), 9.); b.cut(sc, "gloss", ["paint"], .014)
    dw = lambda P: SB(P, DOORW, SIDEV, lambda P: (P[:, 2] > .45) & (P[:, 1] > .80)); b.cut(dw, "gloss", ["paint"], .014); pil = lambda P: np.maximum.reduce([sdf(SCREEN, P[:, 2], P[:, 0]) - .045, sdf(DOORW, P[:, 0], P[:, 1]) - .036, .842 - P[:, 1], .54 - P[:, 2], .24 - P[:, 0]]); b.cut(pil, "gloss", ["paint"], .012)
    b.cut(lambda P: sc(P) + .026 - .012 * step((P[:, 0] - 1.0) / .2), "window", ["gloss"], .016); b.cut(lambda P: np.maximum(dw(P) + .015, -SB(P, BAR, SIDEV, lambda P: P[:, 2] > .4)), "window", ["gloss"], .014)
    b.cut(lambda P: SB(P, ROOFG, TOPZ, high), "gloss", ["paint"], .014); b.cut(lambda P: SB(P, ROOFG, TOPZ, high) + .014, "window", ["gloss"], .014)
    _whole.append((b, clean)); return _whole[0]

def bodywork():
    b, clean = one_piece(); b = b.take(b.S == "paint"); w = np.clip((.44 - b.P[:, 1]) / .26, 0, 1) ** 2 * step((b.P[:, 0] - 1.80) / .10) * step((b.P[:, 2] - .66) / .18); n_ = unit(b.N[:, [0, 2]]); b.P[:, 0] += .032 * w * n_[:, 0]; b.P[:, 2] += .032 * w * n_[:, 1]; N = b.normals(); h = w > 0; b.N[h] = N[h]      # the corner of the bumper runs out into the blade
    flare(b); wells(b)
    # the scoop behind the door: a hollow that starts in the door and runs in behind the front edge of the rear wing
    b.cut(lambda P: SB(P, STEP, SIDEV, lambda P: (P[:, 2] > .60) & (P[:, 1] < .80)), "x", ["paint"], .013); b.cut(lambda P: SB(P, MOUTH, SIDEV, lambda P: (P[:, 2] > .60) & (P[:, 1] < .80)), "x2", ["x"], .010)
    def inn(P, N): x, y = P[:, 0], P[:, 1]; f = np.clip(1 - (x - XC(y)) / (1.05 - .25 * step((.5 - y) / .2)), 0, 1); return np.c_[0 * x, 0 * x, -(.095 * f ** 1.5 + .055 * np.clip(1 - (x - XC(y)) / .30, 0, 1)) * step((LIP_(x) - y) / (.055 + .06 * (1 - f))) ** .8 * step((y - .285) / .13)]
    h = np.isin(b.S, ["x", "x2"]); dent(b, h, inn, "void", None); b.S[b.S == "x"] = "paint"; b.S[b.S == "x2"] = "mesh"; calm(b, (b.P[:, 0] > -.62) & (b.P[:, 0] < .80) & (b.P[:, 2] > .70) & (b.P[:, 1] > .28) & (b.P[:, 1] < .74), 10)
    # nose: grille, lamps, bonnet
    b.cut(lambda P: SB(P, GRILLE, (2, 1), fa), "x", ["paint"], .012); b.pocket(b.S == "x", move(-.060, 0, 0), "black", "mesh"); b.cut(lambda P: np.where(fa(P), np.maximum(P[:, 1] - .172 + .05 * step((P[:, 2] - .74) / .08), P[:, 1] - .3), 9.), "black", ["paint"], .014)
    b.cut(lambda P: SB(P, LAMP, TOPX, lambda P: (P[:, 1] > .50) & fa(P) | (P[:, 0] > 1.86) & (P[:, 1] > .5)), "x", ["paint"], .009); h = b.S == "x"; cover = b.take(h); cover.S[:] = "cover"; b.pocket(h, move(-.034, -.022, -.012), "gloss", "black")
    seam(b, HOODL, TOPX, .0022, "seam", up_, .014, ["paint"]); b.cut(lambda P: np.where((P[:, 0] > 2.30) & (P[:, 1] > .40), P[:, 2] - .0022, 9.), "seam", ["paint"], .010); h = (b.S == "seam") & (b.mid()[:, 2] < .003) & (b.mid()[:, 0] < 2.400) & (b.mid()[:, 1] > .50); b.S[h] = "paint"
    b.cut(lambda P: SB(P, VENT, TOPX, lambda P: P[:, 1] > .6), "x", ["paint"], .010); dent(b, b.S == "x", lambda P, N: np.c_[0 * P[:, 0], -.034 * step((P[:, 0] - 1.42) / .20) * np.clip(-sdf(VENT, P[:, 0], P[:, 2]) / .02, .5, 1), 0 * P[:, 0]], "void", "black")
    # doors: shut lines down the side, over the crest and in the roof
    for p in (DOORF, SILL, DOORB): seam(b, p, SIDEV, .0021, "seam", flank, .014, ["paint"])
    seam(b, DOORT, TOPX, .0021, "seam", lambda P: P[:, 1] > 1.03, .014, ["paint"]); seam(b, DOORC, TOPX, .0021, "seam", lambda P: P[:, 1] > .78, .014, ["paint"]); [seam(b, q, TOPX, .0018, "seam", lambda P: P[:, 1] > .85, .014, ["paint"]) for q in (FUEL, FLAP)]
    # engine cover: carbon, four slots, a panel seam, hollows round the exhausts
    b.cut(lambda P: SB(P, COVER, TOPZ, high), "carbon", ["paint"], .013); edge(b, COVER, TOPZ, .0028, "seam", high, .010, ["carbon", "paint"]); seam(b, PANEL, TOPX, .0022, "seam", high, .012, ["carbon"])
    b.cut(lambda P: SB(P, HOLLOW, TOPX, high), "x", ["carbon"], .010); dent(b, b.S == "x", lambda P, N: np.c_[0 * P[:, 0], -.018 * np.clip(-sdf(HOLLOW, P[:, 0], P[:, 2]) / .035, 0, 1) ** .7 * step((P[:, 0] + 1.82) / .35), 0 * P[:, 0]], "black", None); b.S[b.S == "x"] = "duct"; calm(b, (b.P[:, 1] > .9) & (sdf(HOLLOW, b.P[:, 0], b.P[:, 2]) < .004), 12)
    for x0, w0, d in ((-1.222, .215, .034), (-1.315, .210, .040), (-1.415, .204, .048), (-1.530, .196, .062)):
        g = lambda P: np.where(high(P), np.maximum.reduce([P[:, 0] - x0, x0 - d * np.clip(1 - (P[:, 2] / w0) ** 4, 0, 1) - P[:, 0], P[:, 2] - w0]), 9.); b.cut(g, "x", ["carbon"], .009); dent(b, b.S == "x", lambda P, N: np.c_[0 * P[:, 0], -.030 * np.clip((P[:, 0] - x0 + d) / d, 0, 1), 0 * P[:, 0]], "void", "void")
    # tail: slot under the lip, lamps, black corners and underside
    b.cut(lambda P: SB(P, SLOT, (2, 1), lambda P: P[:, 0] < -2.2), "x", ["paint"], .010); b.pocket(b.S == "x", move(.055, 0, 0), "black", "mesh")
    b.cut(lambda P: SB(P, TLAMP, TOPX, lambda P: (P[:, 1] > .79) & aft(P) | (P[:, 0] < -1.90) & (P[:, 1] > .79)), "tail0", ["paint"], .008)
    for k in range(4): q = -2.185 + k * .062; b.cut(lambda P: np.where(aft(P) | (P[:, 0] < -1.9), np.maximum.reduce([SB(P, TLAMP, TOPX, lambda P: P[:, 1] > .79) + .013, abs((P[:, 0] - q) * .8 + (P[:, 2] - (.655 + k * .048)) * .6) - .012]), 9.), "led", ["tail0"], .007)
    b.cut(lambda P: SB(P, UNDER, (2, 1), lambda P: P[:, 0] < -1.88), "carbon", ["paint"], .012); b.cut(lambda P: np.where((P[:, 0] < -2.2) & (P[:, 1] > .5), P[:, 2] - .0022, 9.), "seam", ["paint"], .010)
    b.cut(lambda P: SB(P, NMESH, (2, 1), lambda P: P[:, 0] < -1.95), "x", ["paint", "carbon"], .010); b.pocket(b.S == "x", move(.050, 0, -.02), "black", "mesh")
    return b.clean(), cover, clean

def flare(m):                                                      # the rolled lip round the wheel openings
    for poly in (WELLF, WELLR): push(m, lambda x, y: .006 * np.exp(-(np.clip(sdf(poly, x, y), -.01, 9) / .020) ** 2) * step((y - .15) / .2), 2, lambda P: step((P[:, 2] - .60) / .08))
    return m
FAR = LONE = None; LINING = []; DX, DY, SEAT = .10, .030, .365
def canopy():
    b, clean = one_piece(); c = b.take(np.isin(b.S, ["gloss", "window"])); LINING[:] = [lining(clean.take(clean.P[clean.T][:, :, 1].min(1) > .92), lambda p: (p[:, 1] > 1.10) & (p[:, 0] < .60) & (p[:, 0] > -1.16) & (p[:, 2] < .56) & (sdf(ROOFG, p[:, 2], p[:, 0]) > .02) & (sdf(SCREEN, p[:, 2], p[:, 0]) > .02))]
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

def shield(hit, at, right, up, way, s, slot="gold"):               # the shield, with dark lines across it
    H = [(0, .60), (.30, .52), (.44, .40), (.40, .02), (.24, -.36), (0, -.64)]; P = np.array(H + [(-a, b) for a, b in H[-2:0:-1]]) * s; n = len(P); m = Mesh()
    words(m, hit, (np.vstack([P * 1.13, [[0, 0]]]), np.array([[n, k, (k + 1) % n] for k in range(n)])), "steel", at, right, up, 1., way=way, lift=.0025, size=.02); words(m, hit, (np.vstack([P, [[0, 0]]]), np.array([[n, k, (k + 1) % n] for k in range(n)])), slot, at, right, up, 1., way=way, lift=.0055, size=.02)
    Q, T = [], []
    for a, b_, c, d in ((-.30, .30, .16, .10), (-.27, .06, .15, -.10), (.02, .30, .30, .17), (.02, -.18, .22, -.10)): k = len(Q); Q += [(a * s, b_ * s), (c * s, d * s), (c * s, (d + .09) * s), (a * s, (b_ + .09) * s)]; T += [[k, k + 1, k + 2], [k, k + 2, k + 3]]
    words(m, hit, (np.array(Q), np.array(T)), "red2", at, right, up, 1., way=way, lift=.0085, size=.02); return m

def extras(clean, roof):
    ray = finder(clean, flipz(clean)); body = finder(clean); m, fine, one = Mesh(), Mesh(), Mesh(); top = lambda x, z: ray((x, 3, max(abs(z), .002)), (0, -1, 0))[1]
    near = lambda o, d, e: next((q for a in (0, .0004, -.0004, .0011, -.0011, .003) for q in [body(tuple(np.array(o) + a * np.array(e)), d)] if q is not None), None)
    out = lambda x, y: near((x, y, 3), (0, 0, -1), (1, 1, 0)); fore = lambda y, z: near((4, y, max(z, .002)), (-1, 0, 0), (0, 1, -1))[0]; back = lambda y, z: near((-4, y, max(z, .002)), (1, 0, 0), (0, 1, -1))[0]
    # floor and wheel openings
    m.add(facing(grid([[(x, y, w * z) for w in (0, .5, 1)] for x, y, z in ((2.24, .150, .40), (2.12, .140, .62), (1.92, .135, .80), (1.90, .135, .50), (1.16, .130, .50), (1.155, .130, .86), (0, .130, .88), (-1.12, .135, .88), (-1.125, .150, .48), (-1.91, .240, .48), (-1.915, .260, .78), (-2.10, .275, .72), (-2.26, .290, .45))], "dark"), (0, -9, 0)))
    for poly, zi in ((WELLF, .60), (WELLR, .58)):
        cx = FX if poly is WELLF else RX; low = .150 if poly is WELLF else .200; arc = [(x + .006 * np.sign(x - cx), max(y, low) + (.006 if y > .3 else 0)) for x, y in poly if y > .02]; arc.sort(key=lambda p: np.arctan2(p[1] - .1, p[0] - cx)); rows = []
        for x, y in arc: q = out(x, y); z1 = (.88 if q is None else float(q[2])) - .012; rows.append([(x, min(y, top(x, z) - .035) if y > .3 else y, z) for z in (z1, (z1 + .72) / 2, .72, .66, zi)])
        m.add(facing(grid(rows, "dark"), (cx, .25, .7))); m.add(facing(grid([[(p[-1][0], low, zi), p[-1]] for p in rows], "dark"), (cx, .3, 3)))
    # the two blades beside the lower grille, and the splitter below them
    B_ = [((1.892, .176, .975), (1.880, .240, .860)), ((1.968, .176, .966), (1.950, .240, .830)), ((2.052, .176, .938), (2.030, .234, .780)), ((2.166, .171, .872), (2.095, .218, .718)), ((2.235, .170, .778), (2.135, .212, .650)), ((2.296, .166, .680), (2.175, .216, .580)), ((2.348, .163, .574), (2.200, .228, .500)), ((2.399, .160, .465), (2.215, .240, .406)), ((2.436, .162, .392), (2.255, .262, .318)), ((2.450, .164, .358), (2.335, .272, .236))]; rows = []
    B_ = [tuple(np.array(path(*[q[k] for q in B_], n=3))) for k in (0, 1)]
    for f, b_ in zip(*B_): d = f - b_; o = np.array([0, 1, 0]); rows.append([b_ - .10 * d * [1, 0, 1] - .012 * o, b_, b_ + .35 * d + .014 * o, b_ + .72 * d + .013 * o, f + .004 * o, f - .006 * o, b_ + .72 * d - .012 * o, b_ + .3 * d - .016 * o])
    m.add(flat(outward(grid(rows, "paint", closed=True, caps=True)), 50))
    SP = [(0, 2.474, 0), (.169, 2.464, 0), (.249, 2.448, 0), (.329, 2.448, 0), (.392, 2.434, 0), (.465, 2.396, 0), (.574, 2.345, 0), (.680, 2.292, 0), (.778, 2.230, 0), (.872, 2.162, .000), (.940, 2.050, .002), (.970, 1.966, .010), (.982, 1.885, .026)]
    m.add(flat(outward(grid([[(x - .20 if z < .85 else x - .05, .146 + e, z * .90), (x - .010, .150 + e, z), (x + .004, .146 + e, z + min(z, .003)), (x + .004, .124 + e * .5, z + min(z, .003)), (x - .008, .118 + e * .5, z), (x - .20 if z < .85 else x - .05, .118, z * .90)] for z, x, e in SP], "black", closed=True, caps=True)), 40))
    m.add(box((2.24, .172, 0), (2.338, .240, .028), "ink")); m.add(box((2.337, .186, 0), (2.341, .226, .017), "ink")); m.add(facing(grid([[(x, y, z) for y in (.146, .21, .270)] for z, x in ((0, 2.326), (.10, 2.322), (.20, 2.308), (.30, 2.280))], "mesh"), (9, .2, 0)))
    m.add(flat(outward(grid([[(x - .05, .268, z), (x, .266, z), (x + .003, .274, z), (x, .282, z), (x - .05, .282, z)] for z, x in ((0, 2.352), (.10, 2.348), (.20, 2.334), (.245, 2.318))], "black", closed=True, caps=True)), 40))
    # headlamps: three round lamps and a small one, each in a bright ring
    global FAR; FAR = Mesh(); LY = lambda x, z: top(x, z)
    for k, (x, z, r_) in enumerate(((2.146, .592, .0255), (2.107, .660, .0265), (2.055, .727, .0265))):
        look = unit(np.array([[.93, .22, .28]]))[0]; c = np.array([x, LY(x, z), z]) + [-.020, -.013, -.006]; fine.add(beam(c - .006 * look, look, r_ * .80)); m.add(spin(c, look, [(r_ + .0045, -.010), (r_ + .004, .004), (r_ + .001, .007), (r_ - .003, .005), (r_ - .005, -.006)], "lamp", 26)); FAR.add(ball(c - .008 * look, (.016, .016, .016), "lens", n=6))
    # sills: black, rising into a wedge ahead of the rear wheel
    E_ = [(1.150, .168, .938), (.90, .168, .934), (.55, .172, .926), (.20, .182, .924), (-.15, .196, .930), (-.42, .226, .946), (-.58, .262, .962), (-.75, .305, .974), (-.92, .338, .984), (-1.05, .350, .988), (-1.112, .350, .988)]; rows = []
    for x, y1, z1 in E_: lo_ = .07 * step((-.4 - x) / .7); q = out(x, max(y1, .20)); zb = (float(q[2]) if q is not None else z1 - .02) - .008; rows.append([(x, y1 - .002, zb - .05), (x, y1, zb), (x, y1 - .006, max(z1 - .006, zb + .006)), (x, (y1 + .125) / 2 + .02, z1 + .004), (x, .128 + lo_, z1 + .008), (x, .114 + lo_, z1 + .002), (x, .114 + lo_, .80)])
    m.add(flat(outward(grid(rows, "black", closed=True, caps=True)), 45))
    # tail: spoiler lip, plate, shelf and fins of the diffuser
    T_ = [(0, -2.455, .884), (.10, -2.454, .883), (.20, -2.450, .881), (.30, -2.440, .876), (.40, -2.420, .869), (.47, -2.390, .860), (.54, -2.335, .844), (.60, -2.275, .826), (.64, -2.235, .814)]; rows = []
    for z, x, y in T_: k = min(1, (.64 - z) / .16); x0 = x + .085 + .03 * k; ya = top(min(x0, back(.80, z) + .05), z); rows.append([(x0, ya - .006, z), (x0 - .002, ya + .0015, z), (x + .04, (ya + y) / 2 + .003 * k, z), (x + .002, y + .004 * k, z), (x - .004 * k, y, z), (x + .002, y - .008, z), (x + .05, y - .016, z)])
    m.add(flat(outward(grid(rows, "paint", closed=True, caps=True)), 45))
    m.add(flat(outward(grid([[(x, y, z) for y, z in ((.452, 0), (.452, .200), (.458, .206), (.566, .206), (.572, .200), (.572, 0))] for x in (-2.450, -2.415)], "plate", closed=True, caps=True)), 40)); words(one, None, "GEMERA", "white", (-2.4515, .512, 0), (0, 0, 1), (0, 1, 0), .046, wide=1.35, shear=.15, bold=.03)
    D_ = [(0, -2.490, .300), (.18, -2.488, .300), (.34, -2.474, .302), (.40, -2.462, .304), (.55, -2.392, .308), (.70, -2.300, .318), (.82, -2.200, .330), (.90, -2.100, .345), (.950, -2.000, .358), (.962, -1.935, .362)]
    m.add(flat(outward(grid([[(x + .16 if z < .85 else x + .04, y + .030, z * .94), (x + .012, y + .006, z), (x, y, z), (x + .003, y - .012, z), (x + .16 if z < .85 else x + .04, y - .045, z * .94)] for z, x, y in D_], "carbon", closed=True, caps=True)), 40))
    m.add(flat(outward(grid([[(x + .20, y + .030, z), (x, y + .008, z), (x - .004, y, z), (x + .20, y - .020, z)] for z, x, y in ((0, -2.455, .238), (.25, -2.450, .238), (.42, -2.420, .236), (.56, -2.350, .230), (.66, -2.250, .222))], "carbon", closed=True, caps=True)), 40))
    for z in (.10, .27, .43, .57): m.add(prism([(-1.98, .270), (-2.36, .292), (-2.400 + .18 * max(0, z - .3), .235), (-2.33, .165), (-2.05, .150)], lambda u, v, w: (u, v, z + w), "black", .010))
    # exhausts in the engine cover
    ex = np.array([-1.545, top(-1.545, .345) + .011, .345]); look = unit(np.array([[-.27, .94, .20]]))[0]; m.add(spin(ex, look, [(.066, -.075), (.0625, -.020), (.0600, .004), (.0565, .010), (.0515, .007), (.048, -.012), (.045, -.042)], "exh", 36)); m.add(spin(ex - .040 * look, look, [(.047, 0), (.0005, .001)], "void", 24))
    w_ = [(-1.76, .010, .000), (-1.72, .036, .006), (-1.66, .054, .012), (-1.60, .063, .017), (-1.55, .064, .017)]; m.add(outward(grid([[(x, top(x, .345) - .012 + h_ * np.cos(a), .345 + r_ * np.sin(a)) for a in np.linspace(-np.pi / 2, np.pi / 2, 11)] for x, r_, h_ in [(a, b_, c + .010) for a, b_, c in w_]], "exh")))
    # mirrors: thin black pods on stalks
    foot = np.array([.780, top(.780, .800) - .006, .800]); m.add(tube(path(tuple(foot), (.700, .852, .850), (.600, .878, .910), n=4), list(np.linspace(.017, .012, 9)), "gloss", 8, squash=.55))
    C_ = np.array([.520, .890, .950]); r_ = [(-np.pi * 2 * k / 20) for k in range(20)]; pw = lambda a, e: np.sign(a) * abs(a) ** e
    lay = lambda k, d, e=0: [tuple(C_ + (d, e + 0.029 * k * pw(np.sin(t), .8), .054 * k * pw(np.cos(t), .8))) for t in r_]
    m.add(flat(outward(grid([lay(.90, -.066), lay(1, -.058), lay(1.02, -.015), lay(.92, .045, .001), lay(.66, .088, .001), lay(.34, .112, 0), lay(.03, .120, 0)], "gloss", closed=True)), 60)); m.add(facing(grid([lay(.88, -.0675), lay(.01, -.0675)], "mirror"), (-9, .9, .95)))
    # badges, wiper
    one.add(shield(ray, (2.432, 1.0, 0), (0, 0, 1), (-1, .3, 0), (-.25, -1, 0), .060)); 
    for w, f in ((1, body), (-1, finder(flipz(clean)))): words(one, f, "Gemera", "gold", (.955, .700, 2. * w), (w, 0, 0), (0, 1, 0), .034, way=(0, 0, -w), wide=1.35, shear=.25, bold=.04, lift=.003)
    on = lambda pts, h: [np.array([x, top(x, abs(z)) + h, z]) for x, z in pts]; one.add(tube(on(path((1.400, 0), (1.28, .06), (1.10, .15), (.86, .27), n=4), .014), .009, "ink", 6))
    i, d = cabin(top); m.add(i); one.add(d); m.P[:, 2] = np.maximum(m.P[:, 2], 0); return m, fine, one

def cabin(top):
    m = Mesh()
    for q in LINING: m.add(q)
    base = lin((-1.25, .960), (-1.0, .945), (-.80, .915), (-.60, .895), (-.35, .880), (-.10, .865), (.149, .850), (.45, .828), (.70, .805), (.95, .785), (1.45, .755))
    rim = path((1.400, 0), (1.385, .20), (1.330, .36), (1.200, .50), (1.02, .610), (.84, .680), (.60, .700), (.30, .705), (0, .700), (-.35, .690), (-.70, .660), (-1.0, .590), (-1.12, .500), (-1.14, .30), (-1.14, 0), n=3)
    m.add(tub(rim, base, .150)); m.add(facing(grid([[(x, .150, z) for x in (1.35, .3, -1.14)] for z in (0, .3, .72)], "dark"), (0, 2, 0)))
    m.add(facing(grid([[(x, min(y, top(x, z) - .035), z) for x, y in ((-1.02, .150), (-1.08, .60), (-1.13, .95), (-1.150, 1.14))] for z in (0, .20, .36, .50)], "trim"), (2, .6, .2)))
    m.add(dash(lin((0, 1.39), (.30, 1.35), (.50, 1.20), (.62, 1.03), (.70, .88)), (0, .15, .30, .45, .58, .67), .74, .785)); m.add(box((-.95, .150, 0), (.72, .42, .085), "trim"))
    
    for dx, dy, z in ((DX, DY - .025, SEAT), (-.76, .0, .330)): q = seat(dx, dy, z, None); q.P[:, 2] = z + (q.P[:, 2] - z) * .84; m.add(q)
    return m, driver(DX, DY, -SEAT, "blue")

def wheel(R, w, hi):                                               # about the hub, outer face towards +z: ten slim black spokes with a gold middle
    rear = w > .30; n, lip, z = 72 if hi else 28, .2965 if rear else .2836, w / 2; zr = z - .010; hub = zr - (.060 if rear else .040); m = Mesh()
    m.add(lathe([(lip - .004, zr - .010), (lip + .005, zr + .004), (lip + .013, z), (R - .022, z + .001), (R - .010, z - .008), (R - .003, z - .024), (R, z - .045), (R, -z + .04), (R - .01, -z + .012), (lip, -z)] if hi else [(lip, zr), (R - .02, z), (R, z - .03), (R, -z + .02), (lip, -z)], "tyre", n))
    m.add(lathe([(lip + .003, zr - .004), (lip, zr + .002), (lip - .006, zr + .002), (lip - .010, zr - .004), (lip - .013, zr - .030)] if hi else [(lip + .002, zr), (lip - .012, zr), (lip - .016, zr - .05), (lip - .030, -z + .06)], "rim", n)); m.add(lathe([(lip - .03, -z + .05), (.02, -z + .05)], "dark", n // 2))
    if hi: m.add(lathe([(lip - .013, zr - .030), (lip - .022, zr - .085), (lip - .032, zr - .11), (lip - .036, -z + .05)], "rim", n))
    r1 = lip - .008; prof = ((-1, -1, 0), (-1, -.12, 0), (-.70, 0, 0), (.70, 0, 0), (1, -.12, 0), (1, -1, 0)) if hi else ((-1.1, -1, 0), (-.9, 0, 0), (.9, 0, 0), (1.1, -1, 0))
    for k in range(10):
        a = k * np.pi / 5 + .157; rr = np.linspace(.040, r1, 9 if hi else 4); t_ = (rr - .040) / (r1 - .040); hf = np.interp(t_, [0, .25, .75, .92, 1], [.0140, .0108, .0100, .0130, .0200]); fz = hub + (zr - .004 - hub) * t_ ** 1.4; dp = np.interp(t_, [0, .7, 1], [.034, .026, .014]); rows = []
        for r, h_, f, dd in zip(rr, hf, fz, dp): c, s = np.cos(a), np.sin(a); rows.append([(c * r - s * u * h_, s * r + c * u * h_, f + v * dd + g) for u, v, g in prof])
        m.add(flat(facing(grid(rows, "rim"), (0, 0, 9)), 40))
    m.add(lathe([(.056, hub - .034), (.054, hub - .004), (.049, hub + .003), (.034, hub + .004)] if hi else [(.054, hub - .02), (.048, hub + .003), (.030, hub + .004)], "rim", 40 if hi else 12)); m.add(lathe([(.0335, hub + .003), (.0325, hub + .012), (.027, hub + .014), (.0005, hub + .015)] if hi else [(.033, hub), (.0005, hub + .014)], "gold", 30 if hi else 12))
    if hi:
        m.add(ball((0, 0, hub + .0135), (.012, .017, .004), "ink", n=7)); zb = hub - .030; m.add(brake(zb + .060, R=.205, r=.125, grooves=0)); t0 = np.pi * (not rear)
        m.add(flat(outward(grid([[(q * np.cos(t0 + t), q * np.sin(t0 + t), zb - d) for q, d in ((.114 + g, .100), (.114 + g, .030 + g), (.146, .020 + g), (.196, .020 + g), (.220 - g, .030 + g), (.220 - g, .100))] for t, g in zip((-.50, -.48, -.43, -.22, 0, .22, .43, .48, .50), (.012, .004, 0, 0, 0, 0, 0, .004, .012))], "caliper", closed=True, caps=True))))
    return m

MATS = {**PC_MATS, "paint": dict(c="#8b8d92", r=.24, m=.45, paint=1), "gloss": dict(c="#08090b", r=.12, m=.0), "disc": dict(c="#54575c", r=.4, m=.4), "black": dict(c="#0e0f11", r=.4, m=.05), "void": dict(c="#040405", r=.95, m=0), "seam": dict(c="#000000", r=.95, m=0), "ink": dict(c="#0c0d0f", r=.4, m=0), "rim": dict(c="#17181a", r=.32, m=.35), "exh": dict(c="#a9a9a8", r=.22, m=.8), "gold": dict(c="#d99a12", r=.30, m=.25), "seat": dict(c="#c88a10", r=.75, m=0), "caliper": dict(c="#1b1c1f", r=.35, m=.1), "mirror": dict(c="#aab2ba", r=.05, m=.9), "plate": dict(c="#15161a", r=.45, m=0), "white": dict(c="#e6e7e8", r=.5, m=0), "red2": dict(c="#a8201e", r=.4, m=0), "blue": dict(c="#1c4fb4", r=.35, m=0), "tail0": dict(c="#3a0508", r=.14, m=.1), "led": dict(c="#e0222a", r=.25, m=0)}

if __name__ == "__main__":
    build("pc/gemera", "Koenigsegg Gemera, silver-grey metallic with black trim, for a detailed view", dict(L=L, W=W, foot=.70, wsX=1.45 + MOVE, glow=[], mats=MATS), bodywork, canopy, extras, wheel,
        front=FRONT, rear=REAR, hi=(20000, 3000), lo=(5400, 700, 2600), crease=1.7, move=MOVE, clear=True, far=lambda: FAR)
