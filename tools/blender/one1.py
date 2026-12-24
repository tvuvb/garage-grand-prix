"""Koenigsegg One:1 for the race: shapes the car from measured curves, bakes its shade and writes js/models/one1.js (player and rival versions).

    python3.13 -m venv venv && venv/bin/pip install bpy==5.3.1
    venv/bin/python tools/blender/one1.py [--view FILE.json]

Sizes are the real ones (4.50 x 2.06 x 1.15 m, wheelbase 2.662 m); the shapes were drawn by eye from photos.
"""
import json, multiprocessing, sys
from pathlib import Path
import bpy                                                        # first: mathutils comes with it
import numpy as np
sys.path.insert(0, str(Path(__file__).parent))
from carkit import *
import carpack

L, W = 4.5, 2.06
FX, RX, FR, RR = 1.32, -1.342, 0.334, 0.3575                      # axles and tyre radii
AF, AR = 0.374, 0.396                                             # wheel arch radii

# ── cage: a top grid (nose to tail, centre to shoulder) with a skirt hanging from its edge; the 4th number is how far down the skirt ──
def cage(I, J, K, top, skirt):
    ids, V, F = {}, [], []
    def node(key, p, u, sg):
        if key not in ids: ids[key] = len(V); V.append([p[0], p[1], p[2] * sg, u])
        return ids[key]
    ring = [(0, j) for j in range(J)] + [(i, J) for i in range(I)] + [(I, j) for j in range(J, -1, -1)]
    for i in range(I + 1):
        for j in range(-J, J + 1): node((i, j), top(i, abs(j)), 0, 1 if j >= 0 else -1)
    for i in range(I):
        for j in range(-J, J): F.append([ids[i, j], ids[i, j + 1], ids[i + 1, j + 1], ids[i + 1, j]])
    for sg in (1, -1):
        def at(n, k):
            i, j = ring[n]; return ids[i, sg * j] if k == 0 else node(("s", i, sg * j, k), skirt(i, j, k), k, sg)
        for n in range(len(ring) - 1):
            for k in range(K): q = [at(n, k), at(n, k + 1), at(n + 1, k + 1), at(n + 1, k)]; F.append(q if sg > 0 else q[::-1])
    return np.array(V, float), F
def shell(V, F, level, slot):
    V = fit(V, F)
    for _ in range(level): V, F = subdivide(V, F)
    T = np.array([[f[0], f[1], f[2]] for f in F] + [[f[0], f[2], f[3]] for f in F]); m = Mesh(V[:, :3], None, T, slot, V[:, 3])
    if (m.N[:, 1].sum()) < 0: m.T = m.T[:, ::-1]; m.N = -m.N
    m = m.take(m.P[m.T][:, :, 2].min(1) > -1e-6); c = abs(m.P[:, 2]) < 1e-6; m.P[c, 2] = 0; m.N[c, 2] = 0; m.N = unit(m.N); return m

# ── lower body ──
XS = [2.17, 2.03, 1.82, 1.58, 1.32, 1.06, .78, .46, .12, -.22, -.56, -.88, -1.12, -1.342, -1.57, -1.80, -2.0, -2.16]
A = [0, .16, .33, .55, .78, .92, 1]
NOSE, TAIL = curve([(0, 0), (.16, .008), (.33, .03), (.55, .085), (.78, .20), (.92, .33), (1, .45)]), curve([(0, 0), (.33, .01), (.55, .03), (.78, .07), (.92, .13), (1, .20)])
NW, TW = [1, .85, .6, .32, .12, 0], [0, .1, .3, .65, 1]
HALF = curve([(1.7, .925), (1.5, .965), (1.32, .972), (1.0, .93), (.6, .885), (.2, .865), (-.2, .87), (-.6, .90), (-1.0, .955), (-1.34, .982), (-1.7, .962), (-2.0, .895)])
LINES = [(0, curve([(2.17, .43), (2.0, .505), (1.8, .565), (1.5, .64), (1.2, .692), (.95, .725), (.6, .765), (0, .79), (-.6, .80), (-1.2, .81), (-1.7, .825), (-2.0, .845), (-2.16, .855)])),
    (.55, curve([(2.09, .435), (1.9, .53), (1.7, .60), (1.5, .655), (1.2, .712), (.95, .74), (.6, .775), (.2, .80), (-.6, .83), (-1.2, .845), (-1.7, .85), (-2.13, .85)])),
    (.80, curve([(1.96, .45), (1.8, .545), (1.6, .66), (1.45, .722), (1.32, .757), (1.15, .777), (.95, .787), (.6, .80), (.2, .815), (-.2, .835), (-.6, .865), (-1.0, .892), (-1.34, .90), (-1.7, .885), (-2.0, .85), (-2.1, .83)])),
    (.92, curve([(1.83, .465), (1.6, .605), (1.45, .685), (1.32, .723), (1.0, .755), (.6, .775), (.2, .79), (-.2, .81), (-.6, .84), (-1.0, .868), (-1.34, .875), (-1.7, .858), (-2.03, .81)])),
    (1, curve([(1.71, .47), (1.6, .535), (1.45, .625), (1.32, .665), (1.0, .695), (.6, .72), (.2, .74), (-.2, .755), (-.6, .78), (-1.0, .80), (-1.34, .805), (-1.7, .79), (-1.96, .75)]))]
