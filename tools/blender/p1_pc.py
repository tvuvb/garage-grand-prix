"""McLaren P1 (2013 road car), close-up model: written to js/models/pc/p1.js.

    venv/bin/python tools/blender/p1_pc.py [--view FILE.json]          (set up as for one1.py)

The road car and the GTR share their tub, glass, doors, lamps and rear shell, so the shape comes from p1gtr_pc.py. Laid over four photos of
road cars it sits 5 cm higher (LIFT) and is narrower over the wheels; nose, splitter, mirrors, sills, wing, exhaust, bumper, diffuser and
wheels are the road car's own. Heights below are the GTR's, so LIFT is added at the very end.
"""
import sys
from pathlib import Path
import bpy                                                        # first: mathutils comes with it
import numpy as np
sys.path.insert(0, str(Path(__file__).parent))
from pckit import *
import p1gtr_pc as G
from p1gtr_pc import sdf, SCREEN, PILLAR, WINDOW, LAMP, SCOOP, DEEP, HOLE, INTAKE, DOORF, DOORR, NOSE, SIDEY, SIDEB, up

L, W, MOVE, LIFT = 4.588, 1.946, -.178, .05
FX, RX, FR, RR = 1.36, -1.31, .330, .347
FRONT, REAR = (FX, FR, .832, .245), (RX, RR, .803, .315)
ARCH = ((FX, .318, .352), (RX, .320, .366))                       # on the body, before LIFT
G.OUT = curve([(1.95, .925), (1.7, .960), (1.5, .970), (1.36, .972), (1.15, .967), (.9, .945), (.6, .938), (.2, .948), (-.2, .955), (-.6, .960), (-.95, .967), (-1.31, .972), (-1.55, .952), (-1.75, .892), (-1.95, .80)])
OUT = G.OUT
LINES = {.73: [(1.8, 0), (1.6, -.008), (1.36, -.014), (1.1, -.008), (.9, 0), (-.9, 0), (-1.35, -.012), (-1.75, 0)], .86: [(1.85, 0), (1.6, -.012), (1.36, -.022), (1.1, -.012), (.9, 0), (-.9, 0), (-1.35, -.014), (-1.75, 0)], 1: [(1.8, 0), (1.36, -.010), (1.0, 0), (-1, 0), (-1.35, -.008), (-1.7, 0)]}
G.LINES = [(a, (lambda x, f=f, d=curve(LINES[a]): f(x) + d(x)) if a in LINES else f) for a, f in G.LINES]      # the road car's wings are a little lower
G.CY = curve([(.47, 1.133), (.28, 1.152), (.1, 1.154), (-.1, 1.145), (-.22, 1.135), (-.43, 1.098), (-.64, 1.040), (-.84, .985), (-1.1, .93), (-1.35, .872), (-1.60, .785), (-1.70, .722), (-1.80, .67), (-2.05, .52)])      # its tail dives into the deck, which carries the wing

# ── outlines (see p1gtr_pc.py): front and back (z, y), from above (x, z) ──
EDGE = curve([(0, .372), (.264, .374), (.393, .383), (.508, .400), (.592, .414), (.684, .434), (.755, .455)])      # lower edge of the paint on the nose
HOOK = smooth_loop([(.812, .507), (.830, .505), (.846, .492), (.851, .470), (.847, .440), (.834, .406), (.814, .360), (.776, .304), (.741, .259), (.713, .222), (.698, .186), (.701, .160), (.718, .139), (.750, .127), (.82, .119), (.95, .114), (.95, .114), (.95, .06), (.95, .06), (.415, .06), (.415, .06), (.436, .165), (.463, .208), (.508, .254), (.566, .304), (.626, .357), (.682, .408), (.737, .428), (.784, .444), (.812, .470)], 4)
MOUTH = smooth_loop([(0, .214), (.20, .219), (.31, .222), (.340, .212), (.358, .185), (.368, .135), (.374, .06), (.374, .06), (-.374, .06), (-.374, .06), (-.368, .135), (-.358, .185), (-.340, .212), (-.31, .222), (-.20, .219)], 5)
VENT = smooth_loop([(1.70, .150), (1.90, .112), (2.10, .070), (2.19, .055), (2.245, .066), (2.268, .115), (2.252, .19), (2.205, .26), (2.09, .345), (1.95, .425), (1.80, .490), (1.72, .47), (1.70, .33)], 5)
BONNET = curve([(1.15, .70), (1.517, .656), (1.77, .597), (1.978, .528), (2.125, .460), (2.261, .385), (2.376, .323), (2.439, .280), (2.47, .270)])
BLACK = curve([(.60, .555), (.2, .51), (-.2, .455), (-.6, .420), (-1.0, .385), (-1.16, .345), (-1.30, .275), (-1.46, .195), (-1.60, .125), (-1.66, .075), (-1.68, 0)])      # black roof and engine cover, ending in a V
DECK = smooth_loop([(-1.482, .545), (-1.43, .528), (-1.32, .560), (-1.26, .605), (-1.29, .632), (-1.38, .622), (-1.46, .590)], 5)
TRAY = smooth_loop([(-1.70, .0), (-1.70, .30), (-1.725, .44), (-1.78, .505), (-1.85, .49), (-1.915, .40), (-1.950, .24), (-1.957, .0), (-1.950, -.24), (-1.915, -.40), (-1.85, -.49), (-1.78, -.505), (-1.725, -.44), (-1.70, -.30)], 5)

