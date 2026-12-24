"""McLaren P1 GTR for the PC version: shaped from points measured in photos and written to js/models/pc/p1gtr.js.

    venv/bin/python tools/blender/p1gtr_pc.py [--view FILE.json]          (set up as for one1.py)

Seven photos of real cars were lined up with each other (wheels, window corners, bolts, wing tips), which gives the position of each
point in metres, to a centimetre or two. The curves below go through those points. The phone keeps its own lighter model (p1gtr.py).
"""
import sys
from pathlib import Path
import bpy                                                        # first: mathutils comes with it
import numpy as np
sys.path.insert(0, str(Path(__file__).parent))
from carkit import *

L, W, MOVE = 4.77, 2.04, -.165                                     # MOVE puts the middle of the car at x = 0
FX, RX, FR, RR = 1.36, -1.31, 0.330, 0.345                        # axles and tyre radii
AF, AR = 0.352, 0.368                                             # wheel arch radii

# ── lower body: long low nose, high wings, a rear that narrows round the wheels ──
XS = [2.49, 2.42, 2.28, 2.10, 1.90, 1.70, 1.52, 1.36, 1.18, .92, .60, .25, -.10, -.45, -.78, -1.05, -1.33, -1.58, -1.80, -2.05]
A = [0, .26, .45, .60, .73, .86, 1]
NOSE, TAIL = curve([(0, 0), (.26, .03), (.45, .105), (.60, .19), (.73, .29), (.86, .40), (1, .58)]), curve([(0, 0), (.45, .0), (.60, .04), (.73, .10), (.86, .19), (1, .30)])
NW, TW = [1, 1, .95, .8, .6, .35, .15, 0], [0, .1, .3, .6, 1]
HALF = curve([(1.95, .93), (1.8, .94), (1.6, .945), (1.36, .945), (1.1, .925), (.9, .90), (.6, .885), (.3, .89), (0, .925), (-.3, .92), (-.6, .90), (-1.0, .915), (-1.35, .93), (-1.6, .91), (-1.75, .87), (-1.9, .80), (-2.05, .73)])
LINES = [(0, curve([(2.49, .395), (2.47, .420), (2.427, .445), (2.31, .511), (2.14, .597), (1.98, .666), (1.75, .720), (1.58, .738), (1.3, .75), (.6, .73), (0, .74), (-.6, .78), (-1.2, .80), (-1.7, .72), (-2.05, .64)])),
    (.26, curve([(2.46, .390), (2.44, .415), (2.365, .470), (2.25, .530), (2.1, .605), (1.95, .668), (1.75, .715), (1.55, .735), (1.3, .745), (.6, .73), (0, .74), (-.6, .78), (-1.2, .80), (-1.7, .72), (-2.05, .64)])),
    (.45, curve([(2.385, .382), (2.36, .410), (2.29, .462), (2.2, .52), (2.1, .575), (1.95, .64), (1.75, .70), (1.5, .728), (1.2, .73), (.6, .72), (0, .74), (-.6, .81), (-1.2, .81), (-1.7, .735), (-2.05, .65)])),
    (.60, curve([(2.30, .390), (2.285, .420), (2.245, .482), (2.15, .56), (2.0, .64), (1.8, .70), (1.55, .720), (1.3, .72), (1.1, .725), (.6, .72), (0, .77), (-.4, .835), (-.8, .84), (-1.2, .825), (-1.6, .80), (-1.85, .745), (-2.01, .69)])),
    (.73, curve([(2.20, .405), (2.185, .445), (2.15, .520), (2.08, .595), (1.95, .66), (1.8, .703), (1.6, .738), (1.36, .752), (1.15, .745), (.92, .730), (.64, .735), (.38, .757), (.08, .785), (-.26, .835), (-.5, .855), (-.75, .85), (-1.05, .845), (-1.35, .855), (-1.7, .82), (-1.95, .745)])),
    (.86, curve([(2.09, .425), (2.07, .495), (1.98, .59), (1.87, .655), (1.7, .728), (1.55, .772), (1.36, .796), (1.2, .782), (1.05, .750), (.9, .725), (.64, .708), (.38, .73), (.08, .785), (-.26, .82), (-.5, .83), (-.75, .845), (-1.05, .868), (-1.35, .877), (-1.6, .855), (-1.76, .80), (-1.86, .75)])),
    (1, curve([(1.91, .44), (1.87, .53), (1.78, .60), (1.65, .665), (1.5, .708), (1.36, .726), (1.2, .712), (1.05, .668), (.9, .63), (.64, .635), (.38, .685), (.15, .76), (0, .79), (-.26, .78), (-.5, .76), (-.75, .75), (-1.0, .755), (-1.2, .79), (-1.35, .805), (-1.55, .79), (-1.75, .715)]))]
OUT = curve([(1.95, .935), (1.7, .985), (1.5, .998), (1.36, 1.0), (1.15, .995), (.9, .955), (.6, .945), (.2, .955), (-.2, .965), (-.6, .97), (-.95, .99), (-1.31, 1.003), (-1.55, .98), (-1.75, .905), (-1.95, .80)])
LOW = curve([(1.95, .10), (1.7, .10), (1.1, .11), (-.95, .115), (-1.5, .14), (-1.75, .146), (-1.95, .18), (-2.1, .25)])
DOWN = [0, .20, .42, .62, .82, 1]
def btop(i, j):
    a = A[j]; I = len(XS) - 1; x = XS[i] - (NOSE(a) * NW[i] if i < 8 else 0) + (TAIL(a) * TW[i - I + 4] if i >= I - 4 else 0); z = a * HALF(x)
    return x, LINES[j][1](x), z
def bskirt(i, j, k):
    x, y, z = btop(i, j); d = DOWN[k]; I, J = len(XS) - 1, len(A) - 1; a = A[j]
    if i == I and j < J:                                          # corner panels below the lamps
        lo = curve([(0, .40), (.60, .40), (.73, .22), (.86, .17)])(a); return x + [0, -.02, -.05, -.06, -.06, -.06][k] * (1 + (a > .8)), y + (lo - y) * d, z + [0, .0, .02, .04, .06, .07][k] * (a > .7)
    if i == 0 and j < J: lo = curve([(0, .12), (1, .11)])(a); return x + (np.array([0, .010, -.008, -.035, -.05, -.06]) * (1 - a) + np.array([0, .012, .016, .02, .02, .01]) * a)[k], y + (lo - y) * d, z * (1 + .01 * [0, 1, 1.4, 1.4, 1.2, 1][k])
    zz = z + (OUT(x) - z) * [0, .74, 1, .98, .95, .90][k]; return x + ([0, .02, .015, 0, -.01, -.02][k] if i == 0 else [0, -.01, -.03, -.05, -.05, -.04][k] if i == I else 0), y + (LOW(x) - y) * d, zz