OUT = curve([(1.7, .955), (1.5, 1.0), (1.32, 1.012), (1.1, .985), (.8, .935), (.4, .908), (0, .912), (-.5, .945), (-1.0, 1.0), (-1.34, 1.03), (-1.7, 1.008), (-1.95, .945)])
LOW = curve([(1.7, .085), (1.3, .11), (.8, .125), (-1.0, .13), (-1.5, .19), (-1.95, .26)])
DOWN = [0, .20, .42, .62, .82, 1]
def btop(i, j):
    a = A[j]; x = XS[i] - (NOSE(a) * NW[i] if i < 5 else 0) + (TAIL(a) * TW[i - 13] if i >= 13 else 0); z = a * HALF(x)
    ln = curve([(q, f(x)) for q, f in LINES]); return x, ln(a), z
def bskirt(i, j, k):
    x, y, z = btop(i, j); d = DOWN[k]; I = len(XS) - 1; a = A[j]
    if 0 < i < I or j == 6:                                       # sides and corners
        zz = z + (OUT(x) - z) * [0, .72, 1, 1, .99, .955][k]; xx = x
        if i == 0: xx += [0, .035, .055, .05, .025, -.02][k]
        if i == I: xx -= [0, .03, .045, .045, .03, -.02][k]
        return xx, y + (LOW(x) - y) * d, zz
    if i == 0: lo = curve([(0, .20), (.33, .20), (.5, .17), (.64, .115), (.78, .09), (1, .085)])(a); return x + [0, .022, .032, .028, .008, -.03][k], y + (lo - y) * d, z * (1 + .015 * [0, 1, 1.6, 1.6, 1.2, .8][k])
    lo = curve([(0, .32), (.45, .31), (.6, .27), (1, .26)])(a); return x - [0, .03, .045, .05, .03, -.03][k], y + (lo - y) * d, z

# ── canopy: roof and its long tail, with the visor hanging from it ──
CX = [.36, .19, -.03, -.28, -.56, -.86, -1.18, -1.5, -1.78]
CA = [0, .4, .75, 1]
CHALF = curve([(.36, .44), (.19, .495), (-.03, .52), (-.28, .515), (-.56, .49), (-.86, .44), (-1.18, .37), (-1.5, .30), (-1.78, .26)])
CY = curve([(.40, 1.035), (.19, 1.072), (-.03, 1.09), (-.28, 1.085), (-.56, 1.055), (-.86, 1.005), (-1.18, .945), (-1.5, .892), (-1.78, .862)])
CDROP = curve([(0, 0), (.4, .008), (.75, .028), (1, .058)])
BASEX, BASEZ = curve([(0, 1.03), (.4, .97), (.75, .80), (1, .60)]), curve([(0, 0), (.4, .33), (.75, .60), (1, .755)])
SIDEB = curve([(.60, .755), (.3, .775), (-.1, .775), (-.5, .735), (-.9, .64), (-1.3, .52), (-1.58, .44), (-1.9, .38)])
def ctop(i, j): a = CA[j]; x = CX[i] - (.06 * a ** 2 * (1 - i / 3) if i < 3 else 0); return x, CY(x) - CDROP(a) * (1 if i < 6 else .8), a * CHALF(x)
def cskirt(i, j, k):
    x, y, z = ctop(i, j); t = [0, .1, .4, .7, 1][k]; a = CA[j]; I = len(CX) - 1
    if i == 0: bx, bz, by = BASEX(a), BASEZ(a), curve([(0, .70), (.6, .71), (1, .765)])(a)
    elif i == I: bx, bz, by = x - .1, a * .38, .79
    else: bx = x + (.27 * (1 - i / 4) if i < 4 else 0); bz, by = SIDEB(bx), curve([(.6, .765), (0, .785), (-.6, .815), (-1.8, .80)])(bx)
    b = .05 * np.sin(np.pi * t) * (1 if i < 5 else .4); n = np.array([bx - x, bz - z]); n = n / max(np.hypot(*n), 1e-6)
    return x + (bx - x) * t + n[0] * b * .8, y + (by - y) * t + b * .45, z + (bz - z) * t + n[1] * b

