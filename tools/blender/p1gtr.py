"""McLaren P1 GTR for the race: shapes the car from measured curves, bakes its shade and writes js/models/p1gtr.js.

    venv/bin/python tools/blender/p1gtr.py [--view FILE.json]          (set up as for one1.py)

Sizes are close to the real ones (4.64 x 2.00 x 1.14 m, wheelbase 2.67 m); the shapes were drawn by eye from photos.
"""
import sys
from pathlib import Path
import bpy                                                        # first: mathutils comes with it
import numpy as np
sys.path.insert(0, str(Path(__file__).parent))
from carkit import *

L, W = 4.64, 2.0
FX, RX, FR, RR = 1.36, -1.31, 0.332, 0.350                        # axles and tyre radii
AF, AR = 0.372, 0.390                                             # wheel arch radii

# ── lower body: low bonnet between tall wings ──
XS = [2.27, 2.12, 1.92, 1.68, 1.50, 1.36, 1.18, .92, .55, .15, -.25, -.62, -.95, -1.31, -1.60, -1.84, -2.04, -2.20]
A = [0, .24, .44, .62, .78, .90, 1]
NOSE, TAIL = curve([(0, 0), (.24, .02), (.44, .065), (.62, .14), (.78, .25), (.90, .365), (1, .49)]), curve([(0, 0), (.44, .01), (.62, .03), (.78, .07), (.90, .12), (1, .19)])
NW, TW = [1, .85, .6, .32, .12, 0], [0, .1, .3, .65, 1]
HALF = curve([(1.78, .86), (1.6, .905), (1.36, .925), (1.1, .895), (.7, .835), (.3, .81), (-.1, .815), (-.5, .85), (-.95, .92), (-1.31, .95), (-1.7, .935), (-2.2, .87)])
LINES = [(0, curve([(2.27, .395), (2.1, .455), (1.9, .515), (1.6, .59), (1.3, .65), (1.0, .70), (.6, .73), (0, .75), (-.6, .79), (-1.2, .84), (-1.7, .865), (-2.2, .875)])),
    (.44, curve([(2.20, .395), (2.05, .455), (1.85, .525), (1.6, .60), (1.3, .665), (1.0, .71), (.6, .735), (0, .75), (-.6, .80), (-1.2, .865), (-1.7, .88), (-2.2, .875)])),
    (.62, curve([(2.13, .395), (2.0, .47), (1.8, .59), (1.6, .685), (1.36, .745), (1.1, .755), (.8, .748), (.4, .752), (-.1, .77), (-.6, .815), (-1.0, .860), (-1.31, .885), (-1.7, .888), (-2.2, .872)])),
    (.78, curve([(2.02, .40), (1.9, .50), (1.75, .625), (1.55, .755), (1.36, .815), (1.15, .82), (.85, .785), (.5, .765), (.1, .77), (-.3, .795), (-.7, .840), (-1.05, .888), (-1.31, .908), (-1.7, .902), (-2.2, .862)])),
    (.90, curve([(1.90, .405), (1.75, .54), (1.6, .665), (1.45, .745), (1.30, .783), (1.1, .785), (.8, .752), (.4, .738), (0, .75), (-.4, .78), (-.8, .83), (-1.1, .868), (-1.31, .882), (-1.7, .872), (-2.18, .83)])),
    (1, curve([(1.78, .41), (1.65, .51), (1.5, .62), (1.36, .685), (1.15, .70), (.8, .685), (.4, .675), (0, .685), (-.4, .72), (-.8, .765), (-1.1, .80), (-1.31, .815), (-1.7, .80), (-2.1, .765)]))]
OUT = curve([(1.78, .90), (1.6, .955), (1.36, .98), (1.1, .955), (.7, .895), (.3, .87), (-.1, .875), (-.5, .91), (-.95, .975), (-1.31, 1.0), (-1.7, .98), (-2.15, .90)])
LOW = curve([(1.78, .12), (1.3, .13), (.8, .13), (-.95, .135), (-1.4, .20), (-2.2, .36)])
DOWN = [0, .20, .42, .62, .82, 1]
def btop(i, j):
    a = A[j]; x = XS[i] - (NOSE(a) * NW[i] if i < 5 else 0) + (TAIL(a) * TW[i - 13] if i >= 13 else 0); z = a * HALF(x)
    ln = curve([(q, f(x)) for q, f in LINES]); return x, ln(a), z
