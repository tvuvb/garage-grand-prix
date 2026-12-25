"""Koenigsegg CCXR, for a detailed view: written to js/models/pc/ccxr.js.

The later One:1 grew out of this car, so its shell is the starting point (one1_pc.py, whose curves were measured in photos). Nine photos
of CCX and CCXR cars were lined up with it; they gave the narrower body, the blunter nose, the lamps, openings, side scoop, tail and
engine deck. Colours, wheels and badges follow a brown model car. It has no rear wing.
"""
import sys
from pathlib import Path
import bpy
import numpy as np
sys.path.insert(0, str(Path(__file__).parent))
import one1_pc as G
from pckit import *

ease = lambda t: (lambda q: q * q * (3 - 2 * q))(np.clip(t, 0, 1))
# the shell: 2.5 cm narrower on each side, a higher and blunter edge of the nose, the roof dips in the middle
def slim(p): x, y, z = p; return x, y, z - (.012 + .014 * float(ease((x + 1.60) / .30))) * float(ease((z - .55) / .38))
_top, _skirt = G.btop, G.bskirt
G.btop = lambda i, j: slim(_top(i, j)); G.bskirt = lambda i, j, k: slim(_skirt(i, j, k))
for c, (a, b) in zip(G.NOSE, ((.004, .018), (.004, .020), (.010, .032), (.016, .030), (.012, .020), (.004, .008), (0, 0))):
    for k, w in ((0, 1), (1, .6), (2, .2)): x, y, z = c[k]; c[k] = (x + a * w, y + b * w, z)
G.LINES = [(lambda x, f=f, b=b: f(x) + b * float(ease((x - 1.90) / .20))) for f, b in zip(G.LINES, (.018, .020, .026, .020, .012, .004, 0))]
LOWER = curve([(-1.1, 0), (-.80, .008), (-.50, .026), (-.25, .036), (0, .036), (.25, .026), (.45, .010), (.60, 0)])
G.TOP = [[(x, y - float(LOWER(x)) - .020 * float(np.interp(x, [-.4, 0, .40, .62], [1, 1, .9, 0])) * float(np.clip(1 - z / .33, 0, 1)), z) for x, y, z in row] for row in G.TOP]
from one1_pc import ARCHF, ARCHR, VENTR, CAVE, SCREEN, SIDEB, SIDEWIN, FX, FR, RX, RR, BANDB, PILF, cutouts, up, word, toward, cabin
L, W, MOVE = 4.293, 1.996, -.02
FRONT, REAR = (FX, FR, .8175, .255), (RX, RR, .806, .335)

