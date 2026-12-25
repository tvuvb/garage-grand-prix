"""Acura NSX, grey metallic with a black roof, for a detailed view: written to js/models/pc/nsx.js.

Nine photos of the car were lined up with each other (wheels, lamps, window corners, openings, shut lines), which gives the position of
each point in metres, to a centimetre or so. The curves below go through those points.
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

L, W, MOVE = 4.42, 1.94, -.085                                     # the measured middle of the axles is slid so that the car sits centred
FX, RX, FR, RR = 1.315, -1.315, .327, .3455                        # axles and tyre radii
FRONT, REAR = (FX, FR, .820, .245), (RX, RR, .805, .305)           # hub x, y, z and tyre width

# ── body, cabin and deck in one piece: seven columns from the middle out to the crest of the wings, each from nose to tail: (x, z, y) ──
C0 = [(2.222, 0, .549), (2.15, 0, .592), (2.05, 0, .632), (1.9, 0, .675), (1.7, 0, .719), (1.5, 0, .755), (1.35, 0, .780), (1.257, 0, .797), (1.1, 0, .868), (.9, 0, .955), (.7, 0, 1.037), (.5, 0, 1.112), (.40, 0, 1.146), (.33, 0, 1.166), (.2, 0, 1.178), (0, 0, 1.183), (-.25, 0, 1.180), (-.45, 0, 1.170), (-.55, 0, 1.161), (-.75, 0, 1.128), (-1.0, 0, 1.075), (-1.25, 0, 1.010), (-1.455, 0, .948), (-1.6, 0, .922), (-1.75, 0, .910), (-1.9, 0, .911), (-2.03, 0, .920)]
C1 = [(2.178, .25, .559), (2.1, .25, .598), (2.0, .25, .635), (1.85, .25, .676), (1.7, .25, .708), (1.5, .25, .748), (1.35, .25, .778), (1.260, .25, .797), (1.1, .25, .866), (.9, .24, .952), (.7, .235, 1.032), (.5, .23, 1.107), (.32, .23, 1.163), (.2, .23, 1.174), (0, .23, 1.179), (-.25, .23, 1.176), (-.45, .24, 1.166), (-.535, .24, 1.156), (-.75, .23, 1.120), (-1.0, .22, 1.063), (-1.25, .20, .985), (-1.41, .19, .934), (-1.6, .22, .915), (-1.75, .25, .906), (-1.9, .27, .908), (-1.978, .27, .914)]
C2 = [(2.118, .41, .568), (2.05, .42, .600), (1.95, .43, .636), (1.8, .45, .674), (1.7, .46, .700), (1.5, .47, .748), (1.35, .46, .780), (1.250, .45, .800), (1.1, .44, .862), (.9, .43, .945), (.7, .42, 1.024), (.5, .41, 1.098), (.30, .40, 1.163), (.2, .40, 1.168), (0, .40, 1.171), (-.25, .40, 1.167), (-.42, .40, 1.155), (-.51, .39, 1.145), (-.75, .37, 1.098), (-1.0, .33, 1.028), (-1.25, .29, .950), (-1.375, .28, .924), (-1.6, .34, .912), (-1.75, .38, .902), (-1.85, .40, .898), (-1.922, .41, .896)]
C3 = [(2.062, .505, .580), (2.0, .52, .605), (1.9, .55, .640), (1.8, .58, .672), (1.7, .61, .706), (1.55, .64, .752), (1.4, .66, .784), (1.245, .67, .804), (1.12, .705, .816), (.950, .739, .812), (.85, .706, .858), (.73, .670, .916), (.618, .636, .972), (.496, .600, 1.031), (.354, .559, 1.092), (.209, .517, 1.154), (.1, .515, 1.158), (-.1, .515, 1.160), (-.3, .515, 1.153), (-.45, .518, 1.142), (-.54, .519, 1.134), (-.69, .494, 1.094), (-.85, .465, 1.050), (-1.0, .440, 1.007), (-1.17, .410, .958), (-1.325, .383, .914), (-1.45, .42, .908), (-1.6, .46, .905), (-1.75, .50, .891), (-1.868, .515, .880)]
C4 = [(2.005, .60, .596), (1.95, .615, .620), (1.85, .645, .656), (1.75, .675, .690), (1.6, .71, .742), (1.45, .73, .782), (1.3, .745, .806), (1.15, .765, .814), (1.0, .785, .812), (.9, .792, .828), (.834, .779, .862), (.749, .755, .909), (.656, .727, .954), (.53, .699, 1.010), (.40, .672, 1.056), (.30, .655, 1.088), (.15, .650, 1.112), (0, .652, 1.124), (-.15, .652, 1.122), (-.30, .650, 1.110), (-.50, .662, 1.066), (-.65, .680, 1.033), (-.80, .700, 1.000), (-.92, .708, .966), (-1.02, .690, .948), (-1.12, .650, .938), (-1.25, .610, .932), (-1.45, .590, .922), (-1.6, .60, .905), (-1.75, .63, .878), (-1.80, .64, .868)]
C5 = [(1.945, .70, .608), (1.85, .73, .645), (1.75, .755, .685), (1.6, .775, .745), (1.45, .785, .792), (1.3, .79, .816), (1.15, .795, .820), (1.0, .805, .812), (.90, .803, .806), (.75, .800, .795), (.65, .795, .792), (.44, .782, .796), (.23, .780, .807), (.01, .780, .821), (-.21, .773, .837), (-.45, .752, .853), (-.58, .735, .864), (-.70, .723, .876), (-.80, .725, .900), (-.90, .745, .925), (-1.0, .735, .935), (-1.12, .705, .936), (-1.25, .68, .938), (-1.45, .67, .930), (-1.6, .68, .903), (-1.70, .705, .870), (-1.755, .715, .858)]
CREST = [(1.880, .79, .620), (1.80, .815, .655), (1.7, .825, .697), (1.6, .825, .737), (1.45, .82, .795), (1.3, .818, .819), (1.15, .82, .821), (1.0, .83, .806), (.88, .83, .785), (.7, .825, .772), (.45, .818, .770), (.2, .818, .778), (-.05, .815, .792), (-.3, .805, .812), (-.5, .79, .834), (-.62, .785, .850), (-.75, .79, .875), (-.88, .80, .895), (-1.0, .80, .905), (-1.15, .79, .912), (-1.3, .785, .914), (-1.45, .78, .905), (-1.58, .785, .878), (-1.665, .806, .842)]
XF, XE, XN, XT = 1.62, -1.44, 2.222, -2.03
XS = [2.222, 2.16, 2.09, 2.01, 1.93, 1.85, 1.77, 1.69, 1.62, 1.53, 1.44, 1.35, 1.25, 1.14, 1.03, .92, .82, .72, .61, .48, .34, .20, .05, -.10, -.25, -.40, -.52, -.62, -.72, -.82, -.92, -1.03, -1.14, -1.24, -1.34, -1.44, -1.53, -1.62, -1.72, -1.81, -1.90, -1.97, -2.03]
CO = [C0, C1, C2, C3, C4, C5, CREST]; CZ, CY = [[curve(sorted((r[0], r[q]) for r in rows)) for rows in CO] for q in (1, 2)]
FX_ = [c[0][0] for c in CO]; RX_ = [c[-1][0] for c in CO]; A = CO; KK = 7
def ends(x): return max(0., (x - XF) / (XN - XF)), max(0., (XE - x) / (XE - XT))
def btop(i, j):
    x = XS[i]; u, v = ends(x); x = XF + (FX_[j] - XF) * u if u else XE + (RX_[j] - XE) * v if v else x; return x, float(CY[j](x)), float(CZ[j](x))
# down the side: at each step (x, y, z)
S_ = [[(1.88, .555, .812), (1.80, .580, .848), (1.7, .625, .885), (1.6, .665, .905), (1.45, .725, .895), (1.3, .752, .885), (1.15, .752, .888), (1.0, .735, .892), (.88, .715, .890), (.7, .705, .872), (.4, .705, .862), (.1, .712, .862), (-.2, .725, .862), (-.45, .735, .868), (-.62, .752, .880), (-.8, .80, .885), (-1.0, .835, .890), (-1.15, .842, .905), (-1.3, .840, .908), (-1.45, .820, .902), (-1.58, .79, .900), (-1.70, .770, .860)],
      [(1.88, .475, .800), (1.80, .490, .858), (1.7, .535, .905), (1.6, .570, .922), (1.45, .665, .922), (1.3, .692, .918), (1.15, .672, .922), (1.0, .630, .925), (.88, .610, .930), (.7, .60, .912), (.4, .595, .902), (.1, .60, .900), (-.2, .61, .900), (-.45, .62, .905), (-.62, .635, .915), (-.8, .67, .925), (-1.0, .705, .948), (-1.15, .735, .960), (-1.3, .748, .964), (-1.45, .735, .960), (-1.58, .69, .940), (-1.70, .665, .872)],
      [(1.88, .375, .797), (1.80, .390, .856), (1.7, .41, .905), (1.6, .42, .920), (1.45, .45, .925), (1.3, .46, .925), (1.15, .46, .928), (1.0, .47, .930), (.88, .480, .934), (.7, .475, .915), (.4, .47, .905), (.1, .475, .905), (-.2, .485, .912), (-.45, .50, .920), (-.62, .515, .928), (-.8, .53, .938), (-1.0, .55, .955), (-1.15, .55, .960), (-1.3, .55, .962), (-1.45, .55, .955), (-1.58, .55, .935), (-1.70, .545, .885)],
      [(1.88, .275, .800), (1.80, .290, .855), (1.7, .30, .902), (1.6, .30, .915), (1.45, .30, .92), (1.15, .32, .925), (1.0, .34, .926), (.88, .345, .924), (.7, .340, .895), (.4, .335, .875), (.1, .345, .872), (-.2, .365, .888), (-.45, .385, .908), (-.62, .40, .925), (-.8, .41, .940), (-1.0, .42, .954), (-1.3, .42, .96), (-1.45, .42, .95), (-1.58, .42, .925), (-1.70, .425, .888)],
      [(1.88, .205, .812), (1.80, .205, .862), (1.7, .205, .905), (1.6, .205, .915), (1.15, .22, .918), (.93, .215, .915), (.8, .210, .895), (.55, .205, .870), (.28, .208, .860), (0, .220, .855), (-.3, .255, .880), (-.6, .305, .918), (-.93, .335, .948), (-1.3, .33, .95), (-1.45, .32, .935), (-1.58, .31, .915), (-1.70, .31, .880)],
      [(1.88, .155, .815), (1.80, .142, .868), (1.7, .134, .908), (1.6, .13, .92), (1.15, .13, .915), (.93, .128, .912), (.65, .125, .898), (.35, .128, .888), (.05, .145, .918), (-.27, .158, .940), (-.6, .160, .948), (-.95, .138, .936), (-1.3, .16, .93), (-1.45, .18, .92), (-1.58, .19, .900), (-1.70, .205, .860)]]
SY, SZ_ = [[curve(sorted((r[0], r[q]) for r in rows)) for rows in S_] for q in (1, 2)]
NOSE = [(.004, .490, -.005), (.028, .400, -.012), (.048, .320, -.014), (.058, .250, -.018), (.055, .205, -.040), (.030, .170, -.050)]     # in the middle: x, y; at the corner: x back (minus = forwards)
TAIL = [(.010, .855, .105), (-.030, .755, .125), (-.075, .620, .150), (-.055, .505, .170), (-.040, .370, .170), (-.020, .250, .120)]
def bskirt(i, j, k):
    x, y, z = btop(i, j)
    if k == 0: return x, y, z
    u, v = ends(XS[i]); k -= 1; c = min(z / .78, 1.) ** 4
    if j == 6: return float(x - NOSE[k][2] * u - TAIL[k][2] * v), float(SY[k](x)), float(SZ_[k](x))
    q, xc, zc, s = (NOSE, 1.88, .79, 1) if i == 0 else (TAIL, -1.665, .806, -1); dx = NOSE[k][0] if i == 0 else TAIL[k][0]; dc = -NOSE[k][2] if i == 0 else -TAIL[k][2]
    return float(x + dx * (1 - c) + dc * c), float(q[k][1] * (1 - c) + float(SY[k](xc)) * c), float(z * (1 + (float(SZ_[k](xc)) / zc - 1) * c))
def whole(level=2): return shell(*cage(len(XS) - 1, 6, KK - 1, btop, bskirt), level, "paint")
sharp = lambda *p: [q for q in p for _ in (0, 1)]
def opening(pts): return smooth_loop(pts, 4)
WELLF = opening(sharp((.937, .0), (.937, .14)) + [(.940, .30), (.965, .42), (1.03, .55), (1.10, .625), (1.19, .675), (1.30, .694), (1.43, .680), (1.55, .620), (1.64, .50), (1.677, .36), (1.676, .27)] + sharp((1.662, .14), (1.662, .0)))
WELLR = opening(sharp((-1.702, .0), (-1.702, .19)) + [(-1.697, .33), (-1.665, .46), (-1.585, .60), (-1.47, .69), (-1.36, .728), (-1.25, .732), (-1.14, .697), (-1.03, .60), (-.958, .455), (-.932, .28)] + sharp((-.937, .14), (-.937, .0)))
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
        h = b.cut(lambda P: np.maximum(side(poly)(P), .72 - P[:, 2]), size=size); E = b.rim(h); rest = b.T[~h]; have = {(int(t[(i + 1) % 3]), int(t[i])) for t in rest for i in range(3)}; b.drop(h); E = np.array([e for e in E if e in have])
        a, c = b.P[E[:, 0]], b.P[E[:, 1]]; k = len(a); q = np.arange(k); inn = np.array([0, 0, -depth]); b.add(Mesh(np.vstack([a, c, a + inn, c + inn]), None, np.vstack([np.c_[q, q + k, q + 2 * k], np.c_[q + k, q + 3 * k, q + 2 * k]]), "black"))
TOPX, TOPZ, SIDEV = [0, 2], [2, 0], [0, 1]
dist = lambda pts, P, uv: abs(polyline(P[:, uv], np.array(pts, float)))
def dent(b, h, shift, wall, floor=None):
    top = b.take(h); n0 = len(b.P); b.pocket(h, shift, wall, floor, soft=False); k = len(top.P); still = np.linalg.norm(b.P[n0:n0 + k] - top.P, axis=1) < 9e-4; b.P[n0:n0 + k][still] = top.P[still]; w = np.arange(len(b.P)) >= n0 + k; m_ = len(b.P) - n0 - k; q = m_ // 4; W = b.P[n0 + k:].reshape(4, q, 3); near = np.linalg.norm(W[2:] - W[:2], axis=2) < 9e-4; W[2:][near] = W[:2][near]; b.P[n0 + k:] = W.reshape(-1, 3); b.N[n0:n0 + k][still] = top.N[still]
    a, c, d = (b.P[b.T[:, q]] for q in range(3)); thin = np.linalg.norm(np.cross(c - a, d - a), axis=1) < 1e-9; b.drop((b.S == wall) & thin); return b
step = lambda t: (lambda q: q * q * (3 - 2 * q))(np.clip(t, 0, 1))


# ── outlines ──
SB = lambda P, poly, uv, ok: np.where(ok(P), sdf(poly, P[:, uv[0]], P[:, uv[1]]), 9.)
FU = lambda P: (P[:, 2] - P[:, 0]) * .70711                        # across the front corner, seen at 45 degrees
SU = lambda P, poly, ok: np.where(ok(P), sdf(poly, FU(P), P[:, 1]), 9.)
mirror = lambda H, n=1: smooth_loop([q for q in H + [(-a, b) for a, b in H[-2:0:-1]] for _ in range(2 if n == 1 else 1)], 2 if n == 1 else n)
poly_ = lambda *p: np.array(list(p) + [p[0]], float); lin = lambda *p: (lambda q, A=np.array(sorted(p), float): np.interp(q, A[:, 0], A[:, 1]))
TOP_ = mirror([(0, 1.262), (.15, 1.264), (.30, 1.262), (.43, 1.254), (.58, 1.240), (.68, 1.205), (.735, 1.140), (.752, 1.05), (.745, .960), (.706, .845), (.672, .732), (.637, .618), (.600, .496), (.559, .354), (.524, .230), (.516, .10), (.516, -.10), (.516, -.30), (.519, -.52), (.495, -.69), (.466, -.85), (.438, -1.01), (.410, -1.17), (.388, -1.300), (.372, -1.332), (.30, -1.360), (.20, -1.405), (.10, -1.438), (0, -1.452)], 3)      # (z, x): windscreen, black roof and rear window in one outline
GTOP = lin((-.6, .20), (-.52, .215), (-.395, .308), (-.234, .324), (0, .332), (.234, .324), (.395, .308), (.52, .215), (.6, .20)); GFOOT = lin((0, 1.215), (.30, 1.212), (.45, 1.200), (.58, 1.170), (.66, 1.110), (.72, .99), (.74, .94)); RTOP = lin((0, -.553), (.25, -.541), (.37, -.505), (.478, -.46), (.55, -.45)); RSIDE = lin((-1.40, .300), (-1.17, .355), (-.85, .418), (-.54, .475), (-.4, .48)); RLOW = lin((0, -1.418), (.12, -1.402), (.22, -1.366), (.32, -1.320), (.5, -1.28))
DOORW = np.array(smooth_loop(sharp((-.915, .955)) + [(-.80, .994), (-.713, 1.024), (-.60, 1.052), (-.502, 1.073), (-.40, 1.090), (-.293, 1.104), (-.18, 1.114), (-.06, 1.118), (.04, 1.116), (.134, 1.106), (.24, 1.090), (.334, 1.066), (.43, 1.034), (.526, .996), (.62, .954), (.705, .912), (.80, .862)] + sharp((.880, .820)) + [(.65, .799), (.44, .799), (.229, .811), (.011, .825), (-.214, .840), (-.454, .857)] + sharp((-.703, .880)), 3))
BAR = poly_((-.385, 1.14), (-.350, 1.14), (-.305, .80), (-.340, .80)); QUART = poly_((-1.0, 1.2), (-.560, 1.2), (-.590, .80), (-1.0, .80)); SAIL = poly_((.735, 1.0), (.95, 1.0), (.95, .78), (.690, .78))
HOODL = path((.728, 1.195), (.758, 1.245), (.776, 1.33), (.772, 1.42), (.732, 1.576), (.685, 1.70), (.637, 1.812), (.589, 1.916), (.533, 2.001), (.490, 2.072), n=3)
SLOT = np.array(smooth_loop(sharp((.677, 1.315)) + [(.640, 1.365), (.595, 1.43), (.550, 1.52), (.514, 1.64)] + sharp((.487, 1.755)) + [(.560, 1.695), (.622, 1.600), (.657, 1.47)], 3)); SLOTO = [(.690, 1.28), (.677, 1.315), (.657, 1.47), (.622, 1.600), (.560, 1.695), (.487, 1.755)]
LAMP = np.array(smooth_loop(sharp((-.470, .670)) + [(-.584, .660), (-.707, .648), (-.820, .632), (-.928, .614), (-1.030, .594)] + sharp((-1.097, .515)) + [(-.991, .530), (-.888, .546), (-.786, .560), (-.668, .574)] + sharp((-.549, .594)), 3)); AMB = poly_((-.440, .70), (-.556, .70), (-.604, .55), (-.440, .55))
BL = lin((.26, .10), (.275, .192), (.329, .250), (.381, .305), (.427, .358), (.465, .400), (.522, .422), (.591, .436), (.658, .460), (.721, .480), (.784, .498), (.842, .520), (.880, .545), (.895, .600), (.95, .66)); BT = lin((0, .487), (.143, .494), (.301, .514), (.40, .535), (.470, .562), (.500, .570), (.55, .555), (.688, .552), (.778, .565), (.846, .574), (.880, .586), (.895, .600), (.95, .66)); HE = lin((0, .549), (.171, .553), (.283, .560), (.387, .568), (.477, .574), (.52, .580), (.6, .59))
CORNER = np.array(smooth_loop(sharp((-.690, .531), (-.722, .512)) + [(-.790, .462), (-.872, .423), (-.957, .393), (-1.040, .376), (-1.110, .335)] + sharp((-1.168, .250)) + [(-1.087, .239), (-1.007, .238), (-.928, .241), (-.848, .248), (-.774, .285)] + [(-.722, .400), (-.694, .474)], 3))
MESH = np.array(mirror([(0, .468), (.143, .474), (.30, .488), (.355, .490), (.350, .425), (.318, .378), (.265, .348), (.123, .322), (0, .308)])); LOWER = np.array(mirror([(0, .262), (.20, .272), (.285, .262), (.245, .208), (0, .205)]))
LIPT = lin((0, .188), (.26, .190), (.389, .186), (.491, .192), (.591, .197), (.685, .192), (.782, .200), (.842, .168), (.865, .125), (.95, .10))
DOORF = path((.880, .815), (.888, .750), (.896, .690), (.902, .585), (.898, .463), (.882, .338), (.859, .212), n=3); DOORR = path((-.457, .862), (-.492, .825), (-.516, .785), (-.518, .740), (-.483, .640), (-.440, .520), (-.360, .385), (-.300, .296), (-.262, .262), (-.200, .243), n=3); SILL = path((-.930, .346), (-.617, .318), (-.40, .280), (-.20, .243), (-.026, .222), (.28, .210), (.576, .208), (.859, .211), n=3)
XC = lin((.50, -.36), (.520, -.445), (.622, -.590), (.740, -.712), (.872, -.828), (.955, -.915)); STEP = np.array(smooth_loop(sharp((-.870, .905)) + [(-.828, .872), (-.712, .740), (-.590, .622)] + sharp((-.440, .518), (-.10, .518), (-.10, .905)), 3))
VENT = poly_((.868, .752), (1.140, .728), (1.095, .713), (.895, .738)); FUEL = np.array(smooth_loop([(-1.232, .872), (-1.163, .915), (-1.090, .888), (-1.095, .838), (-1.165, .813), (-1.218, .828)], 5)); HANDLE = np.array(smooth_loop(sharp((-.502, .796)) + [(-.490, .813)] + sharp((-.232, .781)) + [(-.275, .764)], 2))
CREASE = [(-.445, .528), (-.224, .482), (.133, .434), (.564, .382)]
TAILP = np.array(mirror([(0, .913), (.17, .909), (.30, .901), (.432, .889), (.54, .877), (.639, .863), (.726, .850), (.806, .842), (.848, .812), (.822, .780), (.766, .757), (.683, .738), (.602, .727), (.514, .718), (.431, .716), (.371, .736), (.398, .776), (.440, .812), (.22, .834), (0, .845)]))
RED = np.array(mirror([(0, .880), (.17, .877), (.432, .857), (.639, .834), (.726, .824), (.800, .834), (.838, .809), (.818, .784), (.766, .764), (.683, .750), (.602, .739), (.514, .730), (.440, .729), (.450, .741), (.514, .744), (.602, .754), (.683, .768), (.730, .786), (.712, .802), (.62, .814), (.44, .836), (0, .860)]))
REVERSE = poly_((.462, .810), (.640, .796), (.668, .777), (.640, .764), (.440, .757))
MARKR = np.array(smooth_loop(sharp((-1.606, .776), (-1.428, .764), (-1.540, .720)), 2)); CUTL = [(-1.668, .838), (-1.640, .800), (-1.606, .776)]; CUTL2 = [(-1.540, .720), (-1.470, .690)]
OUTLET = np.array(smooth_loop(sharp((.616, .512)) + [(.653, .450), (.694, .392)] + sharp((.735, .327)) + [(.79, .325)] + sharp((.842, .330), (.852, .588)) + [(.820, .572), (.762, .552), (.706, .538)], 3)); REFL = poly_((.800, .60), (.90, .60), (.90, .30), (.793, .30))
UNDER = np.array(mirror([(0, .512), (.20, .508), (.36, .500), (.455, .488), (.517, .439), (.574, .378), (.632, .316), (.655, .250), (.655, .10), (0, .10)], 1))
def push(m, f, d, where):                                          # moves the surface by f(x, y) along d (an axis) and turns the normals with it
    x, y = m.P[:, 0].copy(), m.P[:, 1].copy(); e = .002; w = where(m.P); gx, gy = (f(x + e, y) - f(x - e, y)) / 2 / e, (f(x, y + e) - f(x, y - e)) / 2 / e; m.P[:, d] += f(x, y) * w; m.N = unit(m.N - np.c_[gx, gy, 0 * gx] * (np.maximum(m.N[:, 2], 0) * w)[:, None]); return m
def calm(m, near, rounds):                                         # evens out the shading where near is true
    E = m.edges(); E = E[near[E].any(1)]
    for _ in range(rounds):
        t = m.N * .5
        for a, c in ((0, 1), (1, 0)): np.add.at(t, E[:, a], m.N[E[:, c]])
        m.N[near] = unit(t[near])
    return m

flank = lambda P: P[:, 2] > .55; up_ = lambda P: P[:, 1] > .45; fore_ = lambda P: P[:, 0] > 1.70; aft = lambda P: P[:, 0] < -1.62; cab = lambda P: (P[:, 2] > .55) & (P[:, 1] > .74)
_whole = []
def one_piece():
    if _whole: return _whole[0]
    b = whole(); b.refine(lambda P: np.where(P[:, 2] > .6, np.minimum(abs(sdf(WELLF, P[:, 0], P[:, 1]) - .02), abs(sdf(WELLR, P[:, 0], P[:, 1]) - .02)) - .035, 9.), .016); clean = Mesh(b.P, b.N, b.T, b.S, b.U)
    b.refine(lambda P: np.where((P[:, 2] > .6) & (P[:, 1] > .45), np.minimum(abs(sdf(STEP, P[:, 0], P[:, 1])) - .025, np.where((P[:, 0] < .60) & (P[:, 0] > -.50), abs(polyline(P[:, [0, 1]], CREASE)) - .045, 9.)), 9.), .015)
    tp = lambda P: np.where(P[:, 1] > .72, sdf(TOP_, P[:, 2], P[:, 0]), 9.); b.cut(tp, "gloss", ["paint"], .016)
    b.cut(lambda P: np.maximum.reduce([tp(P) + .020, P[:, 0] - GFOOT(P[:, 2]), GTOP(P[:, 2]) + .012 - P[:, 0]]), "window", ["gloss"], .018)
    b.cut(lambda P: np.where(P[:, 0] < -.3, np.maximum.reduce([P[:, 0] - RTOP(P[:, 2]) + .035, P[:, 2] - RSIDE(P[:, 0]), RLOW(P[:, 2]) - P[:, 0]]), 9.), "rearglass", ["gloss"], .018)
    dw = lambda P: SB(P, DOORW, SIDEV, cab); b.cut(dw, "gloss", ["paint"], .014); b.cut(lambda P: np.maximum.reduce([dw(P) + .014, -SB(P, BAR, SIDEV, cab), -SB(P, QUART, SIDEV, cab), -SB(P, SAIL, SIDEV, cab)]), "window", ["gloss"], .014); b.S[b.S == "rearglass"] = "window"
    _whole.append((b, clean)); return _whole[0]

def bodywork():
    b, clean = one_piece(); b = b.take(np.isin(b.S, ["paint"])); flare(b); wells(b)
    push(b, lambda x, y: .010 * np.exp(-(np.clip(polyline(np.c_[x, y], CREASE), 0, 9) / .030) ** 2 - (np.clip(-polyline(np.c_[x, y], CREASE), 0, 9) / .055) ** 2) * step((x + .46) / .10) * step((.56 - x) / .45), 2, flank)
    # the front of the rear wing stands proud of the door: the air goes in behind the door
    h = b.cut(lambda P: SB(P, STEP, SIDEV, lambda P: (P[:, 2] > .60) & (P[:, 1] > .50)), "x", ["paint"], .014)
    def inn(P, N): x, y = P[:, 0], P[:, 1]; return np.c_[0 * x, 0 * x, -.064 * step((y - .518) / .16) * step((.905 - y) / .060) * step((P[:, 2] - .70) / .03) * np.clip(1 - (x - XC(y)) / .46, 0, 1) ** 1.7]
    dent(b, b.S == "x", inn, "mesh", "paint"); calm(b, (b.P[:, 0] > -.86) & (b.P[:, 0] < .60) & (b.P[:, 2] > .70) & (b.P[:, 1] > .30) & (b.P[:, 1] < .83), 14)
    # black below the lamps and round the grille; silver band under the bonnet
    y_, z_ = (lambda P: P[:, 1]), (lambda P: P[:, 2]); fa = lambda P: P[:, 0] > 1.60
    b.cut(lambda P: np.where((P[:, 0] > 1.98) & (z_(P) < .50), np.maximum(y_(P) - HE(z_(P)) + .006, BT(z_(P)) - y_(P)), 9.), "band", ["paint"], .012); b.cut(lambda P: np.where((P[:, 0] > 1.98) & (z_(P) < .50), abs(y_(P) - HE(z_(P))) - .006, 9.), "black", ["paint", "band"], .010)
    b.cut(lambda P: np.where(fa(P) & (P[:, 1] > .1) & (P[:, 2] < .93), np.maximum(y_(P) - BT(z_(P)), BL(z_(P)) - y_(P)), 9.), "gloss", ["paint"], .012)
    b.cut(lambda P: SB(P, MESH, (2, 1), fore_), "x", ["gloss"], .012); edge(b, MESH, (2, 1), .004, "trim2", lambda P: fore_(P) & (P[:, 1] < .455), .010, ["gloss", "x"]); b.pocket(b.S == "x", move(-.030, 0, 0), "black", "mesh"); b.cut(lambda P: SB(P, LOWER, (2, 1), fore_), "x", ["gloss"], .012); b.pocket(b.S == "x", move(-.05, 0, 0), "black", "mesh")
    b.cut(lambda P: SU(P, CORNER, fa), "x", ["paint", "gloss"], .010); b.pocket(b.S == "x", move(-.075, 0, -.040), "black", "mesh")
    b.cut(lambda P: np.where((P[:, 0] > 1.72) & (P[:, 1] < .3), y_(P) - LIPT(z_(P)), 9.), "black", ["paint", "gloss"], .012)
    # headlamps
    b.cut(lambda P: SU(P, LAMP, lambda P: fa(P) & (P[:, 1] > .48)), "x", ["paint", "gloss"], .010); h = b.S == "x"; cover = b.take(h); cover.S[:] = "cover"; b.pocket(h, move(-.026, -.016, -.022), "black", "black"); cover.cut(lambda P: SU(P, AMB, fa), "amber", ["cover"], .012); am = cover.take(cover.S == "amber"); cover = cover.take(cover.S == "cover"); b.add(am)
    seam(b, HOODL, TOPZ, .0020, "seam", up_, .014, ["paint"])
    # bonnet: the ramp comes up out of the bonnet and the hot air leaves along its outer edge
    b.cut(lambda P: SB(P, SLOT, (2, 0), lambda P: P[:, 1] > .6), "x", ["paint"], .010); b.cut(lambda P: dist(SLOTO, P, TOPZ) - .042, "x2", ["x"], .008); dent(b, np.isin(b.S, ["x", "x2"]), lambda P, N: np.c_[0 * P[:, 0], -.007 * step(1.25 - dist(SLOTO, P, TOPZ) / .060), 0 * P[:, 0]], "black", None); b.S[b.S == "x"] = "paint"; b.S[b.S == "x2"] = "mesh"
    # side: shut lines, handle, fuel flap, little vent in the front wing
    for p in (DOORF, DOORR, SILL): seam(b, p, SIDEV, .0020, "seam", flank, .014, ["paint"])
    edge(b, FUEL, (0, 1), .0016, "seam", lambda P: flank(P) & (P[:, 2] > .7), .012, ["paint"]); b.cut(lambda P: SB(P, HANDLE, SIDEV, lambda P: P[:, 2] > .70), "band", ["paint"], .010); b.cut(lambda P: SB(P, VENT, SIDEV, lambda P: P[:, 2] > .8), "x", ["paint"], .010); dent(b, b.S == "x", lambda P, N: np.c_[0 * P[:, 0], 0 * P[:, 0], -.014 * step((1.15 - P[:, 0]) / .2)], "black", "black")
    # tail: one strip from side to side with the lamps at its ends, outlets in the corners, dark in the middle below
    ta = lambda P: aft(P) & (P[:, 1] > .60) & (P[:, 0] < np.interp(P[:, 2], [0, .10, .20, .30, .41, .515, .64, .725, .790, .86], [-2.034, -2.030, -2.012, -1.976, -1.928, -1.874, -1.806, -1.745, -1.690, -1.62]) + .050); b.cut(lambda P: SB(P, TAILP, (2, 1), ta), "gloss", ["paint"], .010); b.cut(lambda P: SB(P, RED, (2, 1), ta), "tail", ["gloss"], .008); b.cut(lambda P: SB(P, REVERSE, (2, 1), ta), "clear2", ["gloss"], .010)
    b.cut(lambda P: SB(P, MARKR, SIDEV, flank), "tail3", ["paint"], .010)
    for p in (CUTL, CUTL2): seam(b, p, SIDEV, .0018, "seam", flank, .014, ["paint"])
    ou = lambda P: SB(P, OUTLET, (2, 1), lambda P: P[:, 0] < -1.66); b.cut(ou, "x", ["paint"], .010); b.cut(lambda P: np.maximum(ou(P), SB(P, REFL, (2, 1), aft)), "x2", ["x"], .010); b.pocket(np.isin(b.S, ["x", "x2"]), move(.040, 0, -.030), "black", None); b.S[b.S == "x"] = "mesh"; b.S[b.S == "x2"] = "tail3"
    b.cut(lambda P: SB(P, UNDER, (2, 1), aft), "x", ["paint"], .012); b.pocket(b.S == "x", move(.035, 0, 0), "black", "mesh")
    return b.clean(), cover, clean

def flare(m):                                                      # the rolled lip round the wheel openings
    for poly in (WELLF, WELLR): push(m, lambda x, y: .005 * np.exp(-(np.clip(sdf(poly, x, y), -.01, 9) / .018) ** 2) * step((y - .15) / .2), 2, lambda P: step((P[:, 2] - .60) / .08))
    return m
FAR = LONE = None; LINING = []; DX, DY, SEAT = -.10, .005, .355
def canopy():
    b, clean = one_piece(); c = b.take(np.isin(b.S, ["gloss", "window"])); LINING[:] = [lining(clean.take(clean.P[clean.T][:, :, 1].min(1) > .90), lambda p: (p[:, 1] > 1.04) & (p[:, 0] < .32) & (p[:, 0] > -.62) & (p[:, 2] < .60))]
    return c.clean(), clean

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

def spin(c, n, prof, slot, k=40):                                  # spin (radius, along n) round the axis n through c
    n = unit(np.array([n], float))[0]; u = unit(np.cross([[0, 1, 0]], n))[0] if abs(n[1]) < .9 else np.array([0, 0, 1.]); v = np.cross(n, u); return outward(grid([[np.array(c) + x * n + r_ * (np.cos(t) * u + np.sin(t) * v) for r_, x in prof] for t in np.linspace(0, 2 * np.pi, k + 1)], slot, closed=True))

def badge(hit, at, right, up, way, s):                             # an upright pair of callipers in an oval ring
    t = np.linspace(0, 2 * np.pi, 33); ring = grid([[(s * k * .5 * 1.12 * np.cos(a), s * k * .5 * np.sin(a)) + (0,) for k in (1, .87)] for a in t], "band"); P, T = [p[:2] for p in ring.P], [list(q) for q in ring.T]
    for q in (((-.30, -.36), (-.17, -.36), (.03, .43), (-.07, .43)), ((.30, -.36), (.17, -.36), (-.03, .43), (.07, .43)), ((-.13, -.08), (.13, -.08), (.10, .02), (-.10, .02))): k = len(P); P += [np.array(p) * s for p in q]; T += [[k, k + 1, k + 2], [k, k + 2, k + 3]]
    m = Mesh(); words(m, hit, (np.array(P), np.array(T)), "band", at, right, up, 1., way=way, lift=.0045, size=.02); return m

def extras(clean, roof):
    ray = finder(clean, flipz(clean)); body = finder(clean); m, fine, one = Mesh(), Mesh(), Mesh(); deck = lambda x, z: ray((x, 3, max(abs(z), .002)), (0, -1, 0)); top = lambda x, z: deck(x, z)[1]
    near = lambda o, d, e: next((q for a in (0, .0004, -.0004, .0011, -.0011, .003) for q in [body(tuple(np.array(o) + a * np.array(e)), d)] if q is not None), None)
    out = lambda x, y: near((x, y, 3), (0, 0, -1), (1, 1, 0)); fore = lambda y, z: near((4, y, max(z, .002)), (-1, 0, 0), (0, 1, -1))[0]; back = lambda y, z: near((-4, y, max(z, .002)), (1, 0, 0), (0, 1, -1))[0]
    # floor and wheel openings
    m.add(facing(grid([[(x, y, w * z) for w in (0, .5, 1)] for x, y, z in ((2.18, .150, .30), (2.05, .125, .56), (1.90, .125, .70), (1.68, .125, .80), (1.675, .125, .50), (.93, .125, .50), (.925, .125, .86), (0, .125, .86), (-.925, .135, .88), (-.93, .135, .47), (-1.70, .20, .47), (-1.705, .212, .74), (-1.90, .222, .60), (-1.98, .225, .50))], "dark"), (0, -9, 0)))
    for poly, zi in ((WELLF, .62), (WELLR, .58)):
        cx = FX if poly is WELLF else RX; arc = [(x + .006 * np.sign(x - cx), max(y, .205 if x < RX else .145) + (.006 if y > .3 else 0)) for x, y in poly if y > .02]; arc.sort(key=lambda p: np.arctan2(p[1] - .1, p[0] - cx)); rows = []
        for x, y in arc: q = out(x, y); z1 = (.88 if q is None else float(q[2])) - .012; rows.append([(x, min(y, top(x, z) - .035) if y > .3 else y, z) for z in (z1, (z1 + .72) / 2, .74, .70, zi)])
        m.add(facing(grid(rows, "dark"), (cx, .25, .7))); m.add(facing(grid([[(p[-1][0], .205 if p[-1][0] < RX else .145, zi), p[-1]] for p in rows], "dark"), (cx, .3, 3)))
    # front lip: black in the middle, body colour at the corners
    Q = [(0, 2.292, .170), (.15, 2.290, .170), (.28, 2.268, .170), (.39, 2.236, .168), (.53, 2.168, .163), (.62, 2.104, .156), (.71, 2.030, .148), (.80, 1.938, .141)]
    m.add(flat(outward(grid([[(x1 - .16, y + .012, z * .95), (x1 - .010, y + .010, z), (x1, y + .003, z), (x1 - .004, y - .008, z), (x1 - .16, y - .010, z * .95)] for z, x1, y in Q], "black", closed=True, caps=True)), 40))
    Q = [(.470, 2.200, .1815, .1795), (.531, 2.180, .180, .160), (.622, 2.112, .172, .146), (.711, 2.040, .163, .138), (.805, 1.955, .160, .134), (.872, 1.838, .147, .127), (.918, 1.745, .142, .124), (.930, 1.668, .140, .124)]
    m.add(flat(outward(grid([[(x1 - e, a, z - e * .9), (x1 - .004, a - .001, z - .002), (x1 + .001, (a * 2 + b_) / 3, z + .001), (x1 - .003, b_, z - .003), (x1 - e, b_, z - e * .9)] for z, x1, a, b_ in Q for e in [.006 + .044 * min(1, (z - .47) / .12)]], "paint", closed=True, caps=True)), 40))
    # headlamps: a row of six lights over a white line
    global FAR; FAR = Mesh(); LX = lin((.50, 2.082), (.514, 2.069), (.590, 2.046), (.665, 1.977), (.732, 1.892), (.796, 1.796), (.854, 1.690), (.93, 1.60))
    for k, z in enumerate((.590, .632, .674, .716, .758, .798)): y = .572 + .10 * (z - .59); f = near((3.2, y + .0, z), (-1, 0, 0), (0, 1, -1)); c = np.array([f[0] - .024, y, z - .006]); fine.add(beam(c, (.86, -.02, .42), .0135)); fine.add(collar(c, (.86, -.02, .42), .0150)); FAR.add(ball(c, (.012, .012, .012), "lamp", n=6))
    DR = [(z, y) for z, y in ((.530, .528), (.60, .541), (.68, .555), (.76, .569), (.83, .582), (.868, .594), (.888, .620), (.900, .648))]; pts = []
    for z, y in DR: f = near((3.2, y, z), (-1, 0, 0), (0, 1, -1)); pts.append((f[0] - .013, y, z - .006))
    m.add(tube(path(*pts, n=2), .0046, "lamp", 6))
    # sills: black edge below
    E_ = [(.925, .893), (.75, .885), (.40, .872), (.05, .892), (-.27, .915), (-.60, .925), (-.925, .915)]; m.add(flat(outward(grid([[(x, y, z) for y, z in ((.140, .70), (.140, z1 - .004), (.122, z1 + .006), (.108, z1 + .004), (.104, z1 - .02), (.104, .70))] for x, z1 in E_], "black", closed=True, caps=True)), 40))
    # tail: lip with its slot, fins, plate and exhaust
    U_ = lambda z: .262 + .115 * (z / .66) ** 2.4 if z > .28 else .262 + .005 * z; X_ = lambda z: -2.078 + .115 * (z / .66) ** 2.2; Z = np.linspace(0, .640, 9)
    m.add(flat(outward(grid([[(X_(z) + .060, U_(z) + .002, z), (X_(z) + .02, U_(z) + .004, z), (X_(z), U_(z), z), (X_(z) + .004, U_(z) - .016, z), (X_(z) + .30, U_(z) - .060, z)] for z in Z], "gloss", closed=True, caps=True)), 40))
    for z in (.34, .415, .49, .565): m.add(prism([(-1.78, .235), (X_(z) + .02, U_(z) - .010), (X_(z) + .045, U_(z) - .075), (-1.82, .165)], lambda u, v, w: (u, v, z + w), "black", .007))
    ex = lambda k, d: [(-2.074 + d, .222 + k * .021 * np.sign(np.sin(t)) * abs(np.sin(t)) ** .7, (.150 * k if k == 1 else .143 * k) * np.sign(np.cos(t)) * abs(np.cos(t)) ** .45) for t in np.linspace(0, 2 * np.pi, 41)[:-1]]
    one.add(flat(outward(grid([ex(1, .10), ex(1, .002), ex(.97, 0), ex(.84, .002), ex(.80, .05)], "exh", closed=True)), 50)); one.add(facing(grid([ex(.81, .04), ex(.01, .04)], "dark", closed=True), (-9, .22, 0)))
    m.add(flat(outward(grid([[(-2.095 + .012 * (y - .30) / .16, y, z) for y, z in ((.300, 0), (.300, .160), (.310, .166), (.462, .166), (.470, .160), (.470, 0))], [(-2.060, y, z) for y, z in ((.300, 0), (.300, .160), (.310, .166), (.462, .166), (.470, .160), (.470, 0))]], "plate", closed=True, caps=True)), 40)); words(one, None, "NSX", "white", (-2.0945, .385, 0), (0, 0, 1), (0, 1, 0), .062, wide=1.35, shear=.18, bold=.03)
    # dark lip spoiler along the edge of the deck
    T_ = [(0, -2.034, .921), (.10, -2.030, .920), (.20, -2.012, .917), (.30, -1.976, .908), (.41, -1.928, .894), (.515, -1.874, .880), (.64, -1.806, .866), (.725, -1.745, .855), (.790, -1.690, .846)]; rows = []
    for z, x, y in T_: k = min(1, (.80 - z) / .16); x0 = x + .115 * (.35 + .65 * k); f = lambda x_: top(x_, z); rows.append([(x0 + .008, f(x0 + .008) - .004, z)] + [(x0 + (x - x0) * t, (f(x0 + (x - x0) * t) if t < .7 else f(x0 + (x - x0) * .6) * (1 - (t - .6) / .4) + y * (t - .6) / .4) + .004 + .014 * k * t ** 1.5, z) for t in (0, .25, .5, .75, .93)] + [ (x - .006, y + .026 * k, z), (x - .018 * k, y + .030 * k + .002, z), (x - .020 * k, y + .022 * k, z), (x + .004, y - .004, z)])
    m.add(flat(outward(grid(rows, "carbon", closed=True, caps=True)), 45))
    # mirrors on flat arms
    m.add(tube(path((.905, .848, .755), (.860, .866, .800), (.800, .876, .850), (.735, .880, .905), n=3), list(np.linspace(.020, .014, 10)), "paint", 8, squash=.45))
    C_ = np.array([.660, .898, .955]); r_ = [(-np.pi * 2 * k / 16) for k in range(16)]
    lay = lambda k, d, e=0, w=1.: [tuple(C_ + (d - .035 * np.cos(t) * k, e + .048 * k * (np.sin(t) if np.sin(t) > 0 else .88 * np.sin(t)), .100 * w * k * (np.cos(t) if np.cos(t) < 0 else 1.08 * np.cos(t)))) for t in r_]
    h = flat(outward(grid([lay(.90, -.074), lay(1, -.066), lay(1.03, -.030), lay(.97, .020), lay(.80, .062, .002), lay(.50, .092, .002), lay(.04, .104, 0)], "paint", closed=True)), 60); h.S[h.mid()[:, 1] < C_[1] - .012] = "black"; m.add(h); m.add(facing(grid([lay(.90, -.0725), lay(.01, -.0725)], "mirror"), (-9, .9, 1)))
    # badges, wipers, grain of the intake
    one.add(badge(ray, (2.120, 1.0, 0), (0, 0, 1), (-1, .2, 0), (-.35, -1, 0), .082)); one.add(badge(ray, (-2.4, .690, 0), (0, 0, 1), (0, 1, 0), (1, 0, 0), .080))
    on = lambda pts, h: [np.array([x, top(x, abs(z)) + h, z]) for x, z in pts]; one.add(tube(on(path((1.236, .56), (1.225, .30), (1.195, .02), n=4), .012), .0075, "ink", 6)); one.add(tube(on(path((1.236, -.10), (1.205, -.40), (1.110, -.62), n=4), .012), .0075, "ink", 6))
    i, d = cabin(top); m.add(i); one.add(d); m.P[:, 2] = np.maximum(m.P[:, 2], 0); return m, fine, one

def cabin(top):
    m = Mesh()
    for q in LINING: m.add(q)
    base = lin((-.62, .850), (-.45, .838), (-.2, .820), (0, .806), (.23, .792), (.44, .780), (.65, .778), (.85, .772), (1.24, .755))
    rim = path((1.215, 0), (1.210, .30), (1.185, .50), (1.110, .625), (.95, .690), (.75, .735), (.50, .742), (.20, .738), (-.10, .730), (-.35, .705), (-.50, .670), (-.560, .55), (-.565, 0), n=3)
    m.add(tub(rim, base, .135)); m.add(facing(grid([[(x, .135, z) for x in (1.2, .3, -.58)] for z in (0, .3, .74)], "dark"), (0, 2, 0)))
    m.add(facing(grid([[(x, min(y, top(x, z) - .035), z) for x, y in ((-.42, .135), (-.47, .60), (-.520, .90), (-.545, 1.12))] for z in (0, .25, .45, .60)], "trim"), (2, .6, .2)))
    m.add(dash(lin((0, 1.21), (.30, 1.20), (.50, 1.165), (.62, 1.08), (.70, .97)), (0, .15, .30, .45, .58, .68), .62, .785)); m.add(box((-.40, .135, 0), (.62, .40, .085), "trim")); m.add(flat(outward(grid([[(.64, .73, z), (.38, .47, z), (.38, .39, z), (.66, .39, z)] for z in (0, .085)], "dash", closed=True, caps=True)), 30))
    # engine under the rear window
    m.add(facing(grid([[(x, y, z) for x, y in ((-.545, 1.02), (-.60, .86), (-.90, .835), (-1.45, .800))] for z in (0, .25, .44)], "dark"), (-1, 9, 0))); m.add(flat(outward(grid([[(x, y, z) for y, z in ((.80, .17), (.875, .165), (.890, .150), (.892, 0))] for x in (-.68, -1.18)], "ink", closed=False, caps=True)), 40)); m.add(facing(grid([[(x, .8935, z) for z in (0, .03)] for x in (-.72, -1.14)], "red2"), (-1, 9, 0)))
    for x in (-.76, -.86, -.96, -1.06): m.add(tube([(x, .875, .15), (x - .01, .872, .20), (x - .02, .840, .25)], .016, "steel", 8))
    m.add(seat(DX, DY, SEAT, None)); d = driver(DX, DY, -SEAT, "blue")
    return m, d

def wheel(R, w, hi):                                               # about the hub, outer face towards +z: five pairs of slim, bent spokes
    rear = w > .27; n, lip, z = 72 if hi else 28, .2675 if rear else .2550, w / 2; zr = z - .010; hub = zr - (.052 if rear else .030); m = Mesh()
    m.add(lathe([(lip - .004, zr - .010), (lip + .005, zr + .004), (lip + .013, z), (R - .022, z + .001), (R - .010, z - .008), (R - .003, z - .024), (R, z - .045), (R, -z + .04), (R - .01, -z + .012), (lip, -z)] if hi else [(lip, zr), (R - .02, z), (R, z - .03), (R, -z + .02), (lip, -z)], "tyre", n))
    m.add(lathe([(lip + .003, zr - .004), (lip, zr + .002), (lip - .006, zr + .002), (lip - .010, zr - .004), (lip - .013, zr - .030)] if hi else [(lip + .002, zr), (lip - .012, zr), (lip - .016, zr - .05), (lip - .030, -z + .06)], "rim", n)); m.add(lathe([(lip - .03, -z + .05), (.02, -z + .05)], "dark", n // 2))
    if hi: m.add(lathe([(lip - .013, zr - .030), (lip - .022, zr - .085), (lip - .032, zr - .11), (lip - .036, -z + .05)], "housing", n))
    r1 = lip - .008; prof = ((-1, -1, 0), (-1, -.12, 0), (-.78, 0, 0), (.78, 0, 0), (1, -.12, 0), (1, -1, 0)) if hi else ((-1.1, -1, 0), (-.9, 0, 0), (.9, 0, 0), (1.1, -1, 0))
    def spoke(a, r0, sweep, half, face0):
        rr = np.linspace(r0, r1, 9 if hi else 4); t_ = (rr - r0) / (r1 - r0); hf = np.interp(t_, *half); c_ = a + sweep(t_); fz = face0 + (zr - .004 - face0) * t_ ** 1.5; dp = np.interp(t_, [0, .7, 1], [.034, .026, .014]); rows = []
        for r, h_, b_, f, dd in zip(rr, hf, c_, fz, dp): c, s = np.cos(b_), np.sin(b_); rows.append([(c * r - s * u * h_, s * r + c * u * h_, f + v * dd + g) for u, v, g in prof])
        m.add(flat(facing(grid(rows, "rim"), (0, 0, 9)), 40))
    for k in range(5):
        a = k * 2 * np.pi / 5 + .3; spoke(a, .036, lambda t: -.10 * t + .13 * np.clip(t - .72, 0, 1) / .28, ([0, .3, .72, 1], [.0195, .0150, .0155, .0290]), hub); spoke(a + .20, .062, lambda t: .40 * t ** .8 + .12 * np.clip(t - .75, 0, 1) / .25, ([0, .3, .75, 1], [.0075, .0115, .0135, .0250]), hub - .004)
    m.add(lathe([(.052, hub - .034), (.050, hub - .003), (.045, hub + .002), (.035, hub + .003)] if hi else [(.050, hub - .02), (.044, hub + .003), (.030, hub + .003)], "rim", 40 if hi else 12)); m.add(lathe([(.0345, hub + .001), (.0335, hub + .005), (.028, hub + .006), (.0005, hub + .007)] if hi else [(.034, hub), (.0005, hub + .006)], "ink", 30 if hi else 12))
    if hi:
        m.add(lathe([(.0300, hub + .0055), (.0290, hub + .0072), (.0265, hub + .0068)], "steel", 30)); zb = hub - .030; m.add(brake(zb + .060, R=.190, r=.115, grooves=0)); t0 = np.pi * (not rear)
        for t in np.arange(5) * 2 * np.pi / 5 + .3 + .63: m.add(lathe([(.007, 0), (.006, .006), (.0005, .006)], "ink", 8).move(move_(np.cos(t) * .040, np.sin(t) * .040, hub - .012)) if 0 else ball((np.cos(t) * .0415, np.sin(t) * .0415, hub - .004), (.0055, .0055, .004), "ink", n=5))
        m.add(flat(outward(grid([[(q * np.cos(t0 + t), q * np.sin(t0 + t), zb - d) for q, d in ((.104 + g, .100), (.104 + g, .030 + g), (.134, .020 + g), (.182, .020 + g), (.206 - g, .030 + g), (.206 - g, .100))] for t, g in zip((-.50, -.48, -.43, -.22, 0, .22, .43, .48, .50), (.012, .004, 0, 0, 0, 0, 0, .004, .012))], "caliper", closed=True, caps=True))))
    return m

MATS = {**PC_MATS, "paint": dict(c="#74787e", r=.24, m=.45, paint=1), "gloss": dict(c="#08090b", r=.12, m=.0), "carbon": dict(c="#1b1c1f", r=.30, m=.05), "disc": dict(c="#54575c", r=.4, m=.4), "black": dict(c="#0e0f11", r=.4, m=.05), "seam": dict(c="#000000", r=.95, m=0), "ink": dict(c="#0c0d0f", r=.4, m=0), "rim": dict(c="#6d6f73", r=.26, m=.65), "exh": dict(c="#a9a9a8", r=.22, m=.8), "band": dict(c="#c3c6ca", r=.16, m=.75), "trim2": dict(c="#6e7175", r=.25, m=.7), "caliper": dict(c="#a8321c", r=.35, m=.05), "mirror": dict(c="#aab2ba", r=.05, m=.9), "plate": dict(c="#15161a", r=.45, m=0), "white": dict(c="#e6e7e8", r=.5, m=0), "clear2": dict(c="#8d9196", r=.12, m=.5), "red2": dict(c="#a8201e", r=.4, m=0), "blue": dict(c="#1c4fb4", r=.35, m=0), "tail3": dict(c="#7a0a10", r=.22, m=0), "amber": dict(c="#e07a14", r=.25, m=0)}

if __name__ == "__main__":
    build("pc/nsx", "Acura NSX, for a detailed view", dict(L=L, W=W, foot=.70, wsX=1.24 + MOVE, glow=[], mats=MATS), bodywork, canopy, extras, wheel,
        front=FRONT, rear=REAR, hi=(20000, 3000), lo=(5400, 700, 2600), crease=1.7, move=MOVE, clear=True, far=lambda: FAR)
