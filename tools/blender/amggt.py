"""Mercedes-AMG GT 63 PRO for the race: shapes the car from measured curves, bakes its shade and writes js/models/amggt.js.

    venv/bin/python tools/blender/amggt.py [--view FILE.json]          (set up as for one1.py)

Sizes are the real ones (4.728 x 1.984 x 1.354 m, wheelbase 2.70 m); the shapes were drawn by eye from photos.
"""
import sys
from pathlib import Path
import bpy                                                        # first: mathutils comes with it
import numpy as np
sys.path.insert(0, str(Path(__file__).parent))
from carkit import *

L, W = 4.728, 1.984
FX, RX, FR, RR = 1.424, -1.276, 0.354, 0.358                      # axles and tyre radii
AF, AR = 0.388, 0.392                                             # wheel arch radii

# ── lower body: a long bonnet with two raised edges, an upright nose and round haunches ──
XS = [2.33, 2.22, 2.04, 1.82, 1.60, 1.424, 1.20, .92, .50, .08, -.36, -.72, -1.02, -1.276, -1.56, -1.82, -2.06, -2.26]
A = [0, .26, .48, .66, .80, .91, 1]
NOSE, TAIL = curve([(0, 0), (.26, .012), (.48, .045), (.66, .11), (.80, .20), (.91, .31), (1, .43)]), curve([(0, 0), (.26, .012), (.48, .045), (.66, .105), (.80, .19), (.91, .285), (1, .39)])
NW, TW = [1, .85, .6, .32, .12, 0], [0, .1, .3, .65, 1]
HALF = curve([(1.90, .845), (1.6, .895), (1.424, .905), (1.1, .885), (.7, .86), (.2, .855), (-.3, .87), (-.7, .90), (-1.0, .93), (-1.276, .94), (-1.8, .895), (-2.26, .80)])
LINES = [(0, curve([(2.33, .700), (2.2, .762), (1.9, .836), (1.5, .890), (1.1, .933), (.7, .965), (0, .97), (-.7, .975), (-1.3, .985), (-1.8, .985), (-2.08, .968), (-2.26, .925)])),
    (.26, curve([(2.32, .698), (2.2, .762), (1.9, .838), (1.5, .892), (1.1, .934), (.7, .965), (0, .97), (-.7, .975), (-1.3, .985), (-1.8, .985), (-2.08, .967), (-2.26, .923)])),
    (.48, curve([(2.28, .688), (2.15, .772), (1.9, .872), (1.5, .936), (1.1, .967), (.7, .971), (0, .965), (-.7, .975), (-1.3, .99), (-1.8, .985), (-2.05, .964), (-2.24, .916)])),
    (.66, curve([(2.22, .645), (2.1, .722), (1.9, .806), (1.6, .872), (1.3, .908), (1.0, .928), (.6, .94), (.1, .943), (-.4, .955), (-.9, .985), (-1.276, 1.0), (-1.75, .982), (-2.0, .953), (-2.2, .900)])),
    (.80, curve([(2.13, .600), (2.0, .690), (1.8, .808), (1.6, .872), (1.424, .905), (1.1, .915), (.7, .915), (.2, .92), (-.4, .935), (-.9, .965), (-1.276, .982), (-1.65, .962), (-1.9, .926), (-2.1, .872)])),
    (.91, curve([(2.02, .580), (1.85, .695), (1.6, .815), (1.424, .857), (1.1, .872), (.7, .88), (.2, .888), (-.4, .90), (-.9, .93), (-1.276, .945), (-1.6, .922), (-1.8, .885), (-2.0, .832)])),
    (1, curve([(1.90, .565), (1.75, .665), (1.6, .742), (1.424, .785), (1.1, .80), (.7, .812), (.2, .822), (-.4, .838), (-.9, .868), (-1.276, .885), (-1.55, .862), (-1.72, .826), (-1.88, .780)]))]