# ── outlines drawn on the body: side view (x, y), from above (x, z), from the front or back (z, y) ──
LANCETOP, LANCEEND = curve([(.97, .62), (.94, .675), (.88, .697), (.6, .706), (.1, .711), (-.25, .724), (-.52, .7415)]), curve([(.47, .975), (.56, 1.012), (.62, 1.0), (.70, .965)])
SCOOP = smooth_loop([(.52, .225), (.40, .305), (.05, .419), (-.42, .535), (-.72, .59), (-.735, .57), (-.735, .47), (-.715, .37), (-.60, .245), (-.40, .20), (.05, .172), (.42, .178)], 5)
SCOOPO = smooth_loop([(.55, .205), (.42, .29), (.05, .40), (-.42, .515), (-.72, .575), (-.80, .57), (-.815, .47), (-.80, .35), (-.665, .215), (-.42, .168), (.05, .142), (.44, .152)], 5)
LAMP = smooth_loop([(2.045, .50), (2.03, .59), (1.96, .715), (1.84, .825), (1.68, .895), (1.60, .895), (1.60, .855), (1.72, .745), (1.88, .62), (1.99, .53)], 5)
INLET = smooth_loop([(.46, .285), (.62, .305), (.76, .305), (.80, .275), (.835, .185), (.83, .172), (.63, .182), (.49, .215)], 4)
VENTF = smooth_loop([(1.22, .79), (1.06, .735), (.84, .70), (.70, .725), (.74, .785), (.98, .835)], 4)
VENTR = smooth_loop([(-.92, .665), (-1.10, .62), (-1.36, .605), (-1.50, .655), (-1.36, .725), (-1.10, .73)], 4)
VENTH = smooth_loop([(1.36, .42), (1.27, .475), (1.12, .50), (1.09, .46), (1.18, .425)], 4)
TAILL = smooth_loop([(.575, .755), (.61, .785), (.80, .772), (.865, .745), (.88, .70), (.855, .655), (.78, .64), (.61, .648), (.58, .68)], 4)
GRILLE = smooth_loop([(0, .765), (.33, .765), (.44, .745), (.49, .69), (.47, .60), (.40, .545), (.30, .53), (0, .53), (-.30, .53), (-.40, .545), (-.47, .60), (-.49, .69), (-.44, .745), (-.33, .765)], 4)
STRIPE = curve([(1.05, .35), (1.5, .275), (2.1, .185), (2.3, .172)])

side = lambda poly, x0=-9, x1=9: lambda P: np.maximum.reduce([sdf(poly, P[:, 0], P[:, 1]), .6 - P[:, 2], x0 - P[:, 0], P[:, 0] - x1])
above = lambda poly, y=.40: lambda P: np.maximum(sdf(poly, P[:, 0], P[:, 2]), y - P[:, 1])
front = lambda poly, x=1.6: lambda P: np.maximum(sdf(poly, P[:, 2], P[:, 1]), x - P[:, 0])
back = lambda poly, x=-1.7: lambda P: np.maximum(sdf(poly, P[:, 2], P[:, 1]), P[:, 0] - x)
def arch(x0, y0, R): return lambda P: np.maximum(np.where(P[:, 1] > y0, np.hypot(P[:, 0] - x0, P[:, 1] - y0), abs(P[:, 0] - x0)) - R, .55 - P[:, 2])
move = lambda *d: lambda P, N: np.tile(np.array(d, float), (len(P), 1))
DOORX, DOORXR = curve([(.23, .50), (.27, .62), (.33, .70), (.42, .727), (.60, .738), (.80, .742)]), curve([(.48, -.24), (.54, -.29), (.62, -.345), (.70, -.36), (.80, -.30)])
LINEY, HOODY = curve([(.985, .478), (.37, .594), (-.38, .716), (-.93, .769)]), curve([(0, .418), (.3, .42), (.5, .418), (.7, .425), (.93, .47)])

def band(m, g, half, slot, where, size, only=None):                 # a thin line of even width along g = 0
    f = lambda sg: lambda P: np.where(where(P), g(P) + sg * half, 1.)
    m.cut(lambda P: g(P) + half, size=size); m.cut(lambda P: g(P) - half); c = np.c_[m.mid(), np.zeros(len(m.T))]; h = (abs(g(c)) < half) & where(c)
    if only: h &= np.isin(m.S, only)
    m.S[h] = slot