def bskirt(i, j, k):
    x, y, z = btop(i, j); d = DOWN[k]; I, J = len(XS) - 1, len(A) - 1; a = A[j]
    if 0 < i < I or j == J:                                       # sides and corners
        zz = z + (OUT(x) - z) * [0, .74, 1, .98, .94, .88][k]; xx = x
        if i == 0: xx += [0, .022, .018, .0, -.02, -.05][k]
        if i == I: xx += [0, .0, .01, .03, .07, .11][k]
        return xx, y + (LOW(x) - y) * d, zz
    if i == 0: lo = curve([(0, .15), (.5, .14), (1, .12)])(a); return x + [0, .014, -.004, -.035, -.065, -.09][k], y + (lo - y) * d, z * (1 + .015 * [0, 1, 1.4, 1.4, 1.2, 1][k])
    lo = .40; return x + [0, -.01, .0, .02, .05, .09][k], y + (lo - y) * d, z

# ── canopy: a glass drop that narrows into a spine between the rear wings ──
CX = [.34, .14, -.10, -.38, -.70, -1.05, -1.40, -1.72, -1.98]
CA = [0, .4, .75, 1]
CHALF = curve([(.34, .37), (.14, .41), (-.10, .43), (-.38, .43), (-.70, .415), (-1.05, .39), (-1.40, .36), (-1.72, .33), (-1.98, .31)])
CY = curve([(.34, 1.085), (.14, 1.122), (-.10, 1.138), (-.38, 1.128), (-.70, 1.095), (-1.05, 1.045), (-1.40, .985), (-1.72, .93), (-1.98, .90)])
CDROP = curve([(0, 0), (.4, .008), (.75, .032), (1, .066)])
BASEX, BASEZ = curve([(0, 1.30), (.4, 1.23), (.75, 1.04), (1, .82)]), curve([(0, 0), (.4, .33), (.75, .57), (1, .665)])
SIDEB = curve([(.82, .665), (.5, .69), (.1, .69), (-.3, .68), (-.7, .635), (-1.1, .56), (-1.5, .49), (-1.9, .44), (-2.2, .42)])
def ctop(i, j): a = CA[j]; x = CX[i] - (.06 * a ** 2 * (1 - i / 3) if i < 3 else 0); return x, CY(x) - CDROP(a) * (1 if i < 6 else .7), a * CHALF(x)
def cskirt(i, j, k):
    x, y, z = ctop(i, j); t = [0, .1, .4, .7, 1][k]; a = CA[j]; I = len(CX) - 1
    if i == 0: bx, bz, by = BASEX(a), BASEZ(a), curve([(0, .625), (.6, .65), (1, .72)])(a)
    elif i == I: bx, bz, by = x - .1, a * .38, .84
    else: bx = x + (.34 * (1 - i / 4) if i < 4 else 0); bz, by = SIDEB(bx), curve([(.82, .72), (.4, .73), (-.2, .75), (-.8, .80), (-2.2, .84)])(bx)
    b = .05 * np.sin(np.pi * t) * (1 if i < 5 else .3); n = np.array([bx - x, bz - z]); n = n / max(np.hypot(*n), 1e-6)
    return x + (bx - x) * t + n[0] * b * .8, y + (by - y) * t + b * .5, z + (bz - z) * t + n[1] * b

