"""Porsche 911 GT3 RS for the race: shapes the car from measured curves, bakes its shade and writes js/models/gt3rs.js.

    venv/bin/python tools/blender/gt3rs.py [--view FILE.json]          (set up as for one1.py)

Sizes are the real ones (4.572 x 1.900 x 1.322 m, wheelbase 2.457 m); the shapes were drawn by eye from photos.
"""
import sys
from pathlib import Path
import bpy                                                        # first: mathutils comes with it
import numpy as np
sys.path.insert(0, str(Path(__file__).parent))
from carkit import *

L, W = 4.572, 1.900
FX, RX, FR, RR = 1.236, -1.221, 0.350, 0.367                      # axles and tyre radii
AF, AR = 0.384, 0.398                                             # wheel arch radii

# ── lower body: a round nose with a wing on either side of the bonnet, wide haunches ──
XS = [2.215, 2.10, 1.93, 1.72, 1.48, 1.236, 1.02, .78, .42, .05, -.35, -.68, -.95, -1.221, -1.50, -1.74, -1.95, -2.13]
A = [0, .26, .48, .66, .80, .91, 1]
NOSE, TAIL = curve([(0, 0), (.26, .018), (.48, .055), (.66, .12), (.80, .21), (.91, .32), (1, .44)]), curve([(0, 0), (.48, .025), (.66, .06), (.80, .115), (.91, .19), (1, .29)])
NW, TW = [1, .86, .62, .35, .13, 0], [0, .1, .3, .65, 1]
HALF = curve([(1.80, .80), (1.6, .865), (1.236, .90), (1.0, .885), (.6, .845), (.1, .835), (-.35, .85), (-.7, .885), (-1.0, .92), (-1.221, .93), (-1.6, .91), (-2.13, .83)])
LINES = [(0, curve([(2.215, .600), (2.1, .660), (1.93, .705), (1.72, .748), (1.48, .792), (1.236, .836), (1.02, .874), (.78, .912), (.42, .94), (0, .94), (-.7, .94), (-1.221, .93), (-1.5, .915), (-1.74, .895), (-1.95, .885), (-2.13, .868)])),
    (.26, curve([(2.20, .597), (2.1, .655), (1.93, .702), (1.72, .745), (1.48, .789), (1.236, .832), (1.02, .870), (.78, .909), (.42, .94), (0, .94), (-.7, .94), (-1.221, .93), (-1.5, .915), (-1.74, .895), (-1.95, .885), (-2.13, .866)])),
    (.48, curve([(2.16, .590), (2.05, .655), (1.93, .697), (1.72, .742), (1.48, .784), (1.236, .823), (1.02, .860), (.78, .899), (.42, .935), (0, .938), (-.7, .935), (-1.221, .925), (-1.74, .888), (-2.13, .858)])),
    (.66, curve([(2.10, .570), (1.98, .660), (1.85, .732), (1.6, .800), (1.4, .829), (1.236, .843), (1.02, .862), (.78, .885), (.42, .915), (0, .922), (-.7, .925), (-1.221, .92), (-1.74, .880), (-2.1, .843)])),
    (.80, curve([(2.00, .560), (1.90, .665), (1.78, .758), (1.6, .830), (1.4, .860), (1.236, .869), (1.0, .872), (.7, .878), (.4, .893), (0, .90), (-.4, .905), (-.8, .912), (-1.221, .91), (-1.6, .885), (-2.1, .812)])),
    (.91, curve([(1.90, .545), (1.78, .685), (1.6, .786), (1.4, .832), (1.236, .843), (1.0, .842), (.7, .842), (.2, .848), (-.4, .858), (-.9, .875), (-1.221, .878), (-1.6, .852), (-2.0, .785)])),
    (1, curve([(1.78, .53), (1.66, .640), (1.5, .722), (1.236, .770), (1.0, .768), (.7, .765), (.2, .77), (-.4, .782), (-.9, .805), (-1.221, .81), (-1.6, .785), (-1.95, .72)]))]
