"""Lamborghini Murcielago LP 670-4 SV for the race: shapes the car from measured curves, bakes its shade and writes js/models/murcielago.js.

    venv/bin/python tools/blender/murcielago.py [--view FILE.json]          (set up as for one1.py)

Sizes are the real ones (4.705 x 2.058 x 1.135 m, wheelbase 2.665 m); the shapes were drawn by eye from photos.
"""
import sys
from pathlib import Path
import bpy                                                        # first: mathutils comes with it
import numpy as np
sys.path.insert(0, str(Path(__file__).parent))
from carkit import *

L, W = 4.705, 2.058
FX, RX, FR, RR = 1.3025, -1.3625, 0.322, 0.340                    # axles and tyre radii
AF, AR = 0.362, 0.384                                             # wheel arch radii

# ── lower body ──
XS = [2.33, 2.20, 2.00, 1.74, 1.50, 1.3025, 1.08, .78, .40, 0, -.40, -.78, -1.10, -1.3625, -1.62, -1.86, -2.08, -2.27]
A = [0, .28, .50, .56, .74, .90, .95, 1]                          # the bonnet's edge is a crease between .50 and .56
NOSE, TAIL = curve([(0, 0), (.28, .035), (.50, .09), (.56, .11), (.74, .205), (.90, .34), (1, .46)]), curve([(0, 0), (.36, .005), (.56, .02), (.78, .06), (.92, .11), (1, .17)])
NW, TW = [1, .85, .6, .32, .12, 0], [0, .1, .3, .65, 1]
HALF = curve([(1.86, .87), (1.6, .93), (1.30, .95), (1.0, .925), (.6, .885), (.2, .87), (-.2, .875), (-.6, .905), (-1.0, .955), (-1.36, .975), (-1.8, .955), (-2.27, .90)])
LINES = [(0, curve([(2.33, .455), (2.15, .52), (1.9, .588), (1.6, .66), (1.3, .72), (1.1, .755), (.6, .78), (0, .79), (-.6, .81), (-1.2, .86), (-1.7, .90), (-2.27, .935)])),
    (.50, curve([(2.24, .455), (2.05, .528), (1.85, .597), (1.6, .668), (1.3, .735), (1.1, .768), (.6, .788), (0, .798), (-.6, .825), (-1.2, .88), (-1.7, .915), (-2.27, .935)])),
    (.56, curve([(2.21, .455), (2.05, .532), (1.85, .606), (1.6, .688), (1.3, .757), (1.1, .782), (.6, .79), (0, .80), (-.6, .83), (-1.2, .885), (-1.7, .92), (-2.27, .935)])),
    (.74, curve([(2.09, .452), (1.95, .53), (1.75, .640), (1.55, .735), (1.30, .797), (1.08, .81), (.7, .815), (.2, .825), (-.2, .84), (-.6, .868), (-1.0, .912), (-1.36, .942), (-1.8, .945), (-2.27, .93)])),
    (.90, curve([(1.97, .448), (1.8, .555), (1.6, .665), (1.45, .725), (1.30, .757), (1.05, .775), (.6, .785), (.1, .80), (-.4, .825), (-.8, .858), (-1.1, .89), (-1.36, .918), (-1.8, .928), (-2.24, .922)])),
    (1, curve([(1.86, .44), (1.7, .53), (1.55, .61), (1.42, .658), (1.30, .68), (1.0, .70), (.5, .715), (0, .735), (-.5, .765), (-.9, .80), (-1.1, .825), (-1.36, .855), (-1.8, .87), (-2.18, .875)]))]