# ── outlines: side view (x, y), from above (x, z), from the front or back (z, y); a point given twice is a sharp corner ──
sharp = lambda *p: [q for q in p for _ in (0, 1)]
LAMP = smooth_loop([(1.955, .43), (1.955, .43), (1.83, .575), (1.70, .71), (1.62, .775), (1.60, .815), (1.64, .842), (1.73, .845), (1.785, .828), (1.812, .77), (1.832, .68), (1.90, .56)], 5)
HOOK = smooth_loop([(.835, .56), (.795, .50), (.745, .43), (.695, .345), (.64, .265), (.59, .20), (.59, .14), (.76, .14), (.755, .22), (.78, .32), (.815, .42), (.845, .50)], 5)      # black channel from the lamp down to the splitter
MOUTH = smooth_loop([(0, .325), (.28, .328), (.45, .345), (.545, .335), (.565, .27), (.53, .14), (0, .125), (-.53, .14), (-.565, .27), (-.545, .335), (-.45, .345), (-.28, .328)], 5)
VENT = smooth_loop([(1.83, .19), (1.79, .30), (1.64, .365), (1.45, .42), (1.27, .49), (1.27, .49), (1.40, .31), (1.47, .16), (1.53, .075), (1.68, .065), (1.80, .10)], 5)
DEEP = curve([(-.65, .175), (-.35, .155), (0, .115), (.5, .055), (.8, .025), (1.1, .008)])
SCOOP = smooth_loop([(1.10, .595), (.80, .612), (.35, .655), (-.10, .700), (-.45, .732), (-.63, .745), (-.63, .745), (-.50, .625), (-.34, .505), (-.15, .400), (.08, .322), (.40, .275), (.80, .270), (1.10, .30)], 5)
SKIRT = curve([(1.1, .165), (.5, .155), (0, .16), (-.22, .18), (-.42, .25), (-.62, .39), (-.80, .53), (-.98, .60), (-1.2, .66)])
CORNER = smooth_loop([(-1.62, .655), (-1.74, .755), (-1.95, .815), (-2.40, .835), (-2.40, .50), (-2.10, .545), (-1.90, .60)], 5)
HOLE = smooth_loop([(0, .835), (.40, .84), (.66, .82), (.80, .765), (.845, .68), (.81, .58), (.72, .50), (0, .47), (-.72, .50), (-.81, .58), (-.845, .68), (-.80, .765), (-.66, .82), (-.40, .84)], 5)
DOORX, DOORXR = curve([(.20, .80), (.40, .86), (.60, .90), (.80, .86)]), curve([(.20, -.40), (.45, -.45), (.65, -.50), (.84, -.52)])

def bodywork():
    b = shell(*cage(len(XS) - 1, len(A) - 1, 5, btop, bskirt), 2, "paint"); clean = Mesh(b.P, b.N, b.T, b.S, b.U)
    low = lambda P: (P[:, 2] > .6) & (P[:, 0] < 1.02) & (P[:, 0] > -1.15)
    mid = lambda P: (P[:, 0] < 1.02) & (P[:, 0] > -1.15)
    b.cut(lambda P: P[:, 1] - np.where(mid(P), SKIRT(P[:, 0]), curve([(-2.3, .47), (-1.7, .42), (-.97, .40), (1.0, .27), (1.7, .235), (2.4, .20)])(P[:, 0])), "carbon", size=.05)      # black lower body
    for x, y, R in ((FX, FR, AF), (RX, RR, AR)):                    # wheel arches with a lip turned inwards
        h = b.cut(arch(x, y, R), size=.05); E = b.rim(h); rest = b.T[~h]; have = {(int(t[(i + 1) % 3]), int(t[i])) for t in rest for i in range(3)}; b.drop(h); E = np.array([e for e in E if e in have])
        a, c = b.P[E[:, 0]], b.P[E[:, 1]]; k = len(a); q = np.arange(k); inn = np.array([0, 0, -.04]); b.add(Mesh(np.vstack([a, c, a + inn, c + inn]), None, np.vstack([np.c_[q, q + k, q + 2 * k], np.c_[q + k, q + 3 * k, q + 2 * k]]), "black"))
    b.cut(front(HOOK, 1.5), "hook", ["paint", "carbon"], size=.035)       # sunk at the end, so that the cuts in between stay clean
    h = b.cut(above(LAMP), "lampbox", size=.03); cover = b.take(h); cover.S[:] = "cover"; b.pocket(h, move(-.012, -.034, -.006), "black", "dark")
    h = b.cut(front(MOUTH, 1.55), "x", size=.035); b.pocket(h, move(-.12, .005, 0), "black", "mesh")
    h = b.cut(above(VENT, .4), "x", size=.035); b.pocket(h, lambda P, N: np.c_[0 * P[:, 0], -.085 * np.clip((P[:, 0] - 1.27) / .45, 0, 1) ** .8 - .002, 0 * P[:, 0]], "black", "black")
    h = b.cut(side(SCOOP), "x", size=.035); b.pocket(h, lambda P, N: np.c_[0 * P[:, 0], 0 * P[:, 0], -DEEP(P[:, 0])], "inner", "carbon", soft=True); b.S[(b.S == "inner") & (b.mid()[:, 0] > .94)] = "black"
    h = b.cut(side(CORNER), "x", size=.035); b.pocket(h, lambda P, N: -.022 * N, "black", "black")
    h = b.cut(back(HOLE), "x", size=.035); b.pocket(h, move(.10, 0, 0), "black", "mesh")
    skin = ["paint", "carbon"]                               # shut lines
    band(b, lambda P: P[:, 0] - DOORX(P[:, 1]), .003, "dark", lambda P: (P[:, 2] > .6) & (P[:, 1] > .20) & (abs(P[:, 0] - .85) < .15), .06, skin)
    band(b, lambda P: P[:, 0] - DOORXR(P[:, 1]), .003, "dark", lambda P: (P[:, 2] > .5) & (P[:, 1] > .74) & (abs(P[:, 0] + .48) < .15), .06, skin)
    band(b, lambda P: P[:, 0] - curve([(0, 2.03), (.4, 1.97), (.62, 1.80), (.95, 1.55)])(P[:, 2]), .003, "dark", lambda P: (P[:, 0] > 1.5) & (P[:, 1] > .42), .06, skin)
    b.pocket(b.S == "hook", lambda P, N: np.array([-.05, 0, -.012]) * np.clip((.60 - P[:, 1]) / .12, .05, 1)[:, None], "black", "black")
    return b.clean(), cover, clean

