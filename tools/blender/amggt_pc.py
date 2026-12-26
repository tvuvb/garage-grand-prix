"""Mercedes-AMG GT 63 PRO for the PC version: shaped from points measured in photos and written to js/models/pc/amggt.js.

    venv/bin/python tools/blender/amggt_pc.py [--view FILE.json]          (set up as for one1.py)

Eleven photos of real cars were lined up with each other (wheels, lamps, window corners, number plates of known size), which gives the
position of each point in metres, to a centimetre or two. The curves below go through those points. The phone keeps its own lighter
model (amggt.py).
"""
import sys
from pathlib import Path
import bpy                                                        # first: mathutils comes with it
import numpy as np
sys.path.insert(0, str(Path(__file__).parent))
from pckit import *

L, W = 4.728, 1.984
FX, RX, FR, RR = 1.424, -1.276, 0.354, 0.358                      # axles and tyre radii
FRONT, REAR = (FX, FR, .826, .285), (RX, RR, .820, .300)
MOVE = -.030                                                      # the finished car slides back this much, so that nose and tail are equally far from the middle

# ── lower body: a long bonnet with two raised edges, an upright nose and round haunches ──
XS = [2.33, 2.25, 2.12, 1.96, 1.78, 1.60, 1.424, 1.20, .92, .60, .25, -.10, -.45, -.76, -1.02, -1.276, -1.52, -1.72, -1.84, -1.96, -2.10]
A = [0, .26, .48, .66, .80, .91, 1]
HALF = curve([(1.90, .90), (1.75, .905), (1.6, .910), (1.424, .905), (1.1, .878), (.67, .86), (0, .865), (-.6, .875), (-1.0, .90), (-1.276, .922), (-1.5, .900), (-1.70, .855)])
LINES = [curve([(2.375, .610), (2.35, .636), (2.29, .682), (2.2, .719), (2, .778), (1.8, .816), (1.6, .847), (1.5, .861), (1.2, .897), (0.95, .920), (0.5, .930), (0, .930), (-0.6, .930), (-1.3, .930), (-1.6, .965), (-1.72, .992), (-1.8, 1.001), (-1.86, .994), (-1.93, .975), (-2.066, .930), (-2.13, .910)]),
    curve([(2.345, .600), (2.32, .632), (2.25, .687), (2.15, .729), (1.95, .787), (1.85, .808), (1.7, .836), (1.6, .852), (1.4, .879), (1.1, .910), (0.9, .920), (0.5, .925), (0, .930), (-0.6, .930), (-1.3, .930), (-1.6, .962), (-1.72, .988), (-1.8, .997), (-1.86, .990), (-1.93, .971), (-2.05, .925), (-2.1, .905)]),
    curve([(2.29, .577), (2.2, .652), (2.1, .717), (1.95, .785), (1.85, .815), (1.7, .843), (1.6, .861), (1.4, .894), (1.1, .914), (0.9, .920), (0.5, .920), (0, .930), (-0.6, .940), (-1.3, .950), (-1.6, .956), (-1.72, .968), (-1.8, .972), (-1.87, .957), (-1.96, .923), (-2.05, .892)]),
    curve([(2.2, .586), (2.1, .662), (2, .731), (1.91, .773), (1.77, .804), (1.6, .835), (1.43, .859), (1.2, .881), (0.9, .905), (0.67, .918), (0.3, .925), (0, .935), (-0.6, .960), (-1, .965), (-1.3, .965), (-1.65, .950), (-1.78, .940), (-1.86, .918), (-1.97, .880)]),
    curve([(2.1, .535), (2, .631), (1.91, .709), (1.8, .758), (1.61, .811), (1.43, .842), (1.2, .872), (0.9, .898), (0.67, .914), (0.3, .925), (0, .935), (-0.6, .962), (-1, .965), (-1.3, .960), (-1.6, .938), (-1.76, .900), (-1.88, .866)]),
    curve([(2.03, .565), (1.95, .645), (1.87, .712), (1.79, .756), (1.6, .800), (1.424, .815), (1.2, .840), (.9, .872), (.67, .890), (.3, .905), (0, .915), (-.6, .945), (-1.0, .950), (-1.3, .940), (-1.52, .908), (-1.68, .878), (-1.79, .852)]),
    curve([(1.90, .625), (1.86, .656), (1.78, .697), (1.72, .730), (1.6, .765), (1.424, .785), (1.2, .795), (.9, .815), (.67, .835), (.3, .845), (0, .850), (-.6, .868), (-1.0, .885), (-1.276, .885), (-1.52, .855), (-1.70, .825)])]
ENDS = [(2.375, -2.13), (2.345, -2.10), (2.29, -2.04), (2.20, -1.96), (2.10, -1.875), (2.03, -1.79), (1.90, -1.70)]      # x of the front and rear edge of each line
K = 8; DOWN = np.linspace(0, 1, K + 1)
# side: height and half width of each level under the edge, front to back
SY = [None] + [curve(q) for q in ([(1.9, .56), (1.424, .75), (.67, .79), (-.6, .82), (-1.276, .82), (-1.76, .77)], [(1.9, .49), (1.424, .68), (.67, .72), (-.6, .74), (-1.276, .73), (-1.76, .69)], [(1.9, .42), (1.424, .58), (.67, .61), (-.6, .63), (-1.276, .63), (-1.76, .60)],
    [(1.9, .35), (1.424, .47), (.67, .50), (-.6, .52), (-1.276, .52), (-1.76, .51)], [(1.9, .28), (1.424, .37), (.67, .39), (-.6, .42), (-1.276, .42), (-1.76, .42)], [(1.9, .22), (1.424, .29), (.67, .315), (-.6, .33), (-1.276, .34), (-1.76, .34)], [(1.9, .18), (1.424, .23), (.67, .255), (-.6, .26), (-1.276, .28), (-1.76, .30)], [(1.9, .15), (1.424, .19), (.67, .20), (-.6, .20), (-1.276, .22), (-1.76, .25)])]
SZ = [None] + [curve(q) for q in ([(1.9, .918), (1.7, .945), (1.424, .957), (1.0, .920), (.67, .888), (.2, .878), (-.2, .880), (-.6, .895), (-.95, .945), (-1.276, .966), (-1.55, .928), (-1.72, .872)], [(1.9, .927), (1.7, .956), (1.424, .966), (1.0, .940), (.67, .913), (.2, .903), (-.2, .903), (-.6, .915), (-.95, .960), (-1.276, .982), (-1.55, .955), (-1.72, .897)],
    [(1.9, .932), (1.7, .960), (1.424, .966), (1.0, .938), (.67, .915), (.2, .907), (-.2, .907), (-.6, .916), (-.95, .957), (-1.276, .981), (-1.55, .966), (-1.73, .902)], [(1.9, .928), (1.7, .958), (1.424, .962), (1.0, .932), (.67, .907), (.2, .900), (-.2, .900), (-.6, .903), (-.95, .948), (-1.276, .978), (-1.55, .964), (-1.73, .902)],
    [(1.9, .922), (1.7, .955), (1.424, .958), (1.0, .931), (.67, .908), (.2, .897), (-.2, .898), (-.6, .902), (-.95, .945), (-1.276, .970), (-1.55, .950), (-1.73, .898)], [(1.9, .918), (1.7, .950), (1.424, .955), (1.0, .926), (.67, .896), (.2, .880), (-.2, .880), (-.6, .886), (-.95, .938), (-1.276, .965), (-1.55, .945), (-1.72, .888)],
    [(1.9, .925), (1.7, .945), (1.424, .95), (1.0, .895), (.67, .848), (.2, .825), (-.2, .825), (-.6, .845), (-.95, .925), (-1.276, .955), (-1.55, .935), (-1.71, .875)], [(1.9, .930), (1.7, .94), (1.424, .94), (1.0, .85), (.67, .80), (.2, .79), (-.2, .79), (-.6, .81), (-.95, .90), (-1.276, .94), (-1.55, .92), (-1.70, .86)])]