OUT = curve([(1.86, .905), (1.6, .972), (1.30, .995), (1.05, .975), (.7, .945), (.3, .935), (-.2, .945), (-.6, .975), (-1.0, 1.015), (-1.36, 1.029), (-1.8, 1.005), (-2.2, .935)])
LOW = curve([(1.86, .12), (1.3, .13), (.8, .135), (-1.0, .14), (-1.5, .20), (-2.2, .30)])
DOWN, DOWNF = [0, .20, .42, .62, .82, 1], [0, .05, .34, .62, .85, 1]   # the nose folds over in a sharp edge
def btop(i, j):
    a = A[j]; x = XS[i] - (NOSE(a) * NW[i] if i < 5 else 0) + (TAIL(a) * TW[i - 13] if i >= 13 else 0); z = a * HALF(x)
    ln = curve([(q, f(x)) for q, f in LINES]); return x, ln(a), z
def bskirt(i, j, k):
    x, y, z = btop(i, j); I = len(XS) - 1; a = A[j]; J = len(A) - 1; s = max(0, 1 - i / 3); d = DOWNF[k] * s + DOWN[k] * (1 - s)
    if 0 < i < I or j == J:                                       # sides and corners
        zz = z + (OUT(x) - z) * ([0, .74, 1, .97, .90, .82][k] * (1 - s) + [0, .35, .95, .97, .90, .82][k] * s); xx = x
        if i == 0: xx += [0, .012, .02, .01, -.02, -.06][k]
        if i == I: xx += [0, .0, .02, .05, .09, .13][k]
        return xx, y + (LOW(x) - y) * d, zz
    if i == 0: lo = curve([(0, .17), (.5, .16), (.78, .13), (1, .12)])(a); return x + [0, .014, .012, -.012, -.04, -.08][k], y + (lo - y) * d, z * (1 + .015 * [0, 1, 1.4, 1.4, 1.2, 1][k])
    lo = .32; return x + [0, .01, .03, .06, .10, .14][k], y + (lo - y) * d, z

# ── canopy: windscreen, roof and the engine cover behind it ──
CX = [.24, .06, -.18, -.45, -.75, -1.10, -1.45, -1.80, -2.08]
CA = [0, .4, .75, 1]
CHALF = curve([(.24, .455), (.06, .485), (-.18, .50), (-.45, .50), (-.75, .485), (-1.10, .465), (-1.45, .45), (-1.80, .44), (-2.08, .43)])
CY = curve([(.24, 1.098), (.06, 1.122), (-.18, 1.135), (-.45, 1.13), (-.75, 1.105), (-1.10, 1.058), (-1.45, 1.01), (-1.80, .968), (-2.08, .943)])
CDROP = curve([(0, 0), (.4, .005), (.75, .018), (1, .038)])
BASEX, BASEZ = curve([(0, 1.24), (.4, 1.20), (.75, 1.08), (1, .92)]), curve([(0, 0), (.4, .36), (.75, .62), (1, .765)])
SIDEB = curve([(.92, .765), (.6, .80), (.2, .81), (-.2, .81), (-.6, .79), (-1.0, .74), (-1.4, .66), (-1.8, .58), (-2.2, .54)])
def ctop(i, j): a = CA[j]; x = CX[i] - (.05 * a ** 2 * (1 - i / 3) if i < 3 else 0); return x, CY(x) - CDROP(a) * (1 if i < 6 else .6), a * CHALF(x)
def cskirt(i, j, k):
    x, y, z = ctop(i, j); t = [0, .1, .4, .7, 1][k]; a = CA[j]; I = len(CX) - 1
    if i == 0: bx, bz, by = BASEX(a), BASEZ(a), curve([(0, .715), (.6, .73), (1, .775)])(a)
    elif i == I: bx, bz, by = x - .1, a * .5, .88
    else: bx = x + (.40 * (1 - i / 4) if i < 4 else 0); bz, by = SIDEB(bx), curve([(.92, .775), (.4, .80), (-.4, .82), (-1.0, .87), (-2.2, .89)])(bx)
    b = .03 * np.sin(np.pi * t) * (1 if i < 5 else .3); n = np.array([bx - x, bz - z]); n = n / max(np.hypot(*n), 1e-6)
    return x + (bx - x) * t + n[0] * b * .8, y + (by - y) * t + b * .5, z + (bz - z) * t + n[1] * b

