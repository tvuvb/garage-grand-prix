"""Koenigsegg Agera R, for a detailed view: written to js/models/pc/agera.js.

It shares its shell, cabin, lamps and vents with the One:1 (one1_pc.py, whose curves were measured in photos). Eight more photos of
Agera Rs were lined up with that body, which showed what differs: a lower roof with a hump on each side, a valley with a window over
the engine, four openings in the tail, other inlets, splitter and side panel. Colours, wing and lettering follow a white model car.
"""
import sys
from pathlib import Path
import bpy
import numpy as np
sys.path.insert(0, str(Path(__file__).parent))
import one1_pc as G
from pckit import *
from one1_pc import ARCHF, ARCHR, LAMP, VENTF, VENTR, TAILL, CAVE, MARK, SEAMY, DOOR, DOORR, SCREEN, SIDEB, SIDEWIN, SLITF, OUT, FX, FR, RX, RR, FRONT, REAR, L, W, MOVE, BANDB, PILF, cutouts, up, word, toward, cabin

# the roof is lower than the One:1's and dips in the middle; the curves of that car are changed before its shell is built
LOWER = curve([(-1.1, 0), (-.80, .008), (-.50, .026), (-.25, .036), (0, .036), (.25, .026), (.45, .010), (.60, 0)])
G.TOP = [[(x, y - float(LOWER(x)) - .020 * float(np.interp(x, [-.4, 0, .40, .62], [1, 1, .9, 0])) * float(np.clip(1 - z / .33, 0, 1)), z) for x, y, z in row] for row in G.TOP]
G.ARMZ = curve([(-.30, .305), (-.50, .296), (-.65, .290), (-.81, .280), (-1.01, .282), (-1.24, .326), (-1.40, .350), (-1.52, .368), (-1.70, .385), (-1.9, .39)])      # inner edge of the buttresses
FLOOR = curve([(-.36, .905), (-.52, .880), (-.66, .858), (-.875, .826), (-1.20, .778), (-1.47, .738), (-1.70, .698), (-1.80, .684)])      # carbon floor of the valley
STRIPE = curve([(.9, .43), (1.31, .366), (1.52, .320), (1.71, .279), (1.83, .250), (1.93, .226), (2.045, .198), (2.14, .172)])
ROOFS = curve([(.70, .150), (.45, .150), (.20, .165), (0, .175), (-.40, .20)])
RED = curve([(0, .655), (.17, .659), (.415, .667), (.468, .666), (.513, .646), (.554, .607), (.585, .585), (.623, .578), (.84, .583), (.95, .587), (1.02, .587)])
PANEL = smooth_loop([(-1.12, .586), (-1.12, .586), (-1.017, .573), (-.864, .559), (-.664, .533), (-.277, .483), (.158, .410), (.392, .345), (.50, .300), (.541, .262), (.527, .222), (.451, .198), (-.034, .199), (-.455, .194), (-.798, .180), (-1.12, .160), (-1.12, .160)], 5)
SCOOP = smooth_loop([(.512, .262), (.480, .292), (.385, .332), (.158, .394), (-.10, .439), (-.300, .470), (-.300, .470), (-.268, .410), (-.225, .340), (-.165, .283), (-.08, .243), (.04, .224), (.285, .213), (.45, .212), (.500, .230)], 4)
DEEP = curve([(-.31, .085), (-.10, .070), (.10, .046), (.30, .022), (.52, .003)])
SLIT = smooth_loop([(.835, .592), (.835, .592), (.905, .586), (.960, .568), (.988, .530), (.978, .455), (.930, .365), (.870, .283), (.800, .222), (.735, .196), (.669, .190), (.669, .190), (.740, .216), (.800, .270), (.860, .350), (.915, .440), (.938, .515), (.915, .556), (.885, .575)], 4)
INLET = smooth_loop([(.446, .350), (.446, .350), (.60, .357), (.685, .356), (.722, .343), (.747, .322), (.788, .236), (.789, .222), (.774, .212), (.70, .226), (.62, .243), (.509, .264), (.459, .275), (.443, .292), (.439, .320)], 5)
MOUTH = path((0, .264), (.15, .264), (.27, .261), (.325, .252), (.37, .236), (.42, .212), (.47, .186), (.515, .163), (.56, .135), (.60, .09), n=4); MOUTH = np.vstack([MOUTH, [(.60, 0), (-.60, 0)], np.array(MOUTH)[::-1] * [-1, 1]])
CORNER = smooth_loop([(1.69, .438), (1.69, .438), (1.80, .444), (1.850, .439), (1.886, .415), (1.904, .36), (1.902, .31), (1.890, .262), (1.868, .222), (1.845, .206), (1.78, .200), (1.69, .198), (1.69, .198)], 4)
GRILLEU = smooth_loop([(.213, .605), (.215, .632), (.228, .643), (.30, .644), (.455, .646), (.480, .637), (.503, .608), (.524, .584), (.522, .573), (.503, .569), (.36, .566), (.235, .561), (.217, .572)], 4)
GRILLEL = smooth_loop([(.213, .505), (.218, .536), (.234, .546), (.50, .551), (.76, .558), (.802, .550), (.832, .528), (.858, .497), (.860, .485), (.848, .477), (.55, .468), (.24, .462), (.220, .470)], 4)
RECESS = smooth_loop([(0, .640), (.172, .640), (.184, .632), (.199, .490), (.192, .474), (.178, .470), (0, .468), (-.178, .470), (-.192, .474), (-.199, .490), (-.184, .632), (-.172, .640)], 3)
REFL = smooth_loop([(.652, .355), (.660, .380), (.69, .390), (.86, .396), (.886, .388), (.880, .370), (.84, .355), (.72, .338), (.668, .335)], 4)
WINDOW = smooth_loop([(-.745, 0), (-.750, .10), (-.775, .135), (-.83, .148), (-1.10, .180), (-1.25, .192), (-1.31, .175), (-1.345, .09), (-1.35, 0), (-1.345, -.09), (-1.31, -.175), (-1.25, -.192), (-1.10, -.180), (-.83, -.148), (-.775, -.135), (-.750, -.10)], 4)

