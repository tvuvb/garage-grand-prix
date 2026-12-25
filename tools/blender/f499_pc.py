"""Ferrari 499P, for a detailed view: written to js/models/pc/f499.js.

Six photos of the car that won Le Mans in 2023 were lined up with each other (wheels, lamp corners, stickers, end plates), which gives the
position of each point in metres, to a centimetre or so. The curves below go through those points; the livery follows a model car.
"""
import sys
from pathlib import Path
import bpy                                                        # first: mathutils comes with it
import numpy as np
sys.path.insert(0, str(Path(__file__).parent))
from pckit import *

_split = Mesh.split
def split(s, marked, place):                                       # the kit's split, given only the triangles that change: many stripes make a big mesh
    if not marked: return
    n = len(s.P); key = np.array([a * n + b for a, b in marked]); hit = np.zeros(len(s.T), bool)
    for i in range(3): a, b = s.T[:, i], s.T[:, (i + 1) % 3]; hit |= np.isin(np.minimum(a, b) * n + np.maximum(a, b), key)
    T, S = s.T[~hit], s.S[~hit]; s.T, s.S = s.T[hit], s.S[hit]; _split(s, marked, place); s.T = np.vstack([T, s.T]); s.S = np.concatenate([S, s.S])
Mesh.split = split

L, W, MOVE = 5.06, 2.00, .020                                      # MOVE puts the middle of the car at x = 0
FX, RX, FR, RR = 1.574, -1.574, .352, .352                        # axles and tyre radii
FRONT, REAR = (FX, FR, .815, .290), (RX, RR, .797, .340)          # hub x, y, z and tyre width

# ── lower body: a low broad nose, tall wings, flat sides, and rear wings that stand over a low deck ──
XS = [2.495, 2.48, 2.42, 2.32, 2.2, 2.05, 1.9, 1.75, 1.6, 1.45, 1.3, 1.2, 1.1, .95, .7, .35, 0, -.3, -.55, -.75, -.95, -1.15, -1.4, -1.65, -1.9, -2.05, -2.2]
A = [0, .2, .38, .5, .58, .655, .72, .82, .92, 1]
NOSE = curve([(0, 0), (.2, .010), (.38, .040), (.5, .085), (.58, .125), (.655, .160), (.72, .195), (.82, .245), (.92, .325), (1, .425)])
NW = [1, .98, .90, .76, .60, .43, .29, .17, .08, 0]
HALF = curve([(2.5, .955), (2.05, .950), (1.9, .955), (1.55, .960), (1.2, .955), (1.0, .950), (.4, .955), (-.4, .950), (-.9, .945), (-1.5, .958), (-2.0, .950), (-2.2, .945)])
C = [(1.95, .613), (1.82, .640), (1.69, .658), (1.54, .667), (1.2, .660), (.9, .645), (.6, .625), (0, .598), (-.6, .55), (-1.2, .50), (-2.0, .47), (-2.2, .465)]
LINES = [curve(p) for p in (
    [(2.495, .312), (2.48, .362), (2.45, .396), (2.36, .455), (2.3, .487), (2.2, .535), (2.1, .575)] + C,
    [(2.485, .318), (2.47, .366), (2.435, .400), (2.34, .460), (2.2, .532), (2.1, .573)] + C,
    [(2.455, .345), (2.44, .388), (2.40, .445), (2.25, .512), (2.1, .568), (1.95, .610), (1.77, .638), (1.5, .655), (1.2, .658), (.6, .622), (0, .597), (-.6, .55), (-1.2, .50), (-2.0, .47), (-2.2, .465)],
    [(2.41, .356), (2.395, .398), (2.36, .450), (2.2, .522), (2.05, .575), (1.9, .612), (1.77, .635), (1.5, .650), (1.2, .655), (.9, .640), (.5, .615), (0, .595), (-.4, .57), (-.8, .52), (-1.2, .49), (-2.2, .465)],
    [(2.37, .370), (2.355, .412), (2.31, .462), (2.15, .537), (2.0, .590), (1.85, .638), (1.7, .663), (1.5, .674), (1.3, .670), (1.1, .655), (.8, .632), (.4, .610), (0, .593), (-.4, .568), (-.8, .52), (-1.1, .51), (-1.45, .53), (-1.8, .51), (-2.2, .475)],
    [(2.335, .385), (2.32, .425), (2.28, .472), (2.15, .547), (2.0, .613), (1.85, .665), (1.7, .700), (1.5, .717), (1.3, .705), (1.1, .660), (.9, .635), (.5, .610), (0, .592), (-.4, .566), (-.8, .535), (-1.1, .575), (-1.4, .635), (-1.7, .620), (-2.0, .560), (-2.2, .510)],
    [(2.30, .398), (2.285, .436), (2.24, .485), (2.1, .568), (1.95, .640), (1.8, .695), (1.6, .737), (1.45, .745), (1.3, .732), (1.15, .688), (1.0, .640), (.8, .622), (.4, .605), (0, .590), (-.4, .567), (-.7, .562), (-.95, .640), (-1.2, .725), (-1.45, .757), (-1.7, .725), (-2.0, .635), (-2.2, .565)],
    [(2.25, .420), (2.235, .454), (2.19, .500), (2.05, .582), (1.9, .658), (1.75, .718), (1.6, .755), (1.45, .768), (1.3, .755), (1.17, .712), (1.05, .655), (.9, .622), (.5, .603), (.2, .595), (0, .589), (-.4, .572), (-.68, .575), (-.93, .680), (-1.13, .752), (-1.45, .815), (-1.6, .802), (-1.77, .762), (-2.0, .683), (-2.2, .615)],
    [(2.17, .448), (2.155, .474), (2.1, .515), (2.0, .572), (1.85, .650), (1.7, .708), (1.55, .738), (1.4, .742), (1.25, .712), (1.14, .660), (1.05, .612), (.9, .592), (.5, .588), (.2, .585), (0, .582), (-.4, .563), (-.65, .560), (-.9, .650), (-1.13, .738), (-1.45, .806), (-1.6, .793), (-1.77, .755), (-2.0, .678), (-2.2, .612)],
    [(2.07, .478), (2.055, .497), (2.0, .530), (1.85, .597), (1.7, .650), (1.55, .678), (1.4, .678), (1.25, .640), (1.14, .580), (1.05, .545), (.9, .540), (.5, .545), (0, .545), (-.4, .525), (-.65, .510), (-.9, .580), (-1.15, .670), (-1.45, .735), (-1.7, .705), (-2.0, .630), (-2.2, .575)])]
DOWN = [0, .14, .36, .60, .82, 1]
LOW = curve([(2.1, .130), (1.1, .115), (0, .115), (-1.2, .13), (-1.95, .15), (-2.2, .17)])
def btop(i, j):
    a = A[j]; x = XS[i] - (NOSE(a) * NW[i] if i < 10 else 0); return x, float(LINES[j](x)), a * HALF(x)
def bskirt(i, j, k):
    x, y, z = btop(i, j); d = DOWN[k]; I, J = len(XS) - 1, len(A) - 1
    if i == I and j < J: return x + [0, .004, .03, .06, .08, .10][k], y + (.17 - y) * d, z
    if i == 0 and j < J: return x + [0, .006, .004, -.004, -.012, -.02][k], y + (.13 - y) * d, z
    return x + ([0, .006, .004, -.004, -.012, -.02][k] if i == 0 else 0), y + (LOW(x) - y) * d, z + [0, .016, .027, .028, .022, .010][k]