OUT = curve([(1.78, .87), (1.6, .915), (1.236, .938), (1.0, .925), (.6, .885), (.1, .878), (-.35, .888), (-.7, .912), (-1.0, .942), (-1.221, .950), (-1.6, .93), (-2.1, .865)])
LOW = curve([(1.90, .15), (1.2, .14), (.8, .135), (-.9, .135), (-1.35, .20), (-2.1, .30)])
DOWN = [0, .16, .38, .60, .82, 1]
def btop(i, j):
    a = A[j]; x = XS[i] - (NOSE(a) * NW[i] if i < 6 else 0) + (TAIL(a) * TW[i - 13] if i >= 13 else 0); z = a * HALF(x)
    ln = curve([(q, f(x)) for q, f in LINES]); return x, ln(a), z
def bskirt(i, j, k):
    x, y, z = btop(i, j); d = DOWN[k]; I, J = len(XS) - 1, len(A) - 1; a = A[j]
    if 0 < i < I or j == J:                                       # sides and corners
        zz = z + (OUT(x) - z) * ([0, .70, 1, 1.02, 1.04, 1.0] if x > 1.7 else [0, .70, 1, .95, .92, .84])[k]; xx = x
        if i == 0: xx += [0, .022, .030, .022, .010, -.01][k]
        if i == I: xx += [0, -.035, -.055, -.040, .01, .08][k]
        return xx, y + (LOW(x) - y) * d, zz
    if i == 0: lo = .15; return x + [0, .022, .030, .018, .002, -.03][k], y + (lo - y) * d, z * (1 + .015 * [0, 1, 1.4, 1.4, 1.2, 1][k])
    lo = .30; return x + [0, -.035, -.055, -.040, .01, .08][k], y + (lo - y) * d, z

# ── cabin: the round 911 roof that runs on down to the tail ──
CX = [.34, .12, -.12, -.42, -.75, -1.08, -1.38, -1.62, -1.82]
CA = [0, .4, .75, 1]
CHALF = curve([(.34, .505), (.12, .545), (-.12, .562), (-.42, .558), (-.75, .53), (-1.08, .485), (-1.38, .44), (-1.62, .41), (-1.82, .39)])
CY = curve([(.34, 1.208), (.12, 1.260), (-.12, 1.281), (-.42, 1.268), (-.75, 1.212), (-1.08, 1.122), (-1.38, 1.020), (-1.62, .945), (-1.82, .898)])
CDROP = curve([(0, 0), (.4, .007), (.75, .026), (1, .058)])
BASEX, BASEZ = curve([(0, .985), (.4, .95), (.75, .83), (1, .66)]), curve([(0, 0), (.4, .33), (.75, .59), (1, .715)])
SIDEB = curve([(.70, .715), (.4, .755), (0, .775), (-.4, .77), (-.8, .73), (-1.2, .66), (-1.6, .58), (-2.1, .52)])
def ctop(i, j): a = CA[j]; x = CX[i] - (.05 * a ** 2 * (1 - i / 3) if i < 3 else 0); return x, CY(x) - CDROP(a) * (1 if i < 6 else .75), a * CHALF(x)
def cskirt(i, j, k):
    x, y, z = ctop(i, j); t = [0, .1, .4, .7, 1][k]; a = CA[j]; I = len(CX) - 1
    if i == 0: bx, bz, by = BASEX(a), BASEZ(a), curve([(0, .868), (.6, .862), (1, .848)])(a)
    elif i == I: bx, bz, by = x - .1, a * .46, .862
    else: bx = x + (.33 * (1 - i / 4) if i < 4 else 0); bz, by = SIDEB(bx), curve([(.70, .850), (.2, .862), (-.4, .872), (-.9, .885), (-1.4, .890), (-2.2, .86)])(bx)
    b = .038 * np.sin(np.pi * t) * (1 if i < 5 else .4); n = np.array([bx - x, bz - z]); n = n / max(np.hypot(*n), 1e-6)
    return x + (bx - x) * t + n[0] * b * .8, y + (by - y) * t + b * .5, z + (bz - z) * t + n[1] * b