LIFT = .021                                                     # it stands higher on its wheels than the One:1
def ride(m, d=LIFT): m.P[:, 1] += d; return m

def bodywork():
    b = G.skin(); clean = Mesh(b.P, b.N, b.T, b.S, b.U); lines = ["paint", "gloss", "carbon", "red"]
    f = lambda P: np.where(P[:, 0] > .9, P[:, 2] - np.where(P[:, 1] < SEAMY(P[:, 2]), np.interp(P[:, 1], [.25, .34, .44], [.140, .155, .172]), STRIPE(P[:, 0])), 1.)
    b.cut(f, "gloss", size=.045); band(b, f, .0065, "red", lambda P: P[:, 0] > .95, .035)
    low = lambda P: P[:, 1] - np.where(P[:, 0] < -1.85, RED(P[:, 2]), .587)      # black band across the tail, under a red line
    b.cut(lambda P: np.maximum.reduce([low(P), np.where(P[:, 0] < -1.85, BANDB(P[:, 2]), .449) - P[:, 1], P[:, 0] + 1.45]), "gloss", size=.022)
    band(b, low, .0040, "red", lambda P: P[:, 0] < -1.52, .030)
    cutouts(b, (ARCHF, ARCHR))
    # side: a black panel in a red outline; its front half sinks towards the back
    b.cut(side(PANEL), "gloss", ["paint"], size=.03); band(b, side(PANEL), .0065, "red", lambda P: (P[:, 2] > .6) & (P[:, 0] > -1.06) & (P[:, 0] < .56), .03, ["paint", "gloss"])
    h = b.cut(side(SCOOP), "x", ["gloss"], size=.022) & (b.S == "x"); b.pocket(h, lambda P, N: np.c_[0 * P[:, 0], 0 * P[:, 0], -DEEP(P[:, 0])], "duct", "carbon", soft=True)
    h = b.cut(side(SLIT), "x", ["paint"], size=.018) & (b.S == "x"); b.pocket(h, move(0, 0, -.055), "black", "dark", soft=True)
    # nose: a hollow in the bonnet that runs back under the grip, red along its edge
    hole = lambda P: np.maximum.reduce([P[:, 2] - np.interp(P[:, 0], [1.64, 1.71, 1.86], [.114, .086, .074]), 1.640 - P[:, 0], P[:, 0] - 1.865, .5 - P[:, 1]])
    band(b, hole, .0035, "red", lambda P: (P[:, 0] > 1.66) & (P[:, 0] < 1.80) & (P[:, 2] < .13), .02, lines)
    h = b.cut(hole, "x", ["gloss"], size=.022) & (b.S == "x"); b.pocket(h, lambda P, N: np.c_[0 * P[:, 0], -.036 * np.clip((1.862 - P[:, 0]) / .19, .001, 1), 0 * P[:, 0]], "gloss", "gloss", soft=True); b.cut(lambda P: np.maximum(hole(P), P[:, 0] - 1.698 + .3 * P[:, 2] ** 2), "dark", ["gloss"], size=.022)
    h = b.cut(above(LAMP), "x", size=.022); cover = b.take(h); cover.S[:] = "cover"; b.pocket(h, move(-.020, -.050, -.012), "black", "housing")
    h = b.cut(front(MOUTH, 1.95), "x", size=.025); b.pocket(h, move(-.16, .02, 0), "carbon", "dark")
    rolled(b, front(INLET, 1.85), move(-.10, .004, -.020), "carbon", "mesh", .011, (-.010, 0, 0))
    h = b.cut(lambda P: np.maximum(side(CORNER)(P), 1.752 + .10 * (P[:, 1] - .32) - P[:, 0]), "x", size=.018); b.pocket(h, lambda P, N: np.c_[-.050 * np.clip((P[:, 0] - 1.74) / .15, 0, 1), 0 * P[:, 0], -.085 * np.clip((P[:, 0] - 1.74) / .13, .02, 1)], "gloss", "mesh", soft=True)
    rolled(b, above(VENTF, .6), move(0, -.035, 0), "black", "dark", .005, (0, -.004, 0)); rolled(b, above(VENTR, .6), move(0, -.045, 0), "black", "dark", .006, (0, -.005, 0))
    # tail
    h = b.cut(back(TAILL, -1.7), "x", size=.02); b.pocket(h, move(.030, -.004, 0), "black", "dark", soft=True)
    for O in (GRILLEU, GRILLEL): rolled(b, back(O, -1.6), move(.055, 0, 0), "black", "mesh", .006, (.004, 0, 0), .020, "gloss")
    rolled(b, back(RECESS, -1.8), move(.030, 0, 0), "black", "gloss", .006, (.004, 0, 0), .025, "gloss")
    rolled(b, back(CAVE, -1.6), lambda P, N: np.c_[np.clip(-1.80 - P[:, 0], .01, .3), 0 * P[:, 0], 0 * P[:, 0]], "dark", "dark", .008, (.006, 0, 0))
    h = b.cut(back(REFL, -1.8), "x", size=.018); b.pocket(h, move(.004, 0, 0), "black", "red"); b.cut(side(MARK, -1.9, -1.7), "marker", size=.015)
    band(b, lambda P: DOOR(P), .0027, "dark", lambda P: (P[:, 2] > .6) & (P[:, 1] > .23) & (P[:, 1] < .755) & (P[:, 0] < .80) & (P[:, 0] > .518), .03, lines)
    band(b, lambda P: P[:, 0] - DOORR(P[:, 1]), .0027, "dark", lambda P: (P[:, 2] > .6) & (P[:, 1] > .49) & (abs(P[:, 0] + .33) < .11), .04, lines)
    band(b, lambda P: P[:, 1] - SEAMY(P[:, 2]), .0027, "dark", lambda P: (P[:, 0] > 2.0) & (P[:, 2] < .488), .03, lines)
    band(b, lambda P: P[:, 1] - np.interp(P[:, 2], [.866, .88, .91, .95, .985], [.640, .634, .617, .595, .568]), .0027, "dark", lambda P: (P[:, 0] > 1.50) & (P[:, 0] < 1.72) & (P[:, 2] > .864) & (P[:, 1] > .55), .02, lines)
    band(b, lambda P: P[:, 2] - np.interp(P[:, 1], [.347, .369, .393, .406, .420, .433, .444], [.443, .445, .4535, .459, .469, .477, .489]), .0027, "dark", lambda P: (P[:, 0] > 2.03) & (abs(P[:, 2] - .465) < .04) & (P[:, 1] < .447) & (P[:, 1] > .350), .02, lines)
    band(b, lambda P: P[:, 1] - np.where(P[:, 0] < -1.85, BANDB(P[:, 2]), .449) + .004, .003, "dark", lambda P: P[:, 0] < -1.69, .035, lines)
    h = b.cut(lambda P: np.maximum.reduce([-.55 - P[:, 0], P[:, 0] - SCREEN(P[:, 2]) + .035, P[:, 2] - SIDEB(P[:, 0]) + .035, .55 - P[:, 1], P[:, 1] - .9]), "x", size=.03); b.drop(h)      # open under the glass
    h = b.cut(lambda P: np.maximum.reduce([P[:, 0] + .56, -1.760 - P[:, 0], P[:, 2] - G.ARMZ(P[:, 0]) + .045, .6 - P[:, 1]]), "x", size=.03); b.drop(h)      # and under the engine window
    b = b.clean(); ride(b), ride(cover); return b, cover, clean

