"""Ferrari F40, for a detailed view: written to js/models/pc/f40.js.

Eight photos of the road car were lined up with each other (wheels, lamp corners, shut lines, the tail), which gives the position of each point
in metres, to a centimetre or two. The curves below go through those points. The scoops in the bonnet follow the later competition cars.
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

L, W, MOVE = 4.36, 1.97, -.090                                     # MOVE puts the middle of the car at x = 0
FX, RX, FR, RR = 1.225, -1.225, .314, .333                        # axles and tyre radii
FRONT, REAR = (FX, FR, .786, .245), (RX, RR, .800, .335)          # hub x, y, z and tyre width
def line(pts): P = np.array(sorted(pts), float); return lambda q: np.interp(q, P[:, 0], P[:, 1])

# ── lower body: a wedge with a square nose, waisted doors, wide haunches and an upright tail ──
XS = [2.200, 2.185, 2.13, 2.04, 1.93, 1.80, 1.65, 1.50, 1.36, 1.22, 1.08, .95, .80, .60, .35, .10, -.15, -.40, -.65, -.90, -1.10, -1.30, -1.50, -1.70, -1.87, -1.99, -2.055]
A = [0, .2, .38, .52, .64, .74, .83, .90, .96, 1]
NOSE = curve([(0, 0), (.2, 0), (.38, .003), (.52, .008), (.64, .020), (.74, .040), (.83, .066), (.90, .105), (.96, .170), (1, .250)])
NW = [1, 1.05, .95, .76, .54, .33, .17, .07, 0]
TAIL = curve([(0, -.020), (.4, -.014), (.74, -.002), (.90, .002), (.96, .010), (1, .036)]); TW = {26: 1, 25: .8, 24: .45, 23: .15}
HALF = curve([(2.3, .845), (1.95, .848), (1.86, .864), (1.57, .895), (1.2, .904), (.85, .902), (.5, .880), (.1, .868), (-.3, .880), (-.6, .915), (-.87, .943), (-1.2, .960), (-1.56, .938), (-1.75, .913), (-1.97, .858), (-2.05, .838)])
LINES = [curve(p) for p in (
    [(2.20, .350), (2.185, .363), (2.129, .396), (1.886, .537), (1.84, .558), (1.572, .666), (1.39, .706), (1.2, .737), (.93, .760), (.6, .75), (-1.2, .770), (-1.60, .800), (-1.85, .815), (-2.08, .820)],
    [(2.20, .350), (2.185, .362), (2.129, .393), (1.886, .534), (1.84, .555), (1.572, .664), (1.39, .703), (1.2, .734), (.93, .757), (.6, .75), (-1.2, .770), (-1.60, .800), (-1.85, .815), (-2.08, .820)],
    [(2.197, .350), (2.18, .361), (2.129, .386), (1.886, .527), (1.84, .548), (1.572, .658), (1.39, .698), (1.2, .729), (.93, .752), (.6, .74), (-1.2, .775), (-1.55, .800), (-1.85, .814), (-2.07, .819)],
    [(2.192, .349), (2.175, .358), (2.137, .374), (1.886, .519), (1.84, .539), (1.572, .651), (1.39, .692), (1.2, .724), (.93, .748), (.6, .73), (0, .73), (-1.1, .780), (-1.45, .800), (-1.85, .812), (-2.07, .818)],
    [(2.18, .348), (2.165, .356), (2.10, .386), (1.87, .519), (1.572, .647), (1.39, .690), (1.2, .722), (.93, .744), (.78, .740), (.5, .712), (0, .715), (-.4, .762), (-.85, .795), (-1.2, .800), (-1.6, .803), (-2.06, .816)],
    [(2.16, .348), (2.145, .355), (2.08, .383), (1.86, .513), (1.572, .643), (1.39, .690), (1.22, .721), (1.0, .740), (.80, .735), (.65, .711), (.5, .698), (.25, .694), (0, .707), (-.2, .735), (-.36, .762), (-.6, .784), (-.85, .800), (-1.2, .803), (-1.6, .806), (-2.055, .816)],
    [(2.135, .348), (2.12, .355), (2.06, .380), (1.85, .503), (1.572, .637), (1.39, .685), (1.22, .715), (1.0, .736), (.80, .728), (.65, .707), (.5, .694), (.25, .691), (0, .706), (-.2, .735), (-.36, .762), (-.6, .786), (-.85, .806), (-1.2, .812), (-1.6, .815), (-2.05, .816)],
    [(2.095, .349), (2.08, .355), (2.03, .377), (1.82, .495), (1.56, .620), (1.39, .667), (1.22, .695), (1.0, .722), (.8, .722), (.65, .704), (.5, .692), (.25, .690), (0, .706), (-.2, .735), (-.36, .761), (-.6, .784), (-.85, .803), (-1.2, .814), (-1.6, .814), (-1.9, .806), (-2.05, .800)],
    [(2.03, .351), (2.015, .357), (1.97, .374), (1.8, .464), (1.56, .583), (1.39, .636), (1.22, .670), (1.0, .700), (.8, .709), (.65, .693), (.5, .685), (.25, .684), (0, .702), (-.2, .730), (-.36, .756), (-.6, .776), (-.85, .793), (-1.2, .795), (-1.6, .792), (-1.9, .768), (-2.04, .745)],
    [(1.95, .354), (1.935, .360), (1.90, .372), (1.72, .440), (1.56, .533), (1.39, .594), (1.22, .632), (1.0, .660), (.8, .676), (.65, .664), (.5, .656), (.25, .662), (0, .686), (-.2, .712), (-.36, .734), (-.6, .744), (-.85, .750), (-1.2, .738), (-1.6, .728), (-1.9, .695), (-2.0, .670)])]
DOWN = [0, .14, .36, .62, .84, 1]
LOW = curve([(2.25, .120), (1.6, .113), (.8, .117), (-.82, .102), (-1.64, .165), (-1.97, .232), (-2.06, .240)])
def btop(i, j):
    a = A[j]; x = XS[i] - (NOSE(a) * NW[i] if i < 9 else 0) + (TAIL(a) * TW[i] if i in TW else 0); return x, float(LINES[j](x)), a * HALF(x)
def bskirt(i, j, k):
    x, y, z = btop(i, j); d = DOWN[k]; I, J = len(XS) - 1, len(A) - 1
    if i == I and j < J: return x + [0, .016, .022, .022, .020, .030][k], y + (.240 - y) * d, z
    if i == 0 and j < J: q = float(np.clip((A[j] - .80) / .20, 0, 1)); return x + (1 - .55 * q) * [0, .012, .022, .030, .036, .038][k], y + (.120 - y) * d, z + q * [0, .008, .013, .013, .004, -.012][k]
    return x + ([0, .005, .010, .013, .015, .016][k] if i == 0 else [0, .010, .014, .014, .012, .020][k] if i == I else 0), y + (LOW(x) - y) * d, z + [0, .008, .013, .013, .004, -.012][k]

# ── canopy: flat windscreen, a roof that runs into the clear engine cover between two wide pillars ──
CX = [.255, .10, -.10, -.35, -.62, -.85, -1.05, -1.27, -1.49, -1.71]
CA = [0, .3, .6, .83, 1]
SWEEP = [0, 0, 0, 0, 0, 0, .10, .30, .62, 1]                       # the end of the engine cover is an arc: its corners sit further forward
CHALF = curve([(.255, .468), (0, .500), (-.35, .518), (-.6, .528), (-.85, .545), (-1.03, .575), (-1.18, .598), (-1.30, .612), (-1.36, .620), (-1.71, .62)])
CY = curve([(.255, 1.072), (.1, 1.092), (-.1, 1.105), (-.35, 1.108), (-.62, 1.100), (-.85, 1.075), (-1.05, 1.025), (-1.25, .952), (-1.45, .880), (-1.60, .840), (-1.71, .818)])
EDGE = curve([(.255, .025), (0, .045), (-.35, .060), (-.6, .060), (-.8, .060), (-1.02, .082), (-1.17, .088), (-1.30, .080), (-1.36, .078), (-1.5, .060), (-1.71, .0)])                # how far the roof falls towards its edge
ROUND = curve([(0, 0), (.3, .05), (.6, .22), (.83, .52), (1, 1)])
BASE = [curve([(0, .945), (.3, .935), (.6, .905), (.83, .865), (1, .80)]), curve([(0, .748), (.6, .742), (1, .725)]), curve([(0, 0), (.3, .21), (.6, .42), (.83, .585), (1, .700)])]
FOOT = [.80, .45, .10, -.25, -.60, -.85, -1.03, -1.175, -1.30, -1.37]
SIDEB = curve([(.80, .700), (.6, .728), (.2, .732), (-.2, .728), (-.45, .712), (-.70, .685), (-.85, .668), (-1.03, .650), (-1.37, .632)])
SIDEY = curve([(.80, .722), (.6, .692), (.25, .680), (0, .695), (-.2, .722), (-.36, .750), (-.6, .772), (-.85, .787), (-1.2, .790), (-1.4, .790)])
def ctop(i, j): a = CA[j]; x = CX[i] + .34 * a ** 2.9 * SWEEP[i]; return x, CY(x) - ROUND(a) * EDGE(x), a * CHALF(x)
def cskirt(i, j, k):
    x, y, z = ctop(i, j); t = [0, .1, .4, .7, 1][k]; a = CA[j]; I = len(CX) - 1
    if i == I: return x - .012 * t, y - .06 * t, z * (1 + .02 * t)
    if i == 0 and j < len(CA) - 1: bx, by, bz = (f(a) for f in BASE); b = .012
    else: bx = FOOT[i]; by, bz = SIDEY(bx), SIDEB(bx); b = curve([(.80, .014), (.4, .020), (-.6, .020), (-.9, .006), (-1.37, .002)])(bx)
    s = np.sin(np.pi * t); n = np.array([(bx - x) * (i == 0), bz - z]); n = n / max(np.hypot(*n), 1e-6); return x + (bx - x) * t + n[0] * b * s * .5, y + (by - y) * t + b * s * .6, z + (bz - z) * t + n[1] * b * s

# ── outlines: side view (x, y), from above (x, z), from the front or back (z, y); a point given twice is a sharp corner ──
sharp = lambda *p: [q for q in p for _ in (0, 1)]
WELLF = smooth_loop([(.840, .0), (.840, .0), (.842, .15), (.858, .34), (.894, .465), (.968, .546), (1.10, .615), (1.242, .634), (1.401, .588), (1.522, .479), (1.576, .374), (1.592, .24), (1.600, .0), (1.600, .0)], 5)
WELLR = smooth_loop([(-1.660, .0), (-1.660, .0), (-1.640, .17), (-1.612, .36), (-1.581, .460), (-1.522, .549), (-1.40, .641), (-1.274, .673), (-1.150, .668), (-1.05, .627), (-.967, .560), (-.902, .446), (-.872, .320), (-.826, .104), (-.822, .0), (-.822, .0)], 5)
LAMP = smooth_loop([(1.850, .790), (1.850, .790), (1.886, .526), (1.886, .526), (2.126, .522), (2.126, .522), (2.100, .66), (2.077, .712), (2.036, .750), (2.036, .750), (1.95, .775)], 4)      # from above
POPUP = smooth_loop(sharp((1.564, .827), (1.573, .537), (1.838, .527), (1.801, .800)), 4)
SCOOP = smooth_loop([(1.475, .035), (1.475, .035), (1.468, .395), (1.468, .395), (1.24, .345), (1.06, .30), (1.06, .30), (1.04, .17), (1.06, .05), (1.06, .05)], 4)
MOUTH = smooth_loop([(0, .300), (.20, .298), (.38, .290), (.435, .278), (.460, .250), (.440, .222), (.38, .212), (.20, .207), (0, .206), (-.20, .207), (-.38, .212), (-.44, .222), (-.46, .25), (-.435, .278), (-.38, .29), (-.20, .298)], 4)
DUCT = smooth_loop([(.572, .284), (.60, .288), (.700, .293), (.722, .286), (.720, .24), (.708, .222), (.66, .214), (.598, .206), (.580, .216), (.572, .25)], 4)
PANEL = smooth_loop([(0, .772), (.4, .770), (.72, .764), (.785, .758), (.806, .735), (.814, .64), (.820, .57), (.808, .545), (.77, .538), (.4, .533), (0, .532), (-.4, .533), (-.77, .538), (-.82, .57), (-.806, .735), (-.785, .758), (-.4, .77)], 4)
UNDER = smooth_loop([(.165, .10), (.165, .10), (.172, .290), (.200, .315), (.25, .318), (.55, .316), (.59, .305), (.615, .27), (.635, .235), (.66, .10), (.66, .10)], 4)      # the bumper is cut away here
BELT = line([(1.60, .392), (1.57, .391), (.75, .430), (-.30, .443), (-.88, .450), (-1.57, .455), (-1.9, .446), (-2.2, .438)])      # the black line round the car, over x
NOSELINE = line([(1.55, .391), (1.80, .384), (1.96, .374), (2.08, .362), (2.16, .352), (2.3, .350)])
NACA = smooth_loop([(.384, .672), (.384, .672), (.05, .698), (-.334, .733), (-.527, .731), (-.527, .731), (-.520, .627), (-.505, .585), (-.470, .565), (-.36, .570), (-.05, .640)], 5)
HOLE = smooth_loop([(-.342, .731), (-.342, .731), (-.527, .729), (-.527, .729), (-.520, .627), (-.505, .588), (-.470, .568), (-.372, .572), (-.372, .572)], 5)
LOWD = smooth_loop([(-.690, .398), (-.690, .398), (-.30, .388), (-.30, .388), (-.215, .345), (-.215, .345), (-.40, .292), (-.673, .245), (-.673, .245)], 5)
SLIT = smooth_loop(sharp((-.690, .397), (-.652, .395), (-.634, .252), (-.673, .246)), 4)
DOORCUT = smooth_loop([(-.308, .80), (-.341, .691), (-.368, .53), (-.350, .455), (-.33, .410), (-.264, .305), (-.20, .245), (-.13, .218), (-.02, .212), (.745, .196)], 5, False)
REARCUT = smooth_loop([(-1.10, .640), (-1.02, .700), (-.955, .755), (-.925, .786)], 5, False)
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
def bodywork():
    b = shell(*cage(len(XS) - 1, len(A) - 1, 5, btop, bskirt), 2, "paint"); clean = Mesh(b.P, b.N, b.T, b.S, b.U)
    wells(b); up = lambda P: P[:, 1] > .36; flank = lambda P: P[:, 2] > .6
    # the black line round the whole car
    band(b, lambda P: P[:, 1] - np.where(P[:, 0] > 1.55, NOSELINE(P[:, 0]), BELT(P[:, 0])), .0050, "gloss", lambda P: ((P[:, 0] > 1.5) | (P[:, 0] < .76)), .02)
    # bonnet: shut lines of the lid and of the pop-up lamps, scoops that slope down towards a wall in front
    lid = [(.90, .575), (1.20, .552), (1.55, .527), (1.86, .508), (2.13, .500), (2.20, .498)]; seam(b, lid, TOPX, .0018, "seam", up, .022, ["paint"])
    edge(b, POPUP, TOPX, .0024, "seam", up, .016, ["paint"])
    h = b.cut(above(SCOOP, .5), "x", size=.018); b.pocket(h, lambda P, N: np.c_[0 * P[:, 0], -.062 * np.clip((P[:, 0] - 1.06) / .40, .004, 1) ** 1.2, 0 * P[:, 0]], "wall", "paint", soft=False); w = b.S == "wall"; b.S[w] = np.where(b.mid()[w][:, 0] > 1.462, "black", "paint")
    h = b.cut(lambda P: np.where(P[:, 0] > 1.7, sdf(LAMP, P[:, 0], P[:, 2]) - .004, 9.), "gloss", size=.016); h = b.cut(lambda P: np.where((P[:, 0] > 1.7) & (P[:, 1] > .36), sdf(LAMP, P[:, 0], P[:, 2]), 9.), "lampbox", size=.016); cover = b.take(h); cover.S[:] = "cover"; b.pocket(h, move(-.035, -.055, 0), "black", "housing")
    # nose: wide mouth and two brake ducts, all with a rounded painted edge
    nose = lambda poly, r=0.: lambda P: np.maximum.reduce([sdf(poly, P[:, 2], P[:, 1]) - r, 1.9 - P[:, 0]])
    for poly, deep in ((MOUTH, .10), (DUCT, .08)): h = b.cut(nose(poly, .012), "x", size=.016); b.pocket(h, move(-.012, 0, 0), "paint", "paint", soft=True); h = b.cut(nose(poly), "x", size=.016); b.pocket(h, move(-.03, 0, 0), "black", "mesh", soft=True)
    # flanks: the sunk intake in the door, the triangular one below it, shut lines
    dn = lambda P, N: np.c_[0 * P[:, 0], 0 * P[:, 0], -.085 * np.clip((.384 - P[:, 0]) / .72, .004, 1) ** 1.15]
    h = b.cut(lambda P: np.maximum(sdf(NACA, P[:, 0], P[:, 1]), .6 - P[:, 2]), "x", size=.02); b.pocket(h, dn, "paint", "x2", soft=False)
    h = b.cut(lambda P: np.maximum(sdf(HOLE, P[:, 0], P[:, 1]), .6 - P[:, 2]), "x3", ["x2"], .02) & (b.S == "x3"); b.pocket(h, move(-.03, 0, -.10), "dark", "dark"); b.S[b.S == "x2"] = "paint"
    h = b.cut(lambda P: np.maximum(sdf(LOWD, P[:, 0], P[:, 1]), .6 - P[:, 2]), "x", size=.02); b.pocket(h, lambda P, N: np.c_[0 * P[:, 0], 0 * P[:, 0], -.050 * np.clip((-.215 - P[:, 0]) / .42, .004, 1)], "paint", "x2", soft=False)
    h = b.cut(lambda P: np.maximum(sdf(SLIT, P[:, 0], P[:, 1]), .6 - P[:, 2]), "x3", ["x2"], .015) & (b.S == "x3"); b.pocket(h, move(-.02, 0, -.08), "dark", "dark"); b.S[b.S == "x2"] = "paint"
    seam(b, DOORCUT, SIDEV, .0022, "seam", flank, .02, ["paint"]); seam(b, REARCUT, SIDEV, .0022, "seam", lambda P: flank(P) & (P[:, 1] < .783), .02, ["paint"]); seam(b, [(-.930, .92), (-.918, .86), (-.88, .74), (-.86, .64)], TOPX, .0022, "seam", lambda P: P[:, 1] > .783, .02, ["paint"])
    h = b.cut(lambda P: np.maximum.reduce([abs(P[:, 0] - .752 - .012 * np.sin(6 * P[:, 1])) - .0055, P[:, 1] - .690, .185 - P[:, 1], .6 - P[:, 2]]), "x", size=.014) & (b.S == "x"); b.pocket(h, move(-.02, 0, -.09), "dark", "dark")      # air leaves behind the front wheel
    # four slanted slots behind the rear wheel
    for q in range(4): x0 = -1.888 + .0455 * q; h = b.cut(lambda P: np.maximum.reduce([abs(P[:, 0] - x0 - .14 * (.625 - P[:, 1])) - .0105, abs(P[:, 1] - .625) - .102, .6 - P[:, 2]]), "x", size=.014) & (b.S == "x"); b.pocket(h, move(.01, 0, -.05), "black", "dark")
    h = b.cut(above(sharp((-1.335, .690), (-1.475, .800), (-1.505, .800), (-1.505, .690)), .6), "x", size=.016) & (b.S == "x"); b.pocket(h, lambda P, N: np.c_[0 * P[:, 0], -.040 * np.clip((-1.335 - P[:, 0]) / .16, .01, 1), 0 * P[:, 0]], "wall", "paint", soft=False); w = b.S == "wall"; b.S[w] = np.where(b.mid()[w][:, 0] < -1.49, "dark", "paint")
    # tail: a recessed mesh panel, slots along the deck, the lower edge cut away beside the exhaust
    rear = lambda poly, x=-1.94: lambda P: np.maximum(sdf(poly, P[:, 2], P[:, 1]), P[:, 0] - x)
    h = b.cut(rear(PANEL), "x", size=.02); b.pocket(h, move(.024, 0, 0), "black", "mesh")
    h = b.cut(rear(UNDER, -1.80), "gone", size=.018); b.drop(h)
    for q in range(4): band(b, lambda P: P[:, 0] + 1.83 + .040 * q - .05 * (P[:, 2] / .7) ** 2, .0052, "dark", lambda P: (P[:, 1] > .78) & (P[:, 2] > .035) & (P[:, 2] < .66 - .0 * q), .016, ["paint"])
    h = b.cut(lambda P: np.maximum.reduce([-1.655 + .34 * (P[:, 2] / .6) ** 2.9 - P[:, 0], P[:, 0] - SCREEN(P[:, 2]) + .008, P[:, 2] - SIDEB(P[:, 0]) + .040, .5 - P[:, 1]]), "gone", size=.03); b.drop(h)      # open under the glass
    h = b.cut(lambda P: np.maximum(np.hypot(np.maximum(P[:, 2] - .100, 0), P[:, 1] - .315) - .050, P[:, 0] + 1.9), "gone", size=.018); b.drop(h)      # and behind the exhaust
    return b.clean(), cover, clean

SCREEN = curve([(0, .945), (.21, .935), (.42, .905), (.585, .865), (.70, .80)])                      # foot of the windscreen
PILLAR = line([(1.047, .449), (.90, .560), (.74, .672), (.70, .70)])
def back_line(x): return float(CHALF(x)) - .008
GLASS = smooth_loop([(-.832, 0), (-.828, .20), (-.812, .38), (-.80, .435), (-.835, .480), (-.95, .528), (-1.10, .572), (-1.24, .596), (-1.33, .600), (-1.395, .572), (-1.51, .485), (-1.612, .355), (-1.668, .19), (-1.686, 0), (-1.668, -.19), (-1.3, -.588), (-.80, -.435), (-.828, -.2)], 4)
SIDEW = smooth_loop([(.625, .722), (.625, .722), (.205, 1.034), (.205, 1.034), (.0, 1.043), (-.35, 1.030), (-.50, 1.005), (-.62, .965), (-.72, .905), (-.848, .814), (-.848, .814), (-.60, .796), (-.40, .777), (-.2, .749), (0, .722), (.25, .708), (.45, .712)], 5)
LINING = []; DY, SEAT = -.050, .35
def canopy():
    c = shell(*cage(len(CX) - 1, len(CA) - 1, 4, ctop, cskirt), 2, "paint"); smooth = Mesh(c.P, c.N, c.T, c.S, c.U)
    head = lambda P: np.maximum.reduce([.272 - P[:, 0], P[:, 2] - PILLAR(P[:, 1])]); c.cut(head, "gloss", size=.025); c.cut(lambda P: np.maximum.reduce([head(P) + .016, P[:, 0] - SCREEN(P[:, 2]) + .022]), "window", size=.03)
    sw = lambda P: np.maximum(sdf(SIDEW, P[:, 0], P[:, 1]), .40 - P[:, 2]); c.cut(sw, "gloss", ["paint"], .022)
    post = lambda P: abs(P[:, 0] + .400 - .20 * (P[:, 1] - .90)) - .017; vent = lambda P: abs(P[:, 0] - .275 + .40 * (P[:, 1] - .86)) - .009
    c.cut(lambda P: np.maximum.reduce([sw(P) + .013, -post(P), -vent(P)]), "window", ["gloss"], .011)
    gl = lambda P: np.where((P[:, 1] > .78) & (P[:, 0] < -.7), sdf(GLASS, P[:, 0], P[:, 2]), 9.); c.cut(lambda P: np.maximum(gl(P) - .016 * np.clip((-1.25 - P[:, 0]) / .10, 0, 1), P[:, 0] + .7), "gloss", size=.022); c.cut(lambda P: gl(P) + .012, "window", size=.022)
    for q in range(5):                                             # louvres in the clear engine cover
        x0 = -.925 - .112 * q; h = c.cut(lambda P: np.maximum.reduce([abs(P[:, 0] - x0 + .05 * P[:, 2] ** 2) - .017, abs(P[:, 2] - .235) - .175, .8 - P[:, 1]]), "x", ["window"], .016) & (c.S == "x"); c.pocket(h, lambda P, N: np.c_[0 * P[:, 0], -.022 * np.clip((x0 + .017 - P[:, 0]) / .034, .05, 1), 0 * P[:, 0]], "clear", "dark", soft=False)
    back = c.take((c.S == "paint") & (c.mid()[:, 0] < -.50) & (c.mid()[:, 0] > -1.12) & (c.mid()[:, 1] > .90)); LINING[:] = [lining(c, lambda p: (p[:, 0] > -.52) & (p[:, 1] > .78)), simplify(Mesh(back.P - .010 * back.N, -back.N, back.T[:, ::-1], "dark"), 500, .05, 1.2, .3)]
    return c.clean(), smooth

def cabin(top):
    m = Mesh()
    for q in LINING: m.add(q)
    rim = path((.88, 0), (.86, .30), (.80, .52), (.72, .640), (.55, .675), (.2, .68), (-.1, .675), (-.44, .655), n=4)
    m.add(tub(rim, lambda x: float(SIDEY(x)) - .012)); m.add(facing(grid([[(x, float(SIDEY(x)) + dy, float(SIDEB(x)) - dz) for dy, dz in ((-.03, .070), (.006, .012))] for x in (.72, .55, .35, .15, -.05, -.25, -.44)], "trim"), (.4, 2, 0)))
    m.add(facing(grid([[(.90, .16, z), (.3, .16, z), (-.46, .16, z)] for z in (0, .3, .68)], "dark"), (.4, 2, 0))); m.add(facing(grid([[(-.44 - .07 * t, .16 + (min(1.02, top(-.51, z) - .035) - .16) * t, z) for t in (0, .5, .66)] for z in (0, .15, .3, .45, .62)], "trim"), (.6, .6, 0)))
    m.add(dash(SCREEN, (0, .15, .3, .42, .54, .62), .70, .700)); m.add(box((-.15, .16, 0), (.72, .36, .10), "dash")); m.add(tube([(.30, .36, .0), (.31, .47, .0)], .007, "steel", 6)); m.add(ball((.31, .48, 0), (.018, .018, .018), "dark", n=6))
    q = seat(0, DY, SEAT, "black"); q.S[q.S == "seat"] = "hide"; m.add(q)
    # the engine under its clear cover: two pale plenums, the cooler between them, a dark bay
    m.add(facing(grid([[(x, .56, z) for x in (-.56, -1.0, -1.66)] for z in (0, .3, .62)], "dark"), (-1, 3, 0))); m.add(facing(grid([[(-.54, y, z) for y in (.50, .75, .94)] for z in (0, .25, .48)], "dark"), (-3, 1, 0)))
    wall = path((-.54, .640), (-1.0, .610), (-1.34, .580), (-1.49, .47), (-1.60, .33), (-1.645, .15), (-1.65, 0), n=4); m.add(facing(grid([[(x, y, z) for y in (.50, .66, float(LINES[3](x)) - .004)] for x, z in wall], "dark"), (-1.0, .7, 0)))
    m.add(outward(prism([(-.70, .0), (-1.10, .0), (-1.10, .135), (-1.04, .165), (-.74, .165), (-.70, .135)], lambda u, v, w: (u - .36, .63 + v, .05 + w), "plenum", .17)))
    for k in range(6): m.add(box((-1.41 + .055 * k, .795, .060), (-1.395 + .055 * k, .806, .210), "plenum"))
    m.add(box((-1.02, .58, 0), (-.72, .735, .30), "plenum")); m.add(tube(path((-1.10, .72, .20), (-1.18, .77, .29), (-1.27, .76, .37), (-1.36, .68, .43)), .030, "steel2", 10)); m.add(tube(path((-.74, .66, .28), (-1.0, .67, .40), (-1.3, .64, .47)), .024, "black", 8))
    return m, driver(0, DY, -SEAT, "red").add(wiper(top, path((.925, .06), (.86, .20), (.80, .36)), path((.900, -.10), (.85, .20), (.80, .50))))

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
    hit = lambda o, d: ray(tuple(o), tuple(d)); sq = lambda w, h: (np.array([(-w, -h), (w, -h), (w, h), (-w, h)], float) / 2, np.array([(0, 1, 2), (0, 2, 3)]))
    # black lip under the nose
    e = path((2.262, 0), (2.262, .20), (2.255, .40), (2.225, .60), (2.165, .74), (2.075, .825), (1.95, .868), (1.80, .885), (1.62, .892), n=4); inner = np.array([(x - .10 * (1 - .75 * float(np.clip((z - .6) / .29, 0, 1))), z * .97) for x, z in e])
    sec = lambda q, y: np.c_[q[:, 0], np.full(len(q), y), q[:, 1]]; m.add(outward(grid(np.stack([sec(inner, .126), sec(e, .124), sec(e + [.010, .006], .112), sec(e + [.008, .004], .100), sec(inner, .100)], 1), "black", closed=True, caps=True)))
    m.add(facing(grid([[(x, y, z) for x, y in ((q, .112), (.3, .108), (-1.45, .112), (-1.94, .262))] for z, q in ((0, 2.18), (.4, 2.17), (.6, 2.12), (.74, 1.98), (.80, 1.70))], "dark"), (0, -9, 0)))
    # the tall wing: two broad legs that grow out of the tail and a blade across them
    lv = [(.755, -1.50, .735, .848), (.800, -1.52, .735, .846), (.830, -1.585, .735, .838), (.870, -1.650, .732, .828), (.920, -1.708, .727, .812), (.970, -1.758, .720, .796), (1.020, -1.808, .712, .782), (1.050, -1.838, .706, .772), (1.068, -1.862, .702, .758), (1.074, -1.880, .702, .738)]; rows = []
    for y, xf, zi, zo in lv: xb = -2.040 + .014 * np.clip((y - .8) / .1, 0, 1); d = xf - xb; rows.append([(xf, y, (zi + zo) / 2), (xf - .012, y, zo - .012), (xf - .10 * d, y, zo - .002), (xf - .5 * d, y, zo), (xb + .02, y, zo - .006), (xb, y, zo - .022), (xb, y, zi + .012), (xb + .012, y, zi), (xf - .5 * d, y, zi), (xf - .012, y, zi + .012)])
    m.add(outward(grid(rows, "paint", closed=True, caps=True)))
    foil = [(0, 0), (.010, .013), (.04, .022), (.10, .026), (.18, .023), (.262, .010), (.264, .004), (.18, .004), (.10, -.002), (.04, -.008), (.010, -.009)]; wz = [0, .25, .5, .68, .715, .74]
    m.add(outward(grid([[(-1.792 - u, 1.058 + v - (.006 if z > .73 else 0), z) for u, v in foil] for z in wz], "paint", closed=True, caps=True)))
    # tail lamps in deep black rings, plate, script, exhaust, reflectors
    for z, s, q in ((.540, "tail2", 0), (.717, "amber", 1)):
        C = (-1.9880, .651, z); m.add(outward(tube([(-1.9700, .651, z), (-2.0100, .651, z), (-2.0120, .651, z)], [.080, .080, .074], "black", 28))); fine.add(outward(tube([(-2.0080, .651, z), (-2.0220, .651, z), (-2.0280, .651, z)], [.0665, .0655, .052], s, 28)))
        fine.add(outward(tube([(-2.0240, .651, z), (-2.0315, .651, z)], [.026, .023], "lens" if q else "tail", 16)))
        for r in (.036, .046, .057): fine.add(facing(grid([[(-2.0285 if r < .05 else -2.0270, .651 + p * np.cos(t), z + p * np.sin(t)) for p in (r, r + .0022)] for t in np.linspace(0, 2 * np.pi, 29)], "tail" if not q else "amber2"), (-9, .65, z)))
    t = np.linspace(np.pi / 2, -np.pi / 2, 13); oval = lambda x, h: [(x, .315 + h * np.sin(q), .100 + h * np.cos(q)) for q in t]; oval = (lambda o: lambda x, h: [(x, .315 + h, 0)] + o(x, h) + [(x, .315 - h, 0)])(oval)
    m.add(facing(grid([oval(-2.02, .054), oval(-2.079, .054)], "black"), (-2.05, .315, 3))); m.add(facing(grid([oval(-2.079, .054), oval(-2.081, .050), oval(-2.079, .046)], "black"), (-9, .315, 0))); m.add(facing(grid([oval(-2.079, .046), oval(-2.02, .044)], "dark"), (-2.05, .315, 0))); m.add(facing(grid([oval(-2.045, .046), [(-2.045, .315, 0)] * 15], "dark"), (-9, .315, 0)))
    for z, w in ((.095, .042), (0, .026)): t = np.linspace(0, 2 * np.pi, 21)[:-1] if z else np.linspace(-np.pi / 2, np.pi / 2, 11); m.add(outward(grid([[(x, .315 + r * .036 * np.sin(q), z + r * w * np.cos(q)) for q in t] for x, r in ((-2.03, .86), (-2.070, .86), (-2.074, .93), (-2.070, 1), (-2.03, 1))], "exh", closed=z > 0)))
    m.add(outward(box((-2.0435, .318, .642), (-2.00, .382, .782), "black"))); fine.add(box((-2.0470, .325, .650), (-2.036, .375, .774), "tail2"))
    one.add(box((-2.080, .600, -.185), (-2.066, .705, .185), "black")); words(one, None, "F40", "white", (-2.0815, .652, 0), (0, 0, 1), (0, 1, 0), .062, 1.35, bold=.03)
    words(one, hit, "Ferrari", "lens2", (-2.1, .795, 0), (0, 0, 1), (0, 1, 0), .030, 1.7, (1, 0, 0), bold=.02, lift=.007)
    m.add(box((-2.058, .432, .775), (-2.044, .520, .795), "black")); fine.add(ball((-2.060, .48, .785), (.004, .006, .006), "nut", n=5))
    # inside the mouth, wheel-well walls, dark tub under the tail
    m.add(facing(grid([[(-1.93, y, z) for y in (.20, .46)] for z in (0, .5, .82)], "dark"), (-9, .3, 0)))
    for poly, zi in ((WELLF, .50), (WELLR, .50)):
        arc = [(x + .012 * np.sign(x - (FX if x > 0 else RX)), max(y, float(LOW(x)) + .012) + (.010 if y > .3 else 0)) for x, y in poly]; rows = [[(x, min(y, float(low(x, z)) - .014), z) for x, y in arc] for z in (.86, .78, .68, .58, zi)]; m.add(grid(rows, "dark")); m.add(grid([[(x, min(y, float(LOW(x)) + .012), zi) for x, y, _ in rows[-1]], rows[-1]], "dark"))
    # mirrors
    mp = [[(x, .779 + .054 * q * np.sign(np.sin(t)) * abs(np.sin(t)) ** .75, .895 + dz + .072 * q * np.sign(np.cos(t)) * abs(np.cos(t)) ** .7) for t in np.linspace(0, 2 * np.pi, 20, endpoint=False)] for x, q, dz in ((.690, .10, -.030), (.678, .45, -.026), (.645, .80, -.016), (.590, .98, -.004), (.525, 1.0, 0), (.500, .95, 0))]; m.add(outward(grid(mp, "paint", closed=True, caps=True)))
    m.add(facing(grid([[(.4985, .779 + .044 * np.sign(np.sin(t)) * abs(np.sin(t)) ** .75, .895 + .062 * np.sign(np.cos(t)) * abs(np.cos(t)) ** .7) for t in np.linspace(0, 2 * np.pi, 21)], [(.4985, .779, .895)] * 21], "mirror"), (-9, .78, .895)))
    m.add(outward(grid([[(x + a * lx, y + .0 * a, z + b * .017) for a, b in ((1, 0), (.5, 1), (-.5, 1), (-1, 0), (-.5, -1), (.5, -1))] for x, y, z, lx in ((.625, .765, .860), (.655, .735, .822), (.678, .700, .790))for lx in (.045,)] if 0 else [[(x + a * .040, y, z + b * .016) for a, b in ((1, 0), (.5, 1), (-.5, 1), (-1, 0), (-.5, -1), (.5, -1))] for x, y, z in ((.610, .775, .858), (.645, .738, .822), (.675, .690, .790))], "paint", closed=True, caps=True)))
    # lamps: a square light and an amber one behind each cover
    at = lambda x, z, d: np.array([x, float(low(x, z)) - d, z])
    p = at(2.02, .585, .012); fine.add(outward(grid([[(2.005 + dx * q, float(low(2.005, .60)) - d - .30 * dx, .586 + dz * q) for dx, dz in ((-.046, -.044), (.046, -.044), (.046, .044), (-.046, .044))] for q, d in ((1.0, .050), (1.0, .026), (.92, .020))], "steel", closed=True, caps=True))); fine.add(up(grid([[(2.005 + dx, float(low(2.005, .60)) - .0175 - .30 * dx, .586 + dz) for dx in (-.039, 0, .039)] for dz in (-.037, 0, .037)], "lamp")))
    fine.add(outward(grid([[(1.985 + dx * q, float(low(1.985, .70)) - d - .30 * dx, .696 + dz * q) for dx, dz in ((-.044, -.060), (.044, -.060), (.030, .046), (-.034, .052))] for q, d in ((1.0, .050), (1.0, .026), (.94, .022))], "lens2", closed=True, caps=True)))
    # small things: catches, side lights, badges, lettering
    out = lambda x, y: ray((x, y, 3), (0, 0, -1))[2]
    m.add(box((.782, .385, out(.80, .45) - .01), (.806, .500, out(.80, .45) + .004), "black")); fine.add(ball((.794, .455, out(.8, .45) + .005), (.006, .006, .004), "nut", n=5))
    fine.add(ball((1.635, .478, out(1.635, .478) - .001), (.011, .011, .007), "amber", n=8))
    one.add(box((2.108, float(top(2.129, .01)) - .002, -.011), (2.110, float(top(2.129, .01)), -.010), "yellow")); words(one, hit, sq(.024, .058), "yellow", (2.125, .4, 0), (0, 0, -1), (-1, 0, .0), 1, 1, (0, -1, 0), lift=.004)
    for s in HORSE:
        for a, b in zip(s, s[1:]): a, b = np.array(a), np.array(b); d = (b - a) / np.hypot(*(b - a)); n = np.array([-d[1], d[0]]) * .045; q = np.array([a - n, b - n, b + n, a + n]); c = q.mean(0); words(one, hit, (q - c, np.array([(0, 1, 2), (0, 2, 3)])), "ink", (2.125 - c[1] * .040, .4, -c[0] * .034), (0, 0, -1), (-1, 0, 0), .038, .9, (0, -1, 0), lift=.0062, size=.05)
    for d in (1, -1):
        w = (0, 0, -d); r = (d, 0, 0); shield(one, hit, (.850, .620, d), r, (0, 1, 0), .128, w)
        words(one, hit, sq(.092, .013), "steel", (-.800, .474, d), r, (0, 1, 0), 1, 1, w, lift=.003); words(one, hit, "pininfarina", "ink", (-.800, .474, d), r, (0, 1, 0), .010, 1.2, w, bold=.01, lift=.0045)
    F = Mesh().add(grid(rows_ := [[(-1.6 - .4 * u, .86 + .1 * v, float(np.interp(.86 + .1 * v, [a[0] for a in lv], [a[3] for a in lv])) + .0015) for u in (0, 1)] for v in (0, .5, 1)], "x")); fh = finder(F, flipz(F))
    for d in (1, -1): words(one, lambda o, q: fh(tuple(o), tuple(q)), "F40", "emboss", (-1.87, .895, d), (d, 0, 0), (0, 1, 0), .050, 1.5, (0, 0, -d), bold=.0, lift=.001)
    inside, his = cabin(top); fine.add(inside); one.add(his)
    m.P[:, 2] = np.maximum(m.P[:, 2], 0); return m, fine, one
up = lambda m: m if m.N[:, 1].sum() > 0 else Mesh(m.P, -m.N, m.T[:, ::-1], m.S)

def wheel(R, w, hi):                                               # about the hub, outer face towards +z: a five-pointed star in a deep bright rim
    n, lip, z = 72 if hi else 28, .233, w / 2; back = z - (.060 if w < .3 else .115); m = Mesh()
    m.add(lathe([(lip - .004, z - .014), (lip + .010, z - .003), (R - .030, z), (R - .014, z - .008), (R - .003, z - .024), (R, z - .05), (R, -z + .04), (R - .01, -z + .012), (lip, -z)] if hi else [(lip, z - .008), (R - .025, z), (R, z - .03), (R, -z + .02), (lip, -z)], "tyre", n))
    m.add(lathe([(lip + .004, z - .008), (lip - .002, z - .002), (lip - .009, z - .004), (lip - .013, z - .016), (lip - .018, back + .012), (lip - .024, back + .002)] if hi else [(lip + .002, z - .006), (lip - .010, z - .006), (lip - .022, back)], "polish", n))
    m.add(lathe([(lip - .024, back + .002), (lip - .046, back + .003), (lip - .049, back - .004), (lip - .049, back - .030)] if hi else [(lip - .022, back), (lip - .048, back), (lip - .049, back - .03)], "rim", n)); m.add(lathe([(lip - .02, -z + .05), (.02, -z + .05)] if hi else [(lip - .03, back - .05), (.02, back - .05)], "dark", n // 2)); m.add(lathe([(lip - .049, back - .03), (lip - .040, -z + .05)], "dark", n))
    for k in range(5):
        t = k * 2 * np.pi / 5 + np.pi / 2; c, s = np.cos(t), np.sin(t); rows = []
        for r, half, dz, th in ((.040, .050, .010, .040), (.075, .046, .010, .036), (.120, .0385, .009, .030), (.160, .0315, .006, .026), (lip - .046, .0270, .003, .020)) if hi else ((.040, .050, .010, .030), (lip - .046, .0270, .003, .02)):
            rows.append([(r * c - a * half * s, r * s + a * half * c, back + dz + b * th) for a, b in ((-1.0, -1), (-1, -.10), (-.90, 0), (.90, 0), (1, -.10), (1.0, -1))])
        g = grid(rows, "rim", closed=True); g = g if (g.N[:, 2] * (g.P[:, 2] - back + .01)).sum() > 0 else Mesh(g.P, -g.N, g.T[:, ::-1], g.S); m.add(flat(g, 40))
    m.add(outward(tube([(0, 0, back - .03), (0, 0, back + .014), (0, 0, back + .017)], [.066, .064, .058] if hi else [.064, .064, .058], "rim", 30 if hi else 10)))
    m.add(outward(tube([(0, 0, back + .01), (0, 0, back + .034), (0, 0, back + .038)], [.036, .034, .028], "rim", 24 if hi else 8))); m.add(facing(grid([[(r * np.cos(t), r * np.sin(t), back + .0395 - .0008 * (r > .02)) for r in (.001, .026)] for t in np.linspace(0, 2 * np.pi, 21 if hi else 9)], "yellow"), (0, 0, 9)))
    if hi:
        for k in range(30): t = k * 2 * np.pi / 30 + .1; m.add(outward(tube([((lip - .036) * np.cos(t), (lip - .036) * np.sin(t), back + q) for q in (0, .0065)], .0040, "nut", 6)))
        m.add(outward(tube([((lip - .010) * np.cos(.9), (lip - .010) * np.sin(.9), z - .03), ((lip - .026) * np.cos(.9), (lip - .026) * np.sin(.9), z - .012)], .0035, "dark", 5)))
        zb = back + .085; m.add(brake(zb, R=.166, r=.09, grooves=0)); m.add(caliper(zb, R=.166, rear=w >= .3))
    return m

MATS = {**PC_MATS, "paint": dict(c="#C8101A", r=.22, m=.0, paint=1), "gloss": dict(c="#0d0e10", r=.28, m=.05), "red": dict(c="#C8101A", r=.35, m=.0), "black": dict(c="#111214", r=.45, m=.05), "seam": dict(c="#4a0509", r=.6, m=0), "emboss": dict(c="#8a0a11", r=.4, m=0), "exh": dict(c="#45474b", r=.35, m=.7), "ink": dict(c="#0c0d0f", r=.4, m=0), "yellow": dict(c="#F5C400", r=.35, m=0), "rim": dict(c="#c3c6ca", r=.34, m=.55), "polish": dict(c="#e2e4e7", r=.14, m=.9), "hide": dict(c="#9a1319", r=.7, m=0), "housing": dict(c="#3a3e43", r=.30, m=.4), "amber": dict(c="#ee7d0c", r=.2, m=0), "amber2": dict(c="#b85a05", r=.3, m=0), "lens2": dict(c="#c9ced3", r=.15, m=.35), "lens": dict(c="#f3e9d8", r=.15, m=0), "clear": dict(c="#aeb4ba", r=.2, m=.3), "plenum": dict(c="#d6d9dc", r=.4, m=.35), "caliper": dict(c="#b3121a", r=.35, m=.1), "mirror": dict(c="#20242a", r=.10, m=.6), "disc": dict(c="#5b5e63", r=.34, m=.4)}

if __name__ == "__main__":
    glow = [[-2.07 + MOVE, .651, s * z, .07, .07] for z in (.54, .717) for s in (1, -1)]
    build("pc/f40", "Ferrari F40, for a detailed view", dict(L=L, W=W, foot=.70, wsX=.945 + MOVE, glow=glow, mats=MATS), bodywork, canopy, extras, wheel,
        front=FRONT, rear=REAR, hi=(23000, 4600), lo=(5600, 1000, 2400), crease=1.7, move=MOVE, clear=True)
