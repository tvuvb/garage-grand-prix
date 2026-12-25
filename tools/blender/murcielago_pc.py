"""Lamborghini Murcielago LP 670-4 SV for the PC version: shaped from points measured in photos and written to js/models/pc/murcielago.js.

    venv/bin/python tools/blender/murcielago_pc.py [--view FILE.json]          (set up as for one1.py)

Fifteen photos of several real cars were lined up with each other (wheels, lamps, window corners, shut lines, wing stands), which gives the
position of each point in metres, to a centimetre or two. The curves below go through those points. The phone keeps its own lighter model (murcielago.py).
"""
import sys
from pathlib import Path
import bpy                                                        # first: mathutils comes with it
import numpy as np
sys.path.insert(0, str(Path(__file__).parent))
from pckit import *

L, W, MOVE = 4.705, 2.058, -.062                                  # MOVE puts the middle of the car at x = 0
FX, RX, FR, RR = 1.3025, -1.3625, .314, .329                      # axles and tyre radii
FRONT, REAR = (FX, FR, .8155, .245), (RX, RR, .8515, .335)        # hub x, y, z and tyre width
XY = lambda *p: curve(p)

# ── lower body. Lines from the middle to the side: bonnet, bonnet edge (behind the cabin: the rail beside the engine cover), lamp or rail, fender ──
NOSE = [[(2.425, .345, 0), (2.418, .348, .165), (2.372, .3725, .36), (2.268, .391, .555), (2.246, .396, .60), (2.224, .401, .645), (2.202, .407, .69)],      # front edge, a line just above it, and the shut line of the bonnet
    [(2.414, .376, 0), (2.407, .378, .165), (2.360, .394, .357), (2.253, .408, .553), (2.231, .413, .60), (2.209, .418, .647), (2.186, .424, .695)],
    [(2.234, .505, 0), (2.225, .504, .17), (2.190, .497, .365), (2.135, .492, .555), (2.112, .489, .61), (2.093, .486, .665), (2.074, .482, .727)]]
XS = [2.425, 2.414, 2.234, 2.08, 1.88, 1.68, 1.49, 1.30, 1.10, .90, .60, .25, -.10, -.35, -.53, -.61, -.80, -1.0, -1.2, -1.36, -1.52, -1.70, -1.84, -1.95, -2.032, -2.055]
I, J, K = len(XS) - 1, 6, 8
SKEW, NW = [0, .009, .044, .10, .122, .141, .160], {3: .92, 4: .62, 5: .30, 6: .08}
TAIL, TW = [0, 0, .004, .013, .017, -.010, -.070], {I - 3: .15, I - 2: .45, I - 1: .85, I: 1}
Y0 = XY((2.234, .505), (2.09, .571), (1.98, .622), (1.848, .677), (1.702, .718), (1.54, .772), (1.40, .802), (1.0, .82), (-1.4, .93), (-1.6, .923), (-1.733, .908), (-1.9, .900), (-2.055, .890))
Y3 = XY((2.135, .492), (1.98, .570), (1.83, .640), (1.62, .721), (1.418, .781), (1.2, .80), (-1.4, .94), (-1.6, .926), (-1.733, .912), (-1.9, .900), (-2.068, .882))
Z3 = XY((2.135, .555), (1.83, .481), (1.62, .418), (1.418, .361), (1.1, .36), (0, .38), (-1.0, .385), (-1.6, .398), (-2.068, .420))
YJ = XY((2.074, .482), (1.86, .585), (1.65, .677), (1.426, .742), (1.25, .762), (1.106, .766), (1.037, .761), (.883, .757), (.537, .773), (.281, .789), (-.02, .810), (-.295, .831), (-.541, .858), (-.83, .873), (-1.008, .878), (-1.2, .887), (-1.515, .888), (-1.7, .877), (-1.84, .861), (-1.92, .845), (-1.985, .821))
ZJ = XY((2.074, .727), (1.86, .770), (1.65, .812), (1.426, .835), (1.106, .820), (1.037, .815), (.5, .835), (0, .845), (-.45, .840), (-1.0, .835), (-1.515, .826), (-1.8, .823), (-1.985, .824))
Y4 = XY((-1.2, 1.0), (-1.4, .972), (-1.56, .953), (-1.75, .934), (-1.9, .911), (-1.99, .892), (-2.034, .881), (-2.072, .872))
Y5 = XY((-1.2, .955), (-1.4, .935), (-1.53, .925), (-1.7, .910), (-1.86, .890), (-1.96, .868), (-2.045, .847))
def btop(i, j):
    if i < 3: return NOSE[i][j]
    x = XS[i] - SKEW[j] * NW.get(i, 0) - TAIL[j] * TW.get(i, 0)
    if j == J: return x, YJ(x), ZJ(x)
    back_, z3 = np.clip((1.1 - x) / 2, 0, 1), Z3(x)
    if j < 4: q = [0, .36, .72, 1][j]; return x, Y0(x) + (Y3(x) - Y0(x)) * q ** 2.2, q * z3
    q = (j - 3) / 3; zz, yy = z3 + (ZJ(x) - z3) * q, Y3(x) + (YJ(x) - Y3(x)) * q + .016 * np.sin(np.pi * q)
    if x > -1.1: return x, yy, zz
    return (x, Y4(x), .467) if j == 4 else (x, Y5(x), .66)
SIDE = [(XY((2.07, .465), (1.85, .553), (1.7, .613), (1.55, .672), (1.3, .722), (1.1, .735), (.9, .732), (.45, .753), (0, .785), (-.3, .803), (-.62, .83), (-1, .850), (-1.36, .858), (-1.7, .848), (-1.9, .815), (-2.0, .785)),      # height and half width at each step down the side
        XY((2.07, .740), (1.85, .800), (1.7, .847), (1.55, .875), (1.3, .895), (1.1, .885), (.9, .880), (.45, .895), (0, .905), (-.3, .910), (-.62, .915), (-1, .920), (-1.36, .920), (-1.7, .905), (-1.9, .874), (-2.0, .851))),
    (XY((2.07, .440), (1.85, .500), (1.7, .520), (1.6, .545), (1.45, .630), (1.3, .675), (1.1, .660), (.9, .655), (.45, .665), (0, .690), (-.3, .705), (-.62, .735), (-1, .765), (-1.36, .775), (-1.7, .758), (-1.9, .718), (-2.0, .694)),
        XY((2.07, .752), (1.85, .842), (1.7, .905), (1.6, .922), (1.45, .928), (1.3, .936), (1.1, .930), (.9, .930), (.45, .945), (0, .950), (-.3, .952), (-.62, .962), (-1, .985), (-1.36, .990), (-1.7, .968), (-1.9, .910), (-2.01, .874))),
    (XY((2.07, .380), (1.85, .420), (1.6, .430), (1.3, .500), (.9, .480), (.45, .490), (0, .510), (-.3, .520), (-.62, .55), (-1, .64), (-1.36, .68), (-1.7, .62), (-1.9, .605), (-2.0, .60)),
        XY((2.07, .768), (1.94, .835), (1.85, .862), (1.7, .900), (1.6, .920), (1.3, .950), (.9, .928), (.45, .950), (0, .960), (-.3, .963), (-.62, .975), (-1, 1.008), (-1.36, 1.024), (-1.7, 1.004), (-1.9, .933), (-2.02, .884))),
    (XY((2.07, .320), (1.85, .330), (1.6, .350), (1.3, .350), (.94, .275), (.425, .302), (-.02, .333), (-.207, .348), (-.53, .372), (-.61, .390), (-1, .45), (-1.36, .50), (-1.7, .45), (-1.9, .50), (-2.05, .527)),
        XY((2.07, .763), (1.85, .862), (1.6, .908), (1.3, .925), (.94, .890), (.425, .918), (-.02, .930), (-.207, .934), (-.53, .950), (-.61, .965), (-1, 1.0), (-1.36, 1.020), (-1.7, 1.005), (-1.9, .944), (-2.05, .892))),
    (XY((2.07, .270), (1.85, .250), (1.3, .250), (.94, .205), (.4, .215), (0, .215), (-.3, .205), (-.53, .195), (-.61, .255), (-1, .320), (-1.7, .350), (-1.9, .370)),
        XY((2.07, .760), (1.85, .857), (1.6, .905), (1.3, .905), (.94, .872), (.4, .868), (0, .838), (-.3, .795), (-.53, .757), (-.61, .957), (-1, .982), (-1.36, 1.0), (-1.7, .985), (-1.9, .945), (-2.04, .900))),
    (XY((2.07, .210), (1.85, .178), (1.3, .175), (.94, .150), (.4, .155), (0, .163), (-.3, .170), (-.53, .172), (-.61, .172), (-1, .195), (-1.7, .240), (-1.9, .260)),
        XY((2.07, .755), (1.85, .850), (1.6, .905), (1.3, .895), (.94, .882), (.45, .918), (0, .952), (-.3, .975), (-.53, .990), (-.61, .980), (-1, .970), (-1.7, .950), (-1.9, .900), (-2.04, .870))),
    (XY((2.07, .115), (1.3, .115), (.94, .128), (.45, .138), (0, .146), (-.3, .152), (-.53, .156), (-1, .165), (-1.7, .180), (-2.04, .200)),
        XY((2.07, .745), (1.85, .845), (1.6, .885), (1.3, .880), (.94, .876), (.45, .911), (0, .944), (-.3, .966), (-.53, .982), (-1, .965), (-1.7, .940), (-1.9, .880), (-2.04, .840)))]
SIDE.insert(4, (lambda x: SIDE[3][0](x) - .013, lambda x: SIDE[3][1](x) - .003))      # a second line close by keeps the crease over the sills crisp
CHEEK = [(2.202, .407, .69), (2.180, .366, .702), (2.155, .325, .717), (2.128, .288, .733), (2.105, .255, .748), (2.100, .240, .750), (2.096, .220, .752), (2.090, .170, .750), (2.085, .115, .742)]      # outer edge of the mouth
LIP = XY((0, .310), (.165, .308), (.35, .333), (.5, .352), (.69, .375))
BACKX = [None, XY((0, -2.066), (.46, -2.082), (.70, -2.048), (.852, -1.996)), XY((0, -2.205), (.30, -2.188), (.40, -2.168), (.47, -2.152), (.68, -2.100), (.852, -2.022), (.874, -2.010)), XY((0, -2.172), (.40, -2.146), (.47, -2.136), (.68, -2.100), (.883, -2.026)),
    XY((0, -2.130), (.40, -2.120), (.68, -2.098), (.892, -2.050)), XY((0, -2.128), (.40, -2.118), (.68, -2.096), (.892, -2.050)), XY((0, -2.08), (.7, -2.06), (.90, -2.02)), XY((0, -2.0), (.90, -1.97)), XY((0, -1.9), (.87, -1.9))]