# ── canopy: a wide screen that reaches far forward, tapering into a flat tail ──
CX = [.47, .28, .05, -.20, -.50, -.80, -1.10, -1.40, -1.75, -2.05]
CA = [0, .3, .6, .83, 1]
CHALF = curve([(.5, .62), (.28, .58), (.05, .54), (-.2, .51), (-.5, .485), (-.69, .465), (-1.05, .43), (-1.35, .43), (-1.75, .445), (-2.05, .43)])
CY = curve([(.47, 1.133), (.28, 1.152), (.1, 1.154), (-.1, 1.145), (-.22, 1.135), (-.43, 1.098), (-.64, 1.040), (-.84, .985), (-1.1, .93), (-1.35, .875), (-1.75, .775), (-2.05, .695)])
EDGE = curve([(.47, .070), (.28, .078), (.05, .092), (-.2, .117), (-.5, .135), (-.69, .12), (-.9, .08), (-1.1, .045), (-1.4, .025), (-2.05, .018)])      # how far the roof falls towards its edge
ROUND = curve([(0, 0), (.3, .06), (.6, .26), (.83, .6), (1, 1)])
BASE = [curve([(0, 1.58), (.3, 1.565), (.6, 1.45), (.83, 1.27), (1, 1.07)]), curve([(0, .728), (.6, .718), (1, .72)]), curve([(0, 0), (.3, .30), (.6, .52), (.83, .675), (1, .75)])]
FOOT = [1.07, .80, .48, .10, -.32, -.72, -1.08, -1.40, -1.75, -2.05]
SIDEB = curve([(1.07, .75), (.92, .757), (.64, .745), (.38, .715), (.08, .685), (-.26, .665), (-.5, .64), (-.7, .62), (-1.05, .56), (-1.35, .53), (-1.75, .50), (-2.05, .45)])
SIDEY = curve([(1.07, .72), (.9, .712), (.64, .705), (.38, .73), (.08, .76), (-.26, .81), (-.5, .832), (-.7, .835), (-1.05, .82), (-1.35, .80), (-1.75, .755), (-2.05, .665)])
def ctop(i, j): a = CA[j]; x = CX[i] + (.03 * a * a if i == 0 else 0); return x, CY(x) - ROUND(a) * EDGE(x), a * CHALF(x)
def cskirt(i, j, k):
    x, y, z = ctop(i, j); t = [0, .1, .4, .7, 1][k]; a = CA[j]; I = len(CX) - 1
    if i == I: return x - .012 * t, y + (.655 - y) * t, z * (1 + .03 * t)
    if i == 0 and j < len(CA) - 1: bx, by, bz = (f(a) for f in BASE); b = .014 + .012 * a
    else: bx = FOOT[i]; by, bz = SIDEY(bx), SIDEB(bx); b = curve([(1.1, .03), (0, .034), (-.7, .0), (-2, 0)])(bx)
    s = np.sin(np.pi * t); n = np.array([(bx - x) * (i == 0), bz - z]); n = n / max(np.hypot(*n), 1e-6); return x + (bx - x) * t + n[0] * b * s * .5, y + (by - y) * t + b * s * .6, z + (bz - z) * t + n[1] * b * s

# ── outlines: side view (x, y), from above (x, z), from the front or back (z, y); a point given twice is a sharp corner ──
LAMP = smooth_loop([(.573, .474), (.573, .474), (.613, .530), (.666, .566), (.717, .591), (.768, .609), (.818, .620), (.863, .6205), (.897, .608), (.918, .579), (.923, .536), (.913, .492), (.894, .450), (.872, .420), (.850, .397), (.824, .374), (.824, .374), (.843, .404), (.856, .440), (.861, .473), (.853, .500), (.829, .514), (.787, .518), (.723, .507), (.647, .489)], 4)      # a boomerang that wraps round the top of the channel
HOOK = smooth_loop([(.812, .507), (.830, .505), (.846, .492), (.851, .470), (.847, .440), (.834, .406), (.814, .374), (.797, .357), (.765, .316), (.727, .258), (.684, .205), (.672, .170), (.678, .135), (.690, .08), (.690, .08), (.590, .08), (.590, .08), (.602, .15), (.618, .195), (.634, .252), (.659, .297), (.686, .352), (.693, .387), (.737, .420), (.784, .440), (.812, .470)], 4)      # channel between the nose and the cheeks
MOUTH = smooth_loop([(0, .252), (.20, .256), (.37, .278), (.445, .272), (.445, .272), (.43, .19), (.39, .08), (.39, .08), (-.39, .08), (-.39, .08), (-.43, .19), (-.445, .272), (-.445, .272), (-.37, .278), (-.20, .256)], 5)
VENT = smooth_loop([(1.74, .122), (1.74, .122), (1.95, .090), (2.10, .060), (2.165, .058), (2.203, .078), (2.217, .14), (2.205, .19), (2.17, .25), (2.07, .353), (1.95, .438), (1.80, .515), (1.80, .515), (1.850, .42), (1.866, .325), (1.850, .215), (1.80, .152)], 5)
DEEP = curve([(-.62, .175), (-.40, .15), (-.1, .105), (.35, .055), (.75, .028), (1.03, .006)])
SCOOP = smooth_loop([(-.60, .686), (-.60, .686), (-.34, .676), (-.02, .643), (.17, .619), (.39, .579), (.56, .540), (.74, .489), (.89, .447), (1.06, .418), (1.06, .418), (.91, .414), (.87, .392), (.83, .345), (.77, .265), (.70, .224), (.60, .209), (.38, .207), (.17, .22), (-.01, .26), (-.14, .303), (-.29, .362), (-.40, .42), (-.52, .553)], 5)
SKIRT = curve([(1.12, .285), (.96, .263), (.90, .250), (.84, .201), (.77, .170), (.60, .163), (0, .163), (-.30, .184), (-.45, .227), (-.54, .278), (-.64, .375), (-.76, .471), (-.85, .535), (-1.0, .555), (-1.2, .56)])
FLARE = curve([(1.62, .50), (1.72, .478), (1.77, .44), (1.85, .36), (1.89, .29), (1.93, .20), (1.97, .10), (1.99, -.2)])      # carbon behind the cheeks
WINDOW = smooth_loop([(-.692, .903), (-.692, .903), (-.53, .958), (-.36, 1.003), (-.20, 1.033), (0, 1.058), (.15, 1.062), (.28, 1.050), (.40, 1.022), (.52, .978), (.65, .912), (.78, .832), (.925, .732), (.925, .732), (.85, .722), (.64, .722), (.40, .743), (.15, .770), (-.08, .797), (-.27, .828), (-.50, .874)], 5)
INTAKE = smooth_loop([(-.075, .915), (-.03, .875), (.03, .838), (.11, .822), (.25, .832), (.45, .838), (.64, .860), (.64, .860), (.55, .874), (.41, .893), (.25, .906), (.08, .920)], 5)
FUEL = smooth_loop([(-.775, .855), (-.775, .80), (-.72, .785), (-.61, .795), (-.61, .795), (-.68, .84)], 5)
HOLE = smooth_loop([(0, .655), (.43, .658), (.50, .688), (.57, .714), (.65, .737), (.75, .735), (.83, .708), (.872, .657), (.855, .612), (.80, .556), (.735, .510), (.715, .480), (.722, .42), (.750, .30), (.780, .165), (.785, .08), (.785, .08), (-.785, .08), (-.785, .08), (-.780, .165), (-.750, .30), (-.722, .42), (-.715, .480), (-.735, .510), (-.80, .556), (-.855, .612), (-.872, .657), (-.83, .708), (-.75, .735), (-.65, .737), (-.57, .714), (-.50, .688), (-.43, .658)], 5)
DOORF, DOORR = curve([(.28, .985), (.45, 1.03), (.59, 1.15), (.68, 1.17), (.76, 1.195)]), curve([(.12, -.02), (.19, -.04), (.253, -.05), (.276, -.01), (.372, -.08), (.431, -.20), (.579, -.32), (.682, -.36), (.741, -.38), (.786, -.35), (.84, -.25)])