OUT = curve([(1.90, .90), (1.6, .955), (1.424, .968), (1.1, .945), (.7, .92), (.2, .91), (-.3, .925), (-.7, .95), (-1.0, .98), (-1.276, .992), (-1.6, .975), (-1.85, .925), (-2.2, .83)])
LOW = curve([(1.90, .15), (1.3, .15), (.8, .145), (-.9, .145), (-1.35, .20), (-2.2, .30)])
DOWN = [0, .16, .38, .60, .82, 1]
WAIST = curve([(-1.0, 0), (-.7, .4), (-.3, 1), (.5, 1), (.85, .5), (1.05, 0)])
def btop(i, j):
    a = A[j]; x = XS[i] - (NOSE(a) * NW[i] if i < 5 else 0) + (TAIL(a) * TW[i - 13] if i >= 13 else 0); z = a * HALF(x)
    ln = curve([(q, f(x)) for q, f in LINES]); return x, ln(a), z
def bskirt(i, j, k):
    x, y, z = btop(i, j); d = DOWN[k]; I, J = len(XS) - 1, len(A) - 1; a = A[j]
    if 0 < i < I or j == J:                                       # sides and corners
        zz = z + (OUT(x) - z) * [0, .70, 1, .95, .92, .84][k] - WAIST(x) * [0, 0, 0, .023, .008, 0][k]; xx = x
        if i == 0: xx += [0, .022, .026, .018, .0, -.04][k]
        if i == I: xx += [0, -.030, -.040, -.022, .008, .035][k]
        return xx, y + (LOW(x) - y) * d, zz
    if i == 0: lo = curve([(0, .15), (.6, .145), (1, .15)])(a); return x + [0, .020, .024, .014, -.008, -.05][k], y + (lo - y) * d, z * (1 + .015 * [0, 1, 1.4, 1.4, 1.2, 1][k])
    lo = .30; return x + [0, -.034, -.044, -.014, .055, .13][k], y + (lo - y) * d, z

# ── cabin: set far back, one long arc from the windscreen to the tail ──
CX = [.32, .12, -.12, -.42, -.75, -1.10, -1.42, -1.70, -1.94]
CA = [0, .4, .75, 1]
CHALF = curve([(.32, .515), (.12, .55), (-.12, .57), (-.42, .575), (-.75, .57), (-1.10, .555), (-1.42, .545), (-1.70, .54), (-1.94, .53)])
CY = curve([(.32, 1.300), (.12, 1.338), (-.12, 1.354), (-.42, 1.343), (-.75, 1.300), (-1.10, 1.222), (-1.42, 1.130), (-1.70, 1.045), (-1.94, .975)])
CDROP = curve([(0, 0), (.4, .006), (.75, .022), (1, .050)])
BASEX, BASEZ = curve([(0, 1.06), (.4, 1.02), (.75, .88), (1, .70)]), curve([(0, 0), (.4, .34), (.75, .60), (1, .735)])
SIDEB = curve([(.70, .735), (.4, .765), (0, .785), (-.4, .79), (-.8, .775), (-1.2, .74), (-1.6, .69), (-2.1, .64)])
def ctop(i, j): a = CA[j]; x = CX[i] - (.05 * a ** 2 * (1 - i / 3) if i < 3 else 0); return x, CY(x) - CDROP(a) * (1 if i < 6 else .75), a * CHALF(x)
def cskirt(i, j, k):
    x, y, z = ctop(i, j); t = [0, .1, .4, .7, 1][k]; a = CA[j]; I = len(CX) - 1
    if i == 0: bx, bz, by = BASEX(a), BASEZ(a), curve([(0, .915), (.6, .91), (1, .875)])(a)
    elif i == I: bx, bz, by = x - .1, a * .60, .930
    else: bx = x + (.36 * (1 - i / 4) if i < 4 else 0); bz, by = SIDEB(bx), curve([(.70, .875), (.2, .885), (-.4, .90), (-.9, .93), (-1.5, .942), (-2.2, .905)])(bx)
    b = .035 * np.sin(np.pi * t) * (1 if i < 5 else .4); n = np.array([bx - x, bz - z]); n = n / max(np.hypot(*n), 1e-6)
    return x + (bx - x) * t + n[0] * b * .8, y + (by - y) * t + b * .5, z + (bz - z) * t + n[1] * b