BACKY = [None, None, XY((0, .714), (.40, .722), (.47, .698), (.66, .696), (.852, .694)), XY((0, .60), (.87, .60)), XY((0, .470), (.4, .470), (.68, .50), (.892, .527)), XY((0, .458), (.4, .458), (.68, .487), (.892, .514)), XY((0, .37), (.9, .38)), XY((0, .27), (.9, .27)), XY((0, .19), (.9, .20))]
def bskirt(i, j, k):
    x, y, z = btop(i, j)
    if k == 0: return x, y, z
    if i == I:                                                    # the back: lid, lamps, mesh
        z = z * (1 + (j / J) ** 3 * [0, .034, .061, .071, .083, .085, .092, .078, .060][k]); return BACKX[k](z), y - .012 - .020 * (j / J) ** 6 if k == 1 else BACKY[k](z), z
    X = x + (0 if i > 2 else 0); s = (X, SIDE[k - 1][0](X), SIDE[k - 1][1](X))
    if i == 0 and j < J: d, h = [0, .004, .050, .130, .135, .137, .140, .150, .160][k], [0, 0, .010, .012, 0, 0, 0, 0, 0][k]; low = LIP(z); return x - d, [y, low, low + h, low + h, .27, .245, .22, .17, .115][k], z * (1 if k < 6 else 1.01)      # under the front edge the mouth steps back
    if i == 0: return CHEEK[k]
    if i == 1: a, b = np.array(CHEEK[k]), np.array(bskirt(2, j, k)); return tuple(a + (b - a) * .25)
    if i >= I - 2: q = TW[i]; return X - q * (k / 4 if k < 5 else 1) * .063, s[1], s[2]
    return s

# ── cabin and the panels beside the engine: a flat wedge ──
CX = [.462, .30, .10, -.17, -.42, -.64, -.88, -1.12, -1.36, -1.58, -1.80]
YC = XY((.462, 1.095), (.31, 1.124), (.148, 1.138), (0, 1.143), (-.264, 1.131), (-.6, 1.095), (-.9, 1.055), (-1.2, 1.01), (-1.6, .95))
CZ = [None, XY((.5, .20), (-1.6, .20)), XY((.5, .39), (-.6, .385), (-1.6, .398)), XY((.5, .467), (-1.6, .467)), XY((.403, .559), (.3, .570), (0, .580), (-.28, .577), (-.6, .583), (-.8, .587), (-1, .600), (-1.3, .640), (-1.56, .660), (-1.8, .660))]
CY = [YC, None, XY((.45, 1.076), (.3, 1.100), (.15, 1.115), (0, 1.121), (-.26, 1.112), (-.6, 1.080), (-.9, 1.046), (-1.2, 1.005), (-1.4, .976), (-1.6, .947), (-1.8, .918)),
    XY((.45, 1.067), (.3, 1.088), (0, 1.109), (-.26, 1.100), (-.6, 1.068), (-.9, 1.038), (-1.156, 1.006), (-1.305, .986), (-1.56, .953), (-1.8, .926)), XY((.42, 1.052), (.3, 1.063), (0, 1.085), (-.26, 1.080), (-.6, 1.045), (-.8, 1.019), (-1, .985), (-1.3, .945), (-1.56, .924), (-1.8, .898))]
FOOT = [None, .84, .46, .02, -.38, -.64, -.88, -1.12, -1.36, -1.57, -1.78]
SEAM = XY((0, -1.612), (.392, -1.612), (.402, -1.594), (.467, -1.560), (.66, -1.538), (.79, -1.520), (.83, -1.500))      # where cabin and rear body meet
SCREEN = XY((0, 1.468), (.18, 1.460), (.355, 1.435), (.54, 1.340), (.70, 1.215), (.775, 1.120), (.81, 1.075))      # foot of the windscreen
SFOOT = XY((0, .790), (.4, .788), (.6, .788), (.72, .784), (.81, .768))
def ctop(i, j):
    x = CX[i] + ([0, .002, .008, .013, -.055][j] if i == 0 else 0); z = CZ[j](x) if j else 0
    return x, (YC(x) * .75 + CY[2](x) * .25 if j == 1 else CY[j](x)), z
def cskirt(i, j, k):
    x, y, z = ctop(i, j); t = [0, .07, .35, .7, 1][k] + ([0, .25, .5, .75, 1][k] - [0, .07, .35, .7, 1][k]) * float(np.clip((-.55 - CX[i]) / .4, 0, 1))
    if i == len(CX) - 1 and j < 4: return x - .01 * k, y - .02 * k, z
    if i == 0 and j < 4: bz = [0, .22, .45, .64][j]; bx, by = SCREEN(bz), SFOOT(bz); b = .012
    elif i == 0: bx, by, bz = 1.075, .768, .806; b = .014
    else: bx = FOOT[i]; by, bz = YJ(bx), ZJ(bx) - .003; b = XY((1, .024), (0, .034), (-.6, .020), (-1, .012), (-1.6, .008))(bx)
    s = np.sin(np.pi * t); n = np.array([(bx - x) * (i == 0), bz - z]); n = n / max(np.hypot(*n), 1e-6); return x + (bx - x) * t + n[0] * b * s * .3, y + (by - y) * t + b * s * .8, z + (bz - z) * t + n[1] * b * s * .8

ARCHF = smooth_loop([(.925, -.1), (.925, -.1), (.928, .20), (.940, .352), (.958, .427), (.992, .505), (1.050, .570), (1.140, .628), (1.230, .655), (1.319, .661), (1.409, .646), (1.495, .603), (1.565, .536), (1.608, .465), (1.636, .394), (1.650, .305), (1.655, .172), (1.655, -.1), (1.655, -.1)], 4)
ARCHR = smooth_loop([(-1.782, -.1), (-1.782, -.1), (-1.775, .20), (-1.768, .330), (-1.745, .444), (-1.700, .540), (-1.640, .600), (-1.556, .650), (-1.442, .679), (-1.357, .681), (-1.243, .653), (-1.158, .603), (-1.087, .534), (-1.040, .460), (-1.013, .384), (-1.000, .299), (-.995, .165), (-.995, -.1), (-.995, -.1)], 4)
CORNER = [(-1.773, .309), (-1.84, .336), (-1.902, .368), (-1.970, .491), (-2.040, .524), (-2.163, .491), (-2.128, .350), (-2.045, .238), (-1.789, .184)]      # the black blade at the rear corner
def rims(b, depth=.11):                                            # wheel arches with a lip turned inwards
    for o in (ARCHF, ARCHR):
        h = b.cut(lambda P: np.maximum(sdf(o, P[:, 0], P[:, 1]), .55 - P[:, 2]), size=.03); E = b.rim(h); rest = b.T[~h]; have = {(int(t[(i + 1) % 3]), int(t[i])) for t in rest for i in range(3)}; b.drop(h); E = np.array([e for e in E if e in have])
        a, c = b.P[E[:, 0]], b.P[E[:, 1]]; k = len(a); q = np.arange(k); inn = np.array([0, 0, -depth]); b.add(Mesh(np.vstack([a, c, a + inn, c + inn]), None, np.vstack([np.c_[q, q + k, q + 2 * k], np.c_[q + k, q + 3 * k, q + 2 * k]]), "black"))


# ── small helpers of this car ──
sharp = lambda *p: [q for q in p for _ in (0, 1)]
def slab(pts, d, slot, holes=(), edge=None):                       # a plate: its outline (and holes) in space, and the way it is thick
    from mathutils.geometry import tessellate_polygon
    d = np.array(d, float); loops = [np.array(q, float) for q in (pts, *holes)]; n = unit(d); u = unit(np.cross(n, [0, 1, .01] if abs(n[1]) < .9 else [1, 0, 0])); v = np.cross(n, u); flat2 = [np.c_[q @ u, q @ v] for q in loops]; area = lambda p: (p[:, 0] * np.roll(p[:, 1], -1) - np.roll(p[:, 0], -1) * p[:, 1]).sum()
    loops = [q if (area(f) > 0) == (k == 0) else q[::-1] for k, (q, f) in enumerate(zip(loops, flat2))]; flat2 = [np.c_[q @ u, q @ v] for q in loops]; P = np.vstack(loops); T = np.array(tessellate_polygon([[(*q, 0) for q in f] for f in flat2])); F = np.vstack(flat2); t = F[T]
    e, f = t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]; s_ = e[:, 0] * f[:, 1] - e[:, 1] * f[:, 0]; T = np.where((s_ > 0)[:, None], T, T[:, ::-1]); m = Mesh(P + d, None, T, slot).add(Mesh(P, None, T[:, ::-1], slot))
    for q in loops:
        for a, b in zip(q, np.roll(q, -1, 0)): m.add(Mesh([a, b, b + d, a + d], None, [[0, 1, 2], [0, 2, 3]], edge or slot))
    return m
def sheet(pts, slot, to):                                          # a flat many-sided face, seen from the point `to`
    from mathutils.geometry import tessellate_polygon
    P = np.array(pts, float); n = np.zeros(3)
    for a, b in zip(P, np.roll(P, -1, 0)): n += np.cross(a, b)
    n = unit(n); u = unit(np.cross(n, [0, 1, .01] if abs(n[1]) < .9 else [1, 0, 0])); v = np.cross(n, u); return facing(flat(Mesh(P, None, tessellate_polygon([[(p @ u, p @ v, 0) for p in P]]), slot)), to)
