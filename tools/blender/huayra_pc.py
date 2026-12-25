"""Pagani Huayra R, metallic blue over bare carbon with gold lines, for a detailed view: written to js/models/pc/huayra.js.

Eight photos of three cars were lined up with each other (wheels, lamps, window corners, openings, fins), which gives the position of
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

L, W, MOVE = 4.92, 2.04, .09                                       # the measured middle of the axles is slid forwards so that the car sits centred
FX, RX, FR, RR = 1.3975, -1.3975, .335, .355                       # axles and tyre radii
FRONT, REAR = (FX, FR, .835, .275), (RX, RR, .830, .325)           # hub x, y, z and tyre width

# ── body, cabin and deck in one piece: seven columns from the middle out to the crest of the wings, each from nose to tail: (x, z, y) ──
C0 = [(2.366, 0, .335), (2.29, 0, .375), (2.19, 0, .437), (2.068, 0, .513), (1.941, 0, .578), (1.81, 0, .634), (1.65, 0, .665), (1.51, 0, .678), (1.42, 0, .722), (1.2, 0, .812), (1.0, 0, .892), (.8, 0, .964), (.65, 0, 1.012), (.5, 0, 1.055), (.34, 0, 1.088), (.2, 0, 1.102), (0, 0, 1.098), (-.25, 0, 1.065), (-.5, 0, 1.012), (-.75, 0, .948), (-1.0, 0, .875), (-1.26, 0, .793), (-1.54, 0, .728), (-1.73, 0, .682), (-2.06, 0, .632), (-2.31, 0, .623), (-2.386, 0, .632)]
C1 = [(2.352, .10, .320), (2.25, .10, .372), (2.1, .11, .450), (1.978, .13, .525), (1.825, .165, .575), (1.683, .22, .620), (1.55, .24, .672), (1.42, .25, .712), (1.2, .25, .800), (1.0, .25, .878), (.8, .25, .952), (.65, .24, 1.010), (.5, .23, 1.050), (.34, .22, 1.083), (.2, .21, 1.098), (0, .21, 1.094), (-.25, .20, 1.058), (-.5, .17, .998), (-.75, .14, .922), (-1.0, .12, .850), (-1.26, .12, .778), (-1.54, .13, .712), (-1.9, .14, .645), (-2.36, .15, .608)]
C2 = [(2.24, .36, .317), (2.1, .34, .405), (1.95, .33, .487), (1.80, .35, .555), (1.65, .38, .618), (1.5, .36, .672), (1.42, .37, .692), (1.3, .38, .742), (1.15, .38, .802), (1.0, .375, .860), (.8, .37, .936), (.66, .366, .995), (.5, .355, 1.045), (.34, .35, 1.078), (.1, .34, 1.084), (-.2, .32, 1.050), (-.42, .30, 1.000), (-.6, .25, .950), (-.75, .22, .895), (-1.0, .22, .820), (-1.26, .24, .745), (-1.54, .27, .685), (-1.9, .30, .630), (-2.33, .32, .598)]
C3 = [(2.206, .527, .322), (2.1, .515, .405), (2.016, .501, .450), (1.90, .497, .503), (1.765, .492, .560), (1.65, .50, .612), (1.55, .52, .655), (1.42, .50, .683), (1.3, .48, .698), (1.15, .50, .742), (1.0, .515, .780), (.88, .515, .822), (.736, .511, .882), (.65, .50, .942), (.55, .495, .997), (.45, .492, 1.035), (.34, .49, 1.056), (.2, .48, 1.062), (0, .46, 1.052), (-.2, .44, 1.012), (-.42, .40, .945), (-.55, .33, .905), (-.7, .27, .870), (-.9, .28, .805), (-1.1, .32, .745), (-1.3, .36, .700), (-1.6, .40, .652), (-2.0, .43, .608), (-2.31, .46, .592)]
C4 = [(2.17, .62, .330), (2.1, .615, .410), (2.03, .615, .468), (1.9, .615, .565), (1.79, .62, .622), (1.65, .625, .665), (1.5, .62, .692), (1.35, .61, .692), (1.2, .605, .696), (1.05, .605, .705), (.93, .61, .715), (.827, .625, .716), (.72, .65, .728), (.64, .670, .745), (.538, .69, .762), (.434, .698, .780), (.23, .686, .810), (.012, .652, .836), (-.2, .585, .860), (-.413, .49, .874), (-.55, .40, .865), (-.7, .36, .815), (-.9, .38, .762), (-1.1, .42, .715), (-1.3, .46, .680), (-1.6, .50, .642), (-2.0, .54, .602), (-2.30, .60, .587)]
C5 = [(2.14, .70, .338), (2.06, .70, .450), (1.9, .70, .612), (1.73, .70, .708), (1.5, .70, .764), (1.3, .70, .760), (1.1, .70, .735), (.95, .71, .715), (.827, .725, .705), (.736, .74, .695), (.5, .75, .690), (.18, .74, .705), (-.06, .72, .730), (-.315, .70, .735), (-.5, .64, .735), (-.7, .60, .730), (-.9, .58, .712), (-1.1, .57, .690), (-1.3, .58, .670), (-1.6, .60, .642), (-2.0, .62, .602), (-2.29, .67, .592)]
CREST = [(2.12, .76, .330), (2.058, .765, .430), (1.97, .775, .550), (1.893, .785, .625), (1.75, .795, .700), (1.692, .795, .722), (1.446, .795, .782), (1.2, .79, .773), (.9, .79, .742), (.77, .81, .730), (.48, .83, .716), (.2, .835, .710), (0, .835, .704), (-.3, .83, .700), (-.5, .80, .715), (-.6, .78, .752), (-.85, .775, .798), (-1.1, .775, .821), (-1.4, .775, .830), (-1.6, .775, .805), (-1.8, .78, .765), (-1.95, .79, .728), (-2.1, .80, .710), (-2.25, .80, .715)]
XF, XE, XN, XT = 1.85, -1.80, 2.366, -2.386
XS = [2.366, 2.31, 2.23, 2.12, 1.99, 1.85, 1.74, 1.62, 1.50, 1.40, 1.30, 1.20, 1.10, .99, .88, .78, .68, .58, .47, .35, .20, .05, -.10, -.25, -.38, -.48, -.57, -.67, -.79, -.93, -1.08, -1.23, -1.38, -1.52, -1.66, -1.80, -1.95, -2.10, -2.24, -2.33, -2.386]
CO = [C0, C1, C2, C3, C4, C5, CREST]; CZ, CY = [[curve(sorted((r[0], r[q]) for r in rows)) for rows in CO] for q in (1, 2)]
FX_ = [c[0][0] for c in CO]; RX_ = [c[-1][0] for c in CO]; A = CO; KK = 7
def ends(x): return max(0., (x - XF) / (XN - XF)), max(0., (XE - x) / (XE - XT))
def btop(i, j):
    x = XS[i]; u, v = ends(x); x = XF + (FX_[j] - XF) * u if u else XE + (RX_[j] - XE) * v if v else x; return x, float(CY[j](x)), float(CZ[j](x))
# down the side: at each step (x, y, z)
S_ = [[(2.12, .275, .785), (2.0, .45, .845), (1.9, .56, .860), (1.7, .665, .875), (1.45, .73, .885), (1.2, .73, .880), (1.1, .725, .865), (.9, .70, .860), (.5, .685, .870), (0, .675, .870), (-.3, .67, .865), (-.55, .70, .875), (-.8, .745, .870), (-1.1, .775, .875), (-1.4, .785, .880), (-1.6, .77, .880), (-1.8, .73, .870), (-2.0, .69, .870), (-2.25, .665, .840)],
      [(2.12, .22, .825), (2.0, .36, .880), (1.88, .47, .915), (1.75, .56, .940), (1.55, .63, .955), (1.35, .67, .955), (1.15, .64, .955), (1.0, .60, .945), (.8, .58, .905), (.6, .57, .900), (0, .58, .895), (-.23, .577, .893), (-.54, .60, .910), (-.8, .63, .955), (-1.1, .69, 1.0), (-1.35, .735, 1.015), (-1.6, .70, 1.015), (-1.8, .60, 1.0), (-2.0, .58, .935), (-2.25, .57, .873)],
      [(2.12, .177, .840), (2.0, .27, .890), (1.88, .33, .930), (1.75, .40, .955), (1.4, .45, .965), (1.0, .45, .955), (.8, .46, .900), (.6, .42, .890), (0, .45, .900), (-.4, .47, .915), (-.7, .50, .945), (-1.0, .55, .985), (-1.35, .55, 1.01), (-1.75, .45, .985), (-2.0, .45, .915), (-2.25, .45, .872)],
      [(2.12, .14, .830), (2.0, .19, .885), (1.75, .25, .950), (1.4, .30, .960), (1.05, .26, .950), (.85, .215, .880), (.71, .221, .860), (.3, .272, .888), (-.067, .322, .908), (-.407, .367, .928), (-.72, .406, .946), (-1.012, .42, .963), (-1.35, .40, .970), (-1.75, .30, .940), (-2.0, .32, .885), (-2.25, .355, .860)],
      [(2.12, .108, .810), (2.0, .125, .870), (1.70, .12, .940), (1.4, .15, .900), (1.05, .15, .900), (.85, .17, .780), (.3, .20, .700), (-.067, .25, .700), (-.60, .31, .730), (-.74, .31, .920), (-1.0, .25, .950), (-1.35, .30, .950), (-1.7, .17, .905), (-1.98, .205, .815), (-2.25, .29, .810)],
      [(2.12, .089, .798), (2.0, .095, .855), (1.7, .10, .925), (1.4, .11, .850), (1.05, .11, .860), (.85, .10, .700), (-.60, .10, .660), (-.76, .11, .890), (-1.0, .11, .920), (-1.35, .20, .900), (-1.7, .145, .890), (-1.98, .19, .790), (-2.25, .275, .795)]]
SY, SZ_ = [[curve(sorted((r[0], r[q]) for r in rows)) for rows in S_] for q in (1, 2)]
NOSE = [(-.008, .290, .010), (-.020, .235, .045), (-.028, .190, .068), (-.030, .150, .070), (-.030, .115, .062), (-.034, .095, .056)]     # in the middle: x, y; at the corner: x back
TAIL = [(.010, .600, .095), (.020, .520, .102), (.030, .420, .108), (.048, .320, .114), (.058, .278, .120), (.080, .262, .130)]
def bskirt(i, j, k):
    x, y, z = btop(i, j)
    if k == 0: return x, y, z
    u, v = ends(XS[i]); k -= 1; c = min(z / .78, 1.) ** 4
    if j == 6: return float(x - NOSE[k][2] * u + TAIL[k][2] * v), float(SY[k](x)), float(SZ_[k](x))
    q, xc, zc, s = (NOSE, 2.12, .76, 1) if i == 0 else (TAIL, -2.25, .80, -1); dx = NOSE[k][0] if i == 0 else TAIL[k][0]; dc = -NOSE[k][2] if i == 0 else TAIL[k][2]
    return float(x + dx * (1 - c) + dc * c), float(q[k][1] * (1 - c) + float(SY[k](xc)) * c), float(z * (1 + (float(SZ_[k](xc)) / zc - 1) * c))
def whole(level=2): return shell(*cage(len(XS) - 1, 6, KK - 1, btop, bskirt), level, "paint")
sharp = lambda *p: [q for q in p for _ in (0, 1)]
def opening(pts): return smooth_loop(pts, 4)
WELLF = opening(sharp((1.045, .0), (1.045, .20)) + [(1.045, .30), (1.055, .42), (1.09, .52), (1.15, .60), (1.236, .650), (1.328, .670), (1.42, .668), (1.52, .640), (1.63, .578), (1.689, .524), (1.730, .450), (1.752, .380), (1.756, .300), (1.750, .250), (1.722, .170)] + sharp((1.712, .10), (1.712, .0)))
WELLR = opening(sharp((-1.712, .0), (-1.712, .14)) + [(-1.750, .250), (-1.765, .350), (-1.772, .450), (-1.755, .535), (-1.705, .610), (-1.62, .675), (-1.53, .715), (-1.43, .731), (-1.33, .723), (-1.23, .690), (-1.14, .625), (-1.07, .530), (-1.030, .430), (-1.020, .30)] + sharp((-1.022, .15), (-1.022, .0)))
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
SCREENZ = mirror([(0, 1.475), (.10, 1.465), (.20, 1.435), (.30, 1.385), (.40, 1.300), (.475, 1.200), (.530, 1.070), (.562, .935), (.547, .872), (.531, .807), (.509, .736), (.485, .677), (.455, .625), (.36, .652), (.24, .658), (.12, .656), (0, .653)], 3)      # (z, x)
DOORW = np.array(smooth_loop(sharp((-.232, .872)) + [(-.200, .945), (-.165, .990), (-.10, 1.013), (0, 1.028), (.15, 1.034), (.298, 1.028), (.435, 1.010), (.53, .972), (.62, .915), (.70, .850), (.77, .785)] + sharp((.832, .735)) + [(.70, .750), (.54, .772), (.43, .789), (.20, .822), (.0, .844)], 3))
BAR = poly_((.415, 1.10), (.450, 1.10), (.640, .70), (.590, .70)); REARB = poly_((-.40, 1.15), (-.085, 1.15), (-.150, .80), (-.40, .80))
CABIN = lin((-1.10, .905), (-1.0, .880), (-.74, .915), (-.60, .900), (-.40, .873), (-.20, .857), (0, .830), (.20, .808), (.43, .777), (.54, .760), (.72, .737), (.95, .714))       # the gold line round the cabin, up to the spine
BONNET = lin((.80, .640), (.90, .640), (1.1, .625), (1.3, .605), (1.45, .575), (1.6, .535), (1.77, .507), (1.9, .505), (2.02, .512), (2.13, .530), (2.206, .545), (2.4, .56))
COWL = path((.612, .90), (.585, 1.00), (.541, 1.102), (.46, 1.297), (.40, 1.362), (.30, 1.448), (.20, 1.500), (.10, 1.528), (.070, 1.545), (.040, 1.64), (.0, 1.775), n=3)
NOST = np.array(smooth_loop(sharp((.552, .308)) + [(.65, .306)] + sharp((.762, .299)) + [(.800, .245), (.818, .180), (.800, .130)] + sharp((.784, .098), (.780, .05), (.500, .05)) + [(.522, .19), (.545, .26)], 3)); MOUTH = np.array(mirror([(0, .312), (.25, .308), (.515, .304), (.508, .24), (.488, .18), (.470, .05), (0, .05)]))
OUTLET = np.array(smooth_loop(sharp((.482, 1.772)) + [(.42, 1.786), (.352, 1.802), (.27, 1.832)] + sharp((.185, 1.872)) + [(.200, 1.79), (.225, 1.69), (.262, 1.59), (.320, 1.515), (.40, 1.468)] + sharp((.520, 1.44)) + [(.505, 1.56), (.488, 1.68)], 3))
LAMPO = np.array(smooth_loop([(.785, 1.802), (.752, 1.842), (.737, 1.90), (.735, 1.965), (.755, 2.012), (.788, 1.985), (.818, 1.93), (.830, 1.87), (.818, 1.822)], 4)); LAMPI = np.array(smooth_loop([(.640, 1.782), (.602, 1.795), (.579, 1.84), (.575, 1.905), (.594, 1.980), (.620, 2.014), (.652, 1.96), (.670, 1.89), (.666, 1.822)], 4))
BULB = [(.757, 1.888), (.634, 1.868)]
VENT = np.array(smooth_loop(sharp((.722, .205)) + [(.722, .36), (.745, .48)] + sharp((.790, .572), (.960, .596)) + [(.985, .50), (.968, .38), (.965, .27)] + sharp((.972, .118), (.730, .118)), 3))
SILLT = lin((-1.05, .426), (-.72, .398), (-.59, .382), (-.41, .363), (-.07, .318), (.30, .268), (.732, .210), (.80, .200)); LOWR = lin((-2.35, .505), (-2.145, .501), (-1.759, .485), (-1.70, .483))
DOORR = path((-.231, .855), (-.330, .770), (-.345, .735), (-.310, .712), (-.240, .702), (-.232, .644), (-.205, .52), (-.150, .41), (-.092, .322), n=3); CLAM = path((-.412, .872), (-.500, .800), (-.560, .745), (-.545, .700), (-.488, .686), (-.520, .600), (-.540, .520), (-.505, .375), n=3); FENDER = path((.958, .604), (1.030, .690), (1.075, .742), (1.25, .768), (1.437, .776), n=3)
SCOOP = poly_((.655, -.515), (.72, -.488), (.79, -.495), (.840, -.525), (.810, -.560), (.72, -.568))
FINSLOT = np.array(smooth_loop(sharp((-1.995, .858)) + [(-1.70, .872), (-1.56, .856)] + sharp((-1.45, .822)) + [(-1.58, .842), (-1.72, .858)], 2))
TAILO = np.array(mirror([(0, .612), (.15, .592), (.30, .580), (.625, .570), (.676, .592), (.715, .640), (.780, .668), (.828, .645), (.845, .58), (.846, .38), (.800, .345), (.745, .330), (.735, .15), (0, .15)]))
def push(m, f, d, where):                                          # moves the surface by f(x, y) along d (an axis) and turns the normals with it
    x, y = m.P[:, 0].copy(), m.P[:, 1].copy(); e = .002; w = where(m.P); gx, gy = (f(x + e, y) - f(x - e, y)) / 2 / e, (f(x, y + e) - f(x, y - e)) / 2 / e; m.P[:, d] += f(x, y) * w; m.N = unit(m.N - np.c_[gx, gy, 0 * gx] * (np.maximum(m.N[:, 2], 0) * w)[:, None]); return m
def calm(m, near, rounds):                                         # evens out the shading where near is true
    E = m.edges(); E = E[near[E].any(1)]
    for _ in range(rounds):
        t = m.N * .5
        for a, c in ((0, 1), (1, 0)): np.add.at(t, E[:, a], m.N[E[:, c]])
        m.N[near] = unit(t[near])
    return m

flank = lambda P: P[:, 2] > .55; up_ = lambda P: P[:, 1] > .30; fore_ = lambda P: P[:, 0] > 1.98; aft = lambda P: P[:, 0] < -1.95; cab = lambda P: (P[:, 2] > .40) & (P[:, 1] > .68)
def bare(P):                                                       # where the car is bare carbon instead of blue: negative
    x, y, z = P[:, 0], P[:, 1], P[:, 2]; f = np.where((x > .80) & (y > .20), z - BONNET(x), 9.); f = np.minimum(f, np.where((x < .86) & (x > -1.02), np.maximum(CABIN(x) - y, z - .80), 9.)); f = np.minimum(f, np.where(x < -.98, np.maximum(z - .118, .4 - y), 9.))
    f = np.minimum(f, np.where((x > 1.98) & (y < .3), z - .560, 9.)); f = np.minimum(f, np.where((x < .80) & (x > -1.10) & (z > .4), y - SILLT(x), 9.)); return np.minimum(f, np.where((x < -1.70), y - LOWR(x), 9.))
_whole = []
def one_piece():
    if _whole: return _whole[0]
    b = whole(); b.refine(lambda P: np.where(P[:, 2] > .6, np.minimum(abs(sdf(WELLF, P[:, 0], P[:, 1]) - .02), abs(sdf(WELLR, P[:, 0], P[:, 1]) - .02)) - .035, 9.), .016); clean = Mesh(b.P, b.N, b.T, b.S, b.U)
    sc = lambda P: np.where((P[:, 0] > .4) & (P[:, 1] > .55), sdf(SCREENZ, P[:, 2], P[:, 0]), 9.); b.cut(sc, "gloss", ["paint"], .016); b.cut(lambda P: sc(P) + .016, "window", ["gloss"], .018)
    dw = lambda P: SB(P, DOORW, SIDEV, cab); b.cut(dw, "gloss", ["paint"], .014); b.cut(lambda P: np.maximum.reduce([dw(P) + .014, -SB(P, BAR, SIDEV, cab), -SB(P, REARB, SIDEV, cab)]), "window", ["gloss"], .014)
    _whole.append((b, clean)); return _whole[0]

def bodywork():
    b, clean = one_piece(); b = b.take(np.isin(b.S, ["paint"])); flare(b); calm(b, (b.P[:, 0] > .95) & (b.P[:, 0] < 2.0) & (b.P[:, 2] > .70) & (b.P[:, 1] > .32), 16); wells(b); side_ = ["paint", "carbon"]
    b.cut(bare, "carbon", ["paint"], .014)
    # gold: round the cabin, round the foot of the screen and down the spine
    band(b, lambda P: P[:, 1] - CABIN(P[:, 0]), .0065, "gold", lambda P: (P[:, 0] < .905) & (P[:, 0] > -1.0) & (P[:, 1] > .66) & (P[:, 2] < .74), .012, side_)
    seam(b, COWL, TOPZ, .0065, "gold", lambda P: P[:, 1] > .55, .012, side_); b.cut(lambda P: np.where((P[:, 0] > 1.735) & (P[:, 1] > .325), P[:, 2] - .0125, 9.), "gold", side_, .012); b.cut(lambda P: np.where((P[:, 0] < -1.04) & (P[:, 1] > .57), P[:, 2] - .0125, 9.), "gold", side_, .012)
    # headlamps: two teardrops a side
    cover = Mesh()
    for q in (LAMPO, LAMPI): h = b.cut(lambda P: SB(P, q, (2, 0), up_), "x", ["paint"], .010); h = b.S == "x"; c = b.take(h); c.S[:] = "cover"; cover.add(c); b.pocket(h, move(-.022, -.040, 0), "black", "black")
    # bonnet: the hot air comes out of an opening behind the front panel
    b.cut(lambda P: SB(P, OUTLET, (2, 0), lambda P: P[:, 1] > .42), "x", side_, .012); dent(b, b.S == "x", lambda P, N: np.c_[0 * P[:, 0], -.004 - .080 * step((P[:, 0] - 1.43) / .20), 0 * P[:, 0]], "carbon", "dark")
    # nose: the wide mouth and an opening with a gold edge on each side of it
    b.cut(lambda P: SB(P, MOUTH, (2, 1), fore_), "x", side_, .012); b.pocket(b.S == "x", move(-.42, 0, 0), "carbon", "mesh")
    n_ = lambda P: SB(P, NOST, (2, 1), fore_); b.cut(lambda P: np.maximum(n_(P) - .013, np.minimum(.565 - P[:, 2], .285 - P[:, 1]) if 0 else -9. + 0 * P[:, 0] + np.where((P[:, 2] < .560) & (P[:, 1] < .290), 18., 0)), "gold", side_, .010); b.cut(n_, "x", side_ + ["gold"], .010); b.pocket(b.S == "x", move(-.26, 0, -.02), "carbon", "dark")
    # side: the opening behind the front wheel, shut lines, handle, scoop in front of the rear wing
    b.cut(lambda P: SB(P, VENT, SIDEV, flank), "x", side_, .012); b.pocket(b.S == "x", move(0, 0, -.17), "black", "dark")
    for p in (DOORR, CLAM, FENDER): seam(b, p, SIDEV, .0018, "seam", flank if p is FENDER else (lambda P: P[:, 2] > .40), .014, side_)
    b.cut(lambda P: np.where(flank(P), np.hypot((P[:, 0] + .195) / .021, (P[:, 1] - .590) / .046) - 1, 9.) * .021, "black", side_, .010)
    b.cut(lambda P: SB(P, SCOOP, (2, 0), lambda P: P[:, 1] > .66), "x", side_, .010); dent(b, b.S == "x", move(-.05, -.016, 0), "black", "dark")
    b.cut(lambda P: SB(P, FINSLOT, (0, 2), lambda P: P[:, 1] > .62), "x", side_, .010); dent(b, b.S == "x", move(0, -.018, -.004), "black", "dark")
    # the Italian colours in front of the rear wheel
    for k, s in enumerate(("green", "white", "red2")): x1 = -.728 - .058 * k; b.cut(lambda P: np.where(P[:, 2] > .8, np.maximum.reduce([P[:, 0] - x1, x1 - .058 - P[:, 0], P[:, 1] - SILLT(P[:, 0]) + .035, .150 - P[:, 1]]), 9.), s, ["carbon"], .014)
    # tail: open from one side to the other
    b.cut(lambda P: SB(P, TAILO, (2, 1), aft), "x", side_, .012); b.pocket(b.S == "x", move(.36, 0, 0), "black", "dark")
    return b.clean(), cover, clean

def flare(m):                                                      # the rolled lip round the wheel openings
    for poly in (WELLF, WELLR): push(m, lambda x, y: .005 * np.exp(-(np.clip(sdf(poly, x, y), -.01, 9) / .018) ** 2) * step((y - .15) / .2), 2, lambda P: step((P[:, 2] - .60) / .08))
    return m
FAR = LONE = None; LINING = []; DX, DY, SEAT = -.02, -.050, .30
def canopy():
    b, clean = one_piece(); c = b.take(np.isin(b.S, ["gloss", "window"])); LINING[:] = [lining(clean.take(clean.P[clean.T][:, :, 1].min(1) > .86), lambda p: (p[:, 1] > .98) & (p[:, 0] < .60) & (p[:, 0] > -.32) & (p[:, 2] < .44))]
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

def extras(clean, roof):
    ray = finder(clean, flipz(clean)); body = finder(clean); m, fine, one = Mesh(), Mesh(), Mesh(); deck = lambda x, z: ray((x, 3, max(abs(z), .002)), (0, -1, 0)); top = lambda x, z: deck(x, z)[1]
    near = lambda o, d, e: next((q for a in (0, .0004, -.0004, .0011, -.0011, .003) for q in [body(tuple(np.array(o) + a * np.array(e)), d)] if q is not None), None)
    out = lambda x, y: near((x, y, 3), (0, 0, -1), (1, 1, 0)); fore = lambda y, z: near((4, y, max(z, .002)), (-1, 0, 0), (0, 1, -1))[0]
    # floor, wheel openings, diffuser
    m.add(facing(grid([[(x, y, w * z) for w in (0, .5, 1)] for x, y, z in ((2.20, .086, .50), (1.76, .086, .80), (1.755, .086, .50), (1.045, .086, .50), (1.04, .086, .72), (-1.015, .086, .80), (-1.02, .086, .47), (-1.755, .100, .47), (-1.76, .112, .70))], "dark"), (0, -9, 0)))
    for poly, zi in ((WELLF, .66), (WELLR, .63)):
        cx = FX if poly is WELLF else RX; arc = [(x + .006 * np.sign(x - cx), max(y, .10) + (.006 if y > .3 else 0)) for x, y in poly if y > .02]; arc.sort(key=lambda p: np.arctan2(p[1] - .1, p[0] - cx)); rows = []
        for x, y in arc: q = out(x, y); z1 = (.88 if q is None else float(q[2])) - .012; rows.append([(x, min(y, top(x, z) - .035) if y > .3 else y, z) for z in (z1, (z1 + .72) / 2, .74, .70, zi)])
        m.add(facing(grid(rows, "dark"), (cx, .25, .7))); m.add(facing(grid([[(p[-1][0], .10, zi), p[-1]] for p in rows], "dark"), (cx, .3, 3)))
    lip = lambda z: .284 + .058 * (z / .72) ** 2; Z = np.linspace(0, .755, 9); dz = lambda x, z: .112 + (lip(z) - .112) * step((-1.70 - x) / .64) ** .8
    for d, to in ((0, -9), (.014, 9)): m.add(facing(grid([[(x, dz(x, z) + d, z) for z in Z] for x in ((-1.76, -1.86, -1.97, -2.08, -2.19, -2.27, -2.318) if to < 0 else (-1.96, -2.08, -2.19, -2.27, -2.318))], "diff"), (-2.1, to, .3)))
    m.add(facing(grid([[(-2.318, lip(z), z), (-2.324, lip(z) + .007, z), (-2.318, lip(z) + .014, z)] for z in Z], "diff"), (-9, .3, .3)))
    for z in (.118, .350, .578): m.add(flat(outward(grid([[(x, y, z + s) for x, y in ((-1.88, dz(-1.88, z)), (-2.05, dz(-2.05, z)), (-2.2, dz(-2.2, z)), (-2.320, lip(z)), (-2.327, .155), (-2.312, .122), (-2.27, .109), (-2.12, .108), (-1.96, .108))] for s in (-.0045, .0045)], "diff", closed=True, caps=True)), 40))
    P_ = [(.108, -1.82, -2.255, .772), (.20, -1.86, -2.290, .764), (.33, -1.93, -2.300, .755), (.45, -1.98, -2.302, .745), (.525, -2.0, -2.302, .720), (.566, -2.0, -2.300, .675), (.580, -2.0, -2.298, .620)]; nrm = lambda k: unit(np.array([[P_[min(k + 1, 6)][0] - P_[max(k - 1, 0)][0], -(P_[min(k + 1, 6)][3] - P_[max(k - 1, 0)][3])]]))[0]
    m.add(flat(outward(grid([[(x, y + n[1] * s, z + n[0] * s) for x, s in ((x0, 0), (x0 - .02, .006), (x1 + .008, .006), (x1, 0), (x1 + .008, -.006), (x0 - .02, -.006))] for k, (y, x0, x1, z) in enumerate(P_) for n in [nrm(k)]], "carbon", closed=True, caps=True)), 50))
    # exhausts, silencer, crash beam and tow strap
    T_ = np.linspace(0, 2 * np.pi, 21)
    for y in (.581, .501): ring = lambda x, r_: [(x, y + r_ * np.sin(t), .0415 + r_ * np.cos(t)) for t in T_]; m.add(facing(grid([ring(-1.99, .037), ring(-2.415, .037), ring(-2.420, .035), ring(-2.415, .032), ring(-2.32, .031)], "exh"), (-2.3, 5, .0415))); m.add(facing(grid([ring(-2.36, .032), ring(-2.36, .001)], "dark"), (-9, y, .0415)))
    m.add(tube(path((-2.14, .540, .05), (-2.13, .535, .20), (-2.10, .530, .36), (-2.05, .525, .52), (-1.98, .52, .66), n=3), .056, "can", 12)); m.add(flat(outward(grid([[(x, y, z) for y, z in ((.395, 0), (.395, .055), (.445, .055), (.445, 0))] for x in (-1.98, -2.385)], "diff", closed=True, caps=True)), 40)); one.add(tube(path((-2.38, .385, -.014), (-2.43, .372, -.016), (-2.455, .340, 0), (-2.43, .322, .016), (-2.38, .345, .014), n=4), .011, "strap", 6, squash=1.6))
    # splitter, canard, keel below the tip of the bonnet
    S_ = [(0, 2.405, .098), (.122, 2.405, .098), (.147, 2.333, .100), (.30, 2.300, .118), (.470, 2.267, .135), (.522, 2.262, .137), (.534, 2.288, .080)]
    m.add(flat(outward(grid([[(1.86, max(y, .16), z), (2.08, y + .018, z), (x1 - .02, y + .002, z), (x1, y - .004, z), (x1 - .004, y - .013, z), (2.08, y - .010, z), (1.86, y - .012, z)] for z, x1, y in S_], "carbon", closed=True, caps=True)), 30))
    S_P = [(1.715, .534), (2.288, .534), (2.292, .60), (2.262, .675), (2.205, .775), (2.060, .885), (1.90, .925), (1.715, .950)]; m.add(prism(S_P, lambda u, v, w: (u, .084 - w, v), "carbon", .014))
    c_ = [((1.790, .392, .965), (1.800, .378, .930)), ((1.830, .295, .982), (1.850, .345, .930)), ((1.890, .222, .968), (1.915, .285, .905)), ((1.975, .186, .920), (1.985, .240, .870)), ((2.062, .180, .830), (2.050, .205, .825))]; m.add(blade(np.array([a for a, _ in c_]), np.array([q for _, q in c_]), .006, "carbon"))
    m.add(flat(outward(grid([[(x, y, z) for x, y in ((2.325, .322), (2.285, .215), (2.18, .150), (1.96, .150), (1.96, .322))] for z in (0, .045, .062)], "carbon", closed=True, caps=True)), 40))
    m.add(flat(outward(grid([[(2.165 - .03 * (z / .5), .318, z), (2.120 - .03 * (z / .5), .322, z), (2.10, .312, z), (2.150, .306, z)] for z in (0, .25, .51)], "carbon", closed=True)), 40))
    # second panel in the bonnet opening
    q_ = lambda a, x0, x1: [((x0, top(x0, z) + a, z), (x1, top(x1, z) - .040, z)) for z in ()]; rows = []
    for t in np.linspace(0, 1, 6): z = .235 + .262 * t; x0 = 1.705 - .070 * t ** 1.2; x1 = 1.885 - .10 * t; rows.append([(x0, top(x0, z) - .012, z), ((x0 + x1) / 2, top((x0 + x1) / 2, z) - .032, z), (x1, top(x1, z) - .062, z), (x1, top(x1, z) - .070, z), (x0 + .004, top(x0, z) - .020, z)])
    m.add(flat(outward(grid(rows, "carbon", closed=True, caps=True)), 45))
    e_ = [(.186, 1.872), (.27, 1.832), (.352, 1.802), (.42, 1.786), (.480, 1.773)]; m.add(outward(grid([[(x + .030, top(x + .030, z) - .001, z), (x + .002, top(x, z) + .005 * k, z), (x - .003, top(x, z) + .003 * k, z), (x - .001, top(x, z) - .012, z), (x + .030, top(x + .030, z) - .012, z)] for (z, x), k in zip(e_, (.3, 1, 1, 1, .5))], "carbon", closed=True, caps=True)))
    # headlamps
    global FAR; FAR = Mesh()
    for z, x in BULB: c = np.array([x, top(x, z) - .012, z]); look = (.86, .42, .26); fine.add(beam(c, look, .021)); fine.add(collar(c, look, .023)); FAR.add(ball(c, (.018, .018, .018), "lamp", n=6)); d = np.array([x + .062, top(x + .062, z - .004) - .020, z - .004]); fine.add(cup(d, look, .011))
    # sills with their gold edge
    E_ = [(1.040, .962), (.80, .966), (.48, .968), (-.05, .968), (-.45, .970), (-.56, .985), (-.66, 1.008), (-.85, 1.022), (-1.016, 1.030)]
    m.add(flat(outward(grid([[(x, y, z) for y, z in ((.108, .66), (.108, z1 - .010), (.102, z1), (.090, z1 - .002), (.086, z1 - .02), (.086, .66))] for x, z1 in E_], "carbon", closed=True, caps=True)), 40)); m.add(facing(grid([[(x, .1095, z1 - .022), (x, .1090, z1 - .009), (x, .1025, z1 + .001), (x, .0960, z1 + .001)] for x, z1 in E_], "gold"), (0, 3, 6)))
    # the little wing in the opening, marker, fuel cap
    m.add(ball((.715, .470, .905), (.118, .015, .024), "steel", n=10)); fine.add(ball((1.066, .652, .925), (.055, .006, .012), "steel", n=7)); fine.add(box((-.215, .570, float(out(-.20, .59)[2]) - .004), (-.182, .582, float(out(-.20, .59)[2]) + .003), "steel"))
    c = np.array(out(-.300, .925)); e = .02; n = unit(np.cross(np.array([out(-.300 + e, .925) - out(-.300 - e, .925)]), np.array([out(-.300, .925 + e) - out(-.300, .925 - e)])))[0]; n = n * np.sign(n[2])
    m.add(spin(c, n, [(.054, -.02), (.054, .002), (.050, .005), (.045, .004), (.044, .001), (.040, .003), (.001, .004)], "steel", 28)); m.add(spin(c, n, [(.0445, .0025), (.041, .0055), (.0405, .0025)], "ink", 28))
    for k in range(6): t = k * np.pi / 3; u = unit(np.cross([[0, 1, 0]], n))[0]; v = np.cross(n, u); fine.add(spin(c + .032 * (np.cos(t) * u + np.sin(t) * v), n, [(.0045, .002), (.0045, .0068), (.001, .0070)], "ink", 8))
    # scoop on the roof, open at the front, with the long fin behind and above it
    sx = [(.395, .150, 1.112), (.385, .172, 1.128), (.35, .176, 1.139), (.27, .176, 1.143), (.12, .172, 1.143), (-.05, .160, 1.128), (-.22, .143, 1.103), (-.40, .122, 1.068), (-.58, .098, 1.025), (-.75, .072, .980), (-.90, .045, .932), (-1.02, .018, .888)]
    def sec(x, w, h, s=1.): base = [top(min(x, .33), min(z, .22)) for z in (w * .75, w)]; e = min(1., max(.0, (.34 - x) / .22)); f = base[1] - .004; return [(x, h, 0), (x, h - .001, w * .45), (x, h - .004, w * .78), (x, h - .012, w * .95), (x, max(f, h - .022) if x > .30 else h - .025, w), (x, (f if x < .20 else h - .030 if x > .30 else (h - .030) * (1 - e) + f * e), w * (1.04 if x < .2 else .97))]
    m.add(facing(grid([sec(*q) for q in sx], "carbon"), (0, 9, 1.2))); m.add(facing(grid([[(.383, 1.126, z * .93), (.375, 1.113, z * .90), (.20, 1.108, z * .85)] for z in np.linspace(0, .172, 5)], "dark"), (3, 0, .1))); m.add(facing(grid([[(.205, y, z) for y in (1.075, 1.135)] for z in (0, .08, .165)], "dark"), (9, 1.1, .1)))
    fy = curve([(.360, 1.190), (.17, 1.190), (0, 1.176), (-.15, 1.155), (-.35, 1.112), (-.57, 1.057), (-.75, 1.005), (-.87, .967), (-1.0, .923), (-1.085, .893)]); X = [.352, .25, .10, -.05, -.20, -.35, -.50, -.65, -.80, -.92, -1.02, -1.085]; hw = lambda x: float(np.interp(x, [-1.085, -.9, -.3, .352], [.010, .017, .015, .009])); yb = lambda x: float(np.interp(x, [q[0] for q in sx[::-1]], [q[2] for q in sx[::-1]])) - .010
    m.add(flat(facing(grid([[(x, fy(x), hw(x)), (x, float(fy(x)) - .006, hw(x) + .002), (x, (float(fy(x)) + min(yb(x), float(fy(x)) - .012)) / 2, hw(x) + .003), (x, min(yb(x), float(fy(x)) - .012), hw(x) * 1.7 + .004)] for x in X], "carbon"), (0, 1.0, 9)), 50)); m.add(facing(grid([[(x, float(fy(x)) + .0005, 0), (x, float(fy(x)) + .0005, hw(x) + .0015), (x, float(fy(x)) - .010, hw(x) + .0035)] for x in X], "gold"), (-.4, 9, .5)))
    m.add(facing(grid([[(.352, y, 0), (.352, y, .012)] for y in (1.190, 1.125)], "gold"), (9, 1.1, 0)))
    # tall fins on the rear wings and the wing between them
    F_ = [(-1.330, (.826, .755), (.829, .715), (.829, .690), (.824, .665)), (-1.42, (.826, .800), (.848, .727), (.848, .690), (.822, .664)), (-1.52, (.820, .826), (.872, .748), (.871, .705), (.812, .682)), (-1.64, (.790, .846), (.899, .775), (.898, .728), (.790, .722)), (-1.76, (.752, .852), (.922, .798), (.921, .750), (.762, .748)), (-1.90, (.716, .853), (.946, .814), (.945, .770), (.726, .768)), (-2.02, (.698, .851), (.962, .824), (.961, .784), (.700, .778)), (-2.12, (.700, .842), (.973, .830), (.972, .793), (.695, .785)), (-2.18, (.752, .838), (.977, .832), (.976, .797), (.752, .792)), (-2.24, (.806, .835), (.980, .833), (.979, .799), (.806, .796)), (-2.315, (.846, .830), (.981, .832), (.980, .802), (.846, .802))]
    def fin(x, F, A_, B_, I): F, A_, B_, I = map(np.array, (F, A_, B_, I)); drop = np.array([.018, 0]) * (x > -2.10); bend = np.array([0, -.012 * (x < -1.45)]); return [(x, y, z) for y, z in (F - drop, F * .66 + A_ * .34 + bend, F * .3 + A_ * .7 + bend * .8, A_, B_, B_ * .55 + I * .45, I - drop)]
    m.add(flat(outward(grid([fin(*q) for q in F_], "carbon", closed=True, caps=True)), 45)); m.add(facing(grid([[(x + (0 if x > -2.31 else -.001), A_[0] - .009, A_[1] + .0035), (x, A_[0] + .0022, A_[1] - .001), (x, B_[0] + .0022, B_[1])] for x, F, A_, B_, I in F_], "gold"), (-1.8, 9, 1.5)))
    m.add(facing(grid([[(-2.3165, .846 + t * .137, z - .001 + .002 * t) for z in (.803, .830)] for t in (0, 1)], "gold"), (-9, .9, .8)))
    a_ = lambda t: (t / .80) ** 2; rows = []
    for z in np.linspace(0, .806, 9):
        k = a_(z); f, r_ = np.array([-2.345 + .185 * k, .905 - .022 * k]), np.array([-2.600 + .185 * k, .968 + .004 * k]); d = r_ - f; n = np.array([d[1], -d[0]]) / np.hypot(*d); rows.append([(*(f + d * t + n * h), z) for t, h in ((0, 0), (.04, .013), (.25, .018), (.6, .006), (.92, .001), (1, .010), (1, .004), (.92, -.007), (.6, -.013), (.25, -.012), (.04, -.008))])
    m.add(outward(grid(rows, "carbon", closed=True, caps=True)))
    # mirrors on their stalks
    m.add(tube(path((.905, .735, .780), (.900, .790, .795), (.880, .838, .838), (.845, .868, .900), (.810, .882, .960), n=3), list(np.linspace(.017, .012, 13)), "carbon", 8, squash=.7)); m.add(ball((.905, .744, .780), (.034, .012, .024), "carbon", n=7))
    C_ = np.array([.79, .893, 1.035]); r_ = [(-math_pi * 2 * k / 14) for k in range(14)]; lay = lambda k, d, e=0: [tuple(C_ + (d, e + .046 * k * np.sin(t) * (1 if np.sin(t) > 0 else .85), .108 * k * np.cos(t) * (1 if np.cos(t) > 0 else 1.1))) for t in r_]
    m.add(flat(outward(grid([lay(.90, -.060), lay(1, -.052), lay(1.03, -.015), lay(.93, .030), lay(.72, .070, .004), lay(.42, .100, .008), lay(.04, .118, .010)], "carbon", closed=True)), 60)); m.add(facing(grid([lay(.90, -.058), lay(.01, -.058)], "mirror"), (-9, .9, 1)))
    # badge, one long wiper
    p = np.array(deck(1.590, 0)); m.add(facing(grid([[(1.590 + r * np.cos(t), top(1.590 + r * np.cos(t), .75 * r * np.sin(t)) + h, .75 * r * np.sin(t)) for r, h in ((.052, .0015), (.046, .0045), (.001, .0050))] for t in np.linspace(0, np.pi, 13)], "steel"), (1.6, 9, 0)))
    on = lambda pts, h: [np.array([x, top(x, abs(z)) + h, z]) for x, z in pts]; one.add(tube(on(path((1.500, .085), (1.30, -.02), (1.05, -.14), n=3), .016), .0085, "ink", 6)); one.add(tube(on(path((1.330, .02), (1.05, -.14), (.80, -.285), n=4), .007), .0060, "ink", 6)); one.add(ball((1.500, top(1.50, .085) + .010, .085), (.020, .014, .020), "ink", n=6))
    i, d = cabin(top); m.add(i); one.add(d); m.P[:, 2] = np.maximum(m.P[:, 2], 0); return m, fine, one
math_pi = np.pi

def cabin(top):
    m = Mesh()
    for q in LINING: m.add(q)
    base = lin((-.33, .850), (-.2, .842), (0, .818), (.2, .796), (.43, .766), (.6, .742), (.83, .712), (1.05, .690), (1.42, .665))
    rim = path((1.40, 0), (1.35, .26), (1.22, .39), (1.03, .505), (.82, .585), (.62, .640), (.42, .666), (.20, .656), (.0, .625), (-.20, .560), (-.285, .515), (-.315, .40), (-.315, 0), n=3)
    m.add(tub(rim, base, .115)); m.add(facing(grid([[(x, .115, z) for x in (1.4, .5, -.4)] for z in (0, .3, .66)], "dark"), (0, 2, 0)))
    m.add(facing(grid([[(x, y, z) for x, y in ((-.20, .115), (-.28, .60), (-.310, .86), (-.33, 1.02))] for z in (0, .25, .42, .54)], "trim"), (2, .6, .2))) if 0 else m.add(facing(grid([[(x, min(y, top(x, z) - .035), z) for x, y in ((-.20, .115), (-.28, .60), (-.310, .86), (-.33, 1.02))] for z in (0, .25, .42, .50)], "trim"), (2, .6, .2)))
    m.add(dash(lin((0, 1.42), (.26, 1.36), (.40, 1.26), (.52, 1.05)), (0, .14, .28, .40, .50), .72, .730)); m.add(box((-.25, .115, 0), (.70, .33, .075), "trim")); m.add(flat(outward(grid([[(.74, .68, z), (.45, .38, z), (.45, .32, z), (.76, .32, z)] for z in (0, .075)], "dash", closed=True, caps=True)), 30))
    for z in (.10, .20): m.add(tube([(.88, .742, z), (.70, .752, z)], .034, "dash", 12))
    m.add(tube(path((.60, .80, .600), (.42, .995, .470), (.10, 1.035, .440), (-.25, .99, .430), n=3), .015, "cage", 8))
    q = seat(DX, DY, SEAT, "red"); m.add(q); d = driver(DX, DY, -SEAT, "blue")
    return m, d

def wheel(R, w, hi):                                               # about the hub, outer face towards +z: ten slim, dished spokes
    rear = w > .30; n, lip, z = 72 if hi else 28, .2575, w / 2; zr = z - .008; hub = zr - (.066 if rear else .046); m = Mesh()
    m.add(lathe([(lip - .004, zr - .010), (lip + .005, zr + .004), (lip + .016, z), (R - .022, z + .001), (R - .010, z - .008), (R - .003, z - .024), (R, z - .045), (R, -z + .04), (R - .01, -z + .012), (lip, -z)] if hi else [(lip, zr), (R - .02, z), (R, z - .03), (R, -z + .02), (lip, -z)], "tyre", n))
    m.add(lathe([(lip + .003, zr - .004), (lip, zr + .002), (lip - .007, zr + .002), (lip - .012, zr - .004), (lip - .015, zr - .030)] if hi else [(lip + .002, zr), (lip - .012, zr), (lip - .016, zr - .05), (lip - .030, -z + .06)], "rim", n)); m.add(lathe([(lip - .03, -z + .05), (.02, -z + .05)], "dark", n // 2))
    if hi: m.add(lathe([(lip - .015, zr - .030), (lip - .024, zr - .085), (lip - .034, zr - .11), (lip - .038, -z + .05)], "rim", n))
    r1 = lip - .010; rr = np.array([.040, .062, .090, .125, .165, .205, .232, r1] if hi else [.045, .12, .19, r1]); t_ = (rr - .04) / (r1 - .04); face_ = hub + (zr - .006 - hub) * t_ ** 1.7; half = np.interp(t_, [0, .12, .35, .7, .88, 1], [.0145, .0125, .0100, .0098, .0125, .026]); side_ = .016 * np.sin(np.pi * t_) ; deep = np.interp(t_, [0, .3, .8, 1], [.030, .026, .022, .012])
    prof = ((-1, -1, 0), (-1, -.15, 0), (-.80, 0, 0), (-.45, 0, 0), (-.30, 0, -.0035), (.30, 0, -.0035), (.45, 0, 0), (.80, 0, 0), (1, -.15, 0), (1, -1, 0)) if hi else ((-1.1, -1, 0), (-.9, 0, 0), (.9, 0, 0), (1.1, -1, 0))
    for k in range(10):
        a = k * np.pi / 5 + .1; c, s = np.cos(a), np.sin(a); rows = []
        for r, h, e, d, f in zip(rr, half, side_, deep, face_): rows.append([(c * r - s * (e + u * h), s * r + c * (e + u * h), f + v * d + g) for u, v, g in prof])
        m.add(flat(facing(grid(rows, "rim"), (0, 0, 9)), 50))
    m.add(lathe([(.062, hub - .030), (.060, hub - .002), (.054, hub + .003), (.040, hub + .003)] if hi else [(.058, hub - .02), (.052, hub + .003), (.030, hub + .003)], "rim", 40 if hi else 12)); m.add(lathe([(.041, hub), (.040, hub + .012), (.036, hub + .016), (.027, hub + .017), (.026, hub + .034)] if hi else [(.040, hub), (.034, hub + .016), (.026, hub + .034)], "ink", 30 if hi else 12)); m.add(lathe([(.0262, hub + .033), (.024, hub + .037), (.012, hub + .037), (.011, hub + .034), (.0005, hub + .034)] if hi else [(.026, hub + .034), (.0005, hub + .036)], "steel", 24 if hi else 10))
    if hi:
        zb = hub - .020; m.add(brake(zb + .060, R=.198, r=.118, grooves=0)); t0 = np.pi * (not rear)
        m.add(flat(outward(grid([[(q * np.cos(t0 + t), q * np.sin(t0 + t), zb - d) for q, d in ((.106 + g, .100), (.106 + g, .030 + g), (.134, .020 + g), (.186, .020 + g), (.210 - g, .030 + g), (.210 - g, .100))] for t, g in zip((-.50, -.48, -.43, -.22, 0, .22, .43, .48, .50), (.012, .004, 0, 0, 0, 0, 0, .004, .012))], "caliper", closed=True, caps=True))))
    return m

MATS = {**PC_MATS, "paint": dict(c="#123c96", r=.20, m=.35, paint=1), "gold": dict(c="#c9962e", r=.28, m=.45), "gloss": dict(c="#08090b", r=.16, m=.0), "carbon": dict(c="#222327", r=.40, m=.05, carbon=1), "disc": dict(c="#54575c", r=.4, m=.4), "diff": dict(c="#121316", r=.40, m=.05), "black": dict(c="#0e0f11", r=.4, m=.05), "seam": dict(c="#000000", r=.95, m=0), "ink": dict(c="#0c0d0f", r=.4, m=0), "rim": dict(c="#bf9238", r=.30, m=.55), "exh": dict(c="#6a655f", r=.3, m=.7), "can": dict(c="#8b8a88", r=.45, m=.4), "caliper": dict(c="#16171a", r=.35, m=.05), "mirror": dict(c="#aab2ba", r=.05, m=.9), "red2": dict(c="#c8202a", r=.4, m=0), "strap": dict(c="#c4151c", r=.7, m=0), "green": dict(c="#1f8a45", r=.4, m=0), "blue": dict(c="#1c4fb4", r=.35, m=0)}

if __name__ == "__main__":
    build("pc/huayra", "Pagani Huayra R, for a detailed view", dict(L=L, W=W, foot=.70, wsX=1.44 + MOVE, glow=[], mats=MATS), bodywork, canopy, extras, wheel,
        front=FRONT, rear=REAR, hi=(20000, 3000), lo=(5400, 700, 2600), crease=1.7, move=MOVE, clear=True, far=lambda: FAR)