# ── outlines, read off the photos: from above (x, z), from the side (x, y), from the front or back (z, y) ──
LAMP = smooth_loop([(1.605, .866), (1.605, .866), (1.640, .815), (1.670, .763), (1.734, .658), (1.812, .565), (1.900, .497), (1.977, .469), (2.066, .451), (2.066, .451), (2.042, .534), (1.998, .627), (1.946, .704), (1.878, .770), (1.787, .818), (1.709, .845)], 4)
SEAM = curve([(0, .4725), (.17, .472), (.41, .4705), (.46, .476)]); SEAMV = curve([(.30, .412), (.39, .408), (.44, .406), (.47, .408)])
MOUTH = [(z, y) for z, y in path((0, .306), (.13, .308), (.27, .313), (.392, .321), n=3)] + [(.412, .318), (.424, .298), (.446, .252), (.448, .18), (.440, 0)]; MOUTH = np.vstack([MOUTH, np.array(MOUTH)[::-1] * [-1, 1]])
FOG = smooth_loop([(.745, .366), (.67, .368), (.602, .366), (.548, .348), (.528, .318), (.536, .293), (.577, .278), (.655, .260), (.735, .240), (.762, .244), (.774, .262), (.771, .305), (.763, .347)], 4)
CORNER = smooth_loop([(1.684, .432), (1.684, .432), (1.77, .429), (1.862, .418), (1.908, .398), (1.925, .370), (1.916, .322), (1.898, .268), (1.876, .222), (1.838, .210), (1.77, .203), (1.705, .197), (1.705, .197)], 4)
MARKF = smooth_loop([(1.670, .497), (1.686, .504), (1.73, .5015), (1.774, .495), (1.782, .483), (1.772, .470), (1.72, .469), (1.679, .471)], 4); MARKR = smooth_loop([(-1.816, .396), (-1.75, .391), (-1.686, .384), (-1.673, .367), (-1.696, .354), (-1.75, .359), (-1.806, .366), (-1.819, .378)], 4)
SCOOP = smooth_loop([(-.716, .531), (-.716, .531), (-.48, .503), (-.238, .464), (.011, .416), (.209, .368), (.368, .318), (.480, .276), (.470, .252), (.410, .224), (.122, .227), (-.195, .238), (-.449, .239), (-.564, .257), (-.606, .284), (-.632, .331), (-.663, .426), (-.663, .426)], 4)
INNER = [(-.300, .474), (-.364, .468), (-.426, .452), (-.441, .414), (-.422, .374), (-.349, .339), (-.158, .320), (.115, .302), (.358, .282), (.46, .264)]
DEEP = curve([(-.72, .135), (-.60, .130), (-.42, .098), (-.20, .062), (.10, .028), (.30, .010), (.49, .002)])
PLATE = [(-1.12, .5685), (-1.031, .5595), (-.716, .5295), (-.663, .426), (-.946, .436), (-1.12, .442)]
GILL = smooth_loop([(1.060, .598), (1.070, .590), (1.060, .578), (1.016, .537), (1.000, .531), (.955, .540), (.872, .560), (.862, .570), (.862, .592), (.872, .600), (.97, .601)], 3)
DOORR = [(-.470, .80), (-.462, .769), (-.413, .748), (-.359, .691), (-.334, .638), (-.24, .544), (-.186, .456)]; DOORF = [(.72, .745), (.765, .710), (.803, .672), (.832, .607), (.827, .52), (.812, .437), (.802, .329), (.775, .285), (.721, .259), (.62, .250), (.50, .254)]
EDGE = curve([(0, .661), (.17, .663), (.387, .669), (.440, .662), (.470, .645), (.500, .610), (.532, .585), (.585, .577), (.718, .581), (.867, .574), (.965, .572), (1.02, .572)])      # upper edge of the tail's grille band
GRILLEU = smooth_loop([(.160, .610), (.161, .640), (.172, .652), (.280, .661), (.397, .659), (.432, .646), (.470, .604), (.478, .585), (.466, .574), (.368, .574), (.221, .573), (.170, .577)], 4)
GRILLEL = smooth_loop([(.168, .512), (.170, .540), (.184, .549), (.319, .557), (.528, .558), (.735, .559), (.785, .546), (.820, .502), (.822, .486), (.805, .478), (.635, .474), (.438, .471), (.200, .476), (.173, .488)], 4)
RECESS = smooth_loop([(0, .650), (.118, .650), (.132, .640), (.143, .50), (.138, .479), (.122, .474), (0, .472), (-.122, .474), (-.138, .479), (-.143, .50), (-.132, .640), (-.118, .650)], 3)
REFL = smooth_loop([(.614, .392), (.68, .398), (.739, .400), (.820, .396), (.841, .376), (.824, .353), (.74, .341), (.637, .334), (.594, .344), (.597, .375)], 4)
ROUND = [(z, .697) for z in (.556, .668, .782)]                   # tail lamps: red, clear, clear
RL = .046
circle = lambda c, r, n=26: np.array([(c[0] + r * np.cos(t), c[1] + r * np.sin(t)) for t in np.linspace(0, 2 * np.pi, n, endpoint=False)])
BONNET = curve([(1.52, .099), (1.59, .096), (1.68, .078), (1.80, .058)])     # half width of the hollow behind the bonnet's lid
# engine deck: the ridge of each buttress and where its inner side ends, beside the opening, the bridge, the window and the tail
G.ARMZ = curve([(-.30, .300), (-.50, .296), (-.65, .290), (-.81, .282), (-1.01, .286), (-1.24, .326), (-1.40, .352), (-1.55, .380), (-1.70, .400), (-1.9, .41)])
FOOTZ = curve([(-.34, .136), (-.50, .128), (-.70, .108), (-.783, .094), (-.886, .096), (-1.14, .142), (-1.39, .198), (-1.47, .222), (-1.60, .285), (-1.72, .36), (-1.82, .405)]); FOOTY = curve([(-.34, .985), (-.50, .958), (-.70, .897), (-.783, .869), (-.886, .861), (-1.14, .802), (-1.39, .737), (-1.46, .722)])
END, LIPX = -1.392, -1.455                                         # the window ends; the painted deck begins
VENTD = smooth_loop([(-1.522, .060), (-1.522, .060), (-1.516, .140), (-1.535, .158), (-1.60, .182), (-1.680, .206), (-1.692, .196), (-1.692, .060), (-1.692, .060)], 4)