# ── outlines: side view (x, y), from above (x, z), from the front or back (z, y); a point given twice is a sharp corner ──
sharp = lambda *p: [q for q in p for _ in (0, 1)]
LC, LN = np.array([1.800, .665, .700]), unit([.62, .62, .30]); LU = unit(np.array([0, 1, 0]) - LN[1] * LN); LV = np.cross(LU, LN); LU, LV = LU - .10 * LV, LV + .10 * LU     # headlight: its middle, the way it faces, up and across
def lamp(P): d = P[:, :3] - LC; u, v = d @ LU, d @ LV; return np.maximum((np.hypot(u / .188, v / .112) - 1) * .112, abs(d @ LN) - .16)
CHIN = smooth_loop(sharp((-.750, .488), (-.56, .474), (-.43, .425), (.43, .425), (.56, .474), (.750, .488), (.740, .452), (.625, .425), (.69, .10), (-.69, .10), (-.625, .425), (-.740, .452)), 3)     # the black lower nose, reaching out into a slit at each end
MOUTH = smooth_loop([(0, .385), (.40, .385), (.520, .372), (.545, .300), (.50, .215), (0, .205), (-.50, .215), (-.545, .300), (-.520, .372), (-.40, .385)], 5)
BONNET = smooth_loop(sharp((2.040, 0), (1.985, .420), (1.80, .490), (1.50, .545)) + [(1.25, .585)] + sharp((.80, .69), (.80, -.1), (2.045, -.1)), 3)
WHITE = smooth_loop(sharp((1.47, .135), (1.44, .480), (1.20, .525), (.70, .640), (.70, .115)), 3)                      # the two white fields on the black bonnet
NOST = smooth_loop(sharp((1.735, .185), (1.665, .425), (1.470, .455), (1.455, .165)), 3)
LOUV = [smooth_loop(sharp((x1, .725), (x1 - .015, 1.0), (x0 - .015, 1.0), (x0, .745)), 3) for x0, x1 in ((1.115, 1.235), (.985, 1.105))]
FLAP = smooth_loop(sharp((1.58, .505), (1.645, .500), (1.715, .215), (1.715, .10), (1.58, .10)), 3)
BLADE = smooth_loop(sharp((.90, .600), (.775, .585), (.800, .10), (.90, .10)), 3)
HEEL = smooth_loop(sharp((-1.56, .645), (-1.665, .625), (-1.715, .42), (-1.70, .10), (-1.56, .10)), 3)
DUCT = smooth_loop([(-.665, .865), (-.725, .892), (-.790, .872), (-.815, .800), (-.800, .715), (-.765, .660), (-.725, .655), (-.700, .715), (-.675, .790)], 4)
DLO = smooth_loop([(.665, .925), (.665, .925), (.50, 1.045), (.33, 1.135), (.10, 1.193), (-.15, 1.211), (-.45, 1.192), (-.74, 1.125), (-.96, 1.035), (-1.07, .972), (-1.00, .945), (-.70, .934), (-.30, .924), (.20, .918)], 5)
RWIN = smooth_loop([(-.70, 0), (-.72, .30), (-.80, .41), (-1.0, .415), (-1.25, .375), (-1.38, .33), (-1.42, .22), (-1.43, 0), (-1.42, -.22), (-1.38, -.33), (-1.25, -.375), (-1.0, -.415), (-.80, -.41), (-.72, -.30)], 4)
TAILL = smooth_loop(sharp((-.79, .752), (0, .772), (.79, .752), (.80, .715), (.40, .672), (-.40, .672), (-.80, .715)), 3)
PLATE = smooth_loop(sharp((-.29, .615), (.29, .615), (.26, .475), (-.26, .475)), 4)
SKIRT = smooth_loop(sharp((-.735, .10), (-.700, .500)) + [(-.660, .590), (-.560, .630)] + sharp((0, .640)) + [(.560, .630), (.660, .590)] + sharp((.700, .500), (.735, .10)), 4)      # black lower bumper between white corners
DOORX, DOORXR = curve([(.15, .56), (.5, .575), (.75, .60), (.95, .63)]), curve([(.20, -.44), (.35, -.50), (.50, -.545), (.65, -.555), (.78, -.53), (.95, -.46)])
LID = lambda P: np.maximum.reduce([abs(P[:, 0] + 1.625) - .185, P[:, 2] - .325, .80 - P[:, 1]])      # grille over the engine
STRIPE = lambda P: P[:, 1] - .328 + .012 * P[:, 0]                 # middle of the door stripe