def canopy():
    c = G.roofskin(); smooth = Mesh(c.P, c.N, c.T, c.S, c.U)
    f = lambda P: P[:, 2] - ROOFS(P[:, 0]); c.cut(f, "gloss", size=.045); band(c, f, .0065, "red", lambda P: P[:, 0] < .8, .035)
    seg = lambda P: P[:, 0] - PILF(P[:, 1])
    c.cut(lambda P: np.maximum(.72 - P[:, 3], -.36 - P[:, 0]), "glass", size=.035)
    c.cut(lambda P: np.maximum.reduce([1.02 - P[:, 3], P[:, 3] - 3.78, .022 - seg(P)]), "window", ["glass"], size=.035)
    c.cut(lambda P: np.maximum(sdf(SIDEWIN, P[:, 0], P[:, 1]) + .010, .42 - P[:, 2]), "window", ["glass", "paint"], size=.025)
    # painted roof side behind the window: only a black edge stays round the glass
    c.cut(lambda P: np.maximum.reduce([.012 - sdf(SIDEWIN, P[:, 0], P[:, 1]), P[:, 0] + .10, .42 - P[:, 2]]), "paint", ["glass"], size=.025)
    band(c, lambda P: P[:, 0] - np.interp(P[:, 1], [.80, .955, 1.01, 1.04, 1.06], [-.405, -.352, -.372, -.400, -.430]), .0027, "dark", lambda P: (P[:, 2] > .33) & (P[:, 0] > -.5) & (P[:, 0] < -.3) & (P[:, 1] > .79), .03, ["paint"])
    fl = [(-.560, .855), (-.562, .802), (-.470, .798), (-.475, .852), (-.488, .864), (-.540, .862)]; band(c, lambda P: np.where((P[:, 2] > .5) & (abs(P[:, 0] + .55) < .15), sdf(fl, P[:, 0], P[:, 1]), 1.), .0018, "dark", lambda P: (P[:, 2] > .5) & (abs(P[:, 0] + .51) < .10), .025, ["paint"])
    G.LINING[:] = [lining(c, lambda p: p[:, 0] > -.42)]
    h = c.cut(lambda P: np.maximum(P[:, 0] + .345, P[:, 2] - G.ARMZ(P[:, 0])), "x", size=.022); c.drop(h)      # the valley between the buttresses
    ride(G.LINING[0], 0); c = c.clean(); ride(c); return c, smooth