def canopy():
    c = shell(*cage(len(CX) - 1, 3, 4, ctop, cskirt), 2, "paint"); v = .75; smooth = Mesh(c.P, c.N, c.T, c.S, c.U)
    pillar = lambda P: P[:, 2] - curve([(.2, .385), (.5, .50), (.82, .635), (1.3, .80)])(P[:, 0])
    c.cut(lambda P: np.maximum(P[:, 2] - curve([(.4, .345), (0, .385), (-.4, .39), (-.8, .365), (-1.4, .315), (-2.1, .27)])(P[:, 0]), P[:, 3] - v), "carbon", size=.06)      # black down the middle of the roof
    c.cut(lambda P: v - P[:, 3], "glass", size=.05)
    c.cut(lambda P: np.maximum(P[:, 0] + .64 - .9 * (P[:, 1] - .80), v - P[:, 3]), "paint", size=.05)                   # white behind the quarter window
    band(c, lambda P: P[:, 0] + .26 + .35 * (P[:, 1] - .80), .022, "paint", lambda P: (P[:, 3] > v) & (P[:, 2] > .4), .05, deep=True)
    band(c, pillar, .022, "paint", lambda P: (P[:, 3] > v) & (P[:, 0] > .1), .05, deep=True)
    return c.clean(), smooth