def bodywork():
    b = shell(*cage(len(XS) - 1, len(A) - 1, 5, btop, bskirt), 2, "paint"); clean = Mesh(b.P, b.N, b.T, b.S, b.U)
    b.cut(lambda P: np.maximum.reduce([sdf(BONNET, P[:, 0], P[:, 2]), -sdf(WHITE, P[:, 0], P[:, 2]), .62 - P[:, 1]]), "carbon", size=.05)
    b.cut(lambda P: np.maximum.reduce([abs(STRIPE(P)) - .043, .6 - P[:, 2], abs(P[:, 0]) - 1.0]), "black", size=.06)      # door stripe
    b.cut(lambda P: np.maximum.reduce([abs(P[:, 1] - .300) - .043, .60 - P[:, 2], 1.5 - P[:, 0]]), "black", size=.05)     # and its start on the nose
    b.cut(lambda P: P[:, 1] - curve([(-2.4, .315), (-2.0, .305), (-1.68, .270), (-.9, .215), (1.0, .200), (1.8, .165), (2.4, .165)])(P[:, 0]), "carbon", size=.06)
    for x, y, R in ((FX, FR, AF), (RX, RR, AR)):                    # wheel arches with a lip turned inwards
        h = b.cut(arch(x, y, R), size=.05); E = b.rim(h); rest = b.T[~h]; have = {(int(t[(i + 1) % 3]), int(t[i])) for t in rest for i in range(3)}; b.drop(h); E = np.array([e for e in E if e in have])
        a, c = b.P[E[:, 0]], b.P[E[:, 1]]; k = len(a); q = np.arange(k); inn = np.array([0, 0, -.04]); b.add(Mesh(np.vstack([a, c, a + inn, c + inn]), None, np.vstack([np.c_[q, q + k, q + 2 * k], np.c_[q + k, q + 3 * k, q + 2 * k]]), "black"))
    h = b.cut(lamp, "lampbox", size=.03); cover = b.take(h); cover.S[:] = "cover"; b.pocket(h, move(-.036, -.030, -.010), "black", "dark")
    h = b.cut(front(CHIN, 1.45), "x", size=.035); b.pocket(h, move(-.026, 0, -.004), "black", "black"); h = b.cut(front(MOUTH, 1.45), "x", size=.035); b.pocket(h, move(-.11, 0, 0), "black", "mesh")
    h = b.cut(above(NOST), "x", size=.03); b.pocket(h, lambda P, N: np.c_[0 * P[:, 0], -.080 * np.clip((1.72 - P[:, 0]) / .22, 0, 1) - .003, 0 * P[:, 0]], "black", "mesh")
    for o in LOUV: h = b.cut(lambda P: np.maximum(above(o, .60)(P), AF + .022 - np.hypot(P[:, 0] - FX, P[:, 1] - FR)), "x", size=.04); x1 = o[:, 0].max(); b.pocket(h, lambda P, N: N * (.004 + .030 * np.clip((x1 - P[:, 0]) / .12, 0, 1))[:, None], "carbon", "carbon")
    for o, d in ((FLAP, .016), (BLADE, .026), (HEEL, .018)): h = b.cut(side(o, 1.4 if o is FLAP else .5 if o is BLADE else -9, 9 if o is not HEEL else -1.4), "x", size=.04); b.pocket(h, move(0, 0, d), "carbon", "carbon")
    h = b.cut(side(DUCT), "x", size=.025); b.pocket(h, move(-.02, 0, -.055), "black", "dark")
    b.cut(back(SKIRT), "black", size=.04); b.cut(lambda P: np.maximum.reduce([abs(P[:, 1] - .430) - .043, .60 - P[:, 2], P[:, 0] + 1.6]), "black", ["paint"], size=.05)      # and the stripe's end on those corners
    h = b.cut(back(TAILL), "x", size=.03); b.pocket(h, move(.020, 0, 0), "black", "black")
    h = b.cut(back(PLATE), "x", size=.035); b.pocket(h, move(.022, 0, 0), "black", "black")
    b.cut(lambda P: LID(P), "black", size=.05); skin = ["paint", "carbon", "black"]                                      # shut lines
    band(b, lambda P: P[:, 0] - DOORX(P[:, 1]), .003, "dark", lambda P: (P[:, 2] > .55) & (P[:, 1] > .20) & (abs(P[:, 0] - .59) < .15), .06, skin)
    band(b, lambda P: P[:, 0] - DOORXR(P[:, 1]), .003, "dark", lambda P: (P[:, 2] > .55) & (P[:, 1] > .20) & (abs(P[:, 0] + .50) < .20), .06, skin)
    band(b, lambda P: P[:, 1] - .725, .009, "dark", lambda P: (P[:, 2] > .6) & (P[:, 0] < -.30) & (P[:, 0] > -.47), .04, skin)                                        # door handle
    band(b, lambda P: P[:, 0] - curve([(0, 2.050), (.35, 2.015), (.55, 1.965), (.70, 1.89), (.95, 1.60)])(P[:, 2]), .003, "dark", lambda P: (P[:, 0] > 1.64) & (P[:, 1] > .52) & (P[:, 2] < .72), .06, ["paint"])
    band(b, lambda P: P[:, 1] - .545 - .25 * (1.75 - P[:, 0]), .003, "dark", lambda P: (P[:, 0] > 1.52) & (P[:, 0] < 1.90) & (P[:, 2] > .74), .06, ["paint"])
    return b.clean(), cover, clean