def bodywork():
    b = G.skin(); clean = Mesh(b.P, b.N, b.T, b.S, b.U); lines = ["paint"]
    # tail: shallow dishes round the lamps first, while the skin is whole
    for z, y in ROUND:
        f = lambda P: np.where(P[:, 0] < -1.6, np.hypot(P[:, 2] - z + .002, P[:, 1] - y + .010) - .072, 9.)
        b.refine(f, .016, rounds=3); b.refine(lambda P: np.where(f(P) < 0, 0., 9.), .018, rounds=3); t = np.clip(-f(b.P) / .034, 0, 1); b.P[:, 0] += .012 * t * t * (3 - 2 * t)
    b.N = b.normals(); c = b.P[:, 2] < 1e-6; b.N[c, 2] = 0; b.N = unit(b.N)
    cutouts(b, (ARCHF, ARCHR))
    h = b.cut(lambda P: np.maximum(P[:, 1] - .108, 1.60 - P[:, 0]), "x", size=.03); b.drop(h)      # nothing hangs below the splitter
    b.cut(side(PLATE), "gloss", ["paint"], size=.03); band(b, side(PLATE), .0028, "dark", lambda P: (P[:, 2] > .6) & (P[:, 0] > -1.10) & (P[:, 0] < -.68) & (P[:, 1] < .53), .03, ["paint", "gloss"])
    h = b.cut(side(SCOOP), "x", ["paint"], size=.020) & (b.S == "x"); b.pocket(h, lambda P, N: np.c_[0 * P[:, 0], 0 * P[:, 0], -DEEP(P[:, 0]) * (.55 + .45 * np.clip((P[:, 1] - .22) / .10, 0, 1))], "inner", "floor", soft=True)
    cut = lambda P: P[:, 0] + .445 + .5 * abs(P[:, 1] - .40) ** 1.5; b.cut(cut, "mesh", ["floor"], size=.02); b.S[b.S == "floor"] = "inner"; b.S[(b.S == "inner") & (b.mid()[:, 0] < -.60) & (b.mid()[:, 0] > -.8) & (b.mid()[:, 1] < .54) & (b.mid()[:, 1] > .23)] = "carbon"
    band(b, G.along(INNER), .0030, "dark", lambda P: (P[:, 2] > .6) & (P[:, 0] > -.45) & (P[:, 0] < .455) & (P[:, 1] > .25) & (P[:, 1] < .476), .022, ["inner", "mesh"])
    h = b.cut(side(GILL), "x", ["paint"], size=.018) & (b.S == "x"); b.pocket(h, move(0, 0, -.012), "black", "mesh")
    # nose
    h = b.cut(above(LAMP), "x", size=.022); cover = b.take(h); cover.S[:] = "cover"; b.pocket(h, move(-.020, -.050, -.012), "black", "housing")
    h = b.cut(front(MOUTH, 1.95), "x", size=.025); b.pocket(h, move(-.16, .01, 0), "dark", "mesh")
    rolled(b, front(FOG, 1.85), move(-.075, 0, -.012), "dark", "mesh", .007, (-.006, 0, 0))
    h = b.cut(side(CORNER), "x", size=.018); b.pocket(h, lambda P, N: np.c_[-.030 * np.clip((P[:, 0] - 1.74) / .15, 0, 1), 0 * P[:, 0], -.082 * np.clip((P[:, 0] - 1.690) / .11, .02, 1)], "inner", "floor", soft=True); b.cut(lambda P: 1.800 + .10 * (P[:, 1] - .32) - P[:, 0], "mesh", ["floor"], size=.02); b.S[b.S == "floor"] = "inner"
    b.cut(side(MARKF, 1.6, 1.9), "marker", size=.012); band(b, side(MARKF, 1.6, 1.9), .0022, "dark", lambda P: (P[:, 0] > 1.6) & (P[:, 0] < 1.83) & (P[:, 2] > .8) & (P[:, 1] > .45) & (P[:, 1] < .53), .012, ["paint", "marker"])
    hole = lambda P: np.maximum.reduce([P[:, 2] - BONNET(P[:, 0]), 1.530 - P[:, 0], P[:, 0] - 1.800, .5 - P[:, 1]])
    h = b.cut(hole, "x", ["paint"], size=.020) & (b.S == "x"); b.pocket(h, lambda P, N: np.c_[0 * P[:, 0], -.034 * np.clip((1.797 - P[:, 0]) / .18, .001, 1), 0 * P[:, 0]], "inner", "floor", soft=True); b.cut(lambda P: np.maximum(hole(P), P[:, 0] - 1.588), "dark", ["floor"], size=.02); b.S[b.S == "floor"] = "inner"
    rolled(b, above(VENTR, .6), move(0, -.045, 0), "black", "dark", .006, (0, -.005, 0))
    h = b.cut(above(VENTD, .6), "x", ["paint"], size=.018) & (b.S == "x"); b.pocket(h, move(-.02, -.040, 0), "black", "mesh", soft=True)
    # tail
    for z, y in ROUND: h = b.cut(lambda P: np.where(P[:, 0] < -1.6, np.hypot(P[:, 2] - z, P[:, 1] - y) - RL, 9.), "x", size=.012); b.pocket(h, move(.030, 0, 0), "black", "dark", soft=True)
    for O in (GRILLEU, GRILLEL): rolled(b, back(O, -1.6), move(.050, 0, 0), "dark", "mesh", .007, (.006, 0, 0), .018)
    rolled(b, back(RECESS, -1.8), move(.026, 0, 0), "inner", "inner", .007, (.005, 0, 0), .022)
    rolled(b, back(CAVE, -1.6), lambda P, N: np.c_[np.clip(-1.80 - P[:, 0], .01, .3), 0 * P[:, 0], 0 * P[:, 0]], "dark", "dark", .008, (.006, 0, 0))
    h = b.cut(back(REFL, -1.8), "x", size=.016); b.pocket(h, move(.004, 0, 0), "black", "red"); b.cut(side(MARKR, -1.9, -1.6), "marker", size=.014)
    # shut lines
    LINE = .0027; near = lambda P, x0, x1: (P[:, 2] > .6) & (P[:, 0] > x0) & (P[:, 0] < x1)
    band(b, G.along(DOORR), LINE, "dark", lambda P: near(P, -.48, -.15) & (P[:, 1] > .462) & (P[:, 1] < .79), .03, lines); band(b, G.along(DOORF), LINE, "dark", lambda P: near(P, .49, .85) & (P[:, 1] > .24) & (P[:, 1] < .745), .03, lines)
    band(b, lambda P: P[:, 1] - .498, LINE, "dark", lambda P: near(P, .828, 1.05), .03, lines)
    band(b, lambda P: P[:, 1] - SEAM(P[:, 2]), .0034, "dark", lambda P: (P[:, 0] > 2.03) & (P[:, 2] < .452), .025, lines)
    band(b, lambda P: P[:, 2] - SEAMV(P[:, 1]), LINE, "dark", lambda P: (P[:, 0] > 2.03) & (abs(P[:, 2] - .41) < .03) & (P[:, 1] < .470) & (P[:, 1] > .316), .02, lines)
    band(b, lambda P: P[:, 0] - np.interp(P[:, 2], [.80, .84, .887, .925, .97], [1.640, 1.618, 1.603, 1.590, 1.555]), LINE, "dark", lambda P: (P[:, 0] > 1.50) & (P[:, 0] < 1.66) & (P[:, 2] > .858) & (P[:, 1] > .52), .02, lines)
    band(b, lambda P: P[:, 1] - EDGE(P[:, 2]), LINE, "dark", lambda P: P[:, 0] < -1.52, .025, lines); band(b, lambda P: P[:, 1] - np.where(P[:, 0] < -1.85, BANDB(P[:, 2]), .447) + .002, .003, "dark", lambda P: P[:, 0] < -1.69, .03, lines)
    h = b.cut(lambda P: np.maximum.reduce([-.55 - P[:, 0], P[:, 0] - SCREEN(P[:, 2]) + .035, P[:, 2] - SIDEB(P[:, 0]) + .035, .55 - P[:, 1], P[:, 1] - .9]), "x", size=.03); b.drop(h)      # open under the glass
    h = b.cut(lambda P: np.maximum.reduce([P[:, 0] + .56, LIPX - P[:, 0], P[:, 2] - G.ARMZ(P[:, 0]) + .045, .6 - P[:, 1]]), "x", size=.02); b.drop(h)      # and over the engine
    return ride(b.clean()), ride(cover), clean