def bodywork():
    b = shell(*cage(len(XS) - 1, len(A) - 1, 5, btop, bskirt), 2, "paint"); clean = Mesh(b.P, b.N, b.T, b.S, b.U); mid = lambda P: (P[:, 0] < 1.05) & (P[:, 0] > -1.02)
    b.cut(lambda P: np.where(mid(P), P[:, 1] - SKIRT(P[:, 0]), np.where(P[:, 0] > 1, np.maximum(P[:, 1] - FLARE(P[:, 0]), .80 - P[:, 2]), 1.)), "carbon", size=.035)      # black sills and front flares
    for x, y, R in ((FX, FR, AF), (RX, RR, AR)):                    # wheel arches with a lip turned inwards
        h = b.cut(arch(x, y, R), size=.035); E = b.rim(h); rest = b.T[~h]; have = {(int(t[(i + 1) % 3]), int(t[i])) for t in rest for i in range(3)}; b.drop(h); E = np.array([e for e in E if e in have])
        a, c = b.P[E[:, 0]], b.P[E[:, 1]]; k = len(a); q = np.arange(k); inn = np.array([0, 0, -.05]); b.add(Mesh(np.vstack([a, c, a + inn, c + inn]), None, np.vstack([np.c_[q, q + k, q + 2 * k], np.c_[q + k, q + 3 * k, q + 2 * k]]), "black"))
    b.cut(lambda P: np.maximum(P[:, 1] - curve([(.70, .02), (.735, .118), (.80, .140), (.86, .172), (.93, .225), (.98, .285)])(P[:, 2]), 1.85 - P[:, 0]), "carbon", size=.03)      # the cheek is black under the lower canard
    b.cut(front(HOOK, 1.85), "hook", ["paint", "carbon"], size=.025)      # sunk at the end, so that the cuts in between stay clean
    h = b.cut(front(LAMP, 1.78), "lampbox", size=.02); cover = b.take(h); cover.S[:] = "cover"; b.pocket(h, move(-.046, -.030, -.016), "black", "housing")
    h = b.cut(front(MOUTH, 1.9), "x", size=.025); b.pocket(h, move(-.14, .005, 0), "black", "mesh")
    lip = above(VENT, .4); h = b.cut(lambda P: lip(P) - .009, "x", size=.022); b.pocket(h, move(0, -.006, 0), "inner", "inner", soft=True)      # a rolled edge
    h = b.cut(lip, "x", size=.022); b.pocket(h, lambda P, N: np.c_[0 * P[:, 0], -.085 * np.clip((P[:, 0] - 1.74) / .30, 0, 1) ** .9 - .002, 0 * P[:, 0]], "duct", "duct", soft=True)
    h = b.cut(side(SCOOP), "x", size=.025); b.pocket(h, lambda P, N: np.c_[0 * P[:, 0], 0 * P[:, 0], -DEEP(P[:, 0])], "inner", "carbon", soft=True)
    h = b.cut(lambda P: np.maximum(sdf(INTAKE, P[:, 0], P[:, 2]), curve([(-.1, .715), (.05, .695), (.2, .66), (.4, .61)])(P[:, 0]) - P[:, 1]), "x", size=.02); b.pocket(h, lambda P, N: np.c_[0 * P[:, 0], -.050 * np.clip((.64 - P[:, 0]) / .50, 0, 1) ** 1.4 - .001, -.022 * np.clip((.64 - P[:, 0]) / .50, 0, 1) ** 1.4], "inner", "inner", soft=True); b.cut(lambda P: np.maximum.reduce([sdf(INTAKE, P[:, 0], P[:, 2]), P[:, 0] - .20 + 1.6 * (P[:, 2] - .85), curve([(-.1, .67), (.05, .65), (.2, .615), (.4, .57)])(P[:, 0]) - P[:, 1]]), "dark", size=.02)
    h = b.cut(above(FUEL, .6), "x", size=.02); b.pocket(h, move(0, -.03, 0), "black", "dark")
    h = b.cut(back(HOLE, -1.62), "x", size=.025); b.pocket(h, lambda P, N: np.c_[np.clip(-1.745 - P[:, 0], 0, .16), 0 * P[:, 0], 0 * P[:, 0]], "black", "mesh")
    skin = ["paint", "carbon", "inner"]                              # shut lines
    band(b, lambda P: P[:, 0] - DOORF(P[:, 1]), .0022, "dark", lambda P: (P[:, 2] > .7) & (P[:, 1] > .60) & (abs(P[:, 0] - 1.15) < .12), .04, skin)
    band(b, lambda P: P[:, 0] - DOORR(P[:, 1]), .0022, "dark", lambda P: (P[:, 2] > .6) & (P[:, 1] > .12) & (abs(P[:, 0] + .2) < .30), .04, skin)
    band(b, lambda P: P[:, 1] - curve([(-.95, .585), (-.80, .64), (-.60, .686)])(P[:, 0]), .0022, "dark", lambda P: (P[:, 2] > .8) & (P[:, 0] < -.60) & (P[:, 0] > -1.03), .04, skin)
    band(b, lambda P: P[:, 2] - curve([(2.465, .275), (2.39, .33), (2.21, .455), (2.13, .487), (1.88, .555), (1.57, .605), (1.2, .628)])(P[:, 0]), .0022, "dark", lambda P: (P[:, 0] > 1.15) & (P[:, 1] > .375), .04, skin)
    band(b, lambda P: P[:, 1] - curve([(0, .378), (.264, .378), (.43, .380), (.56, .402), (.66, .425), (.75, .448)])(P[:, 2]), .0022, "dark", lambda P: (P[:, 0] > 1.95) & (P[:, 2] < .755), .04, skin)
    b.pocket(b.S == "hook", lambda P, N: np.array([-.07, 0, -.012]) * np.clip((.50 - P[:, 1]) / .10, .05, 1)[:, None], "black", "mesh")
    c = b.mid(); b.drop((c[:, 0] > -.60) & (c[:, 0] < SCREEN(c[:, 2]) - .07) & (c[:, 2] < SIDEB(c[:, 0]) - .05) & (c[:, 1] > .55) & (c[:, 1] < 1))      # open under the glass
    return b.clean(), cover, clean