# ── outlines: side view (x, y), from above (x, z), from the front or back (z, y); a point given twice is a sharp corner ──
sharp = lambda *p: [q for q in p for _ in (0, 1)]
GRILLE = smooth_loop([(0, .640), (.30, .636), (.43, .612), (.555, .540), (.625, .440), (.600, .350), (.545, .278), (.590, .185), (0, .185), (-.590, .185), (-.545, .278), (-.600, .350), (-.625, .440), (-.555, .540), (-.43, .612), (-.30, .636)], 5)
INTAKE = smooth_loop([(.660, .490), (.660, .490), (.770, .478), (.858, .440), (.895, .350), (.900, .270), (.885, .212), (.800, .212), (.815, .260), (.812, .330), (.775, .405), (.720, .455)], 5)      # a black wedge at each corner, wide at the bottom
LAMP = smooth_loop([(2.185, .535), (2.185, .535), (2.120, .535), (1.985, .600), (1.820, .700), (1.625, .800), (1.625, .800), (1.668, .842), (1.820, .792), (1.972, .712), (2.090, .620)], 5)
STRAKE = smooth_loop(sharp((.965, .738), (.640, .708), (.645, .684), (.868, .682), (.835, .560), (.690, .330), (.722, .330), (.885, .530), (.965, .690)), 3)
DLO = smooth_loop([(.60, .955), (.60, .955), (.44, 1.085), (.26, 1.195), (.04, 1.262), (-.24, 1.285), (-.55, 1.258), (-.84, 1.180), (-1.06, 1.080), (-1.15, 1.015), (-1.08, .988), (-.80, .975), (-.30, .962), (.20, .955)], 5)
RWIN = smooth_loop([(-.80, 0), (-.82, .34), (-.90, .43), (-1.10, .445), (-1.45, .425), (-1.66, .40), (-1.74, .33), (-1.77, 0), (-1.74, -.33), (-1.66, -.40), (-1.45, -.425), (-1.10, -.445), (-.90, -.43), (-.82, -.34)], 4)
TAILL = smooth_loop([(.23, .807), (.23, .807), (.33, .826), (.50, .858), (.74, .872), (.90, .862), (.90, .80), (.72, .775), (.45, .775), (.33, .790)], 4)
PLATE = smooth_loop(sharp((-.30, .70), (.30, .70), (.27, .565), (-.27, .565)), 4)
SLIT = smooth_loop([(.765, .640), (.765, .640), (.850, .620), (.893, .550), (.890, .455), (.860, .430), (.850, .510), (.820, .580)], 4)
DOORX, DOORXR = curve([(.15, .555), (.5, .56), (.75, .565), (.95, .60)]), curve([(.22, -.48), (.35, -.55), (.50, -.70), (.65, -.86), (.78, -.92), (.95, -.88)])