LIFT = .021                                                        # it stands higher on its wheels than the One:1
OUT = lambda x: float(G.OUT(x)) - .026
def ride(m, d=LIFT): m.P[:, 1] += d; return m

def canopy():
    c = G.roofskin(); smooth = Mesh(c.P, c.N, c.T, c.S, c.U); seg = lambda P: P[:, 0] - PILF(P[:, 1])
    c.cut(lambda P: np.maximum(.72 - P[:, 3], -.36 - P[:, 0]), "glass", size=.035)
    c.cut(lambda P: np.maximum.reduce([1.02 - P[:, 3], P[:, 3] - 3.78, .022 - seg(P)]), "window", ["glass"], size=.035)
    c.cut(lambda P: np.maximum(sdf(SIDEWIN, P[:, 0], P[:, 1]) + .010, .42 - P[:, 2]), "window", ["glass", "paint"], size=.025)
    c.cut(lambda P: np.maximum.reduce([.012 - sdf(SIDEWIN, P[:, 0], P[:, 1]), P[:, 0] + .10, .42 - P[:, 2]]), "paint", ["glass"], size=.025)
    band(c, lambda P: P[:, 0] - np.interp(P[:, 1], [.80, .955, 1.01, 1.04, 1.06], [-.405, -.352, -.372, -.400, -.430]), .0027, "dark", lambda P: (P[:, 2] > .15) & (P[:, 0] > -.5) & (P[:, 0] < -.3) & (P[:, 1] > .79), .03, ["paint"])
    fl = [(-.560, .855), (-.562, .802), (-.470, .798), (-.475, .852), (-.488, .864), (-.540, .862)]; band(c, lambda P: np.where((P[:, 2] > .5) & (abs(P[:, 0] + .55) < .15), sdf(fl, P[:, 0], P[:, 1]), 1.), .0020, "dark", lambda P: (P[:, 2] > .5) & (abs(P[:, 0] + .51) < .10), .025, ["paint"])
    G.LINING[:] = [lining(c, lambda p: p[:, 0] > -.42)]
    h = c.cut(lambda P: np.maximum(P[:, 0] + .345, P[:, 2] - G.ARMZ(P[:, 0])), "x", size=.022); c.drop(h)      # between the buttresses
    return ride(c.clean()), smooth