SCREEN = curve([(0, 1.58), (.30, 1.565), (.52, 1.45), (.675, 1.27), (.75, 1.07)])                 # foot of the windscreen
PILLAR = curve([(1.20, .735), (1.06, .708), (.84, .650), (.71, .610), (.55, .570), (.40, .55)])
def canopy():
    c = shell(*cage(len(CX) - 1, len(CA) - 1, 4, ctop, cskirt), 2, "paint"); smooth = Mesh(c.P, c.N, c.T, c.S, c.U)
    c.cut(lambda P: P[:, 2] - curve([(.60, .555), (.2, .51), (-.2, .46), (-.6, .42), (-1.1, .375), (-1.6, .38), (-2.1, .38)])(P[:, 0]), "carbon", size=.045)      # black down the middle of the roof
    c.cut(lambda P: np.maximum(P[:, 2] - PILLAR(P[:, 0]), .52 - .06 * np.minimum(P[:, 2] / .55, 1) ** 2 - P[:, 0]), "glass", size=.035)
    c.cut(lambda P: np.maximum(sdf(WINDOW, P[:, 0], P[:, 1]), .42 - P[:, 2]), "glass", size=.03)
    c.cut(lambda P: np.maximum.reduce([P[:, 2] - PILLAR(P[:, 0]) + .030, .60 - .05 * np.minimum(P[:, 2] / .55, 1) ** 2 - P[:, 0], P[:, 0] - SCREEN(P[:, 2]) + .085]), "window", size=.035)      # clear, inside a black border
    c.cut(lambda P: np.maximum(sdf(WINDOW, P[:, 0], P[:, 1]) + .020, .42 - P[:, 2]), "window", size=.03)
    band(c, lambda P: P[:, 0] + .20 + .27 * (1.033 - P[:, 1]), .005, "dark", lambda P: (P[:, 2] > .40) & (P[:, 1] > .80), .04)
    q = c.take(~np.isin(c.S, ["window"]) & (c.mid()[:, 0] > -.64)); LINING[:] = [simplify(Mesh(q.P - .016 * q.N, -q.N, q.T[:, ::-1], "trim"), 700, .05, 1.2, .3)]      # the roof from inside
    return c.clean(), smooth

# ── cabin, seen through the glass of the player's car: tub, dash, seats, cage; the driver and the wheel on the left ──
LINING = []
def cabin(top):
    m, one = Mesh(), Mesh(); path = lambda *p, n=5: smooth_loop(list(p), n, False)
    def facing(g, to): g = g if ((np.array(to) - g.P) * g.N).sum() > 0 else Mesh(g.P, -g.N, g.T[:, ::-1], g.S); return g
    for q in LINING: m.add(q)
    rim = path((1.50, 0), (1.485, .30), (1.37, .52), (1.19, .655), (1.00, .705), (.64, .70), (.38, .67), (.08, .64), (-.26, .62), (-.50, .58), n=4)
    m.add(facing(grid([[(x, y0 + (min(float(SIDEY(x)), .84) + .01 - y0) * t, z - .05 * (1 - t)) for t in (0, .5, 1)] for x, z in rim for y0 in (.17,)], "trim"), (.4, .6, 0)))
    m.add(facing(grid([[(x, float(SIDEY(x)) + dy, float(SIDEB(x)) - dz) for dy, dz in ((-.02, .075), (.004, .006))] for x in (1.06, .92, .78, .64, .5, .38, .2, .08, -.1, -.26, -.4, -.5, -.6)], "trim"), (.4, 2, 0)))      # sill under the side window
    m.add(facing(grid([[(1.48, .17, z), (.5, .17, z), (-.52, .17, z)] for z in (0, .3, .60)], "dark"), (.4, 2, 0))); m.add(facing(grid([[(-.50 - .07 * t, .17 + (top(-.57, z) - .035 - .17) * t, z) for t in (0, .5, 1)] for z in (0, .12, .24, .34, .42, .50)], "trim"), (.6, .6, 0)))
    rows = []                                                       # dash, up to just under the foot of the screen
    for z in (0, .08, .16, .24, .32, .40, .48, .56, .62, .655): f = float(SCREEN(z)) - .045; rows.append([(f, .712, z), ((f + 1.02) / 2, .748, z), (1.02, .760, z), (.965, .748, z), (.940, .715, z), (.945, .66, z), (.975, .56, z), (1.0, .42, z)])
    m.add(facing(grid(rows, "dash"), (.9, 3, 0))); m.add(box((-.10, .17, 0), (.97, .40, .075), "dash")); m.add(box((.93, .60, 0), (.945, .70, .11), "glass"))
    spine = path((.60, .39), (.34, .315), (.14, .315), (.03, .43), (-.07, .64), (-.155, .82), (-.205, .96), (-.215, 1.005), n=3); k = np.linspace(0, 1, len(spine)); wide = curve([(0, .19), (.4, .215), (.7, .235), (.82, .20), (.92, .135), (1, .115)]); lug = curve([(0, .05), (.35, .085), (.7, .11), (.85, .06), (1, .03)]); d = unit(np.gradient(spine, axis=0)); rows = []
    for (x, y), (dx, dy), t in zip(spine, d, k): rows.append([(x + dy * float(lug(t)) * abs(a) ** 2.6, y - dx * float(lug(t)) * abs(a) ** 2.6, .30 + a * float(wide(t))) for a in (-1.06, -1, -.88, -.7, -.4, 0, .4, .7, .88, 1, 1.06)])
    m.add(facing(grid(rows, "seat"), (3, 3, .3)))
    for z in (.225, .375): m.add(blade(np.array([(-.115, .83, z - .022), (.035, .56, z - .022), (.17, .37, z - .015)]), np.array([(-.115, .83, z + .022), (.035, .56, z + .022), (.17, .37, z + .015)]), .006, "orange"))      # harness
    low = lambda pts: [(x, min(y, float(top(x, z)) - .034), z) for x, y, z in pts]
    m.add(tube(low(path((1.14, .775, .615), (.86, .905, .570), (.56, 1.025, .505), (.15, 1.085, .445), (-.28, 1.065, .415), (-.50, .985, .395))), .014, "cage", 8)); m.add(tube(low(path((-.44, .20, .53), (-.44, .70, .50), (-.44, .90, .43), (-.44, 1.025, .33), (-.44, 1.045, 0))), .016, "cage", 8)); m.add(tube([(-.44, .98, .40), (-.44, .30, 0)], .013, "cage", 8))
    s = -.30                                                        # the wiper stays behind x = 1.48: the game takes the bonnet's height just ahead of that
    ring = lambda x, y, r, t: (x - .30 * r * np.sin(t), y + .95 * r * np.sin(t), s + r * np.cos(t))      # steering wheel, driver, wiper
    one.add(tube([ring(.545, .735, .145, t) for t in np.linspace(0, 2 * np.pi, 33)], .014, "dark", 8, caps=False)); one.add(blade(np.array([(.535, .765, s - .13), (.535, .765, s + .13)]), np.array([(.565, .690, s - .13), (.565, .690, s + .13)]), .018, "dash")); one.add(tube([(.55, .73, s), (.96, .62, s)], .025, "dark", 8))
    ball = lambda c, r, slot, u0=0, u1=np.pi, v0=0, v1=2 * np.pi, n=14, g=1.: outward(grid([[(c[0] + g * r[0] * np.sin(u) * np.cos(v), c[1] + g * r[1] * np.cos(u), c[2] + g * r[2] * np.sin(u) * np.sin(v)) for v in np.linspace(v0, v1, 2 * n)] for u in np.linspace(u0, u1, n)], slot))
    head, size = (.050, .905, s), (.138, .128, .118); one.add(ball(head, size, "white")); one.add(ball(head, size, "glass", 1.18, 1.72, -1.15, 1.15, 8, 1.02)); one.add(ball(head, size, "orange", .05, .32, 0, 2 * np.pi, 6, 1.012))
    one.add(tube(path((.13, .36, s), (.05, .50, s), (-.005, .66, s), (.005, .78, s), (.03, .85, s)), list(np.interp(np.linspace(0, 1, 21), [0, .3, .65, .85, 1], [.13, .135, .150, .095, .055])), "suit", 14, 1.25))
    for e in (1, -1): one.add(tube(path((.00, .755, s + e * .165), (.14, .60, s + e * .225), (.36, .655, s + e * .195), (.52, .755, s + e * .145)), [.058] * 6 + [.046] * 5 + [.036] * 5, "suit", 10)); one.add(ball((.525, .755, s + e * .143), (.045, .045, .035), "dark", n=7)); one.add(tube(path((.16, .38, s + e * .08), (.55, .50, s + e * .10), (.95, .33, s + e * .10)), .068, "suit", 10))
    w = [np.array([x, top(x, abs(z)) + .012, z]) for x, z in path((1.468, .05), (1.435, -.06), (1.385, -.17), (1.32, -.26), n=4)]; one.add(tube(w, .008, "dark", 6)); a = [np.array([x, top(x, abs(z)) + .006, z]) for x, z in path((1.462, -.03), (1.420, -.17), (1.350, -.31), (1.25, -.44), n=4)]; one.add(tube([p + [0, .004, 0] for p in a], .006, "dark", 6))
    return m, one