def canopy():
    c = shell(*cage(len(CX) - 1, 3, 4, ctop, cskirt), 2, "paint"); v = .75; smooth = Mesh(c.P, c.N, c.T, c.S, c.U)
    pillar = curve([(.2, .455), (.45, .560), (.72, .665), (1.1, .80)])
    c.cut(lambda P: np.maximum.reduce([P[:, 2] - CHALF(P[:, 0]) + .075, -.60 - P[:, 0], P[:, 3] - v]), "carbon", size=.05)      # black roof
    c.cut(lambda P: np.maximum.reduce([v - P[:, 3], P[:, 2] - pillar(P[:, 0]), .20 - P[:, 0]]), "glass", size=.05)
    c.cut(lambda P: np.maximum(sdf(DLO, P[:, 0], P[:, 1]), .40 - P[:, 2]), "glass", size=.04)
    band(c, lambda P: sdf(DLO, P[:, 0], P[:, 1]) - .009, .009, "black", lambda P: P[:, 2] > .40, .05)                  # black trim round the side glass
    band(c, lambda P: P[:, 0] + .40 + .25 * (P[:, 1] - 1.0), .010, "black", lambda P: (P[:, 2] > .40) & (P[:, 1] < 1.2), .05, ["glass"])
    c.cut(lambda P: np.maximum(sdf(RWIN, P[:, 0], P[:, 2]), .95 - P[:, 1]), "glass", size=.05); c.cut(LID, "black", size=.05)
    return c.clean(), smooth

# ── parts bolted on ──
def letters(word, size, bold=.0, shear=0.):
    cu = bpy.data.curves.new("t", "FONT"); cu.body = word; cu.size = size; cu.offset = bold; cu.shear = shear; cu.resolution_u = 2; me = bpy.data.objects.new("t", cu).to_mesh(); me.calc_loop_triangles()
    P = np.array([v.co[:2] for v in me.vertices]); return P - (P.max(0) + P.min(0)) / 2, np.array([t.vertices[:] for t in me.loop_triangles])