def bodywork():
    b = shell(*cage(len(XS) - 1, 6, 5, btop, bskirt), 2, "paint"); clean = Mesh(b.P, b.N, b.T, b.S, b.U)
    # colours on the smooth skin: carbon stripe, side graphic, orange line, tail band
    b.cut(lambda P: np.maximum(P[:, 2] - STRIPE(P[:, 0]), .9 - P[:, 0]), "carbon", size=.07)
    wide = lambda P: (P[:, 2] > .6) & (P[:, 0] > -.46) & (P[:, 1] > .44) & (P[:, 1] < .78) & (P[:, 0] < 1.1); fs = [lambda P: P[:, 1] - LANCETOP(P[:, 0]), lambda P: P[:, 0] - LANCEEND(P[:, 1]), lambda P: LINEY(P[:, 0]) - P[:, 1]]
    for f in fs: b.cut(lambda P: np.where(wide(P), f(P), 1.), size=.05)      # one smooth line at a time, so the graphic can taper to nothing
    b.S[(np.array([f(b.mid()) for f in fs]).max(0) < 0) & wide(b.mid())] = "black"; band(b, lambda P: P[:, 1] - LINEY(P[:, 0]), .0065, "orange", lambda P: (P[:, 0] < .96) & (P[:, 0] > -.92) & (P[:, 2] > .6), .05)
    b.cut(lambda P: np.maximum(abs(P[:, 1] - .535) - .075, P[:, 0] + 1.6), "carbon", size=.06)
    for x, y, R in ((FX, FR, AF), (RX, RR, AR)):                    # wheel arches with a lip turned inwards
        h = b.cut(arch(x, y, R), size=.05); E = b.rim(h); rest = b.T[~h]; have = {(int(t[(i + 1) % 3]), int(t[i])) for t in rest for i in range(3)}; b.drop(h); E = np.array([e for e in E if e in have])
        a, c = b.P[E[:, 0]], b.P[E[:, 1]]; k = len(a); q = np.arange(k); inn = np.array([0, 0, -.04]); lip = Mesh(np.vstack([a, c, a + inn, c + inn]), None, np.vstack([np.c_[q, q + k, q + 2 * k], np.c_[q + k, q + 3 * k, q + 2 * k]]), "black"); b.add(lip)
    # side scoop: sinks deeper towards the back, with an orange lip below and behind it and a black plate for the name
    b.cut(lambda P: np.maximum.reduce([abs(P[:, 1] - (.535 - .06 * (P[:, 0] + .95))) - .062, P[:, 0] + .70, -1.12 - P[:, 0], .6 - P[:, 2]]), "black", size=.05)
    b.cut(lambda P: np.maximum(side(SCOOPO)(P), np.minimum(P[:, 1] - (.20 - .02 * P[:, 0]), P[:, 0] + .56)), "orange", size=.04)
    h = b.cut(side(SCOOP), "scoop", size=.04); deep = curve([(-.8, .25), (-.45, .19), (0, .10), (.35, .035), (.55, .01)]); b.pocket(h, lambda P, N: np.c_[P[:, 0] * 0, P[:, 0] * 0, -deep(P[:, 0])], "carbon", "carbon")
    # lamps, inlets, vents
    h = b.cut(above(LAMP), "lampbox", size=.03); cover = b.take(h); cover.S[:] = "cover"; b.pocket(h, move(-.012, -.055, -.012), "black", "black")
    h = b.cut(front(INLET), "x", size=.035); b.pocket(h, move(-.10, .005, -.02), "dark", "mesh")
    for v in (VENTF, VENTR): h = b.cut(above(v, .6), "x", size=.035); b.pocket(h, move(0, -.03, 0), "dark", "dark")
    h = b.cut(above(VENTH), "x", size=.03); b.pocket(h, lambda P, N: np.c_[0 * P[:, 0], -.05 * np.clip((1.36 - P[:, 0]) / .2, 0, 1), 0 * P[:, 0]], "dark", "dark")
    h = b.cut(lambda P: np.maximum(np.maximum(abs(P[:, 0] - 1.16) - .045, P[:, 2] - .115), .5 - P[:, 1]), "x", size=.04); b.pocket(h, lambda P, N: np.c_[0 * P[:, 0], -.03 * np.clip((1.21 - P[:, 0]) / .09, 0, 1), 0 * P[:, 0]], "black", "dark")
    # tail: lights and grille
    h = b.cut(back(TAILL), "x", size=.03); b.pocket(h, move(.022, 0, 0), "tail2", "tail"); g = np.array(GRILLE)
    b.cut(back(g), "orange", size=.035); h = b.cut(back(np.c_[g[:, 0] * .955, .6475 + (g[:, 1] - .6475) * .885]), "x", size=.035); b.pocket(h, move(.05, 0, 0), "dark", "mesh")
    skin = ["paint", "carbon", "black"]                             # shut lines: door, bonnet, tail bumper
    band(b, lambda P: P[:, 0] - DOORX(P[:, 1]), .003, "dark", lambda P: (P[:, 2] > .6) & (P[:, 1] > .23) & (P[:, 0] < .9) & (P[:, 0] > .4), .06, skin)
    band(b, lambda P: P[:, 0] - DOORXR(P[:, 1]), .003, "dark", lambda P: (P[:, 2] > .6) & (P[:, 1] > .49) & (abs(P[:, 0] + .3) < .2), .06, skin)
    band(b, lambda P: P[:, 1] - HOODY(P[:, 2]), .003, "dark", lambda P: P[:, 0] > 1.6, .06, skin)
    band(b, lambda P: P[:, 1] - .458, .003, "dark", lambda P: P[:, 0] < -1.7, .08, skin)
    return b.clean(), cover, clean

def canopy():
    c = shell(*cage(len(CX) - 1, 3, 4, ctop, cskirt), 2, "paint"); v = .75; smooth = Mesh(c.P, c.N, c.T, c.S, c.U)
    c.cut(lambda P: np.maximum(P[:, 2] - curve([(.4, .285), (0, .315), (-.6, .33), (-1.0, .325), (-1.8, .25)])(P[:, 0]), P[:, 3] - v), "carbon", size=.07)
    c.cut(lambda P: v - P[:, 3], "glass", size=.05)                  # everything under the roof edge
    c.cut(lambda P: np.maximum(P[:, 0] - (.13 - .55 * (P[:, 1] - .8)), v - P[:, 3]), "carbon", size=.05)      # behind the side window
    band(c, lambda P: P[:, 0] - (.60 - .75 * (P[:, 1] - .78)), .008, "black", lambda P: (P[:, 3] > v) & (P[:, 2] > .4), .05); band(c, lambda P: P[:, 3] - v, .035, "black", lambda P: P[:, 0] > -.32, .05)
    h = c.cut(lambda P: np.maximum(abs(P[:, 0] + 1.46) - .24, P[:, 2] - .215), "x", size=.06); c.pocket(h, move(0, -.03, 0), "dark", "dark")
    return c.clean(), smooth