# nose and tail: (height, x, half width) down each line, from its edge to the bottom
FACE = [[(.610, 2.375, 0), (.5, 2.391, 0), (.4, 2.396, 0), (.3, 2.394, 0), (.22, 2.382, 0), (.15, 2.360, 0)], [(.600, 2.345, .234), (.5, 2.362, .235), (.4, 2.367, .236), (.3, 2.363, .236), (.22, 2.348, .236), (.15, 2.325, .235)],
    [(.575, 2.290, .432), (.5, 2.293, .436), (.4, 2.292, .44), (.3, 2.286, .443), (.22, 2.272, .445), (.15, 2.250, .445)], [(.580, 2.200, .575), (.53, 2.213, .590), (.42, 2.228, .600), (.3, 2.222, .605), (.22, 2.224, .605), (.15, 2.226, .605)],
    [(.530, 2.100, .705), (.48, 2.142, .713), (.42, 2.170, .717), (.3, 2.168, .724), (.22, 2.178, .725), (.15, 2.190, .720)], [(.565, 2.024, .810), (.48, 2.068, .815), (.42, 2.076, .814), (.34, 2.056, .834), (.24, 2.040, .850), (.15, 2.080, .826)], [(.625, 1.90, .90), (.5, 1.925, .918), (.4, 1.945, .918), (.3, 1.950, .912), (.22, 1.935, .910), (.15, 1.925, .918)]]
BACK = [[(.910, -2.130, 0), (.878, -2.168, 0), (.842, -2.196, 0), (.812, -2.212, 0), (.76, -2.286, 0), (.70, -2.320, 0), (.65, -2.322, 0), (.59, -2.306, 0), (.48, -2.272, 0), (.38, -2.268, 0), (.30, -2.245, 0), (.25, -2.222, 0)],
    [(.905, -2.10, .24), (.842, -2.170, .245), (.80, -2.188, .25), (.75, -2.258, .25), (.69, -2.290, .25), (.62, -2.278, .25), (.48, -2.248, .25), (.38, -2.248, .25), (.30, -2.228, .25), (.25, -2.206, .25)], [(.892, -2.040, .44), (.838, -2.122, .455), (.760, -2.155, .47), (.70, -2.205, .47), (.62, -2.214, .47), (.48, -2.203, .47), (.38, -2.208, .47), (.30, -2.194, .47), (.25, -2.176, .47)],
    [(.880, -1.960, .595), (.835, -2.045, .61), (.737, -2.086, .620), (.69, -2.130, .63), (.62, -2.142, .63), (.55, -2.145, .63), (.45, -2.150, .635), (.36, -2.158, .635), (.29, -2.148, .635), (.25, -2.134, .635)], [(.866, -1.875, .710), (.832, -1.920, .72), (.74, -1.980, .722), (.69, -2.020, .73), (.6, -2.050, .735), (.50, -2.072, .74), (.40, -2.090, .745), (.30, -2.082, .745), (.25, -2.070, .740)],
    [(.852, -1.790, .800), (.832, -1.808, .80), (.74, -1.850, .795), (.68, -1.885, .80), (.6, -1.918, .815), (.50, -1.945, .822), (.40, -1.955, .822), (.30, -1.950, .810), (.25, -1.942, .795)], [(.825, -1.70, .855), (.77, -1.715, .872), (.69, -1.725, .893), (.6, -1.732, .900), (.5, -1.738, .900), (.42, -1.745, .893), (.34, -1.750, .878), (.25, -1.750, .852)]]
def drop(pts, k):                                                 # k-th level down such a line
    p = np.array(pts); y = p[0, 0] + (p[-1, 0] - p[0, 0]) * DOWN[k]; return float(curve([(-a, b) for a, b in p[:, :2]])(-y)), y, float(curve([(-a, c) for a, _, c in p])(-y))
def btop(i, j):
    a = A[j]; I = len(XS) - 1; f, r = ENDS[j]; x = XS[i]; t = np.clip((x - .9) / (XS[0] - .9), 0, 1) ** 1.5; x += (f - XS[0]) * t; t = np.clip((-.9 - x) / (-.9 - XS[-1]), 0, 1) ** 1.5; x += (r - XS[-1]) * t; x = f if i == 0 else r if i == I else x
    return x, float(LINES[j](x)), a * float(HALF(x)) if 0 < i < I else (FACE if i == 0 else BACK)[j][0][2]
def bskirt(i, j, k):
    I, J = len(XS) - 1, len(A) - 1
    if i == 0: return drop(FACE[j], k)
    if i == I: return drop(BACK[j], k)
    x, y, z = btop(i, j); return x, float(SY[k](x)), float(SZ[k](x))

# ── cabin: set far back, one long arc from the windscreen to the tail ──
CX = [.25, .08, -.15, -.42, -.75, -1.05, -1.35, -1.62, -1.85, -2.07]
CA = [0, .3, .6, .83, 1]
CHALF = curve([(.25, .60), (.08, .60), (-.15, .588), (-.42, .574), (-.75, .562), (-1.05, .557), (-1.35, .53), (-1.62, .47), (-1.85, .44), (-2.07, .43)])
CY = curve([(.25, 1.252), (.08, 1.302), (-.15, 1.336), (-.42, 1.346), (-.75, 1.322), (-1.05, 1.263), (-1.35, 1.178), (-1.62, 1.086), (-1.75, 1.041), (-1.85, .995), (-1.96, .92), (-2.07, .83)])
CDROP = curve([(.25, .040), (.08, .060), (-.15, .068), (-.42, .066), (-.75, .066), (-1.05, .070), (-1.35, .062), (-1.62, .050), (-2.07, .03)])
ROUND = curve([(0, 0), (.3, .05), (.6, .24), (.83, .60), (1, 1)])
BASEX, BASEY, BASEZ = curve([(0, .905), (.3, .885), (.6, .805), (.83, .700), (1, .59)]), curve([(0, .895), (.6, .900), (1, .908)]), curve([(0, 0), (.3, .28), (.6, .53), (.83, .68), (1, .762)])
FOOT = [.59, .33, -.02, -.40, -.76, -1.07, -1.36, -1.62, -1.85, -2.07]
SIDEB = curve([(.59, .762), (.3, .775), (-.1, .786), (-.67, .784), (-1.0, .76), (-1.3, .72), (-1.62, .66), (-2.07, .58)])
SIDEY = curve([(.59, .908), (.3, .918), (-.1, .935), (-.67, .966), (-1.0, .972), (-1.3, .965), (-1.62, .945), (-1.85, .890), (-2.07, .80)])
def ctop(i, j): a = CA[j]; x = CX[i] - (.10 * a ** 2.4 * (1 - i / 3) if i < 3 else 0); return x, float(CY(CX[i])) - float(ROUND(a) * CDROP(CX[i])), a * float(CHALF(x))
def cskirt(i, j, k):
    x, y, z = ctop(i, j); t = [0, .1, .4, .7, 1][k]; a = CA[j]; I = len(CX) - 1
    if i == I: return x - .05 * t, y - .06 * t, z * (1 + .2 * t)
    if i == 0 and j < len(CA) - 1: bx, by, bz = (float(f(a)) for f in (BASEX, BASEY, BASEZ)); b = .022
    else: bx = FOOT[i]; by, bz = float(SIDEY(bx)), float(SIDEB(bx)); b = float(curve([(.6, .022), (0, .030), (-.40, .022), (-.75, .006), (-1.0, .010), (-1.4, .004), (-2, 0)])(bx))
    s = np.sin(np.pi * t); n = np.array([(bx - x) * (i == 0), bz - z]); n = n / max(np.hypot(*n), 1e-6); return x + (bx - x) * t + n[0] * b * s, y + (by - y) * t + b * s * .6, z + (bz - z) * t + n[1] * b * s

sharp = lambda *p: [q for q in p for _ in (0, 1)]              # corners that stay sharp in smooth_loop
# ── outlines ──
# Many openings lie on a corner of the car, so they are drawn as seen by someone standing at that corner: TURN(a) looks at the car from a
# degrees beside the x axis (behind the car for a > 90). An outline is given by its points in space and flattened on that view.
def TURN(a): a = np.radians(a); return np.array([np.cos(a), 0, np.sin(a)]), np.array([-np.sin(a), 0, np.cos(a)]) * (1 if a < 1.57 else -1)
class corner:
    def __init__(s, a, *pts, n=4, keep=.2): s.n, s.r = TURN(a); s.keep = keep; p = np.array(pts, float); s.poly = smooth_loop([tuple(q) for q in np.c_[p @ s.r, p[:, 1]]], n)
    def __call__(s, P): return np.maximum(sdf(s.poly, P[:, :3] @ s.r, P[:, 1]), s.keep - P[:, :3] @ s.n + .0)
    def span(s, u): c = [a + (b - a) * (u - a[0]) / (b[0] - a[0]) for a, b in zip(s.poly, np.roll(s.poly, -1, 0)) if (a[0] - u) * (b[0] - u) < 0]; y = [q[1] for q in c]; return min(y), max(y)      # bottom and top at u
    def hit(s, ray, u, y): p = ray(tuple(s.r * u + s.n * 5 + [0, y, 0]), tuple(-s.n)); return p                            # the point of the skin there