# ── parts bolted on ──
def extras(clean, roof):
    ray = finder(clean, roof); top = lambda x, z: ray((x, 3, max(z, .002)), (0, -1, 0))[1]; m, fine, one = Mesh(), Mesh(), Mesh()
    # deep splitter with fences, canards
    m.add(prism([(2.33 - .75 * float(NOSE(z / .95)), z) for z in np.linspace(0, .84, 13)] + [(1.95, .95), (1.75, .985), (1.70, .985), (1.70, .72), (1.82, 0)], lambda u, v, w: (u, .075 + w, v), "carbon", .016))
    m.add(prism([(2.0, .09), (1.72, .09), (1.72, .20), (1.80, .21)], lambda u, v, w: (u, v, .965 + w - .35 * max(0, u - 1.8)), "carbon", .010))
    for x0, y0, k in ((2.06, .235, 1), (1.97, .345, .8)):
        o = smooth_loop([(x0, y0, .70), (x0 - .12, y0 + .005, .83), (x0 - .21, y0 + .04 * k, .925), (x0 - .27, y0 + .08 * k, .955)], 4, False); m.add(blade(o, o - [.07, -.004, .09], .012, "carbon"))
    # sills, floor, dark walls behind the openings
    o = smooth_loop([(.97, .115, .945), (.5, .09, .955), (0, .088, .96), (-.55, .092, .97), (-.90, .13, .985)], 3, False); m.add(blade(o, o - [0, -.012, .16], .018, "carbon"))
    m.add(prism([(1.98, 0), (1.93, .5), (1.76, .60), (.98, .60), (.96, .80), (-.90, .80), (-.92, .58), (-1.72, .58), (-1.72, 0)], lambda u, v, w: (u, .085 + w, v), "dark", .008))
    m.add(grid([[(2.12 - float(NOSE(z / .95)), y, z) for y in (.09, .30)] for z in (0, .25, .5, .7, .84)], "dark"))
    # tall diffuser with fins
    m.add(grid([[(x, y, z) for z in (0, .4, .74)] for x, y in ((-1.70, .11), (-1.95, .19), (-2.12, .33), (-2.10, .46))], "dark"))
    for z in (.10, .27, .44, .61): m.add(prism([(-1.78, .115), (-2.10, .13), (-2.24, .20), (-2.22, .42), (-2.0, .40)], lambda u, v, w: (u, v, z + w), "carbon", .010))
    m.add(prism([(-1.72, .10), (-2.12, .10), (-2.27, .16), (-2.25, .47), (-1.95, .44)], lambda u, v, w: (u, v, .755 + w), "carbon", .014))
    # wheel wells
    for x, y, R in ((FX, FR, AF - .006), (RX, RR, AR + .012)):
        a = np.linspace(-.15, np.pi + .15, 26); arc = [(x + R * np.cos(t), y + R * np.sin(t)) for t in a]; arc = [(arc[0][0], .09)] + arc + [(arc[-1][0], .09 if x > 0 else .24)]
        m.add(grid([[(u, v, z + (.045 if x > 0 else .07) * (z > .8 and (u < x) == (x > 0) and v < .60)) for u, v in arc] for z in (.885, .58)], "dark")); m.add(grid([[(x, y * .5, .58) for _ in arc], [(u, v, .58) for u, v in arc]], "dark"))
    # mirrors on thin arms
    y0 = top(.86, .74); m.add(tube(smooth_loop([(.86, y0 - .02, .74), (.84, y0 + .06, .83), (.83, y0 + .085, .92)], 4, False), .012, "mirror", 6, 1.8))
    pod = [[(.82 + sx, y0 + .105 + .050 * q * np.sin(t), .985 + .095 * q * np.cos(t)) for t in np.linspace(0, 2 * np.pi, 14, endpoint=False)] for sx, q in ((.12, .06), (.10, .45), (.05, .80), (0, 1), (-.05, 1), (-.065, .92))]; m.add(outward(grid(pod, "mirror", closed=True, caps=True)))
    # fixed wing: two blades, end plates, two swept stands
    foil = [(0, .000), (.02, .014), (.10, .020), (.20, .017), (.34, .010), (.34, .004), (.20, -.012), (.10, -.016), (.02, -.010)]
    wing = lambda x, y, ch, tilt, zs: outward(grid([[(x - .03 * (z / .9) ** 2 - ch * u / .34, y - .025 * (z / .9) ** 2 + ch * v / .34 + tilt * ch * (u / .34) ** 1.5, z) for u, v in foil] for z in zs], "carbon", closed=True, caps=True))
    m.add(wing(-1.915, 1.170, .31, .18, (0, .3, .6, .88))); m.add(wing(-2.205, 1.245, .10, .42, (0, .3, .6, .88)))
    m.add(prism(smooth_loop([(-1.87, 1.10), (-1.89, 1.20), (-2.09, 1.245), (-2.295, 1.285), (-2.31, 1.20), (-2.26, 1.09), (-2.10, 1.05)], 3), lambda u, v, w: (u, v - .02, .88 + w), "carbon", .013))
    m.add(prism(smooth_loop([(-1.62, .86), (-1.86, 1.05), (-2.02, 1.20), (-2.20, 1.235), (-2.12, 1.05), (-1.95, .86)], 3), lambda u, v, w: (u, v, .31 + w), "carbon", .022))
    # roof intake that runs back into a fin
    st = [(.16, .115, .100), (.04, .125, .105), (-.18, .120, .095), (-.45, .095, .070), (-.80, .055, .045), (-1.15, .025, .022), (-1.45, .012, -.004)]
    rows = [[(x, top(x, w * np.sin(t)) - .008 + h * max(0, np.cos(t)) ** .6, w * np.sin(t)) for t in np.linspace(0, np.pi / 2, 7)] for x, w, h in st]; m.add(up(grid(rows, "carbon")))
    m.add(grid([[(.15, p[1] - .010, p[2] * .86) for p in rows[0]], [(.15, 1.09, p[2] * .86) for p in rows[0]]], "dark"))
    # engine cover slots
    for x in np.linspace(-1.02, -1.72, 7): m.add(up(grid([[(x + dx, top(x + dx, z) + dy, z) for z in (.075, .15, .22)] for dx, dy in ((.026, .002), (-.026, .010))], "dark")))
    # fasteners on the nose
    for x, z in ((2.02, .36), (1.90, .56)): p = np.array([x, top(x, z), z]); fine.add(tube([p - [0, .004, 0], p + [0, .003, 0]], .011, "dark", 8))
    # lamps: a bright curved line with a projector in its middle
    lp = np.array(LAMP); mid = lp.mean(0); row = [mid + (p - mid) * .86 for p in lp[26:48]]; m.add(tube([(p[0], top(*p) - .012, p[1]) for p in row], .010, "lamp", 6))
    c = np.array([1.71, top(1.71, .785) - .032, .785]); m.add(tube([c + [-.01, 0, 0], c + [.035, .012, .006]], .034, "steel", 12)); m.add(tube([c + [.030, .010, .005], c + [.041, .014, .007]], [.026, .016], "lamp", 10))
    for x, z, r in ((1.768, .700, .020),): c = np.array([x, top(x, z) - .036, z]); m.add(tube([c + [-.01, 0, 0], c + [.028, .010, .004]], r, "steel", 10)); fine.add(tube([c + [.024, .009, .004], c + [.032, .012, .005]], [r * .74, r * .5], "lamp", 8))      # a smaller one beside it
    # tail: thin red line round the opening, twin pipes, rain light
    h = np.array(HOLE); arcp = [p for p in h[5:29]]; rx = lambda y, z: ray((-4, y, max(z, .002)), (1, 0, 0))[0]
    m.add(tube([(rx(p[1] - .012 * np.sign(p[1] - .66), p[0] * .985) + .006, .655 + (p[1] - .655) * .95, p[0] * .972) for p in arcp], .013, "tail2", 6))
    m.add(prism(smooth_loop([(0, .79), (.15, .79), (.185, .72), (.15, .645), (0, .645)], 3, False), lambda u, v, w: (-2.13 - w, v, u), "black", .03))
    m.add(tube([(-2.05, .718, .076), (-2.28, .724, .076)], .062, "steel", 14, caps=False)); m.add(outward(tube([(-2.05, .718, .076), (-2.20, .722, .076)], .054, "dark", 12)))
    m.add(box((-2.215, .53, 0), (-2.18, .60, .018), "tail"))
    for y in np.linspace(.53, .80, 7): fine.add(grid([[(-2.135 + dx, y + dy, z) for z in (.20, .5, .70 - 1.2 * abs(y - .67))] for dx, dy in ((0, .004), (-.012, .004), (-.012, -.004), (0, -.004))], "black"))
    pts = [ray((x + 1.7, y, .002), (-1, 0, 0)) for x, y in ((0, .69), (0, .78), (0, .87))]; fine.add(tube([p + [.012, .012, 0] for p in pts], .006, "black", 5))
    # McLaren P1 GTR along both black door panels, climbing towards the back
    from mathutils.geometry import tessellate_polygon
    words, u0 = [], 0
    for word, slot in (("McLaren", "white"), ("P", "white"), ("1", "white"), ("GTR", "orange")):
        if word == "1": P = np.array([(.13, 0), (.27, 0), (.27, .70), (.16, .70), (0, .59), (0, .45), (.13, .54)]); T = np.array(tessellate_polygon([[(a, b, 0) for a, b in P]])); P = np.c_[P[:, 0] + .25 * P[:, 1], P[:, 1]]
        else:
            cu = bpy.data.curves.new("t", "FONT"); cu.body = word; cu.size = 1; cu.offset = .02; cu.shear = .25; cu.resolution_u = 2; me = bpy.data.objects.new("t", cu).to_mesh(); me.calc_loop_triangles()
            P = np.array([v.co[:2] for v in me.vertices]); T = np.array([t.vertices[:] for t in me.loop_triangles])
        P = np.c_[P[:, 0] - P[:, 0].min() + u0, P[:, 1]]; u0 = P[:, 0].max() + (-.03 if word == "P" else .14); words.append((P, T, slot))
    k = 1.06 / (u0 - .14); wall = lambda x, y: ray((x, y, 3), (0, 0, -1))[2]
    for d in (1, -1):
        for P, T, slot in words:
            X = (-.27 + k * P[:, 0]) if d > 0 else (.79 - k * P[:, 0]); Y = .474 + k * P[:, 1] * .92 - .095 * (X - .79); q = Mesh(np.c_[X, Y, 0 * X], None, T, slot); q.refine(lambda P: 0 * P[:, 0], .05, rounds=4)
            q.P[:, 2] = [d * (wall(x, y) - float(DEEP(x)) + .005) for x, y, _ in q.P]; q.N = q.normals(); one.add(q if q.N[:, 2].sum() * d > 0 else Mesh(q.P, -q.N, q.T[:, ::-1], q.S))
    m.P[:, 2] = np.maximum(m.P[:, 2], 0); return m, fine, one