# ── canopy: a round cockpit that runs back into a narrow spine ──
CX = [.86, .68, .42, .12, -.18, -.48, -.80, -1.12, -1.52, -2.04]
CA = [0, .3, .6, .83, 1]
CHALF = curve([(.86, .325), (.5, .345), (.2, .345), (-.1, .335), (-.4, .300), (-.7, .250), (-1.0, .195), (-1.4, .13), (-2.04, .06)])
CY = curve([(.86, .972), (.7, 1.016), (.45, 1.050), (.2, 1.060), (0, 1.062), (-.25, 1.055), (-.5, 1.015), (-.75, .935), (-1.0, .845), (-1.3, .715), (-1.6, .59), (-2.04, .48)])
EDGE = curve([(.86, .022), (.5, .055), (.3, .075), (0, .085), (-.4, .095), (-.8, .085), (-1.3, .05), (-2.04, .01)])                # how far the roof falls towards its edge
ROUND = curve([(0, 0), (.3, .05), (.6, .21), (.83, .50), (1, 1)])
BASE = [curve([(0, 1.355), (.3, 1.340), (.6, 1.290), (.83, 1.215), (1, 1.12)]), curve([(0, .655), (1, .650)]), curve([(0, 0), (.3, .125), (.6, .245), (.83, .33), (1, .385)])]
FOOT = [1.12, .80, .43, .12, -.18, -.48, -.80, -1.12, -1.52, -2.04]
SIDEB = curve([(1.12, .385), (.9, .405), (.5, .435), (.1, .465), (-.2, .490), (-.5, .480), (-.9, .415), (-1.3, .315), (-1.6, .22), (-2.04, .12)])
SIDEY = curve([(1.12, .645), (.6, .615), (0, .587), (-.4, .562), (-.9, .515), (-1.3, .487), (-2.04, .460)])
def ctop(i, j): a = CA[j]; x = CX[i] - (.045 * a * a if i == 0 else 0); return x, CY(x) - ROUND(a) * EDGE(x), a * CHALF(x)
def cskirt(i, j, k):
    x, y, z = ctop(i, j); t = [0, .1, .4, .7, 1][k]; a = CA[j]; I = len(CX) - 1
    if i == I: return x - .012 * t, y + (.43 - y) * t, z * (1 + .03 * t)
    if i == 0 and j < len(CA) - 1: bx, by, bz = (f(a) for f in BASE); b = .030 + .010 * a
    else: bx = FOOT[i]; by, bz = SIDEY(bx), SIDEB(bx); b = curve([(1.12, .040), (.5, .040), (0, .035), (-.6, -.01), (-1.0, -.05), (-2.04, -.02)])(bx)
    s = np.sin(np.pi * t); n = np.array([(bx - x) * (i == 0), bz - z]); n = n / max(np.hypot(*n), 1e-6); return x + (bx - x) * t + n[0] * b * s * .5, y + (by - y) * t + b * s * .6, z + (bz - z) * t + n[1] * b * s

# ── outlines: side view (x, y), from above (x, z), from the front or back (z, y); a point given twice is a sharp corner ──
MOUTH = smooth_loop([(0, .303), (.18, .302), (.30, .296), (.375, .286), (.50, .300), (.62, .312), (.655, .300), (.668, .27), (.672, .05), (.672, .05), (-.672, .05), (-.672, .05), (-.668, .27), (-.655, .300), (-.62, .312), (-.50, .300), (-.375, .286), (-.30, .296), (-.18, .302)], 3)
SLOT = smooth_loop([(.420, .338), (.44, .345), (.55, .368), (.640, .383), (.655, .375), (.650, .350), (.62, .345), (.50, .326), (.44, .322)], 3)                # dark gap between the nose and the red lip under it
STRIP = [(.395, .386), (.62, .425), (.857, .466), (.945, .492), (.905, .462), (.842, .438), (.64, .392), (.44, .354), (.405, .362)]                      # the bright line over each lamp
LAMPX = curve([(.25, 2.190), (.294, 2.143), (.35, 2.110), (.42, 2.086), (.50, 2.066), (.6, 2.05)])                # where a lamp ends on the flank: x over y
LAMP = smooth_loop([(.690, .378), (.690, .378), (.76, .402), (.842, .428), (.900, .455), (.946, .488), (.99, .515), (1.03, .50), (1.03, .30), (.98, .255), (.892, .252), (.80, .250), (.722, .252), (.690, .272), (.682, .32)], 4)
WELLF = smooth_loop([(1.166, .0), (1.166, .0), (1.166, .21), (1.195, .354), (1.251, .493), (1.36, .620), (1.48, .685), (1.611, .698), (1.752, .663), (1.851, .571), (1.912, .446), (1.930, .32), (1.918, .19), (1.900, .0), (1.900, .0)], 5)
WELLR = smooth_loop([(-1.950, .0), (-1.950, .0), (-1.950, .18), (-1.930, .433), (-1.835, .600), (-1.70, .690), (-1.55, .715), (-1.40, .690), (-1.272, .611), (-1.195, .43), (-1.190, .18), (-1.200, .0), (-1.200, .0)], 5)
OPEN = smooth_loop([(1.215, .800), (1.225, .700), (1.32, .620), (1.50, .565), (1.72, .530), (1.92, .522), (2.036, .556), (2.036, .556), (2.010, .640), (1.88, .735), (1.70, .805), (1.50, .848), (1.32, .858), (1.24, .845)], 4)
SLIT = curve([(1.15, .915), (1.40, .918), (1.58, .912), (1.85, .885), (2.04, .850)])
VISTA = curve([(1.80, .17), (1.916, .206), (2.10, .235), (2.29, .235), (2.4, .235)])      # the body is black below this line at the front
LOWWIN = smooth_loop([(-.95, .10), (-.95, .10), (-.835, .315), (-.785, .335), (-.60, .345), (-.40, .350), (-.10, .345), (.13, .322), (.30, .270), (.46, .215), (.62, .16), (.62, .05), (.62, .05), (-.95, .05), (-.95, .05)], 4)
S1 = curve([(-1.30, .10), (-1.14, .244), (-.93, .40), (-.80, .540)]); S2 = curve([(-.86, .10), (-.695, .270), (-.60, .40), (-.500, .540)])      # yellow sash on the flank: its rear and front edge as x = f... over y
def line(pts): P = np.array(pts, float); return lambda q: np.interp(q, P[:, 0], P[:, 1])
def band(m, g, half, slot, where, size, only=None):              # as in the kit, but leaves the mesh alone where the line is not drawn
    for sg in (half, -half): m.cut(lambda P: np.where(where(P), g(P) + sg, 1.), size=size if sg > 0 else None)
    c = np.c_[m.mid(), np.zeros(len(m.T))]; h = (abs(g(c)) < half) & where(c); m.S[h & np.isin(m.S, only) if only else h] = slot