def bodywork():
    b = shell(*cage(len(XS) - 1, len(A) - 1, 5, btop, bskirt), 2, "paint"); clean = Mesh(b.P, b.N, b.T, b.S, b.U)
    b.cut(lambda P: P[:, 1] - curve([(-2.4, .435), (-2.0, .40), (-1.68, .30), (-.9, .235), (1.0, .225), (1.8, .19), (2.4, .175)])(P[:, 0]), "carbon", size=.06)      # black sill and diffuser
    for x, y, R in ((FX, FR, AF), (RX, RR, AR)):                    # wheel arches with a lip turned inwards
        h = b.cut(arch(x, y, R), size=.05); E = b.rim(h); rest = b.T[~h]; have = {(int(t[(i + 1) % 3]), int(t[i])) for t in rest for i in range(3)}; b.drop(h); E = np.array([e for e in E if e in have])
        a, c = b.P[E[:, 0]], b.P[E[:, 1]]; k = len(a); q = np.arange(k); inn = np.array([0, 0, -.04]); b.add(Mesh(np.vstack([a, c, a + inn, c + inn]), None, np.vstack([np.c_[q, q + k, q + 2 * k], np.c_[q + k, q + 3 * k, q + 2 * k]]), "black"))
    h = b.cut(above(LAMP), "lampbox", size=.03); cover = b.take(h); cover.S[:] = "cover"; b.pocket(h, move(-.022, -.036, -.006), "black", "dark")
    h = b.cut(front(GRILLE), "x", size=.035); b.pocket(h, move(-.075, 0, 0), "black", "dark")
    h = b.cut(front(INTAKE), "x", size=.03); b.pocket(h, lambda P, N: -.050 * N, "dark", "dark")
    h = b.cut(side(STRAKE, .3), "x", size=.03); b.pocket(h, move(0, 0, -.030), "black", "black")
    h = b.cut(back(TAILL), "x", size=.03); b.pocket(h, move(.022, 0, 0), "black", "black")
    h = b.cut(back(PLATE), "x", size=.035); b.pocket(h, move(.030, 0, 0), "paint", "paint")
    h = b.cut(back(SLIT, -1.6), "x", size=.03); b.pocket(h, move(.03, 0, -.02), "black", "black")
    skin = ["paint", "carbon"]                                      # shut lines
    band(b, lambda P: P[:, 0] - DOORX(P[:, 1]), .003, "dark", lambda P: (P[:, 2] > .55) & (P[:, 1] > .20) & (abs(P[:, 0] - .57) < .15), .06, skin)
    band(b, lambda P: P[:, 0] - DOORXR(P[:, 1]), .003, "dark", lambda P: (P[:, 2] > .55) & (P[:, 1] > .20) & (abs(P[:, 0] + .72) < .32), .06, skin)
    band(b, lambda P: P[:, 1] - .795, .009, "dark", lambda P: (P[:, 2] > .6) & (P[:, 0] < -.62) & (P[:, 0] > -.82), .04, skin)                                        # door handle
    band(b, lambda P: P[:, 2] - curve([(.7, .80), (1.2, .765), (1.66, .76), (2.0, .60), (2.12, .50)])(P[:, 0]), .003, "dark", lambda P: (P[:, 0] > .72) & (P[:, 0] < 1.66) & (P[:, 1] > .7), .06, skin)
    band(b, lambda P: P[:, 0] - curve([(0, 2.265), (.4, 2.225), (.6, 2.13)])(P[:, 2]), .003, "dark", lambda P: (P[:, 0] > 2.05) & (P[:, 2] < .52) & (P[:, 1] > .67), .06, skin)
    band(b, lambda P: P[:, 1] - .807, .007, "dark", lambda P: (P[:, 0] < -1.9) & (P[:, 2] < .25) & (P[:, 1] < .85), .04, skin)
    return b.clean(), cover, clean

def canopy():
    c = shell(*cage(len(CX) - 1, 3, 4, ctop, cskirt), 2, "paint"); v = .75; smooth = Mesh(c.P, c.N, c.T, c.S, c.U)
    pillar = curve([(.2, .475), (.45, .59), (.72, .685), (1.1, .84)])
    c.cut(lambda P: np.maximum.reduce([v - P[:, 3], P[:, 2] - pillar(P[:, 0]), .20 - P[:, 0]]), "glass", size=.05)
    c.cut(lambda P: np.maximum(sdf(DLO, P[:, 0], P[:, 1]), .45 - P[:, 2]), "glass", size=.04)
    band(c, lambda P: sdf(DLO, P[:, 0], P[:, 1]) - .009, .009, "black", lambda P: P[:, 2] > .45, .05)                  # black trim round the side glass
    band(c, lambda P: P[:, 0] - .02 + .30 * (P[:, 1] - 1.0), .010, "black", lambda P: (P[:, 2] > .45) & (P[:, 1] < 1.27), .05, ["glass"])
    c.cut(lambda P: np.maximum(sdf(RWIN, P[:, 0], P[:, 2]), 1.0 - P[:, 1]), "glass", size=.05)
    return c.clean(), smooth