def extras(clean, roof):
    ray = finder(clean, roof); top = lambda x, z: ray((x, 3, max(z, .002)), (0, -1, 0))[1]; out = lambda x, y: ray((x, y, 3), (0, 0, -1))[2]; tail = lambda y, z: ray((-4, y, max(z, .002)), (1, 0, 0))[0]; m, fine, one = Mesh(), Mesh(), Mesh(); ease = lambda t: (lambda q: q * q * (3 - 2 * q))(min(1, max(0, t)))
    # splitter: carbon in the middle, red outer blades with a step
    e = np.vstack([path((2.200, .106, 0), (2.198, .106, .15), (2.194, .106, .345), n=2), path((2.228, .103, .405), (2.222, .103, .50), (2.185, .103, .62), (2.130, .104, .74), (2.055, .106, .845), (1.960, .110, .915), (1.850, .116, .955), (1.75, .120, .972), (1.668, .122, .975), n=4)])
    inn = np.vstack([path((1.98, .122, 0), (1.98, .122, .15), (1.98, .121, .345), n=2), path((1.990, .120, .39), (1.985, .120, .48), (1.970, .121, .58), (1.940, .122, .67), (1.90, .124, .75), (1.84, .128, .82), (1.77, .130, .87), (1.71, .131, .895), (1.665, .132, .90), n=4)]); n_ = 5
    mid = inn * .30 + e * .70
    for a, z, s in ((0, n_, "black"), (n_ - 1, len(e), "red")):
        E_, M_, I_ = e[a:z], mid[a:z], inn[a:z]; lo = E_ - [.002, .020, 0]
        m.add(up(grid(np.stack([I_, M_ + [0, .001, 0]], 1), "black"))); m.add(up(grid(np.stack([M_ + [0, .001, 0], E_], 1), s))); m.add(toward(grid(np.stack([E_, lo], 1), s), (1, 0, 1))); m.add(toward(grid(np.stack([lo, I_ * [1, 0, 1] + [-.05, .080, 0]], 1), "carbon"), (0, -1, 0)))
    def canard(o, wide):                                           # its inner edge follows the body, a little lower than the outer one
        k = np.linspace(0, 1, len(o)); w = curve(wide)(k); d = unit(np.gradient(o, axis=0)); n = unit(np.c_[-d[:, 2], 0 * w, d[:, 0]]); n = n * np.where((n @ np.array([-.6, 0, -1.]) > 0), 1, -1)[:, None]; m.add(blade(o, o + n * w[:, None] - np.c_[0 * k, .024 * np.clip(1 - k / .55, 0, 1), 0 * k], .009, "carbon"))
    canard(path((1.700, .392, .985), (1.755, .366, .990), (1.810, .342, .988), (1.860, .322, .974), (1.905, .305, .948), (1.935, .295, .908), (1.950, .291, .880), n=4), [(0, .030), (.3, .075), (.6, .085), (.8, .045), (1, .010)])
    # sills with a red edge, floor, dark walls behind the openings
    o = path((1.00, .118, .978), (.60, .111, .985), (.10, .108, .997), (-.40, .108, 1.012), (-.80, .108, 1.020), (-1.0, .112, 1.018), n=4); m.add(outward(flat(grid(np.stack([o + [0, .026, -.03], o + [0, .020, 0], o + [0, -.004, .003], o + [0, -.024, -.14]], 1), "carbon", closed=True, caps=True))))
    m.add(outward(flat(grid(np.stack([o + [0, .012, .0025], o + [0, .012, .010], o + [0, -.016, .010], o + [0, -.016, -.010]], 1), "red", closed=True, caps=True))))
    m.add(prism([(2.02, 0), (1.95, .5), (1.75, .60), (.95, .60), (.93, .86), (-.94, .88), (-.96, .58), (-1.76, .58), (-1.76, 0)], lambda u, v, w: (u, .085 + w, v), "dark", .008))
    m.add(grid([[(2.02 - .35 * (z / .9) ** 3, y, z) for y in (.09, .30)] for z in (0, .25, .45, .6, .75, .86)], "dark"))
    # wheel wells
    for x, y, O in ((FX, FR, ARCHF), (RX, RR, ARCHR)):
        arc = [(x + (u - x) * 1.035, y + (v - y) * 1.035 if v > y else max(v, .10)) for u, v in O[::2]]; arc = arc if x > 0 else [(u, max(v, .16) if u < x else v) for u, v in arc]
        m.add(grid([[(u, v, float(OUT(u)) - .045 if edge else .58) for u, v in arc] for edge in (1, 0)], "dark")); m.add(grid([[(x, y * .5, .58) for _ in arc], [(u, v, .58) for u, v in arc]], "dark"))
    # wing: low in the middle, raised at the ends where its top is red, thick rounded end plates, two leaning posts
    LX, LY = curve([(0, -1.715), (.45, -1.715), (.60, -1.690), (.885, -1.655)]), curve([(0, .850), (.38, .852), (.45, .868), (.54, .915), (.60, .930), (.885, .936)]); TX, TY = curve([(0, -2.105), (.45, -2.105), (.60, -2.065), (.885, -2.010)]), curve([(0, .893), (.38, .895), (.45, .912), (.54, .960), (.60, .974), (.885, .980)])
    foil = [(0, 0), (.03, .012), (.12, .021), (.35, .020), (.65, .011), (.97, .004), (1, 0), (.97, -.005), (.65, -.012), (.35, -.017), (.12, -.014), (.03, -.008)]; sag = lambda z: .020; at = lambda z, u, v: (LX(z) + (TX(z) - LX(z)) * u, LY(z) + (TY(z) - LY(z)) * u - sag(z) * np.sin(np.pi * u) + v, z)
    m.add(outward(grid([[at(z, u, v) for u, v in foil] for z in (0, .15, .30, .38, .42, .46, .49, .52, .55, .58, .62, .70, .80, .885)], "gloss", closed=True)))
    m.add(up(grid([[at(z, u, float(np.interp(u, [.03, .12, .35, .65, .97], [.012, .021, .020, .011, .004])) + .0035) for u in (.12, .25, .35, .50, .65, .80, .97)] for z in (.555, .60, .70, .80)], "red")))
    ring = lambda k, z: [(-1.830 + k * .165 * np.sign(np.cos(t)) * abs(np.cos(t)) ** .8, .948 + .10 * k * .165 * np.cos(t) * -1 + k * .047 * np.sin(t), z) for t in np.linspace(0, 2 * np.pi, 32, endpoint=False)]
    m.add(outward(grid([ring(.93, .880), ring(1, .886), ring(1, .902), ring(.95, .910), ring(.80, .913)], "gloss", closed=True, caps=True)))
    for x0, x1, s, w in ((-1.440, -1.665, "gloss", .016),): m.add(outward(prism([(x0, .700), (x0 - .03, .745), (-1.730, .862), (-1.915, .872), (x1 - .09, .745), (x1, .675)], lambda u, v, w_: (u, v, .285 + w_), s, w)))
    fine.add(outward(tube([(-1.735, .715, .270), (-1.875, .845, .270)], [.014, .010], "dark", 10)))
    # the valley: painted inner walls down to a red line, carbon floor, window, dark mouth with teeth under the roof's edge
    xs = np.r_[np.linspace(-.345, -.66, 8), np.linspace(-.72, -1.70, 18), -1.76, -1.80]; ez = lambda x: float(G.ARMZ(x)); ey = lambda x: top(x, ez(x)) if x > -1.70 else max(float(FLOOR(x)) + .012, top(-1.70, ez(-1.70)) - (-1.70 - x) * .35); fz = lambda x: ez(x) - .045 * ease((-.345 - x) / .2 + .35)
    fy = lambda x: min(float(FLOOR(x)), ey(x) - .006)
    m.add(toward(grid([[(x, ey(x) + (fy(x) + .006 - ey(x)) * t, ez(x) + (fz(x) - ez(x)) * (1 - (1 - t) ** 2)) for t in (0, .2, .45, .75, 1)] for x in xs[7:]], "inner"), (0, 1, -1))); m.add(toward(grid([[(x, ey(x) + (fy(x) - ey(x)) * t, ez(x) + (fz(x) - ez(x)) * (1 - (1 - t) ** 2)) for t in (0, .2, .45, .75, 1)] for x in xs[:8]], "carbon"), (0, 1, -1)))
    m.add(tube([(x, fy(x) + .006, fz(x) + .001) for x in xs[7:]], .0055, "red", 6)); m.add(tube([(x, ey(x) - .002, ez(x) + .001) for x in xs[:9]], .0055, "red", 6))
    m.add(up(grid([[(x, fy(x) + .003 * t * t, fz(x) * t) for t in (0, .3, .6, .85, 1)] for x in xs[7:]], "carbon")))
    m.add(toward(grid([[(-.350, top(-.34, .30 * t) - .010, .30 * t), (-.46, .985, .285 * t), (-.655, float(FLOOR(-.66)) - .002, .262 * t)] for t in (0, .25, .5, .75, 1)], "glass"), (-1, 1, 0)))
    for z in np.linspace(.022, .265, 7): m.add(outward(box((-.345, top(-.34, z) - .030, z - .010), (-.395, top(-.34, z) - .004, z + .010), "black")))
    from mathutils.geometry import tessellate_polygon
    for k, dy, s in ((1.0, .0045, "black"), (.93, .0085, "glass")):
        o = G.outline(WINDOW, k); g = [[(x + (-1.04 - x) * t, 0, z * (1 - t)) for t in (0, .35, .7, 1)] for x, z in np.vstack([o, o[:1]]) if z >= -1e-6]; m.add(up(grid([[(x, fy(x) + .003 * min(1, z / fz(x)) ** 2 + dy, z) for x, _, z in r] for r in g], s)))
    m.add(up(grid([[(x, y, z) for z in np.linspace(0, float(np.interp(x, [-1.875, -1.80], [.372, .345])), 6)] for x, y in ((-1.795, .690), (-1.815, .688), (-1.84, .684))], "black")))
    # roof intake with a wide oval mouth, lettered vent in the middle of the bonnet
    st = [(.185, .150, .038), (.12, .168, .040), (.04, .183, .031), (-.08, .186, .024), (-.20, .186, .013), (-.32, .186, .002)]; rows = [[(x + (.03 * np.sin(t) ** 2 if i < 1 else 0), top(x, w * np.sin(t)) - .003 + h * max(0, np.cos(t)) ** .6, w * np.sin(t)) for t in np.linspace(0, np.pi / 2, 13)] for i, (x, w, h) in enumerate(st)]; m.add(up(grid(rows, "carbon")))
    lip = [np.array([.335 - .125 * (1 - np.cos(t)) ** 1.0, 0,   .154 * np.sin(t)]) for t in np.linspace(0, np.pi / 2, 13)]; lip = [np.array([p[0], top(p[0], p[2]) + .002, p[2]]) for p in lip]; hood = [np.array(p) + [.002, -.002, 0] for p in rows[0]]
    m.add(up(grid([[a, a + (b - a) * .5 + [0, -.012 * np.cos(t), 0], b] for a, b, t in zip(lip, hood, np.linspace(0, np.pi / 2, 13))], "dark"))); m.add(tube([p + [0, .001, 0] for p in lip], .004, "gloss", 6)); m.add(tube([p + [.001, .001, 0] for p in hood], .0035, "gloss", 6))
    lift = lambda x: .005 + .017 * float(np.clip((x - 1.588) / .085, 0, 1)) ** .8; bon = lambda x, z: np.array([x, top(x, abs(z)) + lift(x), z])      # a raised grip with rounded corners over the vent, open towards the front
    hw = lambda x: .1185 - .010 * (x - 1.595) / .095; g = []
    for t in (-.06, 0, .06, .25, .5, .75, 1):
        row = []
        for q, hh in ((0, 1), (.35, 1), (.65, 1), (.86, .96), (.95, .82), (1, .45), (1.012, -.25)):
            z = hw(1.6) * q; x = 1.588 + .094 * t - .012 * (1 - q ** 2) + (.012 * max(0, q - .8) / .2 if t < .3 else 0); z = hw(x) * q; row.append(np.array([x, top(x, z) + (lift(x) * hh if t >= 0 else -.003), z]))
        g.append(row)
    m.add(up(grid(g, "carbon"))); m.add(toward(grid([[p - [.004, .001, 0] for p in g[-1]], [p + [-.012, -.012, 0] for p in g[-1]], [p * [1, 0, .96] + [-.030, top(1.676, .03) - .036, 0] for p in g[-1]]], "dark"), (1, 0, 0))); m.add(tube(g[-1][:-1], .0024, "carbon", 5)); m.add(tube([p * [1, 0, 1] + [0, top(p[0], abs(p[2])) + .001, 0] for p in g[1][:-1]], .0015, "dark", 4))
    m.add(outward(tube([bon(1.632, .087) - [0, .004, 0], bon(1.632, .087) + [0, .005, 0]], [.0095, .007], "dark", 10)))
    one.add(up(word("Koenigsegg", lambda p, v: bon(1.6385 - v + .006 * (p / .09) ** 2, -p * 1.12) + [0, .0050, 0], "orange", .0235, bold=.05)))
    # rear vents: curved slats
    for O, n, a, c, dy, lift in ((VENTR, 9, -1.70, -1.27, .020, 1), (VENTF, 8, 1.17, 1.44, .018, -1)):
        e = np.vstack([O, O[:1]])
        for x in np.linspace(a, c, n):
            hit = [p[1] + (q[1] - p[1]) * (x - p[0]) / (q[0] - p[0]) for p, q in zip(e, e[1:]) if (p[0] - x) * (q[0] - x) < 0]
            if len(hit) >= 2: z0, z1 = min(hit), max(hit); zs = np.linspace(z0 + .003, z1 - .003, 5); bow = lambda z: .018 * np.sin(np.pi * (z - z0) / (z1 - z0)); m.add(up(grid([[(x + bow(z) * lift + dx, top(x, z) + q, z) for z in zs] for dx, q in ((.017, -.028), (.006, -.012), (-.014, -.004), (-.020, -.006))], "carbon")))
    # lamps in front: a projector in a bright barrel, five small lights along the lower edge, a row of dots under the upper one
    dn = lambda x, z, d: np.array([x, top(x, z) - d, z]); look = (1, .30, .35); c = dn(1.868, .728, .030); m.add(collar(c, look, .036)); fine.add(beam(c, look, .034)); fine.add(tube([c + .002 * np.array([1, .3, .35]) + .043 * (np.cos(t) * frame(look)[1] + np.sin(t) * frame(look)[2]) for t in np.linspace(0, 2 * np.pi, 29)], .003, "steel2", 5, caps=False))
    for x, z in ((1.796, .814), (1.826, .802), (1.853, .791), (1.881, .777), (1.909, .762)): fine.add(cup(dn(x, z, .022), look, .013))
    o = np.array(LAMP); o = o + unit(o.mean(0) - o) * .016
    for x, z in path(*[(1.985, .550), (1.92, .588), (1.85, .634), (1.795, .682), (1.752, .740), (1.722, .800), (1.700, .842)], n=6): fine.add(outward(tube([dn(x, z, .012), dn(x, z, .010)], .0028, "steel", 6)))
    m.add(tube([dn(x, z, -.0005) for x, z in np.vstack([LAMP, LAMP[:1]])], .0027, "dark", 5, caps=False))
    # tail lamps: a red ring of small lights round a dark, ribbed middle with a bright bar
    tl = lambda y, z, d: (tail(y, z) + d, y, z); c = (.690, .698); a = np.array(c) + (np.array(TAILL) - c) * [.970, .945]
    ring = [[tl(y, z, .004) for z, y in np.vstack([a, a[:1]])], [tl(y, z, .001) for z, y in np.array(c) + (np.vstack([a, a[:1]]) - c) * [.95, .91]], [tl(y, z, .004) for z, y in np.array(c) + (np.vstack([a, a[:1]]) - c) * [.845, .74]], [tl(y, z, .024) for z, y in np.array(c) + (np.vstack([a, a[:1]]) - c) * [.81, .69]]]; m.add(toward(grid(ring, "tail"), (-1, 0, 0)))
    e = np.array(c) + (np.vstack([a, a[:1]]) - c) * [.905, .835]; s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(e, axis=0), axis=1))]
    for q in np.linspace(0, s[-1], 31)[:-1]: z, y = np.interp(q, s, e[:, 0]), np.interp(q, s, e[:, 1]); p = np.array(tl(y, z, .0022)); fine.add(outward(tube([p, p - [.004, 0, 0]], [.0062, .0042], "tail2", 8)))
    for z in np.linspace(.590, .790, 12): m.add(outward(box((tail(.67, z) + .012, .668, z), (tail(.70, z) + .034, .700, z + .005), "black")))
    m.add(outward(tube([tl(.706, z, .010) for z in np.linspace(.590, .795, 7)], .0060, "steel2", 8)))
    # number plate with the name
    PX = lambda y: tail(.55, .08) + .016 - (.55 - y) * .36; m.add(outward(prism([(0, .492), (.150, .492), (.150, .604), (0, .604)], lambda u, v, w: (PX(v) - w, v, u), "white", .007)))
    one.add(toward(word("AGERA R", lambda p, v: (PX(.530 + v) - .0092, .530 + v, p), "dark", .052, bold=.03), (-1, 0, 0)))
    fine.add(toward(word("Koenigsegg", lambda p, q: (tail(.672, 0) - .004 + 0 * q, .666 + q, p), "white", .015, bold=.05), (-1, 0, 0)))
    # exhaust, diffuser
    big = lambda o: [(z * 1.10, .345 - (.360 - y) * 1.33) for z, y in o]; O = [(0, .360), (.150, .360), (.163, .356), (.169, .345), (.166, .333), (.092, .230), (.084, .221), (.073, .218), (0, .218)]; I = [(0, .305), (.122, .305), (.130, .301), (.131, .294), (.127, .287), (.073, .243), (.067, .239), (.060, .238), (0, .238)]; O, I = big(O), big(I); X = lambda y: -2.090 - (.36 - y) * .05
    ro = lambda e, y0, k: [(X(y) + e, y0 + (y - y0) * k, z * k) for z, y in O]
    m.add(outward(flat(grid([[(-1.90, y, z * .97) for z, y in O], ro(.010, .289, 1), ro(.002, .289, .985), ro(0, .289, .955), [(X(y) - .0005, y, z) for z, y in I], [(X(y) + .010, y, z) for z, y in I]], "silver"), 40))); m.add(toward(flat(grid([[(X(y) + .010, y, z) for z, y in I], [(-1.90, y, z) for z, y in I]], "dark"), 35), (0, 0, -1))); m.add(toward(grid([[(-1.99, y, 0), (-1.99, y, .14)] for y in (.225, .31)], "dark"), (-1, 0, 0)))
    rail = path((-2.035, .135, .105), (-2.055, .195, .145), (-2.066, .250, .186), (-2.066, .256, .215), (-2.050, .254, .33), (-2.043, .256, .45), (-2.040, .260, .560), (-2.037, .254, .590), (-2.028, .225, .604), (-2.012, .160, .617), (-2.004, .132, .618), (-2.000, .122, .608), (-1.998, .120, .590), n=4); m.add(tube(rail, .0055, "carbon", 6))
    tray = [[(x + (-1.70 - x) * t, y + (.10 - y) * t ** .8, z + (.03 * t if z > .5 else 0)) for t in (0, .25, .5, .75, 1)] for x, y, z in rail]; m.add(grid(tray, "dark")); leg = [r for r in tray if r[0][2] > .585]
    for d in (1, -1): m.add(toward(grid([[np.array(p) + [0, 0, .003 * d] for p in r] for r in leg[:-6]], "carbon"), (0, 0, d)))
    m.add(toward(grid([[(-1.79, y, z) for y in (.09, .345)] for z in (.06, .35, .66)], "dark"), (-1, 0, 0)))
    for q in (.300, .440): y = float(np.interp(q, rail[:, 2], rail[:, 1])); m.add(outward(prism([(-2.048, y), (-2.020, .150), (-1.86, .105), (-1.75, .11), (-1.90, y - .06)], lambda u, v, w: (u, v, q + w + .22 * (y - v)), "inner", .006))); m.add(tube([(u - .001, v, q + .003 + .22 * (y - v)) for u, v in ((-2.048, y), (-2.036, (y + .150) / 2), (-2.020, .150))], .0045, "red", 6))
    # mirrors: white pods on an upright stalk
    a = path((.345, .752, .868), (.342, .785, .905), (.335, .815, .945), (.330, .840, .985), n=5); m.add(tube(a, list(np.linspace(.026, .017, len(a))), "black", 10, 1.3))
    pod = [[(.335 + sx, .872 + .060 * q * np.sin(t) * (1 if np.sin(t) > 0 else .85), 1.012 + .088 * q * np.cos(t)) for t in np.linspace(0, 2 * np.pi, 28, endpoint=False)] for sx, q in ((.074, .05), (.067, .38), (.047, .70), (.013, .94), (-.020, 1), (-.045, .97))]; m.add(outward(grid(pod, "inner", closed=True, caps=True))); m.add(toward(grid([[p + (np.array([-.047 + .335, .872, 1.012]) - p) * k - [.0035, 0, 0] for k in (.06, .5, 1)] for p in np.vstack([pod[-1], pod[-1][:1]])], "glass"), (-1, 0, 0)))
    # badge on the nose, name on both sides: "Agera" in white script, a red R
    sh = np.array(path((2.107, 0), (2.092, .013), (2.070, .026), (2.050, .031), (2.036, .029), (2.030, .015), (2.027, 0), n=3))
    for k, h, sl in ((1.13, .0012, "black"), (1, .0028, "nut")): fine.add(outward(prism([(2.066 + (a - 2.066) * k, max(0, b * k)) for a, b in sh], lambda u, v, w: (u, top(u, v) + .0005 + w, v), sl, h)))
    for d in (1, -1):
        for strokes, half, slot, lay in ((NAME, .72, "white", .0030), (NAMER, 1.15, "red", .0040)):
            for q in strokes:
                q = path(*q, n=4); t = unit(np.gradient(q, axis=0)); w = np.full(len(q), half); w[[0, -1]] *= .55; a, c = (q + k * w[:, None] * np.c_[-t[:, 1], t[:, 0]] for k in (1, -1))
                on = lambda p: (lambda x, y: (x, y, d * (out(x, y) + lay)))(-.625 + d * (p[0] - 34) * .0098, .355 + (24.5 - p[1]) * .0098 + (.03 if d > 0 else .05) * (p[0] - 34) * .0098)
                one.add(toward(grid([[on(u), on((u + v) / 2), on(v)] for u, v in zip(a, c)], slot), (0, 0, d)))
    own = finder(clean); under = lambda x, z: own((x, 3, max(z, .002)), (0, -1, 0))[1] - (.0035 if sdf(VENTF, np.array([x]), np.array([z]))[0] > .004 else .033)      # driver's view: the game cuts the body off at the windscreen; dark sheets close the gap to its dashboard
    one.add(toward(grid([[(1.407, under(1.407, abs(z)), z), (1.407, .660, z)] for z in np.linspace(-.752, .752, 33)], "dark"), (-1, 0, 0)))
    for d in (1, -1): one.add(toward(grid([[(x, under(x, .752), .752 * d), (x, .600 if x < .9 else .660, .752 * d)] for x in np.linspace(.86, 1.407, 15)], "dark"), (0, 0, -d)))
    inside, his = cabin(top); fine.add(inside); one.add(his)
    m.P[:, 2] = np.maximum(m.P[:, 2], 0)
    for q in (m, fine, one): ride(q)
    return m, fine, one

