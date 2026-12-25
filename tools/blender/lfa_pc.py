"""Lexus LFA, for a detailed view: written to js/models/pc/lfa.js.

Fourteen photos of the road car were lined up with each other (wheels, lamp corners, shut lines, badges), which gives the position of each point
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

L, W, MOVE = 4.505, 1.895, -.010                                   # MOVE puts the middle of the car at x = 0
FX, RX, FR, RR = 1.3025, -1.3025, .340, .345                      # axles and tyre radii
FRONT, REAR = (FX, FR, .800, .265), (RX, RR, .790, .305)          # hub x, y, z and tyre width
def line(pts): P = np.array(sorted(pts), float); return lambda q: np.interp(q, P[:, 0], P[:, 1])

# ── lower body: long bonnet between raised wings, waisted doors, wide haunches that start as a blade beside the window, a thin lip at the back ──
XS = [2.185, 2.165, 2.12, 2.04, 1.94, 1.82, 1.68, 1.52, 1.34, 1.14, .92, .68, .40, .10, -.20, -.45, -.62, -.74, -.88, -1.06, -1.26, -1.46, -1.64, -1.80, -1.94, -2.06, -2.15]
A = [0, .15, .28, .42, .56, .69, .80, .89, .955, 1]
NOSE = curve([(0, 0), (.15, .0), (.28, .003), (.42, .010), (.56, .036), (.69, .085), (.80, .143), (.89, .205), (.955, .268), (1, .345)])
NW = [1, .99, .94, .82, .64, .43, .23, .10, 0]
TAIL = curve([(0, 0), (.28, .012), (.42, .032), (.56, .056), (.69, .110), (.80, .190), (.89, .325), (.955, .420), (1, .475)]); TW = {26: 1, 25: .84, 24: .60, 23: .33, 22: .10}
HALF = curve([(2.2, .765), (2.0, .782), (1.85, .828), (1.68, .892), (1.5, .930), (1.32, .944), (1.1, .930), (.8, .902), (.4, .882), (0, .876), (-.4, .884), (-.75, .908), (-1.05, .932), (-1.32, .944), (-1.55, .930), (-1.72, .902), (-1.85, .878), (-2.2, .862)])
LOWZ = curve([(2.2, .80), (1.9, .835), (1.68, .905), (1.5, .935), (1.32, .944), (1.0, .925), (.6, .908), (.2, .905), (-.3, .912), (-.7, .925), (-1.05, .938), (-1.32, .945), (-1.6, .930), (-1.8, .88), (-2.2, .86)])
LINES = [curve(p) for p in (
    [(2.185, .445), (2.172, .520), (2.159, .580), (2.151, .632), (2.138, .665), (2.10, .681), (2.0, .699), (1.88, .724), (1.73, .765), (1.58, .799), (1.44, .824), (1.29, .848), (1.1, .876), (.91, .896), (.7, .905), (-1.5, .925), (-1.75, .945), (-1.9, .952), (-2.0, .940), (-2.08, .922), (-2.15, .902)],
    [(2.185, .445), (2.172, .520), (2.159, .580), (2.151, .632), (2.138, .665), (2.10, .680), (2.0, .698), (1.88, .723), (1.73, .764), (1.58, .798), (1.44, .823), (1.29, .847), (1.1, .875), (.91, .895), (.7, .905), (-1.5, .925), (-1.75, .945), (-1.9, .952), (-2.0, .940), (-2.08, .922), (-2.15, .902)],
    [(2.182, .445), (2.170, .515), (2.157, .575), (2.147, .630), (2.132, .662), (2.09, .676), (2.0, .695), (1.88, .718), (1.73, .759), (1.58, .793), (1.44, .819), (1.29, .843), (1.1, .872), (.91, .893), (.7, .903), (-1.5, .925), (-1.75, .945), (-1.9, .950), (-2.0, .938), (-2.08, .921), (-2.14, .904)],
    [(2.175, .445), (2.160, .505), (2.138, .548), (2.121, .580), (2.110, .618), (2.092, .647), (2.05, .657), (1.98, .669), (1.88, .701), (1.73, .746), (1.58, .782), (1.44, .809), (1.29, .834), (1.1, .866), (.91, .888), (.7, .898), (-1.5, .930), (-1.75, .945), (-1.9, .945), (-2.0, .933), (-2.07, .919), (-2.12, .907)],
    [(2.149, .445), (2.133, .490), (2.105, .535), (2.06, .572), (2.0, .612), (1.93, .650), (1.80, .705), (1.6, .763), (1.45, .798), (1.32, .821), (1.1, .855), (.9, .878), (.7, .884), (-.6, .930), (-.8, 1.005), (-1.05, .995), (-1.3, .972), (-1.5, .960), (-1.75, .942), (-1.95, .925), (-2.095, .909)],
    [(2.100, .445), (2.085, .485), (2.055, .525), (2.01, .562), (1.95, .600), (1.88, .642), (1.75, .702), (1.6, .765), (1.45, .816), (1.32, .844), (1.15, .858), (.95, .866), (.7, .862), (.4, .836), (0, .836), (-.35, .852), (-.60, .878), (-.68, .935), (-.75, 1.000), (-.88, .993), (-1.05, .970), (-1.3, .945), (-1.5, .928), (-1.7, .915), (-1.9, .905), (-2.04, .898)],
    [(2.042, .445), (2.028, .480), (2.0, .520), (1.95, .565), (1.88, .620), (1.80, .672), (1.68, .722), (1.55, .782), (1.45, .826), (1.32, .855), (1.18, .860), (1.0, .852), (.7, .842), (.4, .836), (0, .842), (-.35, .862), (-.60, .885), (-.75, .930), (-.9, .942), (-1.05, .936), (-1.3, .915), (-1.5, .902), (-1.7, .890), (-1.96, .884)],
    [(1.980, .445), (1.965, .478), (1.935, .520), (1.88, .570), (1.80, .624), (1.70, .672), (1.58, .728), (1.45, .782), (1.32, .813), (1.18, .820), (1.0, .812), (.7, .800), (.4, .800), (0, .808), (-.35, .830), (-.6, .850), (-.8, .868), (-1.05, .872), (-1.3, .866), (-1.5, .858), (-1.65, .848), (-1.825, .862)],
    [(1.917, .445), (1.900, .472), (1.86, .512), (1.80, .552), (1.70, .604), (1.58, .660), (1.45, .718), (1.32, .752), (1.18, .760), (1.0, .752), (.7, .742), (.4, .745), (0, .755), (-.35, .776), (-.6, .792), (-.8, .804), (-1.05, .808), (-1.3, .804), (-1.5, .794), (-1.65, .786), (-1.73, .790)],
    [(1.840, .440), (1.820, .462), (1.78, .490), (1.70, .532), (1.58, .592), (1.45, .650), (1.32, .682), (1.18, .690), (1.0, .682), (.7, .672), (.4, .675), (0, .685), (-.35, .704), (-.6, .716), (-.8, .726), (-1.05, .728), (-1.3, .722), (-1.5, .712), (-1.675, .708)])]
DOWN = [0, .08, .22, .42, .66, .88, 1]; KK = len(DOWN)
LOW = curve([(2.2, .160), (1.9, .166), (1.7, .158), (1.62, .154), (.95, .132), (-.9, .126), (-1.65, .115), (-1.85, .155), (-2.15, .220)])
def table(rows): return [curve(list(zip(A_, r))) for r in np.array(rows, float).T]
A_ = [0, .42, .56, .69, .80, .89, .955, 1]                         # below the edge of the lip, step by step: x, then y
END_X = table([(-2.150, -2.136, -2.137, -2.165, -2.165, -2.120, -2.02), (-2.118, -2.104, -2.110, -2.135, -2.140, -2.10, -2.00), (-2.094, -2.082, -2.090, -2.115, -2.120, -2.08, -1.99), (-2.040, -2.036, -2.055, -2.085, -2.090, -2.05, -1.97), (-1.960, -1.962, -2.012, -2.052, -2.048, -2.01, -1.93), (-1.825, -1.836, -1.925, -1.985, -1.982, -1.95, -1.88), (-1.730, -1.750, -1.840, -1.912, -1.912, -1.88, -1.81), (-1.675, -1.690, -1.735, -1.795, -1.805, -1.78, -1.73)])
END_Y = table([(.902, .884, .800, .620, .450, .320, .21), (.907, .889, .800, .620, .450, .320, .21), (.909, .890, .800, .620, .450, .320, .21), (.898, .880, .800, .620, .450, .320, .21), (.884, .866, .795, .620, .450, .320, .20), (.862, .846, .785, .620, .450, .320, .19), (.790, .780, .745, .610, .450, .320, .17), (.708, .700, .675, .590, .450, .310, .14)])
TIP_X = table([(2.185, 2.182, 2.160, 2.150, 2.175, 2.180, 2.160), (2.175, 2.170, 2.145, 2.135, 2.165, 2.170, 2.150), (2.149, 2.146, 2.125, 2.118, 2.150, 2.155, 2.135), (2.100, 2.094, 2.075, 2.075, 2.120, 2.125, 2.105), (2.042, 2.037, 2.022, 2.022, 2.070, 2.074, 2.052), (1.980, 1.976, 1.962, 1.956, 2.005, 2.010, 1.985), (1.917, 1.914, 1.900, 1.892, 1.932, 1.938, 1.915), (1.840, 1.838, 1.832, 1.826, 1.826, 1.826, 1.82)])
TIP_Y = [.445, .410, .310, .226, .198, .172, .160]
def btop(i, j):
    a = A[j]; x = XS[i] - (NOSE(a) * NW[i] if i < 9 else 0) + (TAIL(a) * TW[i] if i in TW else 0); return x, float(LINES[j](x)), a * HALF(x)
def bskirt(i, j, k):
    x, y, z = btop(i, j); d = DOWN[k]; I, J = len(XS) - 1, len(A) - 1; a = A[j]; q = float(np.clip((a - .80) / .20, 0, 1)); side_ = [0, .40, .78, 1, 1, .98, .95][k]
    if i == I: t = [0, .15, .6, 1, 1, 1, 1][k]; return float(END_X[k](a)), float(END_Y[k](a)), z + (a * .866 + .010 * q - z) * t
    if i == 0: t = [0, .1, .3, .55, 1, 1, .9][k]; qq = q * q * (3 - 2 * q); return float(TIP_X[k](a)), TIP_Y[k] * (1 - qq) + (y + (float(LOW(x)) - y) * d) * qq, z + (a * (.835 + .020 * q) - z) * t
    if I - 4 < i < I: x += float(END_X[k](a) - END_X[0](a)) * {1: .82, 2: .52, 3: .22}[I - i] * q
    if i < 6: x += float(TIP_X[k](a) - TIP_X[0](a)) * [1, .92, .74, .48, .22, .07][i]
    if i < 9 and x > 1.62: z += [0, 0, 0, -.004, -.006, .004, .006][k] * float(np.clip((x - 1.62) / .14, 0, 1)) * float(np.clip((a - .8) / .1, 0, 1))
    return x, y + (float(LOW(x)) - y) * d, z + (float(LOWZ(x)) - z) * side_

# ── canopy: the windscreen, a roof that runs down to the tail with the rear window in it ──
CX = [-.020, -.20, -.44, -.70, -.93, -1.16, -1.38, -1.60, -1.80]
CA = [0, .3, .6, .83, 1]
SWEEP = [-.035, -.02, 0, 0, 0, 0, 0, .02, .05]                    # rows bend: the top of the windscreen is an arc
CHALF = curve([(0, .552), (-.2, .550), (-.45, .535), (-.7, .518), (-.93, .500), (-1.2, .490), (-1.5, .488), (-1.8, .490)])
CY = curve([(-.02, 1.182), (-.12, 1.198), (-.2, 1.206), (-.33, 1.212), (-.46, 1.213), (-.59, 1.209), (-.71, 1.198), (-.84, 1.180), (-.93, 1.162), (-1.05, 1.132), (-1.16, 1.103), (-1.38, 1.053), (-1.6, 1.002), (-1.80, .952)])
EDGE = curve([(0, .034), (-.3, .052), (-.7, .060), (-.93, .048), (-1.3, .034), (-1.8, .012)])                # how far the roof falls towards its edge
ROUND = curve([(0, 0), (.3, .04), (.6, .18), (.83, .47), (1, 1)])
BASE = [curve([(0, .945), (.3, .928), (.6, .850), (.83, .752), (1, .690)]), curve([(0, .872), (.6, .870), (1, .866)]), curve([(0, 0), (.3, .22), (.6, .45), (.83, .610), (1, .683)])]
FOOT = [.690, .40, .08, -.28, -.60, -.86, -1.18, -1.50, -1.80]
SIDEB = curve([(.70, .683), (.4, .690), (.1, .690), (-.3, .700), (-.6, .692), (-.86, .632), (-1.18, .575), (-1.5, .530), (-1.80, .500)])
SIDEY = curve([(.70, .866), (.5, .842), (.25, .835), (-.1, .842), (-.43, .866), (-.62, .880), (-.86, .955), (-1.18, .972), (-1.5, .956), (-1.80, .932)])
def ctop(i, j): a = CA[j]; x = CX[i] + a * a * SWEEP[i]; return x, CY(x if i < 6 else CX[i]) - ROUND(a) * EDGE(CX[i]), a * CHALF(x)
def cskirt(i, j, k):
    x, y, z = ctop(i, j); t = [0, .1, .4, .7, 1][k]; a = CA[j]; I = len(CX) - 1
    if i == I: return x - .012 * t, y - .05 * t, z * (1 + .02 * t)
    if i == 0 and j < len(CA) - 1: bx, by, bz = (f(a) for f in BASE); b = .022
    else: bx = FOOT[i]; by, bz = SIDEY(bx), SIDEB(bx); b = curve([(.70, .020), (.4, .026), (-.2, .026), (-.6, .020), (-.9, .008), (-1.33, 0)])(bx)
    s = np.sin(np.pi * t); n = np.array([(bx - x) * (i == 0), bz - z]); n = n / max(np.hypot(*n), 1e-6); return x + (bx - x) * t + n[0] * b * s * .5, y + (by - y) * t + b * s * .6, z + (bz - z) * t + n[1] * b * s

# ── outlines: side view (x, y), from above (x, z), from the front or back (z, y); a point given twice is a sharp corner ──
sharp = lambda *p: [q for q in p for _ in (0, 1)]
WELLF = smooth_loop([(.918, .0), (.918, .0), (.910, .18), (.906, .30), (.912, .41), (.936, .492), (.980, .562), (1.038, .626), (1.106, .672), (1.180, .700), (1.290, .710), (1.400, .690), (1.486, .650), (1.552, .608), (1.602, .558), (1.640, .485), (1.660, .400), (1.665, .30), (1.655, .18), (1.645, .0), (1.645, .0)], 4)
WELLR = smooth_loop([(-1.625, .0), (-1.625, .0), (-1.640, .17), (-1.663, .25), (-1.667, .341), (-1.650, .444), (-1.615, .524), (-1.565, .587), (-1.495, .643), (-1.412, .679), (-1.300, .698), (-1.200, .688), (-1.110, .655), (-1.030, .604), (-.970, .530), (-.930, .435), (-.914, .334), (-.915, .20), (-.920, .0), (-.920, .0)], 4)
LAMP = smooth_loop([(.680, .748), (.680, .748), (.640, .722), (.575, .690), (.514, .656), (.450, .614), (.396, .580), (.396, .580), (.498, .574), (.588, .586), (.677, .598), (.753, .596), (.753, .596), (.758, .614), (.738, .664), (.703, .720)], 4)      # from the front
BONNET = [(2.127, -.05), (2.1263, .08), (2.1259, .159), (2.1192, .225), (2.1026, .27), (2.0833, .30), (2.0597, .33), (2.0336, .36), (2.0162, .381), (2.0162, .381), (1.933, .421), (1.797, .469), (1.598, .514), (1.318, .567), (1.108, .599), (.877, .632), (.74, .665)]
VENT = smooth_loop(sharp((1.126, .375), (1.163, .256), (1.401, .229), (1.322, .329)), 4)
GRILLE = smooth_loop([(0, .394), (.25, .392), (.395, .384), (.415, .372), (.455, .295), (.496, .212), (.492, .196), (.40, .190), (0, .186), (-.4, .190), (-.4, .39)], 4)
INTAKE = smooth_loop([(.584, .432), (.584, .432), (.68, .462), (.782, .492), (.782, .492), (.772, .36), (.756, .236), (.744, .226), (.66, .322)], 4)
SCOOP = smooth_loop([(-1.020, .916), (-1.020, .916), (-.967, .953), (-.876, .980), (-.745, .994), (-.745, .994), (-.735, .945), (-.735, .902), (-.735, .902), (-.858, .884), (-.95, .888)], 4)
SCOOPL = [(-.785, .560), (-.763, .495), (-.699, .422), (-.635, .356), (-.562, .297), (-.490, .241), (-.417, .197), (-.306, .165), (-.178, .150)]
DOORL = [(-.785, .560), (-.745, .560), (-.66, .510), (-.56, .430), (-.42, .345), (-.25, .270), (0, .205), (.25, .160)]
BAY = smooth_loop([SCOOPL[0]] + [SCOOPL[0]] + SCOOPL[1:] + [(.25, .150), (.25, .150)] + DOORL[::-1][1:-1], 3)
DOOR = smooth_loop([(-.710, .900), (-.722, .865), (-.724, .82), (-.708, .731), (-.673, .641), (-.637, .549), (-.565, .435), (-.492, .35), (-.419, .294), (-.345, .257), (-.271, .239), (-.123, .225), (.1, .213), (.42, .207), (.535, .206), (.535, .206), (.555, .277), (.578, .382), (.5875, .516), (.5885, .621), (.574, .722), (.549, .813), (.510, .875)], 3, False)
TAILS = smooth_loop([(-1.627, .842), (-1.627, .842), (-1.715, .792), (-1.818, .764), (-1.885, .748), (-1.885, .748), (-2.3, .748), (-2.3, .748), (-2.3, .884), (-2.3, .884), (-2.10, .884), (-2.035, .876), (-1.96, .863), (-1.83, .846)], 4)
MESH = smooth_loop([(.432, .90), (.432, .90), (.440, .853), (.466, .783), (.508, .699), (.571, .591), (.617, .512), (.669, .477), (.726, .458), (.800, .445), (.822, .452), (.828, .475), (.822, .60), (.812, .735), (.80, .90), (.80, .90)], 4)
MARK = smooth_loop([(1.668, .552), (1.675, .555), (1.75, .543), (1.812, .529), (1.823, .523), (1.830, .510), (1.823, .505), (1.78, .511), (1.72, .519), (1.685, .532)], 4)
PLATE = smooth_loop(sharp((-.300, .783), (.300, .783), (.322, .575), (-.322, .575)), 3)
DIFF = smooth_loop([(0, .452), (.20, .450), (.30, .425), (.45, .402), (.62, .392), (.691, .380), (.735, .315), (.769, .250), (.800, .185), (.835, .12), (.86, .05), (.86, .05), (-.2, .05), (-.2, .05), (-.2, .452)], 4)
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
        h = b.cut(lambda P: np.maximum(side(poly)(P), .80 - P[:, 2]), size=size); E = b.rim(h); rest = b.T[~h]; have = {(int(t[(i + 1) % 3]), int(t[i])) for t in rest for i in range(3)}; b.drop(h); E = np.array([e for e in E if e in have])
        a, c = b.P[E[:, 0]], b.P[E[:, 1]]; k = len(a); q = np.arange(k); inn = np.array([0, 0, -depth]); b.add(Mesh(np.vstack([a, c, a + inn, c + inn]), None, np.vstack([np.c_[q, q + k, q + 2 * k], np.c_[q + k, q + 3 * k, q + 2 * k]]), "black"))
TOPX, TOPZ, SIDEV = [0, 2], [2, 0], [0, 1]
dist = lambda pts, P, uv: abs(polyline(P[:, uv], np.array(pts, float)))
def dent(b, h, shift, wall, floor=None):
    top = b.take(h); n0 = len(b.P); b.pocket(h, shift, wall, floor, soft=False); k = len(top.P); still = np.linalg.norm(b.P[n0:n0 + k] - top.P, axis=1) < 9e-4; b.P[n0:n0 + k][still] = top.P[still]; w = np.arange(len(b.P)) >= n0 + k; m_ = len(b.P) - n0 - k; q = m_ // 4; W = b.P[n0 + k:].reshape(4, q, 3); near = np.linalg.norm(W[2:] - W[:2], axis=2) < 9e-4; W[2:][near] = W[:2][near]; b.P[n0 + k:] = W.reshape(-1, 3); b.N[n0:n0 + k][still] = top.N[still]
    a, c, d = (b.P[b.T[:, q]] for q in range(3)); thin = np.linalg.norm(np.cross(c - a, d - a), axis=1) < 1e-9; b.drop((b.S == wall) & thin); return b
step = lambda t: (lambda q: q * q * (3 - 2 * q))(np.clip(t, 0, 1))
def bodywork():
    b = shell(*cage(len(XS) - 1, len(A) - 1, KK - 1, btop, bskirt), 2, "paint"); clean = Mesh(b.P, b.N, b.T, b.S, b.U)
    wells(b); up = lambda P: P[:, 1] > .52; flank = lambda P: P[:, 2] > .6; nose = lambda poly, r=0., x=1.55: lambda P: np.maximum(sdf(poly, P[:, 2], P[:, 1]) - r, x - P[:, 0])
    # lamps, grille, side intakes
    h = b.cut(nose(LAMP, .004), "gloss", size=.014); h = b.cut(nose(LAMP), "lampbox", size=.014); cover = b.take(h); cover.S[:] = "cover"; b.pocket(h, move(-.080, -.012, -.010), "black", "housing")
    h = b.cut(nose(GRILLE, 0, 1.9), "x", size=.016); b.pocket(h, move(-.060, .004, 0), "black", "mesh", soft=False)
    h = b.cut(nose(INTAKE, 0, 1.7), "x", size=.014); b.pocket(h, lambda P, N: np.c_[-.010 - .075 * np.clip((.80 - P[:, 2]) / .2, 0, 1), 0 * P[:, 0], -.020 + 0 * P[:, 0]], "black", "mesh", soft=False)
    seam(b, BONNET[9:], TOPX, .0022, "seam", up, .014, ["paint"]); seam(b, BONNET[:9], TOPX, .0055, "dark", up, .014, ["paint"])
    h = b.cut(lambda P: np.maximum(sdf(VENT, P[:, 0], P[:, 2]), .6 - P[:, 1]), "x", size=.014); b.pocket(h, lambda P, N: np.c_[0 * P[:, 0], -.004 - .055 * np.clip((P[:, 0] - 1.12) / .20, 0, 1), 0 * P[:, 0]], "black", "dark", soft=False)
    # doors: the panel turns inwards towards the inlet in front of the rear wheel
    def hollow(P, N): a, c = dist(DOORL, P, SIDEV), dist(SCOOPL, P, SIDEV); return np.c_[0 * P[:, 0], 0 * P[:, 0], -.110 * step(a / (a + c + 1e-6)) * step((.02 - P[:, 0]) / .70)]
    h = b.cut(lambda P: np.maximum(sdf(BAY, P[:, 0], P[:, 1]), .6 - P[:, 2]), "x", size=.014); dent(b, h, hollow, "wall", "door"); w = b.S == "wall"; b.S[w] = np.where(b.mid()[w][:, 0] < -.45, "dark", "paint"); b.cut(lambda P: np.maximum.reduce([dist(SCOOPL, P, SIDEV) - .070 * np.sqrt(np.clip(1 - ((P[:, 0] + .605) / .165) ** 2, 0, 1)), P[:, 0] + .44, .6 - P[:, 2]]), "dark", ["door"], .012); b.S[b.S == "door"] = "paint"
    seam(b, [(.548, .206), (.75, .203), (.95, .200)], SIDEV, .0014, "seam", flank, .012, ["paint"]); seam(b, DOOR, SIDEV, .0022, "seam", flank, .014, ["paint"])
    h = b.cut(lambda P: np.maximum(sdf(SCOOP, P[:, 0], P[:, 1]), .5 - P[:, 2]), "x", size=.012); dent(b, h, lambda P, N: np.c_[0 * P[:, 0], 0 * P[:, 0], -.085 * step((-.740 - P[:, 0]) / .13)], "scoop", "bowl"); w = np.isin(b.S, ["scoop", "bowl"]); m_ = b.mid()[w]; b.S[w] = np.where(m_[:, 0] + .10 * (m_[:, 1] - .93) < -.945, "dark", "paint"); b.cut(lambda P: np.maximum.reduce([sdf(SCOOP, P[:, 0], P[:, 1]) + .001, P[:, 0] + .10 * (P[:, 1] - .93) + .945, .5 - P[:, 2]]), "dark", ["paint", "dark"], .008)
    # tail: lamps that run round the corner, tall grilles below them, plate recess, black diffuser
    rear = lambda poly, x=-1.7, r=0.: lambda P: np.maximum(sdf(poly, P[:, 2], P[:, 1]) - r, P[:, 0] - x)
    lamp = lambda P: np.maximum.reduce([sdf(TAILS, P[:, 0], P[:, 1]), .436 + (.864 - P[:, 1]) * .28 - P[:, 2], P[:, 0] + 1.55])
    h = b.cut(lamp, "gloss", size=.012); h = b.cut(lambda P: lamp(P) + .009, "tail", ["gloss"], .012); b.cut(lambda P: np.maximum.reduce([P[:, 1] - .792, .585 - P[:, 2] + 0 * P[:, 0]]), "smoke", ["tail"]); h = b.cut(lambda P: np.maximum.reduce([rear(MESH, -1.80)(P), P[:, 1] - .752]), "x", ["paint"], .014) & (b.S == "x"); b.pocket(h, move(.036, 0, -.012), "black", "mesh")
    h = b.cut(rear(PLATE, -2.0), "x", size=.018); b.pocket(h, lambda P, N: np.c_[.050 * np.clip((.785 - P[:, 1]) / .10, .02, 1), 0 * P[:, 0], 0 * P[:, 0]], "paint", "paint", soft=False)
    h = b.cut(rear(DIFF, -1.72, .010), "black", ["paint"], .016); h = b.cut(rear(DIFF, -1.72), "gone", size=.016); b.drop(h)
    h = b.cut(lambda P: np.maximum.reduce([abs(P[:, 1] - .878 - .010 * (P[:, 2] / .24) ** 2) - .0050, P[:, 2] - .237, P[:, 0] + 2.0]), "tail2", size=.012)
    b.cut(lambda P: np.maximum(sdf(MARK, P[:, 0], P[:, 1]), .7 - P[:, 2]), "amber", ["paint"], .010)
    seam(b, [(-1.874, .618), (-1.74, .600), (-1.605, .584)], SIDEV, .0022, "seam", flank, .014, ["paint"]); seam(b, [(-.985, .554), (-.80, .549), (-.643, .544)], SIDEV, .0022, "seam", flank, .014, ["paint"]); seam(b, [(1.570, .606), (1.70, .605), (1.85, .603)], SIDEV, .0022, "seam", flank, .014, ["paint"])
    h = b.cut(lambda P: np.maximum.reduce([-1.72 + .06 * (P[:, 2] / .46) ** 2 - P[:, 0], P[:, 0] - SCREEN(P[:, 2]) + .010, P[:, 2] - SIDEB(P[:, 0]) + .022, .5 - P[:, 1]]), "gone", size=.03); b.drop(h)      # open under the glass
    b.cut(lambda P: np.maximum.reduce([-.70 - P[:, 0], P[:, 0] - .66, P[:, 2] - SIDEB(P[:, 0]) + .003, .5 - P[:, 1], .5 - P[:, 2]]), "trim", ["paint"], .03)
    return b.clean(), cover, clean

SCREEN = curve([(0, .945), (.22, .928), (.45, .850), (.610, .752), (.690, .680)])                    # foot of the windscreen
PILLAR = line([(1.163, .522), (1.10, .560), (1.0, .617), (.93, .648), (.905, .650), (.885, .650)])
GLASS = smooth_loop([(-.945, 0), (-.943, .22), (-.930, .42), (-.918, .462), (-.918, .462), (-1.21, .468), (-1.47, .470), (-1.745, .464), (-1.745, .464), (-1.785, .35), (-1.805, .18), (-1.812, 0), (-1.805, -.18), (-1.745, -.464), (-.918, -.462), (-.943, -.2)], 4)
SIDEW = smooth_loop([(.540, .845), (.540, .845), (.396, .925), (.245, .993), (.091, 1.055), (-.06, 1.100), (-.25, 1.132), (-.444, 1.142), (-.596, 1.130), (-.744, 1.108), (-.90, 1.075), (-1.08, 1.030), (-1.262, .984), (-1.262, .984), (-1.0, .990), (-.75, .985), (-.70, .90), (-.655, .878), (-.43, .868), (-.094, .848), (.248, .838)], 4)
FAR = None; LINING = []; DX, DY, SEAT = -.34, -.030, .36
def canopy():
    c = shell(*cage(len(CX) - 1, len(CA) - 1, 4, ctop, cskirt), 2, "paint"); smooth = Mesh(c.P, c.N, c.T, c.S, c.U)
    top_ = lambda P: -.022 - .24 * P[:, 2] ** 2 - P[:, 0]; head = lambda P: np.maximum.reduce([top_(P), P[:, 2] - PILLAR(P[:, 1])]); c.cut(head, "gloss", size=.025); c.cut(lambda P: np.maximum.reduce([head(P) + .014, P[:, 0] - SCREEN(P[:, 2]) + .020]), "window", size=.03)
    sw = lambda P: np.maximum(sdf(SIDEW, P[:, 0], P[:, 1]), .40 - P[:, 2]); c.cut(sw, "gloss", ["paint"], .020); post = lambda P: abs(P[:, 0] + .698 + .33 * (P[:, 1] - .985)) - .020; tri = lambda P: abs(P[:, 0] - .235 + .30 * (P[:, 1] - .93)) - .010
    c.cut(lambda P: np.maximum.reduce([sw(P) + .012, -post(P), -tri(P)]), "window", ["gloss"], .012)
    gl = lambda P: np.where((P[:, 1] > .90) & (P[:, 0] < -.8), sdf(GLASS, P[:, 0], P[:, 2]), 9.); c.cut(gl, "gloss", size=.022); c.cut(lambda P: gl(P) + .016, "window", size=.022)
    LINING[:] = [lining(c, lambda p: (p[:, 0] > -1.02) & (p[:, 1] > .80))]
    return c.clean(), smooth

def cabin(top):
    m = Mesh()
    for q in LINING: m.add(q)
    rim = path((.90, 0), (.87, .22), (.79, .42), (.70, .58), (.55, .655), (.2, .665), (-.3, .675), (-.62, .66), (-.86, .59), (-1.2, .53), (-1.55, .49), n=4)
    m.add(tub(rim, lambda x: float(SIDEY(min(x, .65))) - .030)); m.add(facing(grid([[(x, float(SIDEY(x)) + dy, float(SIDEB(x)) - dz) for dy, dz in ((-.05, .085), (.002, .036), (.014, .018))] for x in (.62, .45, .25, .05, -.15, -.35, -.55, -.75)], "trim"), (-.2, 2, 0)))
    m.add(facing(grid([[(x, y, z) for x, y in ((.90, .16), (.1, .16), (-.72, .16))] for z in (0, .3, .66)], "dark"), (0, 2, 0))); m.add(facing(grid([[(x, y, z) for x, y in ((-.70, .16), (-.76, .55), (-.84, .84), (-1.2, .83), (-1.70, .82))] for z in (0, .2, .4, .52)], "trim"), (.4, 1.8, 0)))
    m.add(dash(SCREEN, (0, .15, .3, .42, .54, .62), .73 + DX, .800)); m.add(box((-.62, .16, 0), (.40, .44, .115), "dash")); m.add(tube([(-.02, .43, .0), (-.01, .50, .0)], .012, "steel", 8))
    q = seat(DX, DY, SEAT, False); q.S[q.S == "seat"] = "hide"; m.add(q)
    return m, driver(DX, DY, -SEAT, "red").add(wiper(top, path((.905, -.05), (.84, .16), (.76, .30)), path((.900, .10), (.80, .26), (.66, .44))))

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

def extras(clean, roof):
    ray = finder(clean, roof, flipz(clean), flipz(roof)); body = finder(clean); top = lambda x, z: ray((x, 3, max(abs(z), .002)), (0, -1, 0))[1]; low = lambda x, z: body((x, 3, max(z, .002)), (0, -1, 0))[1]; m, fine, one = Mesh(), Mesh(), Mesh()
    hit = lambda o, d: ray(tuple(o), tuple(d)); out = lambda x, y: ray((x, y, 3), (0, 0, -1))[2]
    m.add(facing(grid([[(x, y, z) for x, y in ((q, .172), (.3, .120), (-1.60, .130), (-1.80, .22))] for z, q in ((0, 2.12), (.4, 2.10), (.7, 1.98), (.80, 1.70))], "dark"), (0, -9, 0)))
    # inside the wheel openings
    for poly, zi in ((WELLF, .52), (WELLR, .50)):
        cx = FX if poly is WELLF else RX; arc = [(x + .012 * np.sign(x - cx), max(y, float(LOW(x)) + .012) + (.010 if y > .3 else 0)) for x, y in poly]; rows = [[(x, min(y, float(low(x, z)) - .016), z) for x, y in arc] for z in (.90, .80, .70, .60, zi)]; m.add(grid(rows, "dark")); m.add(grid([[(x, min(y, float(LOW(x)) + .012), zi) for x, y, _ in rows[-1]], rows[-1]], "dark"))
    back_ = lambda y, z: body((-4, y, max(z, .002)), (1, 0, 0))[0]; sec = lambda q, y: np.c_[q[:, 0], np.full(len(q), y), q[:, 1]]
    # black splitter under the lip, black strip under the sill
    e = path((2.180, 0), (2.176, .20), (2.160, .40), (2.142, .475), n=6); m.add(outward(grid([[(x + d, y, z) for d, y in ((-.05, .178), (.004, .178), (.012, .170), (.012, .160), (.002, .154), (-.05, .152))] for x, z in e], "black", closed=True, caps=True)))
    s = path((.915, .915), (.5, .902), (0, .898), (-.5, .905), (-.912, .920), n=4); m.add(outward(grid(np.stack([sec(s * [1, .93], .140), sec(s + [0, .002], .134), sec(s + [0, .004], .112), sec(s * [1, .93], .106)], 1), "black", closed=True, caps=True)))
    # diffuser: black tray that comes out from under the body, three exhausts in a dark shield, upright fins
    def edgey(z): return float(np.interp(z, [0, .20, .30, .45, .62, .691, .735, .769, .80], [.452, .450, .425, .402, .392, .380, .315, .250, .185]))
    zs = (0, .10, .20, .30, .45, .60, .69, .735, .765); P = [(back_(edgey(z) + .008, z), edgey(z), z) for z in zs]; bot = lambda z: float(np.interp(z, [0, .3, .6, .765], [.235, .225, .205, .195]))
    m.add(facing(grid([[(x + .012, y + .012, z), (x + .05, y - .02, z), (x + .10, .5 * (y + bot(z)), z), (x + .085, bot(z) + .02, z)] for x, y, z in P], "dark"), (-9, .1, 0))); m.add(outward(grid([[(x + .20, bot(z) + .016, z), (x + .055, bot(z) + .018, z), (x + .045, bot(z) + .006, z), (x + .055, bot(z) - .004, z), (x + .45, .135, z)] for x, y, z in P], "black", closed=True, caps=True)))
    for z in (.52,): x = back_(edgey(z) + .008, z); m.add(outward(prism([(x + .03, edgey(z) - .01), (x + .035, bot(z) - .015), (x + .30, .13), (x + .30, .28)], lambda u, v, w: (u, v, z + w), "black", .008)))
    m.add(facing(grid([[(back_(edgey(z) + .008, z) + .035 + .30 * (edgey(z) - y), y, z) for y in (edgey(z) - .012, bot(z) + .045)] for z in (.30, .36, .42)], "steel2"), (-9, .3, .3)))
    slot = smooth_loop([(-.140, .412), (-.118, .446), (0, .450), (.118, .446), (.140, .412), (.128, .350), (.066, .268), (0, .232), (-.066, .268), (-.128, .350)], 3); slot = [tuple(p) for p in slot]; m.add(facing(grid([[(x, .36 + (y - .36) * q, z * q) for z, y in slot + slot[:1]] for q, x in ((1.0, -2.06), (1.0, -2.148), (.97, -2.152), (.01, -2.146))], "black"), (-9, .36, 0)))
    for y, z in ((.382, .064), (.296, 0)):
        t = np.linspace(-np.pi / 2, np.pi / 2, 17) if z == 0 else np.linspace(-np.pi / 2, 1.5 * np.pi, 31); ring = lambda d, r: [(d, y + r * np.sin(q), z + r * np.cos(q)) for q in t]
        m.add(facing(grid([ring(-2.145, .0455), ring(-2.172, .0455), ring(-2.175, .043), ring(-2.172, .0405)], "exh"), (-9, y, z))); m.add(facing(grid([ring(-2.172, .0405), ring(-2.12, .0405), ring(-2.119, .001)], "dark"), (-9, y, z)))
    # bars across the tall rear grilles
    zin = line([(.853, .439), (.783, .468), (.699, .509), (.591, .571), (.512, .617), (.477, .669), (.458, .726)])
    for k in range(8):
        y = .722 - .031 * k; z0 = float(zin(y)) + .030; zz = np.linspace(z0, .788, 25); pts = []
        for i, z in enumerate(zz): f = body((-4, y, z), (1, 0, 0)); pts.append((f[0], z))
        x0 = np.array([p[0] for p in pts]); x0 = x0 + .033; wav = .0055 * np.where(np.arange(25) // 2 % 2 == k % 2, 1, -1)
        fine.add(facing(grid([[(x - .014, y + w + .0045, z), (x - .018, y + w, z), (x - .014, y + w - .0045, z)] for x, z, w in zip(x0, zz, wav)], "gloss"), (-9, y, .6)))
    # inside the tail lamps' glass: nothing; plate, badges, script
    m.add(outward(prism([(-2.118, .612), (-2.126, .612), (-2.142, .752), (-2.134, .752)], lambda u, v, w: (u, v, w), "black", .165))); words(one, None, "LFA", "white", (-2.1375, .682, 0), (0, 0, 1), (-.016, .140, 0), .075, 1.35, bold=.03)
    def badge(at, right, up_, h):                                  # an oval ring with the bent L inside
        at, right, up_ = np.array(at, float), np.array(right, float), unit(np.array([up_], float))[0]; way = np.cross(right, up_); put = lambda u, v, d: at + right * u * h + up_ * v * h + way * d; t = np.linspace(0, 2 * np.pi, 41); see = tuple(at + 5 * way)
        ring = lambda q, d, k=.76: [put(q * np.cos(a), q * k * np.sin(a), d) for a in t]
        one.add(facing(grid([ring(.97, .003), ring(.001, .003)], "ink"), see)); one.add(facing(grid([ring(1.0, -.004), ring(.99, .006), ring(.93, .009), ring(.87, .006), ring(.86, .002)], "steel"), see))
        for a, b_, w0, w1 in (((.30, .60), (-.36, -.30), .070, .085), ((-.42, -.31), (.74, -.31), .085, .075)):
            a, b_ = np.array(a), np.array(b_); d = (b_ - a) / np.hypot(*(b_ - a)); n = np.array([-d[1], d[0]]); q = [a - n * w0, b_ - n * w1, b_ + n * w1, a + n * w0]; one.add(facing(grid([[put(*q[0], .007), put(*q[1], .007)], [put(*q[3], .007), put(*q[2], .007)]], "steel"), see))
    badge((float(body((4, .567, .002), (-1, 0, 0))[0]) + .001, .567, 0), (0, 0, -1), (-.24, 1, 0), .068); badge((-2.139, .831, 0), (0, 0, 1), (.0, 1, 0), .050)
    words(one, hit, "LFA", "steel2", (-2.4, .690, .395), (0, 0, 1), (0, 1, 0), .028, 1.8, (1, 0, 0), bold=.03, lift=.004)
    for d in (1, -1): w = (0, 0, -d); r = (d, 0, 0); words(one, hit, (np.array([(-.8, .55), (.8, .55), (.8, .25), (-.45, .25), (-.8, .25), (-.45, -.55), (-.1, .02), (.45, .02), (.45, -.24), (-.1, -.24), (-.1, .25)], float), np.array([(0, 3, 1), (0, 4, 3), (1, 3, 2), (4, 5, 3), (3, 5, 9), (3, 9, 10), (6, 9, 8), (6, 8, 7)])), "steel2", (.792, .691, 1.2 * d), (-1, 0, 0) if d > 0 else (1, 0, 0), (0, 1, 0), .024, 1, w, lift=.003)
    # fuel flap, on the left side only
    lo_ = np.array(smooth_loop([(-1.065, .845), (-1.05, .868), (-.98, .872), (-.90, .868), (-.878, .845), (-.868, .79), (-.862, .735), (-.880, .715), (-.95, .711), (-1.03, .715), (-1.055, .735), (-1.065, .79)], 3)); c0 = lo_.mean(0); fr = [[] for _ in range(len(lo_) + 1)]
    for i in range(len(lo_) + 1):
        for q in (1, .966): x, y = c0 + (lo_[i % len(lo_)] - c0) * q; p = ray((x, y, -3), (0, 0, 1)); fr[i].append((x, y, p[2] - .0025))
    one.add(facing(grid(fr, "seam"), (-1, .8, -9)))
    # mirrors
    mir = lambda x, q: [(x + .0 * t, .926 + (.066 if np.sin(t) > 0 else .058) * q * np.sign(np.sin(t)) * abs(np.sin(t)) ** .75, .898 + .100 * q * np.sign(np.cos(t)) * abs(np.cos(t)) ** .75) for t in np.linspace(0, 2 * np.pi, 28, endpoint=False)]
    m.add(outward(grid([mir(.232, .10), mir(.226, .40), mir(.205, .68), mir(.165, .90), mir(.115, 1.0), mir(.060, .99), mir(.045, .95)], "paint", closed=True, caps=True))); m.add(facing(grid([[(.0435, y, z) for _, y, z in mir(0, .86) + mir(0, .86)[:1]], [(.0435, .926, .898)] * 29], "mirror"), (-9, .92, .9)))
    m.add(outward(grid([[(x + a * w, y + b * .012, z) for a, b in ((1, 0), (.5, 1), (-.5, 1), (-1, 0), (-.5, -1), (.5, -1))] for x, y, z, w in ((.245, .838, .680, .062), (.225, .856, .740, .052), (.195, .876, .805, .046), (.170, .895, .870, .044))], "paint", closed=True, caps=True)))
    # inside the front lamps: a projector in a bright barrel, a stepped row of small lights towards the middle
    face_ = lambda y, z: body((4, y, z), (-1, 0, 0))[0]; look = (1, .02, .18)
    c = np.array([face_(.655, .655) - .062, .655, .655]); fine.add(beam(c, look, .040)); fine.add(collar(c, look, .040)); fine.add(outward(tube([c - .03 * np.array([1, .02, .18]), c + .004 * np.array([1, .02, .18])], [.054, .051], "gloss", 24)))
    for z, y0, y1 in ((.588, .602, .672), (.550, .598, .656), (.513, .595, .640), (.478, .592, .622)):      # upright bright reflectors
        rows = []
        for t in np.linspace(-1, 1, 7): zz = z + .0175 * t; x = face_(.5 * (y0 + y1), z) - .062 + .030 * t * t; rows.append([(x + .02, y0 - .004, zz), (x, y0 + .003, zz), (x - .004, .5 * (y0 + y1), zz), (x - .012, y1, zz)])
        fine.add(facing(grid(rows, "steel"), (9, 1, z)))
    inside, his = cabin(top); fine.add(inside); one.add(his)
    global FAR; FAR = Mesh(); loop = np.array(LAMP)[::3]; cz, cy = loop.mean(0)
    FAR.add(facing(grid([[(face_(cy + (y - cy) * q, cz + (z - cz) * q) - .030, cy + (y - cy) * q, cz + (z - cz) * q) for z, y in list(loop) + [loop[0]]] for q in (.97, .02)], "housing"), (9, .6, .6)))
    x = face_(.655, .655) - .012; FAR.add(facing(grid([[(x, .655 + q * np.sin(t), .655 + q * np.cos(t)) for t in np.linspace(0, 2 * np.pi, 13)] for q in (.036, .0005)], "lens"), (9, .655, .655)))
    m.P[:, 2] = np.maximum(m.P[:, 2], 0); return m, fine, one

def wheel(R, w, hi):                                               # about the hub, outer face towards +z: five spokes, each forks into two on its way out
    n, lip, z = 72 if hi else 28, .262, w / 2; back = z - .026; m = Mesh()
    m.add(lathe([(lip - .004, z - .014), (lip + .008, z - .003), (R - .026, z), (R - .012, z - .008), (R - .003, z - .024), (R, z - .05), (R, -z + .04), (R - .01, -z + .012), (lip, -z)] if hi else [(lip, z - .008), (R - .02, z), (R, z - .03), (R, -z + .02), (lip, -z)], "tyre", n))
    m.add(lathe([(lip + .003, z - .008), (lip - .002, z - .002), (lip - .010, z - .004), (lip - .013, z - .014), (lip - .018, z - .034)] if hi else [(lip + .002, z - .006), (lip - .012, z - .006), (lip - .024, z - .06), (lip - .034, -z + .06)], "rim", n)); m.add(lathe([(lip - .03, -z + .05), (.02, -z + .05)], "dark", n // 2))
    if hi: m.add(lathe([(lip - .018, z - .034), (lip - .024, z - .090), (lip - .034, -z + .05)], "barrel", n))
    for k in range(5):
        t0 = k * 2 * np.pi / 5 + np.pi / 2
        for sg in (1, -1):
            rows = []
            for r, off, half, dz, th in (((.050, .0140, .0190, -.024, .030), (.075, .0145, .0180, -.018, .034), (.100, .0165, .0168, -.014, .034), (.125, .0225, .0152, -.012, .032), (.150, .0310, .0140, -.010, .030), (.185, .0420, .0130, -.009, .027), (.220, .0520, .0128, -.008, .024), (.240, .0575, .0135, -.008, .021), (lip - .010, .0615, .0150, -.008, .018)) if hi else ((.050, .0095, .0165, -.026, .030), (.110, .0165, .0110, -.014, .034), (.185, .0430, .0095, -.009, .027), (lip - .010, .0640, .0120, -.008, .018))):
                c, s = np.cos(t0), np.sin(t0); r_ = np.sqrt(max(r * r - off * off, 0)); o = sg * off; rows.append([(r_ * c - (o + a * half) * s, r_ * s + (o + a * half) * c, back + dz + b * th) for a, b in ((-1.0, -1), (-1, -.30), (-.45, 0), (.45, 0), (1, -.30), (1.0, -1))])
            g = grid(rows, "rim", closed=True); g = g if (g.N[:, 2] * (g.P[:, 2] - back + .01)).sum() > 0 else Mesh(g.P, -g.N, g.T[:, ::-1], g.S); m.add(flat(g, 62))
    m.add(outward(tube([(0, 0, back - .07), (0, 0, back - .030), (0, 0, back - .024)], [.066, .064, .058], "rim", 30 if hi else 10)))
    m.add(outward(tube([(0, 0, back - .03), (0, 0, back - .012), (0, 0, back - .009)], [.033, .032, .029], "steel2", 24 if hi else 6)))
    if hi:
        for k in range(5): t = k * 2 * np.pi / 5 + np.pi / 2 + np.pi / 5; m.add(outward(tube([(.046 * np.cos(t), .046 * np.sin(t), back - .04), (.046 * np.cos(t), .046 * np.sin(t), back - .017)], .0085, "steel2", 6)))
        zb = back + .022; m.add(brake(zb, R=.198, r=.10, grooves=0)); t0 = np.pi * (w < .3)
        m.add(flat(outward(grid([[(q * np.cos(t0 + t), q * np.sin(t0 + t), zb - d) for q, d in ((.100, .155), (.100, .078), (.130, .068), (.190, .068), (.212, .080), (.212, .155))] for t in np.linspace(-.47, .47, 10)], "caliper", closed=True, caps=True))))
    return m

MATS = {**PC_MATS, "paint": dict(c="#eceef0", r=.20, m=.0, paint=1), "gloss": dict(c="#0d0e10", r=.22, m=.05), "red": dict(c="#B01018", r=.38, m=.0), "black": dict(c="#121315", r=.48, m=.05), "seam": dict(c="#4b4e52", r=.6, m=0), "ink": dict(c="#0c0d0f", r=.4, m=0), "rim": dict(c="#5b5e63", r=.30, m=.55), "barrel": dict(c="#2a2c30", r=.42, m=.4), "steel2": dict(c="#73767b", r=.3, m=.6), "hide": dict(c="#26272a", r=.7, m=0), "housing": dict(c="#54585e", r=.30, m=.45), "amber": dict(c="#d9560a", r=.2, m=0), "exh": dict(c="#4a4d52", r=.28, m=.75), "caliper": dict(c="#b3121a", r=.35, m=.1), "mirror": dict(c="#20242a", r=.10, m=.6), "disc": dict(c="#55585d", r=.4, m=.35), "tail": dict(c="#560a0e", r=.12, m=0), "smoke": dict(c="#3d1409", r=.12, m=0)}

if __name__ == "__main__":
    glow = [[x + MOVE, .81, s * z, .07, .05] for z, x in ((.56, -2.10), (.72, -2.00)) for s in (1, -1)]
    build("pc/lfa", "Lexus LFA, for a detailed view", dict(L=L, W=W, foot=.70, wsX=.94 + MOVE, glow=glow, mats=MATS), bodywork, canopy, extras, wheel,
        front=FRONT, rear=REAR, hi=(23000, 4600), lo=(5600, 1000, 2400), crease=1.7, move=MOVE, clear=True, far=lambda: FAR)