up = lambda m: m if m.N[:, 1].sum() > 0 else Mesh(m.P, -m.N, m.T[:, ::-1], m.S)

def wheel(R, w, hi):                                               # about the hub, outer face towards +z
    n, lip, z = (44, R - .084, w / 2) if hi else (18, R - .084, w / 2); m = Mesh()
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
        m.add(lathe([(.195, z - .125), (.195, z - .105), (.085, z - .105)], "disc", 30)); a = np.linspace(-.42, .42, 7) + (np.pi if w < .3 else 0)
        m.add(flat(outward(grid([[(r * np.cos(t), r * np.sin(t), q) for r, q in ((.115, z - .155), (.115, z - .082), (.150, z - .072), (.208, z - .082), (.208, z - .155))] for t in a], "caliper", closed=True, caps=True))))
    return m

MATS = {"paint": dict(c="#C6CBD1", r=.24, m=.0, paint=1), "inner": dict(c="#C6CBD1", r=.24, m=.0, paint=1), "carbon": dict(c="#131417", r=.40, m=.05, carbon=1), "black": dict(c="#0b0c0e", r=.38, m=.05), "dark": dict(c="#050506", r=.9, m=0), "mesh": dict(c="#0c0d0f", r=.6, m=.2),
    "glass": dict(c="#0A1420", r=.07, m=.12), "orange": dict(c="#F2690D", r=.4, m=0), "tyre": dict(c="#17181A", r=.85, m=0), "rim": dict(c="#3f4349", r=.30, m=.55), "white": dict(c="#eeeeec", r=.5, m=0), "nut": dict(c="#8d9298", r=.35, m=.6), "steel": dict(c="#B9BEC4", r=.24, m=1), "disc": dict(c="#6a6e73", r=.35, m=.85),
    "caliper": dict(c="#34373c", r=.4, m=.3), "lamp": dict(c="#ffffff", r=.1, m=0), "tail": dict(c="#8e0a10", r=.25, m=.1), "tail2": dict(c="#d4141c", r=.2, m=.1), "mirror": dict(c="#17181b", r=.35, m=.05), "cover": dict(c="#dce8f0", r=.05, m=0)}

if __name__ == "__main__":
    glow = [[-2.17, y, s * z, .13, .10] for z, y in ((.40, .83), (.60, .81), (.76, .75), (.80, .66), (.74, .55)) for s in (1, -1)]
    build("p1gtr", "McLaren P1 GTR", dict(L=L, W=W, foot=.62, wsX=1.27, glow=glow, mats=MATS), bodywork, canopy, extras, wheel,
        front=(FX, FR, .845, .265), rear=(RX, RR, .815, .335), hi=(11000, 1800), lo=(2000, 420, 1200), crease=1.7)