def extras(clean, roof):
    ray = finder(clean, roof); top = lambda x, z: ray((x, 3, max(z, .002)), (0, -1, 0))[1]; out = lambda x, y: ray((x, y, 3), (0, 0, -1))[2]; tail = lambda y, z: ray((-4, y, max(z, .002)), (1, 0, 0))[0]; m, fine, one = Mesh(), Mesh(), Mesh()
    body = finder(clean); deck = lambda x, z: body((x, 3, max(z, .002)), (0, -1, 0))[1]
    # splitter: a flat lip all round the nose
    e = path((2.160, .124, 0), (2.156, .124, .15), (2.143, .124, .30), (2.115, .123, .48), (2.048, .122, .685), (1.985, .122, .80), (1.910, .122, .880), (1.79, .125, .934), (1.650, .130, .940), n=4); inn = path((1.95, .125, 0), (1.95, .125, .15), (1.94, .125, .28), (1.91, .125, .43), (1.86, .126, .58), (1.80, .127, .69), (1.75, .129, .76), (1.70, .131, .82), (1.652, .133, .86), n=4)
    m.add(up(grid(np.stack([inn, inn * .3 + e * .7 + [0, .001, 0], e], 1), "black"))); m.add(toward(grid(np.stack([e, e - [.002, .008, 0], e - [.006, .022, 0]], 1), "black"), (1, 0, 1))); m.add(toward(grid(np.stack([e - [.006, .022, 0], inn * [1, 0, 1] + [-.05, .080, 0]], 1), "black"), (0, -1, 0)))
    o = path((1.00, .118, .958), (.60, .111, .962), (.10, .108, .974), (-.40, .108, .988), (-.80, .108, .994), (-1.0, .112, .992), n=4); m.add(outward(flat(grid(np.stack([o + [0, .030, -.03], o + [0, .026, -.002], o + [0, .016, .006], o + [0, -.010, .006], o + [0, -.024, -.14]], 1), "black", closed=True, caps=True))))
    m.add(prism([(2.02, 0), (1.95, .5), (1.75, .60), (.95, .60), (.93, .86), (-.94, .88), (-.96, .58), (-1.76, .58), (-1.76, 0)], lambda u, v, w: (u, .085 + w, v), "dark", .008))
    m.add(grid([[(2.02 - .35 * (z / .9) ** 3, y, z) for y in (.09, .30)] for z in (0, .25, .45, .6, .75, .86)], "dark"))
    # wheel wells
    for x, y, O in ((FX, FR, ARCHF), (RX, RR, ARCHR)):
        arc = [(x + (u - x) * 1.035, y + (v - y) * 1.035 if v > y else max(v, .10)) for u, v in O[::2]]; arc = arc if x > 0 else [(u, max(v, .16) if u < x else v) for u, v in arc]
        m.add(grid([[(u, v, float(OUT(u)) - .045 if edge else .58) for u, v in arc] for edge in (1, 0)], "dark")); m.add(grid([[(x, y * .5, .58) for _ in arc], [(u, v, .58) for u, v in arc]], "dark"))
    # buttresses: their inner sides run down to the opening, the window and the tail
    ez = lambda x: float(G.ARMZ(x)); ey = lambda x: top(x, ez(x)); wz = lambda x: min(float(FOOTZ(x)), ez(x) - .008); wy = lambda x: min(float(FOOTY(x)), ey(x) - .004) if x > LIPX else deck(x, wz(x)) + .0012
    xs = np.r_[np.linspace(-.345, -.78, 13), np.linspace(-.82, -1.38, 16), -1.42, -1.455, np.linspace(-1.50, -1.70, 6)]
    wall = lambda x, t: (x, ey(x) + (wy(x) - ey(x)) * (.30 * t + .70 * float(ease(t))), ez(x) + (wz(x) - ez(x)) * t)
    m.add(up(grid([[wall(x, t) for t in np.linspace(0, 1, 9)] for x in xs], "inner")))
    # the glazed opening behind the roof, with its toothed edge; a painted bridge; the engine window in a black frame
    xo = np.linspace(-.345, -.783, 12); cap = lambda x: wz(x) * float(np.sqrt(max(0, 1 - max(0, (-.735 - x) / .048) ** 2.6)))
    m.add(toward(grid([[(x, wy(x) - d, wz(x) - q) for d, q in ((0, 0), (.012, .002), (.030, .006))] for x in xo], "black"), (0, .3, -1))); m.add(up(grid([[(x, wy(x) - .024, (wz(x) - .004) * t) for t in (0, .35, .7, 1)] for x in xo], "glass")))
    ys = lambda x: wy(x) + .004
    m.add(up(grid([[(x + (-.735 - x) * 0, ys(x) - .004 * t * t, wz(x) * t) for t in (0, .3, .6, .85, 1)] for x in np.linspace(-.768, -.900, 6)], "inner"))); m.add(toward(grid([[(-.768, ys(-.768) - d, wz(-.768) * t) for t in (0, .5, 1)] for d in (0, .035)], "inner"), (1, 0, 0)))
    for z in np.linspace(.014, .118, 5): m.add(outward(box((-.342, top(-.34, z) - .060, z - .008), (-.385, top(-.34, z) - .036, z + .008), "black")))
    m.add(up(grid([[(x, top(x, z) - .014 if x > -.35 else wy(x) - .010, z) for z in np.linspace(0, .134, 6)] for x in (-.335, -.348, -.366)], "gloss")))
    f = [(x, wz(x), wy(x)) for x in np.linspace(-.892, END, 14)]
    for k, dy, s in ((1, .0015, "black"), (.90, .0050, "glass")): m.add(up(grid([[(x if k == 1 else x * .955 - .0515, y + dy + .004 * (1 - t * t), z * k * t) for t in (0, .35, .7, 1)] for x, z, y in f], s)))
    m.add(up(grid([[(x, y, z) for z in np.linspace(0, wz(-1.42), 5)] for x, y in ((END + .004, .690), (LIPX, .672))], "dark"))); m.add(toward(grid([[(END, y, z) for z in np.linspace(0, wz(END), 5)] for y in (wy(END), .690)], "dark"), (-1, 0, 0))); m.add(toward(grid([[(LIPX - .001, deck(LIPX - .001, z) - d, z) for z in np.linspace(0, wz(LIPX) + .10, 8)] for d in (0, .05)], "inner"), (1, 0, 0)))
    # roof intake with a wide oval mouth, lettered vent in the middle of the bonnet
    st = [(.185, .150, .038), (.12, .168, .040), (.04, .183, .031), (-.08, .186, .024), (-.20, .186, .013), (-.32, .186, .002)]; rows = [[(x + (.03 * np.sin(t) ** 2 if i < 1 else 0), top(x, w * np.sin(t)) - .003 + h * max(0, np.cos(t)) ** .6, w * np.sin(t)) for t in np.linspace(0, np.pi / 2, 13)] for i, (x, w, h) in enumerate(st)]; m.add(up(grid(rows, "inner")))
    lip = [np.array([.335 - .125 * (1 - np.cos(t)) ** 1.0, 0,   .154 * np.sin(t)]) for t in np.linspace(0, np.pi / 2, 13)]; lip = [np.array([p[0], top(p[0], p[2]) + .002, p[2]]) for p in lip]; hood = [np.array(p) + [.002, -.002, 0] for p in rows[0]]
    m.add(up(grid([[a, a + (b - a) * .5 + [0, -.012 * np.cos(t), 0], b] for a, b, t in zip(lip, hood, np.linspace(0, np.pi / 2, 13))], "dark"))); m.add(tube([p + [0, .001, 0] for p in lip], .004, "inner", 6)); m.add(tube([p + [.001, .001, 0] for p in hood], .0035, "inner", 6))
    # rear vents: curved slats
    for O, n, a, c, dy, lift in ((VENTR, 9, -1.70, -1.27, .020, 1), ):
        e = np.vstack([O, O[:1]])
        for x in np.linspace(a, c, n):
            hit = [p[1] + (q[1] - p[1]) * (x - p[0]) / (q[0] - p[0]) for p, q in zip(e, e[1:]) if (p[0] - x) * (q[0] - x) < 0]
            if len(hit) >= 2: z0, z1 = min(hit), max(hit); zs = np.linspace(z0 + .003, z1 - .003, 5); bow = lambda z: .018 * np.sin(np.pi * (z - z0) / (z1 - z0)); m.add(up(grid([[(x + bow(z) * lift + dx, top(x, z) + q, z) for z in zs] for dx, q in ((.017, -.028), (.006, -.012), (-.014, -.004), (-.020, -.006))], "carbon")))
    # lid over the bonnet's hollow, washer jets
    lid = lambda x, z, d=0: (x, top(x, abs(z)) + d + .010 * float(ease((x - 1.488) / .06)), z); zs = np.linspace(-1, 1, 11)
    one.add(up(grid([[lid(x, z * .099, -.0004 if abs(z) == 1 and x < 1.5 else 0) for z in zs] for x in (1.488, 1.505, 1.53, 1.552, 1.560)], "inner"))); one.add(toward(grid([[np.array(lid(1.560, z * .099)) - [0, d, 0] for z in zs] for d in (0, .007)], "inner"), (1, 0, 0))); one.add(toward(grid([[np.array(lid(1.558, z * .099)) - [.0, d, 0] for z in zs] for d in (.007, .030)], "dark"), (1, 0, 0)))
    for d in (1, -1): one.add(toward(grid([[np.array(lid(x, d * .099)) - [0, q, 0] for q in (0, .012)] for x in (1.488, 1.505, 1.53, 1.552, 1.560)], "inner"), (0, 0, d)))
    fine.add(outward(prism([(1.440, .278), (1.470, .280), (1.470, .288), (1.440, .290)], lambda u, v, w: (u, top(1.455, .284) - .002 + w + (1.455 - u) * .22, v), "black", .009)))
    # headlamps: three round lights in bright barrels behind clear covers
    dn = lambda x, z, d: np.array([x, top(x, z) - d, z]); look = (1, .22, .22)
    for x, z, r in ((1.742, .789, .035), (1.827, .686, .050), (1.882, .563, .048)): c = dn(x, z, .030); m.add(collar(c, look, r)); fine.add(beam(c, look, r - .002)); fine.add(tube([c + .002 * np.array(look) + (r + .006) * (np.cos(t) * frame(look)[1] + np.sin(t) * frame(look)[2]) for t in np.linspace(0, 2 * np.pi, 25)], .003, "steel2", 5, caps=False))
    m.add(tube([dn(x, z, -.0004) for x, z in np.vstack([LAMP, LAMP[:1]])], .0030, "dark", 5, caps=False))
    c = np.array([2.050, .321, .594]); m.add(collar(c, (1, 0, .10), .028)); fine.add(beam(c, (1, 0, .10), .026)); m.add(outward(tube([c - [.075, 0, .005], c - [.004, 0, 0]], [.030, .032], "housing", 14)))
    # tail lamps
    for (z, y), s in zip(ROUND, ("tail2", "lens", "lens")):
        x = tail(y, z); r = RL - .003; a = np.linspace(0, 2 * np.pi, 27); ring = lambda q, d: [(x + d, y + q * np.sin(t), z + q * np.cos(t)) for t in a]
        m.add(toward(grid([ring(r, .020), ring(r - .001, .010), ring(r - .006, .008), ring(r - .008, .016)], "steel2"), (-1, 0, 0))); m.add(toward(grid([ring(r - .007, .014), ring(r * .55, .006), ring(.002, .004)], s), (-1, 0, 0)))
        for q, n in ((.62, 10), (.30, 5)):
            for t in np.linspace(0, 2 * np.pi, n, endpoint=False): fine.add(ball((x + .006, y + q * r * np.sin(t), z + q * r * np.cos(t)), (.004, .0055, .0055), "tail" if s == "tail2" else "steel", n=5))
    # number plate with the name
    PX = lambda y: tail(.55, .08) + .010 - (.55 - y) * .36; m.add(outward(prism([(0, .496), (.112, .496), (.112, .628), (0, .628)], lambda u, v, w: (PX(v) - w, v, u), "gloss", .007))); one.add(toward(word("CCXR", lambda p, v: (PX(.542 + v) - .0095, .542 + v, p), "steel", .056, shear=.22, bold=.04), (-1, 0, 0)))
    big = lambda o: [(z * 1.10, .345 - (.360 - y) * 1.12) for z, y in o]; O = [(0, .360), (.150, .360), (.163, .356), (.169, .345), (.166, .333), (.092, .230), (.084, .221), (.073, .218), (0, .218)]; I = [(0, .305), (.122, .305), (.130, .301), (.131, .294), (.127, .287), (.073, .243), (.067, .239), (.060, .238), (0, .238)]; O, I = big(O), big(I); X = lambda y: -2.090 - (.36 - y) * .05
    ro = lambda e, y0, k: [(X(y) + e, y0 + (y - y0) * k, z * k) for z, y in O]
    m.add(outward(flat(grid([[(-1.90, y, z * .97) for z, y in O], ro(.011, .289, 1)], "black"), 40))); m.add(outward(flat(grid([ro(.012, .289, 1.0), ro(.010, .289, 1), ro(.002, .289, .985), ro(0, .289, .955), [(X(y) - .0005, y, z) for z, y in I], [(X(y) + .010, y, z) for z, y in I]], "silver"), 40))); m.add(toward(flat(grid([[(X(y) + .010, y, z) for z, y in I], [(-1.90, y, z) for z, y in I]], "dark"), 35), (0, 0, -1))); m.add(toward(grid([[(-1.99, y, 0), (-1.99, y, .14)] for y in (.225, .31)], "dark"), (-1, 0, 0)))
    rail = path((-2.035, .135, .105), (-2.055, .195, .145), (-2.066, .250, .186), (-2.066, .256, .215), (-2.050, .254, .33), (-2.043, .256, .45), (-2.040, .260, .560), (-2.037, .254, .590), (-2.028, .225, .604), (-2.012, .160, .617), (-2.004, .132, .618), n=4) * [1, .60, 1] + [.035, .104, 0]; m.add(tube(rail, .0055, "carbon", 6))
    tray = [[(x + (-1.70 - x) * t, y + (.10 - y) * t ** .8, z + (.03 * t if z > .5 else 0)) for t in (0, .25, .5, .75, 1)] for x, y, z in rail]; m.add(grid(tray, "dark")); leg = [r for r in tray if r[0][2] > .585]
    for d in (1, -1): m.add(toward(grid([[np.array(p) + [0, 0, .003 * d] for p in r] for r in leg[:-6]], "dark"), (0, 0, d)))
    m.add(toward(grid([[(-1.74, y, z) for y in (.09, .335)] for z in (.06, .35, .66)], "dark"), (-1, 0, 0)))
    for q in (.250, .355, .460): y = float(np.interp(q, rail[:, 2], rail[:, 1])); m.add(outward(prism([(-2.030, y), (-2.005, .190), (-1.86, .150), (-1.75, .15), (-1.90, y - .06)], lambda u, v, w, q=q, y=y: (u, v, q + w + .10 * (y - v)), "black", .006)))
    # mirrors: white pods on an upright stalk
    a = path((.345, .752, .868), (.342, .785, .905), (.335, .815, .945), (.330, .840, .985), n=5); m.add(tube(a, list(np.linspace(.026, .017, len(a))), "inner", 10, 1.3))
    pod = [[(.335 + sx, .872 + .060 * q * np.sin(t) * (1 if np.sin(t) > 0 else .85), 1.012 + .088 * q * np.cos(t)) for t in np.linspace(0, 2 * np.pi, 28, endpoint=False)] for sx, q in ((.074, .05), (.067, .38), (.047, .70), (.013, .94), (-.020, 1), (-.045, .97))]; m.add(outward(grid(pod, "inner", closed=True, caps=True))); m.add(toward(grid([[p + (np.array([-.047 + .335, .872, 1.012]) - p) * k - [.0035, 0, 0] for k in (.06, .5, 1)] for p in np.vstack([pod[-1], pod[-1][:1]])], "glass"), (-1, 0, 0)))
    # badges: a golden shield with red bars on the nose, the name on both sides
    sh = np.array(path((2.122, 0), (2.108, .013), (2.080, .030), (2.055, .037), (2.030, .037), (2.020, .024), (2.014, 0), n=3)); mid_ = 2.066
    for k, h, s in ((1.10, .0012, "dark"), (1, .0026, "gold")): fine.add(outward(prism([(mid_ + (a - mid_) * k, max(0, b * k)) for a, b in sh], lambda u, v, w: (u, top(u, v) + .0004 + w, v), s, h)))
    for x in np.linspace(2.030, 2.096, 7): w = float(np.interp(x, sh[:, 0][np.argsort(sh[:, 0])], sh[:, 1][np.argsort(sh[:, 0])])) - .006; fine.add(up(grid([[(x + d, top(x + d, z) + .0042, z) for z in (0, w)] for d in (-.0026, .0026)], "red")))
    for d in (1, -1):
        at = lambda u0: lambda p, v: (lambda x, y: (x, y, d * (out(x, y) + .0035)))(-.838 + d * (p + u0), .494 + v - .095 * d * (p + u0))
        one.add(toward(word("CCX", at(-.036), "white", .072, shear=.20, bold=.05), (0, 0, d))); one.add(toward(word("R", at(.076), "red", .072, shear=.20, bold=.05), (0, 0, d)))
    own = finder(clean); under = lambda x, z: own((x, 3, max(z, .002)), (0, -1, 0))[1] - .0035      # driver's view: the game cuts the body off at the windscreen; dark sheets close the gap to its dashboard
    one.add(toward(grid([[(1.407, under(1.407, abs(z)), z), (1.407, .660, z)] for z in np.linspace(-.752, .752, 33)], "dark"), (-1, 0, 0)))
    for d in (1, -1): one.add(toward(grid([[(x, under(x, .752), .752 * d), (x, .600 if x < .9 else .660, .752 * d)] for x in np.linspace(.86, 1.407, 15)], "dark"), (0, 0, -d)))
    inside, his = cabin(top); fine.add(inside); one.add(his)
    m.P[:, 2] = np.maximum(m.P[:, 2], 0)
    for q in (m, fine, one): ride(q)
    return m, fine, one