def skin_(poly, z, thick, slot, size=.045):                        # a curved plate on the side: outline in the side view, z(x, y) its outer face
    from mathutils.geometry import tessellate_polygon
    p = np.array(poly, float); p = np.vstack([a + (b - a) * np.linspace(0, 1, max(2, int(np.hypot(*(b - a)) / size) + 1))[:-1, None] for a, b in zip(p, np.roll(p, -1, 0))]); q = Mesh(np.c_[p, 0 * p[:, 0]], None, tessellate_polygon([[(a, b, 0) for a, b in p]]), slot); q.refine(lambda P: 0 * P[:, 0], size, rounds=5)
    q.P[:, 2] = z(q.P[:, 0], q.P[:, 1]); q.N = q.normals(); q = q if q.N[:, 2].sum() > 0 else Mesh(q.P, -q.N, q.T[:, ::-1], q.S); a = np.c_[p, z(p[:, 0], p[:, 1])]; d = np.array([0, 0, -thick]); area = (p[:, 0] * np.roll(p[:, 1], -1) - np.roll(p[:, 0], -1) * p[:, 1]).sum(); out = Mesh().add(q)
    for u, v in zip(a, np.roll(a, -1, 0)): w = Mesh([u, v, v + d, u + d], None, [[0, 2, 1], [0, 3, 2]] if area > 0 else [[0, 1, 2], [0, 2, 3]], slot); out.add(w)
    return out.add(Mesh(q.P + d, -q.N, q.T[:, ::-1], slot))
def line(m, g, where, size, only, half=.0022, slot="dark"): band(m, lambda P: np.where(where(P), g(P), 1), half, slot, where, size, only)      # a shut line, refining only the skin where it runs

# ── outlines: side view (x, y), from above (x, z), from the back or front (z, y); a point given twice is a sharp corner ──
MOUTH = smooth_loop([(0, .306), (.165, .304), (.35, .329), (.5, .347), (.60, .361)] + sharp((.686, .378), (.753, .236), (.750, .05), (-.2, .05), (-.2, .306)), 4)
GRID = smooth_loop(sharp((.345, .325), (.50, .3445), (.60, .3575), (.681, .374), (.742, .246), (.700, .165), (.420, .165), (.335, .250)), 3)      # honeycomb at each side of the mouth
JAW = smooth_loop(sharp((2.20, .244), (2.093, .240), (1.940, .243), (1.854, .176), (1.60, .174), (1.60, .0), (2.20, .0)), 2)      # black below the bumper's corners
LAMP = smooth_loop(sharp((1.650, .812)) + [(1.735, .650)] + sharp((1.830, .481)) + [(2.00, .528)] + sharp((2.171, .572), (2.074, .727)) + [(1.86, .773)], 5)
MARK = [(1.611, .574), (1.707, .523), (1.658, .522)]
SLOT = smooth_loop(sharp((1.434, .846), (1.417, .846), (1.363, .674), (1.380, .674)), 3)      # narrow vent beside the bonnet
DOORF = XY((.276, .872), (.352, .880), (.442, .903), (.538, .949), (.62, 1.009), (.665, 1.069), (.702, 1.107), (.739, 1.113), (.80, 1.095))
DOORR = XY((.33, -.200), (.348, -.207), (.452, -.236), (.581, -.279), (.695, -.307), (.781, -.311), (.827, -.297), (.84, -.297))
SILL = XY((-.31, .366), (-.207, .356), (-.022, .341), (.425, .310), (.939, .283))
DLO = smooth_loop(sharp((-1.004, .879)) + [(-.83, .876), (-.541, .861), (-.295, .834), (-.02, .813), (.281, .792), (.537, .776), (.883, .760)] + sharp((1.040, .764)) + [(.901, .836), (.748, .893), (.595, .944), (.442, .990), (.289, 1.028), (.136, 1.055), (0, 1.069), (-.120, 1.073), (-.254, 1.070), (-.402, 1.061), (-.55, 1.046), (-.698, 1.026)] + sharp((-.792, 1.012)), 4)      # side windows
BPIL = lambda y, a, b: a + (b - a) * (y - .83) / .235              # a leaning line across the side windows: x at the sill and at the top
TAILL = smooth_loop(sharp((.452, .872)) + [(.60, .850), (.72, .830), (.790, .812), (.822, .795), (.845, .750)] + sharp((.856, .694), (.452, .696)), 4)
GRILL = smooth_loop(sharp((.445, .676), (.862, .674)) + [(.866, .60), (.860, .53)] + sharp((.822, .480), (.822, .40), (.445, .40)), 4)
MESHC = smooth_loop(sharp((0, .700), (.360, .690), (.380, .40), (-.2, .40), (-.2, .700)), 3)
HEEL = smooth_loop(sharp((-1.776, .309)) + [(-1.84, .338)] + sharp((-1.902, .370), (-1.970, .491), (-2.30, .491), (-2.30, 0), (-1.70, 0)), 3)      # black behind the rear wheel

def bodywork():
    b = shell(*cage(I, J, K, btop, bskirt), 2, "paint"); clean = Mesh(b.P, b.N, b.T, b.S, b.U)
    b.cut(lambda P: np.maximum(sdf(JAW, P[:, 0], P[:, 1]), .6 - P[:, 2]), "matte", size=.03)
    h = b.cut(front(MOUTH, 1.9), "black", size=.022); b.cut(front(GRID, 1.9), "grille", ["black"], size=.02)
    b.cut(lambda P: np.maximum.reduce([P[:, 0] + .36 + 1.0 * (.36 - P[:, 1]), -.612 - P[:, 0], P[:, 1] - .362, .178 - P[:, 1], P[:, 2] - .965, .7 - P[:, 2]]), "mesh", size=.02)      # mouth of the side intake
    fade = lambda v: (lambda t: t * t * (3 - 2 * t))(np.clip(v, 0, 1)); x, y, z = b.P.T; b.P[:, 2] -= np.where((z > .85) & (x < -.615), 0 * fade((x + .985) / .03) * fade((.402 - y) / .02) * fade((y - .165) / .02), 0); b.N = np.where((x < -.6)[:, None] & (x > -1.0)[:, None] & (y < .43)[:, None], b.normals(), b.N)
    b.cut(lambda P: np.maximum.reduce([P[:, 0] + .690, -.962 - .10 * np.clip(P[:, 1] - .2, 0, 1) - P[:, 0], P[:, 1] - .400 - .06 * (-.70 - P[:, 0]), .182 - P[:, 1], .6 - P[:, 2]]), "heel", ["paint"], size=.03)
    b.cut(lambda P: np.maximum(sdf(HEEL, P[:, 0], P[:, 1]), .6 - P[:, 2]), "heel", ["paint"], size=.03); b.drop(b.S == "heel")
    rims(b)
    # the back: black lid, lamps, honeycomb
    b.cut(lambda P: np.maximum(np.where(P[:, 0] < -2.02, P[:, 2] - .452 + .035 * np.clip((P[:, 1] - .872) / .02, 0, 1), P[:, 2] - Z3(P[:, 0])), P[:, 0] + 1.2), "deck", ["paint"], size=.025)
    b.cut(lambda P: np.maximum.reduce([P[:, 0] + 1.9, P[:, 1] - .694, P[:, 2] - np.where(P[:, 1] > .53, .866, .82)]), "black", size=.025)
    h = b.cut(back(TAILL, -1.9), "x", size=.018); cover = Mesh(); b.pocket(h, move(.030, 0, 0), "black", "deepred")
    for o, d in ((GRILL, .030), (MESHC, .055)): h = b.cut(back(o, -1.9), "x", size=.022); b.pocket(h, move(d, 0, 0), "black", "grille")
    # the front: lamps, markers, vents
    line(b, lambda P: sdf(LAMP, P[:, 0], P[:, 2]) - .001, lambda P: (P[:, 0] > 1.6) & (P[:, 1] > .44) & (P[:, 2] > .44), .02, ["paint"], .002, "black")
    pane = lambda x, z: np.maximum(sdf(LAMP, x, z), x - 2.030 - (.74 - z) * .53); b.cut(above(LAMP, .44), "black", size=.018)      # the lens ends short of the point; the rest is a black panel
    h = b.cut(lambda P: np.maximum(pane(P[:, 0], P[:, 2]), .44 - P[:, 1]), "lampbox", size=.016); cover.add(b.take(h)); cover.S[:] = "cover"
    def bowl(P, N): a_, d_ = np.array([1.838, .712]), np.array([.099, -.092]); q = P[:, [0, 2]] - a_; e_ = np.hypot(*(q - np.clip(q @ d_ / (d_ @ d_), 0, 1)[:, None] * d_).T); t = np.clip(1.5 - e_ / .085, 0, 1); t = .16 + .90 * t * t * (3 - 2 * t); return np.array([-.018, -.056, -.008]) * t[:, None]
    b.pocket(h, bowl, "black", "lampbox"); k = np.unique(b.T[b.S == "lampbox"]); b.N[k] = unit(b.N[k] * .3 + unit(np.array([.33, .93, .12])) * .7)      # shallow at the edge, deep round the projectors
    h = b.cut(lambda P: np.maximum(sdf(MARK, P[:, 0], P[:, 1]), .6 - P[:, 2]), "lens", size=.006)
    h = b.cut(above(SLOT, .6), "x", size=.012); b.pocket(h, move(0, -.012, 0), "black", "dark")
    skin = ["paint", "carbon", "deck"]                              # shut lines
    line(b, lambda P: P[:, 0] - DOORF(P[:, 1]), lambda P: (P[:, 2] > .7) & (P[:, 1] > .285) & (P[:, 1] < .775) & (abs(P[:, 0] - 1.0) < .16), .03, skin)
    line(b, lambda P: P[:, 0] - DOORR(P[:, 1]), lambda P: (P[:, 2] > .7) & (P[:, 1] > .350) & (abs(P[:, 0] + .26) < .10), .03, skin)
    line(b, lambda P: P[:, 1] - SILL(P[:, 0]), lambda P: (P[:, 2] > .7) & (P[:, 0] > -.29) & (P[:, 0] < .97), .03, skin)
    line(b, lambda P: P[:, 2] - Z3(P[:, 0]), lambda P: (P[:, 0] > 1.36) & (P[:, 0] < 1.84) & (P[:, 1] > .5), .025, skin)
    nose = XY((0, 2.232), (.15, 2.227), (.25, 2.215), (.35, 2.197), (.45, 2.173), (.56, 2.131)); line(b, lambda P: P[:, 0] - nose(P[:, 2]), lambda P: (P[:, 2] < .562) & (P[:, 0] > 2.0) & (P[:, 1] > .44), .025, skin)
    line(b, lambda P: P[:, 1] - XY((2.074, .479), (1.94, .489), (1.80, .503), (1.707, .516), (1.55, .519))(P[:, 0]), lambda P: (P[:, 2] > .72) & (P[:, 0] > 1.55) & (P[:, 0] < 2.074), .025, skin)
    line(b, lambda P: P[:, 1] - XY((-1.68, .529), (-1.80, .549), (-2.06, .599))(P[:, 0]), lambda P: (P[:, 2] > .856) & (P[:, 0] < -1.66), .025, skin)
    line(b, lambda P: P[:, 0] - SEAM(P[:, 2]) + .0022, lambda P: (P[:, 2] < .83) & (P[:, 1] > .85) & (P[:, 0] > -1.7), .03, skin)
    line(b, lambda P: P[:, 0] - SCREEN(P[:, 2]) - .009, lambda P: (P[:, 2] < .80) & (P[:, 0] > 1.05) & (P[:, 1] > .70), .03, skin, .003)      # rubber at the foot of the windscreen
    seam = lambda P: np.maximum.reduce([SEAM(P[:, 2]) - P[:, 0], P[:, 0] + 1.3, P[:, 2] - .815, .80 - P[:, 1]]); h = b.cut(seam, "x", size=.03); b.drop(h)
    c = b.mid(); b.drop((c[:, 0] > -1.31) & (c[:, 0] < SCREEN(c[:, 2]) - .05) & (c[:, 2] < ZJ(c[:, 0]) - .03) & (c[:, 1] > .72))      # open under the cabin and the engine cover
    c = b.mid(); b.drop((sdf(CORNER, c[:, 0], c[:, 1]) < -.002) & (c[:, 0] < -1.95) & (c[:, 2] > .80) & (b.S == "paint"))      # behind the corner blades
    return b.clean(), cover.clean(), clean

