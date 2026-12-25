"""Enzo Ferrari, for a detailed view: written to js/models/pc/enzo.js.

Nine photos of the road car were lined up with each other (wheels, lamp corners, shut lines, exhausts), which gives the position of each point
in metres, to a centimetre or two. The curves below go through those points.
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

L, W, MOVE = 4.70, 2.035, -.180                                    # MOVE puts the middle of the car at x = 0
FX, RX, FR, RR = 1.325, -1.325, .333, .362                        # axles and tyre radii
FRONT, REAR = (FX, FR, .822, .245), (RX, RR, .812, .335)          # hub x, y, z and tyre width
def line(pts): P = np.array(sorted(pts), float); return lambda q: np.interp(q, P[:, 0], P[:, 1])

# ── lower body: a raised nose between two low corners, high front wings, waisted doors, wide haunches ──
XS = [2.500, 2.44, 2.36, 2.26, 2.14, 2.00, 1.85, 1.68, 1.50, 1.33, 1.15, .97, .78, .55, .30, .05, -.20, -.45, -.70, -.95, -1.15, -1.35, -1.55, -1.72, -1.86, -1.955, -2.005]
A = [0, .15, .28, .42, .56, .69, .80, .89, .955, 1]
NOSE = curve([(0, 0), (.15, .012), (.28, .066), (.42, .125), (.56, .152), (.69, .178), (.80, .205), (.89, .235), (.955, .278), (1, .355)])
FWD = curve([(0, 0), (.15, .002), (.28, .034), (.42, .050), (.56, .022), (.69, .002), (.80, -.012), (.89, -.026), (.955, -.040), (1, -.032)])      # how much further forward the lower edge is
FOOT0 = curve([(0, .150), (.31, .150), (.56, .164), (.8, .174), (1, .176)])
NW = [1, 1.0, .93, .80, .62, .42, .24, .11, 0]
TAIL = curve([(0, 0), (.4, .012), (.62, .040), (.74, .075), (.85, .110), (.93, .150), (1, .215)]); TW = {26: 1, 25: .85, 24: .55, 23: .25}
HALF = curve([(2.5, .845), (2.10, .848), (2.0, .878), (1.85, .915), (1.67, .938), (1.33, .945), (1.0, .935), (.78, .905), (.5, .872), (.1, .858), (-.25, .885), (-.5, .930), (-.95, .972), (-1.33, .985), (-1.6, .972), (-1.8, .930), (-2.0, .895)])
LOWZ = curve([(2.5, .845), (2.10, .858), (1.85, .925), (1.67, .955), (1.33, .960), (.9, .955), (.5, .952), (0, .952), (-.5, .982), (-.95, 1.002), (-1.4, 1.008), (-1.75, .975), (-2.0, .915)])
LINES = [curve(p) for p in (
    [(2.505, .338), (2.47, .392), (2.40, .452), (2.26, .500), (2.0, .580), (1.8, .650), (1.5, .738), (1.35, .775), (1.0, .80), (-1.2, .790), (-1.35, .795), (-1.65, .800), (-1.9, .815), (-2.03, .828)],
    [(2.49, .338), (2.46, .385), (2.40, .438), (2.26, .490), (2.0, .572), (1.8, .642), (1.5, .732), (1.35, .768), (1.0, .79), (-1.2, .790), (-1.35, .793), (-1.65, .799), (-1.9, .815), (-2.03, .828)],
    [(2.435, .344), (2.40, .384), (2.34, .412), (2.2, .462), (2.0, .545), (1.8, .614), (1.5, .712), (1.35, .750), (1.0, .77), (-1.2, .790), (-1.35, .789), (-1.65, .796), (-1.9, .815), (-2.02, .829)],
    [(2.375, .358), (2.345, .392), (2.28, .414), (2.17, .448), (2.0, .521), (1.8, .586), (1.5, .682), (1.3, .728), (1.0, .755), (-1.1, .790), (-1.35, .782), (-1.65, .790), (-1.9, .816), (-2.00, .830)],
    [(2.348, .360), (2.322, .394), (2.27, .411), (2.17, .444), (2.0, .508), (1.8, .578), (1.5, .665), (1.3, .700), (1.1, .715), (.8, .752), (-.9, .800), (-1.2, .782), (-1.45, .768), (-1.7, .792), (-1.9, .820), (-1.98, .832)],
    [(2.322, .362), (2.298, .396), (2.25, .413), (2.17, .443), (2.0, .518), (1.8, .612), (1.5, .688), (1.3, .713), (1.1, .710), (.9, .728), (.7, .755), (.3, .775), (-.2, .79), (-.6, .815), (-1.0, .812), (-1.3, .795), (-1.55, .797), (-1.75, .808), (-1.95, .815)],
    [(2.295, .364), (2.275, .398), (2.24, .414), (2.17, .441), (2.0, .535), (1.8, .637), (1.5, .725), (1.3, .757), (1.15, .762), (1.0, .752), (.85, .748), (.6, .757), (.3, .770), (-.1, .785), (-.4, .812), (-.8, .848), (-1.1, .855), (-1.4, .855), (-1.65, .848), (-1.78, .820), (-1.9, .760)],
    [(2.265, .366), (2.25, .399), (2.215, .416), (2.15, .443), (2.0, .518), (1.8, .636), (1.5, .733), (1.3, .772), (1.15, .776), (1.0, .764), (.85, .746), (.6, .742), (.3, .751), (-.1, .772), (-.4, .806), (-.7, .848), (-1.0, .872), (-1.3, .879), (-1.55, .872), (-1.70, .848), (-1.80, .800), (-1.87, .748)],
    [(2.222, .366), (2.208, .397), (2.17, .418), (2.08, .447), (1.95, .497), (1.8, .590), (1.5, .708), (1.3, .753), (1.15, .762), (1.0, .752), (.85, .732), (.6, .722), (.3, .729), (-.1, .753), (-.4, .790), (-.7, .832), (-1.0, .856), (-1.3, .864), (-1.55, .852), (-1.70, .820), (-1.80, .770), (-1.86, .730)],
    [(2.145, .360), (2.130, .386), (2.09, .404), (1.98, .436), (1.8, .520), (1.5, .660), (1.3, .713), (1.15, .725), (1.0, .720), (.85, .702), (.6, .690), (.3, .697), (-.1, .720), (-.4, .758), (-.7, .800), (-1.0, .824), (-1.3, .830), (-1.55, .812), (-1.70, .772), (-1.80, .720), (-1.86, .690)])]
DOWN = [0, .12, .36, .64, .86, 1]
LOW = curve([(2.5, .176), (2.15, .176), (1.7, .158), (.9, .152), (-.95, .188), (-1.7, .240), (-2.05, .262)])
def btop(i, j):
    a = A[j]; x = XS[i] - (NOSE(a) * NW[i] if i < 9 else 0) + (TAIL(a) * TW[i] if i in TW else 0); return x, float(LINES[j](x)), a * HALF(x)
def bskirt(i, j, k):
    x, y, z = btop(i, j); d = DOWN[k]; I, J = len(XS) - 1, len(A) - 1; q = float(np.clip((A[j] - .80) / .20, 0, 1)); zz = lambda: z + (float(LOWZ(x)) - z) * [0, .30, .72, .95, 1, 1][k] + [0, .004, .006, .006, .003, -.004][k]
    if i == I and j < J: s = 1 - .45 * q; return x - s * [0, .012, .055, .080, .068, .055][k], y + (.262 - y) * d, z + (zz() - z) * q
    if i == 0: return x + float(FWD(A[j])) * [0, .08, .42, .80, 1, 1][k] + q * [0, .004, .007, .006, .002, 0][k], y + (float(FOOT0(A[j])) - y) * d, z + (zz() - z) * q
    return x + ([0, .004, .010, .020, .032, .038][k] if i == 0 else [0, -.010, -.030, -.044, -.037, -.030][k] if i == I else 0), y + (LOW(x) - y) * d, zz()

# ── canopy: one bubble, windscreen wrapped far round, a rear window that lies between two buttresses ──
CX = [.62, .45, .22, 0, -.22, -.45, -.68, -.90, -1.12, -1.33]
CA = [0, .3, .6, .83, 1]
SWEEP = [-.13, -.07, 0, 0, 0, 0, 0, .02, .05, .09]                # rows bend: the top of the windscreen is an arc
CHALF = curve([(.62, .500), (.5, .518), (.3, .528), (0, .530), (-.17, .515), (-.45, .470), (-.8, .438), (-1.15, .418), (-1.33, .405)])
CY = curve([(.62, 1.112), (.45, 1.135), (.22, 1.148), (0, 1.150), (-.22, 1.132), (-.45, 1.085), (-.68, 1.022), (-.90, .950), (-1.12, .872), (-1.33, .800)])
EDGE = curve([(.62, .060), (.3, .080), (0, .080), (-.22, .072), (-.6, .055), (-1.0, .035), (-1.33, .0)])                # how far the roof falls towards its edge
ROUND = curve([(0, 0), (.3, .06), (.6, .26), (.83, .58), (1, 1)])
BASE = [curve([(0, 1.375), (.3, 1.325), (.6, 1.17), (.83, .985), (1, .80)]), curve([(0, .757), (.6, .738), (1, .755)]), curve([(0, 0), (.3, .22), (.6, .45), (.83, .615), (1, .715)])]
FOOT = [.80, .55, .28, .02, -.24, -.50, -.74, -.96, -1.15, -1.33]
SIDEB = curve([(.80, .715), (.55, .755), (.2, .775), (-.2, .765), (-.5, .715), (-.74, .640), (-.96, .555), (-1.15, .480), (-1.33, .420)])
SIDEY = curve([(.80, .738), (.55, .746), (.2, .758), (-.2, .772), (-.5, .796), (-.74, .806), (-.96, .800), (-1.15, .785), (-1.33, .776)])
def ctop(i, j): a = CA[j]; x = CX[i] + a * a * SWEEP[i]; return x, CY(x if i < 7 else CX[i]) - ROUND(a) * EDGE(CX[i]), a * CHALF(x)
def cskirt(i, j, k):
    x, y, z = ctop(i, j); t = [0, .1, .4, .7, 1][k]; a = CA[j]; I = len(CX) - 1
    if i == I: return x - .012 * t, y - .05 * t, z * (1 + .02 * t)
    if i == 0 and j < len(CA) - 1: bx, by, bz = (f(a) for f in BASE); b = .030
    else: bx = FOOT[i]; by, bz = SIDEY(bx), SIDEB(bx); b = curve([(.80, .030), (.4, .034), (-.2, .024), (-.6, .004), (-.9, -.004), (-1.33, 0)])(bx)
    s = np.sin(np.pi * t); n = np.array([(bx - x) * (i == 0), bz - z]); n = n / max(np.hypot(*n), 1e-6); return x + (bx - x) * t + n[0] * b * s * .5, y + (by - y) * t + b * s * .6, z + (bz - z) * t + n[1] * b * s

# ── outlines: side view (x, y), from above (x, z), from the front or back (z, y); a point given twice is a sharp corner ──
sharp = lambda *p: [q for q in p for _ in (0, 1)]
WELLF = smooth_loop([(.955, .0), (.955, .0), (.965, .20), (.985, .37), (1.045, .510), (1.14, .605), (1.24, .658), (1.345, .676), (1.45, .660), (1.55, .600), (1.625, .495), (1.660, .36), (1.672, .19), (1.674, .0), (1.674, .0)], 5)
WELLR = smooth_loop([(-1.722, .0), (-1.722, .0), (-1.722, .24), (-1.710, .41), (-1.658, .570), (-1.55, .688), (-1.40, .740), (-1.26, .725), (-1.11, .657), (-1.00, .540), (-.957, .385), (-.950, .20), (-.950, .0), (-.950, .0)], 5)
LAMP = smooth_loop([(1.785, .858), (1.785, .858), (1.812, .790), (1.822, .702), (1.822, .702), (2.00, .680), (2.178, .660), (2.178, .660), (2.180, .70), (2.160, .738), (2.160, .738), (1.98, .800)], 4)      # from above
HOODZ = line([(2.348, .224), (2.035, .345), (1.60, .487), (1.20, .628), (1.08, .660)])                # the shut line at the side of the bonnet, over x
CHANNEL = smooth_loop([(2.030, .348), (2.030, .348), (1.60, .489), (1.20, .628), (1.20, .628), (1.17, .70), (1.17, .70), (1.45, .675), (1.75, .635), (1.92, .605), (1.966, .578), (1.966, .578), (2.004, .46)], 5)
GRILLE = smooth_loop([(.250, .318), (.250, .318), (.66, .326), (.705, .312), (.722, .26), (.728, .196), (.728, .196), (.58, .190), (.445, .186), (.375, .192), (.325, .216)], 5)
CENTRE = smooth_loop([(0, .280), (.118, .280), (.150, .272), (.178, .235), (.266, .10), (.266, .10), (-.266, .10), (-.266, .10), (-.178, .235), (-.150, .272), (-.118, .280)], 4)
SIDEBAY = smooth_loop([(-.512, .797), (-.512, .797), (-.470, .715), (-.412, .628), (-.345, .525), (-.278, .455), (-.19, .412), (-.05, .382), (.10, .362), (.42, .318), (.76, .292), (.95, .270), (.95, .270), (.95, .50), (.90, .70), (.50, .735), (.10, .765), (-.17, .806), (-.17, .806), (-.34, .815)], 5)
VENT = smooth_loop(sharp((.600, .700), (.878, .706), (.806, .292), (.660, .300)), 5)
SILL = smooth_loop([(-.72, .10), (-.72, .10), (-.700, .188), (-.700, .188), (-.60, .238), (-.47, .260), (-.32, .264), (-.255, .240), (-.175, .165), (-.150, .10), (-.150, .10)], 5)
DOORR = smooth_loop([(-.250, .815), (-.195, .76), (-.150, .62), (-.128, .47), (-.116, .32), (-.108, .165)], 5, False)
DOORF = [(.768, .292), (.768, .150)]
CLAM = smooth_loop([(-1.557, .684), (-1.615, .752), (-1.665, .815), (-1.70, .875)], 5, False)
TAILG = smooth_loop([(0, .800), (.4, .802), (.60, .806), (.632, .800), (.640, .775), (.625, .740), (.590, .720), (.52, .710), (.25, .692), (0, .688), (-.25, .692), (-.52, .71), (-.59, .72), (-.625, .74), (-.64, .775), (-.632, .80), (-.60, .806), (-.4, .802)], 4)
DIFF = smooth_loop([(0, .455), (.30, .458), (.52, .455), (.600, .440), (.650, .395), (.700, .310), (.745, .262), (.80, .245), (.95, .238), (1.10, .236), (1.10, .236), (1.10, .10), (1.10, .10), (-.2, .10), (-.2, .10), (-.2, .455)], 5)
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
def bodywork():
    b = shell(*cage(len(XS) - 1, len(A) - 1, 5, btop, bskirt), 2, "paint"); clean = Mesh(b.P, b.N, b.T, b.S, b.U)
    wells(b); up = lambda P: P[:, 1] > .36; flank = lambda P: P[:, 2] > .6; crest = [(1.17, .70), (1.45, .675), (1.75, .635), (1.92, .605), (1.966, .578)]
    # bonnet: the air leaves through a channel on each side: a wall in front, a floor that rises towards the windscreen
    h = b.cut(lambda P: np.maximum(sdf(CHANNEL, P[:, 0], P[:, 2]), .45 - P[:, 1]), "x", size=.018); [b.cut(lambda P, x=x: np.maximum.reduce([sdf(CHANNEL, P[:, 0], P[:, 2]), .45 - P[:, 1], x - P[:, 0]]), "x", ["x"], size=.014) for x in (1.93, 1.86, 1.78, 1.70)]; h = b.S == "x"
    def sink(P, N): d = dist(crest, P, TOPX); return np.c_[0 * P[:, 0], -.115 * step((P[:, 0] - 1.17) / .80) ** .8 * step(d / (.070 + .13 * np.clip((1.95 - P[:, 0]) / .6, 0, 1))), 0 * P[:, 0]]
    dent(b, h, sink, "wall", "paint"); w = b.S == "wall"; m = b.mid()[w]; front = lambda q: 2.030 - (q[:, 2] - .348) * .278; b.S[w] = np.where((m[:, 0] > front(m) - .025) & (m[:, 2] > .357), "dark", "paint")
    b.cut(lambda P: np.maximum.reduce([front(P) - .070 - P[:, 0], P[:, 0] - front(P) + .0005, .348 - P[:, 2], P[:, 2] - .52, P[:, 1] - .50]), "dark", ["paint"], .014)
    seam(b, [(x, float(HOODZ(x)) - .004) for x in np.linspace(2.348, 1.08, 14)], TOPX, .0022, "seam", up, .016, ["paint"])
    seam(b, smooth_loop([(2.412, -.05), (2.410, .06), (2.392, .150), (2.348, .224), (2.348, .224), (2.318, .40), (2.280, .60), (2.240, .75), (2.212, .82), (2.18, .90)], 5, False), TOPX, .0022, "seam", lambda P: P[:, 1] > .372, .016, ["paint"]); seam(b, [(2.225, .42), (2.205, .385), (2.186, .33), (2.170, .25), (2.162, .10)], SIDEV, .0022, "seam", lambda P: P[:, 2] > .76, .016, ["paint"])
    seam(b, [(1.08, .660), (1.055, .64), (1.075, .58)], TOPX, .0022, "seam", up, .016, ["paint"])
    h = b.cut(lambda P: np.where((P[:, 0] > 1.6) & (P[:, 1] > .36), sdf(LAMP, P[:, 0], P[:, 2]) - .005, 9.), "gloss", size=.014); h = b.cut(lambda P: np.where((P[:, 0] > 1.6) & (P[:, 1] > .36), sdf(LAMP, P[:, 0], P[:, 2]), 9.), "lampbox", size=.014); cover = b.take(h); cover.S[:] = "cover"; b.pocket(h, move(-.045, -.060, 0), "black", "housing")
    # nose: two wide grilles beside the raised centre, which is open below
    nose = lambda poly, r=0.: lambda P: np.maximum.reduce([sdf(poly, P[:, 2], P[:, 1]) - r, 2.02 - P[:, 0]])
    h = b.cut(nose(GRILLE), "x", size=.015); b.pocket(h, lambda P, N: np.c_[(2.10 - .12 * P[:, 2] - P[:, 0]) * np.maximum(step((P[:, 2] - .23) / .24), .10), 0 * P[:, 0], -.03 * np.clip((P[:, 2] - .4) / .3, 0, 1)], "well", "mesh", soft=True); w = b.S == "well"; b.S[w] = np.where(b.mid()[w][:, 2] < .280, "paint", "black")
    h = b.cut(nose(CENTRE), "x", size=.015); b.pocket(h, move(-.30, .02, 0), "black", "dark", soft=True)
    # doors: hollowed out more and more towards the big intake in front of the rear wheel
    edge_ = [(-.512, .797), (-.412, .628), (-.278, .455), (-.05, .382), (.42, .318), (.95, .270)]; ztop = curve([(-.5, .80), (0, .772), (.5, .735), (.9, .70)])
    def hollow(P, N):
        go = step((.93 - P[:, 0]) / 1.9) ** .72 * 1.25; rim = step((ztop(P[:, 0]) - P[:, 1]) / .20); rear_ = np.clip((-.15 - P[:, 0]) / .2, 0, 1); return np.c_[0 * P[:, 0], 0 * P[:, 0], -.150 * go * np.maximum(rim, rear_)]
    h = b.cut(lambda P: np.maximum(sdf(SIDEBAY, P[:, 0], P[:, 1]), .6 - P[:, 2]), "x", size=.018); dent(b, h, hollow, "wall", "door"); mouth = lambda P: P[:, 0] + .300 - .06 * (P[:, 1] - .82); w = b.S == "wall"; b.S[w] = np.where(mouth(b.mid()[w]) < 0, "mesh", "paint")
    h = b.cut(lambda P: np.maximum(mouth(P), .5 - P[:, 2]), "mesh", ["door"], .016); b.S[b.S == "door"] = "paint"
    h = b.cut(lambda P: np.maximum(sdf(VENT, P[:, 0], P[:, 1]), .6 - P[:, 2]), "x", ["paint"], .016) & (b.S == "x"); dent(b, h, lambda P, N: np.c_[0 * P[:, 0], 0 * P[:, 0], -.10 * step((P[:, 0] - .60) / .40)], "wall", "paint"); w = b.S == "wall"; b.S[w] = np.where(b.mid()[w][:, 0] > .80, "mesh", "paint")
    h = b.cut(lambda P: np.maximum(sdf(SILL, P[:, 0], P[:, 1]), .6 - P[:, 2]), "x", size=.016) & (b.S == "x"); b.pocket(h, lambda P, N: np.c_[0 * P[:, 0], 0 * P[:, 0], -.10 * np.clip((P[:, 0] + .72) / .45, .02, 1)], "black", "black", soft=False)
    seam(b, DOORR, SIDEV, .0022, "seam", flank, .016, ["paint"]); seam(b, DOORF, SIDEV, .0022, "seam", flank, .016, ["paint"]); seam(b, [(-1.053, .640), (-.70, .626), (-.402, .616)], SIDEV, .0022, "seam", lambda P: P[:, 2] > .9, .016, ["paint"])
    seam(b, CLAM, SIDEV, .0024, "seam", lambda P: flank(P) & (P[:, 1] < .80), .016, ["paint"]); seam(b, [(-1.640, 1.02), (-1.655, .94), (-1.690, .82), (-1.715, .68), (-1.735, .63), (-1.83, .62), (-1.862, .50), (-1.885, .25), (-1.89, -.05)], TOPX, .0024, "seam", lambda P: (P[:, 1] > .795) | ((P[:, 2] < .75) & (P[:, 1] > .74)), .016, ["paint"])
    h = b.cut(above(smooth_loop([(-1.20, .628), (-1.20, .628), (-1.36, .583), (-1.49, .555), (-1.49, .555), (-1.485, .608), (-1.485, .608), (-1.35, .628)], 4), .6), "x", size=.014); b.pocket(h, lambda P, N: np.c_[0 * P[:, 0], -.045 * np.clip((-1.18 - P[:, 0]) / .30, .01, 1), 0 * P[:, 0]], "dark", "mesh", soft=False)      # outlets beside the engine cover
    # tail: long mesh opening, black diffuser below
    rear = lambda poly, x=-1.78, r=0.: lambda P: np.maximum(sdf(poly, P[:, 2], P[:, 1]) - r, P[:, 0] - x)
    h = b.cut(rear(TAILG, -1.932), "x", size=.016); b.pocket(h, move(.050, 0, 0), "dark", "mesh")
    h = b.cut(rear(DIFF, -1.722, .012), "black", ["paint"], .016); h = b.cut(rear(DIFF, -1.722), "gone", size=.016); keep = b.take(h); b.drop(h)
    h = b.cut(lambda P: np.maximum(P[:, 0] + 1.70 - .9 * np.maximum(P[:, 2] - .60, 0), 9 * (P[:, 1] > 9)), "gone2", ["gone2"]) if 0 else None
    c = b.mid(); h = b.cut(lambda P: np.maximum.reduce([-1.30 + .10 * (P[:, 2] / .4) ** 2 - P[:, 0], P[:, 0] - SCREEN(P[:, 2]) + .008, P[:, 2] - SIDEB(P[:, 0]) + .020, .5 - P[:, 1]]), "gone", size=.03); b.drop(h)      # open under the glass
    return b.clean(), cover, clean

SCREEN = curve([(0, 1.375), (.22, 1.325), (.45, 1.17), (.615, .985), (.715, .80)])                    # foot of the windscreen
PILLAR = line([(1.060, .500), (1.02, .545), (.90, .635), (.782, .690), (.74, .705)])
GLASS = smooth_loop([(-.215, 0), (-.212, .22), (-.200, .40), (-.192, .468), (-.192, .468), (-.55, .432), (-.95, .402), (-1.225, .386), (-1.225, .386), (-1.285, .28), (-1.312, .14), (-1.318, 0), (-1.312, -.14), (-1.225, -.386), (-.192, -.468), (-.21, -.2)], 4)
SIDEW = smooth_loop([(.800, .768), (.800, .768), (.660, .915), (.535, 1.020), (.440, 1.066), (.440, 1.066), (.12, 1.078), (-.132, 1.066), (-.132, 1.066), (-.122, .985), (-.075, .895), (.01, .840), (.14, .815), (.46, .799), (.65, .785)], 5)
LINING = []; DY, SEAT = -.020, .36
def canopy():
    c = shell(*cage(len(CX) - 1, len(CA) - 1, 4, ctop, cskirt), 2, "paint"); smooth = Mesh(c.P, c.N, c.T, c.S, c.U)
    top_ = lambda P: .615 - .52 * P[:, 2] ** 2 - P[:, 0]; head = lambda P: np.maximum.reduce([top_(P), P[:, 2] - PILLAR(P[:, 1])]); c.cut(head, "gloss", size=.025); c.cut(lambda P: np.maximum.reduce([head(P) + .016, P[:, 0] - SCREEN(P[:, 2]) + .022]), "window", size=.03)
    sw = lambda P: np.maximum(sdf(SIDEW, P[:, 0], P[:, 1]), .40 - P[:, 2]); c.cut(sw, "gloss", ["paint"], .022); post = lambda P: abs(P[:, 0] - .415 + .30 * (P[:, 1] - .93)) - .013
    c.cut(lambda P: np.maximum.reduce([sw(P) + .013, -post(P)]), "window", ["gloss"], .012)
    gl = lambda P: np.where((P[:, 1] > .775) & (P[:, 0] < -.15), sdf(GLASS, P[:, 0], P[:, 2]), 9.); c.cut(gl, "gloss", size=.022); c.cut(lambda P: gl(P) + .014, "window", size=.022); c.cut(lambda P: np.maximum.reduce([gl(P) + .012, CHALF(P[:, 0]) - .085 - .02 * np.clip((-.3 - P[:, 0]) / .8, 0, 1) - P[:, 2], P[:, 0] + .33]), "gloss", ["window"], .02); c.cut(lambda P: np.maximum.reduce([gl(P) + .016, CHALF(P[:, 0]) - .070 - .02 * np.clip((-.3 - P[:, 0]) / .8, 0, 1) - P[:, 2], P[:, 0] + .36]), "mesh", ["gloss"], .02)
    seam(c, [(-.195, .9), (-.195, .50), (-.21, .3), (-.215, -.05)], TOPX, .0022, "seam", lambda P: P[:, 1] > 1.04, .018, ["paint"]); seam(c, [(-.17, 1.085), (-.20, 1.00), (-.235, .90), (-.262, .800), (-.27, .77)], SIDEV, .0022, "seam", lambda P: P[:, 2] > .45, .018, ["paint"])
    seam(c, [(.60, .150), (-.21, .150)], TOPX, .0020, "seam", lambda P: P[:, 1] > 1.05, .018, ["paint"])
    t = np.linspace(0, 2 * np.pi, 33)[:-1]; edge(c, np.c_[-.458 + .068 * np.cos(t), .922 + .070 * np.sin(t)], SIDEV, .0014, "seam", lambda P: P[:, 2] > .45, .014, ["paint"])      # fuel flap
    back = c.take((c.S == "paint") & (c.mid()[:, 0] < -.24) & (c.mid()[:, 0] > -1.28) & (c.mid()[:, 1] > .82)); LINING[:] = [lining(c, lambda p: (p[:, 0] > -.24) & (p[:, 1] > .785)), simplify(Mesh(back.P - .010 * back.N, -back.N, back.T[:, ::-1], "dark"), 700, .05, 1.2, .3)]
    return c.clean(), smooth

def cabin(top):
    m = Mesh()
    for q in LINING: m.add(q)
    rim = path((1.33, 0), (1.27, .22), (1.12, .45), (.95, .61), (.78, .690), (.55, .725), (.2, .745), (-.1, .735), (-.30, .70), n=4)
    m.add(tub(rim, lambda x: float(SIDEY(min(x, .8))) - .025)); m.add(facing(grid([[(x, float(SIDEY(x)) + dy, float(SIDEB(x)) - dz) for dy, dz in ((-.05, .085), (.004 if x > -.3 else -.030, .034), (.018 if x > -.3 else -.022, .016))] for x in (.78, .66, .55, .35, .15, -.05, -.25, -.45, -.65, -.85, -1.05, -1.20)], "trim"), (.4, 2, 0)))
    m.add(facing(grid([[(1.33, .16, z), (.5, .16, z), (-.40, .16, z)] for z in (0, .3, .70)], "dark"), (.4, 2, 0))); m.add(facing(grid([[(-.26 - .05 * t, .16 + (min(1.03, top(-.31, z) - .035) - .16) * t, z) for t in (0, .5, .66)] for z in (0, .15, .3, .45, .62)], "trim"), (.6, .6, 0)))
    m.add(dash(SCREEN, (0, .15, .3, .42, .54, .62), .73, .710)); m.add(box((-.15, .16, 0), (.74, .37, .10), "dash")); m.add(tube([(.30, .36, .0), (.31, .43, .0)], .007, "steel", 6))
    q = seat(0, DY, SEAT, "black"); q.S[q.S == "seat"] = "hide"; m.add(q)
    # the engine under its window: red covers on a pale block, dark bay
    m.add(facing(grid([[(x, .55, z) for x in (-.34, -.8, -1.30)] for z in (0, .2, .44)], "dark"), (-1, 3, 0))); m.add(facing(grid([[(-.325, y, z) for y in (.50, .80, min(1.04, top(-.33, z) - .03))] for z in (0, .2, .42)], "dark"), (-3, 1, 0)))
    wall = path((-.33, .56), (-.70, .52), (-1.0, .45), (-1.19, .37), (-1.27, .22), (-1.295, 0), n=4); m.add(facing(grid([[(x, y, z) for y in (.50, .64, .775)] for x, z in wall], "dark"), (-.8, .7, 0)))
    m.add(outward(prism([(-.50, .0), (-1.08, .0), (-1.08, .10), (-1.02, .125), (-.55, .165), (-.50, .13)], lambda u, v, w: (u, .60 + v, .075 + w), "red", .13)))
    for k in range(7): m.add(box((-1.02 + .070 * k, .725 + .0055 * k, .085), (-.995 + .070 * k, .7345 + .006 * k, .195), "red"))
    m.add(box((-1.08, .58, 0), (-.50, .70, .060), "plenum")); m.add(tube(path((-.52, .70, .27), (-.8, .69, .30), (-1.10, .64, .28)), .028, "steel2", 10)); m.add(box((-1.20, .56, .02), (-1.12, .70, .20), "plenum"))
    return m, driver(0, DY, -SEAT, "red").add(wiper(top, path((1.330, -.10), (1.25, .10), (1.16, .28)), path((1.325, .0), (1.15, .20), (1.00, .40))))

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
horse = lambda k: (np.array([(-.40, .55), (.40, .55), (.44, .10), (.30, -.30), (0, -.58), (-.30, -.30), (-.44, .10)], float) * k, np.array([(0, 5, 6), (0, 4, 5), (0, 1, 4), (1, 3, 4), (1, 2, 3)]))
# a small horse on its hind legs, drawn as strokes
HORSE = [[(-.10, -.40), (-.16, -.24), (-.06, -.10), (-.02, .06), (.10, .20), (.16, .30)], [(.02, -.40), (.06, -.26), (-.02, -.12)], [(.10, .16), (.22, .10), (.20, .00)], [(.08, .10), (.20, -.02), (.14, -.10)], [(.16, .30), (.25, .25), (.27, .21)], [(-.06, -.08), (-.22, .02), (-.20, .20), (-.28, .28)], [(.06, .24), (-.02, .16), (-.06, .06)]]
def shield(m, hit, at, right, up, h, way):
    words(m, hit, horse(1.06), "ink", at, right, up, h, 1, way, lift=.0030, size=.03); words(m, hit, horse(1), "yellow", at, right, up, h, 1, way, lift=.0045, size=.03); r, u = unit(np.array([right], float))[0], unit(np.array([up], float))[0]
    for s in HORSE:
        for a, b in zip(s, s[1:]):
            a, b = np.array(a), np.array(b); d = (b - a) / np.hypot(*(b - a)); n = np.array([-d[1], d[0]]) * .040; q = np.array([a - n - d * .02, b - n + d * .02, b + n + d * .02, a + n - d * .02]); c = q.mean(0); words(m, hit, (q - c, np.array([(0, 1, 2), (0, 2, 3)])), "ink", np.array(at) + r * c[0] * h + u * c[1] * h, right, up, h, 1, way, lift=.0060, size=.05)

# ── parts bolted on ──
def extras(clean, roof):
    ray = finder(clean, roof, flipz(clean), flipz(roof)); body = finder(clean); top = lambda x, z: ray((x, 3, max(abs(z), .002)), (0, -1, 0))[1]; low = lambda x, z: body((x, 3, max(z, .002)), (0, -1, 0))[1]; m, fine, one = Mesh(), Mesh(), Mesh()
    hit = lambda o, d: ray(tuple(o), tuple(d)); sq = lambda w, h: (np.array([(-w, -h), (w, -h), (w, h), (-w, h)], float) / 2, np.array([(0, 1, 2), (0, 2, 3)])); out = lambda x, y: ray((x, y, 3), (0, 0, -1))[2]
    sec = lambda q, y: np.c_[q[:, 0], np.full(len(q), y), q[:, 1]]
    # black lip under each front corner, splitter across the middle, sills
    e = path((2.474, .262), (2.440, .355), (2.385, .473), (2.330, .583), (2.288, .676), (2.248, .752), (2.198, .812), (2.12, .852), (2.0, .888), (1.85, .930), (1.672, .952), n=3); ly = lambda x: float(np.interp(x, [1.67, 1.85, 2.15, 2.30, 2.40, 2.474], [.158, .166, .176, .172, .163, .152])); inner = np.array([(x - .09 * (1 - .8 * float(np.clip((z - .7) / .25, 0, 1))), z * .965) for x, z in e]); S = lambda q, d: np.c_[q[:, 0], [ly(x) + d * (1 - .5 * float(np.clip((x - 2.36) / .11, 0, 1))) for x in e[:, 0]], q[:, 1]]
    m.add(outward(grid(np.stack([S(inner, .004), S(e, .003), S(e + [.004, .003], -.004), S(e + [.004, .003], -.036), S(e, -.042), S(inner, -.042)], 1), "black", closed=True, caps=True)))
    m.add(outward(grid([[(x, y, z) for x, y in ((2.10, .150), (xf - .02, .158), (xf, .150), (xf - .01, .138), (2.10, .134))] for z, xf in ((0, 2.435), (.15, 2.425), (.262, 2.40))], "black", closed=True)))
    s = path((.958, .950), (.5, .950), (0, .950), (-.5, .978), (-.948, .998), n=3); m.add(outward(grid(np.stack([sec(s * [1, .93], .190), sec(s + [0, .003], .182), sec(s + [0, .004], .118), sec(s * [1, .93], .112)], 1), "black", closed=True, caps=True)))
    m.add(facing(grid([[(x, y, z) for x, y in ((q, .125), (.3, .118), (-1.60, .130), (-1.85, .215))] for z, q in ((0, 2.12), (.4, 2.12), (.7, 2.08), (.80, 1.70))], "dark"), (0, -9, 0)))
    # diffuser: a deep black tunnel with upright fins, a rolled edge
    prof = [(0, -2.045, .455), (.30, -2.040, .458), (.52, -2.015, .455), (.600, -2.000, .440), (.650, -1.990, .395), (.700, -1.975, .310), (.745, -1.955, .262), (.82, -1.915, .246), (.93, -1.835, .240), (.985, -1.722, .238)]
    P = np.array(prof); m.add(facing(grid([[(x + .004, y + .004, z), (x - .014, y - .006, z), (x - .008, y - .026, z), (x + .05, y - .030 * (y > .3) - .055 * (y <= .3), z)] for z, x, y in prof], "black"), (-9, -.3, 0)))
    m.add(facing(grid([[(x + .05, y - .030, z), (x + .22, min(y - .06, .36), z), (-1.60, .20, z), (-1.45, .14, z)] for z, x, y in prof[:6]], "dark"), (-3, -2, 0)))
    for z, yb in ((.115, .262), (.44, .262)): m.add(outward(prism([(-2.035, .440), (-2.062, .41), (-2.010, yb), (-1.70, .18), (-1.70, .30)], lambda u, v, w: (u, v, z + w), "black", .010)))
    m.add(outward(prism([(-1.99, .44), (-2.050, .425), (-2.000, .262), (-1.70, .185), (-1.70, .30)], lambda u, v, w: (u, v, w), "black", .115)))
    m.add(outward(grid([[(x, y, z) for x, y in ((-1.68, .180), (xr, .266), (xr - .008, .258), (xr, .250), (-1.68, .164))] for z, xr in ((0, -2.030), (.45, -2.020), (.66, -1.985), (.76, -1.945))], "dark", closed=True)))
    # lamps: a round lamp with a red hood that runs out into the wing
    for z, x, tx in ((.843, -1.905, -1.735), (.695, -1.940, -1.755)):
        y = .789; rows = []
        for u, r, dy in ((0, .0695, 0), (.12, .0715, .001), (.35, .066, .006), (.62, .050, .014), (.85, .028, .026), (1, .006, .038)): cx = x + (tx - x) * u; rows.append([(cx, y + dy + r * np.sin(t), z + .8 * (z - .77) * u * .2 + r * np.cos(t)) for t in np.linspace(0, 2 * np.pi, 28, endpoint=False)])
        fine.add(outward(grid(rows, "hood", closed=True, caps=True))); ring = lambda r, d: [(x - d, y + r * np.sin(t), z + r * np.cos(t)) for t in np.linspace(0, 2 * np.pi, 29)]
        fine.add(facing(grid([ring(.0695, .0005), ring(.064, .010), ring(.050, .016)], "tail2"), (-9, y, z))); fine.add(facing(grid([ring(.050, .016), ring(.047, .013), ring(.031, .015)], "tail"), (-9, y, z))); fine.add(facing(grid([ring(.031, .015), ring(.026, .021), ring(.001, .024)], "amber" if z > .8 else "lens"), (-9, y, z)))
    # twin exhausts in a dark slot, fog reflectors, plate, horse, script
    slot = [(z, y) for z, y in smooth_loop([(.735, .425), (.80, .438), (.90, .438), (.925, .41), (.922, .355), (.90, .332), (.80, .334), (.745, .345), (.728, .385)], 4)]; xs_ = lambda z, d=0.: float(np.interp(z, [.68, .78, .87, .94], [-2.022, -1.998, -1.960, -1.905])) + d
    c0 = np.mean(slot, 0); m.add(facing(grid([[(xs_(c0[0] + (z - c0[0]) * q, d), c0[1] + (y - c0[1]) * q, c0[0] + (z - c0[0]) * q) for z, y in slot + slot[:1]] for q, d in ((1.06, -.001), (1.0, -.008), (.95, .004), (.01, .006))], "black"), (-9, .39, 1.2)))
    for z in (.782, .868): t = np.linspace(0, 2 * np.pi, 25)[:-1]; m.add(outward(grid([[(xs_(z, d), .386 + r * .040 * np.sin(q), z + r * .043 * np.cos(q)) for q in t] for d, r in ((.02, .92), (-.016, .92), (-.019, .96), (-.016, 1), (.02, 1))], "exh", closed=True))); m.add(facing(grid([[(xs_(z, .002), .386 + r * np.sin(q), z + r * np.cos(q)) for r in (.001, .038)] for q in np.linspace(0, 2 * np.pi, 21)], "dark"), (-9, .39, z)))
    back_ = lambda y, z: body((-4, y, max(z, .002)), (1, 0, 0))[0]
    fine.add(outward(grid([[(back_(y, z) - d, y, z) for y, d in ((.532, -.01), (.534, .003), (.566, .003), (.568, -.01))] for z in (.468, .52, .575, .638)], "tail2", closed=True, caps=True)))
    low_, high_ = (min(back_(y, z) for z in (0, .1, .215)) - .006 for y in (.515, .645)); mid_ = min(back_(.58, z) for z in (0, .1, .215)) - .006; bow = min(0, mid_ - .5 * (low_ + high_)); low_ += bow; high_ += bow
    m.add(outward(prism([(low_ + .03, .515), (low_, .515), (high_, .645), (high_ + .03, .645)], lambda u, v, w: (u, v, w), "black", .215))); words(one, None, "ENZO", "white", (.5 * (low_ + high_) - .0035, .58, 0), (0, 0, 1), ((high_ - low_) / .13, 1, 0), .060, 1.35, bold=.03)
    fine.add(facing(grid([[(back_(.814, z) - .0035, y, z) for y in (.809, .820)] for z in np.linspace(-.17, .17, 9)], "tail2"), (-9, .8, 0)))
    for s in HORSE:
        for a, b in zip(s, s[1:]): a, b = np.array(a), np.array(b); d = (b - a) / np.hypot(*(b - a)); n = np.array([-d[1], d[0]]) * .05; q = np.array([a - n, b - n, b + n, a + n]); one.add(facing(Mesh(np.array([(-2.018, .748 + v * .082, u * .070) for u, v in q]), None, np.array([(0, 1, 2), (0, 2, 3)]), "steel"), (-9, .75, 0)))
    words(one, hit, "Ferrari", "steel", (-1.955, .9, 0), (0, 0, 1), (1, 0, 0), .026, 1.9, (0, -1, 0), bold=.02, lift=.005)
    # inside the grilles, wheel-well walls
    for poly, zi in ((WELLF, .54), (WELLR, .52)):
        cx = FX if poly is WELLF else RX; arc = [(x + .012 * np.sign(x - cx), max(y, float(LOW(x)) + .012) + (.010 if y > .3 else 0)) for x, y in poly]; rows = [[(x, min(y, float(low(x, z)) - (.10 if x > 1.17 and z < .72 else .016)), z) for x, y in arc] for z in (.90, .80, .70, .60, zi)]; m.add(grid(rows, "dark")); m.add(grid([[(x, min(y, float(LOW(x)) + .012), zi) for x, y, _ in rows[-1]], rows[-1]], "dark"))
    # mirrors on tall stalks
    mir = lambda t, q: (.858 + (.060 if np.sin(t) > 0 else .046) * q * np.sign(np.sin(t)) * abs(np.sin(t)) ** .8, 1.012 + .092 * q * np.sign(np.cos(t)) * abs(np.cos(t)) ** (.85 if np.sin(t) > 0 else .6)); T_ = np.linspace(0, 2 * np.pi, 24, endpoint=False)
    m.add(outward(grid([[(x, mir(t, q)[0] + dy, mir(t, q)[1] + dz) for t in T_] for x, q, dy, dz in ((1.150, .12, -.010, -.040), (1.140, .42, -.007, -.030), (1.110, .78, -.003, -.012), (1.060, .97, 0, -.002), (.985, 1.0, 0, 0), (.965, .95, 0, 0))], "paint", closed=True, caps=True)))
    m.add(facing(grid([[(.9635, *mir(t, .85)) for t in np.linspace(0, 2 * np.pi, 25)], [(.9635, .862, 1.012)] * 25], "mirror"), (-9, .86, 1.03)))
    m.add(outward(grid([[(x + a * w, y, z + b * .5 * w) for a, b in ((1, 0), (.5, 1), (-.5, 1), (-1, 0), (-.5, -1), (.5, -1))] for x, y, z, w in ((1.055, .835, .972, .042), (1.075, .800, .945, .036), (1.100, .755, .915, .040), (1.110, .705, .890, .056))], "paint", closed=True, caps=True)))
    # inside the front lamps: a projector, a small round light, an amber one at the tip
    pit = lambda x, z, d: (x, float(low(x, z)) - d, z)
    for x, z, r, d, s in ((1.915, .757, .040, .050, "lamp"), (1.835, .812, .014, .034, "lamp")):
        cx, cy, cz = pit(x, z, d); t = np.linspace(0, 2 * np.pi, 21); tilt = .42; R = lambda r, u: [(cx + r * np.sin(q) + tilt * u, cy + u - tilt * r * np.sin(q) * .9, cz + r * np.cos(q)) for q in t]
        fine.add(facing(grid([R(r * 1.35, -.02), R(r * 1.30, .012), R(r * 1.05, .010), R(r, .002)], "steel"), (cx + 3, cy + 6, cz))); fine.add(facing(grid([R(r, .002), R(r * .7, .012), R(r * .3, .017), R(.0005, .018)], s), (cx + 3, cy + 6, cz)))
    fine.add(facing(grid([[(x, float(low(2.10, .70)) + .44 * (2.10 - x) - .036, z0 + dz * (z1 - z0)) for dz in (0, .5, 1)] for x, z0, z1 in ((2.055, .682, .752), (2.10, .675, .738), (2.148, .670, .722))], "lens2"), (3, 6, .7)))
    # small things: side lights, badges, lettering
    fine.add(ball((1.694, .517, out(1.694, .517) - .001), (.012, .012, .008), "amber", n=8)); strip = lambda x0, x1, y0, y1, s: fine.add(outward(grid([[(x, y, max(out(x, y), out(x, .5 * (y0 + y1))) + d) for y, d in ((y0, -.01), (y0 + .003, .004), (y1 - .003, .004), (y1, -.01))] for x in np.linspace(x0, x1, 9)], s, closed=True, caps=True)))
    strip(1.702, 1.884, .428, .452, "amber"); strip(-1.872, -1.752, .574, .600, "tail2")
    words(one, hit, sq(.037, .054), "steel", (2.452, .8, 0), (0, 0, -1), (-1, 0, .0), 1, 1, (0, -1, 0), lift=.0022); words(one, hit, sq(.030, .046), "yellow", (2.452, .8, 0), (0, 0, -1), (-1, 0, .0), 1, 1, (0, -1, 0), lift=.0045)
    for s in HORSE:
        for a, b in zip(s, s[1:]): a, b = np.array(a), np.array(b); d = (b - a) / np.hypot(*(b - a)); n = np.array([-d[1], d[0]]) * .045; q = np.array([a - n, b - n, b + n, a + n]); c = q.mean(0); words(one, hit, (q - c, np.array([(0, 1, 2), (0, 2, 3)])), "ink", (2.452 - c[1] * .034, .8, -c[0] * .036), (0, 0, -1), (-1, 0, 0), .036, 1, (0, -1, 0), lift=.0066, size=.05)
    for d in (1, -1):
        w = (0, 0, -d); r = (d, 0, 0); shield(one, hit, (.985, .628, 1.2 * d), r, (0, 1, 0), .108, w); words(one, hit, "pininfarina", "ink", (-.746, .376, 1.2 * d), r, (0, 1, 0), .012, 1.3, w, bold=.01, lift=.003)
    inside, his = cabin(top); fine.add(inside); one.add(his)
    m.P[:, 2] = np.maximum(m.P[:, 2], 0); return m, fine, one

def wheel(R, w, hi):                                               # about the hub, outer face towards +z: five double spokes, each pair opens like a tuning fork
    n, lip, z = 72 if hi else 28, .2585, w / 2; back = z - .030; m = Mesh()
    m.add(lathe([(lip - .004, z - .014), (lip + .008, z - .003), (R - .026, z), (R - .012, z - .008), (R - .003, z - .024), (R, z - .05), (R, -z + .04), (R - .01, -z + .012), (lip, -z)] if hi else [(lip, z - .008), (R - .02, z), (R, z - .03), (R, -z + .02), (lip, -z)], "tyre", n))
    m.add(lathe([(lip + .003, z - .008), (lip - .002, z - .002), (lip - .010, z - .004), (lip - .014, z - .014), (lip - .020, z - .034), (lip - .026, z - .090), (lip - .036, -z + .05)] if hi else [(lip + .002, z - .006), (lip - .012, z - .006), (lip - .024, z - .06), (lip - .034, -z + .06)], "rim", n)); m.add(lathe([(lip - .03, -z + .05), (.02, -z + .05)], "dark", n // 2))
    for k in range(5):
        t0 = k * 2 * np.pi / 5 + np.pi / 2
        for sg in (1, -1):
            rows = []
            for r, off, half, dz, th in (((.070, .0255, .0255, -.008, .040), (.090, .0300, .0298, -.004, .038), (.105, .0305, .0275, -.002, .035), (.122, .0305, .0245, -.001, .032), (.145, .0295, .0210, -.002, .029), (.170, .0280, .0180, -.004, .026), (.195, .0265, .0160, -.006, .024), (.220, .0252, .0145, -.009, .021), (lip - .010, .0240, .0130, -.012, .018)) if hi else ((.070, .0255, .0255, -.008, .036), (.110, .0320, .027, .0, .030), (.165, .0275, .016, -.002, .026), (lip - .010, .0215, .0125, -.012, .018))):
                c, s = np.cos(t0), np.sin(t0); o = sg * off; rows.append([(r * c - (o + a * half) * s, r * s + (o + a * half) * c, back + dz + b * th) for a, b in ((-1.0, -1), (-1, -.30), (-.60, 0), (.60, 0), (1, -.30), (1.0, -1))])
            g = grid(rows, "rim", closed=True); g = g if (g.N[:, 2] * (g.P[:, 2] - back + .01)).sum() > 0 else Mesh(g.P, -g.N, g.T[:, ::-1], g.S); m.add(flat(g, 62))
    m.add(outward(tube([(0, 0, back - .04), (0, 0, back - .016), (0, 0, back - .020)], [.092, .090, .040], "rim", 30 if hi else 10)))
    m.add(outward(tube([(0, 0, back - .02), (0, 0, back + .014), (0, 0, back + .019)], [.040, .037, .032], "steel2", 6))); m.add(facing(grid([[(r * np.cos(t), r * np.sin(t), back + .0205 - .0008 * (r > .02)) for r in (.001, .0265)] for t in np.linspace(0, 2 * np.pi, 21 if hi else 9)], "yellow"), (0, 0, 9)))
    if hi:
        m.add(outward(tube([((lip - .018) * np.cos(.9), (lip - .018) * np.sin(.9), z - .04), ((lip - .036) * np.cos(.9), (lip - .036) * np.sin(.9), z - .018)], .0035, "dark", 5)))
        zb = back - .075; m.add(brake(zb, R=.190, r=.10, grooves=0)); m.add(lathe([(.187, zb - .008), (.187, zb + .008), (.10, zb + .010)], "disc", 40)); m.add(caliper(zb, R=.190, rear=w >= .3))
    return m

MATS = {**PC_MATS, "paint": dict(c="#F2B400", r=.20, m=.0, paint=1), "gloss": dict(c="#0d0e10", r=.22, m=.05), "red": dict(c="#B01018", r=.38, m=.0), "black": dict(c="#121315", r=.48, m=.05), "seam": dict(c="#4a3a04", r=.6, m=0), "ink": dict(c="#0c0d0f", r=.4, m=0), "yellow": dict(c="#FFD21A", r=.35, m=0), "rim": dict(c="#c4c7cb", r=.28, m=.6), "hide": dict(c="#8f1218", r=.7, m=0), "hood": dict(c="#a30d14", r=.12, m=0), "housing": dict(c="#4a4e54", r=.28, m=.45), "amber": dict(c="#ee7d0c", r=.2, m=0), "exh": dict(c="#6b6e73", r=.28, m=.75), "lens2": dict(c="#66564c", r=.2, m=.2), "lens": dict(c="#f3e9d8", r=.15, m=0), "plenum": dict(c="#c4c7ca", r=.4, m=.45), "caliper": dict(c="#b3121a", r=.35, m=.1), "mirror": dict(c="#20242a", r=.10, m=.6), "disc": dict(c="#55585d", r=.4, m=.35)}

if __name__ == "__main__":
    glow = [[x + MOVE, .789, s * z, .07, .07] for z, x in ((.843, -1.93), (.695, -1.965)) for s in (1, -1)]
    build("pc/enzo", "Enzo Ferrari, for a detailed view", dict(L=L, W=W, foot=.70, wsX=1.37 + MOVE, glow=glow, mats=MATS), bodywork, canopy, extras, wheel,
        front=FRONT, rear=REAR, hi=(23000, 4600), lo=(5600, 1000, 2400), crease=1.7, move=MOVE, clear=True)