# ── parts bolted on ──
def finder(*meshes):
    from mathutils.bvhtree import BVHTree
    P, T = [], []
    for m in meshes: T += (m.T + sum(map(len, P))).tolist(); P.append(m.P)
    tree = BVHTree.FromPolygons(np.vstack(P).tolist(), T)
    def ray(o, d): p, n, _, _ = tree.ray_cast(list(map(float, o)), d); return np.array(p) if p else None
    return ray

def text(word, size, place, slots):                                 # letters as flat shapes; place(u, v) puts them on the car

    cu = bpy.data.curves.new("t", "FONT"); cu.body = word; cu.size = size; cu.offset = .018 * size; cu.resolution_u = 2; ob = bpy.data.objects.new("t", cu); me = ob.to_mesh(); me.calc_loop_triangles()
    P = np.array([v.co[:2] for v in me.vertices]); T = np.array([t.vertices[:] for t in me.loop_triangles]); x = P[T].mean(1)[:, 0]; cut = P[:, 0].max() - size * .36
    m = Mesh([place(u, v) for u, v in P], None, T, np.where(x > cut, slots[1], slots[0])); return m

def extras(clean, roof):
    ray = finder(clean, roof); top = lambda x, z: ray((x, 3, max(z, .002)), (0, -1, 0))[1]; wall = lambda x, y: ray((x, y, 3), (0, 0, -1))[2]; m, fine = Mesh(), Mesh()          # fine: only on the car you drive
    # front splitter with a fence at its end, centre fin, two pairs of canards
    m.add(prism([(2.25, 0), (2.25, .40), (2.205, .46), (2.17, .52), (2.07, .74), (1.92, .92), (1.80, .995), (1.69, 1.015), (1.69, .80), (1.80, 0)], lambda u, v, w: (u, .058 + w + .018 * max(0, v - .75) / .25, v), "carbon", .014))
    m.add(prism([(1.93, .07), (1.70, .07), (1.695, .20), (1.72, .185), (1.80, .11)], lambda u, v, w: (u, v, 1.005 + w - .55 * max(0, u - 1.8)), "carbon", .010))
    m.add(prism([(2.13, .41), (2.20, .40), (2.225, .34), (2.24, .25), (2.247, .07), (2.10, .07), (2.10, .25)], lambda u, v, w: (u, v, w), "carbon", .007))
    o = smooth_loop([(2.085, .245, .60), (1.99, .238, .80), (1.86, .245, .955), (1.765, .285, 1.02), (1.70, .345, 1.035)], 4, False); m.add(blade(o, o - [[.02 + .07 * min(1, k / 6), -.004, .02 + .07 * min(1, k / 6)] for k in range(len(o))], .012, "carbon"))
    o = smooth_loop([(1.90, .345, .895), (1.82, .352, .975), (1.75, .385, 1.015), (1.69, .44, 1.025)], 4, False); m.add(blade(o, o - [.06, -.004, .08], .012, "carbon"))
    # sills, floor, and dark walls behind the openings
    o = smooth_loop([(.93, .115, .965), (.5, .098, .965), (0, .096, .968), (-.6, .098, 1.0), (-.92, .125, 1.03)], 3, False); m.add(blade(o, o - [0, -.012, .12], .016, "carbon"))
    m.add(prism([(1.98, 0), (1.93, .5), (1.72, .64), (.93, .64), (.91, .86), (-.92, .88), (-.94, .60), (-1.75, .60), (-1.75, 0)], lambda u, v, w: (u, .085 + w, v), "dark", .008))
    m.add(grid([[(2.05 - float(NOSE(z / .95)), y, z) for y in (.07, .32)] for z in (0, .25, .5, .7, .88)], "dark"))
    # diffuser: a ramp with fins, and the single exhaust in the middle
    m.add(grid([[(x, y, z) for z in (0, .4, .74)] for x, y in ((-1.74, .11), (-1.95, .15), (-2.09, .24), (-2.09, .40))], "dark"))
    for z in (.19, .34, .49, .64): m.add(prism([(-1.80, .115), (-2.08, .125), (-2.17, .17), (-2.15, .30), (-2.0, .31)], lambda u, v, w: (u, v, z + w), "carbon", .010))
    ring = lambda x, k: [(x, .30 + k * .058, 0), (x, .30 + k * .058, k * .125), (x, .30 - k * .058, k * .095), (x, .30 - k * .058, 0)]
    m.add(flat(grid([ring(-2.02, 1), ring(-2.235, 1), ring(-2.235, .84), ring(-2.10, .84)], "steel"))); m.add(grid([[(-2.12, .24, 0), (-2.12, .24, .12)], [(-2.12, .36, 0), (-2.12, .36, .12)]], "dark"))
    # wheel wells
    for x, y, R in ((FX, FR, AF + .012), (RX, RR, AR + .012)):
        a = np.linspace(-.15, np.pi + .15, 26); arc = [(x + R * np.cos(t), y + R * np.sin(t)) for t in a]; arc = [(arc[0][0], .09)] + arc + [(arc[-1][0], .09 if x > 0 else .22)]
        m.add(grid([[(u, v, z) for u, v in arc] for z in (.905, .60)], "dark")); m.add(grid([[(x, y * .5, .60) for _ in arc], [(u, v, .60) for u, v in arc]], "dark"))
    # mirrors
    m.add(tube(smooth_loop([(.655, top(.655, .88) - .02, .88), (.66, .825, .93), (.65, .845, .99)], 4, False), .013, "mirror", 6, 1.8))
    pod = [[(.63 + sx * 1.15, .872 + .057 * q * np.sin(t), 1.05 + .095 * q * np.cos(t)) for t in np.linspace(0, 2 * np.pi, 14, endpoint=False)] for sx, q in ((.085, .05), (.075, .42), (.05, .75), (.01, .97), (-.03, 1), (-.045, .93))]; m.add(outward(grid(pod, "mirror", closed=True, caps=True)))
    # rear wing: main blade, flap, end plates, and the two long arms that hold it from above the engine
    foil = [(0, .000), (.02, .014), (.10, .020), (.20, .017), (.34, .012), (.34, .006), (.20, -.012), (.10, -.016), (.02, -.010)]
    def wing(x, y, ch, zs, bend): return grid([[(x - .06 * (z / .82) ** 2 - ch * u / .34, y + bend(z) + ch * v / .34 + .22 * ch * (u / .34) ** 1.6, z) for u, v in foil] for z in zs], "carbon", closed=True, caps=True)
    bend = curve([(0, 0), (.3, .004), (.6, .022), (.82, .03)]); m.add(outward(wing(-1.78, 1.005, .33, (0, .2, .4, .6, .73, .82), bend))); m.add(outward(wing(-2.105, 1.095, .10, (0, .4, .6, .82), bend)))
    m.add(prism(smooth_loop([(-1.80, 1.08), (-1.80, 1.02), (-1.88, .975), (-2.05, .985), (-2.18, 1.06), (-2.25, 1.16), (-2.22, 1.19), (-2.10, 1.15), (-1.95, 1.10)], 2), lambda u, v, w: (u + .01, v - .02, .815 + w), "carbon", .010))
    m.add(prism(smooth_loop([(-.95, .955), (-1.30, .985), (-1.65, 1.035), (-1.95, 1.085), (-2.08, 1.10), (-2.12, 1.075), (-1.96, 1.005), (-1.80, .945), (-1.68, .895), (-1.52, .845), (-1.30, .87), (-1.10, .92)], 2), lambda u, v, w: (u, v, .262 + w + .03 * (v - .9)), "carbon", .014))
    # roof scoop
    st = [(.20, .150, .062), (.08, .165, .066), (-.10, .165, .060), (-.30, .150, .046), (-.52, .11, .022), (-.72, .05, -.006)]
    rows = [[(x, min(top(x, w * np.sin(t)) - .006 + h * max(0, np.cos(t)) ** .8 + (.0 if h > 0 else 0), 1.15), w * np.sin(t)) for t in np.linspace(0, np.pi / 2, 7)] for x, w, h in st]; g = grid(rows, "carbon"); g = g if g.N[:, 1].sum() > 0 else Mesh(g.P, -g.N, g.T[:, ::-1], g.S); m.add(g)
    m.add(grid([[(.17, p[1] * .985 + .012, p[2] * .9) for p in rows[0]], [(.17, 1.0, p[2] * .9) for p in rows[0]]], "dark"))
    # slats: engine cover, wing vents
    for x in np.linspace(-1.27, -1.67, 5): m.add(prism([(x + .035, 0), (x + .03, .008), (x - .04, .020), (x - .035, .010)], lambda u, v, w: (u, top(u, .1) - .016 + v, w), "carbon", .213))
    for v, n, (a, c) in ((VENTF, 7, (.75, 1.14)), (VENTR, 7, (-1.44, -.98))):
        o = np.array(v)
        for x in np.linspace(a, c, n):
            e = np.vstack([o, o[:1]]); hit = [p[1] + (q[1] - p[1]) * (x - p[0]) / (q[0] - p[0]) for p, q in zip(e, e[1:]) if (p[0] - x) * (q[0] - x) < 0]
            if len(hit) >= 2: z0, z1 = min(hit), max(hit); m.add(grid([[(x + dx, top(x, z) + dy, z) for z in np.linspace(z0, z1, 4)] for dx, dy in ((.024, -.024), (-.016, -.001))], "carbon"))
    # lamps: projector, row of small lights along the lower edge
    c = np.array([1.83, top(1.83, .755) - .035, .755]); m.add(tube([c + [-.01, 0, 0], c + [.035, .006, 0]], .036, "steel", 14)); m.add(tube([c + [.030, .006, 0], c + [.042, .008, 0]], [.030, .020], "lamp", 12))
    lp = np.array(LAMP); mid = lp.mean(0); row = [mid + (p - mid) * .90 for p in lp[27:46]]
    m.add(tube([(p[0], top(*p) - .026, p[1]) for p in row], .007, "lamp", 5))
    rear = lambda y, z: ray((-3, y, max(z, .002)), (1, 0, 0))[0]
    for y in (.690, .712, .734): fine.add(grid([[(rear(y, z) + dx, y + dy, z) for z in np.linspace(.62, .84, 5)] for dx, dy in ((.018, .006), (.006, .006), (.006, -.006), (.018, -.006))], "black"))
    m.add(grid([[(rear(y, z) - .002, y, z) for z in np.linspace(.60, .76, 4)] for y in (.425, .395)], "tail"))
    # wiper and nose badge
    pts = [ray((x + 1.5, y, .002), (-1, 0, 0)) for x, y in ((0, .735), (0, .80), (0, .87), (0, .94))]; fine.add(tube([p + [.012, .012, 0] for p in pts], .006, "black", 5))
    fine.add(prism([(1.93, 0), (1.90, .022), (1.86, .014), (1.85, 0)], lambda u, v, w: (u, top(u, v) + .001 + w, v), "steel", .003))
    u0, v0, tilt = -1.025, .522, -.06; side_name = [text("One:1", .068, lambda u, v, d=d: (lambda x, y: (x, y, d * (wall(x, y) + .002)))((u0 if d > 0 else -.79) + d * u, v0 + v - tilt * 0), ("white", "orange")) for d in (1, -1)]
    plate = prism([(-.09, .605), (.09, .605), (.09, .70), (-.09, .70)], lambda u, v, w: (-2.19 - w, v, u), "black", .012); back_name = text("One:1", .058, lambda u, v: (-2.2035, .632 + v, -.073 + u), ("white", "orange")); one = Mesh()
    for q in side_name + [plate, back_name]: one.add(q)
    m.P[:, 2] = np.maximum(m.P[:, 2], 0); return m, fine, one