PILLAR = XY((.36, .535), (.403, .559), (.60, .628), (.85, .705), (1.00, .752), (1.106, .784), (1.2, .81))      # edge of the windscreen
HEAD = lambda z: .452 - .045 * np.minimum(np.asarray(z) / .55, 1) ** 2
LID, HINGE = [], .467
def lift(P):                                    # the shoulder scoops stand open: how far a point of the panel rises
    return np.clip((P[:, 2] - HINGE) / .36, 0, 1.05) * np.interp(P[:, 0], [-1.5, -1.0], [.068, .092])
def settle(m, d=.017):                          # roof and windscreen a little flatter across the middle, as five photos agree
    s = lambda t: (lambda t: t * t * (3 - 2 * t))(np.clip(t, 0, 1)); f = lambda x, z: -d * s((x + .50) / .75) * s((1.44 - x) / .55) * s((.62 - abs(z)) / .55); x, y, z = m.P.T; e = .004; k = (y > .7)
    gx, gz = (f(x + e, z) - f(x - e, z)) / (2 * e) * k, (f(x, z + e) - f(x, z - e)) / (2 * e) * k; m.P[:, 1] += f(x, z) * k; N = m.N - np.c_[gx, 0 * gx, gz] * m.N[:, 1:2]; m.N = N / np.linalg.norm(N, axis=1, keepdims=True)
def canopy():
    c = shell(*cage(len(CX) - 1, 4, 4, ctop, cskirt), 2, "paint"); settle(c); smooth = Mesh(c.P, c.N, c.T, c.S, c.U)
    h = c.cut(lambda P: P[:, 0] - SEAM(P[:, 2]), "x", size=.03); c.drop(h); smooth.drop(smooth.mid()[:, 0] < -1.6)
    c.cut(lambda P: np.maximum(P[:, 2] - CZ[2](P[:, 0]), P[:, 0] + .300 + .05 * np.clip(P[:, 2] / .39, 0, 1) ** 2), "deck", size=.03)      # black roof strip in front of the engine
    c.cut(lambda P: np.maximum(P[:, 2] - PILLAR(P[:, 0]), HEAD(P[:, 2]) - P[:, 0]), "glass", size=.028)
    c.cut(lambda P: np.maximum(sdf(DLO, P[:, 0], P[:, 1]), .42 - P[:, 2]), "glass", size=.022)
    c.cut(lambda P: np.maximum.reduce([P[:, 2] - PILLAR(P[:, 0]) + .024, HEAD(P[:, 2]) + .040 - P[:, 0], P[:, 0] - SCREEN(P[:, 2]) + .060]), "window", size=.028)      # clear, inside a black border
    pane = lambda P, d: np.maximum(sdf(DLO, P[:, 0], P[:, 1]) + d, .42 - P[:, 2])
    c.cut(lambda P: np.maximum(pane(P, .016), BPIL(P[:, 1], -.165, -.140) - P[:, 0]), "window", ["glass"], size=.022)
    c.cut(lambda P: np.maximum.reduce([pane(P, .016), P[:, 0] - BPIL(P[:, 1], -.325, -.262), BPIL(P[:, 1], -.545, -.416) - P[:, 0]]), "window", ["glass"], size=.022)
    c.cut(lambda P: np.maximum.reduce([pane(P, .010), P[:, 0] - BPIL(P[:, 1], -.605, -.470), BPIL(P[:, 1], -.735, -.590) - P[:, 0]]), "mesh", ["glass"], size=.022)
    c.cut(lambda P: np.maximum.reduce([pane(P, .004), P[:, 0] - BPIL(P[:, 1], -.765, -.620)]) - .008, "gone", ["glass"], size=.022)
    c.cut(lambda P: np.maximum(HINGE - P[:, 2], sdf(PANEL, P[:, 0], P[:, 1])), "lid", ["paint"], size=.022)
    line(c, lambda P: P[:, 0] - BPIL(P[:, 1], -.300, -.240), lambda P: (P[:, 2] > .40) & (P[:, 1] > .80), .025, ["glass"], .003, "steel2")
    line(c, lambda P: P[:, 2] - .531, lambda P: (P[:, 0] > -.285) & (P[:, 0] < .37) & (P[:, 1] > .95), .025, ["paint"])      # the door reaches into the roof
    line(c, lambda P: P[:, 0] + .286, lambda P: (P[:, 2] > .529) & (P[:, 1] > .95), .025, ["paint"])
    LINING[:] = [lining(c, lambda p: p[:, 0] > -.60)]
    mid = c.mid(); q = c.take(c.S == "lid"); q.S[:] = "paint"; q.P[:, 1] += lift(q.P); q.N = q.normals(); LID[:] = [q]
    h = (mid[:, 0] < -.60) & (mid[:, 2] < CZ[2](mid[:, 0]) - .001) | np.isin(c.S, ["gone", "lid"]); c.drop(h)      # open over the engine and at the shoulder
    c.add(q); return c.clean(), smooth
PANEL = [(-.655, 1.10), (-.792, 1.012), (-1.012, .868), (-1.02, .80), (-1.8, .80), (-1.8, 1.2), (-.655, 1.2)]

# ── cabin ──
LINING = []
DX, DY = -.10, -.005
def cabin(top):
    m = Mesh()
    for q in LINING: m.add(q)
    rim = path((1.40, 0), (1.385, .30), (1.29, .54), (1.15, .70), (1.00, .770), (.54, .790), (0, .800), (-.45, .795), (-.60, .78), n=4)
    m.add(tub(rim, lambda x: float(YJ(x)) - .012))
    m.add(facing(grid([[(x, float(YJ(x)) + dy, float(ZJ(x)) - dz) for dy, dz in ((-.03, .085), (.002, .010))] for x in (1.02, .9, .78, .64, .5, .38, .2, 0, -.2, -.4, -.6)], "trim"), (.4, 2, 0)))
    m.add(facing(grid([[(1.38, .17, z), (.5, .17, z), (-.60, .17, z)] for z in (0, .4, .76)], "dark"), (.4, 2, 0))); m.add(facing(grid([[(-.50 - .10 * t, .17 + ((1.055 if z < .5 else .86) - .17) * t, z) for t in (0, .5, 1)] for z in (0, .12, .24, .34, .46, .58, .78)], "trim"), (.6, .6, 0)))
    d = dash(SCREEN, (0, .08, .16, .24, .32, .40, .48, .56, .64, .72, .77), 1.02, .765); d.P[:, 0] = np.minimum(d.P[:, 0], SCREEN(d.P[:, 2]) - .04); m.add(d); m.add(box((-.10, .17, 0), (.97, .40, .085), "dash")); m.add(box((.93, .60, 0), (.945, .70, .11), "glass"))
    m.add(seat(DX, DY, .335, None)); return m