ISLAND = smooth_loop([(-.52, .66), (-.41, .475), (-.10, .437), (-.045, .365), (.08, .278), (.30, .228), (.52, .228), (.625, .30), (.665, .365), (.60, .47), (.38, .60), (.16, .64), (-.02, .67), (-.34, .70)], 4)
b_in = lambda P: (P[:, 2] > .70) & (P[:, 1] > .19) & (P[:, 1] < .70) & (P[:, 0] > -.62) & (P[:, 0] < 1.08)
LOWEND = curve([(-1.50, .30), (-1.588, .250), (-1.653, .234), (-1.759, .218), (-1.864, .230), (-1.968, .266), (-2.07, .34)])      # the body panel behind the rear wheel ends here
def bodywork():
    b = shell(*cage(len(G.XS) - 1, len(G.A) - 1, 5, G.btop, G.bskirt), 2, "paint"); dimple(b); clean = Mesh(b.P, b.N, b.T, b.S, b.U); mid = lambda P: (P[:, 0] < 1.05) & (P[:, 0] > -1.02)
    b.cut(lambda P: np.where(mid(P), P[:, 1] - .175, np.where(P[:, 0] > 1, np.maximum(P[:, 1] - G.FLARE(P[:, 0]), .80 - P[:, 2]), 1.)), "black", size=.035)      # sill, and the black panel behind the cheeks
    arches(b, ARCH)
    b.cut(front(HOOK, 1.85), "hook", ["paint", "black"], size=.025)
    b.cut(lambda P: np.maximum.reduce([P[:, 1] - EDGE(P[:, 2]), P[:, 2] - .70, 1.95 - P[:, 0]]), "carbon", ["paint"], size=.025)      # the black mask under the nose
    band(b, lambda P: P[:, 1] - EDGE(P[:, 2]) + .010, .009, "gloss", lambda P: (P[:, 0] > 1.95) & (P[:, 2] < .70), .03, ["carbon"])
    h = b.cut(front(LAMP, 1.78), "lampbox", size=.02); cover = b.take(h); cover.S[:] = "cover"; b.pocket(h, move(-.046, -.030, -.016), "black", "housing")
    h = b.cut(front(MOUTH, 1.9), "x", size=.025); b.pocket(h, move(-.16, .004, 0), "carbon", "mesh")
    h = b.cut(side(SCOOP), "x", size=.025); b.pocket(h, lambda P, N: np.c_[0 * P[:, 0], 0 * P[:, 0], -DEEP(P[:, 0])], "inner", "gloss", soft=True)
    h = b.cut(lambda P: np.where(b_in(P), -sdf(ISLAND, P[:, 0], P[:, 1]), 9.), "x", ["gloss"], size=.02) & (b.S == "x"); b.pocket(h, lambda P, N: np.c_[0 * P[:, 0], 0 * P[:, 0], -.030 * np.clip((.98 - P[:, 0]) / .25, 0, 1)], "gloss", "duct")
    h = b.cut(lambda P: np.maximum(sdf(INTAKE, P[:, 0], P[:, 2]), curve([(-.1, .715), (.05, .695), (.2, .66), (.4, .61)])(P[:, 0]) - P[:, 1]), "x", size=.02); b.pocket(h, lambda P, N: np.c_[0 * P[:, 0], -.050 * np.clip((.64 - P[:, 0]) / .50, 0, 1) ** 1.4 - .001, -.022 * np.clip((.64 - P[:, 0]) / .50, 0, 1) ** 1.4], "inner", "inner", soft=True); b.cut(lambda P: np.maximum.reduce([sdf(INTAKE, P[:, 0], P[:, 2]), P[:, 0] - .20 + 1.6 * (P[:, 2] - .85), curve([(-.1, .67), (.05, .65), (.2, .615), (.4, .57)])(P[:, 0]) - P[:, 1]]), "dark", size=.02)
    rolled(b, above(TRAY, .60), lambda P, N: np.c_[0 * P[:, 0], 0 * P[:, 0] - .024, 0 * P[:, 0]], "inner", "inner", roll=.006, drop=(0, -.004, 0))      # the bed the wing folds into
    b.cut(lambda P: np.maximum.reduce([sdf(HOLE, P[:, 2], P[:, 1]) - .013 * np.clip((P[:, 2] - .46) / .10, .05, 1), P[:, 0] + 1.62, .46 - P[:, 2]]), "gloss", size=.025)      # shiny black edge round the rear opening
    h = b.cut(back(HOLE, -1.62), "x", ["paint", "gloss"], size=.014) & (b.S == "x"); b.pocket(h, lambda P, N: np.c_[np.clip(-1.745 - P[:, 0], 0, .16), 0 * P[:, 0], 0 * P[:, 0]], "black", "mesh")
    skin = ["paint", "inner", "gloss"]                               # shut lines
    band(b, lambda P: P[:, 0] - DOORF(P[:, 1]), .0022, "dark", lambda P: (P[:, 2] > .7) & (P[:, 1] > .60) & (abs(P[:, 0] - 1.15) < .12), .04, skin)
    band(b, lambda P: P[:, 0] - DOORR(P[:, 1]), .0022, "dark", lambda P: (P[:, 2] > .6) & (P[:, 1] > .12) & (abs(P[:, 0] + .2) < .30), .04, skin)
    band(b, lambda P: P[:, 1] - curve([(-.95, .585), (-.80, .64), (-.60, .686)])(P[:, 0]), .0022, "dark", lambda P: (P[:, 2] > .8) & (P[:, 0] < -.60) & (P[:, 0] > -1.03), .04, skin)
    band(b, lambda P: P[:, 2] - BONNET(P[:, 0]), .0022, "dark", lambda P: (P[:, 0] > 1.15) & (P[:, 1] > .374), .04, skin)
    b.pocket(b.S == "hook", lambda P, N: np.array([-.08, 0, -.012]) * np.clip((.50 - P[:, 1]) / .10, .05, 1)[:, None], "black", "mesh")
    b.drop(b.cut(lambda P: np.where((P[:, 0] < -1.5) & (P[:, 2] > .70), P[:, 1] - LOWEND(P[:, 0]), 9.), size=.025))
    h = b.cut(above(DECK, .6), "x", size=.012); b.pocket(h, move(.02, -.05, 0), "inner", "dark", soft=True)      # air holes beside the engine cover
    c = b.mid(); b.drop((c[:, 0] > -.60) & (c[:, 0] < SCREEN(c[:, 2]) - .07) & (c[:, 2] < SIDEB(c[:, 0]) - .05) & (c[:, 1] > .55) & (c[:, 1] < 1))      # open under the glass
    return lift(b.clean()), lift(cover), lift(clean)