# ── outlines: side view (x, y), from above (x, z), from the front or back (z, y); a point given twice is a sharp corner ──
sharp = lambda *p: [q for q in p for _ in (0, 1)]
LAMP = smooth_loop(sharp((2.10, .525), (1.985, .665), (1.585, .872), (1.63, .575)), 6)
MOUTH = smooth_loop(sharp((0, .275), (.17, .285), (.27, .365), (.70, .395), (.80, .33), (.74, .155), (0, .135), (-.74, .155), (-.80, .33), (-.70, .395), (-.27, .365), (-.17, .285)), 4)
SCOOP = smooth_loop(sharp((-.50, .20), (-.72, .475), (-1.02, .575), (-1.02, .20)), 5)
SCOOPI = smooth_loop(sharp((-.63, .265), (-.755, .44), (-1.02, .53), (-1.02, .265)), 5)
GILL = smooth_loop(sharp((-.78, .575), (-.80, .80), (-1.14, .80), (-1.20, .60)), 5)
PANEL = smooth_loop(sharp((0, .915), (.46, .905), (.835, .875), (.885, .80), (.86, .47), (.60, .445), (0, .445), (-.60, .445), (-.86, .47), (-.885, .80), (-.835, .875), (-.46, .905)), 4)
TAILL = smooth_loop(sharp((.43, .70), (.45, .845), (.82, .855), (.865, .79), (.85, .665), (.47, .665)), 4)
DOORX, DOORXR = curve([(.20, .72), (.40, .80), (.60, .885), (.80, .93)]), curve([(.20, -.36), (.45, -.40), (.65, -.455), (.84, -.50)])
SILL = curve([(.95, .235), (.3, .262), (-.3, .30), (-.62, .325)])

def bodywork():
    b = shell(*cage(len(XS) - 1, len(A) - 1, 5, btop, bskirt), 2, "paint"); clean = Mesh(b.P, b.N, b.T, b.S, b.U)
    low = lambda P: (P[:, 2] > .6) & (P[:, 0] < .99) & (P[:, 0] > -1.02)
    b.cut(lambda P: np.where(low(P), P[:, 1] - SILL(P[:, 0]) + .05, 1.), "carbon", size=.06)
    band(b, lambda P: P[:, 1] - SILL(P[:, 0]) + .026, .024, "orange", low, .05)
    for x, y, R in ((FX, FR, AF), (RX, RR, AR)):                    # wheel arches with a lip turned inwards
        h = b.cut(arch(x, y, R), size=.05); E = b.rim(h); rest = b.T[~h]; have = {(int(t[(i + 1) % 3]), int(t[i])) for t in rest for i in range(3)}; b.drop(h); E = np.array([e for e in E if e in have])
        a, c = b.P[E[:, 0]], b.P[E[:, 1]]; k = len(a); q = np.arange(k); inn = np.array([0, 0, -.04]); b.add(Mesh(np.vstack([a, c, a + inn, c + inn]), None, np.vstack([np.c_[q, q + k, q + 2 * k], np.c_[q + k, q + 3 * k, q + 2 * k]]), "black"))
    h = b.cut(above(LAMP), "lampbox", size=.03); cover = b.take(h); cover.S[:] = "cover"; b.pocket(h, move(-.006, -.034, -.006), "black", "black")
    h = b.cut(front(MOUTH, 1.5), "x", size=.035); b.pocket(h, move(-.12, .005, -.01), "black", "mesh")
    b.cut(side(SCOOP), "carbon", size=.035); h = b.cut(side(SCOOPI), "x", size=.035); b.pocket(h, lambda P, N: np.c_[0 * P[:, 0], 0 * P[:, 0], -.15 * np.clip((-.62 - P[:, 0]) / .3, 0, 1)], "black", "dark")
    h = b.cut(above(GILL, .7), "x", size=.035); b.pocket(h, move(0, -.04, 0), "black", "dark")
    b.cut(lambda P: np.maximum(P[:, 0] + 1.86, P[:, 1] - .44 - .05 * np.clip((P[:, 2] - .6) / .3, 0, 1)), "carbon", size=.05)       # black lower corners
    b.cut(lambda P: np.maximum(P[:, 2] - .47, P[:, 0] + 1.7), "carbon", size=.06)                                                 # black deck behind the engine
    h = b.cut(back(PANEL), "x", size=.035); b.pocket(h, move(.035, 0, 0), "black", "mesh")
    skin = ["paint", "carbon", "orange"]                            # shut lines: door, bonnet, bumpers
    band(b, lambda P: P[:, 0] - DOORX(P[:, 1]), .003, "dark", lambda P: (P[:, 2] > .6) & (P[:, 1] > .20) & (abs(P[:, 0] - .85) < .2), .06, skin)
    band(b, lambda P: P[:, 0] - DOORXR(P[:, 1]), .003, "dark", lambda P: (P[:, 2] > .6) & (P[:, 1] > .20) & (abs(P[:, 0] + .43) < .15), .06, skin)
    band(b, lambda P: P[:, 2] - curve([(1.2, .74), (1.6, .60), (2.05, .53), (2.3, .5)])(P[:, 0]), .003, "dark", lambda P: (P[:, 0] > 1.0) & (P[:, 1] > .50), .06, skin)
    band(b, lambda P: P[:, 1] - .50, .003, "dark", lambda P: P[:, 0] > 1.68, .06, skin)
    return b.clean(), cover, clean

