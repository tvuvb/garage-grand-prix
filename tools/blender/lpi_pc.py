"""Lamborghini Countach LPI 800-4, white, for a detailed view: written to js/models/pc/lpi.js.

Eleven photos of the road car were lined up with each other (wheels, lamps, window corners, intakes, shut lines), which gives the position of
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

L, W, MOVE = 4.870, 2.099, 0.                                      # the middle of the car is close to x = 0
FX, RX, FR, RR = 1.350, -1.350, .3305, .3555                       # axles and tyre radii
FRONT, REAR = (FX, FR, .845, .255), (RX, RR, .840, .345)           # hub x, y, z and tyre width
def line(pts): P = np.array(sorted(pts), float); return lambda q: np.interp(q, P[:, 0], P[:, 1])

# ── the body with its cabin in one piece: nine columns from the middle out to the crest above the wheels, then steps down to the floor ──
# Each column goes from nose to tail: (x, z, y). The last one is the crest itself; the one before it is worked out so that the crest stays sharp.
C0 = [(2.505, 0, .385), (2.46, 0, .413), (2.40, 0, .445), (2.2, 0, .548), (2.0, 0, .632), (1.87, 0, .682), (1.78, 0, .737), (1.6, 0, .795), (1.4, 0, .860), (1.2, 0, .925), (1.0, 0, .988), (.8, 0, 1.047), (.65, 0, 1.085), (.5, 0, 1.112), (.35, 0, 1.128), (.2, 0, 1.135), (0, 0, 1.137), (-.2, 0, 1.134), (-.5, 0, 1.116), (-.72, 0, 1.082), (-.9, 0, 1.032), (-1.13, 0, .992), (-1.34, 0, .960), (-1.52, 0, .930), (-1.68, 0, .895), (-1.79, 0, .866), (-1.95, 0, .832), (-2.238, 0, .782)]
C1 = [(2.488, .2, .384), (2.44, .2, .413), (2.38, .2, .445), (2.2, .2, .541), (2.0, .2, .628), (1.87, .2, .680), (1.77, .2, .735), (1.6, .2, .790), (1.4, .2, .853), (1.2, .2, .917), (1.0, .2, .980), (.8, .2, 1.038), (.65, .2, 1.074), (.5, .2, 1.100), (.35, .2, 1.117), (.2, .2, 1.126), (0, .2, 1.129), (-.2, .2, 1.126), (-.5, .21, 1.108), (-.72, .22, 1.074), (-.9, .235, 1.030), (-1.13, .25, .991), (-1.34, .263, .962), (-1.52, .275, .932), (-1.68, .28, .898), (-1.79, .28, .870), (-1.95, .28, .835), (-2.238, .282, .784)]
C2 = [(2.455, .42, .381), (2.41, .415, .407), (2.35, .41, .440), (2.2, .40, .525), (2.0, .40, .614), (1.86, .40, .678), (1.735, .41, .727), (1.6, .41, .765), (1.4, .41, .822), (1.2, .41, .884), (1.0, .405, .949), (.8, .40, 1.007), (.65, .40, 1.043), (.5, .39, 1.074), (.35, .385, 1.094), (.2, .38, 1.104), (0, .38, 1.110), (-.2, .37, 1.110), (-.5, .35, 1.098), (-.72, .33, 1.084), (-.9, .33, 1.060), (-1.13, .345, 1.021), (-1.34, .36, .986), (-1.52, .375, .957), (-1.68, .39, .935), (-1.79, .395, .918), (-1.95, .41, .893), (-2.1, .425, .865), (-2.241, .436, .836)]
C3 = [(2.41, .60, .374), (2.36, .595, .407), (2.30, .59, .441), (2.2, .585, .500), (2.1, .58, .553), (2.0, .58, .599), (1.86, .58, .656), (1.7, .59, .715), (1.6, .60, .745), (1.45, .60, .782), (1.3, .60, .824), (1.147, .595, .868), (1.0, .585, .912), (.84, .565, .963), (.68, .53, 1.010), (.5, .495, 1.052), (.35, .49, 1.070), (.2, .49, 1.079), (0, .49, 1.085), (-.2, .485, 1.085), (-.45, .47, 1.078), (-.6, .465, 1.071), (-.72, .465, 1.059), (-.9, .475, 1.037), (-1.15, .481, 1.007), (-1.37, .479, .979), (-1.58, .479, .949), (-1.77, .481, .920), (-1.945, .485, .893), (-2.1, .50, .866), (-2.225, .51, .837)]
C4 = [(2.345, .72, .367), (2.29, .72, .398), (2.2, .72, .449), (2.041, .73, .534), (1.94, .73, .583), (1.84, .73, .628), (1.7, .73, .684), (1.6, .73, .718), (1.45, .735, .757), (1.36, .75, .772), (1.29, .765, .784), (1.147, .742, .825), (1.0, .698, .874), (.844, .653, .929), (.68, .606, .984), (.5, .562, 1.036), (.35, .556, 1.053), (.2, .557, 1.060), (0, .562, 1.062), (-.15, .565, 1.056), (-.28, .566, 1.047), (-.4, .565, 1.036), (-.58, .572, 1.020), (-.75, .59, 1.002), (-.95, .61, .982), (-1.15, .625, .961), (-1.37, .64, .937), (-1.58, .645, .912), (-1.77, .65, .887), (-1.9, .655, .868), (-2.05, .66, .845), (-2.17, .674, .822)]
C5 = [(2.31, .748, .364), (2.25, .752, .400), (2.14, .770, .464), (2.041, .785, .524), (1.94, .79, .570), (1.84, .80, .611), (1.7, .805, .664), (1.6, .805, .698), (1.45, .805, .736), (1.36, .808, .755), (1.29, .806, .766), (1.17, .812, .764), (1.0, .822, .740), (.82, .826, .712), (.65, .814, .721), (.49, .800, .735), (.26, .774, .757), (.06, .744, .784), (-.13, .719, .815), (-.31, .696, .846), (-.40, .686, .861), (-.65, .688, .876), (-.79, .70, .880), (-.86, .71, .925), (-.95, .72, .930), (-1.15, .735, .917), (-1.37, .745, .898), (-1.58, .745, .878), (-1.80, .745, .856), (-1.9, .75, .843), (-2.03, .755, .826), (-2.135, .765, .810)]
CREST = [(2.274, .772, .361), (2.211, .782, .404), (2.138, .789, .452), (2.070, .806, .499), (1.988, .824, .538), (1.9, .836, .577), (1.8, .846, .615), (1.694, .856, .650), (1.58, .867, .681), (1.46, .880, .703), (1.35, .890, .714), (1.2, .897, .717), (1.05, .890, .706), (.9, .880, .690), (.7, .868, .684), (.5, .862, .692), (.3, .862, .706), (.1, .864, .721), (-.1, .868, .738), (-.3, .874, .757), (-.5, .882, .776), (-.7, .887, .800), (-.85, .885, .826), (-1.0, .887, .838), (-1.2, .888, .843), (-1.4, .884, .843), (-1.6, .875, .842), (-1.8, .862, .838), (-1.95, .851, .822), (-2.073, .833, .800)]
TIGHT = .16                                                        # the column inside the crest: this part of the way to the next one
XF, XE, XN, XT = 2.02, -1.86, 2.505, -2.238
XS = [2.505, 2.452, 2.385, 2.29, 2.17, 2.02, 1.90, 1.79, 1.68, 1.56, 1.44, 1.35, 1.27, 1.16, 1.04, .90, .76, .62, .50, .38, .22, .05, -.10, -.22, -.32, -.42, -.55, -.68, -.785, -.862, -.95, -1.08, -1.22, -1.36, -1.50, -1.62, -1.74, -1.86, -1.98, -2.10, -2.195, -2.238]
CO = [C0, C1, C2, C3, C4, C5, CREST]; CZ, CY = [[curve(sorted((r[0], r[q]) for r in rows)) for rows in CO] for q in (1, 2)]
FX_ = [2.505, 2.488, 2.455, 2.41, 2.345, 2.31, 2.274]; RX_ = [-2.238, -2.238, -2.241, -2.225, -2.17, -2.135, -2.073]      # where each column starts and ends
A = list(range(8)); KK = 8
def ends(x): return max(0., (x - XF) / (XN - XF)), max(0., (XE - x) / (XE - XT))
def along(i, c):
    x = XS[i]; u, v = ends(x); x = XF + (FX_[c] - XF) * u if u else XE + (RX_[c] - XE) * v if v else x; return np.array([x, float(CY[c](x)), float(CZ[c](x))])
def btop(i, j):
    if j < 6: p = along(i, j)
    elif j == 7: p = along(i, 6)
    else: a, b = along(i, 6), along(i, 5); p = a + (b - a) * TIGHT; p[1] += .10 * TIGHT * abs(b[1] - a[1])
    return tuple(float(q) for q in p)
# down the side: for each step a height and a distance from the middle, both along the car
T0 = [None, None]
SY = [curve([(2.274, .345), (2.0, .515), (1.8, .590), (1.6, .650), (1.35, .688), (1.1, .678), (.9, .662), (.5, .666), (0, .698), (-.4, .738), (-.7, .775), (-.9, .800), (-1.2, .815), (-1.4, .815), (-1.6, .812), (-1.8, .806), (-2.073, .776)]),
      curve([(2.274, .325), (2.0, .46), (1.8, .545), (1.6, .628), (1.35, .670), (1.1, .650), (.9, .61), (.5, .585), (0, .640), (-.4, .695), (-.68, .722), (-.9, .735), (-1.2, .745), (-1.4, .748), (-1.6, .73), (-1.8, .71), (-2.073, .705)]),
      curve([(2.274, .29), (2.0, .37), (1.73, .40), (1.35, .45), (.975, .42), (.5, .43), (-.2, .43), (-.9, .45), (-1.35, .5), (-1.73, .48), (-1.9, .51), (-2.073, .52)]),
      curve([(2.274, .215), (2.155, .247), (1.75, .254), (.95, .27), (-.19, .302), (-.875, .313), (-1.35, .35), (-1.76, .40), (-1.9, .43), (-2.073, .43)]),
      curve([(2.274, .18), (2.0, .185), (1.75, .19), (.95, .19), (-.19, .20), (-.96, .205), (-1.35, .30), (-1.76, .375), (-1.9, .385), (-2.073, .385)]),
      curve([(2.274, .152), (1.69, .137), (1.0, .135), (-.96, .128), (-1.35, .26), (-1.76, .358), (-1.9, .358), (-2.073, .358)]),
      curve([(2.274, .140), (1.69, .125), (1.0, .122), (-.96, .116), (-1.35, .25), (-1.76, .345), (-1.9, .345), (-2.073, .345)])]
SZ_ = [curve([(2.274, .774), (2.0, .836), (1.8, .864), (1.6, .885), (1.35, .912), (1.1, .908), (.9, .892), (.5, .876), (0, .880), (-.4, .894), (-.7, .905), (-.9, .905), (-1.2, .915), (-1.4, .915), (-1.6, .900), (-1.8, .883), (-2.073, .838)]),
      curve([(2.274, .776), (2.0, .850), (1.8, .896), (1.6, .925), (1.35, .935), (1.1, .935), (.9, .918), (.5, .908), (0, .915), (-.4, .926), (-.68, .940), (-.9, .958), (-1.2, .985), (-1.4, .996), (-1.6, .968), (-1.8, .925), (-2.073, .838)]),
      curve([(2.274, .779), (2.155, .808), (2.0, .868), (1.88, .918), (1.73, .948), (1.35, .96), (.975, .966), (.5, .945), (-.2, .945), (-.6, .955), (-.9, .978), (-1.35, .985), (-1.65, .965), (-1.73, .947), (-1.9, .878), (-2.073, .81)]),
      curve([(2.274, .778), (2.155, .809), (2.0, .863), (1.75, .932), (.95, .944), (-.19, .934), (-.875, .967), (-1.35, .97), (-1.76, .930), (-1.9, .871), (-2.073, .80)]),
      curve([(2.274, .776), (2.155, .805), (2.0, .857), (1.75, .920), (1.0, .932), (-.19, .932), (-.96, .945), (-1.35, .95), (-1.76, .927), (-1.9, .868), (-2.073, .79)]),
      curve([(2.274, .772), (2.0, .850), (1.69, .900), (1.0, .920), (-.96, .927), (-1.35, .93), (-1.76, .922), (-1.9, .862), (-2.073, .78)]),
      curve([(2.274, .740), (2.0, .815), (1.69, .86), (1.0, .88), (-.96, .89), (-1.35, .89), (-1.76, .88), (-1.9, .82), (-2.073, .74)])]
# down the nose and down the tail: for each step the height in the middle and at the corner, and how far x moves back
NOSE = [(-.001, .362, .002), (-.020, .308, .014), (-.040, .275, .024), (-.060, .245, .030), (-.045, .205, .025), (-.030, .165, .010), (-.080, .150, .040)]            # middle: x, y; corner x back
TAIL = [(0, .765, 0), (.012, .690, .012), (.050, .600, .065), (.130, .500, .150), (.200, .430, .172), (.250, .372, .180), (.260, .350, .20)]
def bskirt(i, j, k):
    x, y, z = btop(i, j)
    if k == 0: return x, y, z
    u, v = ends(XS[i]); k -= 1; c = min(z / .80, 1.) ** 4
    if j == 7:
        w = u ** 2; X = x - NOSE[k][2] * w; w = v; X += TAIL[k][2] * w; return float(X), float(SY[k](x)), float(SZ_[k](x))
    n = 7; e = along(i, 6)                                          # the end of the car: between the middle and the corner
    if i == 0: X = x + NOSE[k][0] * (1 - c) - NOSE[k][2] * c; Y = NOSE[k][1] * (1 - c) + float(SY[k](2.274)) * c; Z = z * (1 + (float(SZ_[k](2.274)) / .772 - 1) * c)
    else: X = x + TAIL[k][0] * (1 - c) + TAIL[k][2] * c; Y = TAIL[k][1] * (1 - c) + float(SY[k](-2.073)) * c + (y - .80) * max(0, 1 - k / 2) * (1 - c); Z = z * (1 + (float(SZ_[k](-2.073)) / .833 - 1) * c)
    return float(X), float(Y), float(Z)
def whole(level=2): return shell(*cage(len(XS) - 1, 7, KK - 1, btop, bskirt), level, "paint")
sharp = lambda *p: [q for q in p for _ in (0, 1)]
def opening(pts): return smooth_loop(pts, 4)
WELLF = opening(sharp((1.012, .0), (1.007, .137)) + [(.955, .262)] + [(.946, .315), (.960, .365), (.982, .412), (1.054, .530), (1.110, .592), (1.165, .640), (1.215, .664), (1.275, .671), (1.345, .668), (1.42, .658), (1.498, .641), (1.548, .611), (1.597, .567), (1.645, .506), (1.690, .443), (1.728, .385), (1.752, .322), (1.757, .285), (1.750, .254)] + sharp((1.693, .137), (1.688, .0)))
WELLR = opening(sharp((-1.752, .0), (-1.757, .368)) + [(-1.728, .425), (-1.658, .565), (-1.600, .647), (-1.560, .690), (-1.50, .717), (-1.44, .726), (-1.35, .726), (-1.23, .722), (-1.15, .700), (-1.09, .668), (-1.030, .605), (-.965, .515), (-.905, .416), (-.875, .352), (-.873, .305), (-.905, .240)] + sharp((-.956, .125), (-.960, .0)))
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
mirror = lambda H, n=1: smooth_loop([q for q in H + [(-a, b) for a, b in H[-2:0:-1]] for _ in range(2 if n == 1 else 1)], 2 if n == 1 else n)
poly_ = lambda *p: np.array(list(p) + [p[0]], float)
SCREENZ = mirror([(0, 1.775), (.10, 1.773), (.30, 1.754), (.411, 1.733), (.50, 1.655), (.60, 1.548), (.70, 1.425), (.782, 1.297), (.7395, 1.147), (.6955, .998), (.651, .844), (.605, .681), (.559, .512), (.50, .533), (.386, .592), (.335, .632), (.189, .676), (.06, .705), (0, .708)], 3)      # (z, x) windscreen with the black panel below it
GLASSZ = [(0, 1.660), (.15, 1.655), (.30, 1.632), (.45, 1.572), (.58, 1.480), (.68, 1.385), (.755, 1.292)]       # where the glass itself ends
DOORW = np.array(smooth_loop(sharp((-.281, 1.034)) + [(-.17, 1.044), (-.03, 1.049), (.13, 1.041), (.26, 1.022), (.385, .996), (.508, .966), (.62, .934), (.72, .904), (.83, .868), (.925, .838), (1.03, .804)] + sharp((1.172, .770)) + [(1.01, .741)] + sharp((.815, .708)) + [(.55, .735), (.29, .766), (0, .808)] + sharp((-.321, .849)), 3))
BAR = poly_((.700, .930), (.752, .930), (.846, .690), (.800, .690)); REARB = poly_((-.40, 1.10), (-.175, 1.10), (-.232, .80), (-.40, .80))
INTAKE = np.array(smooth_loop(sharp((-.676, .729), (-.386, .740), (.489, .553), (-.218, .397)) + [(-.40, .407)] + sharp((-.480, .411)) + [(-.555, .50), (-.62, .615)], 3))
SCOOP = poly_((-.868, .867), (-.888, .905), (-.885, .940), (-.850, .966), (-.680, .984), (-.700, .925), (-.708, .893), (-.80, .880))
DOORF = path((.815, .706), (.955, .619), (1.056, .528), n=3); DOORR = path((-.306, .832), (-.340, .822), (-.408, .783), (-.392, .762), (-.372, .738), n=3); DOORL = [(-.219, .396), (-.180, .299)]
SILL = path((-.880, .306), (-.18, .299), (.374, .289), (.951, .271), n=3); KICK = poly_((-.665, .150), (-.500, .270), (.742, .249), (.862, .150))
LAMP = np.array(smooth_loop(sharp((.832, 1.834), (.8065, 2.038), (.505, 2.226), (.466, 2.096)), 2)); LAMPIN = np.array(smooth_loop(sharp((.816, 1.858), (.796, 2.030), (.514, 2.206), (.482, 2.103)), 2))
HOOD = path((1.731, .411), (1.845, .409), (2.065, .437), (2.285, .476), (2.443, .503), n=4)
SLOT = mirror([(0, 1.872), (.20, 1.868), (.34, 1.858), (.411, 1.838), (.355, 1.878), (.20, 1.892), (0, 1.897)], 3)
BAND = mirror([(0, .379), (.30, .377), (.50, .370), (.64, .361), (.758, .351), (.785, .306), (.60, .309), (.45, .304), (.30, .296), (0, .291)]); LOWER = mirror([(0, .258), (.33, .258), (.418, .254), (.440, .215), (.500, .150), (.500, .10), (0, .10)])
SIDEIN = np.array(smooth_loop(sharp((.803, .246), (.515, .247)) + sharp((.553, .172)) + sharp((.764, .172)), 2))
MARKF = poly_((1.728, .396), (1.880, .378), (1.856, .364), (1.743, .376)); MARKR = poly_((-1.773, .676), (-1.615, .640), (-1.635, .622), (-1.748, .654))
PANEL = mirror([(0, .760), (.285, .773), (.36, .797), (.441, .823), (.643, .816), (.823, .795), (.824, .712), (.643, .697), (.470, .687), (.441, .683), (.36, .710), (.285, .734), (0, .729)])
UNDER = mirror([(0, .697), (.27, .702), (.36, .674), (.435, .640), (.515, .530), (.600, .420), (.655, .345), (.66, .20), (0, .20)])
VENT = np.array(smooth_loop(sharp((.590, .611), (.842, .621), (.872, .513), (.594, .505)), 2))
DECK = path((-.581, .470), (-1.418, .475), (-1.947, .485), n=4); CROSS = [(-1.947, .485), (-1.885, .659), (-1.806, .806)]; EDGE_ = [(-1.806, .806), (-1.95, .806), (-2.100, .800)]; MID = [(-1.947, .485), (-1.951, .410), (-1.948, .266), (-1.946, -.1)]
COVER = mirror([(0, .566), (.05, .562), (.120, .548), (.187, .530), (.236, .448), (.215, .34), (.185, .18), (.160, -.05), (.148, -.42), (.178, -.60), (.203, -.76), (.220, -.95), (.240, -1.13), (.266, -1.40), (.288, -1.60), (.292, -1.650), (.262, -1.768), (.236, -1.792), (0, -1.797)], 2)
LOUV = [((-.646, .879), (-.609, .881), (-.556, 1.007), (-.591, 1.011)), ((-.566, .874), (-.529, .876), (-.466, 1.017), (-.501, 1.017)), ((-.486, .868), (-.449, .870), (-.384, 1.023), (-.421, 1.023)), ((-.405, .861), (-.368, .861), (-.314, 1.026), (-.350, 1.028))]
def push(m, f, d, where):                                          # moves the surface by f(x, y) along d (an axis) and turns the normals with it
    x, y = m.P[:, 0].copy(), m.P[:, 1].copy(); e = .002; w = where(m.P); gx, gy = (f(x + e, y) - f(x - e, y)) / 2 / e, (f(x, y + e) - f(x, y - e)) / 2 / e; m.P[:, d] += f(x, y) * w; m.N = unit(m.N - np.c_[gx, gy, 0 * gx] * (np.maximum(m.N[:, 2], 0) * w)[:, None]); return m
def calm(m, near, rounds):                                         # evens out the shading where near is true
    E = m.edges(); E = E[near[E].any(1)]
    for _ in range(rounds):
        t = m.N * .5
        for a, c in ((0, 1), (1, 0)): np.add.at(t, E[:, a], m.N[E[:, c]])
        m.N[near] = unit(t[near])
    return m

flank = lambda P: P[:, 2] > .55; up_ = lambda P: P[:, 1] > .45; nose = lambda P: P[:, 0] > 1.95; aft = lambda P: P[:, 0] < -1.80; cab = lambda P: (P[:, 2] > .45) & (P[:, 1] > .68)
_whole = []
def one_piece():
    if _whole: return _whole[0]
    b = whole(); b.refine(lambda P: np.where(P[:, 2] > .6, np.minimum(abs(sdf(WELLF, P[:, 0], P[:, 1]) - .02), abs(sdf(WELLR, P[:, 0], P[:, 1]) - .02)) - .035, 9.), .016); clean = Mesh(b.P, b.N, b.T, b.S, b.U)
    # windscreen and side windows
    sc = lambda P: np.where((P[:, 0] > .4) & (P[:, 1] > .60), sdf(SCREENZ, P[:, 2], P[:, 0]), 9.); b.cut(sc, "gloss", ["paint"], .016); gz = lambda P: P[:, 0] - np.interp(P[:, 2], *np.array(GLASSZ).T); b.cut(lambda P: np.maximum(sc(P) + .016, gz(P)), "window", ["gloss"], .018)
    dw = lambda P: SB(P, DOORW, SIDEV, cab); b.cut(dw, "gloss", ["paint"], .014); b.cut(lambda P: np.maximum.reduce([dw(P) + .014, -SB(P, BAR, SIDEV, cab), -SB(P, REARB, SIDEV, cab)]), "window", ["gloss"], .014)
    _whole.append((b, clean)); return _whole[0]

def bodywork():
    b, clean = one_piece(); b = b.take(np.isin(b.S, ["paint"])); flare(b); wells(b)
    seam(b, HOOD, TOPX, .0020, "seam", up_ if 0 else (lambda P: P[:, 1] > .36), .014, ["paint"])
    # headlamps
    h = lambda P: SB(P, LAMP, (2, 0), up_); b.cut(h, "gloss", ["paint"], .012); hi_ = lambda P: SB(P, LAMPIN, (2, 0), up_); b.cut(hi_, "lampbox", ["gloss"], .012); h = b.S == "lampbox"; cover = b.take(h); cover.S[:] = "cover"; b.pocket(h, move(-.016, -.034, 0), "black", "black")
    # nose: slot under the bonnet, the band with the name, three openings
    b.cut(lambda P: SB(P, SLOT, (2, 0), lambda P: P[:, 0] > 1.7), "x", ["paint"], .012); dent(b, b.S == "x", move(-.02, -.035, 0), "black", "black")
    front_ = lambda P: P[:, 0] > 2.10
    b.cut(lambda P: SB(P, BAND, (2, 1), front_), "x", ["paint"], .010); b.pocket(b.S == "x", move(-.034, 0, 0), "black", "black")
    b.cut(lambda P: SB(P, SIDEIN, (2, 1), front_), "x", ["paint"], .012); b.pocket(b.S == "x", move(-.12, 0, -.03), "black", "mesh"); b.cut(lambda P: SB(P, LOWER, (2, 1), front_), "x", ["paint"], .012); b.pocket(b.S == "x", move(-.10, 0, 0), "black", "mesh")
    seam(b, [(1.750, .254), (2.158, .2475)], SIDEV, .0018, "seam", flank, .014, ["paint"])
    b.cut(lambda P: SB(P, MARKF, SIDEV, flank), "amber", ["paint"], .010); b.cut(lambda P: SB(P, MARKR, SIDEV, flank), "tail3", ["paint"], .010)
    # side: the big intake, louvres, the opening behind them, shut lines, the step above the sill
    f = lambda P: SB(P, INTAKE, SIDEV, flank); b.cut(f, "carbon", ["paint"], .012); g = lambda P: f(P) + np.interp(P[:, 0], [-.70, -.40, .30, .50], [.022, .016, .005, .004]); b.cut(g, "x", ["carbon"], .012); b.pocket(b.S == "x", lambda P, N: np.c_[0 * P[:, 0], 0 * P[:, 0], -.004 - .085 * step((.50 - P[:, 0]) / 1.0)], "black", "dark")
    for q in LOUV: b.cut(lambda P: SB(P, poly_(*q), SIDEV, cab), "x", ["paint"], .010); b.pocket(b.S == "x", move(-.012, 0, -.045), "black", "black")
    b.cut(lambda P: SB(P, SCOOP, SIDEV, lambda P: (P[:, 2] > .56) & (P[:, 1] > .84)), "x", ["paint"], .010); b.pocket(b.S == "x", move(-.10, -.01, -.03), "black", "black")
    b.cut(lambda P: np.where((P[:, 1] > .7) & flank(P), np.hypot((P[:, 0] + .665) / .075, (P[:, 2] - .752) / .026) - 1, 9.) * .026, "x", ["paint"], .010); dent(b, b.S == "x", move(0, -.012, 0), "black", "black")
    for p in (DOORF, DOORR, DOORL): seam(b, p, SIDEV, .0020, "seam", lambda P: (P[:, 2] > .66), .014, ["paint"])
    seam(b, SILL, SIDEV, .0024, "seam", flank, .014, ["paint"]); b.cut(lambda P: SB(P, KICK, SIDEV, flank), "kick", ["paint"], .014); b.pocket(b.S == "kick", move(0, 0, -.012), "paint", "paint", soft=False)
    seam(b, [(-1.773, .676), (-1.93, .713), (-2.07, .748)], SIDEV, .0018, "seam", flank, .014, ["paint"])
    # tail: black panel for the lamps, the body coloured bar below it, dark grille, vents
    b.cut(lambda P: SB(P, PANEL, (2, 1), aft), "x", ["paint"], .010); b.pocket(b.S == "x", move(.026, 0, 0), "black", "black"); b.cut(lambda P: SB(P, UNDER, (2, 1), lambda P: P[:, 0] < -1.75), "x", ["paint"], .012); b.pocket(b.S == "x", move(.060, 0, 0), "black", "mesh")
    b.cut(lambda P: SB(P, VENT, (2, 1), lambda P: P[:, 0] < -1.7), "x", ["paint"], .012); b.pocket(b.S == "x", move(.075, 0, 0), "black", "mesh")
    # engine cover and the black panel in the roof; shut lines of the deck
    top_ = lambda P: P[:, 1] > .72; c = lambda P: SB(P, COVER, (2, 0), top_); b.cut(c, "gloss", ["paint"], .012); b.cut(lambda P: np.maximum(c(P) + .010, P[:, 0] + .73), "x", ["gloss"], .012); dent(b, b.S == "x", move(0, -.085, 0), "black", "dark"); b.cut(lambda P: np.maximum(c(P) + .012, .02 - P[:, 0]), "x", ["gloss"], .012); dent(b, b.S == "x", lambda P, N: np.c_[0 * P[:, 0], -.010 * step((P[:, 0] - .02) / .40), 0 * P[:, 0]], "black", "gloss")
    for p in (DECK, CROSS, EDGE_, MID): seam(b, p, TOPX, .0020, "seam", top_, .014, ["paint"])
    LOWB = curve([(2.3, .150), (1.69, .137), (1.0, .135), (-.96, .127), (-1.35, .250), (-1.76, .350), (-2.0, .350)]); b.cut(lambda P: np.where(P[:, 2] > .6, P[:, 1] - LOWB(P[:, 0]), 9.), "carbon", ["paint"], .016)
    return b.clean(), cover, clean

def flare(m):                                                      # the rolled lip round the wheel openings
    for poly in (WELLF, WELLR): push(m, lambda x, y: .006 * np.exp(-(np.clip(sdf(poly, x, y), -.01, 9) / .020) ** 2) * step((y - .15) / .2), 2, lambda P: step((P[:, 2] - .60) / .08))
    return m
FAR = LONE = None; LINING = []; DX, DY, SEAT = -.06, -.012, .36
def canopy():
    b, clean = one_piece(); c = b.take(np.isin(b.S, ["gloss", "window"])); LINING[:] = [lining(clean.take(clean.P[clean.T][:, :, 1].min(1) > .80), lambda p: (p[:, 1] > .90) & (p[:, 0] < .72) & (p[:, 0] > -.40) & (p[:, 2] < .60))]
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

def hexa(c, w, h, n, u):                                           # a six-sided outline round c: half width w along u, half height h
    v = np.cross(n, u); return [np.array(c) + a * w * u + b * h * v for a, b in ((-1, 0), (-.56, 1), (.56, 1), (1, 0), (.56, -1), (-.56, -1), (-1, 0))]
def extras(clean, roof):
    ray = finder(clean, flipz(clean)); body = finder(clean); m, fine, one = Mesh(), Mesh(), Mesh(); hit = lambda o, d: ray(tuple(o), tuple(d)); deck = lambda x, z: ray((x, 3, max(abs(z), .002)), (0, -1, 0)); top = lambda x, z: deck(x, z)[1]
    near = lambda o, d, e: next((q for a in (0, .0004, -.0004, .0011, -.0011, .003) for q in [body(tuple(np.array(o) + a * np.array(e)), d)] if q is not None), None)
    out = lambda x, y: near((x, y, 3), (0, 0, -1), (1, 1, 0)); back_ = lambda y, z: near((-4, y, max(z, .002)), (1, 0, 0), (0, 1, -1))[0]; fore = lambda y, z: near((4, y, max(z, .002)), (-1, 0, 0), (0, 1, -1))[0]
    # floor and the inside of the wheel openings
    m.add(facing(grid([[(x, y, w * z) for w in (0, .5, 1)] for x, y, z in ((2.36, .125, .42), (2.25, .125, .72), (1.70, .125, .84), (1.695, .125, .50), (1.005, .125, .50), (1.0, .125, .86), (-.955, .118, .88), (-.96, .118, .46), (-1.30, .125, .46), (-1.755, .225, .46), (-1.76, .24, .60), (-2.02, .33, .60))], "dark"), (0, -9, 0)))
    for poly, zi in ((WELLF, .52), (WELLR, .47)):
        cx = FX if poly is WELLF else RX; arc = [(x + .006 * np.sign(x - cx), max(y, .13 if x > -1.6 else .366) + (.006 if y > .3 else 0)) for x, y in poly if y > .02]; arc.sort(key=lambda p: np.arctan2(p[1] - .1, p[0] - cx)); rows = []
        for x, y in arc: q = out(x, y); z1 = (.88 if q is None else float(q[2])) - .012; rows.append([(x, y, z) for z in (z1, (z1 + .72) / 2, .72, .60, zi)])
        m.add(facing(grid(rows, "dark"), (cx, .25, .7))); m.add(facing(grid([[(p[-1][0], float(np.interp(p[-1][0], [-1.755, -1.30], [.225, .125])), zi), p[-1]] for p in rows], "dark"), (cx, .3, 3)))
    # splitter under the nose, sills
    lip = path((2.440, 0), (2.436, .16), (2.424, .30), (2.418, .355), (2.478, .415), (2.474, .47), (2.452, .53), (2.398, .655), (2.316, .775), (2.20, .820), (2.0, .872), (1.80, .902), (1.672, .918), n=3); P_ = np.array(lip); t_ = np.gradient(P_, axis=0); n2 = np.c_[t_[:, 1], -t_[:, 0]]; n2 /= np.linalg.norm(n2, axis=1)[:, None]; n2 *= np.sign(n2[:, 0].sum()); n2[0] = (1, 0)
    m.add(flat(facing(grid([[(p[0] - n[0] * d, y, p[1] - n[1] * d) for d, y in ((.16, .146), (.05, .143), (.006, .138), (0, .131), (.002, .119), (.012, .113), (.16, .113))] for p, n in zip(P_, n2)], "carbon"), (5, .5, 3)), 45))
    X = np.r_[-.972, np.linspace(-.94, .98, 13), 1.012]; w_ = lambda x: .016 + .014 * step((.9 - x) / 1.6); so = lambda x, y: float((out(float(np.clip(x, -.945, .995)), y) if 1 else 0)[2])
    m.add(flat(outward(grid([[(x, y, so(x, .165) + w_(x) * d) for y, d in ((.150, -1.2), (.146, .25), (.138, .85), (.126, 1.), (.112, .8), (.098, .3), (.094, -1.5))] for x in X], "carbon", closed=True, caps=True)), 45))
    # name in the band, slats in the openings
    ff = lambda z, y: np.array((fore(y, z), y, z))
    for y in (.348, .326): m.add(outward(tube([ff(z, y - .010 * (z / .74) ** 2) - (.022, 0, 0) for z in np.linspace(0, .745, 9)], .0045, "gloss", 5)))
    words(one, None, "countach", "script", (fore(.337, 0) - .010, .337, 0), (0, 0, -1), (0, 1, 0), .026, 1.75, bold=.03, shear=.30)
    for y in (.232, .205, .180): m.add(outward(tube([ff(z, y) - (.050, 0, 0) for z in np.linspace(0, .42, 5)], .0050, "black", 5)))
    for y in (.224, .200): fine.add(outward(tube([ff(z, y) - (.060, 0, 0) for z in np.linspace(.545, .765, 5)], .0045, "black", 5)))
    # headlamps: a row of small lenses above two light bars
    L_ = lambda u, v, d: (lambda q: np.array([q[0], top(q[0], q[1]) + d, q[1]]))(((np.array(LAMPIN[0]) * 0 + np.array([[.482, 2.103], [.816, 1.858], [.514, 2.206], [.796, 2.030]])[0] * (1 - u) * (1 - v) + np.array([.816, 1.858]) * u * (1 - v) + np.array([.514, 2.206]) * (1 - u) * v + np.array([.796, 2.030]) * u * v))[::-1])
    bar = lambda v0, v1, u0, u1, d, slot: outward(grid([[L_(u, v0, d - .010), L_(u, v0, d), L_(u, v1, d), L_(u, v1, d - .010)] for u in np.linspace(u0, u1, 7)], slot, closed=True, caps=True))
    global FAR; FAR = Mesh()
    for q in (fine, FAR): q.add(bar(.74, .84, .05, .90, -.008, "lamp")); q.add(bar(.52, .60, .05, .78, -.012, "bar"))
    fine.add(bar(.645, .69, .04, .84, -.012, "steel2"))
    for u in (.20, .31, .42, .53): fine.add(beam(L_(u, .30, -.020), (.80, .55, .05), .013)); fine.add(collar(L_(u, .30, -.020), (.80, .55, .05), .013))
    # slats over the engine
    zc = curve([(-.76, .203), (-.95, .220), (-1.13, .240), (-1.40, .266), (-1.60, .288), (-1.80, .28)]); yc = lambda x: float(CY[1](x))
    for x0, x1 in ((-.70, -.925), (-.945, -1.125), (-1.145, -1.325), (-1.345, -1.525)):
        y0, y1 = yc(x0) - .030, yc(x1) + .006; z0, z1 = float(zc(max(min(x0, -.76), -1.8))) - .030, float(zc(x1)) - .034; zf = z1 - .055
        m.add(flat(outward(grid([[(x0, y0 - e, z) if t == 0 else (x1 + (.045 if z > zf else 0), y1 - e, z) for t, e in ((0, 0), (1, 0), (1, .014), (0, .014))] for z in (0, zf, z1)], "gloss", closed=True, caps=True)), 40))
    for x in (-1.56, -1.60, -1.64, -1.68, -1.72, -1.755): m.add(outward(tube([(x, yc(x) - .028, z) for z in (0, .10, .225)], .010, "black", 5, squash=.6)))
    # tail lamps: three six-sided rings on each side
    for z, y in ((.436, .752), (.598, .755), (.756, .756)):
        x0 = back_(y, z) ; e = .02; n = unit(np.cross(np.array([[back_(y, z + e) - back_(y, z - e), 0, 2 * e]]), np.array([[back_(y + e, z) - back_(y - e, z), 2 * e, 0]])))[0]; n = n * (-np.sign(n[0])); u = unit(np.cross([[0, 1, 0]], n))[0]; c = np.array([x0, y, z]) + n * -.004
        R_ = lambda k, h, d: [p + n * d for p in hexa(c, .073 * k, .0385 * h, n, u)]
        m.add(flat(facing(grid([R_(1.06, 1.10, -.022), R_(1.04, 1.08, -.002), R_(.97, .96, .002)], "red2"), tuple(c + 5 * n)), 30)); m.add(flat(facing(grid([R_(.97, .96, .002), R_(.92, .87, .003), R_(.85, .73, .001), R_(.82, .68, -.014)], "tail"), tuple(c + 5 * n)), 30)); m.add(facing(grid([R_(.82, .68, -.012), R_(.01, .01, -.012)], "dark"), tuple(c + 5 * n)))
        fine.add(outward(tube([c + u * s * .040 + n * -.008 for s in (-1, 0, 1)], .0045, "exh", 6)))
    m.add(facing(grid([[(back_(.752, z) - .001 + d, y, z) for d, y in ((.012, .765), (-.001, .764), (-.001, .756), (.012, .755))] for z in (0, .08, .145)], "tail3"), (-9, .80, 0))); m.add(outward(grid([[(back_(.745, z) + .004 + d, .7455 + h, z) for d, h in ((0, .006), (0, -.006), (.014, -.006), (.014, .006))] for z in (0, .14, .28, .345)], "gloss", closed=True)))
    words(one, None, "Lamborghini", "script", (back_(.745, 0) - .002, .7445, 0), (0, 0, 1), (0, 1, 0), .027, 1.05, bold=.02, shear=.35)
    # number plate, lower part of the tail with four exhausts
    xp = back_(.60, .10) - .002; one.add(box((xp, .548, -.242), (xp + .012, .654, .242), "plate")); words(one, None, "countach", "white", (xp - .0016, .609, 0), (0, 0, 1), (0, 1, 0), .046, 1.75, bold=.03, shear=.30)
    for k, s in enumerate(("green", "white", "red")): z0 = -.180 + .122 * k; one.add(facing(grid([[(xp - .0016, y, z0 + z + .3 * (y - .565)) for z in (0, .112)] for y in (.562, .570)], s), (-9, .6, 0)))
    B_ = [(0, .536), (.285, .532), (.350, .478), (.345, .428), (.278, .354), (0, .350)]
    m.add(flat(outward(grid([[(x + .06 * (.45 - y) * (x < -2.2), y, z * k) for z, y in B_] + [(x, .45, 0)] * 0 for x, k in ((-2.02, 1.0), (-2.292, 1.0), (-2.300, .985))], "diff")), 35)); m.add(facing(grid([[(-2.300 + .06 * (.45 - y), y, z * .985) for z, y in B_], [(-2.300, .445, .16)] * 6], "diff"), (-9, .45, .1))); m.add(facing(grid([[(-2.300 + .06 * (.45 - y), y, 0) for y in (.536, .443, .350)], [(-2.2995, .445, .16)] * 3], "diff"), (-9, .45, .1)))
    T_ = np.linspace(0, 2 * np.pi, 25)
    for z in (.119, .227): ring = lambda x, r_: [(x, .417 + r_ * np.sin(t), z + r_ * np.cos(t)) for t in T_]; m.add(facing(grid([ring(-2.29, .0455), ring(-2.322, .0455), ring(-2.326, .0430), ring(-2.322, .0395), ring(-2.25, .0385)], "exh"), (-2.3, 5, z))); m.add(facing(grid([ring(-2.30, .039), ring(-2.30, .001)], "dark"), (-9, .417, z)))
    for y in (.392, .408, .424, .440): fine.add(outward(tube([(-2.301, y, z) for z in (0, .03, .058)], .0035, "black", 5)))
    w = [[(-2.05, .520, .33), (-2.06, .525, .47), (-2.03, .495, .56), (-1.94, .40, .655), (-1.90, .30, .69)], [(-2.285, .508, .33), (-2.300, .512, .47), (-2.235, .478, .575), (-2.09, .375, .650), (-1.93, .235, .690)], [(-2.295, .478, .33), (-2.312, .480, .48), (-2.245, .445, .588), (-2.095, .335, .662), (-1.92, .195, .700)], [(-2.20, .40, .33), (-2.20, .40, .47), (-2.14, .37, .56), (-2.02, .29, .63), (-1.90, .185, .66)], [(-1.95, .33, .33), (-1.95, .33, .47), (-1.93, .32, .56), (-1.90, .27, .62), (-1.88, .19, .64)]]
    m.add(flat(facing(grid(w, "diff"), (-2.6, .40, .9)), 35)); m.add(flat(facing(grid([[p[-1] for p in w], [(-1.90, .24, .665)] * 5], "diff"), (-1.9, .2, 3)), 35))
    m.add(outward(grid([[(x + dx, y, float(out(x, y)[2]) + dz) for dx, dz in ((-.020, -.05), (-.016, -.004), (.004, -.010), (.010, -.05))] for x, y in ((-.352, .728), (-.32, .66), (-.27, .54), (-.218, .412))], "gloss", closed=True)))
    # mirrors
    q0 = [(.665, .858, 1.092), (.672, .893, 1.060), (.705, .900, .985), (.745, .896, .915), (.810, .862, .888), (.800, .822, .890), (.735, .800, .900), (.690, .806, .985), (.668, .828, 1.075)]; C_ = np.mean(q0, 0); lay = lambda k, d: [tuple(C_ + (np.array(p) - C_) * k + (d, 0, 0)) for p in q0]
    m.add(flat(outward(grid([lay(.86, -.055), lay(1, -.045), lay(1.02, -.010), lay(.95, .030), lay(.74, .060), lay(.35, .078), lay(.02, .082)], "gloss", closed=True)), 55)); m.add(facing(grid([lay(.86, -.053), lay(.01, -.053)], "mirror"), (-9, .9, 1)))
    m.add(flat(outward(grid([[(x - .050, y, z - .008), (x - .040, y, z + .012), (x + .035, y, z + .012), (x + .050, y, z), (x + .035, y, z - .012), (x - .040, y, z - .014)] for x, y, z in ((.768, .690, .868), (.775, .730, .884), (.790, .790, .902), (.790, .83, .912))], "gloss", closed=True, caps=True)), 40))
    for a, b_ in ((.8445, .895),): fine.add(outward(tube([np.array(lay(1.03, .012)[i]) * (1 - t) + np.array(lay(1.03, .012)[j]) * t for i, j, t in ((0, 0, 0), (8, 8, 0), (7, 7, .0), (6, 6, 0))], .0035, "clear", 5)))
    # crest on the bonnet
    p = np.array(deck(2.424, 0)); n = unit(np.array([[.44, .90, 0]]))[0]; u_ = np.array([-.90, .44, 0]); r_ = np.array([0, 0, 1.]); shield = [(-.50, .30), (-.25, .46), (0, .52), (.25, .46), (.50, .30), (.46, .02), (.34, -.25), (.17, -.45), (0, -.55), (-.17, -.45), (-.34, -.25), (-.46, .02), (-.50, .30)]
    def crest(poly, slot, h, k=1.): P = np.array(poly) * k; c = P[:-1].mean(0); at_ = lambda q: p + .064 * q[0] * r_ + .074 * q[1] * u_ + h * n; one.add(facing(grid([[at_(q) for q in P], [at_(c)] * len(P)], slot), p + 3 * n))
    crest(shield, "gold", .0045); crest(shield, "ink", .0078, .86); crest([(-.24, -.10), (-.16, .12), (.04, .26), (.18, .22), (.12, .08), (.24, -.02), (.10, -.10), (.08, -.30), (-.06, -.24), (-.10, -.12), (-.24, -.10)], "gold", .0110)
    # wipers
    for arm, blade_ in ((((1.665, -.30), (1.60, -.08), (1.53, .06)), ((1.600, -.18), (1.525, .06), (1.40, .32))), (((1.668, .02), (1.62, .24), (1.545, .36)), ((1.615, .14), (1.555, .36), (1.40, .56)))):
        on = lambda pts, h: [np.array([x, top(x, abs(z)) + h, z]) for x, z in pts]; one.add(tube(on(arm, .013), .0075, "ink", 6)); one.add(tube(on(path(*blade_, n=3), .007), .0055, "ink", 6))
    i, d = cabin(top); m.add(i); one.add(d); m.P[:, 2] = np.maximum(m.P[:, 2], 0); return m, fine, one

def cabin(top):
    m = Mesh()
    for q in LINING: m.add(q)
    base = lambda x: float(np.interp(x, [-.32, -.13, .06, .26, .49, .815, 1.17, 1.4, 1.7], [.835, .800, .772, .742, .722, .694, .745, .730, .680]))
    rim = path((1.64, 0), (1.60, .30), (1.46, .56), (1.30, .70), (1.12, .755), (.80, .765), (.40, .735), (.0, .690), (-.30, .640), (-.36, .60), (-.40, .40), (-.40, 0), n=3)
    m.add(tub(rim, base, .165)); m.add(facing(grid([[(x, .165, z) for x in (1.5, .5, -.45)] for z in (0, .3, .70)], "dark"), (0, 2, 0)))
    m.add(facing(grid([[(x, y, z) for x, y in ((-.24, .165), (-.34, .60), (-.375, .86), (-.40, 1.00))] for z in (0, .25, .45, .60)], "trim"), (2, .6, .2)))
    m.add(dash(line([(0, 1.64), (.30, 1.60), (.56, 1.47), (.70, 1.32)]), (0, .15, .30, .45, .60, .70), .62, .742)); m.add(box((-.30, .165, 0), (.62, .37, .095), "trim")); m.add(flat(outward(grid([[(.70, .70, z), (.40, .40, z), (.40, .34, z), (.72, .34, z)] for z in (0, .095)], "dash", closed=True, caps=True)), 30))
    q = seat(DX, DY, SEAT, False); q.S[q.S == "seat"] = "hide"; m.add(q); d = driver(DX, DY, -SEAT, "red")
    return m, d

def wheel(R, w, hi):                                               # about the hub, outer face towards +z: five big openings, each with a bright line round it
    rear = w > .30; n, lip, z = 72 if hi else 28, .2785 if rear else .2655, w / 2; zr = z - .010; hub = zr - (.050 if rear else .022); m = Mesh()
    m.add(lathe([(lip - .006, zr - .010), (lip + .004, zr + .004), (lip + .014, z), (R - .022, z + .001), (R - .010, z - .008), (R - .003, z - .024), (R, z - .045), (R, -z + .04), (R - .01, -z + .012), (lip, -z)] if hi else [(lip, zr), (R - .02, z), (R, z - .03), (R, -z + .02), (lip, -z)], "tyre", n))
    m.add(lathe([(lip + .002, zr - .004), (lip - .001, zr + .002), (lip - .007, zr + .002), (lip - .010, zr - .004), (lip - .013, zr - .040)] if hi else [(lip + .002, zr), (lip - .010, zr), (lip - .016, zr - .05), (lip - .030, -z + .06)], "rim", n)); m.add(lathe([(lip - .03, -z + .05), (.02, -z + .05)], "dark", n // 2))
    if hi: m.add(lathe([(lip - .013, zr - .040), (lip - .022, zr - .10), (lip - .032, zr - .12), (lip - .036, -z + .05)], "barrel", n))
    s_ = lip / .265; O = [(.0135, .046), (.028, .062), (.062, .108), (.088, .142), (.103, .158), (.104, .172), (.092, .206), (.081, .233), (.068, .243), (.035, .2495), (0, .2515)]; H = [(.004, .098), (.024, .103), (.048, .118), (.063, .136), (.070, .152), (.0715, .166), (.068, .186), (.060, .205), (.046, .220), (.026, .230), (0, .233)]
    O, H = (O, H) if hi else (O[::2], H[::2]); face_ = lambda r: hub + (zr - .006 - hub) * (np.clip((r - .05) / .20, 0, 1)) ** 1.5
    loop = lambda Q: [(a, b) for a, b in Q] + [(-a, b) for a, b in Q[-2::-1]]; lo_, lh = np.array(loop(O)) * s_, np.array(loop(H)) * s_; k_ = len(O) - 1
    for k in range(5):
        t = k * 2 * np.pi / 5; c, s = np.cos(t), np.sin(t); at = lambda q, d: (q[0] * c - q[1] * s, q[0] * s + q[1] * c, face_(np.hypot(*q)) + d); t2 = (k + 1) * 2 * np.pi / 5; c2, s2 = np.cos(t2), np.sin(t2); at2 = lambda q, d: (q[0] * c2 - q[1] * s2, q[0] * s2 + q[1] * c2, face_(np.hypot(*q)) + d)
        mix = lambda f: lo_ + (lh - lo_) * f; rows = [[at(q, d) for q in mix(f)] for f, d in (((0, .0005), (.10, -.004), (.55, -.014), (.92, -.022), (1, -.030), (1.03, -.060)) if hi else ((0, 0), (1, -.022), (1.02, -.05)))]; g = facing(grid(rows, "rim"), (0, 0, 9)); m.add(flat(g, 50))
        rt, lt = [q for q in lo_[:k_ + 1]], [q for q in lo_[k_:][::-1]]      # between this opening and the next: a broad double spoke with a groove
        a_, b_ = [np.array(at(q, .0005)) for q in lt], [np.array(at2(q, .0005)) for q in rt]; mid = lambda i, f, d: tuple(a_[i] * (1 - f) + b_[i] * f + (0, 0, d))
        m.add(flat(facing(grid([[mid(i, f, d * min(1, i / 2) * (1 if i < k_ - 2 * (1 if hi else .5) else .4)) for f, d in (((0, 0), (.22, .001), (.36, -.001), (.42, -.010), (.58, -.010), (.64, -.001), (.78, .001), (1, 0)) if hi else ((0, 0), (.5, -.004), (1, 0)))] for i in range(k_ + 1)], "rim"), (0, 0, 9)), 50))
        if hi: m.add(tube([at(q, .0012) for q in smooth_loop([tuple(v) for v in lo_], 2, closed=False)], .0023, "line", 5))
        else: m.add(facing(grid([[at(q, .001) for q in lo_], [at(q, .001) for q in lo_ + (lh - lo_) * .10]], "line"), (0, 0, 9)))
    m.add(lathe([(.056, hub - .030), (.055, hub - .002), (.052, hub + .004), (.049, hub + .004), (.046, hub + .001), (.036, hub + .002), (.034, hub + .008), (.0005, hub + .010)] if hi else [(.055, hub - .02), (.050, hub + .004), (.0005, hub + .008)], "nut", 40 if hi else 12)); m.add(lathe([(.0215, hub + .0100), (.0005, hub + .0112)], "gold", 20 if hi else 8))
    if hi:
        m.add(lathe([(.0165, hub + .0122), (.0005, hub + .0130)], "ink", 16))
        zb = hub - .012; Rb = .198 if not rear else .190; m.add(brake(zb - .030, R=Rb, r=.118, grooves=0)); t0 = np.pi * (not rear)
        m.add(flat(outward(grid([[(q * np.cos(t0 + t), q * np.sin(t0 + t), zb - d) for q, d in ((.104 + g, .150), (.104 + g, .040 + g), (.134, .028 + g), (.190, .028 + g), (.212 - g, .040 + g), (.212 - g, .150))] for t, g in zip((-.52, -.50, -.45, -.25, 0, .25, .45, .50, .52), (.012, .004, 0, 0, 0, 0, 0, .004, .012))], "caliper", closed=True, caps=True))))
    return m

MATS = {**PC_MATS, "paint": dict(c="#e9e9e7", r=.22, m=.0, paint=1), "gloss": dict(c="#08090b", r=.16, m=.0), "carbon": dict(c="#1a1b1e", r=.34, m=.05), "disc": dict(c="#54575c", r=.4, m=.4), "diff": dict(c="#0f1012", r=.42, m=.05), "black": dict(c="#0e0f11", r=.5, m=.05), "seam": dict(c="#000000", r=.95, m=0), "ink": dict(c="#0c0d0f", r=.4, m=0), "rim": dict(c="#0d0e10", r=.22, m=.15), "line": dict(c="#d9dbde", r=.25, m=.5), "barrel": dict(c="#1b1c1f", r=.42, m=.3), "nut": dict(c="#15161a", r=.35, m=.2), "steel2": dict(c="#8d9095", r=.3, m=.6), "hide": dict(c="#1b1c1f", r=.6, m=0), "exh": dict(c="#4b4c50", r=.3, m=.6), "caliper": dict(c="#c81414", r=.35, m=.05), "mirror": dict(c="#aab2ba", r=.05, m=.9), "plate": dict(c="#8f9296", r=.4, m=.4), "script": dict(c="#c9ccd0", r=.25, m=.6), "amber": dict(c="#d98a4a", r=.2, m=0), "bar": dict(c="#9aa0a6", r=.25, m=.3), "clear": dict(c="#c3c8ce", r=.12, m=.35), "tail3": dict(c="#8a1015", r=.2, m=.05), "red2": dict(c="#3a0a0d", r=.25, m=.05), "red": dict(c="#c8202a", r=.4, m=0), "green": dict(c="#1f8a45", r=.4, m=0), "gold": dict(c="#c9a03c", r=.3, m=.6)}

if __name__ == "__main__":
    glow = [[x + MOVE, y, s * z, .06, .03] for x, y, z in ((-2.20, .752, .44), (-2.10, .756, .756)) for s in (1, -1)]
    build("pc/lpi", "Lamborghini Countach LPI 800-4, for a detailed view", dict(L=L, W=W, foot=.72, wsX=1.70 + MOVE, glow=glow, mats=MATS), bodywork, canopy, extras, wheel,
        front=FRONT, rear=REAR, hi=(20000, 3400), lo=(5400, 800, 2400), crease=1.7, move=MOVE, clear=True, far=lambda: FAR)
