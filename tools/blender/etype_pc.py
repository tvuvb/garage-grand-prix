"""Jaguar E-Type, the first series as a closed coupe, for a detailed view: written to js/models/pc/etype.js.

Eleven photos of the car were lined up with each other (wheels, lamps, chrome strips, window corners, door handles), which gives the position of
each point in metres, to a centimetre or two. The curves below go through those points.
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

L, W, MOVE = 4.45, 1.657, .06                                      # MOVE puts the middle of the car at x = 0
FX, RX, FR, RR = 1.219, -1.219, .330, .330                         # axles and tyre radii
FRONT, REAR = (FX, FR, .640, .165), (RX, RR, .652, .165)          # hub x, y, z and tyre width
def line(pts): P = np.array(sorted(pts), float); return lambda q: np.interp(q, P[:, 0], P[:, 1])

# ── the body in one piece: ten columns from the middle to the widest point, then six steps down to the floor. For each column: x, z, y ──
XF, XE, XN, XT = 1.30, -1.62, 2.11, -2.262
XS = [2.11, 2.068, 2.02, 1.96, 1.89, 1.81, 1.72, 1.61, 1.48, 1.30, 1.12, .94, .76, .58, .40, .22, .04, -.16, -.38, -.50, -.62, -.74, -.86, -.98, -1.10, -1.22, -1.34, -1.46, -1.57, -1.68, -1.80, -1.92, -2.03, -2.13, -2.21, -2.262]
A = list(range(10)); DOWN = list(range(7)); KK = len(DOWN)
FX_ = [2.095, 2.092, 2.085, 2.072, 2.050, 2.022, 1.972, 1.902, 1.815, 1.690]; RX_ = [-2.262, -2.260, -2.252, -2.236, -2.210, -2.172, -2.115, -2.045, -1.975, -1.905]      # where each column starts and ends
COL = [[(x, z, y) for x, z, y in rows] for rows in (
    [(2.095, 0, 0.558), (2.07, 0, 0.592), (2.02, 0, 0.627), (1.95, 0, 0.66), (1.85, 0, 0.694), (1.75, 0, 0.724), (1.6, 0, 0.77), (1.4, 0, 0.818), (1.2, 0, 0.85), (1, 0, 0.866), (0.8, 0, 0.872), (0.5, 0, 0.872), (0.2, 0, 0.866), (-0.2, 0, 0.855), (-0.38, 0, 0.86), (-0.5, 0, 1), (-0.62, 0, 1.211), (-0.74, 0, 1.209), (-0.86, 0, 1.199), (-0.98, 0, 1.183), (-1.1, 0, 1.163), (-1.22, 0, 1.138), (-1.34, 0, 1.107), (-1.5, 0, 1.055), (-1.7, 0, 0.983), (-1.84, 0, 0.922), (-2, 0, 0.85), (-2.1, 0, 0.798), (-2.2, 0, 0.738), (-2.262, 0, 0.69)],
    [(2.092, 0.1, 0.558), (2.067, 0.1, 0.592), (2.02, 0.1, 0.626), (1.95, 0.1, 0.659), (1.85, 0.1, 0.693), (1.75, 0.1, 0.722), (1.6, 0.1, 0.767), (1.4, 0.1, 0.814), (1.2, 0.1, 0.847), (1, 0.1, 0.863), (0.8, 0.1, 0.869), (0.5, 0.1, 0.869), (0.2, 0.1, 0.862), (-0.2, 0.12, 0.852), (-0.38, 0.12, 0.857), (-0.5, 0.12, 0.997), (-0.62, 0.1514, 1.2097), (-0.74, 0.1491, 1.2076), (-0.86, 0.1462, 1.1975), (-0.98, 0.1433, 1.1814), (-1.1, 0.1401, 1.1612), (-1.22, 0.1369, 1.136), (-1.34, 0.1346, 1.105), (-1.5, 0.135, 1.052), (-1.7, 0.135, 0.979), (-1.84, 0.14, 0.918), (-2, 0.13, 0.845), (-2.1, 0.125, 0.793), (-2.2, 0.12, 0.734), (-2.262, 0.115, 0.69)],
    [(2.085, 0.19, 0.558), (2.06, 0.19, 0.59), (2.01, 0.19, 0.624), (1.94, 0.19, 0.655), (1.85, 0.19, 0.686), (1.75, 0.19, 0.713), (1.6, 0.19, 0.752), (1.4, 0.185, 0.796), (1.2, 0.18, 0.832), (1, 0.18, 0.852), (0.8, 0.185, 0.86), (0.5, 0.19, 0.861), (0.2, 0.2, 0.853), (-0.2, 0.24, 0.845), (-0.38, 0.24, 0.85), (-0.5, 0.24, 0.99), (-0.62, 0.3028, 1.2009), (-0.74, 0.2981, 1.1981), (-0.86, 0.2923, 1.1869), (-0.98, 0.2865, 1.1699), (-1.1, 0.2801, 1.1488), (-1.22, 0.2738, 1.1224), (-1.34, 0.2691, 1.0908), (-1.5, 0.27, 1.039), (-1.7, 0.275, 0.966), (-1.84, 0.275, 0.903), (-2, 0.25, 0.828), (-2.1, 0.235, 0.774), (-2.2, 0.22, 0.721), (-2.262, 0.215, 0.688)],
    [(2.072, 0.285, 0.558), (2.05, 0.283, 0.585), (2, 0.28, 0.619), (1.93, 0.278, 0.65), (1.85, 0.277, 0.677), (1.75, 0.275, 0.702), (1.6, 0.272, 0.732), (1.4, 0.268, 0.76), (1.2, 0.265, 0.784), (1, 0.265, 0.798), (0.8, 0.27, 0.806), (0.5, 0.28, 0.813), (0.2, 0.3, 0.826), (-0.2, 0.36, 0.825), (-0.38, 0.36, 0.83), (-0.5, 0.36, 0.97), (-0.62, 0.428, 1.1823), (-0.74, 0.4215, 1.1781), (-0.86, 0.4133, 1.1648), (-0.98, 0.4051, 1.1461), (-1.1, 0.3961, 1.1228), (-1.22, 0.387, 1.0939), (-1.34, 0.3805, 1.0612), (-1.5, 0.378, 1.013), (-1.7, 0.372, 0.938), (-1.84, 0.358, 0.868), (-2, 0.33, 0.778), (-2.1, 0.313, 0.736), (-2.2, 0.3, 0.702), (-2.262, 0.295, 0.685)],
    [(2.05, 0.385, 0.558), (2.03, 0.383, 0.58), (1.99, 0.38, 0.607), (1.93, 0.38, 0.638), (1.85, 0.38, 0.667), (1.75, 0.38, 0.695), (1.6, 0.38, 0.724), (1.4, 0.38, 0.749), (1.2, 0.38, 0.766), (1, 0.38, 0.776), (0.8, 0.38, 0.783), (0.5, 0.39, 0.792), (0.2, 0.4, 0.808), (-0.2, 0.43, 0.8), (-0.38, 0.44, 0.8), (-0.5, 0.48, 0.95), (-0.62, 0.5142, 1.1616), (-0.74, 0.5063, 1.1558), (-0.86, 0.4964, 1.1401), (-0.98, 0.4866, 1.1194), (-1.1, 0.4758, 1.0937), (-1.22, 0.4649, 1.062), (-1.34, 0.457, 1.0281), (-1.5, 0.455, 0.972), (-1.7, 0.437, 0.886), (-1.84, 0.418, 0.816), (-2, 0.39, 0.734), (-2.08, 0.38, 0.708), (-2.15, 0.373, 0.692), (-2.21, 0.37, 0.682)],
    [(2.022, 0.495, 0.555), (2.005, 0.495, 0.57), (1.98, 0.497, 0.592), (1.93, 0.5, 0.638), (1.85, 0.505, 0.683), (1.75, 0.51, 0.715), (1.6, 0.51, 0.748), (1.4, 0.51, 0.772), (1.2, 0.51, 0.789), (1, 0.51, 0.799), (0.8, 0.51, 0.804), (0.5, 0.51, 0.808), (0.2, 0.52, 0.81), (-0.2, 0.53, 0.79), (-0.38, 0.54, 0.79), (-0.5, 0.56, 0.88), (-0.62, 0.587, 0.985), (-0.74, 0.58, 0.985), (-0.86, 0.57, 0.982), (-0.98, 0.558, 0.975), (-1.1, 0.552, 0.962), (-1.22, 0.54, 0.94), (-1.34, 0.529, 0.908), (-1.46, 0.509, 0.872), (-1.58, 0.501, 0.832), (-1.7, 0.492, 0.791), (-1.84, 0.475, 0.742), (-2, 0.45, 0.703), (-2.06, 0.442, 0.692), (-2.12, 0.435, 0.685), (-2.172, 0.43, 0.678)],
    [(1.972, 0.578, 0.548), (1.955, 0.58, 0.573), (1.9, 0.594, 0.64), (1.83, 0.612, 0.69), (1.75, 0.625, 0.727), (1.65, 0.634, 0.752), (1.55, 0.637, 0.772), (1.4, 0.638, 0.793), (1.2, 0.638, 0.813), (1, 0.637, 0.824), (0.8, 0.635, 0.828), (0.5, 0.632, 0.826), (0.2, 0.628, 0.817), (-0.1, 0.625, 0.806), (-0.4, 0.625, 0.8), (-0.7, 0.622, 0.8), (-0.9, 0.608, 0.815), (-1.1, 0.592, 0.842), (-1.3, 0.58, 0.854), (-1.34, 0.572, 0.853), (-1.45, 0.572, 0.845), (-1.6, 0.562, 0.815), (-1.75, 0.55, 0.765), (-1.88, 0.535, 0.716), (-2, 0.515, 0.685), (-2.06, 0.505, 0.675), (-2.115, 0.495, 0.668)],
    [(1.902, .650, .548), (1.88, .660, .580), (1.83, .677, .632), (1.77, .690, .682), (1.70, .700, .718), (1.6, .709, .745), (1.4, .718, .770), (1.2, .722, .787), (1.0, .722, .796), (.8, .720, .799), (.5, .716, .796), (.2, .713, .787), (-.1, .711, .776), (-.4, .710, .770), (-.7, .706, .774), (-.9, .698, .789), (-1.1, .686, .808), (-1.3, .670, .812), (-1.45, .657, .798), (-1.6, .640, .766), (-1.75, .620, .720), (-1.88, .600, .682), (-1.98, .578, .658), (-2.045, .558, .645)],
    [(1.815, .715, .548), (1.79, .727, .585), (1.74, .742, .632), (1.67, .755, .670), (1.58, .766, .698), (1.4, .780, .722), (1.2, .786, .735), (1.0, .787, .741), (.8, .784, .740), (.5, .779, .735), (.2, .775, .727), (-.1, .773, .718), (-.4, .772, .714), (-.7, .770, .718), (-.9, .764, .730), (-1.1, .751, .742), (-1.3, .732, .740), (-1.45, .714, .726), (-1.6, .690, .700), (-1.75, .665, .667), (-1.86, .643, .642), (-1.975, .612, .618)],
    [(1.690, .770, .500), (1.65, .780, .503), (1.58, .794, .508), (1.4, .820, .512), (1.2, .831, .512), (1.0, .832, .512), (.8, .830, .512), (.5, .825, .512), (.2, .822, .512), (-.1, .821, .512), (-.4, .821, .512), (-.7, .820, .515), (-.9, .815, .518), (-1.1, .803, .522), (-1.3, .783, .528), (-1.45, .760, .534), (-1.6, .730, .540), (-1.75, .693, .548), (-1.905, .642, .560)])]
CZ, CY = [[curve(sorted((r[0], r[q]) for r in rows)) for rows in COL] for q in (1, 2)]
def ends(x): return float(np.clip((x - XF) / (XN - XF), 0, 1)), float(np.clip((XE - x) / (XE - XT), 0, 1))
def btop(i, j):
    x = XS[i]; u, v = ends(x); x = XF + (FX_[j] - XF) * u if u else XE + (RX_[j] - XE) * v if v else x; return x, float(CY[j](x)), float(CZ[j](x))
# down the nose and down the tail, for each column: how far x moves, y, and how much z changes
TIPX = np.array([(0, .016, .020, .010, -.040, -.125, -.250)] * 3 + [(0, .016, .020, .008, -.045, -.130, -.250), (0, .016, .020, .004, -.055, -.140, -.250), (0, .010, .012, -.005, -.065, -.150, -.250), (0, .006, .006, -.012, -.065, -.140, -.230), (0, .003, .000, -.018, -.060, -.120, -.200), (0, .002, -.004, -.018, -.045, -.085, -.140), (0, 0, -.004, -.012, -.025, -.045, -.080)])
TIPY = np.array([(.558, .520, .455, .375, .300, .265, .250)] * 6 + [(.548, .515, .455, .378, .310, .275, .258), (.548, .515, .455, .385, .325, .290, .268), (.548, .515, .458, .395, .345, .310, .285), (.500, .458, .420, .388, .360, .332, .300)])
TIPZ = np.array([(1, 1, 1, .985, .95, .90, .84)] * 6 + [(1, 1.004, 1.004, .985, .945, .89, .82), (1, 1.004, 1.003, .982, .94, .885, .81), (1, 1.003, 1.002, .98, .94, .885, .80), (1, 1.002, 1.0, .98, .945, .89, .80)])
ENDX = np.array([(0, -.010, -.014, -.002, .070, .200, .380)] * 4 + [(0, -.010, -.014, -.002, .070, .195, .360), (0, -.009, -.013, .000, .068, .185, .330), (0, -.007, -.010, .004, .062, .165, .290), (0, -.004, -.004, .010, .055, .140, .240), (0, -.001, .002, .014, .045, .105, .180), (0, .001, .005, .014, .034, .070, .120)])
ENDY = np.array([(.690, .635, .555, .475, .405, .345, .305)] * 3 + [(.685, .632, .555, .475, .405, .345, .305), (.682, .630, .553, .475, .405, .345, .305), (.678, .628, .552, .474, .405, .345, .305), (.668, .622, .550, .472, .403, .345, .305), (.645, .610, .545, .470, .400, .343, .305), (.618, .590, .535, .465, .397, .340, .302), (.560, .512, .465, .420, .377, .335, .298)])
ENDZ = np.array([(1, 1.01, 1.02, 1.01, .97, .92, .86)] * 6 + [(1, 1.015, 1.02, 1.0, .955, .90, .84), (1, 1.012, 1.012, .99, .945, .89, .83), (1, 1.006, 1.004, .985, .94, .885, .82), (1, 1.002, .998, .98, .94, .885, .82)])
LOWY = curve([(1.7, .285), (1.45, .255), (1.2, .230), (.9, .212), (.4, .206), (-.3, .208), (-.8, .218), (-1.1, .235), (-1.4, .265), (-1.62, .290)])
SKZ = [1, .991, .967, .933, .887, .825, .740]; SKD = [0, .24, .46, .65, .81, .93, 1]
def bskirt(i, j, k):
    x, y, z = btop(i, j); u, v = ends(XS[i]); low = float(LOWY(x)); X, Y, Z = x, y + (low - y) * SKD[k], z * SKZ[k]
    if u: w = u ** 1.6; X += TIPX[j, k] * w ** 1.5; Y += (y + (TIPY[j, k] - TIPY[j, 0]) * (y - TIPY[j, 6]) / (TIPY[j, 0] - TIPY[j, 6]) - Y) * w; Z += (z * TIPZ[j, k] - Z) * w
    if v: w = v ** 1.2; X += ENDX[j, k] * w ** 1.6; Y += (y + (ENDY[j, k] - ENDY[j, 0]) * (y - ENDY[j, 6]) / (ENDY[j, 0] - ENDY[j, 6]) - Y) * w; Z += (z * ENDZ[j, k] - Z) * w
    return float(X), float(Y), float(Z)

# ── canopy: the bowed windscreen, a small round roof that runs down into the tail ──
CA = [0, .3, .6, .83, 1]                                           # for each row: x in the middle, how far the row bends, half width, height, fall towards the edge and how late it comes
ROOF = [(-.275, .030, 2, .535, 1.170, .040, 2.5), (-.40, .015, 2, .530, 1.194, .046, 3), (-.57, 0, 2, .525, 1.211, .052, 3), (-.80, 0, 2, .510, 1.204, .060, 3), (-1.02, 0, 2, .491, 1.176, .069, 3), (-1.20, 0, 2, .474, 1.142, .079, 3)]
CUTX = ([0, .30, .40, .445, .475, .50, 1], [-1.20, -1.20, -1.24, -1.30, -1.37, -1.41, -1.42])      # z, x: behind this line the body itself is the roof
CUT = lambda P: np.interp(abs(P[:, 2]), *CUTX)
BACK = [(-1.33, 0), (-1.46, 0), (-1.60, 0)]      # x, and how far above the body
def skin(x, z): return float(curve([(float(CZ[j](x)), float(CY[j](x))) for j in range(8)])(z))
CX = [r[0] for r in ROOF] + [r[0] for r in BACK]
BASE = [curve([(0, .212), (.3, .180), (.6, .095), (.83, .000), (1, -.092)]), curve([(0, .862), (.3, .848), (.6, .826), (.83, .808), (1, .800)]), curve([(0, 0), (.3, .205), (.6, .415), (.83, .570), (1, .676)])]
FOOT = [-.092, -.25, -.50, -.78, -1.02, -1.215]
SIDEB = curve([(.21, .690), (-.09, .676), (-.4, .666), (-.69, .650), (-.95, .620), (-1.15, .590), (-1.3, .560), (-1.45, .528), (-1.6, .500), (-1.80, .470)])
SIDEY = curve([(.21, .79), (-.09, .782), (-.4, .784), (-.69, .796), (-.95, .816), (-1.15, .845), (-1.3, .846), (-1.45, .840), (-1.6, .810), (-1.80, .745)])
def ctop(i, j):
    a = CA[j]
    if i >= len(ROOF): x, e = BACK[i - len(ROOF)]; z = a * float(CZ[4](x)); return x, skin(x, z) + e, z
    x, bend, p, h, y, fall, q = ROOF[i]; return x + bend * a ** p, y - fall * a ** q, a * h
def cskirt(i, j, k):
    x, y, z = ctop(i, j); t = [0, .1, .4, .7, 1][k]; a = CA[j]; I = len(CX) - 1
    if i >= len(ROOF):                                               # down the side of the hatch and just under the body
        z4, z5 = float(CZ[4](x)), float(CZ[6](x)); q = z4 + (z5 - z4) * [0, .25, .5, .75, .97][k]
        if j == len(CA) - 1: return x, skin(x, q), q
        return x - .012 * t, y - .07 * t, z
    if i == 0 and j < len(CA) - 1: bx, by, bz = (f(a) for f in BASE); b = .020
    else: bx = FOOT[i]; by, bz = SIDEY(bx), SIDEB(bx); b = curve([(-.09, .012), (-.6, .016), (-1.0, .018), (-1.4, .012), (-1.8, 0)])(bx)
    s = np.sin(np.pi * t); n = np.array([(bx - x) * (i == 0), bz - z]); n = n / max(np.hypot(*n), 1e-6); return x + (bx - x) * t + n[0] * b * s * .5, y + (by - y) * t + b * s * .6, z + (bz - z) * t + n[1] * b * s

GLASSX = ([0, .128, .27, .399, .477, .675, .9], [.21, .198, .139, .045, -.014, -.09, -.09])      # foot of the windscreen, z and x
sharp = lambda *p: [q for q in p for _ in (0, 1)]
WELLF = smooth_loop([(.868, .0), (.868, .0), (.866, .20), (.866, .32), (.878, .42), (.925, .505), (1.010, .565), (1.130, .598), (1.260, .608), (1.400, .595), (1.520, .560), (1.605, .505), (1.655, .435), (1.680, .35), (1.690, .22), (1.690, .0), (1.690, .0)], 4)
WELLR = smooth_loop([(-1.668, .0), (-1.668, .0), (-1.664, .25), (-1.655, .33), (-1.625, .42), (-1.565, .505), (-1.480, .555), (-1.360, .580), (-1.230, .582), (-1.100, .562), (-.990, .515), (-.905, .450), (-.855, .370), (-.836, .28), (-.832, .17), (-.832, .0), (-.832, .0)], 4)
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
        h = b.cut(lambda P: np.maximum(side(poly)(P), .52 - P[:, 2]), size=size); E = b.rim(h); rest = b.T[~h]; have = {(int(t[(i + 1) % 3]), int(t[i])) for t in rest for i in range(3)}; b.drop(h); E = np.array([e for e in E if e in have])
        a, c = b.P[E[:, 0]], b.P[E[:, 1]]; k = len(a); q = np.arange(k); inn = np.array([0, 0, -depth]); b.add(Mesh(np.vstack([a, c, a + inn, c + inn]), None, np.vstack([np.c_[q, q + k, q + 2 * k], np.c_[q + k, q + 3 * k, q + 2 * k]]), "black"))
TOPX, TOPZ, SIDEV = [0, 2], [2, 0], [0, 1]
dist = lambda pts, P, uv: abs(polyline(P[:, uv], np.array(pts, float)))
def dent(b, h, shift, wall, floor=None):
    top = b.take(h); n0 = len(b.P); b.pocket(h, shift, wall, floor, soft=False); k = len(top.P); still = np.linalg.norm(b.P[n0:n0 + k] - top.P, axis=1) < 9e-4; b.P[n0:n0 + k][still] = top.P[still]; w = np.arange(len(b.P)) >= n0 + k; m_ = len(b.P) - n0 - k; q = m_ // 4; W = b.P[n0 + k:].reshape(4, q, 3); near = np.linalg.norm(W[2:] - W[:2], axis=2) < 9e-4; W[2:][near] = W[:2][near]; b.P[n0 + k:] = W.reshape(-1, 3); b.N[n0:n0 + k][still] = top.N[still]
    a, c, d = (b.P[b.T[:, q]] for q in range(3)); thin = np.linalg.norm(np.cross(c - a, d - a), axis=1) < 1e-9; b.drop((b.S == wall) & thin); return b
step = lambda t: (lambda q: q * q * (3 - 2 * q))(np.clip(t, 0, 1))

# ── outlines ──
SB = lambda P, poly, uv, ok: np.where(ok(P), sdf(poly, P[:, uv[0]], P[:, uv[1]]), 9.)
QUART = smooth_loop([(-.812, 1.120), (-.812, 1.120), (-.90, 1.116), (-1.06, 1.086), (-1.19, 1.043), (-1.272, .996), (-1.314, .945), (-1.306, .904), (-1.260, .883), (-1.19, .873), (-.722, .852), (-.722, .852)], 4)
DOORW = smooth_loop([(-.762, 1.118), (-.762, 1.118), (-.52, 1.129), (-.375, 1.123), (-.305, 1.098), (-.262, 1.055), (-.183, .842), (-.183, .842), (-.42, .843), (-.660, .849), (-.660, .849)], 4)
CHROME = smooth_loop([(-1.336, .910), (-1.340, .958), (-1.291, 1.011), (-1.204, 1.060), (-1.076, 1.102), (-.88, 1.134), (-.66, 1.149), (-.50, 1.153), (-.37, 1.149), (-.28, 1.142), (-.20, 1.16), (-.20, 1.16), (0, .79), (0, .79), (-.115, .826), (-.115, .826), (-.42, .829), (-.70, .835), (-1.10, .849), (-1.19, .858), (-1.268, .869), (-1.316, .888)], 4)
SCREENG = [(0, 1.152), (.20, 1.147), (.36, 1.134), (.450, 1.114), (.497, 1.084), (.522, 1.04), (.595, .92), (.622, .864), (.618, .840), (.585, .829), (.45, .834), (.28, .848), (.13, .861), (0, .867)]; SCREENG = smooth_loop(SCREENG + [(-a, b) for a, b in SCREENG[-2:0:-1]], 4)
GLASS = [(-1.355, 0), (-1.359, .10), (-1.374, .22), (-1.392, .31), (-1.425, .350), (-1.487, .357), (-1.58, .353), (-1.68, .338), (-1.752, .313), (-1.797, .25), (-1.812, .13), (-1.815, 0)]; GLASS = smooth_loop(GLASS + [(a, -b) for a, b in GLASS[-2:0:-1]], 4)
HATCH = path((-1.250, -.02), (-1.250, 0), (-1.258, .15), (-1.285, .28), (-1.325, .385), (-1.375, .440), (-1.46, .465), (-1.56, .460), (-1.66, .444), (-1.87, .386), (-2.02, .332), (-2.125, .28), (-2.185, .18), (-2.205, 0), (-2.205, -.02), n=4)
DOOR = path((-.06, .800), (.05, .795), (.125, .776), (.153, .73), (.150, .62), (.130, .50), (.115, .43), (.085, .405), (0, .401), (-.50, .400), (-.60, .405), (-.645, .43), (-.678, .52), (-.697, .62), (-.708, .70), (-.712, .76), (-.700, .815), n=4)
RINGL = np.array([(1.70, .738, .632), (1.735, .736, .595), (1.83, .71, .56), (1.90, .666, .53), (1.953, .616, .502), (1.99, .576, .507), (2.0, .544, .535), (1.945, .519, .60), (1.90, .531, .665), (1.87, .567, .718), (1.83, .621, .745), (1.77, .68, .729), (1.73, .721, .685)])
LC = RINGL.mean(0); LN = unit(np.linalg.svd(RINGL - LC)[2][2:3])[0]; LN = LN * np.sign(LN[0]); LU = unit(np.cross([[0, 1, 0]], LN))[0]; LV = np.cross(LN, LU); LAMP = smooth_loop([((p - LC) @ LU, (p - LC) @ LV) for p in RINGL], 4)
lampf = lambda P: np.where((P[:, 0] > 1.6) & (P[:, 2] > .3), sdf(LAMP, (P[:, :3] - LC) @ LU, (P[:, :3] - LC) @ LV), 9.)
IND = smooth_loop([(1.735, .468), (1.727, .487), (1.745, .504), (1.80, .511), (1.878, .513), (1.925, .509), (1.947, .491), (1.939, .474), (1.905, .459), (1.86, .449), (1.785, .447), (1.75, .455)], 3)
MOUTH = [(0, .530), (.113, .527), (.206, .517), (.280, .497), (.322, .464), (.310, .432), (.275, .403), (.197, .389), (.10, .383), (0, .381)]; MOUTH = smooth_loop(MOUTH + [(-a, b) for a, b in MOUTH[-2:0:-1]], 4)
RECESS = [(0, .671), (.10, .670), (.21, .661), (.258, .640), (.277, .60), (.272, .555), (.25, .517), (.20, .497), (.10, .490), (0, .488)]; RECESS = smooth_loop(RECESS + [(-a, b) for a, b in RECESS[-2:0:-1]], 4)
slant = lambda P: np.c_[(P[:, 0] + P[:, 2]) / 2 ** .5, P[:, 1]]                       # the rear lamps, seen square on
TAILO = smooth_loop([(-1.292, .645), (-1.284, .674), (-1.264, .685), (-1.240, .683), (-1.212, .677), (-1.10, .666), (-1.029, .658), (-.995, .648), (-.978, .630), (-1.006, .614), (-1.041, .606), (-1.15, .608), (-1.27, .614)], 4)
TAILI = [(-1.238, .667), (-1.036, .653), (-1.010, .630), (-1.038, .613), (-1.238, .619)]

def bodywork():
    b = shell(*cage(len(XS) - 1, len(A) - 1, KK - 1, btop, bskirt), 2, "paint"); clean = Mesh(b.P, b.N, b.T, b.S, b.U)
    wells(b); flank = lambda P: P[:, 2] > .6; top = lambda P: P[:, 1] > .69; nose = lambda poly, x=1.75: lambda P: np.maximum(sdf(poly, P[:, 2], P[:, 1]), x - P[:, 0]); rear = lambda poly, x=-2.0: lambda P: np.maximum(sdf(poly, P[:, 2], P[:, 1]), P[:, 0] - x)
    # headlamps: a deep bowl behind a clear cover
    h = b.cut(lambda P: lampf(P) - .002, "x", size=.014); cover = b.take(h); cover.S[:] = "cover"; cover.P = cover.P - .003 * cover.N
    b.drop(h)
    # the mouth
    rolled(b, nose(MOUTH, 1.9), move(-.13, .0, 0), "dark", "dark", .006, (-.006, 0, 0), .018, "paint")
    # bonnet: shut lines, and the seam under each lamp
    seam(b, [(.59, .640), (.50, .595), (.385, .49), (.335, .40), (.335, .30), (.37, .19), (.385, .10), (.390, 0), (.390, -.02)], TOPX, .0024, "seam", top, .014, ["paint"])
    seam(b, [(.592, .650), (.52, .672), (.44, .700), (.392, .722), (.374, .738), (.366, .752)], TOPX, .0022, "seam", lambda P: P[:, 1] > .762, .012, ["paint"]); seam(b, [(.378, .775), (.366, .74), (.354, .64), (.346, .50), (.346, .405), (.86, .397)], SIDEV, .0022, "seam", lambda P: (P[:, 2] > .6) & (P[:, 1] < .762), .014, ["paint"]); seam(b, [(1.995, .540), (2.008, .525), (2.030, .470)], SIDEV, .0020, "seam", lambda P: P[:, 2] > .40, .010, ["paint"])
    # doors, hatch
    seam(b, DOOR, SIDEV, .0022, "seam", flank, .014, ["paint"]); steep = line([(0, 1), (.28, 1.1), (.38, 1.5), (.44, 2.0), (.47, 2.2)]); g = lambda P: polyline(P[:, TOPX], HATCH) * steep(P[:, 2]); band(b, g, .0024, "seam", lambda P: (P[:, 1] > .70) & (abs(g(P)) < .06), .012, ["paint"])
    gl = lambda P: SB(P, GLASS, (0, 2), lambda P: (P[:, 1] > .85) & (P[:, 0] < -1.2)); b.cut(lambda P: gl(P) - .022, "gloss", ["paint", "seam"], .018); b.cut(lambda P: gl(P) - .019, "chrome", ["gloss"], .014); b.cut(lambda P: gl(P) - .004, "gloss", ["chrome"], .014); b.cut(gl, "window", ["gloss"], .018)
    # side windows run onto this part too
    glazing(b)
    # tail
    rolled(b, rear(RECESS), move(.060, 0, 0), "black", "black", .008, (.004, 0, 0), .018, "paint")
    # open under the glass
    g = lambda P: np.maximum.reduce([CUT(P) - P[:, 0], P[:, 0] - .19, P[:, 2] - SIDEB(P[:, 0]) + .022, .70 - P[:, 1], P[:, 0] - np.interp(P[:, 2], *GLASSX) + .012]); b.drop(b.cut(g, size=.03))
    return b.clean(), cover, clean

def glazing(m):                                                    # chrome round the side windows, on the roof and on the body behind it
    side_ = lambda P: (P[:, 2] > .40) & (P[:, 0] < -.09 - .47 * (P[:, 1] - .80)) & (P[:, 1] > .80)
    out = lambda P: SB(P, CHROME, (0, 1), side_); q = lambda P: SB(P, QUART, (0, 1), side_); d = lambda P: SB(P, DOORW, (0, 1), side_); m.cut(lambda P: out(P) - .004, "gloss", ["paint"], .016); m.cut(out, "chrome", ["gloss"], .014)
    for w in (q, d): m.cut(lambda P: w(P) - .004, "gloss", ["chrome"], .012); m.cut(w, "window", ["gloss"], .014)
    seam(m, [(-.794, 1.150), (-.691, .851), (-.685, .834)], SIDEV, .0028, "gloss", side_, .010, ["chrome"])

FAR = None; LINING = []; DX, DY, SEAT = -.80, .030, .30
def canopy():
    from mathutils.bvhtree import BVHTree
    c = shell(*cage(len(CX) - 1, len(CA) - 1, 4, ctop, cskirt), 2, "paint"); b = shell(*cage(len(XS) - 1, len(A) - 1, KK - 1, btop, bskirt), 2, "paint")
    c.drop(c.cut(lambda P: P[:, 0] - CUT(P) + .02, size=.03)); c = c.clean(); at = CUT(c.P); tree = BVHTree.FromPolygons(b.P.tolist(), b.T.tolist())
    for q in np.flatnonzero(c.P[:, 0] < at + .26):
        p, _, t, _ = tree.find_nearest(c.P[q].tolist()); p = np.array(p); a = b.P[b.T[t]]; w = np.linalg.lstsq(np.vstack([a.T, [1, 1, 1]]), np.r_[p, 1], rcond=None)[0]; n = unit((w[:, None] * b.N[b.T[t]]).sum(0)); k = float(step((at[q] + .26 - c.P[q, 0]) / .25)); c.P[q] += (p - c.P[q]) * k; c.N[q] = unit(c.N[q] * (1 - k) + n * k)
    for q in np.flatnonzero((c.P[:, 0] < -.10) & (c.P[:, 1] < .85)):   # the foot of the side runs smoothly into the shoulder
        p, n, _, d = tree.find_nearest(c.P[q].tolist()); k = float((1 - step(d / .030)) * step((.850 - c.P[q, 1]) / .014)); c.N[q] = unit(c.N[q] * (1 - k) + np.array(n) * np.sign(np.dot(n, c.N[q])) * k)
    smooth = Mesh(c.P, c.N, c.T, c.S, c.U); glazing(c); c.cut(lambda P: np.maximum.reduce([-.158 - .47 * (P[:, 1] - .80) - P[:, 0], P[:, 1] - 1.160, .46 - P[:, 2]]), "chrome", ["paint"], .016)
    front_ = lambda P: P[:, 0] > -.092 - .47 * (P[:, 1] - .80); head = lambda P: np.where(front_(P), np.where(P[:, 1] > 1.10, np.interp(P[:, 2], [0, .2, .36, .45, .54], [-.292, -.283, -.272, -.262, -.255]) - P[:, 0], -.02), 9.); c.cut(head, "chrome", ["paint", "gloss"], .018)
    ws = lambda P: np.where(front_(P), sdf(SCREENG, P[:, 2], P[:, 1]), 9.); c.cut(lambda P: ws(P) - .004, "gloss", ["chrome"], .016); c.cut(ws, "window", ["gloss"], .020)
    gl = lambda P: SB(P, GLASS, (0, 2), lambda P: (P[:, 1] > .85) & (P[:, 0] < -1.2)); b2 = b.take((b.mid()[:, 0] < CUT(b.mid()) + .01) & (b.mid()[:, 0] > -2.0) & (b.mid()[:, 1] > .80) & (b.mid()[:, 2] < .50)); b2.cut(lambda P: gl(P) - .004, "window", size=.03)
    LINING[:] = [lining(c, lambda p: (p[:, 1] > .955)), lining(b2, lambda p: p[:, 1] > 0, n=500)]
    return c.clean(), smooth

def cabin(top):
    m = Mesh()
    for q in LINING: m.add(q)
    rim = path((.20, 0), (.19, .20), (.10, .36), (0, .52), (-.10, .64), (-.4, .640), (-.8, .625), (-1.1, .585), (-1.35, .535), (-1.6, .48), n=4)
    m.add(tub(rim, lambda x: float(SIDEY(min(x, .2))) - .012, .232)); m.add(facing(grid([[(x, y, z) for x, y in ((.20, .228), (-.4, .228), (-1.10, .236))] for z in (0, .3, .59)], "dark"), (0, 2, 0)))
    m.add(facing(grid([[(x, y, z) for x, y in ((-1.08, .236), (-1.15, .50), (-1.20, .70), (-1.60, .690), (-1.86, .640))] for z in (0, .25, .54)], "trim"), (.4, 1.8, 0))); m.add(dash(line(list(zip(*GLASSX))), (0, .13, .27, .40, .48, .56), -.06, .800)); m.add(box((-1.0, .23, 0), (.05, .42, .085), "dash")); m.add(tube([(-.30, .42, .0), (-.28, .52, .0)], .010, "chrome", 8))
    q = seat(DX, DY, SEAT, False); q.S[q.S == "seat"] = "hide"; m.add(q); return m, driver(DX, DY, -SEAT, "red")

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
    ray = finder(clean, roof, flipz(clean), flipz(roof)); body = finder(clean); m, fine, one = Mesh(), Mesh(), Mesh(); hit = lambda o, d: ray(tuple(o), tuple(d)); top = lambda x, z: ray((x, 3, max(abs(z), .002)), (0, -1, 0))[1]; deck = lambda x, z: body((x, 3, max(z, .002)), (0, -1, 0))
    low = lambda x, z: next(p[1] for q in np.arange(0, .3, .01) for p in [body((x, 3, max(z - q, .002)), (0, -1, 0))] if p is not None); out = lambda x, y: body((x, y, 3), (0, 0, -1)); face_ = lambda y, z: body((4, y, max(z, .002)), (-1, 0, 0))[0]; back_ = lambda y, z: body((-4, y, max(z, .002)), (1, 0, 0))[0]
    m.add(facing(grid([[(x, float(LOWY(x)) + (.014 if x > -1.5 else .050), w * z) for w in (0, .5, 1)] for x, z in ((1.84, .46), (1.70, .56), (1.695, .45), (.865, .45), (.86, .60), (-.825, .60), (-.83, .45), (-1.675, .45), (-1.68, .54), (-1.95, .46))], "dark"), (0, -9, 0)))
    for poly, zi in ((WELLF, .47), (WELLR, .46)):                     # inside the wheel openings
        cx = FX if poly is WELLF else RX; arc = [(x + .008 * np.sign(x - cx), max(y, float(LOWY(x)) + .016) + (.006 if y > .3 else 0)) for x, y in poly]; rows = []
        for x, y in arc: q = out(x, y); z1 = (.62 if q is None else float(q[2])) - .010; rows.append([(x, min(y, float(low(x, z)) - .012), z) for z in (z1, (z1 + .60) / 2, .60, .53, zi)])
        m.add(facing(grid(rows, "dark"), (cx, .25, .6))); m.add(facing(grid([[(p[-1][0], float(LOWY(p[-1][0])) + .016, zi), p[-1]] for p in rows], "dark"), (cx, .3, 3)))
    # headlamps: chrome ring, the round lamp deep inside
    ring = np.array([LC + a * LU + b_ * LV for a, b_ in LAMP]); far = [body(tuple(p + .3 * LN), tuple(-LN)) for p in ring]; ring = np.array([q if q is not None else p for p, q in zip(ring, far)]); m.add(outward(tube(np.vstack([ring, ring[:1]]) + .002 * LN, .0095, "chrome", 7, caps=False)))
    flat_ = np.array(LAMP) - np.mean(LAMP, 0); mid = np.mean(LAMP, 0); at = lambda q, d: [LC + (mid[0] + q * a) * LU + (mid[1] + q * b_) * LV - d * LN for a, b_ in flat_]
    m.add(facing(grid([[p - .0 * LN for p in ring], at(.985, .022), at(.96, .050), at(.88, .078), at(.70, .096), at(.40, .104), at(.001, .106)], "bowl", closed=True), LC + 3 * LN))
    def pad(loop, on, n, rows, slot):                               # a raised lens or frame: loop in 2D, on(u, v): the point on the car, n: the way out
        q = np.vstack([np.linspace(a, b_, max(1, int(np.hypot(*(np.array(b_) - a)) / .02)), endpoint=False) for a, b_ in zip(loop, list(loop[1:]) + [loop[0]])]); c = (q.min(0) + q.max(0)) / 2; wide = (q.max(0) - q.min(0)) / 2; n = np.array(n) / np.linalg.norm(n); g = []
        for inset, h in rows: k = 1 - inset / wide; g.append([np.array(on(*(c + (p - c) * k))) + h * n for p in q])
        g.append([np.mean(g[-1], 0)] * len(q)); t = grid(g, slot, closed=True); m.add(flat(t if (t.N @ n).sum() > 0 else Mesh(t.P, -t.N, t.T[:, ::-1], t.S), 38))
    sideon = lambda x, y: out(x, y); nf = (.5, .02, .87); L_ = [np.array(p) for p in IND]; cut_ = lambda lo, hi: [p for p in ([(np.clip(p[0], lo, hi), max(p[1], .456)) for p in L_])]
    pad([p + (p - (1.835, .480)) * (.035, .13) for p in L_], sideon, nf, ((0, -.002), (0, .003), (.003, .0045)), "chrome"); pad(cut_(1.70, 1.8795), sideon, nf, ((0, .002), (.001, .009), (.004, .0125), (.012, .0145)), "amber"); pad(cut_(1.8825, 1.96), sideon, nf, ((0, .002), (.001, .009), (.004, .0125), (.010, .0145)), "clear")
    na = np.array([-1, 0, 1]) / 2 ** .5; aft = lambda u, y: body(tuple(np.array([u / 2 ** .5, y, u / 2 ** .5]) + 2 * na), tuple(-na))
    pad(TAILO, aft, na, ((0, -.004), (0, .008), (.002, .013), (.006, .015)), "chrome")
    for lo, hi in ((-1.240, -1.128), (-1.121, -1.0)): pad([(np.clip(u, lo, hi), y) for u, y in smooth_loop([(-1.238, .667), (-1.238, .667), (-1.12, .660), (-1.036, .653), (-1.036, .653), (-1.010, .630), (-1.010, .630), (-1.038, .613), (-1.038, .613), (-1.12, .615), (-1.238, .619), (-1.238, .619)], 3)], aft, na, ((0, .010), (.001, .018), (.004, .021), (.012, .0225)), "tail3")
    c0, look = np.array([1.795, .640, .645]), np.array([1, -.02, .02]); lk, rt, ov = frame(look); disc = lambda d, q: [c0 + d * lk + q * (np.cos(t) * rt + np.sin(t) * ov) for t in np.linspace(0, 2 * np.pi, 28, endpoint=False)]
    m.add(outward(grid([disc(-.05, .066), disc(-.012, .083), disc(-.002, .084), disc(.002, .079), disc(-.004, .075)], "chrome", closed=True))); rows = []
    for k in range(29):                                            # fluted glass
        u = np.sin((k / 28 - .5) * np.pi) * .9985; h = (1 - u * u) ** .5; rows.append([c0 + (.0145 * np.clip(1 - u * u - (v * h) ** 2, 0, 1) ** .8 - .002 + .0011 * (k % 2)) * lk + .076 * (u * rt + v * h * ov) for v in np.linspace(-1, 1, 7)])
    m.add(facing(grid(rows, "lens"), c0 + 3 * lk))
    # chrome strip along each wing
    m.add(outward(tube([(x, float(deck(x, z)[1]) + .001, z) for x, z in path((.592, .655), (.74, .641), (1.01, .640), (1.21, .650), (1.364, .643), (1.546, .640), (1.62, .637), (1.695, .634), n=3)], .0052, "chrome", 6)))
    # bumpers: a blade that wraps round each corner
    def wrap(c, y, a0, a1, n): return [body((c + 3 * np.cos(t), y, 3 * np.sin(t)), (-np.cos(t), 0, -np.sin(t))) for t in np.linspace(a0, a1, n)]
    def blade_(P, y, h, d):
        P = np.array(P); t = unit(np.gradient(P * [1, 0, 1], axis=0)); n = np.c_[t[:, 2], 0 * t[:, 0], -t[:, 0]]; n = n * np.sign((n * (P - P.mean(0) + (0, 0, -.2))).sum(1).sum()); k = np.linspace(0, 1, len(P)); rows = []
        for p, q, u in zip(P, n, k): Y, H, D = float(y(u)), float(h(u)), float(d(u)); rows.append([(*(p + q * D * a)[[0]], Y + H * b_, (p + q * D * a)[2]) for a, b_ in ((-.4, 1), (.25, 1.0), (.70, .72), (1, .1), (.95, -.35), (.55, -.85), (-.4, -1))])
        return outward(grid(rows, "chrome", closed=True, caps=True))
    ang = lambda c, x, z: np.arctan2(z, x - c); P = wrap(1.35, .445, ang(1.35, 1.652, .782), ang(1.35, 2.09, .285), 28); m.add(blade_(P, curve([(0, .442), (.5, .444), (1, .442)]), curve([(0, .004), (.12, .012), (.5, .024), (.9, .029), (.97, .020), (1, .006)]), curve([(0, .010), (.15, .022), (.6, .034), (.92, .038), (1, .012)])))
    P = wrap(-1.55, .575, ang(-1.55, -1.344, .796), ang(-1.55, -2.24, .29), 28); m.add(blade_(P, curve([(0, .577), (.5, .578), (.8, .582), (1, .582)]), curve([(0, .004), (.12, .010), (.5, .020), (1, .027)]), curve([(0, .010), (.15, .020), (.6, .032), (1, .042)])))
    def horn(rows, zc, half, sg):                                  # an overrider: rows of (y, how far it stands out)
        rows = path(*rows, n=3); g = [[(x - sg * .055 * k * abs(a) ** 3.2 - (sg * .06 * k ** 2 if abs(a) > 1 else 0), y, zc + half * k * np.clip(a, -1, 1)) for a in (-1.01, -1, -.93, -.8, -.6, -.3, 0, .3, .6, .8, .93, 1, 1.01)] for y, x, k in rows]; return outward(grid(g, "chrome", closed=True, caps=True))
    m.add(horn([(.366, 2.115, .60), (.371, 2.136, .85), (.385, 2.149, .98), (.43, 2.160, 1), (.48, 2.158, 1), (.515, 2.146, .96), (.538, 2.122, .84), (.549, 2.092, .55)], .369, .034, 1)); m.add(horn([(.499, -2.258, .60), (.505, -2.278, .85), (.52, -2.291, .98), (.57, -2.302, 1), (.63, -2.300, 1), (.668, -2.287, .96), (.690, -2.262, .84), (.700, -2.232, .55)], .327, .036, -1))
    # the bar across the mouth with its badge
    X = 2.050; m.add(outward(tube([(X, .453, 0), (X + .004, .453, .10), (X + .008, .453, .20), (X + .004, .453, .300)], [.0095, .0085, .0070, .0055], "chrome", 8, 1.3))); one.add(outward(tube([(X, .453, 0), (X + .017, .453, 0), (X + .021, .453, 0)], [.032, .031, .026], "chrome", 28))); one.add(outward(tube([(X + .01, .453, 0), (X + .0235, .453, 0)], [.024, .023], "red", 24))); one.add(outward(tube([(X + .01, .453, 0), (X + .0255, .453, 0)], [.011, .010], "chrome", 14)))
    # bonnet louvres on both sides of the bulge
    for k in range(14):
        x = .395 + k * .0262; z0, z1 = .222 + .001 * k, .372 - .0035 * abs(k - 5); rows = []
        for t in np.linspace(0, 1, 6): z = z0 + (z1 - z0) * t; e = np.sin(np.pi * np.clip(t, .04, .96)) ** .5; rows.append([(x + dx, float(deck(x + dx, z)[1]) + h * e - .001 * (1 - e), z) for dx, h in ((.011, .0), (.002, .0052), (-.007, .0082), (-.0075, .0066))])
        fine.add(facing(grid(rows, "paint"), (0, 9, 0))); fine.add(facing(grid([[r[3], (r[3][0] - .001, r[3][1] - .0095 * np.sin(np.pi * np.clip(t, .04, .96)) ** .5, r[3][2])] for r, t in zip(rows, np.linspace(0, 1, 6))], "dark"), (-9, 1, .3)))
    # door handles, fuel flap
    a, b_ = out(-.668, .750), out(-.492, .733); m.add(outward(tube([a + (0, 0, .000), a + (.012, 0, .020), a + (.06, -.004, .026), a * .4 + b_ * .6 + (0, 0, .022), b_ + (0, 0, .004)], [.008, .012, .0085, .0080, .0045], "chrome", 8))); m.add(outward(tube([a + (0, 0, -.004), a + (0, 0, .024), a + (0, 0, .028)], [.015, .014, .010], "chrome", 14)))
    flap = path((-1.786, .490), (-1.754, .485), (-1.682, .509), (-1.647, .557), (-1.625, .604), (-1.665, .621), (-1.754, .602), (-1.778, .572), (-1.786, .490), n=3); one.add(tube([(x, float(deck(x, z)[1]) - .0012, -z) for x, z in flap], .0026, "seam", 5, caps=False))
    # tail: round lamps, plate, plate lamps, pipes, names
    p = np.array([-2.197, .647, .410]); w = unit(np.array([[-1, 0, .75]]))[0]; m.add(outward(tube([p, p + .018 * w, p + .021 * w], [.026, .0255, .022], "chrome", 18))); m.add(outward(tube([p + .01 * w, p + .024 * w, p + .029 * w], [.0195, .0185, .011], "tail3", 16)))
    p = np.array([-2.262, .640, .365]); m.add(outward(tube([p, p + (-.004, 0, .004)], .013, "tail3", 12)))
    xp = back_(.60, .0) + .010; m.add(box((xp, .508, 0), (xp + .012, .626, .205), "black")); words(one, None, "E TYPE", "white", (xp - .0015, .567, 0), (0, 0, 1), (0, 1, 0), .072, 1.0, shear=0, bold=.03); m.add(ball((xp + .012, .610, .243), (.018, .016, .016), "chrome", n=8))
    for q in (1,): m.add(outward(tube(path((-1.55, .265, .10), (-1.85, .275, .085), (-2.00, .305, .075), (-2.12, .338, .075), (-2.190, .350, .078), n=3), .0215, "exh", 14, caps=False))); m.add(facing(grid([[(-2.188, .350 + r_ * np.sin(t), .078 + r_ * np.cos(t)) for t in np.linspace(0, 2 * np.pi, 15)] for r_ in (.0215, .018)], "exh"), (-9, .37, .08))); m.add(facing(grid([[(-2.168, .347 + r_ * np.sin(t), .0775 + r_ * np.cos(t)) for t in np.linspace(0, 2 * np.pi, 13)] for r_ in (.021, .001)], "dark"), (-9, .37, .08)))
    m.add(outward(tube([(-1.45, .262, .10), (-1.52, .262, .10), (-1.80, .275, .088), (-1.87, .28, .085)], [.03, .055, .055, .03], "exh", 14)))
    w = (.42, -1, 0)
    for t, x, z, h, k in (("E-Type", -2.032, .012, .026, 1.15), ("JAGUAR", -2.078, 0, .021, 1.30), ("4.2", -2.116, 0, .021, 1.2)): words(one, hit, t, "badge", (x, float(top(x, z)), z), (0, 0, 1), (.9, .42, 0), h, k, way=w, shear=.2, bold=.03, lift=.0035, size=.012)
    # wipers
    on = lambda pts, h: [np.array([x, top(x, abs(z)) + h, z]) for x, z in pts]
    for a, b_, c, d in (((.135, .315), (-.012, .490), (-.078, .590), (.055, .392)), ((.172, -.030), (.095, .200), (.035, .335), (.150, .070)), ((.120, -.345), (.128, -.110), (.110, -.255), (.142, .030))): one.add(tube(on([a, ((a[0] + b_[0]) / 2, (a[1] + b_[1]) / 2), b_], .016), [.0055, .0045, .0035], "chrome", 6)); one.add(tube(on(path(c, b_, d, n=3), .008), .0042, "ink", 5)); one.add(ball(tuple(on([a], .010)[0]), (.012, .012, .012), "chrome", n=6))
    i, d = cabin(top); m.add(i); one.add(d)
    global FAR; FAR = Mesh(); return m, fine, one

def wheel(R, w, hi):                                               # about the hub, outer face towards +z: wire wheels, a two-eared nut
    n, lip, z = 64 if hi else 28, .208, w / 2; m = Mesh(); zr = .058
    m.add(lathe([(lip - .004, zr - .006), (lip + .008, zr + .010), (lip + .030, z - .003), (R - .045, z), (R - .018, z - .006), (R - .004, z - .022), (R, z - .045), (R, -z + .04), (R - .01, -z + .012), (lip, -z)] if hi else [(lip, zr), (lip + .03, z - .002), (R - .02, z - .004), (R, z - .035), (R, -z + .02), (lip, -z)], "tyre", n))
    m.add(lathe([(lip + .003, zr - .004), (lip + .001, zr + .003), (lip - .005, zr + .001), (lip - .010, zr - .010), (lip - .013, zr - .022), (lip - .030, zr - .034), (lip - .036, 0), (lip - .030, -z + .03)] if hi else [(lip + .002, zr), (lip - .010, zr - .010), (lip - .034, zr - .040), (lip - .034, -z + .05)], "wire", n)); m.add(lathe([(lip - .03, -z + .028), (.02, -z + .028)], "dark", n // 2))
    hub = [(.030, .068), (.044, .062), (.047, .040), (.043, .025), (.043, -.015), (.052, -.030), (.052, -.045)]; m.add(outward(lathe(hub if hi else hub[::2], "wire", 20 if hi else 8)))
    def spokes(count, r0, z0, r1, z1, lean, off, thick):
        for k in range(count):
            t = (k + off) * 2 * np.pi / count; a = t + lean * (1 if k % 2 else -1); A_, B_ = np.array([r0 * np.cos(a), r0 * np.sin(a), z0]), np.array([r1 * np.cos(t), r1 * np.sin(t), z1]); d = unit((B_ - A_)[None])[0]; e = unit(np.cross(d, [[0, 0, 1]]))[0]; f = np.cross(d, e); an = np.array([np.pi / 2, np.pi / 2 + 2.1, np.pi / 2 - 2.1]); f = f * np.sign(f[2])
            m.add(outward(grid([[p + thick * (np.cos(q) * e + np.sin(q) * f) for q in an] for p in (A_, B_)], "wire", closed=True)))
    if hi: spokes(36, .044, .050, lip - .028, zr - .030, .62, 0, .0021); spokes(36, .050, -.036, lip - .020, zr - .026, .62, .5, .0021)
    else: spokes(14, .040, .045, lip - .028, zr - .034, .5, 0, .0030)
    m.add(outward(tube([(0, 0, .055), (0, 0, .076), (0, 0, .088), (0, 0, .094)], [.033, .031, .024, .012], "chrome", 20 if hi else 8)))
    for q in (0, np.pi): c, s_ = np.cos(q + .6), np.sin(q + .6); m.add(outward(tube([(.018 * c, .018 * s_, .078), (.040 * c, .040 * s_, .086), (.060 * c, .060 * s_, .092), (.068 * c, .068 * s_, .092)], [.013, .013, .010, .004], "chrome", 8 if hi else 4, .55)))
    if hi: m.add(lathe([(.140, -.052), (.140, -.040), (.05, -.040)], "disc", 32))
    return m

MATS = {**PC_MATS, "paint": dict(c="#5e0f20", r=.24, m=.30, paint=1), "bowl": dict(c="#4a0c19", r=.4, m=.1), "badge": dict(c="#e2e4e6", r=.3, m=.2), "chrome": dict(c="#d3d6da", r=.14, m=.9), "wire": dict(c="#c3c7cc", r=.24, m=.8), "gloss": dict(c="#0d0e10", r=.3, m=.05), "red": dict(c="#B01018", r=.3, m=.0), "black": dict(c="#121315", r=.5, m=.05), "seam": dict(c="#120306", r=.95, m=0), "ink": dict(c="#0c0d0f", r=.5, m=0), "hide": dict(c="#1f1d1d", r=.6, m=0), "exh": dict(c="#8d8f92", r=.3, m=.7), "disc": dict(c="#55585d", r=.4, m=.35), "tail3": dict(c="#a01014", r=.12, m=0), "amber": dict(c="#c9520a", r=.12, m=0), "clear": dict(c="#d9dde2", r=.10, m=.2), "lens": dict(c="#d5dce3", r=.10, m=.55), "dash": dict(c="#17181a", r=.6, m=0)}

if __name__ == "__main__":
    glow = [[x + MOVE, y, s * z, .05, .03] for x, y, z in ((-2.21, .645, .41), (-2.10, .640, .52)) for s in (1, -1)]
    build("pc/etype", "Jaguar E-Type, for a detailed view", dict(L=L, W=W, foot=.70, wsX=.17 + MOVE, glow=glow, mats=MATS), bodywork, canopy, extras, wheel,
        front=FRONT, rear=REAR, hi=(20000, 4600), lo=(5400, 1000, 2400), crease=1.7, move=MOVE, clear=True, far=lambda: FAR)