# ── the engine cover: slats and three six-sided panes that step down to the rear. a, b: upper corners of each slot; d, c: the lower ones; f, r: front and rear corners of each pane ──
GA = [(-.779, 1.064, .237), (-1.035, 1.011, .224), (-1.291, .960, .214)]
GB = [(-.895, 1.044, .386), (-1.173, 1.001, .388), (-1.460, .957, .390)]
GC = [(-.915, 1.022, .386), (-1.207, .978, .388), (-1.500, .932, .390)]
GD = [(-.825, 1.031, .219), (-1.071, .977, .203), (-1.330, .929, .195)]
GF = [(-.745, 1.034, .150), (-.955, .984, .133), (-1.200, .932, .122)]
GR = [(-.940, 1.018, .145), (-1.188, .966, .134), (-1.505, .924, .110)]
PANES = []                                      # the panes over the engine, clear on the player's car only
def engine():
    m, up = Mesh(), (-1.2, 6, 0); seam = [(-.596, 1.085, 0), (-.596, 1.084, .16), (-.590, 1.078, .384)]; lead = [(-.680, 1.070, 0), (-.690, 1.068, .175)]
    top = [[seam[0], seam[1], seam[2], GB[0], GA[0], lead[1], lead[0]]] + [[GD[i], GC[i], GB[i + 1], GA[i + 1], GR[i]] for i in (0, 1)] + [[GD[2], GC[2], (-1.612, .920, .398), (-1.612, .919, 0), (-1.505, .924, 0), GR[2]]]
    for q in top: m.add(slab(q, (0, -.012, 0), "deck"))
    for i in range(3):
        r = GR[i - 1] if i else lead[1]; m.add(sheet([r, GA[i], GD[i], GF[i]], "deck", (GF[i][0] - .3, GF[i][1] + .3, 0)))      # the bright faces beside each pane
        m.add(sheet([(r[0], r[1], 0), r, GF[i], (GF[i][0], GF[i][1], 0)], "dark", (-3, 1, 0)))
        a, b, c, d = map(np.array, (GA[i], GB[i], GC[i], GD[i])); deep = np.array([.09, -.012, 0]); m.add(sheet([a + deep, b + deep, c + deep, d + deep], "dark", (-3, 1.2, .3))); m.add(sheet([b, b + deep, c + deep, c], "dark", (-1, 1, 0))); m.add(sheet([a, d, d + deep, a + deep], "dark", (-1, 1, .8))); m.add(sheet([d, c, c + deep, d + deep], "deck", (0, 5, .3)))
        h = [(GF[i][0], GF[i][1], 0), GF[i], GD[i], GR[i], (GR[i][0], GR[i][1], 0)]; h = [np.array(p) - [0, .003, 0] for p in h]; mid = np.array([(h[0][0] + h[-1][0]) / 2, h[2][1], 0]); inn = [mid + (p - mid) * [.86, 1, .84] for p in h]
        m.add(facing(grid([[p, q] for p, q in zip(h, inn)], "black"), up)); PANES.append(sheet(inn, "window", up))
    m.add(facing(grid([[(x, float(CY[2](x)) + .004, float(CZ[2](x)) + .003), (x, .80, float(CZ[2](x)) + .003)] for x in np.linspace(-.60, -1.62, 10)], "black"), (-1.1, .9, 0)))      # walls and floor of the engine bay
    m.add(facing(grid([[(x, .80 - .06 * (x < -1.1), z) for z in (0, .2, .40)] for x in (-.60, -1.0, -1.62)], "dark"), up)); m.add(facing(grid([[(-.60, y, z) for y in (.78, 1.075)] for z in (0, .40)], "dark"), (-3, 1, 0)))
    m.add(outward(tube(path((-.82, .885, .075), (-1.1, .86, .080), (-1.40, .82, .085)), .055, "housing", 10))); m.add(box((-1.36, .80, 0), (-.80, .87, .035), "steel2"))      # intake pipes of the twelve
    for x in np.linspace(-.88, -1.34, 6): m.add(tube(path((x, .87 - .05 * (-.88 - x), .11), (x, .895 - .05 * (-.88 - x), .16), (x, .84, .21), n=3), .017, "steel2", 7))
    return m

S_ = [(.62, 1), (.12, 1), (0, .84), (0, .60), (.12, .47), (.38, .44), (.38, .22), (0, .22), (0, 0), (.50, 0), (.62, .15), (.62, .46), (.50, .60), (.24, .63), (.24, .78), (.62, .78)]
V_ = [(0, 1), (.25, 1), (.38, .36), (.55, 1), (.80, 1), (.50, 0), (.24, 0)]
WING = [XY((0, -1.985), (.46, -1.985), (.52, -1.970), (.58, -1.945), (.64, -1.921), (.70, -1.907), (.82, -1.903), (.86, -1.908), (.89, -1.928), (.905, -1.955)), XY((0, 1.060), (.30, 1.056), (.46, 1.051), (.58, 1.040), (.70, 1.021), (.76, 1.015), (.82, 1.008), (.86, 1.001), (.905, .998)),      # front edge x, y
    XY((0, -2.240), (.52, -2.240), (.58, -2.238), (.64, -2.227), (.70, -2.203), (.76, -2.170), (.81, -2.136), (.85, -2.085), (.88, -2.030), (.905, -1.975)), XY((0, 1.107), (.40, 1.102), (.46, 1.096), (.52, 1.086), (.58, 1.074), (.64, 1.063), (.70, 1.053), (.76, 1.043), (.82, 1.032), (.905, 1.014)), XY((0, 1.068), (.46, 1.062), (.58, 1.050), (.70, 1.028), (.82, 1.008), (.905, .994))]      # rear edge x, its upper and lower y