# ── parts bolted on ──
def extras(clean, roof):
    ray = finder(clean, roof); top = lambda x, z: ray((x, 3, max(z, .002)), (0, -1, 0))[1]; fx = lambda z, y: ray((4, y, max(z, .002)), (-1, 0, 0))[0]; rx = lambda z, y: ray((-4, y, max(z, .002)), (1, 0, 0))[0]; m, fine, one = Mesh(), Mesh(), Mesh()
    # splitter
    m.add(prism([(2.345 - .92 * float(NOSE(z / .90)), z) for z in np.linspace(0, .84, 13)] + [(1.90, .93), (1.80, .945), (1.80, .72), (1.9, 0)], lambda u, v, w: (u, .125 + w, v), "carbon", .018))
    # grille bars, frame and star
    G = np.array([p for p in GRILLE if p[0] > .30 and p[1] > .45]); edge = lambda y: float(np.interp(y, *G[np.argsort(G[:, 1])][:, ::-1].T))
    for k in range(7):
        z0 = .043 + k * .086; zt = z0 * .80; y1 = .618 if zt < .30 else .618 - (zt - .30) * .60
        m.add(outward(grid([[(fx(z, y) - .022 + a, y, z + c) for a, c in ((-.03, -.018), (0, -.012), (0, .012), (-.03, .018))] for z, y in ((z0 * .93, .300), (z0, .43), (zt, y1))], "rim", closed=True, caps=True)))
    m.add(tube([(fx(z, .285) - .012, .285, z) for z in (0, .2, .4, .55)], .016, "black", 6))
    ring = lambda R, r, s, n: tube([(fx(R * abs(np.cos(t)), .475 + R * np.sin(t)) + .004, .475 + R * np.sin(t), R * np.cos(t)) for t in np.linspace(-np.pi / 2, np.pi / 2, n)], r, s, 6)
    m.add(ring(.112, .0095, "chrome", 17)); x0 = fx(0, .475) + .004
    for t in (np.pi / 2, -np.pi / 6): m.add(tube([(x0, .475, 0), (x0, .475 + .106 * np.sin(t), .106 * np.cos(t))], [.014, .005], "chrome", 6))
    # sills, floor, dark walls behind the openings
    o = smooth_loop([(1.02, .135, .955), (.5, .125, .945), (0, .125, .945), (-.5, .125, .955), (-.87, .14, .975)], 3, False); m.add(blade(o, o - [0, -.012, .14], .022, "carbon"))
    m.add(prism([(2.14, 0), (2.08, .5), (1.86, .60), (1.02, .60), (1.0, .80), (-.86, .80), (-.88, .58), (-1.72, .58), (-1.72, 0)], lambda u, v, w: (u, .115 + w, v), "dark", .008))
    BACK = curve([(0, 0), (.2, .006), (.4, .03), (.55, .07), (.70, .135)])      # how far the round tail falls back towards its corners
    # diffuser with fins, four pipes
    m.add(grid([[(x + BACK(z), y, z) for z in (0, .2, .4, .55, .70)] for x, y in ((-1.70, .14), (-2.0, .20), (-2.16, .30), (-2.12, .40))], "dark"))
    for z in (.09, .21): m.add(prism([(-1.85, .16), (-2.12, .18), (-2.20, .23), (-2.18, .37), (-2.0, .36)], lambda u, v, w: (u, v, z + w), "carbon", .012))
    m.add(prism([(-1.80, .16), (-2.10, .17), (-2.19, .22), (-2.17, .40), (-1.95, .40)], lambda u, v, w: (u + BACK(.70), v, .69 + w), "carbon", .014))
    sq = lambda s: [(np.sign(np.cos(t)) * abs(np.cos(t)) ** .6 * s, np.sign(np.sin(t)) * abs(np.sin(t)) ** .6 * s * .72) for t in np.linspace(0, 2 * np.pi, 16, endpoint=False)]
    for z in (.385, .535): m.add(grid([[(x + BACK(z + p), .345 + q, z + p) for p, q in sq(s)] for x, s in ((-2.05, .064), (-2.245, .066), (-2.250, .056), (-2.12, .054))], "steel", closed=True)); m.add(grid([[(-2.13 + BACK(z), .345 + q, z + p) for p, q in sq(s)] for s in (.054, .001)], "dark", closed=True))
    # wheel wells
    for x, y, R in ((FX, FR, AF + .004), (RX, RR, AR - .004)):
        a = np.linspace(-.15, np.pi + .15, 26); arc = [(x + R * np.cos(t), y + R * np.sin(t)) for t in a]; arc = [(arc[0][0], .11)] + arc + [(arc[-1][0], .11 if x > 0 else .24)]
        m.add(grid([[(u, v, z + .055 * (z > .8 and v < .58)) for u, v in arc] for z in (.88, .58)], "dark")); m.add(grid([[(x, y * .5, .58) for _ in arc], [(u, v, .58) for u, v in arc]], "dark"))
    # mirrors
    y0 = top(.52, .80); m.add(tube(smooth_loop([(.53, y0 - .02, .80), (.52, y0 + .04, .86), (.50, y0 + .065, .92)], 4, False), .014, "mirror", 6, 1.8))
    pod = [[(.50 + sx, y0 + .10 + .062 * q * np.sin(t), .985 + .105 * q * np.cos(t)) for t in np.linspace(0, 2 * np.pi, 14, endpoint=False)] for sx, q in ((.12, .06), (.10, .50), (.05, .84), (0, 1), (-.05, 1), (-.065, .92))]; m.add(outward(grid(pod, "mirror", closed=True, caps=True)))
    # fixed wing on two low stands
    foil = [(0, .000), (.02, .014), (.10, .020), (.20, .017), (.30, .010), (.30, .004), (.20, -.010), (.10, -.014), (.02, -.010)]
    m.add(outward(grid([[(x0 - u * ch, y + v + .16 * u, z) for u, v in foil] for x0, y, ch, z in ((-1.985, 1.088, 1, 0), (-1.975, 1.088, 1, .30), (-1.94, 1.083, .98, .55), (-1.89, 1.070, .90, .70), (-1.835, 1.048, .72, .785), (-1.79, 1.020, .45, .82))], "carbon", closed=True, caps=True)))
    m.add(prism(smooth_loop([(-1.93, .95), (-2.02, 1.09), (-2.22, 1.115), (-2.14, .95)], 3), lambda u, v, w: (u, v, .42 + w), "carbon", .022))
    # lamps: two small projectors and a thin bright line
    for x, z, r in ((1.822, .748, .025), (1.932, .686, .023), (2.040, .606, .018)): c = np.array([x, top(x, z) - .032, z]); m.add(tube([c + [-.01, 0, 0], c + [.026, .010, .004]], r, "steel", 10)); m.add(tube([c + [.022, .009, .003], c + [.032, .012, .005]], [r * .78, r * .5], "lamp", 8))
    m.add(tube([(x, top(x, z) - .009, z) for x, z in smooth_loop([(2.105, .552), (1.985, .612), (1.825, .712), (1.665, .797)], 4, False)], .0075, "lamp", 6))      # bright brow along the top
    # tail lamps: three red blocks each side, number plate and star
    for a, c in ((.42, .53), (.56, .68), (.71, .83)): m.add(tube([(rx(z, .822 + .02 * (z - .4)) + .002, .822 + .02 * (z - .4), z) for z in (a, (a + c) / 2, c)], .017, "tail2", 7, 1.0))
    q = [(-.235, .582), (.235, .582), (.235, .682), (-.235, .682)]; m.add(prism([(max(z, 0), y) for z, y in q], lambda u, v, w: (rx(0, .63) + .012 - w, v, u), "dark", .012))
    xs = rx(0, .872) - .004; t = np.linspace(-np.pi / 2, np.pi / 2, 13); m.add(tube([(xs, .872 + .036 * np.sin(a), .036 * np.cos(a)) for a in t], .0045, "chrome", 5))
    for a in (np.pi / 2, -np.pi / 6): m.add(tube([(xs, .872, 0), (xs, .872 + .034 * np.sin(a), .034 * np.cos(a))], [.005, .002], "chrome", 5))
    # wiper
    pts = [ray((3, y, z), (-1, 0, 0)) for y, z in ((.972, .06), (.968, .24), (.975, .42))]; fine.add(tube([p + [.010, .010, 0] for p in pts], .006, "black", 5))
    # AMG on the plate, read from behind
    cu = bpy.data.curves.new("t", "FONT"); cu.body = "AMG"; cu.size = .105; cu.offset = .002; cu.shear = .25; cu.resolution_u = 2; me = bpy.data.objects.new("t", cu).to_mesh(); me.calc_loop_triangles()
    P = np.array([v.co[:2] for v in me.vertices]); T = np.array([t.vertices[:] for t in me.loop_triangles]); c = (P.max(0) + P.min(0)) / 2; q = Mesh(np.c_[0 * P[:, 0] + rx(0, .63) - .002, P[:, 1] - c[1] + .632, P[:, 0] - c[0]], None, T, "white"); one.add(q if q.N[:, 0].sum() < 0 else Mesh(q.P, -q.N, q.T[:, ::-1], q.S))
    for word, z0 in (("AMG", -.36), ("GT 63", .36)):
        cu = bpy.data.curves.new("t", "FONT"); cu.body = word; cu.size = .052; cu.offset = .0005; cu.shear = .2; cu.resolution_u = 2; me = bpy.data.objects.new("t", cu).to_mesh(); me.calc_loop_triangles()
        P = np.array([v.co[:2] for v in me.vertices]) * [1.25, 1]; T = np.array([t.vertices[:] for t in me.loop_triangles]); P -= (P.max(0) + P.min(0)) / 2; q = Mesh([(rx(abs(z0 + u), .893 + v) - .004, .893 + v, z0 + u) for u, v in P], None, T, "black"); one.add(q if q.N[:, 0].sum() < 0 else Mesh(q.P, -q.N, q.T[:, ::-1], q.S))
    m.P[:, 2] = np.maximum(m.P[:, 2], 0); return m, fine, one