def wells(b, depth=.05, size=.03):                                 # wheel openings, flatter on top than a circle, with a lip turned inwards
    for poly in (WELLF, WELLR):
        h = b.cut(lambda P: np.maximum(side(poly)(P), .84 - P[:, 2]), size=size); E = b.rim(h); rest = b.T[~h]; have = {(int(t[(i + 1) % 3]), int(t[i])) for t in rest for i in range(3)}; b.drop(h); E = np.array([e for e in E if e in have])
        a, c = b.P[E[:, 0]], b.P[E[:, 1]]; k = len(a); q = np.arange(k); inn = np.array([0, 0, -depth]); b.add(Mesh(np.vstack([a, c, a + inn, c + inn]), None, np.vstack([np.c_[q, q + k, q + 2 * k], np.c_[q + k, q + 3 * k, q + 2 * k]]), "black"))
HX, HR = 2.115, .300                                               # the white disc on the bonnet
SASH_A, SASH_B = line([(0, -.62), (.52, -.66), (.80, -.76), (.98, -.86)]), line([(0, -.20), (.52, -.24), (.80, -.40), (.98, -.52)])      # the sash on the deck, over z
SIDEA, SIDEB_ = line([(.10, -1.25), (.244, -1.12), (.40, -.96), (.56, -.84), (.62, -.80)]), line([(.10, -.83), (.27, -.71), (.40, -.62), (.56, -.52), (.62, -.48)])      # and on the flank, over y
def sash(P, g=0.):                                                 # < 0 inside; the same edge seen from above and from the side
    t = np.clip((P[:, 1] - .52) / .05, 0, 1) * np.clip((1.0 - P[:, 2]) / .06, 0, 1); a, b = SASH_A(P[:, 2]) * t + SIDEA(P[:, 1]) * (1 - t), SASH_B(P[:, 2]) * t + SIDEB_(P[:, 1]) * (1 - t); return np.maximum(a - P[:, 0], P[:, 0] - b) + g

def bodywork():
    b = shell(*cage(len(XS) - 1, len(A) - 1, 5, btop, bskirt), 2, "paint"); clean = Mesh(b.P, b.N, b.T, b.S, b.U); top = lambda P: P[:, 1] > .30
    # livery: a yellow stripe and a white disc on the bonnet, a yellow sash over the middle, a yellow patch before the rear wheel
    b.cut(lambda P: np.maximum.reduce([abs(P[:, 2]) - .088, 1.60 - P[:, 0], .28 - P[:, 1]]), "yellow", size=.03); band(b, lambda P: P[:, 2] - .070, .004, "paint", lambda P: (P[:, 0] > 1.6) & (P[:, 1] > .30), .03, ["yellow"])
    disc = lambda r: lambda P: np.where(P[:, 1] > .30, np.hypot(P[:, 0] - HX, P[:, 2] * 1.0) - r, 9.)
    b.cut(disc(HR), "yellow", size=.022); b.cut(disc(HR - .022), "paint", size=.022); b.cut(disc(HR - .029), "white", size=.022)
    b.cut(lambda P: np.maximum(sash(P), .33 - P[:, 1]), "yellow", ["paint"], .03); band(b, lambda P: sash(P) + .045, .005, "paint", lambda P: (P[:, 0] > -.97) & (P[:, 1] > .33), .03, ["yellow"])
    b.cut(lambda P: np.maximum.reduce([P[:, 0] - (-.835 - .62 * (.375 - P[:, 1])), P[:, 1] - .375, -1.25 - P[:, 0], .6 - P[:, 2]]), "yellow", ["paint"], .025)
    b.cut(lambda P: np.maximum.reduce([P[:, 1] - VISTA(P[:, 0]), 1.7 - P[:, 0]]), "black", size=.025)
    b.cut(lambda P: np.maximum.reduce([.97 - P[:, 0] + .10 * np.clip(P[:, 1] - .2, 0, 1), P[:, 0] - 1.6, P[:, 1] - .235, .6 - P[:, 2]]), "black", size=.03)
    b.cut(lambda P: np.maximum(P[:, 1] - .150, 1.7 - P[:, 0] if 0 else abs(P[:, 0]) - 1.3), "black", size=.03)
    band(b, lambda P: P[:, 2] - SLIT(P[:, 0]), .0085, "dark", lambda P: (P[:, 0] > 1.2) & (P[:, 0] < 2.04) & (P[:, 1] > .5), .022)
    b.cut(lambda P: np.maximum.reduce([line([(0, 1.700), (.20, 1.700), (.235, 1.675), (.30, 1.45), (.40, 1.15)])(P[:, 2]) * 0 + P[:, 0] - line([(0, 1.700), (.20, 1.700), (.235, 1.675), (.30, 1.42), (.41, 1.12)])(P[:, 2]), 1.0 - P[:, 0], P[:, 2] - .41, .5 - P[:, 1]]), "jet", size=.025)      # black at the foot of the windscreen
    h = b.cut(lambda P: np.maximum.reduce([abs(P[:, 0] - 1.215 - .10 * (P[:, 2] - .42)) - .034, abs(P[:, 2] - .55) - .125, .5 - P[:, 1]]), "x", ["paint"], size=.018); b.pocket(h & (b.S == "x"), move(-.02, -.035, 0), "black", "mesh", soft=True)      # slot beside the windscreen
    h = b.cut(lambda P: np.maximum.reduce([abs(P[:, 0] - 1.765) - .075, abs(P[:, 2] - .40) - .055, .5 - P[:, 1]]), "x", ["paint"], size=.018) & (b.S == "x"); b.pocket(h, lambda P, N: np.c_[0 * P[:, 0], -.022 * np.clip((P[:, 0] - 1.69) / .10, .01, 1), 0 * P[:, 0]], "paint", "paint", soft=True)
    wells(b)
    h = b.cut(above(OPEN, .45), "x", size=.018); b.pocket(h, move(0, -.022, 0), "paint", "gone"); b.drop(b.S == "gone")            # the tyre and its cover show through
    h = b.cut(front(SLOT, 2.1), "x", size=.018); b.pocket(h, move(-.10, .012, 0), "dark", "dark")
    b.cut(lambda P: np.where(P[:, 0] > 1.9, sdf(STRIP, P[:, 2], P[:, 1]), 9.), "strip", size=.016)
    lamp = lambda P: np.where(P[:, 0] > 1.93, np.maximum(sdf(LAMP, P[:, 2], P[:, 1]), LAMPX(P[:, 1]) - P[:, 0]), 9.); band(b, lambda P: lamp(P) - .004, .0040, "dark", lambda P: P[:, 0] > 1.9, .018, ["paint", "strip", "black"])
    h = b.cut(lamp, "lampbox", size=.018); cover = b.take(h); cover.S[:] = "cover"; b.pocket(h, move(-.040, 0, -.012), "black", "dark")
    h = b.cut(front(MOUTH, 1.9), "x", size=.03); b.pocket(h, move(-.36, .0, 0), "dark", "dark")
    h = b.cut(lambda P: np.maximum(side(LOWWIN)(P), .6 - P[:, 2]), "x", size=.025) & (b.S == "x"); b.pocket(h, move(0, .01, -.16), "black", "carbon", soft=True)      # the opening low in the flank
    for x in (-.94, .98): band(b, lambda P: P[:, 0] - x - .04 * np.sin(6 * P[:, 1]), .0014, "seam", lambda P: (P[:, 2] > .5) & (P[:, 1] > (.40 if x < 0 else .16)), .03, ["paint", "yellow"])
    c = b.mid(); b.drop((c[:, 0] > -.50) & (c[:, 0] < SCREEN(c[:, 2]) - .06) & (c[:, 2] < SIDEB(c[:, 0]) - .05) & (c[:, 1] > .5))      # open under the glass
    return b.clean(), cover, clean