def extras(clean, roof):
    ray = finder(clean, roof); top = lambda x, z: ray((x, 3, max(z, .002)), (0, -1, 0))[1]; wall = lambda x, y: ray((x, y, 3), (0, 0, -1))[2]; m, fine, one = Mesh(), Mesh(), Mesh()
    m.add(cabin(top)); one.add(driver(DX, DY, -.335)); m.add(engine())
    for q in PANES: fine.add(q)
    # shoulder scoops: under the raised panel a black mouth that looks forwards, closed at the side
    lid = LID[0]; m.add(simplify(Mesh(lid.P - lid.N * .012, -lid.N, lid.T[:, ::-1], "black"), 260))
    E = lid.rim(np.ones(len(lid.T), bool)); a, bb = lid.P[[e[0] for e in E]], lid.P[[e[1] for e in E]]; k = len(E); q_ = np.arange(k); d = np.array([0, -.012, 0]); rim__ = Mesh(np.vstack([a, bb, a + d, bb + d]), None, np.vstack([np.c_[q_, q_ + k, q_ + 2 * k], np.c_[q_ + k, q_ + 3 * k, q_ + 2 * k]]), "paint"); keep = (a[:, 2] > HINGE + .004) | (bb[:, 2] > HINGE + .004); m.add(rim__.take(np.r_[keep, keep]))      # its thin edge
    low = finder(lid); under = lambda x, z: next((p[1] - .017 for p in (low((x, .80, z - e), (0, 1, 0)) for e in (.004, .012, .025, .04, .06, .09, .13)) if p is not None), .95)
    side_ = path((-1.024, .8345), (-1.20, .833), (-1.32, .826), (-1.375, .806), (-1.398, .765), (-1.400, .70), (-1.395, .60), (-1.39, .40), n=4); base = lambda x, z: float(YJ(x)) - .006 if z > .79 else .815
    g = grid([[(x, base(x, z), z + .003), (x, under(x, z - .004), z)] for x, z in side_], "deck"); m.add(facing(g, (-1.6, 1.0, 3))); q = Mesh(g.P - [.0, 0, .008], g.N, g.T, "dark"); m.add(facing(q, (-1.1, .95, .5)))
    m.add(facing(grid([[(x, float(YJ(x)) + .001, float(ZJ(x)) - .004), (x, .868, float(ZJ(x)) - .06), (x, .872, .47)] for x in np.linspace(-1.36, -1.56, 5)], "deck"), (-1.4, 3, .6)))      # the hollow behind it
    m.add(facing(grid([[(x, float(YJ(x)) + .001, float(ZJ(x)) - .003), (x, .835, float(ZJ(x)) - .05), (x, .83, .40)] for x in np.linspace(-.58, -1.40, 8)], "dark"), (-1, 3, .6)))
    m.add(facing(grid([[(-.62, .80, z), (-.62, y, z)] for z, y in ((.40, 1.05), (.47, 1.045), (.58, 1.02), (.70, .92), (.80, .84))], "dark"), (-3, 1, .6)))
    # splitter: a lip that rises in the middle, the black jaw above it, an arm at each side of the middle
    rim_ = [(2.362, .168, 0), (2.364, .170, .150), (2.408, .120, .300), (2.415, .118, .325), (2.345, .118, .460), (2.282, .117, .570), (2.206, .116, .664), (2.10, .115, .742), (2.0, .115, .802), (1.886, .115, .860), (1.68, .115, .890)]
    back_ = [(2.24, .172, 0), (2.24, .172, .150), (2.22, .168, .29), (2.21, .168, .33), (2.16, .166, .44), (2.12, .165, .54), (2.090, .170, .655), (2.040, .200, .752), (1.95, .215, .812), (1.86, .170, .848), (1.68, .170, .888)]
    r_, k_ = np.array(rim_), np.array(back_); t = np.array([0, .014, 0]); m.add(flat(facing(grid([[p - t, p - t * .3, p, p * .15 + q * .85 + [0, -.012, 0] * (np.arange(3) == 1), q] for p, q in zip(r_, k_)], "matte"), (3.2, 2, .5)), 35)); m.add(facing(grid([[p - t, p * [0, 0, 1] + [min(p[0], 1.9), p[1] - .014, 0]] for p in r_], "dark"), (2, -3, .3)))
    m.add(slab([(2.310, .310, .275), (2.385, .318, .245), (2.354, .176, .150), (2.346, .178, .172)], (-.07, 0, .012), "matte"))
    fx = lambda y, z: ray((4, y, z), (-1, 0, 0))[0]; tab = lambda pts, n=3: np.array([(max(x, fx(y, z) + e), y, z) for x, y, z, e in path(*pts, n=n)])
    out_, in_ = tab([(2.0, .246, .757, .0015), (2.0, .236, .747, .003), (2.099, .219, .720, .004), (2.108, .197, .693, .004), (2.121, .158, .667, .004)]), tab([(2.0, .284, .738, .0015), (2.0, .262, .729, .003), (2.090, .241, .707, .004), (2.094, .216, .678, .004), (2.108, .176, .650, .004)])
    q = [[o + [-.012, -.010, 0], o + [-.002, -.004, 0], o, o * .5 + i * .5 + [.004, .001, 0], i, i + [-.012, 0, -.001]] for o, i in zip(out_, in_)]; m.add(flat(facing(grid(q, "paint"), (4, 1.5, .5)), 50))      # the bumper's lower edge runs on into the mouth and folds down to the lip
    # headlamps: two projectors one behind the other in a grey housing, a small orange light
    for c, r in (((1.838, .590, .712), .041), ((1.937, .553, .620), .035)):
        c, look = np.array(c) + [.005, -.011, 0], unit(np.array([1, .22, .05])); _, right, over = frame(look); ring = lambda q, d: [c + d * look + q * r * (np.cos(t) * right + np.sin(t) * over) for t in np.linspace(0, 2 * np.pi, 28, endpoint=False)]
        m.add(outward(tube([c - look * .05, c + look * .002], r * .98, "black", 20))); m.add(facing(grid([ring(1.03, -.004), ring(1.03, .006), ring(.97, .009), ring(.76, .009), ring(.70, .002), ring(.66, -.012)], "steel", closed=True), c + 3 * look)); fine.add(facing(grid([ring(np.sin(u) * .68, .010 * np.cos(u) - .004) for u in (1.5, 1.0, .5, .05)], "lens", closed=True), c + 3 * look))
        for k in range(20): t = k * np.pi / 10; e, g = np.cos(t) * right + np.sin(t) * over, -np.sin(t) * right + np.cos(t) * over; fine.add(facing(Mesh([c + .0098 * look + r * a * e + w * g for a, w in ((.82, -.0014), (.93, -.0016), (.93, .0016), (.82, .0014))], None, [[0, 1, 2], [0, 2, 3]], "dark"), c + 3 * look))
    am = lambda u, v: (lambda x, z: np.array([x, top(x + .004, z + .002) - .0075, z]))(1.727 + .075 * v + .083 * u - .030 * u * v, .646 - .083 * u - .010 * v)      # the amber light behind the glass: rows of small ribs, rounded off at its lower corner
    m.add(facing(grid([[am(u, v * (1 - .45 * max(0, u - .6) ** 2 / .16)) for v in (0, .5, 1)] for u in np.linspace(0, 1, 7)], "amber"), (2.6, 2, .6)))
    for i in range(9):
        for j in range(3): u, v = (i + .5) / 9, (j + .5) / 3 * (1 - .45 * max(0, (i + .5) / 9 - .6) ** 2 / .16); fine.add(facing(Mesh([am(u + a, v + c) + [0, .003 + .003 * (c < 0), 0] for a, c in ((-.032, -.10), (.032, -.10), (.032, .10), (-.032, .10))], None, [[0, 1, 2], [0, 2, 3]], "ember"), (2.6, 2, .6)))
    # side trim: a black arrow whose rear half frames the intake
    zt = lambda x, y: .962 + .062 * np.clip((-.32 - x) / .7, 0, 1) - .035 * np.clip((.33 - y) / .17, 0, 1)
    outl = [(-1.006, .430), (-.70, .416), (-.311, .392), (-.421, .352), (-.500, .245), (-.578, .150), (-.75, .148), (-.985, .166), (-.978, .190), (-.735, .186), (-.707, .226), (-.660, .310), (-.655, .348), (-.700, .370), (-1.004, .413)]
    proud = lambda x, y: .003 + .011 * np.clip((.430 - .0547 * (x + 1.006) - y) / .035, 0, 1) * np.clip((x + 1.02) / .12, 0, 1); m.add(skin_(outl, lambda x, y: np.maximum(zt(x, y) + proud(x, y), [(lambda h: h[2] + .006 if h is not None else 0)(ray((a, b, 3), (0, 0, -1))) if -.77 < a < -.5 and b < .26 else 0 for a, b in zip(np.atleast_1d(x), np.atleast_1d(y))]), .034, "deck"))
    m.add(facing(grid([[(x, y, zt(x, y) + .013), (x - .038, y + dy, zt(x, y) - .012), (x - .060, y + 1.3 * dy, zt(x, y) - .024)] for x, y, dy in ((-.735, .186, .010), (-.707, .226, .004), (-.682, .270, 0), (-.660, .310, -.002), (-.655, .348, -.008), (-.700, .370, -.012))], "deck"), (-1.4, .3, 2)))      # its sloping inner edge
    for y in np.arange(.196, .400, .0125): m.add(facing(grid([[(x, y + .0045 * k, z + .0035 * (k == 1)) for k in (0, 1, 2)] for x, z in ((-.835 + .12 * (.3 - y) - .002, .874), (-.735, .944))], "matte"), (-1.4, .3, 1.6)))      # fine ribs behind it
    deep = lambda y: -.835 + .12 * (.3 - y); edge_ = lambda y: -.964 - .10 * max(y - .2, 0); ys = (.178, .22, .26, .30, .34, .38, .42)
    m.add(facing(grid([[(edge_(y) + (deep(y) - edge_(y)) * t, y, wall(edge_(y), y) - (wall(edge_(y), y) - .870) * (1.15 * t - .15 * t * t)) for t in (0, .06, .25, .5, .75, 1)] for y in ys], "paint"), (-.3, .3, 3))); m.add(facing(grid([[(deep(y), y, .870), (-.70, y, .960)] for y in ys], "matte"), (-1.4, .3, 1.6)))
    for y, s in ((.181, 1), (.408, -1)): m.add(facing(grid([[(-.975, y, z), (-.70, y, z)] for z in (.86, .955)], "dark"), (-.85, y + s, .9)))
    # sill edge, floor, wheel wells
    o = smooth_loop([(.94, .124, .870), (.45, .134, .905), (0, .142, .938), (-.3, .148, .960), (-.56, .150, .970), (-.98, .150, .955)], 3, False); m.add(blade(o, o - [0, .004, .12], .026, "deck"))
    m.add(prism([(2.0, 0), (1.95, .60), (1.70, .62), (.90, .62), (.88, .80), (-.95, .84), (-.97, .58), (-1.50, .58), (-1.50, 0)], lambda u, v, w: (u, .105 + w, v), "dark", .008)); m.add(facing(grid([[(x, y, z) for z in (0, .60)] for x, y in ((-1.48, .110), (-1.80, .19), (-1.80, .44))], "dark"), (-4, -.4, 0))); m.add(facing(grid([[(-1.795, y, z) for z in (.58, .93)] for y in (.185, .46)], "dark"), (-4, .3, .8)))
    for o, zz in ((ARCHF, (.89, .60)), (ARCHR, (.98, .60))):
        arc = [(u, v) for u, v in o if v > .16]; cx = np.mean([u for u, _ in arc]); m.add(facing(grid([[(u + .006 * np.sign(u - cx), v + .006 * (v > .4), z) for u, v in arc] for z in zz], "dark"), (cx, .3, .8))); m.add(facing(grid([[(cx, v * .5, zz[1]) for _, v in arc], [(u + .012 * np.sign(u - cx), v + .012 * (v > .4), zz[1] + .002) for u, v in arc]], "dark"), (cx, .3, 3)))
    # the back: number plate, latch, script, brake light, lamps
    m.add(rear(clean)); fine.add(REARFINE[0]); one.add(REARONE[0])
    # mirrors on long arms
    rows = []
    for z, back_x, front_x, y0, y1 in ((.795, .930, 1.045, .746, .775), (.835, .860, 1.010, .752, .800), (.870, .745, .965, .756, .838), (.895, .708, .935, .756, .854), (.950, .672, .880, .761, .866), (1.010, .636, .820, .768, .868), (1.065, .604, .755, .774, .863), (1.100, .588, .690, .780, .855)): rows.append([(back_x + (front_x - back_x) * u, y0 + (y1 - y0) * v, z) for u, v in ((0, .07), (0, .94), (.10, 1), (.55, .96), (.90, .72), (1, .60), (1, .10), (.90, -.13), (.45, -.06), (.08, 0))])
    m.add(flat(outward(grid(rows, "mirror", closed=True, caps=True)), 32)); m.add(facing(grid([[(r[0][0] - .002, r[0][1] + .006, r[0][2]), (r[1][0] - .002, r[1][1] - .007, r[1][2])] for r in rows[2:6] + [(np.array(rows[5]) * .36 + np.array(rows[6]) * .64).tolist()]], "steel"), (-3, .8, 1)))
    # wing
    rows = []
    for z in (0, .15, .30, .40, .46, .52, .58, .65, .71, .77, .82, .85, .875, .893, .905):
        x0, y0, x1, yt, yb = (float(f(z)) for f in WING); up = lambda u: y0 + .005 + (yt - y0 - .005) * u + .010 * u * (1 - u); dn = lambda u: y0 - .005 + (yb - y0 + .005) * u + .006 * u * (1 - u)
        rows.append([(x0 + (x1 - x0) * u, y, z) for u, y in [(0, y0)] + [(u, up(u)) for u in (.02, .15, .4, .7, .92)] + [(.985, up(1) - .001), (1, up(1) - .006), (1, dn(1) + .004), (.985, dn(1))] + [(u, dn(u)) for u in (.9, .6, .3, .02)]])
    m.add(flat(outward(grid(rows, "carbon", closed=True, caps=True)), 55))
    stand = [(-2.246, 1.088), (-2.238, 1.042), (-2.223, .975), (-2.203, .897), (-2.170, .842), (-2.138, .800), (-2.105, .800), (-2.050, .866), (-2.022, .905), (-2.034, .932), (-2.076, .985), (-2.096, 1.020), (-2.095, 1.062)]
    holes = [[(-2.212, 1.033), (-2.142, 1.021), (-2.117, .985), (-2.126, .966), (-2.186, .944)], [(-2.166, .910), (-2.088, .950), (-2.050, .915), (-2.062, .902)], [(-2.148, .867), (-2.088, .867), (-2.118, .826)]]
    m.add(slab([(x, y, .425) for x, y in stand], (0, 0, .018), "deck", [[(x, y, .425) for x, y in h] for h in holes]))
    m.P[:, 2] = np.maximum(m.P[:, 2], 0)
    # orange SV on both doors, the badge, letters above the side trim
    from mathutils.geometry import tessellate_polygon
    for d in (1, -1):
        at = 0
        for G, wide in ((S_, .74), (V_, .8)):
            p = np.array(G); t = np.array(tessellate_polygon([[(a, b, 0) for a, b in p]])); q = Mesh([(d * ((at + a + .22 * b) * .19 - .13) - .02, .40 + b * .19, d) for a, b in p], None, t, "orange"); at += wide
            q.refine(lambda P: 0 * P[:, 0], .035, rounds=5); q.P[:, 2] = [d * (wall(x, y) + .003) for x, y, _ in q.P]; q.N = q.normals(); one.add(q if q.N[:, 2].sum() * d > 0 else Mesh(q.P, -q.N, q.T[:, ::-1], q.S))
        P, T = lettering("LP670-4 SV", .2, .02, 2); P = (P - (P.max(0) + P.min(0)) / 2) / np.ptp(P, 0) * [.165, .018]; q = Mesh([(-.878 + d * u, .452 + .02 * d * u + v, 0) for u, v in P], None, T, "script"); q.P[:, 2] = [d * (wall(x, y) + .003) for x, y, _ in q.P]; q.N = q.normals(); one.add(q if q.N[:, 2].sum() * d > 0 else Mesh(q.P, -q.N, q.T[:, ::-1], q.S))
    shield = [(-.030, .028), (0, .034), (.030, .028), (.029, 0), (.018, -.022), (0, -.036), (-.018, -.022), (-.029, 0)]
    for k, slot, h in ((1, "gold", .0030), (.80, "black", .0045), (.36, "gold", .0060)): one.add(sheet([(2.150 - k * v, top(2.150 - k * v, abs(k * u)) + h, k * u) for u, v in shield], slot, (2.2, 5, 0)))
    w = lambda pts: [(x, z) for x, z in pts]
    one.add(wiper(top, w(path((1.400, .33), (1.392, .18), (1.360, -.02), n=4)), w(path((1.352, .24), (1.362, .05), (1.352, -.16), (1.310, -.36), (1.215, -.56), n=4))))
    return m, fine, one