def dimple(b):                                                    # the two scoops in the bonnet: steep at the front and inside, running out softly towards the screen
    f = lambda P: np.where(P[:, 1] > .4, sdf(VENT, P[:, 0], P[:, 2]), 9.)
    for size in (.05, .03, .016): b.refine(lambda P: np.where((f(P) < .012) & (P[:, 0] > 1.72), 0., 9.), size, rounds=3)
    d = -f(b.P); x, z = b.P[:, 0], b.P[:, 2]; t = np.clip(d / np.interp(x, [1.80, 2.05, 2.22], [.13, .075, .045]), 0, 1); k = .080 * np.clip((x - 1.74) / .40, 0, 1) ** 1.3 * t * t * (3 - 2 * t)
    b.P[:, 1] -= k; b.N = b.normals(); c = b.P[:, 2] < 1e-6; b.N[c, 2] = 0; b.N = unit(b.N)
def lift(m, d=LIFT): m.P = m.P + [0, d, 0]; return m

LINING = []
def canopy():
    c = shell(*cage(len(G.CX) - 1, len(G.CA) - 1, 4, G.ctop, G.cskirt), 2, "paint"); smooth = Mesh(c.P, c.N, c.T, c.S, c.U)
    c.cut(lambda P: np.maximum(P[:, 2] - BLACK(P[:, 0]), -1.675 - P[:, 0]), "carbon", size=.035)
    c.cut(lambda P: np.maximum.reduce([P[:, 2] - BLACK(P[:, 0]) + .012, P[:, 0] + .36, -1.13 - .05 * np.minimum(P[:, 2] / .35, 1) ** 2 - P[:, 0]]), "glass", ["carbon"], size=.035)      # window over the engine
    c.cut(lambda P: np.maximum(P[:, 2] - PILLAR(P[:, 0]), .52 - .06 * np.minimum(P[:, 2] / .55, 1) ** 2 - P[:, 0]), "glass", size=.035)
    c.cut(lambda P: np.maximum(sdf(WINDOW, P[:, 0], P[:, 1]), .42 - P[:, 2]), "glass", size=.03)
    c.cut(lambda P: np.maximum.reduce([P[:, 2] - PILLAR(P[:, 0]) + .030, .60 - .05 * np.minimum(P[:, 2] / .55, 1) ** 2 - P[:, 0], P[:, 0] - SCREEN(P[:, 2]) + .085]), "window", size=.035)
    c.cut(lambda P: np.maximum(sdf(WINDOW, P[:, 0], P[:, 1]) + .020, .42 - P[:, 2]), "window", size=.03)
    band(c, lambda P: P[:, 0] + .20 + .27 * (1.033 - P[:, 1]), .005, "dark", lambda P: (P[:, 2] > .40) & (P[:, 1] > .80), .04)
    band(c, lambda P: P[:, 0] - .59, .007, "gloss", lambda P: (P[:, 2] > .55) & (P[:, 1] > .74) & (P[:, 1] < 1.0) & (P[:, 0] > .55), .03, ["window"])      # front quarter light
    band(c, lambda P: P[:, 2] - BLACK(P[:, 0]) + .035, .008, "dark", lambda P: (P[:, 0] < -1.20) & (P[:, 0] > -1.56), .03, ["carbon"])      # vents along the V
    c.drop(c.cut(lambda P: P[:, 0] + 1.706, size=.05))
    LINING[:] = [lining(c, lambda p: p[:, 0] > -.64)]
    return lift(c.clean()), lift(smooth)