LAMP = corner(40, (2.193, .597, .566), (2.193, .597, .566), (2.162, .618, .573), (2.111, .639, .600), (2.024, .671, .643), (1.938, .700, .686), (1.845, .733, .742), (1.795, .753, .805), (1.742, .757, .855), (1.721, .751, .872), (1.727, .736, .884), (1.756, .715, .891), (1.800, .695, .889), (1.880, .660, .882), (1.965, .606, .855), (2.032, .565, .814), (2.072, .541, .745), (2.120, .531, .683), (2.146, .537, .655), (2.178, .558, .612), (2.197, .582, .576), keep=1.2)
MOUTH = [(0, .612), (.20, .606), (.335, .592), (.41, .575), (.474, .550), (.526, .508), (.566, .466), (.590, .436), (.590, .436), (.562, .386), (.528, .342), (.486, .306), (.438, .280), (.438, .280), (.432, .262), (.476, .211), (.512, .172), (.512, .172), (.36, .167), (.20, .166), (0, .166)]; MOUTH = smooth_loop(MOUTH + [(-z, y) for z, y in MOUTH[-2:0:-1]], 4)      # the PRO: grille and lower opening in one
STRUT = [(.575, .452), (.600, .436), (.622, .420), (.575, .345), (.556, .296), (.440, .262), (.425, .284), (.50, .33), (.555, .40)]      # black bar between the grille and the corner intake
INTAKE = corner(48, (2.226, .414, .612), (2.226, .414, .612), (2.192, .424, .679), (2.126, .421, .769), (2.099, .402, .795), (2.066, .354, .825), (2.039, .299, .850), (2.018, .240, .867), (2.028, .206, .859), (2.054, .184, .842), (2.054, .184, .842), (2.140, .202, .769), (2.196, .218, .690), (2.222, .266, .612), (2.240, .300, .560), (2.240, .300, .560), (2.238, .338, .568), (2.232, .378, .590), keep=1.2)      # the wide corner intake of the PRO
RIM = corner(48, (2.229, .432, .596), (2.194, .454, .664), (2.143, .456, .737), (2.080, .438, .810), (2.034, .400, .851), (1.989, .330, .891), (1.948, .257, .909), (1.937, .225, .910), (1.953, .193, .902), (2.016, .167, .867), (2.2, .16, .68), (2.23, .30, .55), keep=1.2)      # the raised rim round it
SEVEN = smooth_loop([(.822, .668), (.822, .668), (.885, .676), (.930, .670), (.963, .646), (.960, .595), (.928, .530), (.850, .432), (.728, .318), (.728, .318), (.708, .322), (.788, .398), (.864, .500), (.905, .585), (.910, .632), (.886, .653), (.822, .658), (.822, .658)], 4)
DLO = smooth_loop([(.560, .918), (.560, .918), (.500, .955), (.402, 1.012), (.290, 1.077), (.205, 1.127), (.125, 1.172), (.028, 1.216), (-.095, 1.247), (-.22, 1.260), (-.42, 1.264), (-.58, 1.254), (-.76, 1.228), (-.91, 1.195), (-1.035, 1.162), (-1.154, 1.120), (-1.228, 1.085), (-1.266, 1.058), (-1.258, 1.034), (-1.205, 1.019), (-1.11, 1.002), (-.90, .981), (-.67, .972), (-.30, .952), (.18, .924), (.50, .911)], 4)
RWIN = [(-.938, 0), (-.938, .20), (-.920, .37), (-.915, .435), (-.950, .478), (-1.02, .489), (-1.16, .489), (-1.32, .485), (-1.48, .470), (-1.60, .438), (-1.685, .392), (-1.75, .335), (-1.795, .25), (-1.814, .10), (-1.818, 0)]; RWIN = smooth_loop(RWIN + [(x, -z) for x, z in RWIN[-2:0:-1]], 4)
TAILL = corner(140, (-2.200, .846, -.06), (-2.192, .845, .02), (-2.182, .841, .16), (-2.163, .839, .283), (-2.131, .838, .417), (-2.092, .837, .515), (-2.03, .836, .61), (-1.948, .836, .691), (-1.858, .838, .766), (-1.79, .837, .815), (-1.744, .824, .842), (-1.729, .801, .859), (-1.750, .775, .855), (-1.79, .758, .833), (-1.86, .749, .789), (-1.94, .742, .733), (-2.0, .738, .679), (-2.066, .736, .612), (-2.13, .740, .532), (-2.165, .751, .475), (-2.18, .766, .431), (-2.193, .787, .354), (-2.200, .803, .256), (-2.207, .813, .184), (-2.211, .820, .02), (-2.212, .820, -.06), keep=1.0)
SLIT = corner(125, (-1.93, .632, .777), (-1.93, .632, .777), (-1.893, .619, .802), (-1.861, .595, .824), (-1.827, .556, .845), (-1.797, .508, .861), (-1.769, .448, .872), (-1.757, .405, .874), (-1.764, .380, .865), (-1.791, .368, .847), (-1.832, .368, .824), (-1.829, .388, .827), (-1.816, .408, .837), (-1.819, .440, .840), (-1.833, .492, .836), (-1.855, .535, .826), (-1.896, .588, .802), keep=1.0)
FUEL = [(-1.055 + .121 * np.cos(t), .871 + .068 * np.sin(t)) for t in np.linspace(0, 2 * np.pi, 36, endpoint=False)]
DOOR = smooth_loop([(.50, 1.0), (.50, 1.0), (.505, .905), (.575, .868), (.630, .800), (.662, .730), (.668, .620), (.665, .450), (.673, .252), (.673, .252), (.26, .268), (-.07, .293), (-.28, .312), (-.39, .333), (-.462, .385), (-.522, .450), (-.600, .543), (-.665, .650), (-.706, .760), (-.720, .850), (-.710, .915), (-.690, .965), (-.68, 1.0), (-.68, 1.0)], 4)
BONNET = [(2.225, 0), (2.208, .155), (2.165, .298), (2.108, .405), (2.050, .492), (1.995, .543), (1.909, .598), (1.77, .642), (1.61, .676), (1.45, .702), (1.22, .738), (.90, .762), (.72, .755), (.60, .735)]; BONNET = smooth_loop(BONNET + sharp((.55, .72), (.55, -.72)) + [(x, -z) for x, z in BONNET[:0:-1]], 4)
HATCH = curve([(-2.13, .505), (-2.07, .516), (-2.01, .523), (-1.90, .528), (-1.80, .530), (-1.6, .532), (-1.40, .541), (-1.29, .553), (-1.156, .558), (-1.0, .554), (-.90, .545), (-.80, .520), (-.752, .490)])
SKIRT = curve([(0, .490), (.13, .488), (.27, .480), (.38, .491), (.45, .500), (.545, .511), (.62, .515), (.68, .510), (.735, .488), (.781, .450), (.815, .406), (.836, .366), (.86, .322), (.897, .277), (.96, .270)])      # top of the black part at the back
GAP = [(0, .384), (.24, .381), (.33, .371), (.392, .340), (.424, .284)]; GAP = smooth_loop(GAP[:-1] + sharp(GAP[-1], (-.424, .284)) + [(-z, y) for z, y in GAP[-2:0:-1]], 4)
PIPES = smooth_loop(sharp((.436, .366), (.452, .268), (.722, .268), (.700, .348)), 3)
PLATE = smooth_loop([(0, .643), (.25, .642), (.322, .624), (.362, .585), (.385, .530), (.396, .502), (.396, .502), (0, .500), (0, .500), (-.396, .502), (-.396, .502), (-.385, .530), (-.362, .585), (-.322, .624), (-.25, .642)], 4)
FOLD = curve([(.60, .444), (.64, .447), (.683, .457), (.735, .459), (.78, .456)])                      # the brow from the corner intake to the grille
RIDGE = curve([(.95, .335), (1.04, .272), (1.12, .235), (1.25, .188), (1.40, .170), (1.58, .175), (1.75, .195), (1.90, .212), (2.08, .232)])
WELLS = ((FX, FR, .408, .374), (RX, RR, .390, .384))              # wheel arches: middle, half length, height above the hub