SCREEN = curve([(0, 1.355), (.125, 1.34), (.245, 1.29), (.33, 1.215), (.385, 1.12)])                # foot of the windscreen
HEAD = line([(0, .868), (.1, .866), (.2, .853), (.29, .833), (.34, .80), (.40, .74)])                # top edge of the band above the windscreen
PILLAR = curve([(.70, .30), (.80, .318), (.90, .345), (.99, .355), (1.10, .358), (1.3, .36)])
BLACK = smooth_loop([(-.137, .770), (-.137, .770), (-.110, .825), (-.050, .890), (.02, .940), (.10, .957), (.35, .962), (.60, .955), (.80, .950), (1.2, .94), (1.2, .94), (1.2, .5), (1.2, .5), (.95, .640), (.60, .632), (.20, .632), (.06, .640), (-.04, .680), (-.09, .716)], 5)
DOOR = smooth_loop([(.02, .775), (.045, .860), (.09, .905), (.20, .922), (.42, .925), (.525, .915), (.560, .86), (.580, .75), (.575, .69), (.55, .672), (.30, .668), (.10, .675), (.045, .70)], 4)
RED = curve([(.2, .55), (-.10, .24), (-.35, .205), (-.65, .185), (-1.0, .165), (-1.3, .145), (-1.6, .12), (-2.04, .09)])          # the carbon spine: half width, over x
CSA, CSB = line([(.55, -.36), (.60, -.32), (.75, -.12), (.85, .02), (.95, .13), (1.03, .20), (1.10, .24)]), line([(.55, -.10), (.60, -.06), (.70, .08), (.75, .12), (.85, .22), (.94, .31), (1.03, .45), (1.10, .50)])      # the sash on the cabin, over y
def canopy():
    c = shell(*cage(len(CX) - 1, len(CA) - 1, 4, ctop, cskirt), 2, "paint"); smooth = Mesh(c.P, c.N, c.T, c.S, c.U)
    cs = lambda P: np.maximum(CSA(P[:, 1]) - P[:, 0], P[:, 0] - CSB(P[:, 1])); c.cut(cs, "yellow", size=.028); band(c, lambda P: cs(P) + .032, .005, "paint", lambda P: P[:, 0] > CSA(P[:, 1]) + .08, .028, ["yellow"])
    c.cut(lambda P: np.maximum(P[:, 2] - RED(P[:, 0]), P[:, 0] - .02), "carbon", size=.028)
    c.cut(lambda P: np.maximum(sdf(BLACK, P[:, 0], P[:, 1]), .20 - P[:, 2]), "jet", size=.025)
    c.cut(lambda P: HEAD(P[:, 2]) - P[:, 0], "jet", size=.025)
    c.cut(lambda P: np.maximum.reduce([HEAD(P[:, 2]) + .004 - P[:, 0], P[:, 0] - HEAD(P[:, 2]) - .105, P[:, 2] - .345]), "yellow", ["jet"], .025)
    c.cut(lambda P: np.maximum.reduce([P[:, 2] - PILLAR(P[:, 0]), HEAD(P[:, 2]) + .108 - P[:, 0], P[:, 0] - SCREEN(P[:, 2]) + .028]), "window", size=.03)
    c.cut(lambda P: np.maximum(sdf(DOOR, P[:, 0], P[:, 1]), .25 - P[:, 2]), "window", size=.022)
    c.cut(lambda P: np.maximum(np.hypot(P[:, 0] + .29, P[:, 1] - .775) - .040, .2 - P[:, 2]), "dark", size=.016); band(c, lambda P: np.hypot(P[:, 0] + .29, P[:, 1] - .775) - .040, .005, "steel2", lambda P: (P[:, 2] > .2) & (abs(P[:, 0] + .29) < .06), .016)
    band(c, lambda P: P[:, 0] - line([(.60, .66), (.72, .665), (.84, .640), (.96, .60)])(P[:, 1]), .002, "dark", lambda P: (P[:, 2] > .28) & (P[:, 1] > .62) & (P[:, 1] < .955), .03, ["jet"])
    LINING[:] = [lining(c, lambda p: p[:, 0] > -.42)]
    return c.clean(), smooth

# ── cabin, seen through the glass of the player's car; the driver sits left of the middle ──
LINING = []; DY, SEAT = -.105, .19
def cabin(top):
    m = Mesh()
    for q in LINING: m.add(q)
    rim = path((1.28, 0), (1.26, .12), (1.21, .23), (1.12, .31), (1.0, .345), (.6, .385), (.2, .41), (-.1, .42), (-.38, .40), n=4)
    m.add(tub(rim, lambda x: float(SIDEY(x)) + .005)); m.add(facing(grid([[(x, float(SIDEY(x)) + dy, float(SIDEB(x)) - dz) for dy, dz in ((-.03, .075), (.012, .012))] for x in (1.0, .8, .6, .4, .2, 0, -.2, -.36)], "trim"), (.4, 2, 0)))
    m.add(facing(grid([[(1.30, .15, z), (.5, .15, z), (-.40, .15, z)] for z in (0, .2, .42)], "dark"), (.4, 2, 0))); m.add(facing(grid([[(-.36 - .05 * t, .15 + (top(-.42, z) - .035 - .15) * t, z) for t in (0, .5, 1)] for z in (0, .1, .2, .28, .36)], "trim"), (.6, .6, 0)))
    m.add(dash(SCREEN, (0, .08, .16, .24, .32, .38), 1.0, .635)); m.add(box((-.05, .15, 0), (.95, .34, .035), "dash"))
    q = seat(0, DY, SEAT, "red"); q.P[:, 2] = np.clip(q.P[:, 2], .02, .42); m.add(q)
    low = lambda pts: [(x, min(y, float(top(x, z)) - .030), z) for x, y, z in pts]; m.add(tube(low(path((1.0, .70, .43), (.80, .85, .36), (.5, .95, .29), (.1, .97, .28), (-.25, .93, .25))), .013, "cage", 8)); m.add(tube(low(path((-.30, .20, .36), (-.30, .60, .36), (-.30, .82, .28), (-.30, .93, .16), (-.30, .95, 0))), .015, "cage", 8))
    return m, driver(0, DY, -SEAT, "red").add(wiper(top, path((1.352, .01), (1.30, .012), (1.22, .02)), path((1.340, .035), (1.24, .030), (1.10, .025), (.98, .02))))