def cabin(top):
    m = Mesh()
    for q in LINING: m.add(q)
    rim = path((1.50, 0), (1.485, .30), (1.37, .52), (1.19, .655), (1.00, .705), (.64, .70), (.38, .67), (.08, .64), (-.26, .62), (-.50, .58), n=4)
    m.add(tub(rim, lambda x: min(float(SIDEY(x)), .84) + .01))
    m.add(facing(grid([[(x, float(SIDEY(x)) + dy, float(SIDEB(x)) - dz) for dy, dz in ((-.02, .075), (.004, .006))] for x in (1.06, .92, .78, .64, .5, .38, .2, .08, -.1, -.26, -.4, -.5, -.6)], "trim"), (.4, 2, 0)))
    m.add(facing(grid([[(1.48, .17, z), (.5, .17, z), (-.52, .17, z)] for z in (0, .3, .60)], "dark"), (.4, 2, 0))); m.add(facing(grid([[(-.50 - .07 * t, .17 + (top(-.57, z) - .035 - .17) * t, z) for t in (0, .5, 1)] for z in (0, .12, .24, .34, .42, .50)], "trim"), (.6, .6, 0)))
    m.add(dash(SCREEN, (0, .08, .16, .24, .32, .40, .48, .56, .62, .655))); m.add(box((-.10, .17, 0), (.97, .40, .075), "dash")); m.add(box((.93, .60, 0), (.945, .72, .075), "glass"))
    m.add(seat(harness=None))
    return m, driver(band="orange").add(G.wiper(top, path((1.468, .05), (1.435, -.06), (1.385, -.17), (1.32, -.26), n=4), path((1.462, -.03), (1.420, -.17), (1.350, -.31), (1.25, -.44), n=4)))

# ── rear bumper: a carbon sheet with holes, its surface X(z, y) ──
def X(z, y): z = np.asarray(z, float); y = np.asarray(y, float); return curve([(0, -2.110), (.16, -2.108), (.40, -2.075), (.56, -2.040), (.65, -1.995), (.72, -1.955), (.80, -1.90)])(z) + .55 * np.maximum(.30 - y, 0) + .02 * np.maximum(y - .42, 0)
LEDGE = curve([(0, .437), (.166, .438), (.278, .454), (.401, .468), (.475, .480), (.573, .498), (.70, .520)])
BUMPER = smooth_loop([(-.05, .60), (-.05, .60), (.725, .60), (.725, .60), (.735, .42), (.722, .275), (.700, .238), (.660, .236), (.620, .262), (.605, .290), (.575, .351), (.550, .386), (.520, .394), (.418, .386), (.330, .367), (.293, .350), (.278, .300), (.272, .238), (.272, .238), (.209, .218), (.121, .181), (.064, .167), (0, .166), (-.05, .166), (-.05, .166)], 5)
RED = smooth_loop([(.402, .434), (.402, .434), (.47, .439), (.553, .443), (.576, .430), (.600, .378), (.622, .286), (.622, .286), (.612, .283), (.612, .283), (.588, .345), (.562, .402), (.545, .420), (.420, .419), (.420, .419)], 4)
SLOT = smooth_loop([(.630, .394), (.630, .394), (.683, .415), (.683, .415), (.698, .340), (.700, .284), (.690, .262), (.672, .252), (.658, .262), (.645, .330)], 4)
EXH = lambda k: smooth_loop([(0, .610 + k), (.05, .610 + k), (.10, .610 + k), (.16, .610 + k), (.184 + k, .600), (.183 + k, .575), (.162 + k, .530), (.140 + k * .8, .506 - k * .6), (.105, .497 - k), (.05, .497 - k), (0, .497 - k)], 5, False)      # the wide exhaust, right half