def round_wheel(P, w): x, y, a, h = w; return np.where(P[:, 1] > y, np.hypot((P[:, 0] - x) / a, (P[:, 1] - y) / h), abs(P[:, 0] - x) / a)
ramp = lambda q, a, b: np.clip((q - a) / (b - a), 0, 1)
def lift(P):                                                       # how far the skin stands out (+) or in (-) of the cage, for shapes that the cage is too coarse for
    x, y, z = P[:, :3].T; d = z - RIDGE(x); s = (y > .6) * (x > .85) * .011 * np.where(d > 0, np.exp(-(d / .070) ** 2), np.exp(-(d / .130) ** 2)) * ramp(x, .90, 1.12) * ramp(-x, -2.13, -1.83)      # two raised ridges along the bonnet
    for w in WELLS: s -= (z > .6) * .0045 * ramp(-(round_wheel(P, w) - 1) * w[3], -.060, -.038) * ramp(y, .20, .30)      # a flat flange round each arch
    q = FOLD(z) - y; s -= (x > 1.90) * .011 * ramp(q, .001, .019) * ramp(-q, -.25, -.05) * ramp(z, .60, .66) * ramp(-z, -.84, -.80)      # the brow over the corner of the bumper
    q = x - LIP(z); return s + (y > .84) * (x < -1.9) * .0045 * ramp(q, .0005, .0065) * ramp(-q, -.10, 0) * ramp(-z, -.555, -.524)      # the boot lid ends in a lip
def form(m):                                                        # exact lines where a fold starts and ends, then the lift between them; its slope turns the normals
    m.refine(lambda P: np.where((P[:, 0] > .88) & (P[:, 0] < 2.15) & (P[:, 1] > .6), np.maximum(abs(P[:, 2] - RIDGE(P[:, 0])) - .06, 0), 1), .035)
    for w in WELLS:
        for d in (.0335, .038, .060, .0645): m.cut(lambda P: np.where(P[:, 2] > .6, (round_wheel(P, w) - 1) * w[3] - d, 1), size=.035)
    for d in (-.0035, .001, .019, .0235): m.cut(lambda P: np.where((P[:, 0] > 1.95) & (P[:, 2] > .59) & (P[:, 2] < .85), FOLD(P[:, 2]) - P[:, 1] - d, 1), size=.018)
    for d in (-.004, .0005, .0065, .011): m.cut(lambda P: np.where((P[:, 0] < -1.96) & (P[:, 1] > .84) & (P[:, 2] < .56), P[:, 0] - LIP(P[:, 2]) - d, 1), size=.018)
    a = unit(np.cross(m.N, [.3, .2, .93])); N = m.N
    for t in (a, np.cross(m.N, a)): N = N - t * ((lift(m.P + .004 * t) - lift(m.P - .004 * t)) / .008)[:, None]
    m.P = m.P + m.N * lift(m.P)[:, None]; m.P[:, 2] = np.where(m.P[:, 2] < 1e-4, 0, m.P[:, 2]); N[m.P[:, 2] < 1e-4, 2] = 0; m.N = unit(N); return m
LIP = curve([(0, -2.128), (.10, -2.124), (.22, -2.108), (.33, -2.095), (.42, -2.074), (.514, -2.019), (.56, -1.98)])

def bodywork():
    b = form(shell(*cage(len(XS) - 1, len(A) - 1, K, btop, bskirt), 2, "paint")); clean = Mesh(b.P, b.N, b.T, b.S, b.U)
    b.cut(lambda P: np.maximum(P[:, 1] - SKIRT(P[:, 2]), P[:, 0] + 1.5), "black", size=.03)
    for w in WELLS:                                                # wheel arches with a lip turned inwards
        h = b.cut(lambda P: np.maximum((round_wheel(P, w) - 1) * w[3], .55 - P[:, 2]), size=.03); E = b.rim(h); rest = b.T[~h]; have = {(int(t[(i + 1) % 3]), int(t[i])) for t in rest for i in range(3)}; b.drop(h); E = np.array([e for e in E if e in have])
        a, c = b.P[E[:, 0]], b.P[E[:, 1]]; k = len(a); q = np.arange(k); inn = np.array([0, 0, -.05]); b.add(Mesh(np.vstack([a, c, a + inn, c + inn]), None, np.vstack([np.c_[q, q + k, q + 2 * k], np.c_[q + k, q + 3 * k, q + 2 * k]]), "black"))
    h = b.cut(LAMP, "lampbox", size=.018); cover = b.take(h); cover.S[:] = "cover"; b.pocket(h, move(*(-.055 * LAMP.n + [0, -.012, 0])), "black", "housing")
    b.cut(front(STRUT, 1.9), "black", ["paint"], size=.025)
    rolled(b, INTAKE, lambda P, N: -.075 * np.c_[N[:, 0], 0 * P[:, 0], N[:, 2] * ramp(P[:, 2], .62, .74)], "matte", "mesh", roll=.005, size=.018, edge="black")      # before the mouth: its inner wall goes straight back
    h = b.cut(front(MOUTH, 1.9), "x", size=.025); b.pocket(h, move(-.11, 0, 0), "black", "mesh")
    h = b.cut(side(SEVEN, .6), "x", size=.018); b.pocket(h, move(0, 0, -.022), "black", "black")
    h = b.cut(TAILL, "x", size=.02); b.pocket(h, lambda P, N: -TURN(140)[0] * [1, 1, 0] * (.010 + .034 * np.clip((P[:, 2] - .28) / .12, 0, 1))[:, None], "black", "black")
    rolled(b, SLIT, lambda P, N: -.045 * np.c_[N[:, 0], 0 * P[:, 0], N[:, 2]], "black", "black", roll=.004, size=.015)
    h = b.cut(back(GAP, -1.9), "x", ["black"], size=.02); b.pocket(h, move(.14, 0, 0), "black", "dark")
    h = b.cut(back(PIPES, -1.9), "x", ["black"], size=.02); b.pocket(h, move(.10, 0, 0), "black", "dark")
    h = b.cut(back(PLATE, -2.1), "x", size=.02); b.pocket(h, lambda P, N: np.c_[np.maximum((-2.224 + (.60 - P[:, 1]) * -.16 - P[:, 0]) * ramp(-abs(P[:, 2]), -.37, -.28), .004), 0 * P[:, 0], 0 * P[:, 0]], "inner", "inner", soft=True)      # the recess of the number plate
    line = lambda g, where, only=("paint",), half=.0021, size=.035: band(b, g, half, "dark", where, size, list(only))
    line(lambda P: np.where((P[:, 0] > 1.85) & (P[:, 2] > .75) & (P[:, 1] < .5), sdf(RIM.poly, P[:, :3] @ RIM.r, P[:, 1]), 1), lambda P: (P[:, 0] > 1.85) & (P[:, 2] > .775) & (P[:, 1] > .18) & (P[:, 1] < .47), half=.0016, size=.02)
    line(lambda P: sdf(DOOR, P[:, 0], P[:, 1]), lambda P: (P[:, 2] > .6) & (P[:, 1] < .97) & (P[:, 1] > .2), size=.045)
    line(lambda P: sdf(BONNET, P[:, 0], P[:, 2]), lambda P: (P[:, 0] > .60) & (P[:, 1] > .60), size=.05)
    line(lambda P: P[:, 1] - curve([(1.60, .678), (1.623, .684), (1.735, .728)])(P[:, 0]), lambda P: (P[:, 0] > 1.55) & (P[:, 0] < 1.735) & (P[:, 2] > .8))
    line(lambda P: P[:, 0] - curve([(.60, 1.86), (.80, 1.775)])(P[:, 2]), lambda P: (P[:, 2] > .612) & (P[:, 2] < .80) & (P[:, 1] > .72) & (P[:, 0] > 1.7))
    line(lambda P: P[:, 1] - curve([(-1.785, .752), (-1.773, .728), (-1.749, .708), (-1.714, .699), (-1.52, .652)])(P[:, 0]), lambda P: (P[:, 0] > -1.785) & (P[:, 0] < -1.5) & (P[:, 2] > .8))
    line(lambda P: P[:, 1] - curve([(-.94, .566), (-.78, .555), (-.606, .541)])(P[:, 0]), lambda P: (P[:, 0] > -1.0) & (P[:, 0] < -.606) & (P[:, 2] > .8))
    line(lambda P: P[:, 1] - curve([(.67, .252), (1.05, .243)])(P[:, 0]), lambda P: (P[:, 0] > .673) & (P[:, 0] < 1.05) & (P[:, 2] > .6))
    line(lambda P: P[:, 2] - HATCH(P[:, 0]), lambda P: (P[:, 0] < -1.2) & (P[:, 1] > .82), half=.0028)
    line(lambda P: np.where((P[:, 1] > .84) & (P[:, 2] < .54), P[:, 0] - LIP(P[:, 2]), 1), lambda P: (P[:, 0] < -1.95) & (P[:, 1] > .86) & (P[:, 2] < HATCH(P[:, 0])), half=.0026, size=.02)
    line(lambda P: np.where((P[:, 1] > .84) & (P[:, 0] < -1.8), P[:, 0] - curve([(0, -1.935), (.17, -1.933), (.284, -1.922), (.40, -1.895), (.53, -1.848)])(P[:, 2]), 1), lambda P: (P[:, 0] < -1.8) & (P[:, 1] > .86) & (P[:, 2] < HATCH(P[:, 0])))
    line(lambda P: sdf(FUEL, P[:, 0], P[:, 1]), lambda P: (P[:, 2] > .8) & (P[:, 0] < -.8) & (P[:, 0] > -1.3), half=.0016, size=.02)
    h = b.cut(lambda P: np.where((P[:, 0] > .55) & (P[:, 1] > .8) & (P[:, 2] < .75), P[:, 0] - EDGE(P[:, 2]), 1), "x", ["paint", "dark"], size=.03); b.pocket(h, move(0, -.030, 0), "black", "dark")      # under the rear edge of the bonnet
    c = b.mid(); b.drop((c[:, 0] > -.85) & (c[:, 0] < SCREEN(c[:, 2]) - .06) & (c[:, 2] < SIDEB(c[:, 0]) - .05) & (c[:, 1] > .60) & (c[:, 1] < 1))      # open under the glass
    return b.clean(), cover, clean