def extras(clean, roof):
    ray = finder(clean, roof); top = lambda x, z: ray((x, 3, max(z, .002)), (0, -1, 0))[1]; fx = lambda z, y: ray((4, y, max(z, .002)), (-1, 0, 0))[0]; rx = lambda z, y: ray((-4, y, max(z, .002)), (1, 0, 0))[0]; wall = lambda x, y: ray((x, y, 3), (0, 0, -1))[2]; m, fine, one = Mesh(), Mesh(), Mesh()
    # splitter, bars in the intake
    m.add(prism([(2.286 - .84 * float(NOSE(z / .90)), z) for z in np.linspace(0, .84, 13)] + [(1.80, .90), (1.70, .925), (1.70, .70), (1.8, 0)], lambda u, v, w: (u, .110 + w, v), "carbon", .018))
    m.add(tube([(fx(z, .30) - .045, .30, z) for z in (0, .2, .36, .465)], .010, "black", 6)); m.add(prism([(fx(.17, .3) - .10, .205), (fx(.17, .3) - .03, .205), (fx(.17, .3) - .03, .395), (fx(.17, .3) - .10, .395)], lambda u, v, w: (u, v, .165 + w), "black", .010))
    # fins in the bonnet outlets
    for z, k in ((.235, 1), (.315, .8)): m.add(prism([(1.69, top(1.69, z) - .008), (1.69 - .19 * k, top(1.69 - .19 * k, z) + .004), (1.47, top(1.47, z) - .07), (1.60, top(1.60, z) - .055)], lambda u, v, w: (u, v, z + w), "carbon", .010))
    # sills, floor
    o = smooth_loop([(.84, .125, .925), (.5, .115, .915), (0, .115, .915), (-.45, .115, .925), (-.80, .13, .945)], 3, False); m.add(blade(o, o - [0, -.012, .14], .022, "carbon"))
    m.add(prism([(2.06, 0), (2.0, .5), (1.72, .58), (.84, .58), (.82, .78), (-.80, .78), (-.82, .56), (-1.66, .56), (-1.66, 0)], lambda u, v, w: (u, .105 + w, v), "dark", .008))
    # diffuser with fins, twin pipes in the middle
    m.add(grid([[(x, y, z) for z in (0, .4, .70)] for x, y in ((-1.64, .13), (-1.92, .19), (-2.08, .28), (-2.06, .40))], "dark"))
    for z in (.19, .33, .47): m.add(prism([(-1.78, .15), (-2.04, .16), (-2.17, .21), (-2.15, .35), (-1.95, .34)], lambda u, v, w: (u, v, z + w), "carbon", .012))
    m.add(prism([(-1.72, .15), (-2.02, .15), (-2.14, .20), (-2.12, .39), (-1.90, .38)], lambda u, v, w: (u, v, .66 + w), "carbon", .014))
    m.add(tube([(-2.02, .345, .062), (-2.215, .350, .062)], .052, "steel", 14, caps=False)); m.add(outward(tube([(-2.02, .345, .062), (-2.17, .349, .062)], .045, "dark", 12)))
    # wheel wells
    for x, y, R in ((FX, FR, AF + .002), (RX, RR, AR - .004)):
        a = np.linspace(-.15, np.pi + .15, 26); arc = [(x + R * np.cos(t), y + R * np.sin(t)) for t in a]; arc = [(arc[0][0], .10)] + arc + [(arc[-1][0], .10 if x > 0 else .22)]
        m.add(grid([[(u, v, z + .050 * (z > .8 and v < .58)) for u, v in arc] for z in (.850, .56)], "dark")); m.add(grid([[(x, y * .5, .56) for _ in arc], [(u, v, .56) for u, v in arc]], "dark"))
    # mirrors
    y0 = top(.60, .77); m.add(tube(smooth_loop([(.60, y0 - .02, .76), (.585, y0 + .05, .82), (.565, y0 + .085, .88)], 4, False), .015, "mirror", 6, 1.8))
    pod = [[(.56 + sx, y0 + .115 + .064 * q * np.sin(t), .945 + .110 * q * np.cos(t)) for t in np.linspace(0, 2 * np.pi, 14, endpoint=False)] for sx, q in ((.12, .06), (.10, .50), (.05, .84), (0, 1), (-.05, 1), (-.065, .92))]; m.add(outward(grid(pod, "mirror", closed=True, caps=True)))
    # tall wing: main blade and flap, big end plates, two swan necks that reach over its front edge
    foil = [(0, .000), (.02, .016), (.10, .024), (.20, .020), (.34, .008), (.34, .002), (.20, -.012), (.10, -.018), (.02, -.012)]
    wing = lambda x, y, ch, tilt, drop, zs: outward(grid([[(x - .05 * (z / .9) ** 2 * drop - ch * u / .34, y - .045 * drop * (z / .9) ** 2 + ch * v / .34 + tilt * ch * (u / .34) ** 1.5, z) for u, v in foil] for z in zs], "carbon", closed=True, caps=True))
    m.add(wing(-1.760, 1.235, .33, .14, 1, (0, .3, .6, .87))); m.add(wing(-2.080, 1.285, .175, .20, .8, (0, .3, .6, .87)))
    m.add(prism(smooth_loop([(-1.74, 1.15), (-1.755, 1.22), (-1.95, 1.265), (-2.255, 1.318), (-2.286, 1.300), (-2.265, 1.16), (-2.17, 1.100), (-1.90, 1.115)], 3), lambda u, v, w: (u, v, .87 + w + .03 * max(0, 1.2 - v)), "paint", .014))
    neck = smooth_loop([(-1.50, .90), (-1.565, 1.10), (-1.640, 1.235), (-1.720, 1.300), (-1.800, 1.305), (-1.860, 1.270), (-1.850, 1.258), (-1.795, 1.262), (-1.735, 1.245), (-1.690, 1.170), (-1.655, 1.05), (-1.650, .90)], 3); m.add(prism(neck, lambda u, v, w: (u, v, .335 + w), "carbon", .020))
    # small tail spoiler, grille over the engine, two low fins on the roof
    o = [(x, top(min(x + .05, -1.80), z) + .030, z) for x, z in ((-2.150, .002), (-2.145, .25), (-2.110, .50), (-2.045, .68))]; o = np.array(o); m.add(up(grid([o + [.26, -.028, 0], o + [.10, -.008, 0], o, o + [.015, -.030, 0], o + [.03, -.10, 0]], "paint")))
    for x in np.linspace(-1.47, -1.76, 7): m.add(up(grid([[(x + dx, top(x + dx, z) + dy, z) for z in (0, .10, .20, .30)] for dx, dy in ((.022, .003), (-.022, .012))], "black")))
    m.add(prism([(-.20, 0), (-.62, 0), (-.62, .028), (-.50, .030)], lambda u, v, w: (u, top(u, .43) - .004 + v, .43 + w), "carbon", .010))
    # lamps: four bright points round a projector
    at = lambda u, v: ray(LC + LU * u + LV * v + LN, tuple(-LN)) - LN * .026
    c = at(-.005, 0); m.add(tube([c - LN * .02, c + LN * .012], .042, "steel", 14)); m.add(tube([c + LN * .008, c + LN * .016], [.032, .020], "lamp", 12))
    for u in (.080, -.085):
        for v in (.050, -.050): q = at(u, v); m.add(tube([q - LV * .017, q + LV * .017], .013, "lamp", 6)); fine.add(tube([q - LV * .030 - LN * .012, q + LV * .030 - LN * .012], .021, "steel", 8))
    fine.add(tube([at(.170 * np.cos(t), .096 * np.sin(t)) for t in np.linspace(0, 2 * np.pi, 33)], .0045, "steel", 5))      # bright rim
    # light bar right across the tail
    m.add(tube([(rx(z, .741 + .012 * (1 - z / .78)) - .002, .741 + .018 * (1 - z / .78), z) for z in (0, .15, .30, .45, .60, .70, .775)], .012, "tail2", 7))
    q = [(0, .488), (.235, .488), (.235, .592), (0, .592)]; m.add(prism(q, lambda u, v, w: (rx(0, .54) + .018 - w, v, u), "white", .010))
    m.add(tube([(rx(z, .470) - .001, .470, z) for z in (.44, .52, .60)], .014, "tail", 6, .8))      # reflectors
    # wiper
    pts = [ray((3, y, z), (-1, 0, 0)) for y, z in ((.925, .06), (.922, .24), (.930, .42))]; fine.add(tube([p + [.010, .010, 0] for p in pts], .006, "black", 5))
    # lettering: GT3 RS on both doors, Porsche on the tail and the end plates, the toy's number plate
    def put(P, T, slot, place, ax, sg):
        q = Mesh(np.c_[P, 0 * P[:, 0]], None, T, slot); q.refine(lambda P: 0 * P[:, 0], .06, rounds=3); q.P = np.array([place(u, v) for u, v, _ in q.P]); q.N = q.normals(); one.add(q if q.N[:, ax].sum() * sg > 0 else Mesh(q.P, -q.N, q.T[:, ::-1], q.S))
    for d in (1, -1):
        for bold, slot, off in ((.011, "black", .004), (.001, "white", .008)):
            P, T = letters("GT3 RS", .235, bold, .22); P = P * [1.12, .86]; put(P, T, slot, lambda u, v: (lambda x, y: (x, y, d * (wall(x, y) + off)))(.045 + d * u, .328 - .012 * (.045 + d * u) + v), 2, d)
        P, T = letters("PORSCHE", .058, .001); P = P * [1.3, 1]; put(P, T, "black", lambda u, v: (-2.02 + d * u, 1.185 + v, d * (.8865 + .03 * max(0, .015 - v))), 2, d)
    P, T = letters("PORSCHE", .062, .002); P = P * [1.9, 1]; put(P, T, "white", lambda u, v: (rx(abs(u), .700) + .012, .703 + v, u), 0, -1)
    P, T = letters("AW RT D66", .082); put(P * [.92, 1], T, "dark", lambda u, v: (rx(0, .54) + .004, .540 + v, u), 0, -1)
    m.P[:, 2] = np.maximum(m.P[:, 2], 0); return m, fine, one