def tail(m, fine):
    z, y = np.meshgrid(np.linspace(0, .76, 34), np.linspace(.15, .56, 20)); s = facing(grid(np.stack([X(z, y), y, z], -1), "carbon"), (-9, .4, .3)); s.N = s.normals()
    h = s.cut(lambda P: np.maximum(sdf(BUMPER, P[:, 2], P[:, 1]), P[:, 1] - LEDGE(P[:, 2])), size=.02); s = s.take(h)
    h = s.cut(lambda P: sdf(SLOT, P[:, 2], P[:, 1]), "x", size=.02); s.pocket(h, move(.05, 0, 0), "black", "dark")
    h = s.cut(lambda P: sdf(RED, P[:, 2], P[:, 1]), "x", size=.012); s.pocket(h, move(.010, 0, 0), "black", "tail")
    rim = [e for e in s.rim(np.ones(len(s.T), bool)) if s.P[e[0]][2] + s.P[e[1]][2] > 1e-4]; q = Mesh()      # its thickness
    A, B = s.P[[e[0] for e in rim]], s.P[[e[1] for e in rim]]; d = np.array([.045, 0, 0]); k = len(A); i = np.arange(k); q = Mesh(np.vstack([A, B, A + d, B + d]), None, np.vstack([np.c_[i, i + 2 * k, i + k], np.c_[i + k, i + 2 * k, i + 3 * k]]), "carbon"); m.add(facing(q, (-1.9, .33, .35))); m.add(simplify(s, 1500, .004))
    # the shelf above it, a metal piece in the middle, a bright edge
    zs = [0, .06, .12, .166, .1661, .22, .30, .40, .50, .60, .69]; inner = curve([(0, .474), (.27, .484), (.44, .496), (.57, .512), (.65, .526), (.70, .54)])
    for a, b, slot in ((0, 4, "metal"), (4, 11, "carbon")): m.add(up(grid([[(float(X(z, .44)) + t * (-1.90 - float(X(z, .44))), float(LEDGE(z)) + (float(inner(z)) - float(LEDGE(z))) * t ** .8, z) for t in (0, .15, .5, 1)] for z in zs[a:b]], slot)))
    fine.add(tube([(float(X(z, .44)) - .001, float(LEDGE(z)), z) for z in np.linspace(0, .69, 24)], .0035, "edge", 5))
    # dark space behind the bumper
    m.add(facing(grid([[(-1.86, y, z) for z in (0, .3, .66)] for y in (.10, .30, .49)], "dark"), (-9, .3, .3)))
    # exhaust: a deep trapezium in a mesh-covered box
    o, i = EXH(.010), EXH(-.004); ring = lambda e, x, k=1: [(x, .553 + (y - .553) * k, z * k) for z, y in e]
    m.add(facing(grid([ring(o, -1.96, 1.05), ring(o, -2.075), ring(o, -2.088), ring(i, -2.088), ring(i, -2.078)], "steel2"), (-2.4, .553, .4))); m.add(facing(grid([ring(i, -2.078), ring(i, -1.93, .80)], "dark"), (-2.0, .553, 0))); m.add(facing(grid([ring(i, -1.931, .80), ring(i, -1.931, .01)], "dark"), (-9, .553, 0)))
    m.add(facing(grid([[(-1.90, .645, z), (-1.96, .640, z)] for z in (0, .15, .262)], "black"), (-1.93, -1, 0)))
    m.add(facing(grid([[(-1.925, .645, .262), (-1.93, .50, .200)], [(-2.02, .632, .246), (-2.035, .478, .183)]], "black"), (-2.0, .56, 3)))
    # number plate with the car's name
    p = [(.252, .468), (.260, .460), (.260, .368), (.252, .360)]; plate = outward(prism([(-a, b) for a, b in p] + p[::-1], lambda u, v, w: (-2.128 + w, v - .040, u), "white", .012))
    from mathutils.geometry import tessellate_polygon
    P, T = lettering("P", .22, .05); P = P - P.min(0); k = .062 / P[:, 1].max(); P = P * [k * 1.5, k]; one_ = np.array([(.13, 0), (.27, 0), (.27, .70), (.16, .70), (0, .59), (0, .45), (.13, .54)]) / .70; Q = np.c_[one_[:, 0] * .95 + .10 * one_[:, 1], one_[:, 1]] * .062 + [P[:, 0].max() + .002, 0]; w = Q[:, 0].max(); T1 = np.array(tessellate_polygon([[(a, b, 0) for a, b in Q]]))
    fine_one = Mesh()
    for P_, T_ in ((P, T), (Q, T1)): fine_one.add(facing(Mesh(np.c_[np.full(len(P_), -2.1295), P_[:, 1] + .343, P_[:, 0] - w / 2], None, T_, "dark"), (-9, .37, 0)))
    # diffuser: a tunnel each side whose mouth sweeps down and forwards, with a fin
    mouth = path((-2.045, .150, .286), (-2.070, .232, .281), (-2.078, .278, .291), (-2.078, .305, .322), (-2.070, .330, .414), (-2.055, .345, .483), (-2.030, .341, .510), (-1.985, .305, .545), (-1.900, .200, .620), (-1.800, .108, .700), (-1.720, .090, .770), n=5)
    m.add(facing(grid([[(x + (-1.50 - x) * t, y + (.075 - y) * t ** 1.4, z + (np.clip(z, .30, .66) - z) * t) for t in np.linspace(0, 1, 7)] for x, y, z in mouth], "carbon"), (-2.2, -.6, .45))); fine.add(tube(mouth, .0065, "edge", 5))
    m.add(facing(grid([[(x + (-1.62 - x) * t, y + .012 + (.09 - y) * t ** 2.2, z) for t in np.linspace(0, 1, 5)] for x, y, z in mouth[8:]], "carbon"), (-1.9, 3, .5)))
    for z0, y1, x1 in ((.283, .235, -2.068), (.425, .322, -2.060)): m.add(outward(prism([(-1.55, .070), (-1.96, .066), (-2.045, .125), (x1, y1), (-1.85, .235)], lambda u, v, w: (u, v, z0 + w + (.03 * (v - .1) / .2 if z0 > .4 else 0)), "carbon", .008)))
    # gloss black channel between the bumper and the body panel
    pe = path((-1.965, .505, .728), (-1.975, .470, .716), (-1.972, .42, .722), (-1.955, .30, .750), (-1.935, .175, .778), n=5); fl = path((-1.965, .520, .700), (-1.972, .470, .722), (-1.970, .40, .728), (-1.965, .30, .716), (-1.985, .235, .690), n=5); deep = np.array([.05, 0, 0])
    m.add(facing(grid(np.stack([pe, pe + deep * .6, (pe + fl) / 2 + deep, fl + deep * .8, fl], 1), "gloss"), (-9, .4, .72)))
    # adaptive wing, raised a little, on two struts
    zs = [0, .15, .30, .42, .52, .60, .67, .715, .737]; lead = curve([(0, -1.720), (.42, -1.722), (.60, -1.735), (.737, -1.775)]); trail = curve([(0, -2.010), (.30, -2.000), (.45, -1.975), (.60, -1.920), (.69, -1.850), (.737, -1.800)])
    ly = curve([(0, .800), (.30, .803), (.45, .820), (.60, .850), (.737, .884)]); ty = curve([(0, .786), (.30, .798), (.45, .822), (.60, .858), (.737, .888)]); th = curve([(0, .056), (.45, .055), (.62, .038), (.737, .008)])
    foil = [(0, 0), (.10, .10), (.35, .12), (.70, .06), (1, 0), (1, -.18), (.97, -1), (.60, -.92), (.25, -.62), (.06, -.22)]
    m.add(outward(flat(grid([[(lead(z) + (trail(z) - lead(z)) * u, ly(z) + (ty(z) - ly(z)) * u + v * th(z), z) for u, v in foil] for z in zs], "carbon", closed=True, caps=True), 50))); fine.add(tube([(trail(z) * .97 + lead(z) * .03, ty(z) - 1.0 * th(z), z) for z in np.linspace(0, .72, 24)], .0035, "steel2", 5))
    m.add(tube([(-1.86, .66, .43), (-1.845, .765, .43)], [.024, .020], "steel2", 14)); m.add(tube([(-1.80, .66, .43), (-1.835, .765, .43)], .010, "steel", 8)); m.add(outward(box((-1.89, .745, .405), (-1.80, .775, .455), "black")))
    return plate.add(fine_one)

