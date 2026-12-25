"""Mercedes-Benz SLR McLaren, for a detailed view: written to js/models/pc/slr.js.

Fifteen photos of the road car were lined up with each other (wheels, lamps, shut lines, the blades in the side vents), which gives the position
of each point in metres, to a centimetre or two. The curves below go through those points.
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

L, W, MOVE = 4.60, 1.908, .010                                     # MOVE puts the middle of the car at x = 0
FX, RX, FR, RR = 1.350, -1.350, .331, .331                         # axles and tyre radii
FRONT, REAR = (FX, FR, .815, .255), (RX, RR, .795, .295)          # hub x, y, z and tyre width
def line(pts): P = np.array(sorted(pts), float); return lambda q: np.interp(q, P[:, 0], P[:, 1])

# ── lower body: a long bonnet with a raised middle that runs down into the pointed nose, wide wings, a rounded tail with a small lip ──
XS = [2.085, 2.065, 2.02, 1.95, 1.86, 1.75, 1.62, 1.48, 1.32, 1.12, .90, .68, .40, .10, -.20, -.45, -.66, -.84, -1.02, -1.20, -1.38, -1.56, -1.74, -1.90, -2.04, -2.15, -2.25]
A = [0, .12, .228, .288, .44, .60, .74, .85, .935, 1]
NOSE = curve([(0, 0), (.12, .012), (.228, .040), (.288, .065), (.44, .100), (.60, .150), (.74, .165), (.85, .185), (.935, .225), (1, .285)])
NW = [1, .99, .94, .82, .64, .43, .23, .10, 0]
TAIL = curve([(0, 0), (.3, .015), (.44, .040), (.60, .130), (.74, .180), (.85, .250), (.935, .345), (1, .450)]); TW = {26: 1, 25: .84, 24: .68, 23: .48, 22: .22}
HALF = curve([(2.1, .860), (1.95, .866), (1.85, .876), (1.783, .891), (1.752, .905), (1.716, .917), (1.68, .926), (1.6, .934), (1.5, .937), (1.32, .938), (1.1, .930), (.8, .915), (.4, .902), (0, .890), (-.4, .885), (-.75, .892), (-1.05, .908), (-1.35, .926), (-1.55, .922), (-1.75, .900), (-1.9, .860), (-2.05, .810), (-2.3, .750)])
LOWZ = curve([(2.1, .87), (1.9, .87), (1.82, .908), (1.78, .930), (1.75, .941), (1.7, .950), (1.6, .954), (1.5, .955), (1.32, .957), (1.1, .950), (.9, .942), (.6, .932), (.2, .916), (-.3, .912), (-.7, .920), (-1.05, .938), (-1.35, .954), (-1.6, .943), (-1.72, .927), (-1.80, .914), (-1.88, .901), (-2.0, .87)])
LINES = [curve(p) for p in (
    [(2.085, .655), (2.03, .692), (1.955, .722), (1.86, .750), (1.77, .776), (1.57, .823), (1.3, .866), (1.08, .880), (.86, .887), (.6, .894), (.4, .900), (-1.5, 1.060), (-1.85, 1.040), (-2.05, 1.022), (-2.17, 1.008), (-2.286, 1.000)],
    [(2.073, .652), (2.02, .690), (1.955, .717), (1.86, .746), (1.77, .772), (1.57, .819), (1.3, .862), (1.08, .876), (.86, .884), (.6, .892), (.4, .898), (-1.5, 1.057), (-1.85, 1.039), (-2.05, 1.021), (-2.17, 1.007), (-2.283, .999)],
    [(2.045, .628), (1.955, .700), (1.86, .730), (1.77, .757), (1.57, .808), (1.3, .855), (1.08, .870), (.86, .876), (.6, .889), (.4, .895), (-1.5, 1.050), (-1.85, 1.034), (-2.05, 1.017), (-2.17, 1.004), (-2.270, .996)],
    [(2.020, .620), (1.95, .675), (1.86, .702), (1.77, .728), (1.57, .777), (1.3, .826), (1.08, .843), (.86, .850), (.6, .871), (.4, .884), (-1.5, 1.045), (-1.85, 1.028), (-2.05, 1.012), (-2.17, .999), (-2.258, .992)],
    [(1.985, .620), (1.90, .668), (1.77, .713), (1.57, .767), (1.3, .819), (1.08, .839), (.86, .852), (.6, .873), (.4, .890), (-1.5, 1.030), (-1.85, 1.010), (-2.05, .992), (-2.222, .971)],
    [(1.935, .625), (1.86, .678), (1.77, .720), (1.57, .779), (1.3, .832), (1.08, .850), (.86, .862), (.6, .878), (.4, .895), (-1.3, 1.005), (-1.55, 1.003), (-1.75, .997), (-1.85, .987), (-2.0, .968), (-2.12, .935)],
    [(1.920, .605), (1.85, .665), (1.737, .722), (1.57, .778), (1.3, .838), (1.0, .872), (.86, .884), (.6, .905), (.4, .918), (.0, .900), (-.5, .930), (-1.0, .965), (-1.3, .975), (-1.6, .955), (-1.8, .943), (-1.96, .932), (-2.07, .922)],
    [(1.900, .592), (1.82, .660), (1.737, .710), (1.57, .758), (1.3, .822), (1.0, .862), (.86, .876), (.6, .905), (.4, .922), (.32, .925), (.1, .888), (-.4, .908), (-.94, .938), (-1.3, .950), (-1.5, .938), (-1.7, .925), (-1.86, .920), (-2.0, .918)],
    [(1.860, .588), (1.78, .635), (1.7, .680), (1.57, .722), (1.3, .796), (1.0, .835), (.86, .848), (.6, .868), (.4, .876), (.18, .862), (-.4, .872), (-.94, .885), (-1.3, .876), (-1.5, .874), (-1.7, .876), (-1.78, .880), (-1.905, .898)],
    [(1.800, .582), (1.73, .612), (1.6, .655), (1.48, .690), (1.3, .735), (1.0, .765), (.86, .775), (.6, .785), (.3, .785), (0, .785), (-.4, .795), (-.8, .800), (-1.05, .775), (-1.3, .750), (-1.5, .756), (-1.65, .792), (-1.8, .855)])]
DOWN = [0, .08, .22, .42, .66, .88, 1]; KK = len(DOWN)
LOW = curve([(2.2, .155), (1.7, .150), (1.0, .145), (.9, .146), (.4, .168), (0, .168), (-.9, .155), (-1.62, .175), (-1.72, .216), (-1.80, .234), (-1.88, .240), (-2.25, .25)])
def face(x, y, z): return np.stack([np.array(q, float) for q in (x, y, z)], 2)      # the front and the back, by hand: rows = columns of the cage, columns = steps down
TIP = face([(2.085, 2.150, 2.218, 2.286, 2.262, 2.262, 2.262), (2.073, 2.135, 2.205, 2.276, 2.256, 2.258, 2.259), (2.045, 2.100, 2.180, 2.240, 2.236, 2.249, 2.250), (2.020, 2.048, 2.140, 2.208, 2.218, 2.237, 2.238), (1.985, 2.035, 2.098, 2.172, 2.180, 2.187, 2.188), (1.935, 1.995, 2.052, 2.118, 2.126, 2.126, 2.124), (1.920, 1.965, 2.018, 2.058, 2.060, 2.050, 2.035), (1.900, 1.955, 1.992, 2.010, 2.008, 1.992, 1.972), (1.860, 1.902, 1.930, 1.944, 1.940, 1.922, 1.900), (1.800, 1.820, 1.835, 1.838, 1.832, 1.812, 1.795)],
           [(.655, .585, .512, .418, .370, .255, .158), (.652, .583, .510, .420, .370, .255, .158), (.628, .568, .505, .424, .372, .257, .158), (.620, .562, .503, .430, .372, .258, .158), (.620, .556, .500, .430, .368, .260, .160), (.625, .556, .500, .430, .366, .260, .162), (.605, .553, .498, .430, .364, .260, .163), (.592, .550, .497, .430, .362, .258, .162), (.588, .550, .496, .430, .360, .255, .168), (.582, .548, .496, .430, .360, .245, .178)],
           [(0, 0, 0, 0, 0, 0, 0), (.104, .088, .070, .045, .042, .085, .090), (.203, .186, .150, .092, .090, .180, .185), (.258, .232, .190, .130, .130, .240, .245), (.382, .372, .350, .330, .330, .368, .370), (.523, .518, .512, .508, .508, .508, .505), (.647, .645, .643, .640, .640, .640, .635), (.745, .748, .750, .750, .750, .748, .742), (.828, .836, .842, .845, .845, .836, .790), (.872, .886, .896, .901, .902, .893, .846)])
END = face([(-2.286, -2.243, -2.250, -2.290, -2.345, -2.368, -2.290), (-2.283, -2.240, -2.247, -2.286, -2.341, -2.364, -2.286), (-2.270, -2.229, -2.237, -2.272, -2.325, -2.349, -2.270), (-2.258, -2.221, -2.229, -2.262, -2.312, -2.336, -2.256), (-2.222, -2.193, -2.202, -2.226, -2.272, -2.296, -2.216), (-2.120, -2.140, -2.176, -2.204, -2.244, -2.262, -2.180), (-2.070, -2.102, -2.145, -2.182, -2.205, -2.212, -2.120), (-2.000, -2.036, -2.085, -2.122, -2.150, -2.155, -2.060), (-1.905, -1.945, -2.000, -2.040, -2.070, -2.070, -1.970), (-1.800, -1.818, -1.852, -1.880, -1.894, -1.890, -1.850)],
           [(1.000, .984, .800, .660, .560, .460, .260), (.999, .983, .800, .660, .560, .460, .260), (.996, .980, .800, .660, .560, .460, .258), (.992, .976, .800, .660, .560, .460, .256), (.971, .954, .800, .660, .560, .460, .252), (.935, .902, .795, .665, .560, .460, .248), (.922, .885, .792, .680, .560, .460, .240), (.918, .875, .788, .680, .560, .460, .230), (.898, .858, .776, .675, .560, .460, .238), (.855, .828, .760, .668, .560, .455, .236)],
           [(0, 0, 0, 0, 0, 0, 0), (.090, .090, .092, .096, .102, .104, .098), (.176, .177, .182, .190, .200, .204, .192), (.225, .226, .232, .242, .255, .260, .245), (.333, .335, .345, .358, .375, .380, .360), (.465, .470, .482, .495, .510, .515, .490), (.590, .600, .612, .624, .635, .638, .610), (.700, .710, .722, .735, .745, .746, .715), (.795, .804, .818, .829, .835, .833, .790), (.875, .882, .893, .900, .902, .896, .845)])
def btop(i, j):
    if i == 0: return tuple(map(float, TIP[j, 0]))
    if i == len(XS) - 1: return tuple(map(float, END[j, 0]))
    a = A[j]; x = XS[i] - (NOSE(a) * NW[i] if i < 9 else 0) + (TAIL(a) * TW[i] if i in TW else 0); return x, float(LINES[j](x)), a * HALF(x)
def bskirt(i, j, k):
    I = len(XS) - 1
    if i == 0: return tuple(map(float, TIP[j, k]))
    if i == I: return tuple(map(float, END[j, k]))
    x, y, z = btop(i, j); d = DOWN[k]; s = [0, .40, .78, 1, 1, .98, .95][k]; low = float(LOW(x))
    if i < 6: w = [1, .92, .74, .48, .22, .07][i]; x += float(TIP[j, k, 0] - TIP[j, 0, 0]) * w; dy = float(TIP[j, k, 1]) - (.582 + (.150 - .582) * d); y0 = y + (low - y) * d + dy * w; return x, y0, z + (float(LOWZ(x)) - z) * s - [0, 0, 0, 0, 0, .012, .060][k] * w ** .5
    if i > I - 4: w = {1: .82, 2: .52, 3: .22}[I - i]; x += float(END[j, k, 0] - END[j, 0, 0]) * w
    tuck = [0, 0, 0, 0, -.026, -.006, -.020][k] * float(np.clip((.95 - abs(x + .02)) / .3, 0, 1)) - ({1: .024, 2: .018, 3: .008}[I - i] * [0, 0, 0, 0, .1, .4, 1][k] if i > I - 4 else 0)
    return x, y + (low - y) * d, z + (float(LOWZ(x)) - z) * s + tuck

# ── canopy: the windscreen, a rounded roof, a big rear window that runs forwards at its corners ──
CA = [0, .3, .6, .83, 1]                                           # for each row: x in the middle, how far the row bends, half width, height, fall towards the edge and how late it comes
ROOF = [(-.255, -.086, 2, .583, 1.217, .020, 2), (-.40, -.04, 2, .578, 1.238, .030, 3), (-.58, -.01, 2, .575, 1.253, .035, 4), (-.78, 0, 2, .578, 1.260, .040, 4), (-.97, 0, 2, .588, 1.254, .050, 4), (-1.15, .01, 3, .605, 1.232, .062, 3.5), (-1.35, .07, 3, .640, 1.190, .078, 3), (-1.60, .19, 3, .680, 1.118, .078, 3), (-1.855, .335, 3, .712, 1.036, .046, 2.5)]
CX = [r[0] for r in ROOF]
BASE = [curve([(0, .597), (.3, .605), (.6, .595), (.83, .54), (1, .36)]), curve([(0, .886), (.3, .866), (.6, .862), (.83, .880), (1, .912)]), curve([(0, 0), (.3, .24), (.6, .45), (.83, .61), (1, .752)])]
FOOT = [.36, .14, -.12, -.42, -.72, -.98, -1.16, -1.30, -1.50]
SIDEB = curve([(.36, .752), (.2, .786), (0, .795), (-.4, .787), (-.76, .765), (-.94, .752), (-1.3, .728), (-1.52, .700)])
SIDEY = curve([(.36, .912), (.2, .862), (0, .868), (-.4, .888), (-.76, .916), (-.94, .926), (-1.3, .955), (-1.52, .968)])
def ctop(i, j): a = CA[j]; x, bend, p, h, y, fall, q = ROOF[i]; return x + bend * a ** p, y - fall * a ** q, a * h
def cskirt(i, j, k):
    x, y, z = ctop(i, j); t = [0, .1, .4, .7, 1][k]; a = CA[j]; I = len(CX) - 1
    if i == I: return x - .012 * t, y - .07 * t, z * (1 + .015 * t)
    if i == 0 and j < len(CA) - 1: bx, by, bz = (f(a) for f in BASE); b = .022
    else: bx = FOOT[i]; by, bz = SIDEY(bx), SIDEB(bx); b = curve([(.36, .014), (-.2, .014), (-.6, .012), (-.9, .006), (-1.33, 0)])(bx)
    s = np.sin(np.pi * t); n = np.array([(bx - x) * (i == 0), bz - z]); n = n / max(np.hypot(*n), 1e-6); return x + (bx - x) * t + n[0] * b * s * .5, y + (by - y) * t + b * s * .6, z + (bz - z) * t + n[1] * b * s

# ── outlines: side view (x, y), from above (x, z), from the front or back (z, y); a point given twice is a sharp corner ──
sharp = lambda *p: [q for q in p for _ in (0, 1)]
WELLF = smooth_loop([(.985, .0), (.985, .0), (.974, .20), (.963, .30), (.977, .40), (1.010, .485), (1.055, .555), (1.112, .613), (1.185, .662), (1.255, .687), (1.335, .697), (1.42, .687), (1.49, .663), (1.55, .631), (1.615, .585), (1.668, .525), (1.708, .445), (1.728, .355), (1.731, .27), (1.722, .18), (1.71, .0), (1.71, .0)], 4)
WELLR = smooth_loop([(-1.715, .0), (-1.715, .0), (-1.722, .17), (-1.732, .32), (-1.716, .437), (-1.652, .555), (-1.563, .639), (-1.448, .689), (-1.335, .699), (-1.187, .657), (-1.09, .596), (-1.016, .506), (-.975, .392), (-.962, .255), (-.955, .16), (-.955, .0), (-.955, .0)], 4)
LAMP = smooth_loop([(.632, .662), (.632, .662), (.648, .682), (.688, .711), (.738, .722), (.782, .712), (.821, .677), (.837, .622), (.800, .565), (.756, .532), (.701, .523), (.657, .538), (.633, .559), (.633, .559), (.591, .518), (.550, .508), (.511, .526), (.486, .569), (.489, .612), (.518, .661), (.557, .683), (.603, .681)], 4)      # from the front: two rounds that touch
SLOT = smooth_loop(sharp((.236, .617), (.480, .612)) + [(.470, .565)] + sharp((.488, .516)) + [(.35, .512)] + sharp((.182, .514)) + [(.206, .555)], 4)
GRILLE = smooth_loop([(0, .384), (.25, .386), (.40, .388), (.49, .388), (.535, .377), (.59, .345), (.64, .285), (.656, .254), (.656, .254), (.800, .254), (.800, .254), (.795, .236), (.745, .222), (.65, .214), (.37, .195), (.19, .185), (0, .180), (-.4, .19), (-.4, .384)], 4)
VENT = smooth_loop([(.755, .262), (.755, .262), (.974, .272), (.974, .272), (1.004, .39), (.965, .51), (.887, .612), (.76, .655), (.631, .662), (.631, .662), (.638, .52), (.674, .383)], 4)
GILL = smooth_loop([(.284, .714), (.284, .714), (.45, .704), (.62, .692), (.78, .685), (.885, .675), (.922, .650), (.922, .600), (.900, .555), (.852, .488), (.785, .426), (.715, .390), (.635, .369), (.54, .362), (.40, .365), (.228, .369), (.228, .369), (.245, .480), (.266, .617)], 4)
PIPES = smooth_loop([(.425, .195), (.455, .245), (.50, .262), (.58, .266), (.73, .243), (.80, .222), (.835, .185), (.85, .12), (.85, .12), (.40, .12), (.40, .12)], 4)
DOOR = smooth_loop([(-.955, .945), (-.974, .930), (-1.022, .890), (-1.050, .836), (-1.032, .739), (-.970, .647), (-.895, .557), (-.809, .478), (-.690, .420), (-.481, .397), (-.248, .386), (-.016, .378), (.223, .370), (.223, .370), (.241, .478), (.263, .617), (.282, .716), (.286, .791), (.305, .873), (.327, .925)], 3, False)
RECESS = smooth_loop([(-.357, .862), (-.357, .862), (.357, .862), (.357, .862), (.350, .820), (.312, .738), (.262, .708), (.12, .701), (-.12, .701), (-.262, .708), (-.312, .738), (-.350, .820)], 4)
REARSLOT = smooth_loop([(0, .574), (.143, .573), (.345, .566), (.50, .547), (.60, .522), (.650, .500), (.668, .485), (.645, .480), (.60, .480), (.345, .490), (.143, .496), (0, .498), (-.3, .49), (-.3, .56)], 4)
MARK = smooth_loop([(1.772, .470), (1.80, .482), (1.835, .4845), (1.87, .480), (1.892, .468), (1.87, .456), (1.835, .4525), (1.80, .457)], 4)
DIFF = smooth_loop([(0, .386), (.122, .380), (.299, .362), (.449, .340), (.597, .312), (.712, .284), (.80, .248), (.84, .20), (.84, .05), (.84, .05), (-.2, .05), (-.2, .05), (-.2, .380)], 4)
TLTOP = line([(-2.40, .930), (-2.11, .926), (-2.067, .927), (-2.015, .926), (-1.958, .917), (-1.906, .899), (-1.844, .874), (-1.791, .850), (-1.746, .830), (-1.70, .80)]); TLLOW = line([(-1.70, .860), (-1.746, .830), (-1.80, .794), (-1.862, .764), (-1.978, .735), (-2.066, .718), (-2.123, .709), (-2.206, .703), (-2.4, .699)]); TLIN = line([(.60, .385), (.699, .415), (.766, .470), (.838, .506), (.891, .552), (.93, .590)])
def polyline(P, pts):                                              # signed distance to an open path in (u, v): its sign tells the side
    A_, B_ = np.array(pts[:-1], float), np.array(pts[1:], float); d = np.full(len(P), 9.); g = np.full(len(P), 9.)
    for a, b in zip(A_, B_): e = b - a; q = P - a; t = np.clip((q @ e) / max(e @ e, 1e-12), 0, 1); h = np.hypot(*(q - t[:, None] * e).T); n = h < d; d = np.where(n, h, d); g = np.where(n, h * np.where(e[0] * q[:, 1] - e[1] * q[:, 0] < 0, -1, 1), g)
    return g
def seam(m, pts, uv, half, slot, where, size, only=None):
    P0, P1 = np.array(pts[0], float), np.array(pts[-1], float); d0, d1 = np.array(pts[0], float) - pts[1], np.array(pts[-1], float) - pts[-2]; near = lambda P: (abs(polyline(P[:, uv], pts)) < .065) & (((P[:, uv] - P0) @ d0 <= 0) | (np.hypot(*(P[:, uv] - P0).T) > .04)) & (((P[:, uv] - P1) @ d1 <= 0) | (np.hypot(*(P[:, uv] - P1).T) > .04))
    band(m, lambda P: polyline(P[:, uv], pts), half, slot, lambda P: where(P) & near(P), size, only)
def edge(m, loop, uv, half, slot, where, size, only=None): band(m, lambda P: sdf(loop, P[:, uv[0]], P[:, uv[1]]), half, slot, lambda P: where(P) & (abs(sdf(loop, P[:, uv[0]], P[:, uv[1]])) < .03), size, only)
def band(m, g, half, slot, where, size, only=None):              # as in the kit, but leaves the mesh alone where the line is not drawn
    for sg in (half, -half): m.cut(lambda P: np.where(where(P), g(P) + sg, 1.), size=size if sg > 0 else None)
    c = np.c_[m.mid(), np.zeros(len(m.T))]; h = (abs(g(c)) < half) & where(c); m.S[h & np.isin(m.S, only) if only else h] = slot
def wells(b, depth=.05, size=.03):                                 # wheel openings, flatter on top than a circle, with a lip turned inwards
    for poly in (WELLF, WELLR):
        h = b.cut(lambda P: np.maximum(side(poly)(P), .80 - P[:, 2]), size=size); E = b.rim(h); rest = b.T[~h]; have = {(int(t[(i + 1) % 3]), int(t[i])) for t in rest for i in range(3)}; b.drop(h); E = np.array([e for e in E if e in have])
        a, c = b.P[E[:, 0]], b.P[E[:, 1]]; k = len(a); q = np.arange(k); inn = np.array([0, 0, -depth]); b.add(Mesh(np.vstack([a, c, a + inn, c + inn]), None, np.vstack([np.c_[q, q + k, q + 2 * k], np.c_[q + k, q + 3 * k, q + 2 * k]]), "black"))
TOPX, TOPZ, SIDEV = [0, 2], [2, 0], [0, 1]
dist = lambda pts, P, uv: abs(polyline(P[:, uv], np.array(pts, float)))
def dent(b, h, shift, wall, floor=None):
    top = b.take(h); n0 = len(b.P); b.pocket(h, shift, wall, floor, soft=False); k = len(top.P); still = np.linalg.norm(b.P[n0:n0 + k] - top.P, axis=1) < 9e-4; b.P[n0:n0 + k][still] = top.P[still]; w = np.arange(len(b.P)) >= n0 + k; m_ = len(b.P) - n0 - k; q = m_ // 4; W = b.P[n0 + k:].reshape(4, q, 3); near = np.linalg.norm(W[2:] - W[:2], axis=2) < 9e-4; W[2:][near] = W[:2][near]; b.P[n0 + k:] = W.reshape(-1, 3); b.N[n0:n0 + k][still] = top.N[still]
    a, c, d = (b.P[b.T[:, q]] for q in range(3)); thin = np.linalg.norm(np.cross(c - a, d - a), axis=1) < 1e-9; b.drop((b.S == wall) & thin); return b
step = lambda t: (lambda q: q * q * (3 - 2 * q))(np.clip(t, 0, 1))
STAR, SD, SN = np.array([2.146, .585]), np.array([.692, -.722]), np.array([.722, .692])      # the round star in the nose: its middle, the way down its face, the way it looks
def bodywork():
    b = shell(*cage(len(XS) - 1, len(A) - 1, KK - 1, btop, bskirt), 2, "paint"); clean = Mesh(b.P, b.N, b.T, b.S, b.U)
    wells(b); up = lambda P: P[:, 1] > .52; flank = lambda P: P[:, 2] > .6; nose = lambda poly, r=0., x=1.55: lambda P: np.maximum(sdf(poly, P[:, 2], P[:, 1]) - r, x - P[:, 0])
    # lamps, slots beside the nose, star, grille
    h = b.cut(nose(LAMP, .004), "gloss", size=.014); h = b.cut(nose(LAMP), "lampbox", size=.014); cover = b.take(h); cover.S[:] = "cover"; b.pocket(h, move(-.080, -.012, -.010), "housing", "housing")
    h = b.cut(nose(SLOT, 0, 1.8), "x", size=.014); b.pocket(h, lambda P, N: np.c_[-.001 - .125 * step((P[:, 1] - .512) / .06), 0 * P[:, 0], 0 * P[:, 0]], "black", "paint", soft=False); b.cut(lambda P: np.maximum.reduce([sdf(SLOT, P[:, 2], P[:, 1]) - .002, .534 - P[:, 1], 1.80 - P[:, 0]]), "black", ["paint"], .016)
    disc = lambda r: lambda P: np.maximum(np.hypot(P[:, 2], (P[:, :2] - STAR) @ SD) - r, .05 - abs((P[:, :2] - STAR) @ SN + .0) * 0 - (P[:, 0] - 1.98))
    b.cut(disc(.104), "gloss", size=.014); h = b.cut(disc(.098), "x", size=.014); b.pocket(h, lambda P, N: np.c_[np.tile(-.030 * SN, (len(P), 1)) - np.outer((P[:, :2] - STAR) @ SN, SN), 0 * P[:, 0]], "black", "dark", soft=False)
    h = b.cut(nose(GRILLE, 0, 1.75), "x", size=.016); b.pocket(h, move(-.075, .004, 0), "black", "mesh", soft=False)
    seam(b, [(.226, .622), (.207, .603), (.19, .597), (.15, .592), (.10, .590)], [2, 1], .0030, "dark", lambda P: P[:, 0] > 1.95, .010, ["paint"]); seam(b, [(1.70, .288), (1.78, .276), (1.86, .262), (1.965, .245)], SIDEV, .0030, "dark", lambda P: P[:, 2] > .78, .012, ["paint"]); seam(b, [(1.606, .604), (1.70, .604), (1.80, .601)], SIDEV, .0030, "dark", flank, .012, ["paint"])
    h = b.cut(lambda P: np.maximum(sdf(VENT, P[:, 0], P[:, 2]), .6 - P[:, 1]), "x", size=.014); b.pocket(h, lambda P, N: np.c_[0 * P[:, 0], -.004 - .030 * np.clip((P[:, 0] - .66) / .20, 0, 1), 0 * P[:, 0]], "paint", "vent", soft=False)
    # side: vents behind the front wheel, two exhausts, doors
    h = b.cut(lambda P: np.maximum(sdf(GILL, P[:, 0], P[:, 1]), .6 - P[:, 2]), "x", size=.014); b.pocket(h, lambda P, N: np.c_[0 * P[:, 0], 0 * P[:, 0], -.003 - .062 * step((P[:, 0] - .225) / .12)], "paint", "dark", soft=False)
    seam(b, [(.918, .634), (1.02, .626), (1.13, .617)], SIDEV, .0030, "dark", flank, .012, ["paint"])
    h = b.cut(lambda P: np.maximum(sdf(PIPES, P[:, 0], P[:, 1]), .6 - P[:, 2]), "x", size=.014); b.pocket(h, move(0, 0, -.070), "black", "black", soft=False)
    seam(b, DOOR, SIDEV, .0022, "seam", flank, .014, ["paint"]); seam(b, [(-.015, .378), (-.030, .27), (-.045, .17)], SIDEV, .0012, "seam", flank, .012, ["paint"])
    edge(b, smooth_loop([(-1.115, .900), (-1.10, .918), (-1.04, .919), (-1.00, .905), (-.995, .880), (-1.01, .862), (-1.06, .858), (-1.105, .872)], 3), SIDEV, .0014, "seam", lambda P: (P[:, 2] > .6) & (P[:, 0] < -.99), .012, ["paint"])
    # tail
    rear = lambda poly, x=-1.7, r=0.: lambda P: np.maximum(sdf(poly, P[:, 2], P[:, 1]) - r, P[:, 0] - x)
    lamp = lambda P: np.maximum.reduce([P[:, 1] - TLTOP(P[:, 0]), TLLOW(P[:, 0]) - P[:, 1], TLIN(P[:, 1]) - P[:, 2], P[:, 0] + 1.70])
    b.cut(lamp, "gloss", size=.012); b.cut(lambda P: lamp(P) + .010, "tail", ["gloss"], .012)
    seam(b, [(-1.746, .830), (-1.685, .789), (-1.60, .735), (-1.56, .700)], SIDEV, .0026, "seam", flank, .012, ["paint"])
    seam(b, [(.418, .700), (.385, .675), (.340, .658), (.29, .649), (.15, .644), (0, .643)], [2, 1], .0030, "seam", lambda P: P[:, 0] < -2.0, .014, ["paint"]); seam(b, [(-2.095, .584), (-1.95, .600), (-1.78, .612), (-1.62, .612), (-1.55, .600)], TOPX, .0024, "seam", lambda P: P[:, 1] > .85, .014, ["paint"])
    seam(b, [(-2.17, .425), (-2.05, .442), (-2.005, .420), (-2.045, .30), (-2.075, .15), (-2.085, 0)], TOPX, .0012, "seam", lambda P: P[:, 1] > .955, .012, ["paint"])
    h = b.cut(rear(RECESS, -2.0), "x", size=.016); b.pocket(h, lambda P, N: np.c_[.055 * np.clip((P[:, 1] - .698) / .10, .02, 1), 0 * P[:, 0], 0 * P[:, 0]], "paint", "paint", soft=False)
    edge(b, smooth_loop([(-.357, .864), (-.357, .864), (-.362, .885), (-.340, .905), (-.18, .915), (0, .918), (.18, .915), (.340, .905), (.362, .885), (.357, .864), (.357, .864)], 3), [2, 1], .0014, "seam", lambda P: (P[:, 0] < -2.0) & (P[:, 1] > .868), .012, ["paint"])
    h = b.cut(rear(REARSLOT, -2.0), "x", size=.014); b.pocket(h, move(.022, 0, 0), "black", "slot", soft=False); b.cut(lambda P: .345 - .05 * (P[:, 1] - .53) - P[:, 2], "lens2", ["slot"], .014); b.cut(lambda P: .420 - .05 * (P[:, 1] - .53) - P[:, 2], "tail3", ["lens2"], .014); b.S[b.S == "slot"] = "mesh"
    h = b.cut(rear(DIFF, -1.76), "gone", size=.016); b.drop(h)
    h = b.cut(lambda P: np.maximum.reduce([abs(P[:, 1] - .972 + .010 * (P[:, 2] / .17) ** 2) - .0065, P[:, 2] - .172, P[:, 0] + 2.1]), "tail2", size=.010)
    b.cut(lambda P: np.maximum(sdf(MARK, P[:, 0], P[:, 1]), .7 - P[:, 2]), "lens2", ["paint"], .010)
    h = b.cut(lambda P: np.maximum.reduce([-1.70 + .40 * (P[:, 2] / .70) ** 3 - P[:, 0], P[:, 0] - SCREEN(P[:, 2]) + .010, P[:, 2] - SIDEB(P[:, 0]) + .022, .5 - P[:, 1]]), "gone", size=.03); b.drop(h)      # open under the glass
    b.cut(lambda P: np.maximum.reduce([-.95 - P[:, 0], P[:, 0] - .17, P[:, 2] - SIDEB(P[:, 0]) + .003, .5 - P[:, 1], .5 - P[:, 2]]), "trim", ["paint"], .03)
    return b.clean(), cover, clean

SCREEN = curve([(0, .597), (.25, .605), (.45, .595), (.60, .54), (.70, .45), (.752, .36)])           # foot of the windscreen
PILLAR = line([(.88, .738), (.95, .706), (1.0, .681), (1.10, .622), (1.19, .563), (1.21, .55)])
GLASS = smooth_loop([(-1.150, 0), (-1.165, .19), (-1.192, .35), (-1.228, .465), (-1.292, .555), (-1.40, .626), (-1.530, .676), (-1.530, .676), (-1.650, .612), (-1.755, .482), (-1.818, .308), (-1.845, 0), (-1.818, -.308), (-1.755, -.482), (-1.530, -.676), (-1.40, -.616), (-1.228, -.465), (-1.165, -.19)], 4)
SIDEW = smooth_loop([(.178, .878), (.178, .878), (.060, .930), (-.045, .974), (-.184, 1.055), (-.297, 1.113), (-.444, 1.160), (-.59, 1.188), (-.713, 1.196), (-.858, 1.183), (-.992, 1.144), (-1.10, 1.093), (-1.205, 1.034), (-1.30, .978), (-1.30, .978), (-.94, .946), (-.75, .930), (-.39, .902), (0, .884)], 4)
FAR = None; LINING = []; DX, DY, SEAT = -.72, .040, .36
def canopy():
    c = shell(*cage(len(CX) - 1, len(CA) - 1, 4, ctop, cskirt), 2, "paint"); smooth = Mesh(c.P, c.N, c.T, c.S, c.U)
    top_ = lambda P: -.250 - .25 * P[:, 2] ** 2 - P[:, 0]; head = lambda P: np.maximum.reduce([top_(P), P[:, 2] - PILLAR(P[:, 1])]); c.cut(head, "gloss", size=.025); c.cut(lambda P: np.maximum.reduce([head(P) + .014, P[:, 0] - SCREEN(P[:, 2]) + .020]), "window", size=.03)
    sw = lambda P: np.maximum(sdf(SIDEW, P[:, 0], P[:, 1]), .40 - P[:, 2]); c.cut(sw, "gloss", ["paint"], .020); post = lambda P: abs(P[:, 0] + .985 - .22 * (1.146 - P[:, 1])) - .016
    c.cut(lambda P: np.maximum.reduce([sw(P) + .011, -post(P)]), "window", ["gloss"], .012)
    gl = lambda P: np.where((P[:, 1] > .92) & (P[:, 0] < -1.0), sdf(GLASS, P[:, 0], P[:, 2]), 9.); c.cut(gl, "gloss", size=.022); c.cut(lambda P: gl(P) + .018, "window", size=.022)
    LINING[:] = [lining(c, lambda p: (p[:, 0] > -1.30) & (p[:, 1] > .88))]
    return c.clean(), smooth

def cabin(top):
    m = Mesh()
    for q in LINING: m.add(q)
    rim = path((.55, 0), (.55, .25), (.53, .45), (.46, .60), (.32, .71), (.1, .755), (-.3, .765), (-.7, .745), (-1.0, .71), (-1.3, .68), (-1.5, .62), n=4)
    m.add(tub(rim, lambda x: float(SIDEY(min(x, .30))) - .040)); m.add(facing(grid([[(x, float(SIDEY(x)) + dy, float(SIDEB(x)) - dz) for dy, dz in ((-.05, .085), (.006, .036), (.016, .018))] for x in (.17, .05, -.15, -.35, -.55, -.75, -.95)], "trim"), (-.5, 2, 0)))
    m.add(facing(grid([[(x, y, z) for x, y in ((.55, .16), (-.2, .16), (-1.12, .16))] for z in (0, .3, .72)], "dark"), (0, 2, 0))); m.add(facing(grid([[(x, y, z) for x, y in ((-1.10, .16), (-1.16, .55), (-1.24, .90), (-1.45, .92), (-1.72, .93))] for z in (0, .2, .4, .60)], "trim"), (.4, 1.8, 0)))
    m.add(dash(SCREEN, (0, .15, .3, .42, .54, .66), .73 + DX, .850)); m.add(box((-1.05, .16, 0), (.05, .50, .115), "dash")); m.add(tube([(-.40, .49, .0), (-.39, .56, .0)], .012, "steel", 8))
    q = seat(DX, DY, SEAT, False); q.S[q.S == "seat"] = "hide"; m.add(q)
    return m, driver(DX, DY, -SEAT, "red").add(wiper(top, path((.580, -.05), (.565, .16), (.535, .30)), path((.578, .08), (.555, .28), (.475, .50))))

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

def extras(clean, roof):
    ray = finder(clean, roof, flipz(clean), flipz(roof)); body = finder(clean); top = lambda x, z: ray((x, 3, max(abs(z), .002)), (0, -1, 0))[1]; low = lambda x, z: body((x, 3, max(z, .002)), (0, -1, 0))[1]; m, fine, one = Mesh(), Mesh(), Mesh()
    hit = lambda o, d: ray(tuple(o), tuple(d)); out = lambda x, y: body((x, y, 3), (0, 0, -1))[2]; face_ = lambda y, z: body((4, y, max(z, .002)), (-1, 0, 0))[0]; back_ = lambda y, z: body((-4, y, max(z, .002)), (1, 0, 0))[0]
    m.add(facing(grid([[(x, y, z) for x, y in ((q, .185), (.3, .140), (-1.60, .150), (-1.85, .22))] for z, q in ((0, 2.18), (.4, 2.09), (.66, 1.90), (.76, 1.72))], "dark"), (0, -9, 0)))
    # inside the wheel openings
    for poly, zi in ((WELLF, .52), (WELLR, .50)):
        cx = FX if poly is WELLF else RX; arc = [(x + .012 * np.sign(x - cx), max(y, float(LOW(x)) + .012) + (.010 if y > .3 else 0)) for x, y in poly]; rows = [[(x, min(y, float(low(x, z)) - .016), z) for x, y in arc] for z in (.91, .80, .70, .60, zi)]; m.add(grid(rows, "dark")); m.add(grid([[(x, min(y, float(LOW(x)) + .012), zi) for x, y, _ in rows[-1]], rows[-1]], "dark"))
    # the bar across the grille, its curved struts, small posts under it
    bar = path((2.262, .216, 0), (2.248, .219, .19), (2.196, .227, .37), (2.128, .234, .51), (2.044, .243, .655), (1.955, .249, .795), n=5); bar[:, 0] = [face_(.262, z) - .004 - .012 * np.clip((z - .70) / .09, 0, 1) for z in bar[:, 2]]; m.add(outward(grid([[(x + a, y + b, z) for a, b in ((-.03, .006), (.000, .008), (.006, .004), (.006, -.003), (.000, -.007), (-.03, -.006))] for x, y, z in bar], "paint", closed=True, caps=True)))
    for z in (.37, .655): x = float(np.interp(z, bar[:, 2], bar[:, 0])); m.add(outward(prism([(x - .035, .200), (x - .004, .198), (x - .002, .232), (x - .035, .235)], lambda u, v, w: (u, v, z - .008 + w), "paint", .016)))
    st = path((2.200, .392, .262), (2.196, .352, .318), (2.182, .300, .352), (2.168, .235, .371), n=5); m.add(outward(grid([[(x + a, y, z + b) for a, b in ((-.045, .010), (.0, .012), (.012, 0), (.0, -.012), (-.045, -.010))] for x, y, z in st], "paint", closed=True, caps=True)))
    # the blade in the slot beside the nose
    fin = [(2.105, .562, .205, .055), (2.094, .562, .24, .060), (2.070, .563, .30, .060), (2.040, .565, .37, .055), (2.012, .568, .430, .040), (1.985, .572, .465, .012)]; m.add(outward(grid([[(x + a * d - d * .5, y + b, z) for a, b in ((-.5, .002), (0, .010), (.5, .001), (.48, -.006), (0, -.006), (-.5, -.004))] for x, y, z, d in fin], "paint", closed=True, caps=True)))
    # star in the nose, on the boot lid and in the wheels
    def star(at, right, up_, h, slot="steel", s0=.0):
        at, right, up_ = np.array(at, float), np.array(right, float), unit(np.array([up_], float))[0]; way = np.cross(right, up_); put = lambda u, v, d: at + right * u * h + up_ * v * h + way * d; see = tuple(at + 5 * way); t = np.linspace(0, 2 * np.pi, 41); g = Mesh()
        g.add(facing(grid([[put(q * np.sin(a), q * np.cos(a), d * h) for a in t] for q, d in ((1.0, -.05), (1.0, .05), (.965, .08), (.92, .05), (.915, -.04))], slot), see))
        for k in range(3):
            c, s = np.cos(k * 2 * np.pi / 3), np.sin(k * 2 * np.pi / 3); turn = lambda u, v, d: put(u * c + v * s, -u * s + v * c, d * h); tip, mid = turn(0, .94, .02), turn(0, 0, .16)
            for e in (1, -1): p = turn(e * .135, .078, .0); q = Mesh(np.array([mid, tip, p]), None, np.array([(0, 1, 2)]), slot); q.N = q.normals(); g.add(facing(q, see))
        return g
    c0 = np.array([*(STAR - .004 * SN), 0]); one.add(star(c0, (0, 0, -1), (-SD[0], -SD[1], 0), .094))
    # bonnet vents: silver louvres and two long blades each side
    for x0, x1 in ((.70, .75), (.76, .81), (.82, .87), (.88, .93), (.94, .98)): m.add(facing(grid([[(x1, top(x1, z) - .034, z), (x0 + .004, top(x0, z) - .006, z)] for z in np.linspace(.275, .62 if x1 < .9 else .56, 7)], "paint"), (0, 9, .4)))
    for z0, x0, x1 in ((.365, .640, 1.03), (.505, .600, 1.02)):
        rows = []
        for t in np.linspace(0, 1, 9): x = x0 + (x1 - x0) * t; w = .011 * np.sin(np.pi * t) ** .7 + .0008; h_ = .014 * np.sin(np.pi * t) ** .8 + .001; z = z0 + .02 * (t - .5); y = top(x, z); rows.append([(x, y - .03, z - w), (x, y + h_ * .4, z - w), (x, y + h_, z), (x, y + h_ * .4, z + w), (x, y - .03, z + w)])
        m.add(outward(grid(rows, "paint", closed=True, caps=True)))
    # side vents: four panels that step inwards, two blades across them
    G = np.array(GILL); hi_ = line([(x, y) for x, y in ((.20, .718), (.284, .714), (.45, .704), (.62, .692), (.78, .685), (.885, .675), (.915, .655))]); lo_ = line([(.20, .371), (.40, .365), (.54, .362), (.635, .369), (.715, .390), (.785, .426), (.852, .488), (.900, .555), (.918, .60)])
    cuts = [lambda y: .229 + .056 * (y - .37) / .345, lambda y: .435 + .076 * (y - .365) / .333, lambda y: .554 + .091 * (y - .367) / .319, lambda y: .686 + .097 * (y - .39) / .293, lambda y: .925]
    for k in range(4):
        rows = []
        for v in np.linspace(.36, .715, 15):
            r = []
            for t in np.linspace(0, 1, 5):
                x = cuts[k](v) + (cuts[k + 1](v) - cuts[k](v)) * t; y = float(np.clip(v, lo_(x) - .004, hi_(x) + .004)); r.append((x, y, out(x, y) - .005 - .046 * t ** 1.2 if k else out(x, y) - .001 - .050 * t ** 1.2))
            rows.append(r)
        m.add(facing(grid(rows, "paint"), (.4, .5, 9)))
    for (x0, y0), (x1, y1) in (((.312, .610), (.998, .582)), ((.297, .494), (.924, .466))):
        rows = []
        for t in np.linspace(0, 1, 13): x = x0 + (x1 - x0) * t; w = np.sin(np.pi * t) ** .6; y = y0 + (y1 - y0) * t + .004 * w; z = out(x, y); d = .016 * w + .001; e = .007 * w + .0012; rows.append([(x, y - e * .8, z - .050 * w - .002), (x, y - e, z + d * .4), (x, y, z + d), (x, y + e, z + d * .4), (x, y + e * .8, z - .050 * w - .002)])
        m.add(outward(grid(rows, "paint", closed=True, caps=True)))
    words(one, hit, "MCLAREN", "ink", (.385, .741, 1.2), (-1, 0, 0), (0, 1, 0), .017, 1.3, (0, 0, -1), shear=.3, bold=.03, lift=.003); words(one, hit, "MCLAREN", "ink", (.385, .741, -1.2), (1, 0, 0), (0, 1, 0), .017, 1.3, (0, 0, 1), shear=.3, bold=.03, lift=.003)
    # two exhausts in each side
    for x, y in ((.535, .214), (.672, .204)):
        look = unit(np.array([(-.30, -.10, 1.)]))[0]; u = unit(np.array([np.cross((0, 1, 0), look)]))[0]; v = np.cross(look, u); c = np.array((x, y, out(x, max(y, .22)) - .010)); t = np.linspace(0, 2 * np.pi, 25); ring = lambda d, r: [tuple(c + look * d + u * r * 1.25 * np.cos(q) + v * r * .95 * np.sin(q)) for q in t]; see = tuple(c + 5 * look)
        m.add(facing(grid([ring(-.07, .0405), ring(-.004, .0405), ring(.002, .038), ring(-.002, .034)], "exh"), see)); m.add(facing(grid([ring(-.002, .034), ring(-.055, .033), ring(-.056, .001)], "dark"), see))
    # tail: badge, script, plate, reversing lamps, black diffuser with six fins
    one.add(star((back_(.918, .002) - .006, .918, 0), (0, 0, 1), (.0, 1, 0), .046)); words(one, hit, "SLR", "steel", (-2.6, .902, -.455), (0, 0, 1), (0, 1, 0), .028, 1.9, (1, 0, 0), bold=.03, lift=.007)
    m.add(outward(prism([(-2.232, .722), (-2.256, .722), (-2.239, .848), (-2.215, .848)], lambda u, v, w: (u, v, w), "black", .150))); words(one, None, "SLR", "white", (-2.2520, .785, 0), (0, 0, 1), (.13, 1, 0), .055, 1.7, bold=.04)
    edgey = line([(0, .386), (.122, .380), (.299, .362), (.449, .340), (.597, .312), (.712, .284), (.79, .250)]); zs = (0, .12, .24, .36, .48, .60, .70, .765); P = [(min(back_(float(edgey(z)) + .006, z), -1.90), float(edgey(z)), z) for z in zs]
    m.add(facing(grid([[(x + .004, y + .010, z), (x + .035, y - .012, z), (x + .16, y - .075 * min(1, y / .3), z), (x + .55, .150, z)] for x, y, z in P], "black"), (-9, -2, 0)))
    for z in (.105, .315, .525): x, y = back_(float(edgey(z)) + .006, z), float(edgey(z)); m.add(outward(prism([(x + .010, y + .004), (x + .040, y - .070), (x + .075, y - .118), (x + .115, y - .135), (x + .50, .135), (x + .50, y)], lambda u, v, w: (u, v, z - .007 + w), "black", .014)))
    # tail lamps: two rows of light in a bright hook on red glass
    side_ = lambda x, y: body((x, y, 3), (0, 0, -1))
    def on_tail(pts, w, slot, lift, taper=None):
        rows = []
        for n, (y, z) in enumerate(pts): q = w * (1 if taper is None else taper[n]); rows.append([(back_(y + d, z) - lift, y + d, z) for d in (-q, -q * .5, q * .5, q)])
        return facing(grid(rows, slot), (-9, .8, 3))
    zz = np.linspace(.565, .815, 9); fine.add(on_tail([(.846 + .02 * (z - .565), z) for z in zz], .011, "white", .0045, [1, 1, 1, 1, 1, 1, .9, .7, .1])); zz = np.linspace(.520, .775, 9); fine.add(on_tail([(.779 + .02 * (z - .52), z) for z in zz], .011, "white", .0045, [1, 1, 1, 1, 1, 1, .9, .7, .1]))
    fine.add(facing(grid([[(back_(y, z + d) - .0045, y, z + d) for d in (-.012, .012)] for y, z in ((.857, .570), (.835, .556), (.812, .541), (.790, .528), (.768, .522))], "white"), (-9, .8, 3)))
    for k in range(13): z = .572 + .0165 * k; y = .846 + .02 * (z - .565); fine.add(facing(grid([[(back_(y + .0052 * q * np.sin(t), z + .0060 * q * np.cos(t)) - .0062, y + .0052 * q * np.sin(t), z + .0060 * q * np.cos(t)) for t in np.linspace(0, 2 * np.pi, 9)] for q in (1, .01)], "steel2"), (-9, .8, 3)))
    for k in range(12): z = .532 + .0165 * k; y = .779 + .02 * (z - .52); fine.add(facing(grid([[(back_(y + .0052 * q * np.sin(t), z + .0060 * q * np.cos(t)) - .0062, y + .0052 * q * np.sin(t), z + .0060 * q * np.cos(t)) for t in np.linspace(0, 2 * np.pi, 9)] for q in (1, .01)], "steel2"), (-9, .8, 3)))
    # fuel flap, on the right side only
    fr = [[] for _ in range(37)]
    for i, t in enumerate(np.linspace(0, 2 * np.pi, 37)):
        for q in (.076, .0735): x, z = -1.475 + q * np.cos(t), .792 + q * 1.22 * np.sin(t); p = body((x, 3, min(z, .905)), (0, -1, 0)); fr[i].append((x, p[1] + .0025, min(z, .905)))
    one.add(facing(grid(fr, "seam"), (-1.5, 9, 4)))
    # mirrors: an egg on two thin arms
    mir = lambda x, q: [(x, 1.008 + .062 * q * np.sin(t), .872 + (.082 if np.cos(t) > 0 else .092) * q * np.cos(t)) for t in np.linspace(0, 2 * np.pi, 28, endpoint=False)]
    m.add(outward(grid([mir(.004, .10), mir(-.002, .38), mir(-.018, .66), mir(-.045, .88), mir(-.080, .99), mir(-.115, 1.0), mir(-.140, .95)], "paint", closed=True, caps=True))); m.add(facing(grid([[(-.1415, y, z) for _, y, z in mir(0, .88) + mir(0, .88)[:1]], [(-.1415, 1.008, .868)] * 29], "mirror"), (-9, 1, .9)))
    for a, b_ in (((.150, .880, .790), (-.045, .985, .850)), ((.095, .882, .797), (-.085, .972, .855))): m.add(outward(tube([a, tuple((np.array(a) * .45 + np.array(b_) * .55) + [0, .004, 0]), b_], [.014, .010, .010], "paint", 8)))
    # inside the front lamps: a big and a small projector, each with a round light above it
    look = (1, .02, .22)
    for y, z, r in ((.588, .712, .053), (.570, .553, .043)):
        c = np.array([min(face_(y, z), 2.2) - .070, y, z]); fine.add(beam(c, look, r)); fine.add(collar(c, look, r)); d = np.array(look) / np.linalg.norm(look); fine.add(outward(tube([c - .03 * d, c + .004 * d], [r * 1.36, r * 1.26], "steel", 24)))
    for y, z, r in ((.676, .752, .037), (.646, .572, .031)): c = np.array([min(face_(y, z), 2.2) - .055, y, z]); fine.add(cup(c, look, r))
    # round lights in the bumper
    c = np.array([face_(.363, .677), .363, .677]); d = unit(np.array([(1, 0, .55)]))[0]; u = unit(np.array([np.cross((0, 1, 0), d)]))[0]; ring = lambda k, r: [tuple(c + d * k + u * r * np.cos(t) + np.array((0, 1, 0)) * r * np.sin(t)) for t in np.linspace(0, 2 * np.pi, 25)]
    m.add(facing(grid([ring(-.02, .031), ring(.004, .031), ring(.007, .027), ring(.003, .023)], "paint"), tuple(c + 5 * d))); m.add(facing(grid([ring(.003, .023), ring(-.004, .021)], "gloss"), tuple(c + 5 * d))); m.add(facing(grid([ring(.001, .020), ring(.005, .010), ring(.006, .001)], "lens2"), tuple(c + 5 * d)))
    inside, his = cabin(top); fine.add(inside); one.add(his)
    global FAR; FAR = Mesh(); loop = np.array(LAMP)[::3]; cz, cy = .672, .605
    FAR.add(facing(grid([[(min(face_(cy + (y - cy) * q, cz + (z - cz) * q), 2.2) - .030, cy + (y - cy) * q, cz + (z - cz) * q) for z, y in list(loop) + [loop[0]]] for q in (.96, .64, .32, .02)], "housing"), (9, .6, .6)))
    def spot(y, z, r0, r1, slot, d, n=15): P = lambda q, t: (y + q * np.sin(t), z + q * np.cos(t)); return facing(grid([[(min(face_(*P(q, t)), 2.2) - d, *P(q, t)) for t in np.linspace(0, 2 * np.pi, n)] for q in (r0, r1)], slot), (9, y, z + 2))
    for y, z, r in ((.588, .705, .050), (.570, .553, .040)): FAR.add(spot(y, z, r, r * .78, "dark", .017)); FAR.add(spot(y, z, r * .78, .0005, "lens", .015))
    for y, z, r in ((.670, .745, .030), (.642, .572, .025)): FAR.add(spot(y, z, r, .0005, "steel2", .017, 11))
    s = star(np.array([*(STAR + .010 * SN), 0]), (0, 0, -1), (-SD[0], -SD[1], 0), .094); s = Mesh(s.P, s.N, s.T[s.P[s.T][:, :, 2].mean(1) > 1e-4], s.S[s.P[s.T][:, :, 2].mean(1) > 1e-4]); s.P[:, 2] = np.maximum(s.P[:, 2], 0); FAR.add(s)
    m.P[:, 2] = np.maximum(m.P[:, 2], 0); return m, fine, one

def wheel(R, w, hi):                                               # about the hub, outer face towards +z: nine broad spokes that lean a little, as on a turbine
    n, lip, z = 72 if hi else 28, .253, w / 2; back = z - .022; m = Mesh()
    m.add(lathe([(lip - .004, z - .014), (lip + .008, z - .003), (R - .026, z), (R - .012, z - .008), (R - .003, z - .024), (R, z - .05), (R, -z + .04), (R - .01, -z + .012), (lip, -z)] if hi else [(lip, z - .008), (R - .02, z), (R, z - .03), (R, -z + .02), (lip, -z)], "tyre", n))
    m.add(lathe([(lip + .003, z - .008), (lip - .002, z - .002), (lip - .012, z - .004), (lip - .015, z - .014), (lip - .020, z - .034)] if hi else [(lip + .002, z - .006), (lip - .012, z - .006), (lip - .024, z - .06), (lip - .034, -z + .06)], "rim", n)); m.add(lathe([(lip - .03, -z + .05), (.02, -z + .05)], "dark", n // 2))
    if hi: m.add(lathe([(lip - .020, z - .034), (lip - .026, z - .090), (lip - .034, -z + .05)], "barrel", n))
    for k in range(9):
        t0 = k * 2 * np.pi / 9 + np.pi / 2; rows = []
        for r, half, dz, th in (((.050, .0180, -.028, .030), (.080, .0185, -.018, .036), (.110, .0195, -.012, .038), (.150, .0205, -.009, .036), (.190, .0205, -.007, .032), (.220, .0190, -.006, .027), (lip - .013, .0165, -.006, .022)) if hi else ((.050, .0150, -.030, .030), (.140, .0150, -.010, .034), (lip - .014, .0165, -.007, .020))):
            off = .034 * np.sin(np.pi * np.clip((r - .05) / .19, 0, 1) ** .9) - .010 * (r - .05) / .19; c, s = np.cos(t0), np.sin(t0); r_ = np.sqrt(max(r * r - off * off, 0)); rows.append([(r_ * c - (off + a * half) * s, r_ * s + (off + a * half) * c, back + dz + b * th) for a, b in ((-1.0, -1), (-1, -.45), (-.55, 0), (.25, -.06), (1, -.55), (1.0, -1))])
        g = grid(rows, "rim", closed=True); g = g if (g.N[:, 2] * (g.P[:, 2] - back + .01)).sum() > 0 else Mesh(g.P, -g.N, g.T[:, ::-1], g.S); m.add(flat(g, 62))
    m.add(outward(tube([(0, 0, back - .07), (0, 0, back - .030), (0, 0, back - .022)], [.076, .074, .066], "rim", 30 if hi else 10)))
    m.add(outward(tube([(0, 0, back - .03), (0, 0, back - .012), (0, 0, back - .009)], [.033, .032, .029], "steel2", 24 if hi else 6)))
    if hi:
        for k in range(5): t = k * 2 * np.pi / 5 + np.pi / 2 + np.pi / 5; m.add(outward(tube([(.053 * np.cos(t), .053 * np.sin(t), back - .04), (.053 * np.cos(t), .053 * np.sin(t), back - .020)], .0095, "dark", 6)))

        zb = back + .022; m.add(brake(zb, R=.198, r=.10, grooves=0)); t0 = np.pi * (w < .3)
        m.add(flat(outward(grid([[(q * np.cos(t0 + t), q * np.sin(t0 + t), zb - d) for q, d in ((.100, .155), (.100, .078), (.130, .068), (.190, .068), (.212, .080), (.212, .155))] for t in np.linspace(-.47, .47, 10)], "caliper", closed=True, caps=True))))
    return m

MATS = {**PC_MATS, "paint": dict(c="#b3b5b8", r=.26, m=.45, paint=1), "gloss": dict(c="#0d0e10", r=.22, m=.05), "red": dict(c="#B01018", r=.38, m=.0), "black": dict(c="#121315", r=.48, m=.05), "seam": dict(c="#3a3c40", r=.6, m=0), "ink": dict(c="#0c0d0f", r=.4, m=0), "rim": dict(c="#b9bbbe", r=.28, m=.45), "barrel": dict(c="#4c4f54", r=.42, m=.4), "steel2": dict(c="#73767b", r=.3, m=.6), "hide": dict(c="#26272a", r=.7, m=0), "housing": dict(c="#a4a8ae", r=.24, m=.45), "exh": dict(c="#c9cbce", r=.2, m=.6), "caliper": dict(c="#b3121a", r=.35, m=.1), "mirror": dict(c="#20242a", r=.10, m=.6), "disc": dict(c="#55585d", r=.4, m=.35), "tail": dict(c="#4a080c", r=.12, m=0), "tail3": dict(c="#a01014", r=.15, m=0), "vent": dict(c="#505358", r=.5, m=.2), "lens2": dict(c="#c9ccd0", r=.15, m=.1)}

if __name__ == "__main__":
    glow = [[x + MOVE, y, s * z, .06, .03] for x, y, z in ((-2.19, .846, .60), (-2.10, .80, .72)) for s in (1, -1)]
    build("pc/slr", "Mercedes-Benz SLR McLaren, for a detailed view", dict(L=L, W=W, foot=.70, wsX=.60 + MOVE, glow=glow, mats=MATS), bodywork, canopy, extras, wheel,
        front=FRONT, rear=REAR, hi=(23000, 4600), lo=(5600, 1000, 2400), crease=1.7, move=MOVE, clear=True, far=lambda: FAR)