up = lambda m: m if m.N[:, 1].sum() > 0 else Mesh(m.P, -m.N, m.T[:, ::-1], m.S)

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
    for k in range(7):                                             # seven spokes, each opening into a V on the way out
        a = k * 2 * np.pi / 7 + np.pi / 2
        if hi:
            bar(at(.045, a), at(.118, a), .024, .020, -.050, -.038, .026)
            for s in (1, -1): bar(at(.106, a + s * .05), at(lip - .010, a + s * .185), .0130, .0115, -.040, -.017, .022)
        else: bar(at(.030, a), at(lip - .012, a), .020, .030, -.045, -.018, .016)
    m.add(outward(tube([(0, 0, z - .085), (0, 0, z - .036)], .058, "rim", 14 if hi else 6))); m.add(outward(tube([(0, 0, z - .040), (0, 0, z - .014)], [.036, .030], "nut", 12 if hi else 6)))
    if hi:
        m.add(lathe([(.205, z - .125), (.205, z - .105), (.085, z - .105)], "disc", 30)); a = np.linspace(-.42, .42, 7) + (np.pi if w < .3 else 0)
        m.add(flat(outward(grid([[(r * np.cos(t), r * np.sin(t), q) for r, q in ((.120, z - .155), (.120, z - .082), (.155, z - .072), (.218, z - .082), (.218, z - .155))] for t in a], "caliper", closed=True, caps=True))))
    return m