# the handwritten name on the side, stroke by stroke: x to the right, y down
NAME = [[(13, 31.5), (11, 31.5), (9.5, 30), (9.6, 28), (11, 25.7), (14, 23.7), (18, 22.4), (19.6, 20.4), (22, 16.6), (25, 13.4), (27.5, 12.2), (29.2, 12.5), (29.4, 14.2), (28.7, 16.7), (27.4, 19.6), (25, 24.5), (22, 29.5), (19, 34), (17, 36.6)],
    [(18.5, 22.4), (18.2, 24.6), (16.6, 27.4), (14.5, 29.4), (12, 30.4)], [(20, 22.3), (24, 21.3), (29, 20.3), (34, 19.7)],
    [(34, 19.7), (31, 20.5), (28.5, 22.5), (26.7, 25.4), (26.2, 27.4), (27.2, 28.3), (29, 27), (31, 24), (33.6, 20)], [(33.6, 20), (31.6, 24.5), (29.5, 29), (27, 33), (24.6, 35.2), (23.2, 34.7), (23.7, 33), (26, 30.6), (30, 28.2), (33, 26.5)],
    [(33, 26.5), (36, 24.5), (38.2, 22), (39, 20), (37.6, 19.8), (35.6, 22), (34.1, 25.4), (34, 27.6), (35.2, 27.8), (37.6, 26), (40, 23), (42, 19.8)],
    [(42, 19.8), (40.5, 23), (38.2, 27.8)], [(40, 24.5), (43, 21.2), (46, 19.8), (48.6, 20)], [(48.6, 20), (46, 20.9), (44.1, 23.5), (43.3, 26.4), (44, 27.6), (45.6, 26.4), (47.5, 23)], [(48.6, 20.2), (47.4, 23.5), (46.6, 26.4), (47.6, 27.1), (50, 26), (52.5, 24.8)]]