# ── parts bolted on ──
def extras(clean, roof):
    ray = finder(clean, roof); top = lambda x, z: ray((x, 3, max(z, .002)), (0, -1, 0))[1]; out = lambda x, y: ray((x, y, 3), (0, 0, -1))[2]; m, fine, one = Mesh(), Mesh(), Mesh(); path = lambda *p, n=5: smooth_loop(list(p), n, False)
    # splitter: a wide flat blade with a raised lip at its ends, ties, canards
    rimline = path((2.545, 0), (2.54, .21), (2.475, .47), (2.365, .67), (2.235, .80), (2.05, .93), (1.88, 1.005), (1.72, 1.03)); m.add(outward(prism([tuple(p) for p in rimline] + [(1.72, .74), (1.85, 0)], lambda u, v, w: (u, .074 + w, v), "carbon", .015)))
    m.add(blade(np.array([(1.72, .10, 1.032), (1.80, .13, 1.022), (1.90, .125, .995), (2.02, .092, .945)]), np.array([(1.72, .085, 1.02), (1.80, .085, 1.01), (1.90, .085, .985), (2.02, .083, .935)]), .008, "carbon"))
    for U, V in ((((2.169, .240, .746), (2.10, .262, .832), (2.045, .310, .882), (1.998, .368, .905)), ((2.173, .233, .752), (2.115, .226, .848), (2.06, .252, .918), (2.000, .325, .962))), (((2.198, .171, .700), (2.13, .178, .790), (2.06, .206, .862), (2.007, .267, .915)), ((2.202, .163, .706), (2.145, .146, .805), (2.075, .156, .888), (2.010, .216, .966)))):
        u, v = path(*U, n=6), path(*V, n=6); m.add(blade(v, u - [.01, 0, .02], .007, "carbon"))
    # carbon blade in front of the wheel, side skirt with its raised front end
    o = path((1.735, .478, .985), (1.75, .36, 1.005), (1.765, .24, 1.022), (1.775, .10, 1.032)); m.add(blade(o, o - [-.085, 0, .11], .010, "carbon"))
    o = path((1.007, .106, .990), (.80, .117, .985), (.40, .119, .978), (0, .115, .975), (-.50, .113, .975), (-.80, .112, .972), (-.945, .111, .966)); m.add(blade(o, o - [0, -.012, .16], .014, "carbon"))
    m.add(prism(path((1.005, .106), (.99, .20), (.955, .255), (.90, .225), (.84, .150), (.74, .118)), lambda u, v, w: (u, v, .965 + w), "carbon", .012))
    # floor, dark walls behind the openings
    m.add(prism([(2.10, 0), (2.02, .5), (1.82, .60), (.98, .60), (.96, .80), (-.90, .80), (-.92, .58), (-1.72, .58), (-1.72, 0)], lambda u, v, w: (u, .085 + w, v), "dark", .008))
    m.add(grid([[(2.36 - float(NOSE(z / .95)), y, z) for y in (.09, .30)] for z in (0, .25, .45, .6, .70)], "dark"))
    # diffuser: a low middle, a tall tunnel on each side, sweeping down to the corner
    edge = [(0, -2.113, .177), (.10, -2.125, .195), (.19, -2.145, .238), (.27, -2.155, .243), (.300, -2.195, .305), (.33, -2.19, .338), (.47, -2.165, .342), (.53, -2.14, .315), (.63, -2.075, .235), (.73, -2.00, .168), (.84, -1.92, .138)]
    e = path(*[(x, y, z) for z, x, y in edge], n=4); m.add(grid([[(x + (-1.62 - x) * t, y + (.10 - y) * (1 - (1 - t) ** 1.7), z) for t in np.linspace(0, 1, 7)] for x, y, z in e], "carbon")); m.add(tube(e, .007, "edge", 6))
    for z, y1 in ((.296, .300), (.485, .33)): f = [(-1.72, .085), (-2.085, .092), (-2.16, .17), (-2.19, y1), (-1.95, .22)] if z < .4 else [(-1.80, .10), (-2.05, .12), (-2.13, .20), (-2.155, y1), (-1.95, .22)]; m.add(outward(prism(f, lambda u, v, w: (u, v, z + w), "carbon", .009)))
    f = path((-2.200, .300, .30), (-2.17, .19, .302), (-2.09, .093, .304)); m.add(tube(f, .007, "edge", 6))
    # rear corners: a body coloured channel inside the panel edge, closed by an upright flange
    pe = path((-1.965, .505, .728), (-1.975, .470, .716), (-1.972, .42, .722), (-1.955, .30, .750), (-1.935, .175, .778), n=5); fl = path((-2.000, .540, .575), (-2.030, .520, .590), (-2.045, .470, .612), (-2.030, .39, .640), (-1.995, .28, .690), (-1.955, .168, .742), n=4); k = np.linspace(0, len(pe) - 1, len(fl)); pe = np.stack([np.interp(k, np.arange(len(pe)), pe[:, q]) for q in range(3)], 1)
    deep = np.array([.10, 0, 0]); m.add(grid(np.stack([pe, pe + deep * .5 + [0, 0, -.006], (pe + fl) / 2 + deep + [0, 0, .01], fl + deep * .8, fl + deep * .25], 1), "inner")); m.add(blade(fl, fl + [.105, -.004, .012], .010, "inner"))
    m.add(box((-1.945, .27, .742), (-1.93, .38, .756), "tail"))
    # back: carbon beam under the pipes, mesh and heat shield behind them, twin pipes in the middle
    e = path((-2.120, .415, 0), (-2.118, .417, .25), (-2.105, .430, .46), (-2.076, .447, .570), (-2.00, .455, .600)); m.add(blade(e, e + [.16, -.012, 0], .020, "carbon")); m.add(grid([[(-1.90, y, z) for z in (0, .3, .52)] for y in (.40, .655)], "mesh"))
    sh = path((.655, 0), (.655, .10), (.640, .172), (.560, .195), (.480, .172), (.468, .10), (.468, 0)); m.add(grid([[(x, .56 + (y - .56) * k, z * k) for y, z in sh] for x, k in ((-2.085, 1), (-2.03, 1.02), (-1.98, .95))], "steel2"))
    for r, x, s in ((.057, -2.165, "steel"), (.050, -2.10, "dark")): c = tube([(-1.98, .558, .079), (x, .561, .079)], r, s, 18, caps=s == "dark"); m.add(c if s == "steel" else outward(c))
    fine.add(tube([(-2.160, .561 + .0545 * np.cos(t), .079 + .0545 * np.sin(t)) for t in np.linspace(0, 2 * np.pi, 25)], .004, "steel", 5, caps=False))
    m.add(box((-2.09, .470, .255), (-2.06, .555, .345), "mesh")); fine.add(tube([(-2.092, .583, .30), (-2.075, .583, .30)], [.020, .020], "nut", 12))
    for y in (.490, .513, .536): 
        for z in (.270, .288, .306, .324): fine.add(box((-2.094, y - .004, z - .004), (-2.090, y + .004, z + .004), "steel"))
    m.add(outward(tube([(-1.80, .60, .70), (-1.90, .60, .69)], [.085, .078], "mesh", 18))); m.add(box((-2.112, .50, 0), (-2.085, .53, .03), "tail"))
    for y in (.40, .33, .27): m.add(tube([(-1.99, y, 0), (-1.97, y + .01, .35), (-1.93, y + .02, .62)], .013, "black", 6))
    # wheel wells
    for x, y, R in ((FX, FR, AF + .012), (RX, RR, AR + .012)):
        a = np.linspace(-.15, np.pi + .15, 30); arc = [(x + R * np.cos(t), y + R * np.sin(t)) for t in a]; arc = [(arc[0][0], .09)] + arc + [(arc[-1][0], .09 if x > 0 else .16)]
        m.add(grid([[(u, v, min(.945, float(OUT(u)) - .035) if side_z else .58) for u, v in arc] for side_z in (1, 0)], "dark")); m.add(grid([[(x, y * .5, .58) for _ in arc], [(u, v, .58) for u, v in arc]], "dark"))
    # mirrors: a flat pod on a swept arm
    a = path((.895, .835, .660), (.80, .848, .705), (.70, .864, .765), (.62, .884, .83)); m.add(tube(a, list(np.linspace(.026, .016, len(a))), "mirror", 10, 1.5))
    pod = [[(.600 + sx - .055 * (np.cos(t) > 0) * np.cos(t) * q, .908 + .028 * np.cos(t) * q + .056 * q * np.sin(t) * (1 if np.sin(t) > 0 else .85), .862 + .100 * q * np.cos(t)) for t in np.linspace(0, 2 * np.pi, 20, endpoint=False)] for sx, q in ((.125, .05), (.110, .38), (.075, .72), (.030, .95), (-.015, 1.0), (-.045, .97), (-.050, .90))]; m.add(outward(grid(pod, "mirror", closed=True, caps=True)))
    # fixed wing: the middle hangs lower than the ends, a flap behind it, end plates, two swept stands
    foil = [(0, .000), (.012, .012), (.05, .021), (.12, .026), (.20, .024), (.29, .014), (.29, .008), (.20, .006), (.12, -.001), (.05, -.008), (.012, -.008)]
    dip = curve([(0, .945), (.36, .945), (.46, .952), (.58, .985), (.70, 1.008), (.955, 1.018)]); lead = curve([(0, -1.79), (.36, -1.785), (.60, -1.75), (.955, -1.725)]); trail = curve([(0, -2.215), (.45, -2.195), (.75, -2.15), (.955, -2.095)]); high = curve([(0, 1.058), (.45, 1.055), (.955, 1.036)]); zs = [0, .18, .34, .42, .48, .54, .60, .68, .80, .955]
    def wing(z, u, v): t = u / .29; return (lead(z) + (trail(z) - lead(z)) * t, dip(z) + (high(z) - dip(z)) * t ** 1.35 + v * 1.25, z)      # one deep plane, bowed backwards in the middle
    m.add(outward(grid([[wing(z, u, v) for u, v in foil] for z in zs], "carbon", closed=True, caps=True)))
    m.add(grid([[np.add(wing(z, .29, .011), (dx, dy, 0)) for dx, dy in ((.004, 0), (.004, .022), (-.004, .022), (-.004, -.006))] for z in zs], "edge"))
    for v, d in ((.0245, .0015), (-.0085, -.0015)): m.add(grid([[np.add(wing(z, u, v), (0, d, 0)) for u in (.112, .124)] for z in (0, .2, .38, .46, .50)], "dark"))
    m.add(outward(prism(path((-1.682, .990), (-1.680, 1.066), (-1.700, 1.076), (-1.90, 1.098), (-2.095, 1.120), (-2.116, 1.112), (-2.105, 1.060), (-2.05, .985), (-1.98, .938), (-1.945, .932), (-1.80, .960), (-1.70, .981), n=3), lambda u, v, w: (u, v, .955 + w), "carbon", .012)))
    m.add(outward(prism(path((-1.89, .945), (-2.03, .938), (-2.10, .83), (-2.150, .71), (-2.145, .57), (-2.08, .445), (-1.98, .445), (-2.065, .56), (-2.075, .685), (-2.02, .79), n=3), lambda u, v, w: (u, v, .372 + w), "carbon", .036)))
    # roof intake that runs back into a low fin
    st = [(.485, .112, .030), (.36, .120, .042), (.18, .115, .044), (-.05, .100, .038), (-.30, .078, .030), (-.55, .050, .018), (-.85, .022, -.004)]
    rows = [[(x, top(x, w * np.sin(t)) - .008 + h * max(0, np.cos(t)) ** .6, w * np.sin(t)) for t in np.linspace(0, np.pi / 2, 9)] for x, w, h in st]; m.add(up(grid(rows, "carbon")))
    m.add(grid([[(.470, p[1] - .007, p[2] * .88) for p in rows[0]], [(.470, 1.10, p[2] * .88) for p in rows[0]]], "dark"))
    # engine cover slots
    for x in np.linspace(-1.02, -1.62, 8): m.add(up(grid([[(x + dx, top(x + dx, z) + dy, z) for z in (.10, .18, .26)] for dx, dy in ((.024, .002), (-.024, .010))], "dark")))
    # quick-release bolts on the bonnet, screws along the bumper
    for x, z in ((2.365, .264), (1.441, .608)): p = np.array([x, top(x, z), z]); fine.add(tube([p - [0, .004, 0], p + [0, .003, 0]], .013, "nut", 10))
    for y, z in ((.417, .738), (.392, .656), (.370, .555), (.351, .433)): c = np.array(ray((4, y, z), (-1, 0, 0))); d = unit(np.array([[1, 0, z * .9]]))[0]; fine.add(outward(tube([c - .01 * d, c + .003 * d], .0075, "dark", 8)))
    fine.add(tube([(2.40 + .030 * np.sin(t), .262, .475 + .038 * np.cos(t)) for t in np.linspace(0, 2 * np.pi, 21)], .007, "red", 6, caps=False))      # towing eye
    # lamps: a bright line along the top edge that hooks round the outside, projectors inside
    fx = lambda y, z: ray((4, y, z), (-1, 0, 0)); face = lambda pts, d: [np.array(fx(y, z)) - [d, d * .55, d * .3] for z, y in pts]
    lp = path((.640, .528, 0), (.70, .562, 0), (.765, .588, 0), (.825, .600, 0), (.868, .594, 0), (.890, .568, 0), (.892, .532, 0), (.880, .492, 0), n=6); m.add(tube(face([(z, y) for z, y, _ in lp], .012), .0048, "lamp", 6))
    look = unit(np.array([[1, .25, .35]]))[0]; right = unit(np.cross([0, 1, 0], look)); over = np.cross(look, right); at = lambda z, y, d: np.array(fx(y, z)) - np.array([1, .65, .35]) * d
    c = at(.858, .552, .034); m.add(outward(tube([c - .02 * look, c + .012 * look, c + .016 * look], [.031, .031, .027], "steel", 20))); fine.add(tube([c + .014 * look, c + .019 * look], [.0255, .0235], "dark", 18)); fine.add(outward(grid([[c + .017 * look + .021 * (np.sin(u) * (np.cos(v) * right + np.sin(v) * over) + .75 * np.cos(u) * look) for v in np.linspace(0, 2 * np.pi, 16, endpoint=False)] for u in (.05, .5, 1.0, 1.57)], "lens", closed=True)))      # the main beam behind its round lens
    for z in np.linspace(.672, .818, 8):
        y = float(curve([(.672, .533), (.71, .551), (.75, .566), (.79, .575), (.822, .577)])(z))                                            # a row of small lights, each in its own bright cup
        c = at(z, y - .010, .030); cup = lambda r, d: [c + d * look + r * (np.cos(t) * right + np.sin(t) * over) for t in np.linspace(0, 2 * np.pi, 8, endpoint=False) + np.pi / 8]
        fine.add(grid([cup(.0125, .016), cup(.0105, .016), cup(.0055, .002)], "steel", closed=True)); fine.add(tube([c, c + .004 * look], .0055, "lamp", 8))
    for z, y in ((.875, .500), (.868, .470), (.858, .440)): c = at(z, y, .030); fine.add(outward(tube([c - .016 * right, c + .016 * right], .0045, "steel2", 6)))      # ribs down the outer leg
    ring = face([(z * .992 + .0062, y * .992 + .0040) for z, y in np.vstack([LAMP, LAMP[:1]])], .0015); m.add(tube(ring, .0030, "steel", 5, caps=False))      # bright edge all the way round
    # tail lamp: a thin red line along the top edge of the opening
    rx = lambda y, z: ray((-4, y, max(z, .002)), (1, 0, 0)); tl = [(.868, .662), (.845, .694), (.80, .717), (.74, .7265), (.66, .7265), (.58, .709), (.50, .682), (.44, .664)]; row = []
    for z, y in path(*tl, n=4): p = rx(y + .013, z); row += [(p[0] - .001, y, z)] if p is not None else []
    m.add(tube(row, .0085, "tail2", 7))
    # McLaren P1 GTR along both black door panels, under their upper edge
    from mathutils.geometry import tessellate_polygon
    words, u0 = [], 0
    for word, slot in (("McLaren", "white"), ("P", "white"), ("1", "white"), ("GTR", "orange")):
        if word == "1": P = np.array([(.13, 0), (.27, 0), (.27, .70), (.16, .70), (0, .59), (0, .45), (.13, .54)]); T = np.array(tessellate_polygon([[(a, b, 0) for a, b in P]])); P = np.c_[P[:, 0] + .25 * P[:, 1], P[:, 1]]
        else:
            cu = bpy.data.curves.new("t", "FONT"); cu.body = word; cu.size = 1; cu.offset = .02; cu.shear = .25; cu.resolution_u = 4; me = bpy.data.objects.new("t", cu).to_mesh(); me.calc_loop_triangles()
            P = np.array([v.co[:2] for v in me.vertices]); T = np.array([t.vertices[:] for t in me.loop_triangles])
        P = np.c_[P[:, 0] - P[:, 0].min() + u0, P[:, 1]]; u0 = P[:, 0].max() + (-.03 if word == "P" else .14); words.append((P, T, slot))
    k = 1.00 / (u0 - .14); line = curve([(-.25, .520), (.10, .462), (.45, .415), (.80, .368)])      # measured on two cars
    for d in (1, -1):
        for P, T, slot in words:
            X = (-.21 + k * P[:, 0]) if d > 0 else (.79 - k * P[:, 0]); Y = line(X) + k * P[:, 1] * .92; q = Mesh(np.c_[X, Y, 0 * X], None, T, slot); q.refine(lambda P: 0 * P[:, 0], .04, rounds=4)
            q.P[:, 2] = [d * (out(x, y) - float(DEEP(x)) + .004) for x, y, _ in q.P]; q.N = q.normals(); one.add(q if q.N[:, 2].sum() * d > 0 else Mesh(q.P, -q.N, q.T[:, ::-1], q.S))
    inside, his = cabin(top); fine.add(inside); one.add(his)
    m.P[:, 2] = np.maximum(m.P[:, 2], 0); return m, fine, one