def wheel(R, w, hi):                                               # about the hub, outer face towards +z: seven flat spokes that widen into the rim
    n, lip, z = 72 if hi else 28, R - .066, w / 2; m = Mesh()
    m.add(lathe([(lip - .004, z - .014), (lip + .012, z - .004), (R - .045, z), (R - .016, z - .008), (R - .003, z - .028), (R, z - .06), (R, -z + .05), (R - .01, -z + .012), (lip, -z)] if hi else [(lip, z - .008), (R - .03, z), (R, z - .03), (R, -z + .02), (lip, -z)], "tyre", n))
    m.add(lathe([(lip + .003, z - .010), (lip - .003, z - .005), (lip - .010, z - .006), (lip - .024, z - .020), (lip - .028, z - .07), (lip - .038, -z + .03)] if hi else [(lip, z - .006), (lip - .024, z - .020), (lip - .03, z - .08)], "rim", n)); m.add(lathe([(lip - .02, -z + .05), (.02, -z + .05)] if hi else [(lip - .01, z - .085), (.02, z - .085)], "dark", n // 2))
    for k in range(7):
        rows = []; st = ((.030, .024, .034, -.040), (.070, .0225, .034, -.036), (.12, .0225, .032, -.031), (.170, .025, .030, -.026), (lip - .045, .030, .026, -.022), (lip - .024, .040, .020, -.019), (lip - .006, .060, .012, -.015)) if hi else ((.030, .023, .026, -.040), (lip - .045, .029, .020, -.022), (lip - .006, .054, .010, -.015))
        for r, half, th, dz in st:
            t = k * 2 * np.pi / 7 + np.pi / 2; c, s = np.cos(t), np.sin(t); sec = [(-.92, -1), (-1, .45), (-.80, .85), (0, 1), (.80, .85), (1, .45), (.92, -1)] if hi else [(-1, -1), (-.8, .7), (.8, .7), (1, -1)]
            rows.append([(r * c - a * half * s, r * s + a * half * c, z + dz + b * th * .5 - .012) for a, b in sec])
        g = grid(rows, "rim", closed=True); g = g if (g.N[:, 2] * (g.P[:, 2] - z + .04)).sum() > 0 else Mesh(g.P, -g.N, g.T[:, ::-1], g.S); m.add(flat(g, 45))
    m.add(outward(tube([(0, 0, z - .085), (0, 0, z - .034), (0, 0, z - .028)] if hi else [(0, 0, z - .085), (0, 0, z - .03)], [.052, .050, .044] if hi else .046, "rim", 24 if hi else 6)))
    m.add(outward(tube([(0, 0, z - .03), (0, 0, z - .025), (0, 0, z - .0235)] if hi else [(0, 0, z - .03), (0, 0, z - .024)], [.036, .036, .033] if hi else .034, "gloss", 24 if hi else 6)))
    if hi: m.add(outward(prism([(0, -.024), (.012, -.014), (.017, .004), (.017, .018), (.008, .021), (-.008, .021), (-.017, .018), (-.017, .004), (-.012, -.014)], lambda u, v, q: (u, v, z - .024 + q), "gold", .004))); m.add(brake(z, R=.196 if w < .3 else .190, grooves=0)); m.add(caliper(z, rear=False))
    return m

MATS = {**PC_MATS, "paint": dict(c="#4A2313", r=.26, m=.45, paint=1), "inner": dict(c="#4A2313", r=.26, m=.45, paint=1), "gloss": dict(c="#16171a", r=.26, m=.08), "gold": dict(c="#E39A1E", r=.35, m=.35), "red": dict(c="#c4151c", r=.35, m=0), "orange": dict(c="#5a3a2a", r=.5, m=0), "rim": dict(c="#C2C5C9", r=.30, m=.70), "caliper": dict(c="#2a2c30", r=.35, m=.2), "disc": dict(c="#4b4e53", r=.34, m=.35), "housing": dict(c="#6d7278", r=.34, m=.45), "marker": dict(c="#b9b6ae", r=.2, m=.2), "silver": dict(c="#c3c6c9", r=.30, m=.75), "tail": dict(c="#6f070d", r=.2, m=.1), "tail2": dict(c="#c8141c", r=.2, m=0)}

if __name__ == "__main__":
    glow = [[x + MOVE - .02, y + LIFT, s * z, .06, .06] for x, z, y in ((-1.93, *ROUND[0]), (-1.88, *ROUND[1]), (-1.84, *ROUND[2])) for s in (1, -1)]
    build("pc/ccxr", "Koenigsegg CCXR, for a detailed view", dict(L=L, W=W, foot=.70, wsX=1.38 + MOVE, glow=glow, mats=MATS), bodywork, canopy, extras, wheel,
        front=FRONT, rear=REAR, hi=(21450, 4400), lo=(2700, 560, 1200), move=MOVE, clear=True)