MATS = {"paint": dict(c="#C9CDCF", r=.24, m=.0, paint=1), "carbon": dict(c="#131417", r=.40, m=.05, carbon=1), "black": dict(c="#0b0c0e", r=.38, m=.05), "dark": dict(c="#050506", r=.9, m=0), "mesh": dict(c="#0c0d0f", r=.6, m=.2),
    "glass": dict(c="#0A1420", r=.07, m=.12), "tyre": dict(c="#17181A", r=.85, m=0), "rim": dict(c="#2b2d32", r=.32, m=.5), "white": dict(c="#eeeeec", r=.5, m=0), "nut": dict(c="#6d7278", r=.35, m=.6), "steel": dict(c="#B9BEC4", r=.24, m=1), "disc": dict(c="#6a6e73", r=.35, m=.85),
    "caliper": dict(c="#F0B800", r=.4, m=.05), "lamp": dict(c="#ffffff", r=.1, m=0), "tail": dict(c="#8e0a10", r=.25, m=.1), "tail2": dict(c="#d4141c", r=.2, m=.1), "mirror": dict(c="#17181b", r=.35, m=.05), "cover": dict(c="#8b959e", r=.05, m=0)}

if __name__ == "__main__":
    glow = [[-2.19, .748, s * z, .15, .08] for z in (.10, .32, .54, .72) for s in (1, -1)]
    build("gt3rs", "Porsche 911 GT3 RS", dict(L=L, W=W, foot=.62, wsX=.985, glow=glow, mats=MATS), bodywork, canopy, extras, wheel,
        front=(FX, FR, .800, .275), rear=(RX, RR, .780, .335), hi=(11000, 1800), lo=(2000, 420, 1200), crease=1.7)