NAMER = [[(45.3, 35.6), (47, 31.7), (49, 28.4)], [(48.6, 28), (52, 25), (56, 23.3), (58.6, 23.7), (57, 26), (52.6, 29), (48.6, 31.9), (50.4, 32.6), (54, 33), (57, 32.7)]]

def wheel(R, w, hi):                                               # about the hub, outer face towards +z: seven grooved spokes that lean with the turn, a bright line round the rim
    n, lip, z = 72 if hi else 28, R - .066, w / 2; m = Mesh()
    m.add(lathe([(lip - .004, z - .014), (lip + .012, z - .004), (R - .045, z), (R - .016, z - .008), (R - .003, z - .028), (R, z - .06), (R, -z + .05), (R - .01, -z + .012), (lip, -z)] if hi else [(lip, z - .008), (R - .03, z), (R, z - .03), (R, -z + .02), (lip, -z)], "tyre", n))
    m.add(lathe([(lip + .003, z - .010), (lip - .004, z - .0055), (lip - .008, z - .008)], "steel2", n)); m.add(lathe([(lip - .008, z - .008), (lip - .020, z - .022), (lip - .026, z - .07), (lip - .036, -z + .03)] if hi else [(lip - .008, z - .008), (lip - .03, z - .08)], "rim", n))
    m.add(lathe([(lip - .02, -z + .05), (.02, -z + .05)] if hi else [(lip - .01, z - .085), (.02, z - .085)], "dark", n // 2))
    for k in range(7):
        rows = []; st = ((.036, .018, .036, -.050), (.075, .021, .034, -.044), (.12, .025, .032, -.036), (.165, .029, .030, -.028), (lip - .030, .034, .024, -.021), (lip - .010, .042, .014, -.017)) if hi else ((.030, .018, .026, -.045), (lip - .010, .030, .012, -.02))
        for r, half, th, dz in st:
            t = k * 2 * np.pi / 7 + np.pi / 2 - .16 * (r / lip) ** 1.5; c, s = np.cos(t), np.sin(t); sec = [(-.9, -1), (-1, .55), (-.62, .80), (-.30, .25), (.30, .25), (.62, .80), (1, .55), (.9, -1)] if hi else [(-1, -1), (-.75, .7), (.75, .7), (1, -1)]
            rows.append([(r * c - a * half * s, r * s + a * half * c, z + dz + b * th * .5) for a, b in sec])
        g = grid(rows, "rim", closed=True); g = g if (g.N[:, 2] * (g.P[:, 2] - z + .04)).sum() > 0 else Mesh(g.P, -g.N, g.T[:, ::-1], g.S); m.add(flat(g, 45))
    m.add(outward(tube([(0, 0, z - .085), (0, 0, z - .030), (0, 0, z - .026)] if hi else [(0, 0, z - .085), (0, 0, z - .028)], [.048, .046, .040] if hi else .042, "rim", 24 if hi else 6)))
    m.add(outward(tube([(0, 0, z - .03), (0, 0, z - .019), (0, 0, z - .017)] if hi else [(0, 0, z - .03), (0, 0, z - .018)], [.024, .024, .020] if hi else .022, "nut", 20 if hi else 6)))
    if hi: m.add(brake(z, R=.196 if w < .3 else .190, grooves=0)); m.add(caliper(z, rear=False))
    return m

RED_ = dict(c="#D0121A", r=.30, m=.05)
MATS = {**PC_MATS, "paint": dict(c="#F1F2F4", r=.20, m=.02, paint=1), "inner": dict(c="#F1F2F4", r=.20, m=.02, paint=1), "gloss": dict(c="#1b1c20", r=.30, m=.08), "red": RED_, "orange": RED_, "rim": dict(c="#1a1b1e", r=.30, m=.45), "caliper": dict(c="#D2391A", r=.35, m=.1), "disc": dict(c="#4b4e53", r=.34, m=.35), "mirror": dict(c="#17181b", r=.28, m=.05, carbon=1), "housing": dict(c="#1b1d20", r=.34, m=.25), "armedge": dict(c="#7d8288", r=.55, m=.35), "marker": dict(c="#a5a29b", r=.2, m=.2), "silver": dict(c="#c3c6c9", r=.30, m=.75), "tail": dict(c="#6f070d", r=.2, m=.1), "tail2": dict(c="#f0202a", r=.2, m=0)}

if __name__ == "__main__":
    glow = [[x + MOVE - .02, y, s * z, .11, .08] for x, y, z in ((-1.93, .69, .60), (-1.91, .69, .72)) for s in (1, -1)]
    build("pc/agera", "Koenigsegg Agera R, for a detailed view", dict(L=L, W=W, foot=.70, wsX=1.38 + MOVE, glow=glow, mats=MATS), bodywork, canopy, extras, wheel,
        front=FRONT, rear=REAR, hi=(21450, 4400), lo=(2700, 560, 1200), crease=1.7, move=MOVE, clear=True)