up = lambda m: m if m.N[:, 1].sum() > 0 else Mesh(m.P, -m.N, m.T[:, ::-1], m.S)

def wheel(R, w, hi):                                               # about the hub, outer face towards +z
    n, lip, z = 72 if hi else 28, R - (.074 if w < .3 else .082), w / 2; m = Mesh()                  # rim edges measured at .257 and .264 m
    m.add(lathe([(lip - .004, z - .014), (lip + .012, z - .004), (R - .045, z), (R - .016, z - .008), (R - .003, z - .028), (R, z - .06), (R, -z + .05), (R - .01, -z + .012), (lip, -z)] if hi else [(lip, z - .008), (R - .03, z), (R, z - .03), (R, -z + .02), (lip, -z)], "tyre", n))
    m.add(lathe([(lip + .002, z - .012), (lip - .010, z - .008), (lip - .018, z - .022), (lip - .024, z - .07), (lip - .034, -z + .03)] if hi else [(lip + .002, z - .010), (lip - .016, z - .012), (lip - .03, z - .08)], "rim", n))
    m.add(lathe([(lip - .02, -z + .05), (.02, -z + .05)] if hi else [(lip - .01, z - .085), (.02, z - .085)], "dark", n // 2))
    for k in range(10):                                            # ten slim spokes
        rows = []; st = ((.030, .012, .026, -.050), (.10, .011, .022, -.042), (.17, .011, .019, -.030), (lip - .030, .013, .016, -.020), (lip - .008, .019, .014, -.017)) if hi else ((.030, .012, .022, -.045), (lip - .012, .016, .012, -.018))
        for r, half, th, dz in st:
            t = k * np.pi / 5 + np.pi / 2; c, s = np.cos(t), np.sin(t); sec = [(-1, -1), (-.8, .75), (.8, .75), (1, -1)]
            rows.append([(r * c - a * half * s, r * s + a * half * c, z + dz + b * th * .5) for a, b in sec])
        g = grid(rows, "rim", closed=True); g = g if (g.N[:, 2] * (g.P[:, 2] - z + .05)).sum() > 0 else Mesh(g.P, -g.N, g.T[:, ::-1], g.S); m.add(flat(g, 50))
    m.add(outward(tube([(0, 0, z - .085), (0, 0, z - .030)], .040, "rim", 10 if hi else 6))); m.add(outward(tube([(0, 0, z - .035), (0, 0, z - .010)], [.030, .026], "nut", 6)))
    if hi:
        m.add(lathe([(.198, z - .134), (.198, z - .124), (.194, z - .123), (.194, z - .115), (.198, z - .114), (.198, z - .104), (.120, z - .104), (.118, z - .100)], "disc", 48)); m.add(lathe([(.118, z - .100), (.108, z - .088), (.040, z - .086)], "bell", 30))
        for q in range(24): t = q * np.pi / 12; m.add(outward(grid([[((r) * np.cos(t + b + (r - .13) * 3.2), (r) * np.sin(t + b + (r - .13) * 3.2), z - .1032) for b in (-.010, .010)] for r in (.130, .160, .190)], "dark")))      # curved grooves
        a = np.linspace(-.42, .42, 7) + (np.pi if w < .3 else 0)
        m.add(flat(outward(grid([[(r * np.cos(t), r * np.sin(t), q) for r, q in ((.115, z - .155), (.115, z - .082), (.150, z - .072), (.208, z - .082), (.208, z - .155))] for t in a], "caliper", closed=True, caps=True))))
    return m

MATS = {"paint": dict(c="#C6CBD1", r=.24, m=.0, paint=1), "inner": dict(c="#C6CBD1", r=.24, m=.0, paint=1), "carbon": dict(c="#131417", r=.40, m=.05, carbon=1), "black": dict(c="#0b0c0e", r=.38, m=.05), "dark": dict(c="#050506", r=.9, m=0), "mesh": dict(c="#0c0d0f", r=.6, m=.2, mesh=1), "duct": dict(c="#0e0f11", r=.30, m=.05, carbon=1), "housing": dict(c="#33373d", r=.32, m=.55), "lens": dict(c="#c8d4e0", r=.05, m=.9), "trim": dict(c="#23262b", r=.85, m=0), "dash": dict(c="#1a1c20", r=.75, m=0), "seat": dict(c="#2e3238", r=.8, m=0), "cage": dict(c="#3c4046", r=.45, m=.2), "suit": dict(c="#4a5059", r=.85, m=0), "window": dict(c="#0A1420", r=.04, m=0), "bell": dict(c="#3a3d42", r=.4, m=.5), "edge": dict(c="#1b1d21", r=.3, m=.1),
    "glass": dict(c="#0A1420", r=.07, m=.12), "orange": dict(c="#F2690D", r=.4, m=0), "red": dict(c="#c4151c", r=.35, m=0), "tyre": dict(c="#17181A", r=.85, m=0), "rim": dict(c="#2a2d32", r=.30, m=.5), "white": dict(c="#eeeeec", r=.5, m=0), "nut": dict(c="#8d9298", r=.35, m=.6), "steel": dict(c="#B9BEC4", r=.24, m=1), "steel2": dict(c="#7c7f84", r=.38, m=.9), "disc": dict(c="#a3a8ae", r=.34, m=.55),
    "caliper": dict(c="#34373c", r=.4, m=.3), "lamp": dict(c="#ffffff", r=.1, m=0), "tail": dict(c="#8e0a10", r=.25, m=.1), "tail2": dict(c="#d4141c", r=.2, m=.1), "mirror": dict(c="#17181b", r=.35, m=.05), "cover": dict(c="#dce8f0", r=.05, m=0)}

if __name__ == "__main__":
    glow = [[x + MOVE - .02, y, s * z, .13, .08] for x, y, z in ((-1.79, .69, .84), (-1.87, .72, .74), (-1.94, .72, .64), (-2.02, .69, .52)) for s in (1, -1)]
    build("pc/p1gtr", "McLaren P1 GTR for the PC version", dict(L=L, W=W, foot=.70, wsX=1.50 + MOVE, glow=glow, mats=MATS), bodywork, canopy, extras, wheel,
        front=(FX, FR, .8555, .265), rear=(RX, RR, .8265, .335), hi=(23600, 4600), lo=(6400, 1100, 2600), crease=1.7, move=MOVE, clear=True)