SCREEN = curve([(0, .840), (.24, .820), (.44, .775), (.60, .705), (.695, .645), (.757, .598), (.80, .50)])      # foot of the windscreen
PILLAR = curve([(.60, .757), (.495, .731), (.385, .699), (.257, .650), (.20, .624), (.131, .586), (.05, .54)])
EDGE = curve([(0, .878), (.20, .862), (.36, .825), (.60, .742), (.72, .665), (.755, .610)])                     # rear edge of the bonnet, a hand's width ahead of the glass
ROOFX = curve([(0, .205), (.18, .190), (.30, .175), (.40, .165), (.50, .147), (.58, .123)])                  # top edge of the windscreen
def canopy():
    c = shell(*cage(len(CX) - 1, len(CA) - 1, 4, ctop, cskirt), 2, "paint"); smooth = Mesh(c.P, c.N, c.T, c.S, c.U)
    c.cut(lambda P: np.maximum(P[:, 2] - PILLAR(P[:, 0]), ROOFX(P[:, 2]) - P[:, 0]), "mirror", size=.03)
    c.cut(lambda P: np.maximum(sdf(DLO, P[:, 0], P[:, 1]), .42 - P[:, 2]), "mirror", size=.025)
    c.cut(lambda P: np.maximum(sdf(RWIN, P[:, 0], P[:, 2]), .95 - P[:, 1]), "glass", size=.03)
    c.cut(lambda P: np.maximum.reduce([P[:, 2] - PILLAR(P[:, 0]) + .028, ROOFX(P[:, 2]) + .045 - P[:, 0], P[:, 0] - SCREEN(P[:, 2]) + .075]), "window", size=.03)      # clear, inside a black border
    c.cut(lambda P: np.maximum.reduce([sdf(DLO, P[:, 0], P[:, 1]) + .016, .42 - P[:, 2], .030 - abs(P[:, 0] + .620 + .24 * (P[:, 1] - 1.1))]), "window", size=.025)
    c.cut(lambda P: np.maximum(sdf(RWIN, P[:, 0], P[:, 2]) + .030, .95 - P[:, 1]), "window", size=.03)
    band(c, lambda P: sdf(DLO, P[:, 0], P[:, 1]) - .006, .006, "mirror", lambda P: P[:, 2] > .42, .03)                   # black trim round the side glass
    band(c, lambda P: P[:, 2] - HATCH(P[:, 0]), .0028, "dark", lambda P: (P[:, 0] < -.752) & (P[:, 1] > .82), .03, ["paint"])
    band(c, lambda P: P[:, 0] - curve([(0, -.700), (.30, -.715), (.49, -.752)])(P[:, 2]), .0028, "dark", lambda P: (P[:, 0] < -.6) & (P[:, 0] > -.8) & (P[:, 2] < .49), .03, ["paint"])
    band(c, lambda P: P[:, 2] - curve([(-.80, .500), (-.62, .485), (-.45, .478), (-.2, .505), (0, .535), (.12, .570)])(P[:, 0]), .0026, "dark", lambda P: (P[:, 0] > -.752) & (P[:, 1] > 1.15), .03, ["paint"])      # the joint along the roof
    foot = lambda d: lambda P: np.where((P[:, 0] > .5) & (P[:, 1] < 1) & (P[:, 2] < .75), EDGE(P[:, 2]) - d - P[:, 0], 1); c.cut(foot(.024), "mirror", "window", size=.03); c.drop(c.cut(foot(.003), size=.03))      # a rubber strip at the foot of the glass, nothing under the bonnet
    LINING[:] = [lining(c, lambda p: p[:, 0] > -1.0)]; LINING[0].S[:] = "mirror"      # the game leaves out "mirror" in the driver's view, where its own pillars stand
    return c.clean(), smooth

# ── cabin, seen through the glass of the player's car ──
LINING = []
def cabin(top):
    m = Mesh()
    for q in LINING: m.add(q)
    rim = path((.80, 0), (.775, .28), (.71, .50), (.62, .635), (.52, .695), (.20, .715), (-.30, .720), (-.66, .710), (-.85, .66), n=4)
    m.add(tub(rim, lambda x: float(SIDEY(x)) - .01))
    m.add(facing(grid([[(x, float(SIDEY(x)) + dy, float(SIDEB(x)) - dz) for dy, dz in ((-.02, .075), (.004, .008))] for x in np.linspace(.55, -.86, 14)], "trim"), (-.2, 2, 0)))      # sill under the side window
    m.add(facing(grid([[(.80, .17, z), (.1, .17, z), (-.86, .17, z)] for z in (0, .3, .66)], "dark"), (0, 2, 0)))
    m.add(facing(grid([[(-.62 - .22 * t, .17 + .74 * t, z) for t in (0, .5, 1)] for z in (0, .3, .5, .66)], "trim"), (.6, .6, 0))); m.add(facing(grid([[(x, .905 + .02 * (x < -1.3), z) for x in (-.83, -1.2, -1.66)] for z in (0, .3, .52, .64)], "trim"), (-1, 3, 0)))      # wall behind the seats and the luggage shelf
    m.add(dash(SCREEN, (0, .08, .16, .24, .32, .40, .48, .56, .64, .70), x=.50, y=.850)); m.add(box((-.62, .17, 0), (.46, .50, .095), "dash")); m.add(box((-.30, .50, 0), (-.02, .58, .080), "trim")); m.add(box((.425, .60, 0), (.440, .82, .115), "glass"))      # console, arm rest, upright screen
    s = seat(-.46, .06, .335, None); m.add(s)                       # road seats: a softer back, side bolsters and a headrest
    m.add(ball((-.655, 1.045, .335), (.050, .085, .125), "seat", n=9)); m.add(tube([(-.62, .80, .335 + .06), (-.65, 1.0, .335 + .05)], .010, "steel2", 6)); m.add(tube([(-.62, .80, .335 - .06), (-.65, 1.0, .335 - .05)], .010, "steel2", 6))
    for z in (.335 - .20, .335 + .20): m.add(tube(path((.02, .44, z), (-.20, .42, z), (-.40, .47, z), (-.52, .66, z), (-.59, .86, z * .97 + .010), n=3), .042, "seat", 8, 1.2))
    one = driver(-.42, .045, -.335, "red").add(wiper(top, path((.785, .06), (.765, -.08), (.72, -.22), (.65, -.33), n=4), path((.775, -.04), (.745, -.20), (.685, -.36), (.59, -.49), n=4))).add(wiper(top, path((.725, .40), (.75, .28), (.775, .16), n=4), path((.61, .56), (.69, .42), (.75, .24), (.765, .12), n=4)))
    return m, one