# ── lettering: every point is thrown onto the car along `way`, then lifted a little. at: the middle of the word ──
def words(m, hit, text, slot, at, right, up, h, wide=1., way=None, shear=0, bold=.02, lift=.006, size=.022):
    P, T = lettering(text, shear, bold, 2 if h < .05 else 4) if isinstance(text, str) else text; lo, hi = P.min(0), P.max(0); P = (P - (lo + hi) / 2) / (.70 if isinstance(text, str) else 1); at, right, up = np.array(at, float), unit(np.array([right], float))[0], unit(np.array([up], float))[0]
    q = Mesh(at + (P[:, :1] * wide) * h * right + P[:, 1:] * h * up, None, T, slot); 
    if way is not None:
        way = unit(np.array([way], float))[0]; q.refine(lambda P: 0 * P[:, 0], size, rounds=5); far = [hit(p - way * .6, way) for p in q.P]; good = [i for i, f in enumerate(far) if f is not None]
        if not good: print("missed the car:", text, at); return
        G = q.P[good]; depth = np.array([np.dot(np.array(far[g]) - q.P[g], way) for g in good])
        far = [p + way * (depth[((G - p) ** 2).sum(1).argmin()] - lift) for p in q.P]
        q.P = np.array(far)
    q.N = q.normals(); m.add(q if (q.N @ np.cross(right, up)).sum() > 0 else Mesh(q.P, -q.N, q.T[:, ::-1], q.S))
horse = lambda k: (np.array([(-.40, .55), (.40, .55), (.44, .10), (.30, -.30), (0, -.58), (-.30, -.30), (-.44, .10)], float) * k, np.array([(0, 5, 6), (0, 4, 5), (0, 1, 4), (1, 3, 4), (1, 2, 3)]))
# a small horse on its hind legs, drawn as strokes
HORSE = [[(-.10, -.40), (-.16, -.24), (-.06, -.10), (-.02, .06), (.10, .20), (.16, .30)], [(.02, -.40), (.06, -.26), (-.02, -.12)], [(.10, .16), (.22, .10), (.20, .00)], [(.08, .10), (.20, -.02), (.14, -.10)], [(.16, .30), (.25, .25), (.27, .21)], [(-.06, -.08), (-.22, .02), (-.20, .20), (-.28, .28)], [(.06, .24), (-.02, .16), (-.06, .06)]]
def shield(m, hit, at, right, up, h, way):
    words(m, hit, horse(1.06), "ink", at, right, up, h, 1, way, lift=.0030, size=.03); words(m, hit, horse(1), "yellow", at, right, up, h, 1, way, lift=.0045, size=.03); r, u = unit(np.array([right], float))[0], unit(np.array([up], float))[0]
    for s in HORSE:
        for a, b in zip(s, s[1:]):
            a, b = np.array(a), np.array(b); d = (b - a) / np.hypot(*(b - a)); n = np.array([-d[1], d[0]]) * .040; q = np.array([a - n - d * .02, b - n + d * .02, b + n + d * .02, a + n - d * .02]); c = q.mean(0); words(m, hit, (q - c, np.array([(0, 1, 2), (0, 2, 3)])), "ink", np.array(at) + r * c[0] * h + u * c[1] * h, right, up, h, 1, way, lift=.0060, size=.05)