def extras(clean, roof):
    clean, roof = lift(Mesh(clean.P, clean.N, clean.T, clean.S), -LIFT), lift(Mesh(roof.P, roof.N, roof.T, roof.S), -LIFT)
    ray = finder(clean, roof); top = lambda x, z: ray((x, 3, max(z, .002)), (0, -1, 0))[1]; out = lambda x, y: ray((x, y, 3), (0, 0, -1))[2]; m, fine, one = Mesh(), Mesh(), Mesh()
    # splitter: a flat carbon lip
    rim = path((2.470, 0), (2.432, .28), (2.325, .56), (2.215, .750), (2.100, .860), (1.950, .938), (1.800, .962), (1.735, .962)); f = lambda k, y: [(x - k * (.5 + .5 * x / 2.47), y, z - k * (z / .97)) for x, _, z in np.c_[rim[:, 0], rim[:, 0] * 0, rim[:, 1]]]
    inn = [(min(x, 1.90 + .2 * (1 - z / .97)), .078, z * .70) for x, _, z in f(0, 0)]; m.add(outward(flat(grid(np.stack([inn, f(.03, .090), f(.004, .087), f(0, .080), f(.006, .070), f(.05, .060), [(x, .056, z) for x, _, z in inn]], 1), "carbon"), 50))); fine.add(tube(f(.002, .082), .0022, "edge", 5))
    # black blade in front of the wheel, sill with a turned-up front end
    o = path((1.735, .470, .950), (1.75, .36, .966), (1.765, .24, .975), (1.775, .085, .972)); m.add(blade(o, o - [-.085, 0, .11], .010, "black"))
    o = path((1.030, .128, .938), (.95, .122, .962), (.80, .121, .966), (.40, .122, .962), (0, .122, .960), (-.50, .121, .960), (-.80, .120, .958), (-.92, .125, .945)); m.add(outward(flat(grid(np.stack([o + [0, .062, -.040], o + [0, .055, -.022], o + [0, .012, 0], o, o - [0, .012, .010], o - [0, .010, .16]], 1), "carbon"), 40))); fine.add(tube(o + [0, .010, .001], .0022, "edge", 5))
    m.add(outward(prism(path((1.090, .185), (1.035, .195), (.985, .150), (.93, .118), (1.02, .105), n=4), lambda u, v, w: (u, v, .930 + w), "carbon", .016)))
    # floor and dark walls
    m.add(prism([(2.10, 0), (2.02, .5), (1.82, .60), (.98, .60), (.96, .80), (-.90, .80), (-.92, .58), (-1.55, .58), (-1.55, 0)], lambda u, v, w: (u, .070 + w, v), "dark", .008))
    m.add(grid([[(2.36 - float(NOSE(z / .95)), y, z) for y in (.075, .24)] for z in (0, .25, .45, .6, .70)], "dark"))
    for x, y, R in ARCH:
        R += .012; a = np.linspace(-.15, np.pi + .15, 30); arc = [(x + R * np.cos(t), y + R * np.sin(t)) for t in a]; arc = [(arc[0][0], .075)] + arc + [(arc[-1][0], .075 if x > 0 else .16)]
        m.add(grid([[(u, v, min(.925, float(OUT(u)) - .035) if side_z else .55) for u, v in arc] for side_z in (1, 0)], "dark")); m.add(grid([[(x, y * .5, .55) for _ in arc], [(u, v, .55) for u, v in arc]], "dark"))
    plate = tail(m, fine); one.add(plate)
    # mirrors: a body coloured shell on a black arm that rises from the door
    m.add(outward(tube(path((.655, .650, out(.655, .650) - .01), (.650, .690, .955), (.645, .735, .975)), [.020] * 5 + [.016] * 5 + [.015], "gloss", 10, 1.7)))
    sq = lambda v: np.sign(v) * abs(v) ** .72
    pod = lambda sx, q, e=0: [(.655 + sx, .806 + (.066 if np.sin(t) > 0 else .064) * q * sq(np.sin(t)) + .010 * np.cos(t), .985 + .092 * q * sq(np.cos(t)) - .05 * sx * (sx > 0)) for t in np.linspace(0, 2 * np.pi, 24, endpoint=False)]
    m.add(outward(grid([pod(*q) for q in ((.118, .05), (.108, .36), (.080, .68), (.040, .90), (.0, 1), (-.045, 1.02), (-.060, 1.0))], "paint", closed=True))); m.add(facing(grid([pod(-.0605, 1.0), pod(-.0605, .93), pod(-.050, .90), pod(-.050, .01)], "black", closed=True), (-3, .8, .99))); m.add(facing(grid([pod(-.0515, .88), pod(-.0515, .01)], "glass", closed=True), (-3, .8, .99)))
    # roof intake
    st = [(.485, .112, .030), (.36, .120, .042), (.18, .115, .046), (-.05, .104, .044), (-.20, .098, .040), (-.27, .094, .036)]
    rows = [[(x, top(x, w * np.sin(t)) - .008 + h * max(0, np.cos(t)) ** .6, w * np.sin(t)) for t in np.linspace(0, np.pi / 2, 9)] for x, w, h in st]; m.add(up(grid(rows, "carbon")))
    m.add(grid([[(.470, p[1] - .007, p[2] * .88) for p in rows[0]], [(.470, 1.10, p[2] * .88) for p in rows[0]]], "dark")); m.add(facing(grid([[tuple(p) for p in rows[-1]], [(p[0] - .05, top(p[0] - .05, p[2] * .8) + .002, p[2] * .8) for p in rows[-1]]], "mesh"), (-3, 1.4, 0)))
    # badge on the nose
    q = smooth_loop([(-.032, -.004), (-.032, -.004), (-.005, .004), (.014, .011), (.030, .006), (.033, -.006), (.018, -.016), (.018, -.016), (.022, -.006), (.012, -.001), (-.008, -.002)], 3); from mathutils.geometry import tessellate_polygon; T = np.array(tessellate_polygon([[(a, b, 0) for a, b in q]]))
    one.add(up(Mesh([(x, top(x, abs(z)) + .0025, z) for x, z in ((2.345 + b * 2.1, a * 1.35) for a, b in q)], None, T, "dark")))
    # lamps, as on the GTR
    fx = lambda y, z: ray((4, y, z), (-1, 0, 0)); face = lambda pts, d: [np.array(fx(y, z)) - [d, d * .55, d * .3] for z, y in pts]
    lp = path((.640, .528, 0), (.70, .562, 0), (.765, .588, 0), (.825, .600, 0), (.868, .594, 0), (.890, .568, 0), (.892, .532, 0), (.880, .492, 0), n=6); m.add(tube(face([(z, y) for z, y, _ in lp], .012), .0048, "lamp", 6))
    look = (1, .25, .35); right = frame(look)[1]; at = lambda z, y, d: np.array(fx(y, z)) - np.array([1, .65, .35]) * d; c = at(.858, .552, .034); m.add(collar(c, look)); fine.add(beam(c, look))
    for z in np.linspace(.672, .818, 8): y = float(curve([(.672, .533), (.71, .551), (.75, .566), (.79, .575), (.822, .577)])(z)); fine.add(cup(at(z, y - .010, .030), look))
    for z, y in ((.875, .500), (.868, .470), (.858, .440)): c = at(z, y, .030); fine.add(outward(tube([c - .016 * right, c + .016 * right], .0045, "steel2", 6)))
    m.add(tube(face([(z * .992 + .0062, y * .992 + .0040) for z, y in np.vstack([LAMP, LAMP[:1]])], .0015), .0030, "steel", 5, caps=False))
    # tail lamp: a thin red line along the edge of the opening, down its outer side too
    rx = lambda y, z: ray((-4, y, max(z, .002)), (1, 0, 0)); row = []
    for z, y in path((.800, .560), (.845, .606), (.866, .640), (.868, .662), (.845, .694), (.80, .717), (.74, .7265), (.66, .7265), (.58, .709), (.50, .682), (.44, .664), n=4): p = rx(y, z); row += [(p[0] + .004, y - .004, z - .003)] if p is not None else []
    m.add(tube(row, .0050, "tail2", 7))
    inside, his = cabin(top); fine.add(inside); one.add(his)
    if '--count' in sys.argv: print({k: int((m.S == k).sum()) for k in set(m.S)}, 'fine', {k: int((fine.S == k).sum()) for k in set(fine.S)})
    for q in (m, fine, one): lift(q); q.P[:, 1] = np.maximum(q.P[:, 1], .02)
    m.P[:, 2] = np.maximum(m.P[:, 2], 0); c = (m.P[:, 2] < 1e-5) & (abs(m.N[:, 2]) < .9); m.N[c, 2] = 0; m.N = unit(m.N); return m, fine, one      # no crease down the middle