# ── parts bolted on ──
def extras(clean, roof):
    ray = finder(clean, roof); top = lambda x, z: ray((x, 3, max(z, .002)), (0, -1, 0))[1]; out = lambda x, y: ray((x, y, 3), (0, 0, -1))[2]; fx = lambda z, y: ray((4, y, max(z, .002)), (-1, 0, 0))[0]; rx = lambda z, y: ray((-4, y, max(z, .002)), (1, 0, 0))[0]; m, fine, one = Mesh(), Mesh(), Mesh(); tidy = lambda c: min(c, 60)
    # splitter with a thin upper edge, two vanes and two small flicks in each corner intake
    e = path((2.385, 0), (2.367, .27), (2.308, .45), (2.248, .60), (2.205, .71), (2.135, .79), (2.062, .848), (1.985, .905), (1.875, .952)); m.add(outward(prism([tuple(p) for p in e] + [(1.85, .74), (1.95, 0)], lambda u, v, w: (u, .140 + w, v), "carbon", .018))); m.add(tube([(x - .004, .1585, z) for x, z in e], .0035, "edge", 5))
    fin = lambda a, d, w: m.add(outward(flat(grid(np.stack([a + w, a + d + w, a + d - w, a - w], 1), "matte", closed=True, caps=True))))      # an upright vane: front edge, depth, half thickness
    for a in (path((2.236, .378, .574), (2.226, .312, .598), (2.200, .262, .652), n=4), path((2.206, .412, .636), (2.186, .322, .674), (2.158, .262, .722), (2.128, .218, .768), n=4)): fin(a - [.012, 0, .004], np.array([-.050, 0, .004]), np.array([.0025, 0, .0055]))
    for a in (((2.134, .346, .744), (2.108, .353, .772), (2.074, .360, .800)), ((2.108, .281, .772), (2.080, .290, .802), (2.040, .300, .838))): a = path(*a, n=4); m.add(blade(a - [.004, 0, .004], a - [.054, .006, .050], .007, "matte"))      # two flicks across the outer half
    # grille: a black frame inside the mouth, upright bars with a bright front edge, the star
    G = lambda z: (float(np.interp(z, [0, .20, .335, .41, .47, .51, .545], [.600, .594, .580, .563, .534, .496, .45])), float(np.interp(z, [0, .30, .41, .485, .535, .555], [.322, .326, .340, .368, .400, .43])))
    fr = [(fx(z, y) - .016, y, z) for z, y in path((0, .322), (.30, .326), (.41, .340), (.485, .368), (.535, .398), (.560, .432), (.520, .492), (.470, .536), (.41, .565), (.335, .582), (.20, .596), (0, .602), n=4)]; m.add(tube(fr, .009, "black", 6, 1.4))
    for k in range(7):
        z = .040 + k * .0785; t1, t0 = G(z); ys = np.linspace(t0, t1, 7); line = [np.array([fx(z, y) - .020 - .012 * np.sin(np.pi * (y - t0) / (t1 - t0)), y, z]) for y in ys]
        m.add(outward(grid([[p + (-.055, 0, -.0045), p + (0, 0, -.0045), p + (0, 0, .0045), p + (-.055, 0, .0045)] for p in line], "black", closed=True, caps=True))); fine.add(outward(grid([[p + (-.002, 0, -.0032), p + (.004, 0, -.002), p + (.004, 0, .002), p + (-.002, 0, .0032)] for p in line], "steel2", closed=True, caps=True)))
    for y in (.40, .50): m.add(tube([(fx(z, y) - .060, y, z) for z in (0, .15, .3, .42, .5)], .008, "black", 5))
    cx, cy, R = 2.368, .459, .103; ring = lambda r, s, d: tube([(cx + d, cy + r * np.sin(t), r * np.cos(t)) for t in np.linspace(-np.pi / 2, np.pi / 2, 25)], [.0075] * 25, s, 8); m.add(ring(R, "chrome", 0)); m.add(outward(tube([(cx - .012, cy, 0), (cx - .004, cy, 0)], [R, R], "black", 30)))
    for t in (np.pi / 2, -np.pi / 6): d, s = np.array([0, np.sin(t), np.cos(t)]), np.array([0, np.cos(t), -np.sin(t)]); c = np.array([cx - .003, cy, 0]); m.add(flat(outward(grid([[c + d * r - s * h, c + d * r + [q, 0, 0], c + d * r + s * h, c + d * r - [.004, 0, 0]] for r, h, q in ((-.004, .013, .012), (.045, .0075, .009), (R - .003, .0025, .005))], "chrome", closed=True, caps=True)), 25))
    p = np.array([fx(0, .682), .682, 0]); n = unit(np.array([[1, 1.15, 0]]))[0]; fine.add(outward(tube([p - n * .004, p + n * .003], .026, "chrome", 24))); fine.add(outward(tube([p, p + n * .0042], .020, "steel2", 24)))      # the small badge above it
    for z in (.455, .40): m.add(blade(np.array([(2.245, .318, z), (2.275, .262, z - .010)]), np.array([(2.165, .322, z), (2.195, .264, z - .010)]), .006, "black"))      # guide vanes low in the mouth
    a = np.array([(fx(z, .24) - .022, .238, z) for z in (0, .12, .24, .34, .415, .455)]); m.add(blade(a, a - [.07, 0, 0], .010, "black")); fine.add(tube(a + [.001, .004, 0], .0022, "steel2", 5))      # the slat over the lower opening
    # side skirts, floor, dark walls behind the openings
    o = path((1.005, .212, .948), (.93, .196, .955), (.75, .184, .950), (.35, .178, .942), (-.25, .180, .942), (-.56, .186, .948), (-.72, .198, .955), (-.84, .222, .962)); m.add(blade(o, o - [0, -.016, .16], .016, "carbon")); fine.add(tube(o + [0, .010, .001], .0035, "edge", 5))
    m.add(prism([(2.30, 0), (2.25, .45), (1.98, .60), (1.86, .60), (1.0, .60), (1.0, .80), (-.86, .80), (-.88, .58), (-1.72, .58), (-1.72, 0)], lambda u, v, w: (u, .115 + w, v), "dark", .008))
    m.add(facing(grid([[(-1.70 - .28 * t, .118 + .10 * t, z * (1 + .1 * t)) for t in (0, .5, 1)] for z in (0, .3, .60)], "dark"), (-2, -3, 0)))      # the floor rises to the back
    # diffuser: the lower lip, four fins, a small blade at each corner, the red reflectors
    e = path((-2.240, .262, 0), (-2.226, .262, .22), (-2.195, .262, .45), (-2.140, .262, .64), (-2.075, .266, .745), (-2.02, .274, .79), n=5); m.add(blade(e, e + [.30, -.060, -.02], .014, "carbon")); fine.add(tube(e + [-.001, .007, 0], .004, "edge", 5))
    for z in (.104, .304): m.add(outward(prism([(-1.95, .235), (-2.205, .262), (-2.250, .386), (-2.05, .386)], lambda u, v, w: (u, v, z - .005 + w), "black", .010)))
    e = path((-2.010, .300, .800), (-1.94, .312, .838), (-1.86, .318, .872), (-1.77, .310, .900)); m.add(blade(e + [-.010, 0, .012], e + [.03, -.004, -.03], .008, "carbon"))
    rr = [(rx(z, y) - .0015, y, z) for z, y in ((.434, .447), (.47, .449), (.53, .453), (.60, .457), (.65, .458), (.683, .456))]; m.add(tube(rr, [.003, .008, .013, .015, .012, .004], "tail", 8))
    # four pipes: slanted, one pair each side, following the round of the bumper
    def pipe(c, w, h, lean, k, d): return [np.array([c[0] + d + c[3] * (q[0] * k), c[1] + q[1] * k, c[2] + q[0] * k - lean * q[1] * k]) for q in [(np.sign(np.cos(t)) * abs(np.cos(t)) ** .5 * w, np.sign(np.sin(t)) * abs(np.sin(t)) ** .5 * h) for t in np.linspace(2 * np.pi, 0, 28, endpoint=False)]]
    for c in ((-2.212, .314, .511, .30), (-2.162, .314, .644, .50)):
        g = lambda k, d: pipe(c, .060, .037, .30, k, d); m.add(grid([g(1.0, .14), g(1.0, .006), g(.97, -.004), g(.86, -.004), g(.82, .006), g(.80, .020)], "tip", closed=True)); m.add(grid([g(.80, .020), g(.76, .09)], "dark", closed=True)); m.add(grid([g(.80, .070), g(.01, .070)], "dark", closed=True))
    # wheel wells
    for (x, y, a, h), y2 in zip(WELLS, ((.165, .205), (.205, .235))):
        t = np.linspace(-.15, np.pi + .15, 30); arc = [(x + (a + .006) * np.cos(q), y + (h + .006) * np.sin(q)) for q in t]; arc = [(arc[0][0], y2[0])] + arc[1:-1] + [(arc[-1][0], y2[1])]
        m.add(grid([[(u, v, .885 if s else .58) for u, v in arc] for s in (1, 0)], "dark")); m.add(grid([[(x, y * .5, .58) for _ in arc], [(u, v, .58) for u, v in arc]], "dark"))
    # blade in the "7" vent and its lettering
    v = path((.945, .640, 0), (.940, .590, 0), (.900, .520, 0), (.822, .425, 0), (.725, .335, 0), n=4); v[:, 2] = [out(x, y) - .005 for x, y, _ in v]; m.add(blade(v, v + [-.028, .010, -.014], .005, "rim"))
    # mirrors on a thin foot
    f = path((.385, .914, .772), (.376, .938, .815), (.360, .962, .872)); m.add(tube(f, [.020] * 4 + [.014] * (len(f) - 4), "mirror", 8, 2.0))
    pod = [[(.342 + sx - .020 * np.cos(t) * q, 1.006 + .008 * np.cos(t) + .062 * q * np.sin(t) * (1 if np.sin(t) > 0 else .92), .919 + .088 * q * np.cos(t)) for t in np.linspace(0, 2 * np.pi, 22, endpoint=False)] for sx, q in ((.105, .05), (.096, .36), (.070, .70), (.030, .93), (-.020, 1.0), (-.055, .97), (-.062, .90))]; m.add(outward(grid(pod, "mirror", closed=True, caps=True)))
    # fixed wing on two open stands: a deep blade, higher at the back, with a thick rear edge
    foil = [(0, 0), (.02, .045), (.10, .085), (.28, .090), (.55, .060), (.80, .034), (.93, .036), (.965, .062), (1, .062), (1, -.010), (.90, -.022), (.65, -.028), (.35, -.030), (.10, -.028), (.02, -.020)]
    lead = curve([(0, -1.868), (.15, -1.862), (.30, -1.845), (.45, -1.838), (.55, -1.846), (.61, -1.868), (.645, -1.905), (.655, -1.935)]); trail = curve([(0, -2.197), (.15, -2.190), (.30, -2.170), (.45, -2.137), (.55, -2.092), (.61, -2.056), (.645, -2.015), (.655, -1.975)]); LY = curve([(0, 1.004), (.30, .997), (.45, .992), (.655, .990)]); TY = curve([(0, 1.040), (.15, 1.038), (.30, 1.033), (.45, 1.024), (.55, 1.013), (.655, 1.000)])
    wing = lambda z, u, v: (lead(z) + (trail(z) - lead(z)) * u, LY(z) + (TY(z) - LY(z)) * u ** 1.3 + v * .24 * float(np.interp(z, [0, .55, .645, .655], [1, .95, .55, .15])), z); zs = (0, .15, .30, .42, .52, .58, .615, .637, .649, .655)
    m.add(outward(flat(grid([[wing(z, u, v) for u, v in foil] for z in zs], "carbon", closed=True, caps=True), 34))); m.add(tube([np.array(wing(z, 1, .062)) + [.004, .001, 0] for z in zs[:-1]], .0030, "edge", 5))
    q = lambda a, w: m.add(outward(grid([[(x, y - h, .437 + d) for h, d in ((0, 0), (0, .017), (w, .017), (w, 0))] for x, y in a], "black", closed=True, caps=True)))
    q([(-2.096, 1.026), (-2.050, .978), (-1.990, .932)], .026); q([(-2.012, .934), (-1.955, .948), (-1.905, .960)], .020); m.add(outward(prism([(-1.900, .955), (-1.922, .948), (-1.952, 1.000), (-1.930, 1.002)], lambda u, v, w: (u, v, .437 + w), "black", .017)))
    m.add(outward(prism(smooth_loop([(-2.03, top(-2.03, .445) - .012), (-2.022, .928), (-1.95, .940), (-1.89, top(-1.89, .445) + .004), (-1.89, top(-1.89, .445) - .012)], 3), lambda u, v, w: (u, v, .435 + w), "black", .021)))
    # headlamps: a bright brow along the top edge, three projectors under it, ribs, a black rim
    L_ = LAMP; at = lambda u, k, d: (lambda lo, hi: L_.hit(ray, u, lo + (hi - lo) * k) - L_.n * d)(*L_.span(u)); us = np.linspace(-.955, -.475, 22); m.add(tube([at(u, .90, .012) for u in us], .0052, "lamp", 6)); m.add(tube([at(u, .78, .022) for u in us[2:-1]], .0060, "steel2", 6))
    look = L_.n * [1, 1, .55]
    for u, r in ((-.845, .021), (-.752, .023), (-.655, .025)):
        c = at(u, .46, .036); m.add(collar(c, look, r)); fine.add(beam(c, look, r)); m.add(outward(tube([c - .001 * L_.n, c + .001 * L_.n], r * .7, "lens", 12)))
        fine.add(tube([c + L_.r * a * 1.45 * r + np.array([0, b * 1.32 * r, 0]) + .004 * L_.n for a, b in smooth_loop([(-1, -.8), (-.8, -1), (.8, -1), (1, -.8), (1, .8), (.8, 1), (-.8, 1), (-1, .8)], 2)] + [c + L_.r * -1.45 * r + np.array([0, -.8 * 1.32 * r, 0]) + .004 * L_.n], .0030, "steel2", 5, caps=False))      # a squared frame round each
    a, b = (np.array([at(u, .20, d) for u in np.linspace(-.90, -.60, 9)]) for d in (.018, .050)); fine.add(blade(a, b, .004, "steel2"))      # the shelf below them
    for u in (-.80, -.70, -.60): fine.add(outward(tube([at(u, .30, .034), at(u, .62, .034)], .0035, "steel2", 6)))
    fine.add(tube([at(u, .10, .020) for u in np.linspace(-.93, -.62, 14)], .0040, "steel2", 5))
    ring_ = [L_.hit(ray, u * .994 - .0042, y * .994 + .0040) for u, y in np.vstack([L_.poly, L_.poly[:1]])]; m.add(tube([p for p in ring_ if p is not None], .0040, "black", 5, caps=False))
    # tail lamps: three red blocks, a dark reflector in the corner, a bright strip under them
    T_ = TAILL; tn = T_.n; tu = lambda x, z: float(np.array([x, 0, z]) @ T_.r); tp = lambda x, z, y, d: T_.hit(ray, tu(x, z), y) - tn * d
    for (x0, z0), (x1, z1), y in (((-2.160, .392), (-2.122, .508), .795), ((-2.105, .533), (-2.030, .638), .795), ((-2.008, .661), (-1.872, .768), .793)):
        k = .5 - .5 * np.cos(np.linspace(.12, np.pi - .12, 15)); r = .0172 * np.sqrt(1 - abs(2 * k - 1) ** 5); c = [tp(x0 + (x1 - x0) * t, z0 + (z1 - z0) * t, y + .002 * t, .013) for t in k]; m.add(tube(c, list(r), "tail2", 10, .75)); m.add(tube([p + [0, -.0215, 0] + .004 * tn for p in c[3:-3]], .0055, "tail", 6))
    m.add(tube([tp(-1.85 + .1 * t, .783 + .05 * t, .770 + .038 * t, .016) for t in np.linspace(0, 1, 5)], [.007, .014, .016, .014, .008], "reflex", 8)); fine.add(tube([tp(x, z, y, .010) for x, y, z in path((-2.150, .760, .482), (-2.066, .748, .610), (-1.94, .750, .735), (-1.86, .755, .789), n=5)], .0045, "steel", 6))
    # number plate, star, letters at the back
    rear = lambda P, dx: [(rx(abs(z), y) + dx, y, z) for y, z in P]; xs = -2.232; m.add(prism([(0, .496), (.262, .496), (.262, .606), (0, .606)], lambda u, v, w: (xs - .006 + w - (.55 - v) * .16, v, u), "dark", .008))
    c = np.array([rx(0, .876), .876, 0]); n = unit(np.array([[-1, .55, 0]]))[0]; up_ = np.cross([0, 0, 1], n); up_ = up_ * np.sign(up_[1]); m.add(tube([c + n * .005 + .037 * (np.sin(a) * up_ + np.cos(a) * np.array([0, 0, 1])) for a in np.linspace(-np.pi / 2, np.pi / 2, 15)], .0046, "tip", 6))
    for a in (np.pi / 2, -np.pi / 6): m.add(tube([c + n * .005, c + n * .005 + .036 * (np.sin(a) * up_ + np.cos(a) * np.array([0, 0, 1]))], [.0068, .0026], "tip", 6))
    def write(word, size, z0, y0, slot, x=None, bold=.02, wide=1.2):                                                               # read from behind the car
        P, T = lettering(word, .2, bold, 3); P = (P - (P.max(0) + P.min(0)) / 2) * [size * wide, size]; q = Mesh(np.c_[0 * P[:, 0], P[:, 1] + y0, P[:, 0] + z0], None, T, slot)
        if x is None: q.refine(lambda P: 0 * P[:, 0], .009, rounds=4)
        q.P[:, 0] = [x - (.55 - b) * .16 if x is not None else rx(abs(c), b) - .006 for _, b, c in q.P]; q.N = q.normals()
        one.add(q if q.N[:, 0].sum() < 0 else Mesh(q.P, -q.N, q.T[:, ::-1], q.S))
    write("AMG", .098, 0, .551, "white", x=xs - .0085); write("AMG", .032, -.40, .864, "black", wide=1.5); write("GT 63", .032, .398, .866, "black", wide=1.35)
    for d in (1, -1):                                              # V8 BITURBO before the bar of the "7", both sides
        P, T = lettering("V8 BITURBO", 0, .02, 2); P -= (P.max(0) + P.min(0)) / 2; P *= [.112 / np.ptp(P[:, 0]), .0125 / np.ptp(P[:, 1])]; q = Mesh(np.array([(.757 + d * u, .656 + .02 * d * u + v, 0) for u, v in P]), None, T, "black"); q.P[:, 2] = [d * (out(x, y) + .003) for x, y, _ in q.P]; q.N = q.normals(); one.add(q if q.N[:, 2].sum() * d > 0 else Mesh(q.P, -q.N, q.T[:, ::-1], q.S))
    # door handle, lying in a shallow dish; parking sensors
    hd = [(x, y, out(x, y)) for x, y in path((-.522, .804, 0), (-.44, .797, 0), (-.36, .789, 0), (-.298, .780, 0), n=3)[:, :2]]; m.add(tube([p + np.array([0, 0, -.008]) for p in np.array(hd)], [.010] + [.0165] * (len(hd) - 2) + [.010], "paint", 10)); fine.add(tube([p + np.array([0, .0135, .0010]) for p in np.array(hd)], .0026, "dark", 6)); fine.add(tube([p + np.array([0, -.0135, .0010]) for p in np.array(hd)], .0016, "dark", 5))
    for p, n in (((lambda x, y: ray((x, y, 3), (0, 0, -1)))(1.822, .463), TURN(75)[0]), (ray((-4, .57, .662), (1, 0, 0)), TURN(160)[0])): fine.add(tube([p - .003 * n, p + .0012 * n], [.011, .0105], "nut", 14))
    inside, his = cabin(top); fine.add(inside); one.add(his)
    m.P[:, 2] = np.maximum(m.P[:, 2], 0); return m, fine, one