def wheel(R, w, hi):                                               # about the hub, outer face towards +z
    n, lip, z = (44, R - .078, w / 2) if hi else (18, R - .078, w / 2); m = Mesh()
    m.add(lathe([(lip - .004, z - .014), (lip + .012, z - .004), (R - .045, z), (R - .016, z - .008), (R - .003, z - .028), (R, z - .06), (R, -z + .05), (R - .01, -z + .012), (lip, -z)] if hi else [(lip, z - .008), (R - .03, z), (R, z - .03), (R, -z + .02), (lip, -z)], "tyre", n))
    m.add(lathe([(lip + .002, z - .012), (lip - .010, z - .008), (lip - .018, z - .022), (lip - .024, z - .07), (lip - .034, -z + .03)] if hi else [(lip + .002, z - .010), (lip - .016, z - .012), (lip - .03, z - .08)], "rim", n))
    m.add(lathe([(lip - .02, -z + .05), (.02, -z + .05)] if hi else [(lip - .01, z - .085), (.02, z - .085)], "dark", n // 2))
    def bar(p, q, h0, h1, d0, d1, th):                              # one spoke from p to q in the wheel's plane
        p, q = np.array(p), np.array(q); u = (q - p) / np.hypot(*(q - p)); s = np.array([-u[1], u[0]]); rows = []
        for t in ((0, .5, 1) if hi else (0, 1)): c = p + (q - p) * t; hw = h0 + (h1 - h0) * t; d = d0 + (d1 - d0) * t; rows.append([(*(c + s * hw * a), z + d + b * th * .5) for a, b in ((-1, -1), (-.75, .75), (.75, .75), (1, -1))])
        g = grid(rows, "rim", closed=True); g = g if (g.N[:, 2] * (g.P[:, 2] - z - (d0 + d1) / 2)).sum() > 0 else Mesh(g.P, -g.N, g.T[:, ::-1], g.S); m.add(flat(g, 50))
    at = lambda r, a: (r * np.cos(a), r * np.sin(a))
    for k in range(10):                                            # ten spokes, each splitting in two on the way out
        a = k * np.pi / 5 + np.pi / 2
        if hi: bar(at(.030, a), at(.140, a), .015, .011, -.050, -.034, .026); bar(at(.132, a), at(lip - .010, a + .135), .009, .008, -.035, -.017, .018); bar(at(.132, a), at(lip - .010, a - .135), .009, .008, -.035, -.017, .018)
        else: bar(at(.030, a), at(lip - .012, a), .014, .020, -.045, -.018, .016)
    m.add(outward(tube([(0, 0, z - .085), (0, 0, z - .030)], .042, "rim", 12 if hi else 6))); m.add(outward(tube([(0, 0, z - .032), (0, 0, z - .024)], [.026, .024], "steel", 12 if hi else 6)))
    if hi:
        m.add(lathe([(.205, z - .125), (.205, z - .105), (.085, z - .105)], "disc", 30)); a = np.linspace(-.42, .42, 7) + (np.pi if w < .3 else 0)
        m.add(flat(outward(grid([[(r * np.cos(t), r * np.sin(t), q) for r, q in ((.120, z - .155), (.120, z - .082), (.155, z - .072), (.218, z - .082), (.218, z - .155))] for t in a], "caliper", closed=True, caps=True))))
    return m

MATS = {"paint": dict(c="#9DA1A7", r=.29, m=.72, paint=1, flake=1), "carbon": dict(c="#131417", r=.40, m=.05, carbon=1), "black": dict(c="#0b0c0e", r=.38, m=.05), "dark": dict(c="#050506", r=.9, m=0),
    "glass": dict(c="#0A1420", r=.07, m=.12), "chrome": dict(c="#C9CDD2", r=.18, m=1), "tyre": dict(c="#17181A", r=.85, m=0), "rim": dict(c="#33363b", r=.30, m=.5), "steel": dict(c="#B9BEC4", r=.24, m=1), "disc": dict(c="#6a6e73", r=.35, m=.85), "white": dict(c="#eeeeec", r=.5, m=0),
    "caliper": dict(c="#34373c", r=.4, m=.3), "lamp": dict(c="#ffffff", r=.1, m=0), "tail": dict(c="#8e0a10", r=.25, m=.1), "tail2": dict(c="#d4141c", r=.2, m=.1), "mirror": dict(c="#17181b", r=.35, m=.05), "cover": dict(c="#5d666f", r=.05, m=0)}

if __name__ == "__main__":
    glow = [[-2.23, .825, s * z, .15, .09] for z in (.47, .62, .77) for s in (1, -1)]
    build("amggt", "Mercedes-AMG GT 63 PRO", dict(L=L, W=W, foot=.60, wsX=1.06, glow=glow, mats=MATS), bodywork, canopy, extras, wheel,
        front=(FX, FR, .835, .275), rear=(RX, RR, .835, .300), hi=(11000, 1800), lo=(2000, 420, 1200), crease=1.4)