def wheel(R, w, hi):                                              # five pairs of slim spokes that fork from the hub; about the hub, outer face towards +z
    n, lip, z = 72 if hi else 28, R - (.076 if w < .3 else .080), w / 2; m = Mesh()
    m.add(lathe([(lip - .004, z - .014), (lip + .012, z - .004), (R - .045, z), (R - .016, z - .008), (R - .003, z - .028), (R, z - .06), (R, -z + .05), (R - .01, -z + .012), (lip, -z)] if hi else [(lip, z - .008), (R - .03, z), (R, z - .03), (R, -z + .02), (lip, -z)], "tyre", n))
    m.add(lathe([(lip + .002, z - .012), (lip - .010, z - .008), (lip - .018, z - .022), (lip - .024, z - .07), (lip - .034, -z + .03)] if hi else [(lip + .002, z - .010), (lip - .016, z - .012), (lip - .03, z - .08)], "rim", n))
    m.add(lathe([(lip - .02, -z + .05), (.02, -z + .05)] if hi else [(lip - .01, z - .085), (.02, z - .085)], "dark", n // 2))
    for k in range(5):
        for e in (-1, 1):
            rows = []; st = ((.040, .30, .020, .030, -.040), (.075, .30, .017, .028, -.036), (.12, .275, .012, .024, -.030), (.18, .285, .0105, .021, -.024), (lip - .030, .305, .012, .018, -.018), (lip - .010, .312, .018, .015, -.016)) if hi else ((.040, .30, .020, .024, -.038), (lip - .012, .310, .014, .012, -.018))
            for r, turn, half, th, dz in st: t = k * 2 * np.pi / 5 + np.pi / 2 + e * turn; c, s = np.cos(t), np.sin(t); rows.append([(r * c - a * half * s, r * s + a * half * c, z + dz + b * th * .5) for a, b in [(-1, -1), (-.75, .75), (.75, .75), (1, -1)]])
            g = grid(rows, "rim", closed=True); g = g if (g.N[:, 2] * (g.P[:, 2] - z + .05)).sum() > 0 else Mesh(g.P, -g.N, g.T[:, ::-1], g.S); m.add(flat(g, 50))
    m.add(lathe([(.078, z - .055), (.076, z - .030), (.066, z - .025), (.034, z - .026)] if hi else [(.075, z - .05), (.07, z - .028), (.02, z - .026)], "rim", 30 if hi else 10)); m.add(outward(tube([(0, 0, z - .04), (0, 0, z - .016), (0, 0, z - .012)], [.034, .033, .028], "gloss", 20 if hi else 6)))
    if hi:
        for k in range(5): t = k * 2 * np.pi / 5 + np.pi / 2; c = np.array([.056 * np.cos(t), .056 * np.sin(t), z - .026]); m.add(outward(tube([c, c + [0, 0, .002]], .0115, "dark", 12))); m.add(outward(tube([c, c + [0, 0, .006]], .0070, "nut", 6)))
        m.add(brake(z)); m.add(caliper(z, rear=w >= .3))
    return m

MATS = {**PC_MATS, "paint": dict(c="#F0640A", r=.26, m=.30, paint=1, flake=1), "inner": dict(c="#F0640A", r=.26, m=.30, paint=1, flake=1), "rim": dict(c="#33363b", r=.32, m=.55), "gloss": dict(c="#08090a", r=.10, m=.05), "metal": dict(c="#4a4b4e", r=.34, m=.8)}

if __name__ == "__main__":
    glow = [[x + MOVE - .02, y + LIFT, s * z, .13, .05] for x, y, z in ((-1.79, .69, .84), (-1.87, .72, .74), (-1.94, .72, .64), (-2.02, .69, .52)) for s in (1, -1)]
    build("pc/p1", "McLaren P1, close-up model", dict(L=L, W=W, foot=.70, wsX=1.50 + MOVE, glow=glow, mats=MATS), bodywork, canopy, extras, wheel,
        front=FRONT, rear=REAR, hi=(21500, 4200), lo=(2700, 560, 1200), crease=1.3, move=MOVE, clear=True)