def canopy():
    c = shell(*cage(len(CX) - 1, 3, 4, ctop, cskirt), 2, "paint"); v = .75; smooth = Mesh(c.P, c.N, c.T, c.S, c.U)
    pillar = lambda P: P[:, 2] - curve([(.2, .455), (.5, .575), (.92, .715), (1.2, .80)])(P[:, 0])                      # windscreen edge seen from above
    c.cut(lambda P: v - P[:, 3], "glass", size=.05)
    c.cut(lambda P: np.maximum(P[:, 0] + .82 - .95 * (P[:, 1] - .82), v - P[:, 3]), "paint", size=.05)                  # solid behind the side window
    band(c, pillar, .024, "paint", lambda P: (P[:, 3] > v) & (P[:, 0] > .1), .05, deep=True)
    band(c, lambda P: P[:, 3] - v - .06, .05, "black", lambda P: (P[:, 0] > .1) & (P[:, 2] < .42), .05, deep=True)
    band(c, lambda P: P[:, 0] + .40 + .55 * (P[:, 1] - .82), .017, "black", lambda P: (P[:, 3] > v) & (P[:, 2] > .4), .05, deep=True)
    c.cut(lambda P: np.maximum.reduce([P[:, 0] + .62, P[:, 2] - .41, P[:, 3] - v]), "carbon", size=.06)
    h = c.cut(lambda P: np.maximum.reduce([abs(P[:, 0] + 1.33) - .60, P[:, 2] - .335, P[:, 3] - v]), "x", size=.06); c.pocket(h, move(0, -.035, 0), "black", "dark")
    return c.clean(), smooth