# ── parts bolted on ──
def extras(clean, roof):
    ray = finder(clean, roof, flipz(clean), flipz(roof)); body = finder(clean); top = lambda x, z: ray((x, 3, max(abs(z), .002)), (0, -1, 0))[1]; low = lambda x, z: body((x, 3, max(z, .002)), (0, -1, 0))[1]; m, fine, one = Mesh(), Mesh(), Mesh()
    # splitter: a wide plate whose front edge waves, high in the middle, and falls to its corners
    e = path((2.548, .172, 0), (2.543, .172, .15), (2.525, .168, .30), (2.505, .150, .48), (2.480, .124, .66), (2.445, .098, .84), (2.408, .080, .955), n=5); r_ = path((2.0, .150, 0), (2.0, .150, .2), (2.0, .148, .4), (1.99, .142, .6), (1.95, .125, .8), (1.86, .108, .90), (1.850, .104, .962), n=5)
    m.add(up(grid(np.stack([r_ + (e - r_) * t + [0, .012 * np.sin(np.pi * t), 0] for t in np.linspace(0, 1, 7)], 1), "carbon"))); m.add(facing(grid(np.stack([e, e + [.004, -.006, 0], e + [-.004, -.014, 0]], 1), "black"), (9, 0, 0))); m.add(facing(grid(np.stack([e + [-.004, -.014, 0], r_ + [0, -.030, 0]], 1), "carbon"), (2, -9, 0)))
    m.add(facing(grid([[p + [0, d, .0015] for p in (r_[-1] + (e[-1] - r_[-1]) * t for t in np.linspace(0, 1, 5))] for d in (.012, -.014)], "black"), (2, 0, 9)))
    for k, s in ((0, "white"), ): one.add(up(grid([[(x, .1735 + .012 * np.sin(np.pi * (x - 2.0) / .548) + .001, z) for x in (2.430, 2.49, 2.545)] for z in (-.024, 0, .024)], s)))
    for d, s in ((1, "green"), (-1, "red")): one.add(up(grid([[(x, .1735 + .012 * np.sin(np.pi * (x - 2.0) / .548) + .001, z * d) for x in (2.430, 2.49, 2.543)] for z in (.024, .072)], s)))
    for z, x in ((.100, 2.40), (.235, 2.36), (.52, 2.26)): m.add(box((x - .22, .15, z), (x, .315, z + .008), "carbon"))
    m.add(tube([(2.445, .312, .100), (2.452, .250, .100), (2.450, .200, .100), (2.430, .192, .100)], .006, "steel2", 6)); m.add(box((2.05, .165, 0), (2.10, .33, .66), "dark"))
    # floor and its edge
    m.add(prism([(1.22, 0), (1.22, .955), (.3, .962), (-.5, .962), (-1.20, .950), (-1.22, 0)], lambda u, v, w: (u, .072 + w, v), "carbon", .030))
    m.add(box((-.42, .12, .80), (-.05, .30, .84), "black")); m.add(outward(prism([(-.93, .14), (-.78, .14), (-.76, .30), (-.80, .31)], lambda u, v, w: (u, v, .945 + w), "black", .010)))
    for x in (-.72, -.58): m.add(outward(prism([(x, .11), (x + .03, .11), (x + .10, .33), (x + .07, .33)], lambda u, v, w: (u, v, .90 + w), "carbon", .008)))
    # covers over the front wheels: they rise from the tip of each opening and end above the axle
    zz = np.linspace(0, 1, 9); O = np.array(OPEN); lo = lambda x: float(O[np.abs(O[:, 0] - x) < .03, 1].min()); hi = lambda x: float(O[np.abs(O[:, 0] - x) < .03, 1].max()); rows = []
    for x in (2.030, 1.99, 1.94, 1.88, 1.81, 1.74, 1.68, 1.655):
        a, b_ = lo(x) - .012, hi(x) + .012; f = float(np.clip((2.03 - x) / .30, 0, 1)); rows.append([(x, float(low(x, z)) - .024 + .048 * f * np.sin(np.pi * t) ** .8, z) for t, z in zip(zz, a + (b_ - a) * zz)])
    m.add(up(grid(rows, "carbon"))); m.add(facing(grid([rows[-1], [(p[0] - .012, p[1] + .012, p[2]) for p in rows[-1]], [(p[0] - .03, p[1] - .02, p[2]) for p in rows[-1]]], "black"), (0, 3, .7)))
    # fin, end plates, the two rear wings
    m.add(prism([(-.05, 1.05), (-.10, 1.145), (-.27, 1.128), (-.60, 1.112), (-.83, 1.096), (-1.15, 1.062), (-1.40, 1.036), (-1.50, 1.024), (-1.60, 1.026), (-1.66, 1.055), (-1.735, 1.165), (-1.77, 1.182), (-1.86, 1.186), (-2.44, 1.202), (-2.472, 1.190), (-2.478, 1.12), (-2.44, 1.06), (-2.25, .945), (-2.05, .855), (-1.985, .80), (-1.975, .47), (-1.2, .48), (-.4, .90)], lambda u, v, w: (u, v, -.007 + w), "carbon", .014))
    ep = [(-2.538, 1.188), (-2.515, 1.200), (-2.06, 1.190), (-2.035, 1.172), (-1.880, 1.000), (-1.700, .895), (-1.54, .785), (-1.72, .725), (-1.787, .790), (-1.920, .893), (-1.974, .893), (-1.835, .690), (-1.950, .670), (-1.925, .755), (-2.088, .888), (-2.139, .884), (-1.985, .630), (-2.075, .625), (-2.060, .700), (-2.258, .892), (-2.300, .892), (-2.115, .690), (-2.120, .625), (-2.21, .655), (-2.335, .690), (-2.372, .800), (-2.530, .915), (-2.542, .95)]
    ends = outward(prism(ep, lambda u, v, w: (u, v, .872 + w), "carbon", .016)); m.add(ends)
    m.add(outward(prism([(-1.96, .60), (-2.19, .600), (-2.36, .640), (-2.37, .585), (-2.495, .535), (-2.505, .50), (-2.505, .262), (-2.48, .235), (-2.39, .165), (-1.95, .130), (-1.94, .20), (-1.965, .433)], lambda u, v, w: (u, v, .925 + w), "carbon", .016)))
    foil = [(0, 0), (.012, .012), (.05, .021), (.12, .024), (.22, .020), (.34, .012), (.34, .006), (.22, .008), (.12, .002), (.05, -.010), (.012, -.010)]
    def wing(x0, y0, k, tilt, zs, slot): c, s = np.cos(tilt), np.sin(tilt); return outward(grid([[(x0 - k * (u * c - v * s), y0 + k * (u * s + v * c), z) for u, v in foil] for z in zs], slot, closed=True, caps=True))
    wings = Mesh().add(wing(-1.90, .955, 1.15, .02, (0, .3, .6, .873), "carbon")).add(wing(-2.27, .975, .55, .22, (0, .3, .6, .873), "black")); m.add(wings)
    zr = np.array([0, .12, .25, .36, .47, .56, .64, .70, .76, .84, .90, .955]); fr = np.interp(zr, [0, .24, .32, .44, .55, .66, .77, .84, .90, .955], [-2.345, -2.345, -2.355, -2.335, -2.30, -2.24, -2.09, -2.04, -2.03, -2.06]); yd = lambda x, z: .682 + .012 * np.clip((-2.3 - x) / .24, 0, 1) - .02 * np.clip((x + 2.3) / .2, 0, 1)
    for h, slot in ((0, "paint"), (-.014, "paint")): m.add(facing(grid([[(x, yd(x, z) + h * np.sin(np.pi * min(t + .02, 1)) ** .5, z) for t, x in zip(np.linspace(0, 1, 7), np.linspace(a, -2.540, 7))] for z, a in zip(zr, fr)], slot), (-2.3, 9 if h == 0 else -9, .5)))
    for z in (.33, .62): m.add(outward(prism([(-2.02, .95), (-2.12, .95), (-2.16, 1.005), (-2.08, 1.010)], lambda u, v, w: (u, v, z + w), "black", .005)))
    # tail: a dark box, diffuser, its fins and the lights
    m.add(box((-2.19, .30, 0), (-2.12, .50, .60), "black")); m.add(facing(grid([[(-1.75 - .66 * t, .09 + .22 * t ** 1.8, z) for t in np.linspace(0, 1, 7)] for z in (0, .3, .6, .90)], "carbon"), (-3, -1, 0)))
    for z in (.115, .40, .665): m.add(outward(prism([(-1.80, .080), (-2.38, .10), (-2.42, .16), (-2.38, .30), (-2.12, .320), (-1.85, .20)], lambda u, v, w: (u, v, z + w), "carbon", .010)))
    bz = np.linspace(0, .86, 15); by = np.interp(bz, [0, .30, .47, .62, .74, .80, .86], [.345, .355, .390, .455, .520, .555, .575]); m.add(outward(grid([[(x, y + h, z) for x, h in ((-2.12, .045), (-2.36, .030), (-2.375, .012), (-2.36, -.012), (-2.12, .0))] for z, y in zip(bz, by)], "carbon", closed=True, caps=True)))
    m.add(box((-2.215, .200, 0), (-2.18, .29, .055), "black")); m.add(box((-2.222, .215, 0), (-2.213, .275, .040), "tail2")); m.add(tube([(-2.545, 1.17, .884), (-2.548, 1.05, .884), (-2.546, .95, .884)], .0055, "tail2", 6))
    # dark walls round the wheels, always under the skin; the front ones are open on top
    for poly, zi, skip in ((WELLF, .62, True), (WELLR, .60, False)):
        arc = [(x + .012 * np.sign(x - (FX if x > 0 else RX)), max(y, .09) + (.010 if y > .3 else 0)) for x, y in poly]; rows = [[(x, min(y, float(low(x, z)) - .014), z) for x, y in arc] for z in (.945, .87, .78, .69, zi)]
        if skip: q = [i for i, (x, y) in enumerate(arc) if x < 1.27]; r = [i for i, (x, y) in enumerate(arc) if x > 1.85]; m.add(grid([[w[i] for i in q] for w in rows], "dark")); m.add(grid([[w[i] for i in r] for w in rows], "dark"))
        else: m.add(grid(rows, "dark"))
        m.add(grid([[(x, .09, zi) for x, _, _ in rows[-1]], rows[-1]], "dark"))
    m.add(outward(grid([[(FX + r * np.sin(t), FR + r * np.cos(t), .815 + e * (.10 - .03 * abs(t))) for t in np.linspace(-1.9, 1.9, 21)] for r, e in ((.215, -1), (.322, -1), (.322, 1), (.215, 1))], "dark")))      # hidden inside the front tyres
    # roof: a wide box with three mouths, its camera, a strake on each side
    st = [(.083, .178, 1.147, 1.058), (.02, .180, 1.150, 1.052), (-.14, .172, 1.146, 1.045), (-.32, .135, 1.128, 1.03), (-.55, .080, 1.10, .98), (-.80, .030, 1.075, .92), (-1.0, .012, 1.06, .84)]
    rows = [[(x, hi_ - .5 * (hi_ - lo_) + .5 * (hi_ - lo_) * np.sign(np.cos(t)) * abs(np.cos(t)) ** .35, w * abs(np.sin(t)) ** .35) for t in np.linspace(0, np.pi, 15)] for x, w, hi_, lo_ in st]; m.add(outward(grid(rows, "carbon")))
    F = np.array(rows[0]); c = np.array([.083, 1.1025, 0]); inn = [c + (p - c) * [1, .84, .945] for p in F]; m.add(facing(grid([F, [p + [.004, 0, 0] for p in F], inn], "black"), (9, 1.1, 0))); m.add(facing(grid([inn, [p - [.10, 0, 0] for p in inn]], "dark"), (.03, 1.1, .02))); m.add(facing(grid([[p - [.10, 0, 0] for p in inn], [(-.017, 1.1025, 0)] * 15], "dark"), (9, 1.1, 0)))
    m.add(box((-.03, 1.064, .055), (.086, 1.141, .064), "black"))
    m.add(outward(tube([(-.13, 1.14, 0), (-.13, 1.185, 0)], [.040, .024], "black", 12))); m.add(outward(prism([(-.24, .0), (-.23, .030), (-.05, .036), (-.03, .0)], lambda u, v, w: (u, 1.185 + w, v), "black", .034)))
    for x in (-.18, -.10): fine.add(outward(tube([(x, 1.215, 0), (x, 1.250, 0)], [.016, .013], "steel2", 10)))
    sx = np.linspace(.365, -.030, 9); hs = lambda x: .052 * float(np.clip((.365 - x) / .13, 0, 1)) ** .6; zs = lambda x: float(np.interp(x, [-.03, .365], [.236, .185])); m.add(blade(np.array([(x, top(x, zs(x)) + hs(x) + .002, zs(x) + .008) for x in sx]), np.array([(x, top(x, zs(x)) - .008, zs(x)) for x in sx]), .007, "carbon"))
    fine.add(outward(prism([(.80, 0), (.80, .058), (.845, .070), (.855, 0)], lambda u, v, w: (u, top(u, v) - .004 + w, v), "steel2", .014)))
    for z in (.0, ): fine.add(tube([(.70, top(.70, 0), 0), (.695, top(.70, 0) + .085, 0)], .0035, "black", 5)); fine.add(tube([(.60, top(.6, 0), 0), (.597, top(.6, 0) + .040, 0)], .004, "black", 5))
    # bonnet: the long slit and the handle
    sl = np.linspace(1.86, 2.30, 12); fine.add(up(grid([[(x, top(x, .004) + .0022, z) for z in (0, .0045 if 1.87 < x < 2.29 else .001)] for x in sl], "ink"))); fine.add(tube([(x, top(x, z) + .004, z) for x, z in ((1.772, 0), (1.772, .038), (1.785, .047), (1.815, .038), (1.835, .018), (1.838, 0))], .0045, "ink", 6, caps=False))
    fine.add(box((2.476, .325, 0), (2.500, .338, .055), "ink"))
    # mirrors on a stalk
    mp = [[(.905 + sx, .806 + .040 * q * np.sign(np.sin(t)) * abs(np.sin(t)) ** .7, .905 + .078 * q * np.sign(np.cos(t)) * abs(np.cos(t)) ** .7) for t in np.linspace(0, 2 * np.pi, 18, endpoint=False)] for sx, q in ((.125, .12), (.110, .48), (.065, .82), (0, .98), (-.075, 1.0), (-.112, .95))]; m.add(outward(grid(mp, "paint", closed=True, caps=True))); m.add(outward(grid([[(.905 - .1135, .806 + .034 * np.sin(t), .905 + .070 * np.cos(t)) for t in np.linspace(0, 2 * np.pi, 16)], [(.905 - .1135, .806, .905)] * 16], "mirror"))); m.add(blade(np.array([(1.005, .775, .895), (1.03, .74, .885), (1.155, .66, .872)]), np.array([(.925, .775, .895), (.955, .74, .885), (1.095, .66, .872)]), .012, "paint"))
    # lamps: two blocks of small square lights behind the cover
    fx = lambda y, z: body((4, y, z), (-1, 0, 0)); at = lambda z, y, d: np.array(fx(y, z)) - np.array([d, 0, 0])
    for z0, n in ((.712, 4), (.865, 2)):
        for j in range(4):
            for i in range(n):
                z = z0 + .030 * i; y = .283 + .026 * j
                p = at(z, y, .016); fine.add(outward(box(tuple(p - [.004, .0075, .0085]), tuple(p + [.003, .0075, .0085]), "lamp")))
    for z, y in ((.655, .275), (.655, .262), (.655, .249)): fine.add(box((fx(y, .69)[0] - .03, y, z + .012), (fx(y, .69)[0] + .001, y + .008, z + .024), "dark"))
    # small things: latches on the doors, fuel and air sockets
    out = lambda x, y: ray((x, y, 3), (0, 0, -1))[2]
    for x, y in ((.638, .955), (.60, .648)): fine.add(tube([(x, y, out(x, y) - .003), (x, y, out(x, y) + .006)], .011, "nut", 10)); fine.add(blade(np.array([(x - .10, y - .004, out(x - .1, y) + .004), (x, y + .006, out(x, y) + .004)]), np.array([(x - .10, y - .014, out(x - .1, y) + .004), (x, y - .006, out(x, y) + .004)]), .003, "steel2"))
    # lettering
    hit = lambda o, d: ray(tuple(o), tuple(d)); E_ = finder(ends, flipz(ends)); ehit = lambda o, d: E_(tuple(o), tuple(d)); down = (0, -1, 0)
    sq = lambda w, h: (np.array([(-w, -h), (w, -h), (w, h), (-w, h)], float) / 2, np.array([(0, 1, 2), (0, 2, 3)]))
    words(one, hit, sq(.30, .165), "paint", (HX + .005, .55, 0), (0, 0, -1), (-1, 0, 0), 1, 1, down, lift=.004); words(one, hit, "51", "white", (HX + .005, .55, 0), (0, 0, -1), (-1, 0, 0), .125, 1.35, down, bold=.05, lift=.0065)
    words(one, hit, "WEC", "ink", (HX + .150, .5, 0), (0, 0, -1), (-1, 0, 0), .040, 1.6, down, .2, .03, .005); words(one, hit, "LE MANS", "ink", (HX - .145, .55, 0), (0, 0, -1), (-1, 0, 0), .032, 1.15, down, bold=.02, lift=.005)
    words(one, hit, "Ferrari", "ink", (.925, .93, 0), (0, 0, -1), (-.80, .55, 0), .060, 1.75, (-.6, -.8, 0), bold=.05, lift=.007)
    words(one, hit, "HY", "white", (1.80, .64, -.20) if 0 else (1.80, .64, .185), (0, 0, -1), (-1, 0, 0), .065, 1.1, down, bold=.04); words(one, hit, sq(.17, .085), "white", (1.80, .64, -.190), (0, 0, -1), (-1, 0, 0), 1, 1, down, lift=.004); words(one, hit, "HYPER", "paint", (1.779, .64, -.190), (0, 0, -1), (-1, 0, 0), .026, 1.2, down, bold=.03, lift=.006); words(one, hit, "CAR", "paint", (1.815, .64, -.190), (0, 0, -1), (-1, 0, 0), .036, 1.35, down, bold=.04, lift=.006)
    for d in (1, -1):
        w = (0, 0, -d); r = (d, 0, 0); u = (0, 1, 0)
        shield(one, hit, (1.118, .555, d), r, u, .150, w)
        words(one, hit, sq(.330, .275), "white", (.560, .355, d), r, u, 1, 1, w, lift=.004); words(one, hit, sq(.306, .251), "paint", (.560, .355, d), r, u, 1, 1, w, lift=.0058); words(one, hit, "51", "white", (.560, .355, d), r, u, .180, 1.10, w, bold=.05, lift=.0080)
        words(one, hit, "HYPERCAR", "white", (.90, .475, d), r, u, .026, 1.0, w, bold=.02)
        words(one, hit, "HY", "white", (-1.075, .560, d), r, u, .105, .62, w, bold=.02)
        words(one, hit, sq(.13, .080), "white", (-1.085, .265, d), r, u, 1, 1, w, lift=.004); words(one, hit, "WEC", "ink", (-1.085, .271, d), r, u, .030, 1.45, w, .2, .02, .006)
        words(one, hit, "V-Power", "white", (2.050, .258, d), r, u, .026, 1.1, w, bold=.03); words(one, hit, "VISTAJET", "white", (2.055, .170, d), r, u, .026, 1.2, w, bold=.02)
        words(one, hit, "RICHARD MILLE", "white", (1.945, .62, d * .748), (d * .80, 0, -.60), (-.60, 0, -d * .80), .034, 1.12, down, bold=.03, lift=.008)
        words(one, None, "ADLER", "white", (-.17, 1.105, d * .1795), r, u, .036, 1.2, bold=.03) if 0 else words(one, hit, "Cetilar", "white", (-.42, .955, d * .22), r, (0, .75, -d * .6), .040, 1.1, (0, -.6, -d * .75), bold=.03)
        words(one, ehit, sq(.545, .090), "yellow", (-2.272, .965, d), r, u, 1, 1, w, lift=.003, size=.06);
        words(one, None, sq(.33, .052), "blue", (2.13 + .045, .0905, d * .9665), (d, 0, 0), (0, 1, 0), .5, 1) if 0 else None
    inside, his = cabin(top); fine.add(inside); one.add(his)
    m.P[:, 2] = np.maximum(m.P[:, 2], 0); return m, fine, one