def wheel(R, w, hi):                                               # about the hub, outer face towards +z
    n, lip, z = (44, R - .087, w / 2) if hi else (18, R - .087, w / 2); m = Mesh()
    m.add(lathe([(lip - .004, z - .014), (lip + .012, z - .004), (R - .045, z), (R - .016, z - .008), (R - .003, z - .028), (R, z - .06), (R, -z + .05), (R - .01, -z + .012), (lip, -z)] if hi else [(lip, z - .008), (R - .03, z), (R, z - .03), (R, -z + .02), (lip, -z)], "tyre", n))
    m.add(lathe([(lip + .002, z - .012), (lip - .010, z - .008), (lip - .018, z - .022), (lip - .024, z - .07), (lip - .034, -z + .03)] if hi else [(lip + .002, z - .010), (lip - .016, z - .012), (lip - .03, z - .08)], "rim", n))
    m.add(lathe([(lip - .02, -z + .05), (.02, -z + .05)] if hi else [(lip - .01, z - .085), (.02, z - .085)], "dark", n // 2))
    for k in range(5):                                             # five broad spokes, dished towards the hub
        rows = []; st = ((.030, .030, .030, -.062), (.070, .030, .026, -.056), (.12, .026, .022, -.044), (.17, .027, .020, -.032), (lip - .035, .034, .018, -.022), (lip - .008, .046, .014, -.018)) if hi else ((.030, .030, .024, -.055), (lip - .012, .038, .012, -.02))
        for r, half, th, dz in st:
            t = k * 2 * np.pi / 5 + np.pi / 2 - .10 * (r / lip); c, s = np.cos(t), np.sin(t); sec = [(-1, -1), (-1, .1), (-.72, .75), (.72, .75), (1, .1), (1, -1)] if hi else [(-1, -1), (-.75, .7), (.75, .7), (1, -1)]
            rows.append([(r * c - a * half * s, r * s + a * half * c, z + dz + b * th * .5) for a, b in sec])
        g = grid(rows, "rim", closed=True); g = g if (g.N[:, 2] * (g.P[:, 2] - z + .05)).sum() > 0 else Mesh(g.P, -g.N, g.T[:, ::-1], g.S); m.add(flat(g, 50))
    m.add(outward(tube([(0, 0, z - .085), (0, 0, z - .030)], .042 if hi else .045, "rim", 10 if hi else 6))); m.add(outward(tube([(0, 0, z - .035), (0, 0, z - .012)], [.026, .023], "steel", 6)))
    if hi:
        m.add(lathe([(.195, z - .125), (.195, z - .105), (.085, z - .105)], "disc", 30)); a = np.linspace(-.42, .42, 7) + (np.pi if w < .3 else 0)
        m.add(flat(outward(grid([[(r * np.cos(t), r * np.sin(t), q) for r, q in ((.115, z - .155), (.115, z - .082), (.150, z - .072), (.208, z - .082), (.208, z - .155))] for t in a], "caliper", closed=True, caps=True))))
    return m

# ── soft shade: how much of the sky each point sees ──
def shade(meshes, solid):
    from mathutils import Vector
    from mathutils.bvhtree import BVHTree
    P, T, n = [], [], 0
    for m in solid: P.append(m.P); T.append(m.T + n); n += len(m.P)
    P.append(np.array([[-9, 0, -9], [9, 0, -9], [9, 0, 9], [-9, 0, 9]])); T.append(np.array([[0, 1, 2], [0, 2, 3]]) + n); tree = BVHTree.FromPolygons(np.vstack(P).tolist(), np.vstack(T).tolist())
    k = np.arange(48) + .5; r, t = np.sqrt(k / 48), np.pi * (1 + 5 ** .5) * k; D = np.c_[r * np.cos(t), r * np.sin(t), np.sqrt(1 - k / 48)]; out = []
    for m in meshes:
        ao = np.zeros(len(m.P))
        for i, (p, nn) in enumerate(zip(m.P, m.N)):
            a = unit(np.cross(nn, [0, 1, .1] if abs(nn[1]) < .9 else [1, 0, 0])); q = np.c_[a, np.cross(nn, a), nn]; o = Vector(p + nn * .004); see = 0
            for d in (D @ q.T).tolist():
                h, _, _, dist = tree.ray_cast(o, Vector(d), 3.0); see += 1 if h is None else min(1, dist / 1.6) * (.6 if h.y < 1e-4 else .35)
            ao[i] = see / 48
        out.append(np.clip(ao / .93, 0, 1))
    return out
flipz = lambda m: Mesh(m.P * [1, 1, -1], m.N * [1, 1, -1], m.T[:, ::-1], m.S)
shift = lambda m, *d: Mesh(m.P + np.array(d), m.N, m.T, m.S)

MATS = {"paint": dict(c="#8E949B", r=.34, m=.62, paint=1, flake=1), "carbon": dict(c="#131417", r=.40, m=.05, carbon=1), "black": dict(c="#0b0c0e", r=.38, m=.05), "dark": dict(c="#050506", r=.9, m=0), "mesh": dict(c="#0c0d0f", r=.6, m=.2),
    "glass": dict(c="#0A1420", r=.07, m=.12), "orange": dict(c="#F2690D", r=.4, m=0, paint=1), "white": dict(c="#eeeeec", r=.5, m=0), "tyre": dict(c="#17181A", r=.85, m=0), "rim": dict(c="#26282c", r=.34, m=.35, carbon=1), "steel": dict(c="#B9BEC4", r=.24, m=1),
    "disc": dict(c="#6a6e73", r=.35, m=.85), "caliper": dict(c="#F2690D", r=.35, m=.1), "lamp": dict(c="#ffffff", r=.1, m=0), "tail": dict(c="#8e0a10", r=.25, m=.1), "tail2": dict(c="#d4141c", r=.2, m=.1), "mirror": dict(c="#17181b", r=.35, m=.05), "cover": dict(c="#dce8f0", r=.05, m=0)}

def view(parts, path):                                             # plain JSON for a quick look while shaping
    out = []
    for m, one in parts:
        for s in sorted(set(m.S)): q = m.take(m.S == s); out.append(dict(s=s, one=one, P=np.round(q.P, 4).ravel().tolist(), N=np.round(q.N, 3).ravel().tolist(), T=q.T.ravel().tolist()))
    json.dump(out, open(path, "w"))

if __name__ == "__main__":
    b, cover, clean = bodywork(); c, roof = canopy(); ex, fine, one = extras(clean, roof); print("raw", len(b.T), len(c.T), len(ex.T), len(one.T))
    hubs = dict(f=[FX, FR, .85], r=[RX, RR, .825])
    global make
    def make(lod):
        hi = lod == "hi"; B, C, X = (simplify(b, 11000, line=6), simplify(c, 1800), Mesh().add(ex).add(fine)) if hi else (simplify(b, 2000, .06, 1.2, .3), simplify(c, 420, .06, 1.2, .3), simplify(ex, 1000, .08, 1.9, -.2)); out = []
        wf, wr = wheel(FR, .265, hi), wheel(RR, .345, hi); wh = [shift(wf, *hubs["f"]), shift(wr, *hubs["r"])]
        body = Mesh().add(B).add(C).add(X); solid = [body, flipz(body)] + wh + [flipz(q) for q in wh]; ao = shade([body, one] + wh, solid)
        seen = np.array([ao[0][t].max() > .02 for t in body.T]); body = Mesh(body.P, body.N, body.T[seen], body.S[seen])   # what nobody can see is left out
        for at, sym, m, a in [("body", 1, body, ao[0]), ("wf", 0, wf, ao[2]), ("wr", 0, wr, ao[3])] + ([("body", 0, one, ao[1]), ("body", 1, cover, np.ones(len(cover.P)))] if hi else []):
            for s in sorted(set(m.S)): u, inv = np.unique(m.T[m.S == s], return_inverse=True); out.append(dict(lod=lod, at=at, slot=s, sym=sym, pos=np.maximum(m.P[u], [-9, -9, 0 if sym else -9]), nor=m.N[u], ao=a[u] * 0 + 1 if s in ("tail", "tail2", "lamp", "white") else a[u], tri=inv.reshape(-1, 3)))
        print(lod, "body", 2 * len(B.T), "canopy", 2 * len(C.T), "parts", 2 * len(X.T), "wheel", len(wf.T), "seen", 2 * len(body.T), flush=True)
        if "--view" in sys.argv: view([(body, 0), (one, 1), (cover, 0), (wh[0], 0), (wh[1], 0)], sys.argv[sys.argv.index("--view") + 1] + ("" if hi else ".lo"))
        return out
    with multiprocessing.get_context("fork").Pool(2) as pool: out = sum(pool.map(make, ("hi", "lo")), [])
    glow = [[-2.165, .712, z, .34, .16] for z in (.73, -.73)]
    carpack.write(Path(__file__).resolve().parents[2] / "js/models/one1.js", "Koenigsegg One:1", dict(L=L, W=W, foot=.74, wsX=1.03, hubs=hubs, glow=glow, mats=MATS), out)
