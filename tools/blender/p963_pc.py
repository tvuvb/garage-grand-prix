"""Porsche 963 for the PC version: shaped from points measured in photos and written to js/models/pc/p963.js.

    venv/bin/python tools/blender/p963_pc.py [--view FILE.json]          (set up as for one1.py)

Seven photos of real cars were lined up with each other (wheels, lamp corners, end plates, latches), which gives the position of each
point in metres, to a centimetre or two. The curves below go through those points; colours follow the owner's die-cast car.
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

L, W, MOVE = 5.12, 2.00, -.030                                     # MOVE puts the middle of the car at x = 0
FX, RX, FR, RR = 1.55, -1.598, .347, .352                         # axles and tyre radii
FRONT, REAR = (FX, FR, .815, .290), (RX, RR, .800, .340)          # hub x, y, z and tyre width

# ── lower body: a broad low nose, tall wings with a valley beside the bonnet, a waist, and rear wings that stand over a low deck ──
XS = [2.60, 2.57, 2.47, 2.32, 2.15, 2.0, 1.85, 1.7, 1.55, 1.40, 1.28, 1.19, 1.10, .92, .62, .32, .05, -.18, -.38, -.58, -.80, -1.05, -1.32, -1.58, -1.80, -2.0, -2.2]
A = [0, .2, .38, .5, .58, .655, .72, .82, .92, 1]
NOSE = curve([(0, 0), (.2, .012), (.38, .075), (.5, .125), (.58, .165), (.655, .21), (.72, .25), (.82, .33), (.92, .45), (1, .68)])
NW = [1, .97, .88, .74, .58, .43, .29, .17, .08, 0]
HALF = curve([(2.6, .945), (1.92, .945), (1.55, .955), (1.25, .945), (1.12, .90), (.9, .865), (.4, .85), (.05, .85), (-.2, .875), (-.45, .905), (-.9, .93), (-1.2, .945), (-1.6, .965), (-1.9, .96), (-2.2, .94)])
LINES = [curve(p) for p in (
    [(2.60, .318), (2.57, .368), (2.52, .402), (2.3, .468), (2.1, .520), (1.9, .553), (1.7, .580), (1.43, .605), (1.1, .60), (.6, .60), (0, .59), (-.6, .55), (-1.2, .50), (-2.0, .442), (-2.2, .425)],
    [(2.588, .318), (2.558, .368), (2.505, .402), (2.3, .463), (2.1, .514), (1.9, .548), (1.7, .574), (1.43, .600), (1.1, .60), (.6, .60), (0, .59), (-.6, .55), (-1.2, .50), (-2.0, .442), (-2.2, .425)],
    [(2.525, .318), (2.498, .365), (2.44, .400), (2.3, .438), (2.1, .485), (1.9, .515), (1.7, .535), (1.43, .555), (1.1, .582), (.65, .60), (.3, .60), (0, .590), (-.3, .57), (-.6, .525), (-1.0, .50), (-1.5, .475), (-2.0, .442), (-2.2, .425)],
    [(2.475, .318), (2.45, .362), (2.39, .398), (2.25, .433), (2.05, .472), (1.85, .505), (1.7, .522), (1.5, .530), (1.3, .530), (1.1, .555), (.65, .597), (.3, .594), (0, .578), (-.3, .552), (-.6, .515), (-1.0, .492), (-1.5, .470), (-2.0, .442), (-2.2, .425)],
    [(2.435, .318), (2.41, .360), (2.34, .402), (2.2, .455), (2.05, .508), (1.9, .553), (1.7, .592), (1.5, .602), (1.35, .592), (1.2, .560), (1.08, .552), (.9, .568), (.6, .592), (.3, .588), (0, .567), (-.3, .540), (-.6, .515), (-.9, .505), (-1.2, .495), (-1.6, .472), (-2.0, .442), (-2.2, .425)],
    [(2.39, .318), (2.365, .358), (2.29, .412), (2.2, .478), (2.085, .555), (1.95, .618), (1.8, .672), (1.65, .698), (1.5, .705), (1.35, .688), (1.25, .648), (1.15, .582), (1.05, .555), (.9, .562), (.6, .587), (.3, .581), (0, .557), (-.2, .538), (-.4, .535), (-.6, .580), (-.8, .655), (-1.0, .715), (-1.2, .750), (-1.4, .764), (-1.65, .757), (-1.8, .730), (-1.95, .665), (-2.08, .565), (-2.2, .430)],
    [(2.35, .318), (2.325, .355), (2.25, .405), (2.17, .468), (2.085, .553), (1.95, .625), (1.8, .675), (1.65, .703), (1.5, .712), (1.35, .698), (1.25, .660), (1.17, .600), (1.06, .556), (.9, .562), (.6, .584), (.3, .574), (0, .548), (-.2, .528), (-.4, .528), (-.6, .588), (-.8, .660), (-1.0, .720), (-1.2, .755), (-1.4, .768), (-1.65, .758), (-1.8, .732), (-1.95, .670), (-2.08, .575), (-2.2, .455)],
    [(2.27, .318), (2.25, .350), (2.19, .392), (2.145, .425), (2.08, .505), (2.0, .580), (1.9, .640), (1.8, .680), (1.68, .705), (1.54, .717), (1.41, .714), (1.29, .690), (1.2, .645), (1.13, .580), (1.05, .553), (.9, .562), (.68, .580), (.4, .566), (.1, .542), (-.1, .520), (-.3, .510), (-.5, .540), (-.65, .592), (-.76, .640), (-.91, .695), (-1.1, .738), (-1.28, .757), (-1.48, .762), (-1.67, .747), (-1.83, .712), (-1.97, .655), (-2.08, .588), (-2.2, .490)],
    [(2.15, .318), (2.135, .350), (2.09, .390), (2.03, .462), (1.95, .545), (1.85, .610), (1.7, .680), (1.55, .701), (1.4, .694), (1.28, .660), (1.2, .605), (1.13, .550), (1.05, .535), (.9, .553), (.68, .572), (.4, .555), (.1, .528), (-.1, .500), (-.3, .485), (-.5, .505), (-.65, .550), (-.8, .602), (-1.0, .658), (-1.2, .700), (-1.4, .728), (-1.6, .733), (-1.74, .722), (-1.85, .692), (-2.0, .625), (-2.1, .570), (-2.2, .505)],
    [(1.92, .318), (1.91, .430), (1.88, .530), (1.8, .602), (1.7, .645), (1.55, .668), (1.4, .660), (1.28, .615), (1.2, .550), (1.13, .505), (1.05, .505), (.9, .535), (.68, .556), (.4, .540), (.1, .512), (-.1, .480), (-.3, .445), (-.5, .450), (-.7, .490), (-.9, .545), (-1.1, .600), (-1.3, .650), (-1.5, .678), (-1.65, .680), (-1.8, .655), (-1.95, .600), (-2.1, .540), (-2.2, .500)])]
DOWN = [0, .14, .36, .60, .82, 1]
LOW = curve([(1.95, .150), (1.1, .165), (0, .165), (-1.2, .175), (-1.95, .19), (-2.2, .20)])
WAIST = curve([(1.22, 0), (1.10, 1), (.0, 1), (-.22, .45), (-.45, 0)])                      # where the flank is hollowed out behind the front wheel
def btop(i, j):
    a = A[j]; x = XS[i] - (NOSE(a) * NW[i] if i < 10 else 0); return x, float(LINES[j](x)), a * HALF(x)
def bskirt(i, j, k):
    x, y, z = btop(i, j); d = DOWN[k]; I, J = len(XS) - 1, len(A) - 1; a = A[j]
    if i == I and j < J: return x + [0, .004, .06, .14, .20, .24][k], y + (.18 - y) * d, z
    if i == 0 and j < J: return x + [0, .008, .002, -.012, -.02, -.02][k], y + (.13 - y) * d, z
    w = float(WAIST(x)); zz = z + (1 - w) * [0, .022, .030, .026, .016, .0][k] + w * [0, -.03, -.20, -.29, -.27, -.14][k]; return x + ([0, .008, .0, -.01, -.01, -.01][k] if i == 0 else 0), y + (LOW(x) - y) * d, zz

# ── canopy: a round cockpit that runs back into a narrow spine ──
CX = [.875, .68, .42, .12, -.18, -.48, -.80, -1.12, -1.52, -2.04]
CA = [0, .3, .6, .83, 1]
CHALF = curve([(.875, .30), (.5, .312), (.1, .305), (-.3, .275), (-.6, .225), (-.95, .165), (-1.4, .10), (-2.04, .055)])
CY = curve([(.875, .921), (.70, .960), (.5, .988), (.3, 1.0), (.1, 1.0), (-.1, .990), (-.3, .965), (-.5, .915), (-.75, .815), (-.95, .720), (-1.2, .620), (-1.5, .545), (-2.04, .462)])
EDGE = curve([(.875, .038), (.5, .045), (0, .052), (-.5, .062), (-.95, .055), (-1.4, .03), (-2.04, .01)])                           # how far the roof falls towards its edge
ROUND = curve([(0, 0), (.3, .07), (.6, .28), (.83, .62), (1, 1)])
BASE = [curve([(0, 1.40), (.3, 1.385), (.6, 1.32), (.83, 1.20), (1, 1.03)]), curve([(0, .607), (1, .598)]), curve([(0, 0), (.3, .165), (.6, .315), (.83, .415), (1, .48)])]
FOOT = [1.03, .74, .43, .12, -.18, -.48, -.80, -1.12, -1.52, -2.04]
SIDEB = curve([(1.03, .48), (.6, .500), (.2, .495), (-.1, .478), (-.4, .435), (-.8, .355), (-1.2, .27), (-1.6, .19), (-2.04, .11)])
SIDEY = curve([(1.03, .596), (.6, .596), (.2, .590), (-.1, .580), (-.4, .555), (-.8, .515), (-1.2, .490), (-1.6, .467), (-2.04, .437)])
def ctop(i, j): a = CA[j]; x = CX[i] - (.05 * a * a if i == 0 else 0); return x, CY(x) - ROUND(a) * EDGE(x), a * CHALF(x)
def cskirt(i, j, k):
    x, y, z = ctop(i, j); t = [0, .1, .4, .7, 1][k]; a = CA[j]; I = len(CX) - 1
    if i == I: return x - .012 * t, y + (.43 - y) * t, z * (1 + .03 * t)
    if i == 0 and j < len(CA) - 1: bx, by, bz = (f(a) for f in BASE); b = -.004 + .012 * a
    else: bx = FOOT[i]; by, bz = SIDEY(bx), SIDEB(bx); b = curve([(1.1, .035), (0, .035), (-.6, .0), (-1.0, -.05), (-2.04, -.02)])(bx)
    s = np.sin(np.pi * t); n = np.array([(bx - x) * (i == 0), bz - z]); n = n / max(np.hypot(*n), 1e-6); return x + (bx - x) * t + n[0] * b * s * .5, y + (by - y) * t + b * s * .6, z + (bz - z) * t + n[1] * b * s

# ── outlines: side view (x, y), from above (x, z), from the front or back (z, y); a point given twice is a sharp corner ──
MOUTH = smooth_loop([(0, .296), (.35, .292), (.60, .286), (.664, .278), (.683, .255), (.683, .05), (.683, .05), (-.683, .05), (-.683, .05), (-.683, .255), (-.664, .278), (-.60, .286), (-.35, .292)], 4)

WELLF = smooth_loop([(1.205, .0), (1.205, .0), (1.207, .22), (1.222, .38), (1.268, .51), (1.345, .612), (1.46, .678), (1.59, .699), (1.72, .682), (1.835, .612), (1.905, .51), (1.938, .38), (1.944, .22), (1.940, .0), (1.940, .0)], 5)
WELLR = smooth_loop([(-1.925, .0), (-1.925, .0), (-1.924, .25), (-1.910, .40), (-1.862, .525), (-1.765, .640), (-1.65, .712), (-1.53, .744), (-1.42, .735), (-1.315, .678), (-1.245, .575), (-1.210, .43), (-1.202, .25), (-1.204, .0), (-1.204, .0)], 5)
def band(m, g, half, slot, where, size, only=None):              # as in the kit, but leaves the mesh alone where the line is not drawn
    for sg in (half, -half): m.cut(lambda P: np.where(where(P), g(P) + sg, 1.), size=size if sg > 0 else None)
    c = np.c_[m.mid(), np.zeros(len(m.T))]; h = (abs(g(c)) < half) & where(c); m.S[h & np.isin(m.S, only) if only else h] = slot
LAMP = smooth_loop([(.816, .385), (.797, .400), (.72, .405), (.630, .404), (.53, .400), (.462, .392), (.400, .374), (.366, .340), (.354, .312), (.354, .312), (.372, .303), (.475, .300), (.642, .290), (.745, .290), (.795, .303), (.814, .335)], 4)
PATCH = smooth_loop([(1.80, .848), (1.80, .848), (1.915, .820), (1.990, .790), (2.040, .742), (2.070, .690), (2.072, .640), (2.035, .598), (1.90, .575), (1.76, .578), (1.70, .605), (1.70, .69), (1.70, .69)], 4)
OPEN = smooth_loop([(1.30, .725), (1.33, .80), (1.40, .855), (1.574, .872), (1.72, .866), (1.829, .846), (1.829, .846), (1.846, .702), (1.846, .702), (1.70, .695), (1.50, .692), (1.36, .698)], 4)
PANEL = curve([(.66, 1.6), (.74, .66), (.80, .600), (.90, .535), (1.0, .490), (1.13, .405), (1.25, .368), (1.45, .343), (1.73, .305), (1.95, .281), (2.17, .255), (2.31, .238), (2.42, .212), (2.48, .188), (2.53, .15)])      # edge of the red bonnet panel, then of the red body
SWEEP = curve([(-.56, .0), (-.498, .170), (-.38, .30), (-.259, .412), (-.174, .485), (-.05, .518), (.113, .539), (.517, .562), (.785, .573)])      # top of the black flank
BANDHI, BANDLO = curve([(-1.23, .300), (-1.0, .395), (-.680, .498), (-.44, .552)]), curve([(-1.23, .245), (-1.0, .345), (-.661, .460), (-.42, .522)])
TAIL = curve([(.44, -2.10), (.469, -2.057), (.613, -1.866), (.66, -1.807), (.8, -1.77), (.99, -1.73)])                    # behind it the rear wings are black
SLOT = curve([(.62, .535), (.9, .488), (1.127, .418), (1.35, .392), (1.51, .392)])
def wells(b, depth=.05, size=.03):                                 # wheel openings, flatter on top than a circle, with a lip turned inwards
    for poly in (WELLF, WELLR):
        h = b.cut(lambda P: np.maximum(side(poly)(P), .84 - P[:, 2]), size=size); E = b.rim(h); rest = b.T[~h]; have = {(int(t[(i + 1) % 3]), int(t[i])) for t in rest for i in range(3)}; b.drop(h); E = np.array([e for e in E if e in have])
        a, c = b.P[E[:, 0]], b.P[E[:, 1]]; k = len(a); q = np.arange(k); inn = np.array([0, 0, -depth]); b.add(Mesh(np.vstack([a, c, a + inn, c + inn]), None, np.vstack([np.c_[q, q + k, q + 2 * k], np.c_[q + k, q + 3 * k, q + 2 * k]]), "black"))

def bodywork():
    b = shell(*cage(len(XS) - 1, len(A) - 1, 5, btop, bskirt), 2, "paint"); clean = Mesh(b.P, b.N, b.T, b.S, b.U)
    b.cut(lambda P: np.maximum(P[:, 2] - PANEL(P[:, 0]), P[:, 0] - 2.528), "coat", size=.03)
    b.cut(lambda P: np.maximum.reduce([P[:, 1] - SWEEP(P[:, 0]), P[:, 0] - 1.12, .45 - P[:, 2]]), "jet", size=.03)
    b.cut(lambda P: np.maximum.reduce([P[:, 1] - BANDHI(P[:, 0]), BANDLO(P[:, 0]) - P[:, 1], P[:, 0] + .45, .6 - P[:, 2]]), "jet", ["coat"], .025)      # the stripe that starts at the rear wheel
    b.cut(lambda P: np.maximum.reduce([abs(P[:, 2] - curve([(-.45, .705), (-.25, .645), (-.05, .610), (.3, .618), (.5, .575), (.66, .535)])(P[:, 0])) - curve([(-.45, .040), (-.05, .026), (.3, .016), (.66, .009)])(P[:, 0]), P[:, 0] - .66, -.452 - P[:, 0], .48 - P[:, 1]]), "jet", ["coat"], .025)
    for line in ([(-2.16, .545), (-1.8, .500), (-1.4, .475), (-1.0, .470), (-.7, .490), (-.4, .505)], [(-2.16, .33), (-1.8, .275), (-1.4, .245), (-1.0, .262), (-.7, .33)]):
        band(b, lambda P: P[:, 2] - curve(line)(P[:, 0]), .009, "jet", lambda P: (P[:, 0] < line[-1][0]) & (P[:, 1] > .4) & (P[:, 0] > -2.165), .05, ["coat"])
    band(b, lambda P: P[:, 2] - curve([(-1.62, .672), (-1.3, .668), (-1.05, .672), (-.80, .690), (-.62, .72)])(P[:, 0]), .010, "jet", lambda P: (P[:, 0] < -.60) & (P[:, 0] > -1.62) & (P[:, 1] > .5), .035, ["coat"])
    b.cut(lambda P: np.minimum(P[:, 0] - TAIL(P[:, 2]), P[:, 0] + 2.165), "jet", ["coat"], .03)
    b.cut(lambda P: np.maximum.reduce([-1.735 - P[:, 0], P[:, 0] + 1.535, .645 - P[:, 2], P[:, 2] - .805, .6 - P[:, 1]]), "paint", ["coat", "jet"], .03)      # a white patch for the louvres
    for k in range(4): z = .0245 + .049 * k; band(b, lambda P: P[:, 2] - z * curve([(1.25, 1.50), (1.6, 1.40), (2.1, 1.20), (2.53, 1.0)])(P[:, 0]), .0036, "paint", lambda P: (P[:, 0] > 1.2) & (P[:, 0] < 2.528) & (P[:, 1] > .30), .05, ["coat"])
    b.cut(lambda P: np.maximum(abs(P[:, 2] - SLOT(P[:, 0])) - curve([(.62, .004), (.9, .012), (1.2, .012), (1.45, .008), (1.51, .001)])(P[:, 0]), abs(P[:, 0] - 1.065) - .44), "jet", size=.02)
    b.cut(lambda P: np.maximum.reduce([P[:, 1] - curve([(1.88, .345), (2.0, .326), (2.08, .314), (2.19, .312), (2.24, .286), (2.30, .267), (2.37, .268)])(P[:, 0]), .60 - P[:, 2], 1.8 - P[:, 0]]), "coat", ["paint"], .025)
    b.cut(above(PATCH, .45), "coat", ["paint"], .02)
    wells(b)
    h = b.cut(above(OPEN, .45), "x", size=.018); b.pocket(h, move(0, -.020, 0), "black", "gone"); b.drop(b.S == "gone")            # the tyre shows through
    band(b, lambda P: sdf(LAMP, P[:, 2], P[:, 1]) - .022, .0011, "seam", lambda P: P[:, 0] > 1.98, .03, ["paint"])
    h = b.cut(front(LAMP, 1.95), "lampbox", size=.018); cover = b.take(h); cover.S[:] = "cover"; b.pocket(h, move(-.055, -.004, -.004), "black", "dark")
    h = b.cut(front(MOUTH, 1.9), "x", size=.03); b.pocket(h, move(-.34, .0, 0), "dark", "dark")
    band(b, lambda P: P[:, 2] - curve([(2.545, .335), (2.42, .385), (2.2, .43), (1.95, .455), (1.7, .470)])(P[:, 0]), .0012, "seam", lambda P: (P[:, 0] > 1.6) & (P[:, 1] > .30), .035, ["paint"])
    c = b.mid(); b.drop((c[:, 0] > -.50) & (c[:, 0] < SCREEN(c[:, 2]) - .06) & (c[:, 2] < SIDEB(c[:, 0]) - .05) & (c[:, 1] > .5))      # open under the glass
    return b.clean(), cover, clean

SCREEN = curve([(0, 1.40), (.165, 1.385), (.315, 1.32), (.415, 1.20), (.48, 1.03)])                 # foot of the windscreen
HEAD = curve([(0, .888), (.1, .884), (.218, .859), (.30, .80), (.37, .70)])                         # top edge of the black above the windscreen
PILLAR = curve([(.76, .305), (.80, .335), (.90, .402), (.99, .436), (1.06, .455), (1.3, .47)])
BLACK = smooth_loop([(-.335, .650), (-.335, .650), (-.300, .757), (-.235, .807), (-.167, .845), (0, .893), (.25, .914), (.55, .917), (.75, .912), (1.0, .905), (1.0, .905), (1.05, .616), (1.05, .616), (.512, .616), (.146, .619), (-.110, .640)], 5)
DOOR = smooth_loop([(.10, .862), (.20, .876), (.40, .884), (.565, .884), (.63, .850), (.668, .775), (.685, .712), (.685, .712), (.52, .692), (.323, .688), (.22, .705), (.15, .765)], 4)
def canopy():
    c = shell(*cage(len(CX) - 1, len(CA) - 1, 4, ctop, cskirt), 2, "coat"); smooth = Mesh(c.P, c.N, c.T, c.S, c.U)
    for k in (.16, .43, .70): band(c, lambda P: P[:, 2] - k * CHALF(P[:, 0]), .0065, "jet", lambda P: (P[:, 0] < .89) & (P[:, 0] > -1.9) & (P[:, 1] > CY(P[:, 0]) - .09), .03)      # stripes that run back from the windscreen
    band(c, lambda P: P[:, 1] - curve([(-1.0, .555), (-.897, .575), (-.621, .722), (-.360, .850), (-.13, .922), (.1, .945)])(P[:, 0]), .008, "jet", lambda P: (P[:, 0] < .05) & (P[:, 0] > -.98) & (P[:, 2] > .15), .03, ["coat"])
    c.cut(lambda P: np.maximum(sdf(BLACK, P[:, 0], P[:, 1]), .20 - P[:, 2]), "mirror", size=.03)
    c.cut(lambda P: HEAD(P[:, 2]) - P[:, 0], "mirror", size=.03)
    c.cut(lambda P: np.maximum.reduce([P[:, 2] - PILLAR(P[:, 0]), curve([(0, 1.025), (.13, 1.022), (.327, .925), (.40, .86)])(P[:, 2]) - P[:, 0], P[:, 0] - SCREEN(P[:, 2]) + .030]), "window", size=.03)
    c.cut(lambda P: np.maximum(sdf(DOOR, P[:, 0], P[:, 1]), .25 - P[:, 2]), "window", size=.025)
    c.cut(lambda P: np.maximum(np.hypot(P[:, 0] + .150, P[:, 1] - .735) - .052, .25 - P[:, 2]), "dark", size=.02)
    band(c, lambda P: P[:, 0] - curve([(.60, .775), (.72, .765), (.84, .725), (.92, .64)])(P[:, 1]), .002, "dark", lambda P: (P[:, 2] > .30) & (P[:, 1] > .62) & (P[:, 1] < .915), .03, ["mirror"])
    band(c, lambda P: P[:, 0] - curve([(.60, .035), (.75, .02), (.92, .06)])(P[:, 1]), .002, "dark", lambda P: (P[:, 2] > .30) & (P[:, 1] > .62) & (P[:, 1] < .90), .03, ["mirror"])
    LINING[:] = [lining(c, lambda p: p[:, 0] > -.42)]
    return c.clean(), smooth

# ── cabin, seen through the glass of the player's car; the driver sits left of the middle ──
LINING = []; DY, SEAT = -.105, .19
def cabin(top):
    m = Mesh()
    for q in LINING: m.add(q)
    rim = path((1.31, 0), (1.29, .17), (1.23, .30), (1.13, .39), (1.0, .425), (.6, .44), (.2, .43), (-.1, .41), (-.38, .36), n=4)
    m.add(tub(rim, lambda x: float(SIDEY(x)) + .005)); m.add(facing(grid([[(x, float(SIDEY(x)) + dy, float(SIDEB(x)) - dz) for dy, dz in ((-.03, .075), (.012, .012))] for x in (1.0, .8, .6, .4, .2, 0, -.2, -.36)], "trim"), (.4, 2, 0)))
    m.add(facing(grid([[(1.30, .15, z), (.5, .15, z), (-.40, .15, z)] for z in (0, .2, .42)], "dark"), (.4, 2, 0))); m.add(facing(grid([[(-.36 - .05 * t, .15 + (top(-.42, z) - .035 - .15) * t, z) for t in (0, .5, 1)] for z in (0, .1, .2, .28, .36)], "trim"), (.6, .6, 0)))
    m.add(dash(SCREEN, (0, .08, .16, .24, .32, .38), 1.0, .635)); m.add(box((-.05, .15, 0), (.95, .34, .035), "dash"))
    q = seat(0, DY, SEAT, "red"); q.P[:, 2] = np.clip(q.P[:, 2], .02, .42); m.add(q)
    low = lambda pts: [(x, min(y, float(top(x, z)) - .030), z) for x, y, z in pts]; m.add(tube(low(path((1.0, .70, .43), (.80, .85, .36), (.5, .95, .29), (.1, .97, .28), (-.25, .93, .25))), .013, "cage", 8)); m.add(tube(low(path((-.30, .20, .36), (-.30, .60, .36), (-.30, .82, .28), (-.30, .93, .16), (-.30, .95, 0))), .015, "cage", 8))
    return m, driver(0, DY, -SEAT, "red").add(wiper(top, path((1.352, .01), (1.30, .012), (1.22, .02)), path((1.340, .035), (1.24, .030), (1.10, .025), (.98, .02))))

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
rect = (np.array([(-1, -.5), (1, -.5), (1, .5), (-1, .5)], float), np.array([(0, 1, 2), (0, 2, 3)]))
crest = lambda k: (np.array([(-.5, .55), (.5, .55), (.5, -.1), (0, -.55), (-.5, -.1)], float) * k, np.array([(0, 3, 2), (0, 2, 1), (0, 4, 3)]))
def michelin(m, hit, at, right, up, h, way): words(m, hit, rect, "blue", at, right, up, h, 2.3, way, lift=.003); r = unit(np.array([right], float))[0]; words(m, hit, rect, "yellow", np.array(at) - r * h * 2.0, right, up, h, .3, way, lift=.0045); words(m, hit, "MICHELIN", "white", np.array(at) + r * h * .3, right, up, h * .52, 1.15, way, lift=.006)
def heuer(m, hit, at, right, up, h, way):
    u = unit(np.array([up], float))[0]; words(m, hit, crest(1), "white", at, right, up, h, 1, way, lift=.003); words(m, hit, crest(.86), "red", at, right, up, h, 1, way, lift=.0045); words(m, hit, rect, "green", np.array(at) + u * h * .28, right, up, h * .36, 1.19, way, lift=.006)
    words(m, hit, "TAG", "white", np.array(at) + u * h * .28, right, up, h * .24, 1.1, way, lift=.0075); words(m, hit, "HEUER", "white", np.array(at) - u * h * .06, right, up, h * .22, .95, way, lift=.0075)

# ── parts bolted on ──
def extras(clean, roof):
    ray = finder(clean, roof, flipz(clean), flipz(roof)); body = finder(clean); top = lambda x, z: ray((x, 3, max(abs(z), .002)), (0, -1, 0))[1]; low = lambda x, z: body((x, 3, max(z, .002)), (0, -1, 0))[1]; m, fine, one = Mesh(), Mesh(), Mesh()
    rimline = path((2.385, 0), (2.38, .30), (2.345, .55), (2.28, .76), (2.19, .90), (2.02, .962), (1.835, .975)); m.add(outward(prism([tuple(p) for p in rimline] + [(1.835, .60), (1.90, 0)], lambda u, v, w: (u, .085 + w, v), "carbon", .016)))
    m.add(blade(np.array([(2.30, .100, .74), (2.19, .102, .885), (2.02, .108, .948), (1.84, .125, .968)]), np.array([(2.30, .092, .72), (2.19, .092, .86), (2.02, .092, .92), (1.84, .092, .94)]), .010, "carbon"))
    for z in (.12, .36, .58): m.add(box((2.02, .10, z), (2.36 - .25 * z * z, .285, z + .012), "black"))
    m.add(box((2.05, .185, 0), (2.27, .197, .66), "dark")); m.add(box((2.538, .312, .262), (2.560, .342, .308), "dark"))
    # floor, and the pod behind the front wheel: white at the front, black behind
    m.add(prism([(1.20, 0), (1.20, .93), (.3, .915), (-.5, .92), (-1.20, .955), (-1.22, 0)], lambda u, v, w: (u, .070 + w, v), "dark", .035))
    pod = lambda x, t: [(x, y, z) for y, z in ((.105, .55), (.105, .905), (.35, .925), (t - .025, .920), (t - .006, .905), (t, .87), (t, .55))]
    m.add(flat(outward(grid([pod(x, t) for x, t in ((1.165, .632), (1.02, .616), (.90, .588), (.79, .566))], "paint", caps=True, closed=True)), 50)); m.add(flat(outward(grid([pod(x, t) for x, t in ((.79, .564), (.72, .552), (.56, .524), (.44, .468), (.40, .40))], "jet", caps=True, closed=True)), 50))
    m.add(box((.50, .19, .918), (.74, .45, .929), "carbon"))
    # fin, end plates, wing
    m.add(prism([(-.42, .935), (-.905, .937), (-1.09, 1.012), (-1.20, 1.066), (-1.26, 1.085), (-1.76, 1.098), (-2.26, 1.096), (-2.325, 1.075), (-2.352, 1.03), (-2.372, .94), (-2.25, .955), (-2.16, .93), (-2.09, .85), (-2.05, .70), (-2.02, .44), (-1.0, .44), (-.42, .80)], lambda u, v, w: (u, v, -.006 + w), "black", .012))
    ep = [(-2.52, 1.098), (-2.17, 1.095), (-2.155, 1.08), (-2.15, .72), (-2.12, .65), (-2.03, .625), (-1.84, .69), (-1.83, .52), (-1.90, .30), (-1.94, .10), (-2.05, .085), (-2.38, .10), (-2.42, .14), (-2.42, .325), (-2.375, .335), (-2.33, .30), (-2.245, .282), (-2.36, .52), (-2.47, .68), (-2.525, .82)]
    plate = lambda v: .895 + .075 * np.clip((.85 - v) / .5, 0, 1); ends = outward(prism(ep, lambda u, v, w: (u, v, plate(v) + w), "black", .018)); m.add(ends)
    foil = [(0, 0), (.01, .012), (.05, .022), (.12, .026), (.20, .022), (.27, .012), (.27, .006), (.20, .006), (.12, 0), (.05, -.012), (.01, -.010)]
    def wing(x0, y0, k, tilt): c, s = np.cos(tilt), np.sin(tilt); return outward(grid([[(x0 - k * (u * c - v * s), y0 + k * (u * s + v * c), z) for u, v in foil] for z in (0, .3, .6, .895)], "black", closed=True, caps=True))
    wings = Mesh().add(wing(-2.13, .875, .95, .12)).add(wing(-2.36, .945, .60, .35)); m.add(wings)
    # tail: deck lip with the light across it, box, beam, diffuser
    m.add(outward(prism([(-2.12, 0), (-2.12, .87), (-2.225, .87), (-2.235, 0)], lambda u, v, w: (u, .385 + w, v), "black", .048)))
    for y in (.399, .423): m.add(tube([(-2.238, y, 0), (-2.236, y, .4), (-2.229, y, .855)], .0055, "tail2", 6))
    m.add(box((-2.17, .17, 0), (-2.12, .39, .62), "black")); m.add(box((-2.26, .315, 0), (-2.10, .338, .46), "carbon")); m.add(box((-2.185, .262, 0), (-2.165, .286, .055), "tail")); m.add(box((-2.20, .20, .13), (-2.16, .30, .42), "dark"))
    m.add(facing(grid([[(-1.72 - .62 * t, .09 + .19 * t ** 1.8, z) for t in np.linspace(0, 1, 7)] for z in (0, .25, .45)], "carbon"), (-3, -1, 0)))
    for z in (.115, .455, .665): m.add(outward(prism([(-1.80, .080), (-2.36, .10), (-2.40, .16), (-2.36, .31), (-2.10, .335), (-1.85, .20)], lambda u, v, w: (u, v, z + w), "carbon", .011)))
    m.add(outward(prism([(-1.95, .455), (-1.95, .96), (-2.38, .955), (-2.38, .455)], lambda u, v, w: (u, .088 + w, v), "dark", .012))); m.add(tube([(-2.17, .345, .50), (-2.33, .13, .86)], .007, "steel2", 6))
    # dark walls round the wheels, always under the skin; the front ones are open on top
    for poly, zi, skip in ((WELLF, .655, True), (WELLR, .615, False)):
        arc = [(x + .012 * np.sign(x - (FX if x > 0 else RX)), max(y, .09) + (.010 if y > .3 else 0)) for x, y in poly]; rows = [[(x, min(y, float(low(x, z)) - .014), z) for x, y in arc] for z in (.925, .85, .76, .68, zi)]
        if skip: q = [i for i, (x, y) in enumerate(arc) if x < 1.30]; r = [i for i, (x, y) in enumerate(arc) if x > 1.88]; m.add(grid([[w[i] for i in q] for w in rows], "dark")); m.add(grid([[w[i] for i in r] for w in rows], "dark"))
        else: m.add(grid(rows, "dark"))
        m.add(grid([[(x, .09, zi) for x, _, _ in rows[-1]], rows[-1]], "dark"))
    # hidden inside the front tyres; the driver's view hides the wheels and would show the road through the openings
    m.add(outward(grid([[(FX + r * np.sin(t), FR + r * np.cos(t), .815 + e * (.10 - .03 * abs(t))) for t in np.linspace(-1.9, 1.9, 21)] for r, e in ((.215, -1), (.322, -1), (.322, 1), (.215, 1))], "dark")))
    # roof: scoop, strakes; vents beside the fin; mirrors
    st = [(.235, .105, .072), (.10, .104, .070), (-.08, .095, .066), (-.28, .078, .076), (-.50, .052, .062), (-.74, .016, .110)]
    rows = [[(x, top(x, w * np.sin(t)) - .010 + h * max(0, np.cos(t)) ** .5, w * np.sin(t)) for t in np.linspace(0, np.pi / 2, 10)] for x, w, h in st]; m.add(up(grid(rows, "black"))); m.add(grid([[(.225, p[1] - .008, p[2] * .9) for p in rows[0]], [(.225, .98, p[2] * .9) for p in rows[0]]], "dark"))
    sx = np.linspace(.80, .04, 9); m.add(blade(np.array([(x, top(x, .205) + .032 * np.sin(np.pi * min(1, 1.15 * (.80 - x) / .76 + .02)) ** .5 + .002, .205) for x in sx]), np.array([(x, top(x, .20) - .006, .20) for x in sx]), .010, "black"))
    vx = [(-.98, .008, .002), (-1.05, .040, .030), (-1.15, .055, .042), (-1.27, .052, .036), (-1.36, .038, .020)]; m.add(up(grid([[(x, top(x, .145 + w * np.cos(t)) - .004 + h * np.sin(t), .145 + w * np.cos(t)) for t in np.linspace(0, np.pi, 10)] for x, w, h in vx], "black"))); m.add(facing(grid([[(-1.358, top(-1.36, .145 + .034 * np.cos(t)) - .004 + f * .018 * np.sin(t), .145 + .034 * np.cos(t)) for t in np.linspace(0, np.pi, 8)] for f in (0, 1)], "dark"), (-3, 1, .145)))
    mp = [[(.985 + sx, .742 + .042 * q * np.sign(np.sin(t)) * abs(np.sin(t)) ** .6, .850 + .074 * q * np.sign(np.cos(t)) * abs(np.cos(t)) ** .6) for t in np.linspace(0, 2 * np.pi, 18, endpoint=False)] for sx, q in ((.165, .10), (.145, .45), (.09, .80), (.02, .98), (-.06, 1.0), (-.10, .95))]; m.add(outward(grid(mp, "mirror", closed=True, caps=True))); m.add(blade(np.array([(1.01, .55, .815), (1.00, .71, .840)]), np.array([(.93, .55, .810), (.94, .71, .835)]), .012, "mirror"))
    # lamps: two rows of two bright modules behind the cover, each a stack of thin bars
    fx = lambda y, z: body((4, y, z), (-1, 0, 0)); at = lambda z, y, d: np.array(fx(y, z)) - np.array([d, 0, 0])
    for z0, z1, y0 in ((.60, .775, .368), (.42, .575, .362), (.60, .775, .322), (.40, .575, .322)):
        zz = np.linspace(z0, z1, 6); m.add(blade(np.array([at(z, y0 + .013, .020) for z in zz]), np.array([at(z, y0 - .013, .020) for z in zz]), .004, "black"))
        for dy in (-.0065, .0065): m.add(tube([at(z, y0 + dy, .015) for z in zz], .0032, "lamp", 6))
    fine.add(tube([at(z, y, .002) for z, y in np.vstack([LAMP, LAMP[:1]])], .0022, "dark", 5, caps=False))
    for x, z in ((1.768, .231), (1.93, .470)): p = np.array([x, top(x, z), z]); fine.add(tube([p - [0, .004, 0], p + [0, .002, 0]], .011, "nut", 10))
    fine.add(tube([(1.418, top(1.42, 0) + .002, 0), (1.418, top(1.42, .12) + .002, .12)], .010, "dark", 6))
    for x0, step, z0, z1 in ((-1.705, .037, .665, .785), (1.733, .030, .612, .678)):      # louvres on the rear and front wings
        for k in range(4): x = x0 + step * k; m.add(up(grid([[(x + dx, low(x + dx, z) + dy, z) for z in np.linspace(z0, z1, 5)] for dx, dy in ((-.009, .004), (.009, .004))], "dark")))
    # lettering
    hit = lambda o, d: ray(tuple(o), tuple(d)); W_ = finder(wings, flipz(wings)); whit = lambda o, d: W_(tuple(o), tuple(d)); down = (0, -1, 0); E_ = finder(ends, flipz(ends)); ehit = lambda o, d: E_(tuple(o), tuple(d))
    words(one, hit, "PORSCHE", "white", (.945, .87, 0), (0, 0, -1), (-.80, .60, 0), .044, 1.95, (-.6, -.8, 0), bold=.02)
    words(one, hit, "Ansys", "white", (1.98, .52, 0), (0, 0, -1), (-1, 0, 0), .070, 1.05, down, bold=.03); heuer(one, hit, (1.74, .55, 0), (0, 0, -1), (-1, 0, 0), .115, down)
    words(one, hit, crest(1), "gold", (2.455, .42, 0), (0, 0, -1), (-1, 0, 0), .042, .8, down)
    words(one, whit, "PORSCHE", "white", (-2.27, .91, 0), (0, 0, 1), (1, 0, 0), .110, 2.25, down, bold=.02, size=.06)
    words(one, None, "PORSCHE", "white", (-2.2445, .411, 0), (0, 0, 1), (0, 1, 0), .036, 1.55, bold=.0)
    for d in (1, -1):
        w = (0, 0, -d); r = (d, 0, 0); u = (0, 1, 0)
        words(one, None, "PORSCHE", "white", (-1.83, 1.035, d * .0095), r, u, .074, 2.05, bold=.02); words(one, None, "963", "white", (-1.60, .940, d * .0095), r, u, .070, 1.55, bold=.02)
        for text, y, x, h in (("Ansys", 1.045, -2.335, .050), ("PUMA", .960, -2.335, .046), ("Mobil 1", .880, -2.330, .046)): words(one, ehit, text, "white", (x, y, d * 1.0), r, u, h, 1.1, w, bold=.03, size=.06)
        heuer(one, ehit, (-2.31, .785, d), r, u, .085, w); michelin(one, ehit, (-2.13, .165, d), r, u, .052, w); words(one, ehit, "Multimatic", "white", (-2.13, .235, d), r, u, .036, .95, w)
        words(one, hit, "PENSKE", "white", (-1.035, .575, d * .95), r, (0, .97, -d * .2), .060, 1.02, w, .2, .035, .011)
        words(one, hit, "Ansys", "white", (-.995, .69, d * .775), (d * .97, -.24, 0), (0, .6, -d * .8), .085, 1.05, (0, -.75, -d * .66), bold=.03, lift=.010)
        words(one, hit, "PENSKE", "ink", (2.150, .47, d * .625), (d * .33, 0, -1), (-1, 0, -d * .33), .060, .98, (-.35, -.94, 0), .2, .035, .013)
        words(one, hit, "TAGHeuer", "white", (.49, .60, d * .55), r, (0, .5, -d), .036, 1.0, (0, -.8, -d * .6), bold=.03)
        words(one, hit, "Mobil 1", "white", (2.09, .282, d * .90), (d * .86, 0, -.5), u, .032, 1.0, (-.5, 0, -d * .86), bold=.03) if d > 0 else words(one, hit, "Mobil 1", "white", (2.09, .282, d * .90), (-.86, 0, -.5), u, .032, 1.0, (-.5, 0, .86), bold=.03)
        michelin(one, hit, (2.08, .215, d * .90), (d * .86, 0, -.5), u, .036, (-.5, 0, -d * .86)); heuer(one, hit, (2.285, .205, d * .745), (d * .62, 0, -.78), u, .080, (-.78, 0, -d * .62))
        words(one, hit, "Mobil 1", "white", (-.12, 1.03, d * .085), r, (0, .9, -d * .4), .034, 1, (0, -.4, -d * .9), bold=.03)
    inside, his = cabin(top); fine.add(inside); one.add(his)
    m.P[:, 2] = np.maximum(m.P[:, 2], 0); return m, fine, one
up = lambda m: m if m.N[:, 1].sum() > 0 else Mesh(m.P, -m.N, m.T[:, ::-1], m.S)

def wheel(R, w, hi):                                               # about the hub, outer face towards +z
    n, lip, z = 72 if hi else 28, .250, w / 2; m = Mesh()
    m.add(lathe([(lip - .004, z - .014), (lip + .010, z - .005), (R - .034, z), (R - .020, z - .007), (R - .010, z - .020), (R - .002, z - .042), (R, z - .07), (R, -z + .05), (R - .01, -z + .012), (lip, -z)] if hi else [(lip, z - .008), (R - .04, z), (R - .008, z - .022), (R, z - .06), (R, -z + .02), (lip, -z)], "tyre", n))
    m.add(lathe([(lip + .002, z - .012), (lip - .008, z - .008), (lip - .016, z - .022), (lip - .022, z - .07), (lip - .032, -z + .03)] if hi else [(lip + .002, z - .010), (lip - .016, z - .012), (lip - .03, z - .08)], "rim", n)); m.add(lathe([(lip - .02, -z + .05), (.02, -z + .05)] if hi else [(lip - .01, z - .085), (.02, z - .085)], "dark", n // 2))
    for k in range(12 if hi else 6):                               # six spokes that fork on their way out
        e, rows = (1 if k % 2 else -1) if hi else 0, []; t0 = (k // 2 if hi else k) * np.pi / 3 + .3
        for r, half, th, dz in ((.030, .012, .026, -.050), (.10, .011, .022, -.040), (.17, .010, .019, -.030), (lip - .025, .010, .016, -.020), (lip - .008, .013, .014, -.017)) if hi else ((.030, .014, .022, -.045), (lip - .012, .022, .012, -.018)):
            t = t0 + e * (.055 + .24 * ((r - .03) / (lip - .038)) ** 1.5); c, s = np.cos(t), np.sin(t); rows.append([(r * c - a * half * s, r * s + a * half * c, z + dz + b * th * .5) for a, b in ((-1, -1), (-.8, .75), (.8, .75), (1, -1))])
        g = grid(rows, "rim", closed=True); g = g if (g.N[:, 2] * (g.P[:, 2] - z + .05)).sum() > 0 else Mesh(g.P, -g.N, g.T[:, ::-1], g.S); m.add(flat(g, 50))
    m.add(outward(tube([(0, 0, z - .085), (0, 0, z - .030)], .040, "rim", 10 if hi else 6))); m.add(outward(tube([(0, 0, z - .035), (0, 0, z - .010)], [.030, .024], "nut", 6)))
    ring = lambda a, b, r0, r1, slot, q: m.add(facing(grid([[(r * np.cos(t), r * np.sin(t), z + .0018) for r in (r0, r1)] for t in np.linspace(a, b, q)], slot), (0, 0, 9)))      # blue sidewall markings with yellow ends
    for a in (.6, .6 + np.pi): ring(a, a + 1.15, lip + .016, R - .036, "blue", 14 if hi else 6); ring(a - .13, a - .005, lip + .016, R - .036, "yellow", 3)
    if hi: m.add(brake(z, .195)); m.add(caliper(z, .195, rear=w >= .3))
    return m

MATS = {**PC_MATS, "paint": dict(c="#DADDE0", r=.24, m=.0, paint=1), "coat": dict(c="#BC0C14", r=.24, m=.0, paint=1), "jet": dict(c="#08090b", r=.26, m=.0, paint=1), "red": dict(c="#D3141B", r=.35, m=.0), "white": dict(c="#eef0f1", r=.4, m=0), "black": dict(c="#0b0c0e", r=.28, m=.05), "rim": dict(c="#17191c", r=.35, m=.4), "ink": dict(c="#0c0d0f", r=.4, m=0), "blue": dict(c="#1c56c4", r=.5, m=0), "yellow": dict(c="#f6c81c", r=.5, m=0), "green": dict(c="#0c7a4a", r=.5, m=0), "seam": dict(c="#8b8f94", r=.6, m=0), "disc": dict(c="#3b3e42", r=.45, m=.3), "gold": dict(c="#c9a045", r=.4, m=.3)}

if __name__ == "__main__":
    glow = [[-2.25 + MOVE, .411, s * z, .24, .05] for z in (.12, .36, .60, .80) for s in (1, -1)]
    build("pc/p963", "Porsche 963 for the PC version", dict(L=L, W=W, foot=.62, wsX=1.40 + MOVE, glow=glow, mats=MATS), bodywork, canopy, extras, wheel,
        front=FRONT, rear=REAR, hi=(23600, 4600), lo=(6400, 1100, 2600), crease=1.7, move=MOVE, clear=True)