up = lambda m: m if m.N[:, 1].sum() > 0 else Mesh(m.P, -m.N, m.T[:, ::-1], m.S)

def wheel(R, w, hi):                                               # about the hub, outer face towards +z
    n, lip, z = 72 if hi else 28, .250, w / 2; m = Mesh()
    m.add(lathe([(lip - .004, z - .014), (lip + .010, z - .005), (R - .034, z), (R - .020, z - .007), (R - .010, z - .020), (R - .002, z - .042), (R, z - .07), (R, -z + .05), (R - .01, -z + .012), (lip, -z)] if hi else [(lip, z - .008), (R - .04, z), (R - .008, z - .022), (R, z - .06), (R, -z + .02), (lip, -z)], "tyre", n))
    m.add(lathe([(lip + .002, z - .012), (lip - .008, z - .008), (lip - .016, z - .022), (lip - .022, z - .07), (lip - .032, -z + .03)] if hi else [(lip + .002, z - .010), (lip - .016, z - .012), (lip - .03, z - .08)], "rim", n)); m.add(lathe([(lip - .02, -z + .05), (.02, -z + .05)] if hi else [(lip - .01, z - .085), (.02, z - .085)], "dark", n // 2))
    for k in range(12 if hi else 6):                               # six spokes that fork on their way out
        e, rows = (1 if k % 2 else -1) if hi else 0, []; t0 = (k // 2 if hi else k) * np.pi / 3 + .3
        for r, half, th, dz in ((.030, .012, .026, -.050), (.10, .011, .022, -.040), (.17, .010, .019, -.030), (lip - .025, .010, .016, -.020), (lip - .008, .013, .014, -.017)) if hi else ((.030, .014, .022, -.045), (lip - .012, .022, .012, -.018)):
            t = t0 + e * (.055 + .24 * ((r - .03) / (lip - .038)) ** 1.5); c, s = np.cos(t), np.sin(t); rows.append([(r * c - a * half * s, r * s + a * half * c, z + dz + b * th * .5) for a, b in ((-1, -1), (-.8, .75), (.8, .75), (1, -1))])
        g = grid(rows, "rim", closed=True); g = g if (g.N[:, 2] * (g.P[:, 2] - z + .05)).sum() > 0 else Mesh(g.P, -g.N, g.T[:, ::-1], g.S); m.add(flat(g, 50))
    m.add(outward(tube([(0, 0, z - .085), (0, 0, z - .030)], .040, "rim", 10 if hi else 6))); m.add(outward(tube([(0, 0, z - .035), (0, 0, z - .010)], [.030, .024], "nut", 6)))
    ring = lambda a, b, r0, r1, slot, q: m.add(facing(grid([[(r * np.cos(t), r * np.sin(t), z + .0018) for r in (r0, r1)] for t in np.linspace(a, b, q)], slot), (0, 0, 9)))      # thin yellow sidewall markings
    for a in (.6, .6 + np.pi): ring(a, a + 1.05, lip + .020, lip + .026, "yellow", 14 if hi else 6); ring(a + .20, a + .85, lip + .034, lip + .046, "yellow", 9 if hi else 4)
    m.add(facing(grid([[(r * np.cos(t), r * np.sin(t), z - .0035 + q) for r, q in ((lip - .0035, 0), (lip + .0065, .002))] for t in np.linspace(0, 2 * np.pi, n + 1)], "steel2"), (0, 0, 9)))
    if hi: m.add(brake(z, .195)); m.add(caliper(z, .195, rear=w >= .3))
    return m

MATS = {**PC_MATS, "paint": dict(c="#C4101A", r=.24, m=.0, paint=1), "yellow": dict(c="#F5C400", r=.26, m=0, paint=1), "jet": dict(c="#0b0c0e", r=.26, m=.0, paint=1), "red": dict(c="#C4101A", r=.35, m=.0), "white": dict(c="#eef0f1", r=.4, m=0), "strip": dict(c="#f4f7fb", r=.2, m=0), "black": dict(c="#0d0e10", r=.32, m=.05), "rim": dict(c="#141518", r=.35, m=.4), "ink": dict(c="#0c0d0f", r=.4, m=0), "blue": dict(c="#1c4fb4", r=.5, m=0), "green": dict(c="#0c8a4a", r=.5, m=0), "seam": dict(c="#5a0a0e", r=.6, m=0), "disc": dict(c="#4b4e53", r=.34, m=.35), "caliper": dict(c="#1a1b1e", r=.35, m=.2), "mirror": dict(c="#20242a", r=.10, m=.6)}

if __name__ == "__main__":
    glow = [[-2.55 + MOVE, 1.06, s * .884, .02, .24] for s in (1, -1)]
    build("pc/f499", "Ferrari 499P, for a detailed view", dict(L=L, W=W, foot=.62, wsX=1.355 + MOVE, glow=glow, mats=MATS), bodywork, canopy, extras, wheel,
        front=FRONT, rear=REAR, hi=(23600, 4600), lo=(6400, 1100, 2600), crease=1.7, move=MOVE, clear=True)