NAME = "7430 8232 9330 9923 9317 8114 6920 5831 5044 4156 3062 1664 561 456 1251 2251 3556 4662 5463 6161/8342 7542 6750 6359 6863 7657 8447/9541 8753 8163 9061 9755/10941 10252 9764/10650 11642 12441 12646 11956 11364/12352 13243 14141 14245 13555 13263 13962 15156/17424 16636 15651 15260 15764 16861 17653 17844 17240 16346 15756/16861 18055 19052/20139 19146 18755 19062 19962 20853 21044 20139/21044 22140 23641 22748 22058 22263 23061 24156/26140 25339 24446 24157 24462 25259 26347 26939/26939 26153 25265 24674 24176 23471/25960 26955 27653/29722 28836 28049 27262/27949 28941 30039 30143 29353 28961 29163 30058 31052/31739 31050 30660 31161 32056/32028 32728/33639 32949 32362/33049 34141 35040 35144 34354 34162 34959 35953/37040 36350 35861 36362 38051/37129 37929"      # the pen strokes of "Lamborghini": across * 100 + down, about half a millimetre each
REARFINE, REARONE = [Mesh()], [Mesh()]
def rear(clean):
    ray = finder(clean); at = lambda y, z: ray((-4, y, max(abs(z), .002)), (1, 0, 0))[0]; m, fine, one = Mesh(), Mesh(), Mesh(); aft = (-6, .7, 0)
    # lamps: two round units, each a fine three-armed star of ribbed bars with dull lenses between; below them ten clear squares in a row
    foot_ = lambda z: .7205 + .006 * (z - .46) / .39; m.add(facing(grid([[(at(y, z) + dx, y, z) for y, dx in ((.697, .010), (.6975, .016), (foot_(z), .016), (foot_(z) + .0005, .006))] for z in np.linspace(.452, .848, 14)], "steel2"), aft)); quad = lambda q, slot: facing(Mesh(q, None, [[0, 1, 2], [0, 2, 3]], slot), aft)
    for z in np.linspace(.4555, .8445, 21)[1::2]:
        for w, y0, y1, dx, slot in ((.0184, .6985, -.0015, .013, "clear"), (.0125, .7025, -.0060, .010, "cell")): m.add(quad([(at(y, z + o) + dx, y, z + o) for y, o in ((y0, -w), (y0, w), (foot_(z + w) + y1, w), (foot_(z - w) + y1, -w))], slot))
    for z, y, R_, k_ in ((.580, .797, .074, 1), (.690, .789, .061, .86)):
        def spot(a, b, dx):
            r = np.hypot(a, b); 
            while r > .01 and sdf(TAILL, np.array([z + b]), np.array([y + a]))[0] > -.004: a, b, r = a * .97, b * .97, r * .97
            return at(y + a, z + b) + dx, y + a, z + b
        ring = lambda r, dx: [spot(r * np.sin(t), r * np.cos(t), dx) for t in np.linspace(0, 2 * np.pi, 32, endpoint=False)]; dz = .003 * (k_ < 1)
        fine.add(facing(grid([ring(R_ + .0009, .0245 - dz), ring(R_ - .0009, .0245 - dz)], "wine", closed=True), aft))
        for k in range(6):
            t = k * np.pi / 3; c, s_ = np.cos(t), np.sin(t); star = k % 2; part = lambda r0, r1, w0, w1, dx, slot: quad([spot((r * s_ + w * c) * k_, (r * c - w * s_) * k_, dx - dz) for r, w in ((r0, w0), (r1, w0), (r1, w1), (r0, w1))], slot)
            if not star: m.add(part(.014, .043, -.0085, .0085, .019, "deepred")); continue
            m.add(part(.004, .050, -.0075, .0075, .017, "tail"))
            for q in ((.004, .050, -.0075, -.0062), (.004, .050, .0062, .0075), (.0487, .050, -.0062, .0062), *((r, r + .0016, -.0045, .0045) for r in (.013, .021, .029, .037))): fine.add(part(*q, .0145, "tail2"))
    m.add(facing(Mesh([(at(.797 + .014 * np.sin(t), .800) + .024, .797 + .014 * np.sin(t), .800 + .014 * np.cos(t)) for t in np.linspace(0, 2 * np.pi, 10, endpoint=False)], None, [[0, i, i + 1] for i in range(1, 9)], "dot"), aft))
    m.add(facing(grid([[(at(.888, z) - .004 + dx, y, z) for dx, y in ((.004, .896), (-.003, .894), (-.004, .882), (.004, .880))] for z in np.linspace(0, .182, 6)], "tail2"), aft))      # third brake light
    m.add(slab([(at(.735, 0) - .004, .752, 0), (at(.735, .02) - .004, .752, .014), (-2.216, .714, .034), (-2.216, .714, 0)], (-.008, 0, 0), "black"))
    # number plate (the short one of the yellow car, 39 cm) and the maker's name, drawn as pen strokes
    p0, p1 = np.array([-2.186, .690, 0]), np.array([-2.208, .586, 0]); e = np.array([0, 0, 1.]); n = np.array([-.977, .214, 0]); up_ = unit(p0 - p1)
    m.add(slab([p0, p0 + .195 * e, p1 + .195 * e, p1], n * -.010, "black")); m.add(sheet([p0 + n * .002 - up_ * .0015, p0 + n * .002 + .1935 * e - up_ * .0015, p1 + n * .002 + .1935 * e + up_ * .0015, p1 + n * .002 + up_ * .0015], "white", aft))
    P, T = lettering("LP 670-4", 0, .02, 3); P = (P - (P.max(0) + P.min(0)) / 2) / np.ptp(P, 0) * [.340, .066]; c = (p0 + p1) / 2; one.add(facing(Mesh([c + n * .0035 + up_ * v + e * u for u, v in P], None, T, "matte"), aft))
    for pen in NAME.split("/"):
        q = np.array(pen.split(), int); q = np.c_[q // 100, q % 100] * [.000525, -.000525] + [-.0997, .0]; q[:, 1] += .831; d = np.gradient(q, axis=0)
        t = np.arange(0, len(q) - .99, .5 if len(q) > 2 else 1); i = np.minimum(t.astype(int), len(q) - 2); f = (t - i)[:, None]; g_ = (2 * f ** 3 - 3 * f ** 2 + 1) * q[i] + (f ** 3 - 2 * f ** 2 + f) * d[i] + (3 * f ** 2 - 2 * f ** 3) * q[i + 1] + (f ** 3 - f ** 2) * d[i + 1]
        d = unit(np.gradient(g_, axis=0)); w = np.c_[-d[:, 1], d[:, 0]] * .0015; one.add(facing(grid([[(at(b_, a_) - .003, b_, a_) for a_, b_ in (g + h, g - h)] for g, h in zip(g_, w)], "script"), aft))
    # bumper beam: a thin lip, under it a tall black face that falls forward to the tray; above it the honeycomb leans back to the lip
    turn = lambda pts, r: [tuple(p) for i, p in enumerate(np.array(pts, float)) if i in (0, len(pts) - 1)] if len(pts) < 3 else [tuple(pts[0])] + [tuple((1 - t) ** 2 * (np.array(q) + unit(np.array(p) - q) * r) + 2 * t * (1 - t) * np.array(q) + t * t * (np.array(q) + unit(np.array(n_) - q) * r)) for p, q, n_ in zip(pts, pts[1:], pts[2:]) for t in (0, .33, .67, 1)] + [tuple(pts[-1])]
    outer = [(-2.160, .484, .860), (-2.200, .480, .70), (-2.241, .477, .52), (-2.270, .474, .398)]; inner = turn([(-2.300, .482, .386), (-2.284, .471, .222), (-2.297, .533, .137), (-2.299, .534, 0)], .016)
    lowo = [(-2.060, .291, .850), (-2.110, .282, .62), (-2.153, .271, .398)]; lowi = [(-2.244, .347, .386), (-2.258, .344, .20), (-2.264, .343, 0)]
    lip = lambda pts, h=.011: m.add(facing(flat(grid([[(x + .022, y + .002, z), (x + .006, y + .004, z), (x, y, z), (x + .001, y - h * .6, z), (x + .008, y - h, z), (x + .026, y - h - .002, z)] for x, y, z in pts], "deck"), 50), (-6, .5, .3))); lip(outer); lip(inner); lip(lowo, .015); lip(lowi, .015)
    face = lambda pts, prof, slot, to: m.add(facing(flat(grid([[(x + (fx - x) * a, y + (fy - y) * b, z) for a, b in prof] for (x, y, z), (fx, fy) in pts], slot), 50), to)); foot = lambda z: (float(XY((.38, -2.02), (.86, -1.96))(z)), float(XY((.38, .286), (.86, .296))(z)))
    for pts in (outer, inner): face([(p, foot(p[2]) if p[2] > .39 else (-2.02, .30)) for p in pts], ((.03, .05), (.09, .19), (.22, .38), (.42, .58), (.66, .78)), "deck", (-6, .3, .3)); face([(p, foot(p[2]) if p[2] > .39 else (-2.02, .30)) for p in pts], ((.66, .78), (1, 1)), "dark", (-6, .3, .3))
    for pts in (lowo, lowi): face([((x + .02, y + .001, z), foot(z) if z > .39 else (-2.02, .30)) for x, y, z in pts], ((0, 0), (1, 1)), "matte", (-2.1, 4, .4)); face([((x + .02, y - .016, z), (-1.80, .150)) for x, y, z in pts], ((0, 0), (1, 1)), "dark", (-2.1, -4, .4))
    crease = lambda z: at(.585, z) + .022
    m.add(facing(grid([[(crease(z), .588, z), (x + .010, y + .0015, z)] for x, y, z in [(*[float(np.interp(z, [.398, .52, .70, .86], [q[k] for q in outer[::-1]])) for k in (0, 1)], z) for z in np.linspace(.398, .858, 10)]], "slope"), (-6, 1.5, .5)))
    zi = [p[2] for p in inner][::-1]; mid = [(*[float(np.interp(z, zi, [q[k] for q in inner[::-1]])) for k in (0, 1)], z) for z in sorted({0, .06, .12, .137, .16, .20, .222, .26, .32, .386})]
    for a, b, slot in ((0, .55, "slope"), (.55, 1, "deck")): m.add(facing(grid([[(crease(z) + (x + .010 - crease(z)) * t, .588 + (y + .0015 - .588) * t, z) for t in (a, b)] for x, y, z in mid], slot), (-6, 1.5, .1)))
    # tall fins that run up beside the lid, and the outer corners
    m.add(slab([(-2.110, .803, .418), (-2.139, .797, .418), (-2.232, .541, .384), (-2.308, .512, .382), (-2.306, .493, .382), (-2.292, .446, .382), (-2.270, .385, .382), (-2.249, .334, .383), (-2.230, .287, .384), (-2.200, .240, .386), (-2.02, .232, .386), (-1.96, .31, .386), (-2.090, .47, .386), (-2.090, .600, .392)], (0, 0, .020), "deck"))
    zf = lambda x, y: XY((-2.17, .866), (-2.10, .892), (-2.04, .915), (-1.97, .939), (-1.90, .956), (-1.773, .980))(x) - .035 * np.clip((.46 - y) / .28, 0, 1); m.add(skin_(CORNER, zf, .020, "deck"))
    edge_ = [(-2.022, .5155), (-2.040, .524), (-2.100, .508), (-2.140, .497), (-2.158, .4925)]; xc, xl, yl = crease(.846), -2.150, .4855; under_ = lambda x: .588 + (yl - .588) * float(np.clip((xc - x) / (xc - xl), 0, 1))
    m.add(facing(grid([[(x, under_(x) + dy * (x > -2.13), z + .026 * float(np.clip((x + 2.075) / .05, 0, 1))) for z, dy in ((.832, .001), (.846, .012))] + [(x, y - .001, float(zf(x, y)) - .016)] for x, y in ((float(np.interp(t, np.linspace(0, 1, 5), [q[0] for q in edge_])), float(np.interp(t, np.linspace(0, 1, 5), [q[1] for q in edge_]))) for t in np.linspace(0, 1, 13))], "tip"), (-2.4, 3, .5)))      # the body's painted tip runs down along the blade
    # one wide six-sided exhaust: a rounded frame that stands proud of the housing round it
    def hexa(x, o): q = turn([(.500 + o, 0, 0), (.500 + o, .128 + .45 * o, 0), (.438, .183 + 1.15 * o, 0), (.401 - o, .160 + .6 * o, 0), (.401 - o, 0, 0)], .018); return [(x - .28 * (y - .45) * (x < -2.2), y, z) for y, z, _ in q]
    m.add(facing(flat(grid([hexa(-2.12, .020), hexa(-2.262, .016), hexa(-2.284, .010)], "deck"), 35), (-5, .43, 0))); m.add(facing(flat(grid([hexa(-2.284, .010), hexa(-2.294, .008), hexa(-2.295, .001), hexa(-2.288, -.003)], "tip"), 35), (-5, .43, 0))); m.add(facing(flat(grid([hexa(-2.288, -.003), hexa(-2.12, -.010)], "housing"), 35), (-2.2, .43, 0))); m.add(sheet([(-2.125, y, z) for _, y, z in hexa(0, 0)], "dark", aft))
    for z in (.060,): fine.add(facing(tube([(-2.124, .428, z), (-2.168, .428, z)], .042, "housing", 14, caps=False), (-6, .43, z))); fine.add(facing(tube([(-2.13, .428, z), (-2.167, .428, z)], .038, "dark", 14, caps=False), (-2.17, .428, z)))
    REARFINE[0], REARONE[0] = fine, one; return m

def wheel(R, w, hi):                                               # about the hub, outer face towards +z: five pairs of slim spokes; the rear one is deep
    z = w / 2; lip, n = .2475, 56 if hi else 18; m = Mesh(); deep = .105 if w > .3 else .018
    m.add(lathe([(lip - .002, z - .016), (lip + .008, z - .007), (lip + .012, z - .002), (lip + .017, z - .005), (lip + .030, z), (R - .016, z - .010), (R - .003, z - .030), (R, z - .06), (R, -z + .05), (R - .01, -z + .012), (lip, -z)] if hi else [(lip, z - .008), (R - .03, z), (R, z - .03), (R, -z + .02), (lip, -z)], "tyre", n))
    m.add(lathe([(lip + .004, z - .012), (lip - .002, z - .006), (lip - .010, z - .008), (lip - .014, z - .020), (lip - .024, z - .030), (lip - .028, z - .070), (lip - .036, -z + .03)] if hi else [(lip + .002, z - .010), (lip - .016, z - .012), (lip - .03, z - .08)], "rim", n))
    m.add(lathe([(lip - .02, -z + .05), (.02, -z + .05)] if hi else [(lip - .01, z - .125), (.02, z - .125)], "dark", n // 2)); hub = z - .030 - deep
    st = ((.055, .017, .030, hub), (.080, .0140, .030, hub + .18 * (z - .020 - hub)), (.108, .0115, .028, hub + .34 * (z - .020 - hub)), (.155, .0100, .026, hub + .61 * (z - .020 - hub)), (.218, .0100, .022, hub + .93 * (z - .020 - hub)), (.2405, .0150, .020, z - .021)) if hi else ((.05, .020, .024, hub), (.236, .017, .016, z - .022))
    for k in range(5):
        for sg in (1, -1):
            rows = []; t = k * 2 * np.pi / 5 + np.pi / 2; c, s = np.cos(t), np.sin(t)
            for r, half, th, zz in st:
                off = sg * float(np.interp(r, [.05, .08, .108, .155, .218, .2405], [.030, .040, .042, .037, .029, .026])); sec = [(-1, -1), (-1, .5), (-.55, 1), (.55, 1), (1, .5), (1, -1)] if hi else [(-1, -1), (-.8, .75), (.8, .75), (1, -1)]; rows.append([(r * c - (off + a * half) * s, r * s + (off + a * half) * c, zz + b * th * .5) for a, b in sec])
            g = grid(rows, "rim", closed=True); g = g if (g.N[:, 2] * (g.P[:, 2] - np.interp(np.hypot(g.P[:, 0], g.P[:, 1]), [q[0] for q in st], [q[3] for q in st]))).sum() > 0 else Mesh(g.P, -g.N, g.T[:, ::-1], g.S); m.add(flat(g, 40))
    m.add(outward(tube([(0, 0, hub - .04), (0, 0, hub + .004), (0, 0, hub + .008)], [.080, .080, .074], "rim", 30 if hi else 8)))
    if hi:
        a = np.linspace(0, 2 * np.pi, 40, endpoint=False); lobe = lambda r: [(r * (1 + .09 * np.cos(5 * t)) * np.cos(t + .3), r * (1 + .09 * np.cos(5 * t)) * np.sin(t + .3)) for t in a]
        m.add(flat(outward(grid([[(x, y, zz) for x, y in lobe(r)] for r, zz in ((.046, hub), (.046, hub + .018), (.041, hub + .024), (.020, hub + .025))], "rim", closed=True, caps=True)), 50))
        shield = np.array([(-.017, .017), (0, .021), (.017, .017), (.016, 0), (.010, -.013), (0, -.021), (-.010, -.013), (-.016, 0)])
        for q, slot, h in ((1, "gold", .0265), (.78, "black", .0280)): m.add(sheet([(x * q, y * q, hub + h) for x, y in shield], slot, (0, 0, 5)))
        for k in range(5): t = k * 2 * np.pi / 5 + np.pi / 2 + np.pi / 5; m.add(outward(tube([(.057 * np.cos(t), .057 * np.sin(t), hub), (.057 * np.cos(t), .057 * np.sin(t), hub + .016)], [.010, .008], "nut", 6)))
        zb = min(z, hub + .070); m.add(brake(zb, .190, .112, 0)); 
        for q in range(30): t = q * 2 * np.pi / 30; r = .130 + .020 * (q % 3); m.add(sheet([(r * np.cos(t) + .0036 * np.cos(a), r * np.sin(t) + .0036 * np.sin(a), zb - .1032) for a in np.arange(6) * np.pi / 3], "dark", (0, 0, 5)))
        m.add(caliper(zb, .190, rear=w > .3))
    return m

MATS = {**PC_MATS, "paint": dict(c="#4B5158", r=.32, m=.62, paint=1, flake=1), "inner": dict(c="#4B5158", r=.32, m=.62, paint=1, flake=1), "orange": dict(c="#F2690D", r=.4, m=0, paint=1), "tip": dict(c="#3f444a", r=.6, m=.25), "rim": dict(c="#565b62", r=.30, m=.6), "caliper": dict(c="#F2690D", r=.35, m=.1),
    "deck": dict(c="#16181b", r=.42, m=.05), "gold": dict(c="#c9a24a", r=.3, m=.8), "tip": dict(c="#2b2d31", r=.42, m=.4), "amber": dict(c="#5a2c06", r=.3, m=.1), "housing": dict(c="#0f1113", r=.4, m=.2), "matte": dict(c="#101113", r=.85, m=0), "deepred": dict(c="#6d0a10", r=.16, m=.1), "script": dict(c="#d4d7db", r=.42, m=.35), "lampbox": dict(c="#2a2d31", r=.62, m=.1), "grille": dict(c="#23262a", r=.5, m=.3, mesh=1), "ember": dict(c="#d9780f", r=.25, m=.1), "clear": dict(c="#b4b9be", r=.2, m=.3), "cell": dict(c="#5c636a", r=.25, m=.5), "wine": dict(c="#3a0408", r=.2, m=0), "dot": dict(c="#1a0204", r=.95, m=0), "slope": dict(c="#08090a", r=.75, m=0, mesh=1), "gone": dict(c="#050506", r=.9, m=0)}

if __name__ == "__main__":
    glow = [[x + MOVE - .03, y, s * z, .13, .08] for x, y, z in ((-2.12, .795, .585), (-2.07, .786, .712)) for s in (1, -1)] + [[-2.08 + MOVE, .888, 0, .20, .04]]
    build("pc/murcielago", "Lamborghini Murcielago LP 670-4 SV for the PC version", dict(L=L, W=W, foot=.74, wsX=1.40 + MOVE, glow=glow, mats=MATS), bodywork, canopy, extras, wheel,
        front=FRONT, rear=REAR, hi=(21600, 4400), lo=(6400, 1100, 2600), move=MOVE, clear=True)