# ── parts bolted on ──
S_ = [(.62, 1), (.12, 1), (0, .84), (0, .60), (.12, .47), (.38, .44), (.38, .22), (0, .22), (0, 0), (.50, 0), (.62, .15), (.62, .46), (.50, .60), (.24, .63), (.24, .78), (.62, .78)]
V_ = [(0, 1), (.25, 1), (.38, .36), (.55, 1), (.80, 1), (.50, 0), (.24, 0)]
def extras(clean, roof):
    ray = finder(clean, roof); top = lambda x, z: ray((x, 3, max(z, .002)), (0, -1, 0))[1]; wall = lambda x, y: ray((x, y, 3), (0, 0, -1))[2]; m, fine, one = Mesh(), Mesh(), Mesh()
    # front splitter, dipping forward in the middle, and dark walls behind the openings
    m.add(prism([(2.335 - float(NOSE(z / .93)), z) for z in np.linspace(0, .86, 14)] + [(1.80, .925), (1.68, .94), (1.68, .70), (1.80, 0)], lambda u, v, w: (u, .098 + w + .012 * max(0, v - .75) / .2, v), "carbon", .016))
    z0, z1 = .17, .33; m.add(prism([(z0 - .015, .30), (z0 + .02, .30), (z1 + .02, .125), (z1 - .03, .125)], lambda u, v, w: (2.305 - float(NOSE(u / .95)) + .02 * (.3 - v) / .17 + w, v, u), "carbon", .02))
    # sills, floor
    o = smooth_loop([(.94, .125, .915), (.5, .105, .925), (0, .105, .93), (-.6, .11, .955), (-.94, .135, .985)], 3, False); m.add(blade(o, o - [0, -.012, .12], .018, "carbon"))
    m.add(prism([(1.98, 0), (1.93, .5), (1.70, .62), (.93, .62), (.91, .84), (-.92, .84), (-.94, .58), (-1.80, .58), (-1.80, 0)], lambda u, v, w: (u, .10 + w, v), "dark", .008))
    m.add(grid([[(2.18 - float(NOSE(z / .95)), y, z) for y in (.10, .30)] for z in (0, .25, .5, .7, .86)], "dark"))
    # diffuser with fins, one wide six-sided exhaust
    m.add(grid([[(x, y, z) for z in (0, .4, .72)] for x, y in ((-1.79, .13), (-2.0, .18), (-2.12, .27), (-2.10, .40))], "dark"))
    m.add(prism([(-1.95, 0), (-1.95, .86), (-2.10, .84), (-2.22, .62), (-2.26, .30), (-2.26, 0)], lambda u, v, w: (u, .300 + w, v), "carbon", .020))
    for z in (.14, .56): m.add(prism([(-1.84, .13), (-2.12, .15), (-2.235, .20), (-2.22, .305), (-2.0, .305)], lambda u, v, w: (u, v, z + w), "carbon", .010))
    m.add(prism([(-1.84, .125), (-2.16, .125), (-2.33, .20), (-2.335, .40), (-2.285, .58), (-2.32, .80), (-2.33, .93), (-2.24, .93), (-2.22, .5), (-2.0, .33)], lambda u, v, w: (u, v, .365 + w), "carbon", .022))       # tall fins that run up into the wing's stands
    hexa = lambda x, k: [(x, .455 + k * .075, 0), (x, .455 + k * .075, k * .125), (x, .455, k * .20), (x, .455 - k * .075, k * .125), (x, .455 - k * .075, 0)]
    m.add(flat(grid([hexa(-2.05, 1), hexa(-2.275, 1), hexa(-2.275, .86), hexa(-2.12, .86)], "rim"))); m.add(grid([[(-2.13, .39, 0), (-2.13, .39, .12)], [(-2.13, .52, 0), (-2.13, .52, .12)]], "dark"))
    for z in (.040, .110): fine.add(tube([(-2.12, .455, z), (-2.255, .455, z)], .030, "steel", 10, caps=False)); fine.add(tube([(-2.12, .455, z), (-2.20, .455, z)], .026, "dark", 10))
    # wheel wells
    for x, y, R in ((FX, FR, AF + .012), (RX, RR, AR + .012)):
        a = np.linspace(-.15, np.pi + .15, 26); arc = [(x + R * np.cos(t), y + R * np.sin(t)) for t in a]; arc = [(arc[0][0], .10)] + arc + [(arc[-1][0], .10 if x > 0 else .22)]
        m.add(grid([[(u, v, z) for u, v in arc] for z in (.90, .60)], "dark")); m.add(grid([[(x, y * .5, .60) for _ in arc], [(u, v, .60) for u, v in arc]], "dark"))
    # mirrors on a flat arm
    y0 = top(.74, .80); m.add(blade([(.83, y0 - .005, .78), (.80, y0 + .05, .93), (.78, y0 + .07, 1.0)], [(.70, y0 - .005, .78), (.72, y0 + .05, .93), (.71, y0 + .07, 1.0)], .022, "mirror"))
    pod = [[(.735 + sx, y0 + .088 + .058 * q * np.sin(t), 1.045 + .105 * q * np.cos(t)) for t in np.linspace(0, 2 * np.pi, 14, endpoint=False)] for sx, q in ((.13, .10), (.10, .50), (.05, .82), (0, 1), (-.05, 1), (-.065, .92))]; m.add(outward(grid(pod, "mirror", closed=True, caps=True)))
    # rear wing: one broad blade on two leaning stands, with end plates
    foil = [(0, .000), (.02, .014), (.10, .020), (.20, .017), (.34, .010), (.34, .004), (.20, -.010), (.10, -.014), (.02, -.010)]
    m.add(outward(grid([[(-1.965 - .10 * (z / .93) ** 2 - ch * u / .34, 1.175 - .055 * (z / .93) ** 2.5 + 1.0 * v + .20 * ch * (u / .34) ** 1.6, z) for u, v in foil] for z, ch in ((0, .30), (.3, .30), (.6, .29), (.80, .26), (.90, .21), (.945, .13))], "carbon", closed=True, caps=True)))
    for bar in ([(-2.27, .90), (-2.32, .90), (-2.26, 1.19), (-2.20, 1.19)], [(-2.02, .93), (-1.98, .93), (-2.05, 1.17), (-2.10, 1.17)], [(-2.02, .93), (-2.06, .925), (-2.26, 1.18), (-2.21, 1.18)], [(-1.98, .945), (-2.30, .92), (-2.30, .90), (-1.98, .92)]): m.add(prism(bar, lambda u, v, w: (u, v, .365 + w + .10 * (v - .9)), "carbon", .022))
    # air scoops on the shoulders: a painted lid over a black mouth that looks forward
    st = [(-.86, .075), (-1.02, .072), (-1.22, .055), (-1.44, .022), (-1.60, -.012)]; zz = (.575, .60, .68, .76, .80, .82)     # x, height above the shoulder
    lid = [[(x - .22 * (z - .575), top(x - .22 * (z - .575), z) + (-.012 if k in (0, 5) else h), z) for k, z in enumerate(zz)] for x, h in st]
    m.add(outward_up(flat(grid(lid, "paint"), 60))); f = lid[0]; m.add(grid([[(x + .002, y + .001, z) for x, y, z in f], [(x + .002, y - .010, z) for x, y, z in f]], "black")); m.add(grid([[(x - .03, y, z) for x, y, z in f], [(x - .03, top(x, z) - .05, z) for x, y, z in f]], "dark"))
    # engine cover: three six-sided panes stepping down
    for i in range(3):
        c = -.93 - i * .385; ring = lambda k, dy: [(c + dx * k, top(c + dx * k * .5, .02) - .004 + dy, z * k) for dx, z in ((.165, 0), (.165, .20), (0, .315), (-.165, .20), (-.165, 0))]
        m.add(flat(grid([ring(1, -.03), ring(1, .012), ring(.84, .010), ring(.84, -.02)], "black"))); q = ring(.825, -.004); m.add(outward_up(Mesh(q, None, [[0, 1, 2], [0, 2, 3], [0, 3, 4]], "glass")))
    # lamps: two projectors and a bright edge
    for x, z in ((1.80, .665), (1.735, .765)): c = np.array([x, top(x, z) - .030, z]); m.add(tube([c + [-.01, 0, 0], c + [.03, .008, 0]], .038, "steel", 12)); m.add(tube([c + [.026, .008, 0], c + [.036, .010, 0]], [.030, .020], "lamp", 10))
    lp = np.array(LAMP); mid = lp.mean(0); row = [mid + (p - mid) * .90 for p in lp[6:12]]; m.add(tube([(p[0], top(*p) - .026, p[1]) for p in row], .006, "lamp", 5))
    # tail lights: a dark arrow with a bright Y; slats across the panel between them
    rear = lambda y, z: ray((-4, y, max(z, .002)), (1, 0, 0))[0]
    def plate(poly, dx, slot): p = np.array(poly); from mathutils.geometry import tessellate_polygon; t = np.array(tessellate_polygon([[(a, b, 0) for a, b in p]])); q = Mesh([(rear(b, a) + dx, b, a) for a, b in p], None, t, slot); return q if q.N[:, 0].sum() < 0 else Mesh(q.P, -q.N, q.T[:, ::-1], slot)
    m.add(plate(TAILL[::4], .002, "tail"))
    for p in [((z + a * .115, .757 + b * .055), (z + c * .115, .757 + d * .055)) for z in (.475, .60, .725) for a, b, c, d in ((0, 0, .45, 0), (.45, 0, .95, 1), (.45, 0, .95, -1))]: a, b = map(np.array, p); n = np.array([-(b - a)[1], (b - a)[0]]); n = n / np.hypot(*n) * .008; m.add(plate([a - n, b - n, b + n, a + n], -.003, "tail2"))
    m.add(plate([(0, .86), (.33, .855), (.36, .60), (.30, .565), (0, .565)], -.012, "carbon"))
    for y in np.linspace(.48, .645, 6): fine.add(grid([[(rear(y, z) + dx, y + dy, z) for z in (.40, .6, .84)] for dx, dy in ((.012, .007), (.004, .007), (.004, -.007), (.012, -.007))], "black"))
    # wiper, badge
    pts = [ray((x + 1.5, y, .002), (-1, 0, 0)) for x, y in ((0, .77), (0, .83), (0, .90))]; fine.add(tube([np.array([p[0] + .012, p[1] + .012, z]) for p, z in zip(pts, (0, .0, .0))], .006, "black", 5))
    # orange SV on both doors
    from mathutils.geometry import tessellate_polygon
    for d in (1, -1):
        at = 0
        for G, wide in ((S_, .74), (V_, .8)):
            p = np.array(G); t = np.array(tessellate_polygon([[(a, b, 0) for a, b in p]])); q = Mesh([(d * ((at + a + .22 * b) * .19 - .13) - .02, .40 + b * .19, d) for a, b in p], None, t, "orange"); at += wide
            q.refine(lambda P: 0 * P[:, 0], .035, rounds=5); q.P[:, 2] = [d * (wall(x, y) + .003) for x, y, _ in q.P]; q.N = q.normals(); one.add(q if q.N[:, 2].sum() * d > 0 else Mesh(q.P, -q.N, q.T[:, ::-1], q.S))
    m.P[:, 2] = np.maximum(m.P[:, 2], 0); return m, fine, one