def wheel(R, w, hi):                                               # about the hub, outer face towards +z
    n, lip, z = 72 if hi else 28, R - (.071 if w < .29 else .075), w / 2; m = Mesh()
    m.add(lathe([(lip - .004, z - .014), (lip + .012, z - .004), (R - .045, z), (R - .016, z - .008), (R - .003, z - .028), (R, z - .06), (R, -z + .05), (R - .01, -z + .012), (lip, -z)] if hi else [(lip, z - .008), (R - .03, z), (R, z - .03), (R, -z + .02), (lip, -z)], "tyre", n))
    m.add(lathe([(lip + .003, z - .012), (lip - .002, z - .006), (lip - .009, z - .007), (lip - .013, z - .020), (lip - .018, z - .06), (lip - .034, -z + .03)] if hi else [(lip + .002, z - .010), (lip - .014, z - .012), (lip - .03, z - .08)], "rim", n))
    m.add(lathe([(lip - .02, -z + .05), (.02, -z + .05)] if hi else [(lip - .01, z - .085), (.02, z - .085)], "dark", n // 2))
    def bar(st):                                                   # one spoke through stations (radius, angle, half width, thickness, depth)
        p = np.array([(r * np.cos(a), r * np.sin(a)) for r, a, *_ in st]); d = unit(np.gradient(p, axis=0)); s = np.c_[-d[:, 1], d[:, 0]]
        g = grid([[(*(c + e * h * a), z + q + b * th * .5) for a, b in ((-1, -1), (-1, .25), (-.55, 1), (.55, 1), (1, .25), (1, -1))] for c, e, (_, _, h, th, q) in zip(p, s, st)], "rim", closed=True); m.add(flat(g if (g.N[:, 2] * (g.P[:, 2] - z + .05)).sum() > 0 else Mesh(g.P, -g.N, g.T[:, ::-1], g.S), 38))
    dish = .058 if w < .29 else .092                                # the hub lies deep in the wheel, more so at the back
    for k in range(5):                                             # five broad stems, each splitting into three arms that meet the rim at even steps
        a = k * 2 * np.pi / 5 - np.pi / 2; e = .419; at = lambda r: -dish + (dish - .018) * np.clip((r - .06) / (lip - .07), 0, 1) ** 1.25
        if hi:
            bar([(.036, a, .021, .034, at(.036)), (.075, a, .016, .036, at(.075)), (.118, a + .01, .015, .032, at(.118)), (.140, a, .009, .026, at(.140) - .003), (.200, a, .0070, .024, at(.200)), (lip - .008, a, .0085, .020, at(lip))])
            bar([(.080, a + .10, .010, .032, at(.080) - .002), (.105, a + .21, .0092, .030, at(.105)), (.150, a + .30, .0078, .026, at(.150)), (.210, a + .375, .0070, .024, at(.210)), (lip - .008, a + e, .0085, .020, at(lip))])
            bar([(.112, a - .05, .010, .030, at(.112) - .002), (.135, a - .165, .0090, .028, at(.135)), (.170, a - .27, .0078, .026, at(.170)), (.215, a - .355, .0070, .024, at(.215)), (lip - .008, a - e, .0085, .020, at(lip))])
        else:
            for q in (-e, 0, e): bar([(.050, a + q * .1, .014, .016, at(.050)), (lip - .010, a + q, .012, .016, at(lip))])
    h = z - dish; m.add(outward(tube([(0, 0, h - .045), (0, 0, h + .008), (0, 0, h + .013)], [.070, .067, .058], "rim", 24 if hi else 10))); m.add(outward(tube([(0, 0, h + .010), (0, 0, h + .021), (0, 0, h + .023)], [.031, .030, .026], "black", 18 if hi else 6)))
    if hi:
        for k in range(5): t = k * 2 * np.pi / 5 + np.pi / 2; c = np.array([.0475 * np.cos(t), .0475 * np.sin(t), h]); m.add(outward(tube([c + [0, 0, .009], c + [0, 0, .0138]], .0098, "dark", 8))); m.add(outward(tube([c + [0, 0, .010], c + [0, 0, .0162]], .0062, "nut", 6)))
        m.add(tube([(.022 * np.cos(t), .022 * np.sin(t), h + .0232) for t in np.linspace(0, 2 * np.pi, 15)], .0016, "chrome", 3, caps=False))
        for t in (np.pi / 2, -np.pi / 6, -5 * np.pi / 6): m.add(tube([(0, 0, h + .0232), (.021 * np.cos(t), .021 * np.sin(t), h + .0232)], [.0028, .0012], "chrome", 3))
        d = z - dish + .046; m.add(brake(d, grooves=0)); m.add(caliper(d, rear=w >= .29))
        for q in range(30): t = q * np.pi / 15 + .2 * (q % 3); r = .140 + .021 * (q % 3); m.add(facing(grid([[(r * np.cos(t) + a, r * np.sin(t) + b, d - .1032) for a in (-.0032, .0032)] for b in (-.0032, .0032)], "dark"), (0, 0, 9)))      # drilled disc
    return m

MATS = {**PC_MATS, "paint": dict(c="#9DA1A7", r=.29, m=.72, paint=1, flake=1), "inner": dict(c="#9DA1A7", r=.29, m=.72, paint=1), "rim": dict(c="#1c1e21", r=.30, m=.5), "chrome": dict(c="#C9CDD2", r=.18, m=1), "carbon": dict(c="#131417", r=.40, m=.05, carbon=1), "black": dict(c="#0b0c0e", r=.30, m=.05), "mirror": dict(c="#0d0f12", r=.16, m=.08), "tip": dict(c="#d3d6da", r=.30, m=.45), "matte": dict(c="#0c0d0e", r=.95, m=.95), "reflex": dict(c="#4a0a0e", r=.15, m=0), "seat": dict(c="#26292e", r=.7, m=0), "cover": dict(c="#dce8f0", r=.05, m=0)}

if __name__ == "__main__":
    glow = [[x - .02 + MOVE, y, s * z, .13, .08] for x, y, z in ((-2.14, .795, .45), (-2.07, .795, .585), (-1.94, .793, .715)) for s in (1, -1)]
    build("pc/amggt", "Mercedes-AMG GT 63 PRO for the PC version", dict(L=L, W=W, foot=.60, wsX=.84 + MOVE, glow=glow, mats=MATS), bodywork, canopy, extras, wheel,
        front=FRONT, rear=REAR, hi=(20250, 4150), lo=(6200, 1100, 2500), move=MOVE, clear=True,
        phone=dict(hi=(11000, 2400, 8500, 2100), lo=(5600, 800, 1900)))     # the recess round the number plate needs them