outward_up = lambda m: m if m.N[:, 1].sum() > 0 else Mesh(m.P, -m.N, m.T[:, ::-1], m.S)

def wheel(R, w, hi):                                               # about the hub, outer face towards +z
    n, lip, z = (44, R - .083, w / 2) if hi else (18, R - .083, w / 2); m = Mesh()
    m.add(lathe([(lip - .004, z - .014), (lip + .012, z - .004), (R - .045, z), (R - .016, z - .008), (R - .003, z - .028), (R, z - .06), (R, -z + .05), (R - .01, -z + .012), (lip, -z)] if hi else [(lip, z - .008), (R - .03, z), (R, z - .03), (R, -z + .02), (lip, -z)], "tyre", n))
    m.add(lathe([(lip + .002, z - .012), (lip - .010, z - .008), (lip - .018, z - .022), (lip - .024, z - .07), (lip - .034, -z + .03)] if hi else [(lip + .002, z - .010), (lip - .016, z - .012), (lip - .03, z - .08)], "rim", n))
    m.add(lathe([(lip - .02, -z + .05), (.02, -z + .05)] if hi else [(lip - .01, z - .085), (.02, z - .085)], "dark", n // 2))
    for k in range(5):                                             # five pairs of slim spokes
        for sg in (1, -1):
            rows = []; st = ((.035, .016, .026, -.050, .30), (.10, .013, .022, -.040, .17), (.17, .012, .019, -.028, .135), (lip - .030, .013, .016, -.020, .135), (lip - .008, .018, .014, -.017, .14)) if hi else ((.035, .018, .022, -.045, .3), (lip - .012, .018, .012, -.018, .14))
            for r, half, th, dz, ang in st:
                t = k * 2 * np.pi / 5 + np.pi / 2 + sg * ang; c, s = np.cos(t), np.sin(t); sec = [(-1, -1), (-.8, .75), (.8, .75), (1, -1)]
                rows.append([(r * c - a * half * s, r * s + a * half * c, z + dz + b * th * .5) for a, b in sec])
            g = grid(rows, "rim", closed=True); g = g if (g.N[:, 2] * (g.P[:, 2] - z + .05)).sum() > 0 else Mesh(g.P, -g.N, g.T[:, ::-1], g.S); m.add(flat(g, 50))
    m.add(outward(tube([(0, 0, z - .085), (0, 0, z - .030)], .046, "rim", 10 if hi else 6))); m.add(outward(tube([(0, 0, z - .035), (0, 0, z - .018)], [.028, .025], "black", 8)))
    if hi:
        m.add(lathe([(.190, z - .125), (.190, z - .105), (.085, z - .105)], "disc", 30)); a = np.linspace(-.42, .42, 7) + (np.pi if w < .3 else 0)
        m.add(flat(outward(grid([[(r * np.cos(t), r * np.sin(t), q) for r, q in ((.112, z - .155), (.112, z - .082), (.146, z - .072), (.203, z - .082), (.203, z - .155))] for t in a], "caliper", closed=True, caps=True))))
    return m

MATS = {"paint": dict(c="#4B5158", r=.32, m=.62, paint=1, flake=1), "carbon": dict(c="#131417", r=.40, m=.05, carbon=1), "black": dict(c="#0b0c0e", r=.38, m=.05), "dark": dict(c="#050506", r=.9, m=0), "mesh": dict(c="#0c0d0f", r=.6, m=.2),
    "glass": dict(c="#0A1420", r=.07, m=.12), "orange": dict(c="#F2690D", r=.4, m=0, paint=1), "tyre": dict(c="#17181A", r=.85, m=0), "rim": dict(c="#565b62", r=.30, m=.6), "steel": dict(c="#B9BEC4", r=.24, m=1), "disc": dict(c="#6a6e73", r=.35, m=.85),
    "caliper": dict(c="#F2690D", r=.35, m=.1), "lamp": dict(c="#ffffff", r=.1, m=0), "tail": dict(c="#8e0a10", r=.25, m=.1), "tail2": dict(c="#d4141c", r=.2, m=.1), "mirror": dict(c="#17181b", r=.35, m=.05), "cover": dict(c="#dce8f0", r=.05, m=0)}

if __name__ == "__main__":
    build("murcielago", "Lamborghini Murcielago LP 670-4 SV", dict(L=L, W=W, foot=.74, wsX=1.24, glow=[[-2.30, .757, z, .30, .16] for z in (.66, -.66)], mats=MATS), bodywork, canopy, extras, wheel,
        front=(FX, FR, .865, .245), rear=(RX, RR, .845, .335), hi=(11000, 1800), lo=(2000, 420, 1100))
