"""Ford Shelby GT500, for a detailed view: written to js/models/pc/gt500.js.

Twelve photos of the road car were lined up with each other (wheels, lamps, stripes, shut lines, the snake in the grille), which gives the position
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

L, W, MOVE = 4.80, 1.945, .075                                     # MOVE puts the middle of the car at x = 0
FX, RX, FR, RR = 1.360, -1.360, .345, .348                         # axles and tyre radii
FRONT, REAR = (FX, FR, .795, .305), (RX, RR, .788, .325)          # hub x, y, z and tyre width
def line(pts): P = np.array(sorted(pts), float); return lambda q: np.interp(q, P[:, 0], P[:, 1])

# ── lower body: a long bonnet with a raised middle, an upright nose with one big mouth, wide wings, a short high tail ──
XS = [2.15, 2.10, 2.03, 1.95, 1.86, 1.74, 1.62, 1.48, 1.32, 1.12, .90, .68, .40, .10, -.20, -.45, -.66, -.84, -1.02, -1.20, -1.38, -1.56, -1.74, -1.90, -2.04, -2.15, -2.262]
A = [0, .115, .225, .335, .445, .565, .70, .83, .93, 1]
NOSE = curve([(0, 0), (.115, 0), (.225, .002), (.335, .007), (.445, .018), (.565, .035), (.70, .088), (.83, .195), (.93, .315), (1, .410)])
NW = [1, .985, .90, .76, .58, .36, .16, .04, 0]
TAIL = curve([(0, 0), (.115, .002), (.225, .010), (.335, .021), (.445, .036), (.565, .057), (.70, .084), (.83, .117), (.93, .172), (1, .222)]); TW = {26: 1, 25: .86, 24: .62, 23: .34, 22: .12}
HALF = curve([(2.2, .862), (1.9, .862), (1.80, .856), (1.74, .852), (1.68, .868), (1.6, .892), (1.5, .912), (1.36, .925), (1.2, .922), (1.0, .908), (.7, .890), (.3, .878), (0, .874), (-.4, .872), (-.7, .878), (-1.0, .902), (-1.2, .920), (-1.4, .922), (-1.56, .902), (-1.72, .868), (-1.88, .832), (-2.0, .800), (-2.1, .772), (-2.3, .75)])
LOWZ = curve([(2.2, .90), (1.9, .90), (1.80, .915), (1.74, .926), (1.68, .935), (1.6, .946), (1.5, .953), (1.36, .956), (1.2, .952), (1.0, .932), (.8, .908), (.6, .894), (.2, .888), (-.3, .888), (-.6, .900), (-.8, .920), (-1.05, .945), (-1.36, .958), (-1.6, .944), (-1.8, .895), (-1.95, .852), (-2.08, .812), (-2.3, .79)])
LINES = [curve(p) for p in (
    [(2.15, .752), (2.10, .788), (2.04, .825), (1.98, .851), (1.9, .874), (1.75, .895), (1.6, .912), (1.13, .960), (.95, .975), (.785, .983), (.6, .968), (.3, .95), (-1.5, 1.05), (-1.80, 1.020), (-1.888, .998), (-1.986, .970), (-2.1, .956), (-2.262, .948)],
    [(2.15, .751), (2.10, .787), (2.04, .824), (1.98, .850), (1.9, .873), (1.75, .894), (1.6, .911), (1.13, .959), (.95, .974), (.785, .982), (.6, .967), (.3, .95), (-1.5, 1.05), (-1.80, 1.020), (-1.888, .998), (-1.986, .970), (-2.1, .956), (-2.262, .948)],
    [(2.148, .748), (2.10, .782), (2.04, .819), (1.98, .846), (1.9, .868), (1.75, .890), (1.6, .908), (1.13, .956), (.95, .971), (.785, .979), (.6, .965), (.3, .95), (-1.5, 1.05), (-1.80, 1.018), (-1.888, .996), (-1.986, .969), (-2.1, .956), (-2.254, .948)],
    [(2.143, .741), (2.10, .768), (2.04, .803), (1.98, .830), (1.9, .853), (1.75, .878), (1.6, .897), (1.13, .945), (.95, .958), (.785, .966), (.6, .955), (.3, .945), (-1.5, 1.045), (-1.80, 1.012), (-1.888, .990), (-1.986, .967), (-2.1, .955), (-2.241, .948)],
    [(2.132, .720), (2.08, .750), (2.0, .787), (1.9, .822), (1.75, .853), (1.6, .875), (1.3, .903), (1.13, .915), (.95, .926), (.785, .935), (.6, .935), (.3, .94), (-1.5, 1.035), (-1.80, 1.002), (-1.888, .982), (-1.986, .964), (-2.1, .954), (-2.226, .947)],
    [(2.115, .695), (2.05, .730), (1.98, .762), (1.9, .790), (1.75, .826), (1.6, .852), (1.3, .885), (1.0, .905), (.785, .918), (.6, .925), (.3, .94), (-1.4, 1.03), (-1.6, 1.01), (-1.80, .980), (-1.95, .962), (-2.1, .950), (-2.205, .946)],
    [(2.062, .690), (2.0, .716), (1.92, .750), (1.8, .795), (1.6, .845), (1.3, .885), (1.0, .905), (.785, .917), (.6, .925), (.3, .94), (-1.3, 1.02), (-1.6, .985), (-1.80, .962), (-1.95, .954), (-2.1, .947), (-2.178, .945)],
    [(1.955, .700), (1.90, .724), (1.8, .770), (1.7, .809), (1.6, .838), (1.37, .878), (1.15, .895), (.82, .907), (.6, .925), (.3, .945), (-.4, .955), (-1.0, .985), (-1.3, .975), (-1.53, .952), (-1.8, .938), (-2.0, .942), (-2.145, .942)],
    [(1.835, .712), (1.80, .738), (1.74, .772), (1.6, .826), (1.37, .870), (1.15, .887), (.85, .900), (.6, .915), (.45, .928), (0, .935), (-.4, .942), (-.8, .952), (-1.1, .958), (-1.3, .954), (-1.53, .930), (-1.8, .912), (-1.95, .912), (-2.09, .925)],
    [(1.74, .722), (1.66, .744), (1.55, .768), (1.4, .790), (1.25, .800), (1.0, .794), (.6, .784), (.26, .780), (-.15, .780), (-.6, .782), (-1.05, .797), (-1.25, .825), (-1.45, .848), (-1.7, .845), (-1.88, .848), (-2.04, .860)])]
DOWN = [0, .08, .22, .42, .66, .88, 1]; KK = len(DOWN)
LOW = curve([(2.3, .190), (1.7, .180), (1.0, .190), (.8, .195), (.4, .195), (-.9, .195), (-1.62, .200), (-1.80, .212), (-1.95, .222), (-2.3, .215)])
def face(x, y, z): return np.stack([np.array(q, float) for q in (x, y, z)], 2)      # the front and the back, by hand: rows = columns of the cage, columns = steps down
TIP = face([(2.150, 2.238, 2.228, 2.214, 2.205, 2.210, 2.216), (2.150, 2.237, 2.227, 2.213, 2.204, 2.209, 2.215), (2.148, 2.233, 2.222, 2.209, 2.200, 2.205, 2.211), (2.143, 2.222, 2.214, 2.203, 2.195, 2.200, 2.206), (2.132, 2.202, 2.203, 2.195, 2.188, 2.193, 2.200), (2.115, 2.160, 2.176, 2.172, 2.166, 2.174, 2.182), (2.062, 2.078, 2.060, 2.052, 2.052, 2.070, 2.080), (1.955, 1.962, 1.945, 1.938, 1.942, 1.955, 1.965), (1.835, 1.842, 1.833, 1.828, 1.833, 1.850, 1.868), (1.740, 1.748, 1.756, 1.766, 1.776, 1.786, 1.795)],
           [(.752, .676, .580, .480, .370, .265, .190), (.751, .676, .580, .480, .370, .265, .190), (.748, .674, .580, .480, .370, .265, .190), (.741, .670, .580, .480, .370, .265, .190), (.720, .662, .580, .480, .370, .265, .190), (.695, .655, .580, .480, .370, .265, .190), (.690, .650, .580, .480, .370, .265, .190), (.700, .655, .582, .480, .370, .265, .188), (.712, .662, .584, .480, .370, .265, .185), (.722, .670, .586, .480, .370, .265, .182)],
           [(0, 0, 0, 0, 0, 0, 0), (.099, .100, .100, .100, .100, .100, .098), (.194, .197, .200, .200, .198, .196, .194), (.289, .293, .297, .297, .294, .290, .288), (.384, .390, .396, .396, .392, .386, .382), (.487, .505, .516, .512, .502, .496, .492), (.603, .615, .632, .638, .638, .640, .636), (.715, .730, .746, .754, .755, .755, .750), (.796, .814, .830, .838, .840, .838, .830), (.856, .876, .898, .916, .924, .925, .920)])
END = face([(-2.262, -2.278, -2.325, -2.380, -2.415, -2.415, -2.330), (-2.260, -2.276, -2.322, -2.377, -2.412, -2.412, -2.325), (-2.252, -2.268, -2.312, -2.366, -2.402, -2.402, -2.315), (-2.241, -2.255, -2.298, -2.350, -2.388, -2.388, -2.300), (-2.226, -2.236, -2.278, -2.330, -2.370, -2.370, -2.285), (-2.205, -2.212, -2.252, -2.302, -2.345, -2.345, -2.262), (-2.178, -2.180, -2.218, -2.265, -2.310, -2.312, -2.232), (-2.145, -2.148, -2.178, -2.222, -2.262, -2.268, -2.198), (-2.090, -2.105, -2.135, -2.170, -2.212, -2.222, -2.155), (-2.040, -2.060, -2.085, -2.100, -2.120, -2.120, -2.080)],
           [(.948, .885, .800, .705, .600, .470, .215)] * 5 + [(.946, .885, .800, .705, .600, .470, .215), (.945, .884, .800, .705, .600, .470, .215), (.942, .882, .800, .705, .600, .470, .215), (.925, .875, .795, .705, .600, .465, .215), (.860, .835, .780, .700, .600, .460, .215)],
           [(0, 0, 0, 0, 0, 0, 0), (.089, .089, .089, .090, .092, .092, .090), (.174, .174, .175, .177, .180, .180, .176), (.259, .259, .261, .264, .269, .269, .263), (.343, .344, .347, .352, .358, .358, .350), (.436, .438, .444, .450, .458, .458, .448), (.538, .543, .552, .560, .570, .570, .556), (.638, .644, .652, .660, .670, .670, .655), (.710, .715, .722, .730, .740, .740, .725), (.765, .775, .783, .790, .800, .800, .785)])
def btop(i, j):
    if i == 0: return tuple(map(float, TIP[j, 0]))
    if i == len(XS) - 1: return tuple(map(float, END[j, 0]))
    a = A[j]; x = XS[i] - (NOSE(a) * NW[i] if i < 9 else 0) + (TAIL(a) * TW[i] if i in TW else 0); return x, float(LINES[j](x)), a * HALF(x)
def bskirt(i, j, k):
    I = len(XS) - 1
    if i == 0: return tuple(map(float, TIP[j, k]))
    if i == I: return tuple(map(float, END[j, k]))
    x, y, z = btop(i, j); d = DOWN[k]; s = [0, .40, .78, 1, 1, .98, .95][k]; low = float(LOW(x))
    if i < 6: w = [1, .92, .74, .48, .22, .07][i]; x += float(TIP[j, k, 0] - TIP[j, 0, 0]) * w; dy = float(TIP[j, k, 1]) - (.722 + (.182 - .722) * d); y0 = y + (low - y) * d + dy * w; return x, y0, z + (float(LOWZ(x)) - z) * s - [0, 0, 0, 0, 0, .012, .060][k] * w ** .5
    if i > I - 4: w = {1: .82, 2: .52, 3: .22}[I - i]; x += float(END[j, k, 0] - END[j, 0, 0]) * w
    tuck = [0, -.011, -.019, -.024, -.004, .002, -.010][k] * float(np.clip((.93 - abs(x + .02)) / .28, 0, 1)) - ({1: .024, 2: .018, 3: .008}[I - i] * [0, 0, 0, 0, .1, .4, 1][k] if i > I - 4 else 0)
    return x, y + (low - y) * d, z + (float(LOWZ(x)) - z) * s + tuck

# ── canopy: the windscreen, a low roof that runs down as a long rear window, thick rear pillars ──
CA = [0, .3, .6, .83, 1]                                           # for each row: x in the middle, how far the row bends, half width, height, fall towards the edge and how late it comes
ROOF = [(.05, -.055, 2, .585, 1.280, .040, 3), (-.10, -.03, 2, .580, 1.312, .045, 3), (-.30, -.01, 2, .575, 1.334, .055, 4), (-.55, 0, 2, .570, 1.338, .060, 4), (-.85, 0, 2, .570, 1.313, .060, 4), (-1.10, .02, 3, .582, 1.267, .066, 4), (-1.35, .05, 3, .595, 1.202, .070, 3.5), (-1.60, .09, 3, .605, 1.112, .062, 3), (-1.890, .15, 3, .620, 1.000, .025, 2.5)]
CX = [r[0] for r in ROOF]
BASE = [curve([(0, .800), (.3, .798), (.6, .770), (.83, .715), (1, .640)]), curve([(0, .968), (.3, .955), (.6, .928), (.83, .926), (1, .935)]), curve([(0, 0), (.3, .24), (.6, .47), (.83, .64), (1, .765)])]
FOOT = [.64, .40, .02, -.35, -.75, -1.12, -1.40, -1.62, -1.90]
SIDEB = curve([(.64, .765), (.5, .790), (.3, .803), (-.08, .809), (-.4, .800), (-.72, .775), (-1.0, .748), (-1.18, .725), (-1.4, .705), (-1.62, .690), (-1.90, .665)])
SIDEY = curve([(.64, .935), (.5, .937), (-.08, .946), (-.4, .953), (-.72, .965), (-1.0, .985), (-1.18, .998), (-1.4, .985), (-1.62, .968), (-1.90, .952)])
def ctop(i, j): a = CA[j]; x, bend, p, h, y, fall, q = ROOF[i]; return x + bend * a ** p, y - fall * a ** q, a * h
def cskirt(i, j, k):
    x, y, z = ctop(i, j); t = [0, .1, .4, .7, 1][k]; a = CA[j]; I = len(CX) - 1
    if i == I: return x - .012 * t, y - .07 * t, z * (1 + .015 * t)
    if i == 0 and j < len(CA) - 1: bx, by, bz = (f(a) for f in BASE); b = .022
    else: bx = FOOT[i]; by, bz = SIDEY(bx), SIDEB(bx); b = curve([(.36, .014), (-.2, .014), (-.6, .012), (-.9, .006), (-1.33, 0)])(bx)
    s = np.sin(np.pi * t); n = np.array([(bx - x) * (i == 0), bz - z]); n = n / max(np.hypot(*n), 1e-6); return x + (bx - x) * t + n[0] * b * s * .5, y + (by - y) * t + b * s * .6, z + (bz - z) * t + n[1] * b * s

# ── outlines: side view (x, y), from above (x, z), from the front or back (z, y); a point given twice is a sharp corner ──
sharp = lambda *p: [q for q in p for _ in (0, 1)]
WELLF = smooth_loop([(.985, .0), (.985, .0), (.985, .20), (.990, .30), (1.005, .40), (1.045, .505), (1.110, .605), (1.205, .678), (1.310, .712), (1.42, .722), (1.54, .708), (1.640, .660), (1.720, .575), (1.765, .475), (1.785, .36), (1.790, .25), (1.788, .0), (1.788, .0)], 4)
WELLR = smooth_loop([(-1.815, .0), (-1.815, .0), (-1.822, .17), (-1.820, .30), (-1.795, .42), (-1.735, .545), (-1.650, .640), (-1.540, .700), (-1.420, .721), (-1.300, .712), (-1.180, .675), (-1.075, .600), (-1.005, .500), (-.965, .385), (-.950, .270), (-.945, .16), (-.945, .0), (-.945, .0)], 4)
LAMP = [(.889, .723), (.868, .7205), (.775, .7125), (.70, .7035), (.60, .691), (.559, .6875), (.572, .672), (.602, .650), (.630, .622), (.652, .609), (.70, .604), (.79, .616), (.837, .627), (.848, .605), (.848, .580), (.845, .555), (.832, .490), (.845, .490), (.859, .557), (.870, .611)]      # with the black strip that runs down to the opening below
LAMPIN = [(.850, .706), (.775, .701), (.70, .693), (.600, .680), (.625, .650), (.655, .620), (.70, .614), (.79, .626), (.828, .642)]
DUCT = [(.842, .508), (.764, .489), (.66, .466), (.545, .4485), (.519, .3755), (.637, .388), (.735, .396), (.814, .402), (.828, .45)]
NET = [(.815, .406), (.800, .304), (.784, .267), (.712, .259), (.604, .256), (.625, .33), (.646, .392)]
VANE = [(.646, .3865), (.627, .3855), (.600, .332), (.573, .300), (.504, .285), (.419, .271), (.398, .234), (.385, .165), (.49, .165), (.493, .222), (.608, .250), (.632, .33)]
SIGNAL = [(.777, .424), (.760, .456), (.632, .440), (.609, .411), (.632, .402), (.772, .409)]
GRILLE = [(0, .684), (.195, .683), (.316, .668), (.378, .658), (.415, .648), (.450, .630), (.480, .602), (.527, .541), (.495, .450), (.452, .362), (.410, .266), (.36, .255), (.30, .248), (.15, .243), (0, .242), (-.41, .242), (-.527, .541), (-.415, .648), (-.195, .683)]
VENT = smooth_loop([(1.897, 0), (1.893, .10), (1.876, .186), (1.865, .212), (1.835, .245), (1.79, .260), (1.666, .268), (1.472, .275), (1.205, .284), (1.205, .284), (1.190, .135), (1.172, .02), (1.172, -.02), (1.172, -.02), (1.205, -.284), (1.205, -.284), (1.79, -.26), (1.876, -.186)], 4)      # from above (x, z)
PANEL = smooth_loop([(0, .867), (.275, .867), (.44, .871), (.62, .877), (.672, .872), (.708, .855), (.735, .819), (.744, .795), (.737, .750), (.714, .717), (.685, .705), (.621, .702), (.397, .702), (0, .708), (-.4, .702), (-.4, .871)], 4)      # from behind (z, y)
LAMPR = [(.436, .869), (.428, .840), (.418, .790), (.406, .7085), (.62, .7085), (.683, .711), (.710, .723), (.731, .753), (.737, .794), (.729, .817), (.704, .850), (.669, .866), (.62, .870)]
BARS = [[(z + d, y) for z, y in ((.456, .860), (.500, .860), (.523, .838), (.527, .768), (.514, .748), (.472, .717), (.432, .717), (.457, .752), (.458, .815))] for d in (0, .0915, .183)]
BARS[2] = [(.645, .855), (.682, .848), (.706, .822), (.704, .771), (.691, .752), (.653, .717), (.620, .717), (.645, .752), (.649, .812)]
RECESS = smooth_loop([(0, .650), (.24, .650), (.24, .650), (.325, .612), (.385, .565), (.400, .532), (.400, .532), (.365, .487), (.30, .469), (.15, .470), (0, .473), (-.3, .469), (-.4, .532), (-.4, .532), (-.24, .650), (-.24, .650)], 4)
BUMLOW = line([(0, .402), (.30, .405), (.365, .408), (.385, .422), (.60, .425), (.64, .420), (.685, .392), (.737, .322), (.766, .297), (.85, .280), (.885, .252), (.95, .242)])      # below it the tail is black
DOOR = smooth_loop([(.593, .925), (.60, .81), (.608, .67), (.615, .45), (.617, .285), (.600, .252), (.55, .246), (.30, .240), (-.2, .240), (-.42, .256), (-.535, .30), (-.60, .40), (-.655, .50), (-.71, .62), (-.728, .72), (-.715, .81), (-.692, .90), (-.676, .957)], 3, False)
SIDEW = smooth_loop([(.510, .936), (.510, .936), (.40, 1.008), (.255, 1.085), (.10, 1.148), (-.06, 1.196), (-.28, 1.229), (-.50, 1.236), (-.73, 1.220), (-.99, 1.167), (-1.16, 1.110), (-1.285, 1.075), (-1.275, 1.055), (-1.18, 1.016), (-.95, .984), (-.70, .965), (-.3, .952), (0, .946), (.32, .940)], 4)
SCREEN = curve([(0, .800), (.25, .798), (.45, .775), (.60, .735), (.70, .685), (.765, .64)])           # foot of the windscreen
PILLAR = line([(.93, .765), (1.0, .742), (1.08, .712), (1.16, .672), (1.224, .635), (1.25, .60), (1.28, .57)])
GLASS = smooth_loop([(-1.165, 0), (-1.150, .20), (-1.115, .38), (-1.030, .555), (-1.030, .555), (-1.17, .557), (-1.44, .530), (-1.64, .505), (-1.70, .483), (-1.755, .440), (-1.805, .365), (-1.855, .225), (-1.885, 0), (-1.855, -.225), (-1.755, -.44), (-1.64, -.505), (-1.030, -.555), (-1.030, -.555), (-1.115, -.38), (-1.150, -.20)], 4)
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
def bodywork():
    b = shell(*cage(len(XS) - 1, len(A) - 1, KK - 1, btop, bskirt), 2, "paint"); clean = Mesh(b.P, b.N, b.T, b.S, b.U)
    wells(b); flank = lambda P: P[:, 2] > .6; top = lambda P: P[:, 1] > .69; nose = lambda poly, r=0., x=1.55: lambda P: np.maximum(sdf(poly, P[:, 2], P[:, 1]) - r, x - P[:, 0]); rear = lambda poly, x=-1.7, r=0.: lambda P: np.maximum(sdf(poly, P[:, 2], P[:, 1]) - r, P[:, 0] - x)
    # the two stripes
    wide = line([(-2.5, .190), (-2.0, .200), (0, .200), (.75, .175), (1.17, .188), (1.88, .195), (2.12, .190), (2.24, .205)])
    b.cut(lambda P: np.maximum.reduce([.0195 - P[:, 2], P[:, 2] - wide(P[:, 0]), np.where(P[:, 0] > 0, .5 - P[:, 0], P[:, 0] + 1.5)]), "stripe", size=.03)
    # nose: lamps, the mouth, the openings beside it
    b.cut(nose(LAMP), "gloss", size=.012); h = b.cut(nose(LAMPIN), "lampbox", size=.014); cover = b.take(h); cover.S[:] = "cover"; b.pocket(h, move(-.075, -.006, -.010), "housing", "housing")
    h = b.cut(nose(GRILLE, 0, 1.9), "x", size=.016); b.pocket(h, move(-.090, .0, 0), "black", "mesh", soft=False)
    b.cut(nose(VANE), "satin", ["paint"], .014); h = b.cut(nose(NET), "x", size=.014); b.pocket(h, move(-.075, 0, -.015), "black", "mesh", soft=False)
    h = b.cut(nose(DUCT), "x", size=.014); b.pocket(h, move(-.030, 0, -.004), "black", "gloss", soft=False)
    lip = line([(.5, .165), (.70, .176), (.80, .192), (.853, .212), (.885, .245), (.905, .285), (.915, .345), (.95, .36)]); b.cut(lambda P: np.maximum(P[:, 1] - lip(P[:, 2]), 1.70 - P[:, 0]), "satin", ["paint"], .016)
    # bonnet: shut lines, pins, the vent
    seam(b, [(.80, .83), (1.02, .826), (1.2, .820), (1.4, .809), (1.55, .785), (1.70, .752), (1.82, .725), (1.94, .705)], TOPX, .0026, "seam", lambda P: P[:, 1] > .69, .014, ["paint"]); seam(b, [(2.090, .562), (2.087, .494), (2.098, .41), (2.127, .27), (2.133, .12), (2.135, 0)], TOPX, .0028, "seam", top, .014, ["paint", "stripe"])
    seam(b, [(.60, .80), (.70, .815), (.80, .83)], TOPX, .0024, "seam", lambda P: P[:, 1] > .87, .014, ["paint"])
    pin = lambda P: np.where(top(P), np.hypot(P[:, 0] - 1.983, (P[:, 2] - .448) * 1.0), 9.); b.cut(lambda P: pin(P) - .0265, "satin", size=.010); b.cut(lambda P: pin(P) - .0110, "steel2", ["satin"], .008)
    vent = lambda P: np.where(top(P), sdf(VENT, P[:, 0], P[:, 2]), 9.); b.cut(vent, "gloss", size=.016); h = b.cut(lambda P: vent(P) + .010, "x", size=.016); b.pocket(h, move(0, -.018, 0), "black", "black", soft=False)
    # doors
    seam(b, DOOR, SIDEV, .0024, "seam", flank, .014, ["paint"]); seam(b, [(.617, .30), (.612, .20)], SIDEV, .0018, "seam", flank, .014, ["paint"])
    cup_ = lambda P: np.maximum(np.hypot((P[:, 0] + .565) / .085, (P[:, 1] - .782) / .036) - 1, .6 - P[:, 2]) * .036; h = b.cut(cup_, "x", size=.012); b.pocket(h, lambda P, N: np.c_[0 * P[:, 0], 0 * P[:, 0], -.028 * np.clip(-cup_(P) / .030, 0, 1) ** .6], "paint", "paint", soft=True)
    # tail
    seam(b, [(-2.40, .628), (-2.118, .630), (-1.80, .628), (-1.747, .604), (-1.685, .555), (-1.66, .52)], TOPX, .0026, "seam", lambda P: P[:, 1] > .872, .014, ["paint"]); seam(b, [(-2.135, .755), (-2.108, .752), (-2.0, .627), (-1.90, .618), (-1.70, .609)], SIDEV, .0024, "seam", flank, .014, ["paint"])
    edge(b, smooth_loop([(-1.84 + .066 * np.cos(t), .812 + .068 * np.sin(t)) for t in np.linspace(0, 2 * np.pi, 14, endpoint=False)], 3), SIDEV, .0018, "seam", lambda P: (P[:, 2] > .6) & (P[:, 0] < -1.6), .012, ["paint"])
    b.cut(rear(PANEL, -1.95), "gloss", size=.014); h = b.cut(rear(PANEL, -1.95, -.008), "x", size=.014); b.pocket(h, move(.012, 0, 0), "gloss", "gloss", soft=False)
    b.cut(rear(LAMPR, -1.95), "tail", ["gloss"], .012)
    for q in BARS: b.cut(rear(q, -1.95), "tail3", ["tail"], .010)
    b.cut(lambda P: np.maximum.reduce([abs(P[:, 2] - .392 - .16 * (P[:, 1] - .705)) - .0022, abs(P[:, 1] - .79) - .078, P[:, 0] + 2.0]), "seam2", ["gloss"], .010); b.cut(lambda P: np.maximum.reduce([abs(P[:, 1] - .800) - .0016, abs(P[:, 2] - .215) - .115, P[:, 0] + 2.0]), "seam2", ["gloss"], .010)
    h = b.cut(rear(RECESS, -2.0), "", ["none"], .016); dent(b, h, lambda P, N: np.c_[.050 * np.clip((P[:, 1] - .469) / .17, .02, 1), 0 * P[:, 0], 0 * P[:, 0]], "paint")
    b.cut(lambda P: np.maximum(P[:, 1] - BUMLOW(P[:, 2]), P[:, 0] + 1.70), "satin", ["paint", "stripe"], .014)
    b.cut(rear([(.352, .357), (.378, .385), (.610, .395), (.622, .364)], -2.0), "tail", ["satin"], .012)
    h = b.cut(rear([(.335, .345), (.625, .352), (.665, .325), (.705, .245), (.715, .10), (.31, .10), (.31, .24)], -1.9), "x", ["satin"], .016); b.pocket(h, move(.11, .0, 0), "black", "black", soft=False)
    h = b.cut(rear([(.140, .330), (.225, .328), (.285, .262), (.292, .238), (.165, .252), (.138, .285)], -2.0), "x", ["satin"], .014); b.pocket(h, move(.06, 0, 0), "black", "mesh", soft=False); b.cut(rear([(-.1, .326), (.104, .323), (.088, .293), (-.1, .291)], -2.0), "lens2", ["satin"], .012)
    b.cut(lambda P: np.maximum(sdf([(-2.073, .433), (-2.046, .407), (-1.912, .405), (-1.885, .430)], P[:, 0], P[:, 1]), .6 - P[:, 2]), "tail", ["paint"], .010)
    h = b.cut(lambda P: np.maximum.reduce([-1.80 + .25 * (P[:, 2] / .70) ** 3 - P[:, 0], P[:, 0] - SCREEN(P[:, 2]) + .010, P[:, 2] - SIDEB(P[:, 0]) + .022, .5 - P[:, 1]]), "gone", size=.03); b.drop(h)      # open under the glass
    b.cut(lambda P: np.maximum.reduce([-.95 - P[:, 0], P[:, 0] - .50, P[:, 2] - SIDEB(P[:, 0]) + .003, .5 - P[:, 1], .5 - P[:, 2]]), "trim", ["paint"], .03)
    return b.clean(), cover, clean

FAR = None; LINING = []; DX, DY, SEAT = -.55, .030, .37
def canopy():
    c = shell(*cage(len(CX) - 1, len(CA) - 1, 4, ctop, cskirt), 2, "paint"); smooth = Mesh(c.P, c.N, c.T, c.S, c.U)
    top_ = lambda P: .050 - .16 * P[:, 2] ** 2 - P[:, 0]; head = lambda P: np.maximum.reduce([top_(P), P[:, 2] - PILLAR(P[:, 1])]); c.cut(head, "gloss", size=.025); c.cut(lambda P: np.maximum.reduce([head(P) + .014, P[:, 0] - SCREEN(P[:, 2]) + .020]), "window", size=.03)
    sw = lambda P: np.maximum(sdf(SIDEW, P[:, 0], P[:, 1]), .40 - P[:, 2]); c.cut(sw, "gloss", ["paint"], .020); post = lambda P: abs(P[:, 0] + .800 - .30 * (1.10 - P[:, 1])) - .020
    c.cut(lambda P: np.maximum.reduce([sw(P) + .011, -post(P)]), "window", ["gloss"], .012)
    gl = lambda P: np.where((P[:, 1] > .92) & (P[:, 0] < -.8), sdf(GLASS, P[:, 0], P[:, 2]), 9.); c.cut(gl, "gloss", size=.022); c.cut(lambda P: gl(P) + .022, "window", size=.022)
    c.cut(lambda P: np.maximum.reduce([.0195 - P[:, 2], P[:, 2] - .210, 1.05 - P[:, 1]]), "stripe", ["paint"], .03)
    LINING[:] = [lining(c, lambda p: (p[:, 0] > -1.80) & (p[:, 1] > .955))]
    return c.clean(), smooth

def cabin(top):
    m = Mesh()
    for q in LINING: m.add(q)
    rim = path((.76, 0), (.76, .25), (.74, .45), (.68, .60), (.58, .71), (.42, .765), (0, .785), (-.4, .775), (-.8, .74), (-1.15, .70), (-1.6, .62), n=4)
    m.add(tub(rim, lambda x: float(SIDEY(min(x, .55))) - .040)); m.add(facing(grid([[(x, float(SIDEY(x)) + dy, float(SIDEB(x)) - dz) for dy, dz in ((-.05, .085), (.006, .036), (.016, .018))] for x in (.50, .35, .15, -.1, -.35, -.65, -.95)], "trim"), (-.5, 2, 0)))
    m.add(facing(grid([[(x, y, z) for x, y in ((.76, .16), (-.2, .16), (-1.12, .16))] for z in (0, .3, .72)], "dark"), (0, 2, 0))); m.add(facing(grid([[(x, y, z) for x, y in ((-1.10, .16), (-1.16, .55), (-1.24, .90), (-1.45, .92), (-1.80, .945))] for z in (0, .2, .4, .60)], "trim"), (.4, 1.8, 0)))
    m.add(dash(SCREEN, (0, .15, .3, .42, .54, .66), .78 + DX, .870)); m.add(box((-1.05, .16, 0), (.25, .50, .115), "dash")); m.add(tube([(-.15, .49, .0), (-.14, .56, .0)], .012, "steel", 8))
    q = seat(DX, DY, SEAT, False); q.S[q.S == "seat"] = "hide"; m.add(q)
    return m, driver(DX, DY, -SEAT, "red").add(wiper(top, path((.770, .10), (.755, .30), (.715, .46)), path((.768, .22), (.740, .42), (.665, .62))))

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


# the snake: along its body x to the right, y up, half width; 1 high
COBRA = np.array([(.0, 1.0, .07), (.0, .955, .185), (.0, .87, .225), (-.01, .77, .200), (-.02, .67, .150), (-.02, .57, .115), (.02, .46, .100), (.07, .35, .092), (.11, .25, .086), (.115, .16, .082), (.06, .085, .076), (-.05, .055, .066), (-.16, .055, .056), (-.225, .105, .045), (-.225, .175, .030), (-.17, .205, .012)])
def snake(at, right, up_, h, slot="steel", thick=.045):
    at, right, up_ = np.array(at, float), unit(np.array([right], float))[0], unit(np.array([up_], float))[0]; way = np.cross(right, up_); C = path(*map(tuple, COBRA), n=3); d = np.gradient(C[:, :2], axis=0); d = d / np.linalg.norm(d, axis=1)[:, None]; n = np.c_[-d[:, 1], d[:, 0]]; rows = []
    for c, q, k in zip(C, n, C[:, 2]): rows.append([at + right * (c[0] + q[0] * a * k) * h + up_ * (c[1] - .5 + q[1] * a * k) * h + way * t * thick * h for a, t in ((-1, -1), (-1, .5), (-.55, 1.1), (0, 1.4), (.55, 1.1), (1, .5), (1, -1))])
    m = outward(grid(rows, slot, closed=True, caps=True)); return m.add(outward(tube([at + (right * u + up_ * v) * h + way * w * h for u, v, w in ((.06, .42, .05), (-.08, .44, .10), (-.20, .405, .09), (-.27, .37, .07))], [.055 * h, .070 * h, .060 * h, .030 * h], slot, 7)))

def extras(clean, roof):
    ray = finder(clean, roof, flipz(clean), flipz(roof)); body = finder(clean); top = lambda x, z: ray((x, 3, max(abs(z), .002)), (0, -1, 0))[1]; low = lambda x, z: next(p[1] for q in np.arange(0, .3, .01) for p in [body((x, 3, max(z - q, .002)), (0, -1, 0))] if p is not None); m, fine, one = Mesh(), Mesh(), Mesh()
    hit = lambda o, d: ray(tuple(o), tuple(d)); out = lambda x, y: body((x, y, 3), (0, 0, -1))[2]; face_ = lambda y, z: body((4, y, max(z, .002)), (-1, 0, 0))[0]; back_ = lambda y, z: body((-4, y, max(z, .002)), (1, 0, 0))[0]
    m.add(facing(grid([[(x, y, z) for x, y in ((q, .175), (.3, .150), (-1.60, .160), (-2.10, .205))] for z, q in ((0, 2.18), (.4, 2.17), (.66, 2.00), (.78, 1.86))], "dark"), (0, -9, 0)))
    # inside the wheel openings
    for poly, zi in ((WELLF, .50), (WELLR, .47)):
        cx = FX if poly is WELLF else RX; arc = [(x + .012 * np.sign(x - cx), max(y, float(LOW(x)) + .012) + (.010 if y > .3 else 0)) for x, y in poly]; rows = [[(x, min(y, float(low(x, z)) - .016), z) for x, y in arc] for z in (.84, .76, .68, .60, zi)]; m.add(grid(rows, "dark")); m.add(grid([[(x, min(y, float(LOW(x)) + .012), zi) for x, y, _ in rows[-1]], rows[-1]], "dark"))
    # the bar across the mouth, its name, the snake above it
    zs = [0, .10, .20, .30, .38, .44, .475]; tp = line([(0, .470), (.19, .477), (.30, .485), (.413, .496), (.475, .512)]); bt = line([(0, .366), (.32, .368), (.44, .376), (.475, .42)]); X = [face_(.44, z) for z in zs]
    m.add(outward(grid([[(x - .085, .540, z), (x - .035, .528, z), (x - .010, float(tp(z)) + .010, z), (x - .003, float(tp(z)) - .004, z), (x - .003, float(tp(z)) * .5 + float(bt(z)) * .5, z), (x - .009, float(bt(z)) + .004, z), (x - .020, float(bt(z)), z), (x - .085, float(bt(z)) + .004, z)] for x, z in zip(X, zs)], "gloss", closed=True, caps=True)))
    P_ = lambda P: P; words(one, None, "GT 500", "white", (face_(.442, .37) + .0025, .438, -.370), (-(face_(.442, .30) - face_(.442, .44)), 0, -.14), (0, 1, 0), .024, 1.45, bold=.03, shear=.25)
    c0 = face_(.605, 0) - .030; one.add(snake((c0, .607, 0), (0, 0, -1), (-.12, 1, 0), .118))
    for z in (.395,): m.add(outward(tube([(face_(.60, z) - .070, .642, z), (face_(.60, z) - .072, .545, z - .010)], .007, "black", 6)))
    # painted lip under the mouth, with the stripes, and the black splitter round the nose
    mb = line([(0, .242), (.15, .243), (.30, .248), (.36, .255), (.410, .266)]); zz = [0, .0195, .06, .10, .15, .195, .195, .23, .27, .31, .345, .375, .402]
    L_ = [[(face_(mb(z), z) - .035, float(mb(z)) + .0025, z), (face_(mb(z), z) + .002, float(mb(z)) + .0025, z), (face_(mb(z), z) + .022, float(mb(z)) - .016, z), (face_(.21, z) + .033, .200, z), (face_(.20, z) + .034, .155, z)] for z in zz]
    for a, b_, slot in ((0, 1, "paint"), (1, 5, "stripe"), (6, 12, "paint")): m.add(facing(grid(L_[a:b_ + 1], slot), (9, 6, .2)))
    plan = [(0, 2.300), (.12, 2.297), (.25, 2.282), (.36, 2.262), (.42, 2.243), (.52, 2.203), (.62, 2.155), (.70, 2.105), (.78, 2.030), (.845, 1.950), (.89, 1.875), (.925, 1.810), (.945, 1.765)]; P = path(*[(x, z) for z, x in plan], n=3); d = unit(np.gradient(P, axis=0)); n = np.c_[-d[:, 1], d[:, 0]]; n = n * np.sign((n * (P - [1.2, 0])).sum(1))[:, None]; rows = []
    for (x, z), (a, c) in zip(P, n): t = float(np.clip((z - .42) / .50, 0, 1)); y = .135 + .014 * t; up = .032 + .010 * t ** 2; w = .13 - .06 * t; rows.append([(x - a * w, y + .040 + .030 * t, z - c * w), (x - a * .030, y + up, z - c * .030), (x - a * .004, y + up * .9 + .004, z - c * .004), (x, y + .012, z), (x - a * .006, y, z - c * .006), (x - a * w, y + .004, z - c * w)])
    m.add(outward(grid(rows, "satin", closed=True, caps=True)))
    # second step at the corners, and the upright ends in front of the wheels
    st = path((2.205, .398, .165), (2.180, .47, .165), (2.110, .60, .165), (2.020, .705, .167), (1.925, .795, .172), (1.840, .860, .182), (1.785, .900, .195), n=4)[:, [0, 2, 1]]; d = unit(np.gradient(st[:, [0, 2]], axis=0)); n = np.c_[-d[:, 1], d[:, 0]]; n = n * np.sign((n * (st[:, [0, 2]] - [1.2, 0])).sum(1))[:, None]
    m.add(outward(grid([[(x - a * .05, y + .040, z - c * .05), (x + a * .008, y + .030, z + c * .008), (x + a * .028, y + .008, z + c * .028), (x + a * .026, y - .006, z + c * .026), (x - a * .05, y - .010, z - c * .05)] for (x, y, z), (a, c) in zip(st, n)], "satin", closed=True, caps=True)))
    up_y = line([(1.79, .352), (1.80, .345), (1.82, .290), (1.85, .245), (1.89, .215), (1.95, .195)]); xs = (1.790, 1.80, 1.82, 1.85, 1.89, 1.94)
    m.add(facing(grid([[(x, y, out(min(x, 1.94), max(y, .21)) + d_) for y, d_ in ((float(up_y(x)) + .004, .001), (float(up_y(x)) - .004, .013), ((float(up_y(x)) + .16) / 2, .016), (.160, .022))] for x in xs], "satin"), (2, 1, 9))); m.add(facing(grid([[(1.790, y, out(1.79, max(y, .21)) + d_) for d_ in (-.03, .016)] for y in (.350, .30, .24, .16)], "satin"), (0, .3, .9)))
    # sill blades
    sk = [(.955, .845, .930, .152), (.90, .845, .938, .150), (.70, .84, .936, .149), (.30, .83, .932, .150), (-.20, .83, .930, .156), (-.70, .84, .932, .166), (-1.00, .86, .935, .178), (-1.045, .87, .925, .186)]
    m.add(outward(grid([[(x, y + .062, a), (x, y + .040, a + .045), (x, y + .016, b_ - .006), (x, y + .002, b_), (x, y - .006, b_ - .010), (x, y - .006, a - .05)] for x, a, b_, y in sk], "satin", closed=True, caps=True)))
    m.add(outward(grid([[(x, y + .010, a), (x, y + .008, b_), (x, y - .002, b_ + .003), (x, y - .004, a)] for x, a, b_, y in ((.965, .88, .972, .150), (.90, .86, .975, .143), (.60, .86, .968, .139), (.30, .86, .950, .138), (.16, .86, .925, .140))], "satin", closed=True, caps=True))); m.add(outward(prism([(.975, .145), (.86, .150), (.875, .195), (.905, .225), (.935, .232), (.965, .205)], lambda u, v, w: (u, v, .925 + w), "satin", .016)))
    # bonnet vent: rows of louvres that open towards the back, a spine between them
    edge_ = line([(1.18, .272), (1.472, .263), (1.666, .256), (1.79, .247), (1.835, .232), (1.865, .200), (1.885, .10)])
    for k in range(6):
        x1 = 1.880 - .112 * k; rows = []
        for t in np.linspace(0, 1, 7):
            bend = .030 * t; q = []
            for dx, dy in ((.0, -.016), (.0, .0015), (-.060, .0065), (-.112, .0125), (-.114, .0085), (-.060, -.006)): x = max(x1 + dx + bend * (k > 0) * .6, 1.176); z = .016 + (float(edge_(x)) - .016) * t; q.append((x, top(x, z) + dy, z))
            rows.append(q)
        m.add(outward(grid(rows, "gloss", closed=True, caps=True)))
    m.add(facing(grid([[(x, top(x, .001) + dy, z) for z, dy in ((0, .0035), (.012, .003), (.017, -.010))] for x in np.linspace(1.18, 1.885, 12)], "gloss"), (1.5, 9, 0)))
    # snakes on the wings and on the tail, the tail plate
    for sg in (1, -1): p = np.array((.755, .677, out(.755, .677) + .0015)); one.add(snake((p[0], p[1], sg * p[2]), (-sg, 0, 0), (0, 1, .06 * sg), .082, "steel", .05))
    one.add(snake((back_(.79, .0) + .006, .787, 0), (0, 0, 1), (.33, 1, 0), .110)); xp = back_(.555, .0); q = [(xp + .006, .476), (xp - .008, .476), (xp + .012, .630), (xp + .026, .630)]; m.add(outward(prism(q, lambda u, v, w: (u, v, w), "black", .158))); words(one, None, "GT500", "white", (xp + .0005, .553, 0), (0, 0, 1), (.13, 1, 0), .056, 1.4, bold=.04)
    # reversing-lamp frame, exhausts, centre lamp of the roof
    fr = [(.128, .336), (.232, .334), (.300, .258), (.300, .228), (.155, .243), (.124, .280), (.128, .336)]; m.add(tube([(back_(max(y, .23), z) - .004, y, z) for z, y in fr], .008, "satin", 6))
    for z, x, y in ((.500, -2.310, .268), (.628, -2.268, .268)):
        t = np.linspace(0, 2 * np.pi, 29); w_ = np.array((-1, -.02, .06)); ring = lambda d_, r: [(x - d_, y + .02 * d_ + r * np.sin(a), z + .06 * d_ + r * np.cos(a)) for a in t]; see = (x - 5, y, z)
        m.add(facing(grid([ring(-.16, .053), ring(-.004, .053), ring(.001, .051), ring(-.002, .047)], "exh"), (x - 2, y + 3, z + 3))); m.add(facing(grid([ring(-.002, .047), ring(-.13, .045), ring(-.131, .001)], "dark"), see))
    m.add(facing(grid([[(x, top(x, z) + .003, z) for z in (0, .05, .10, .145)] for x in (-1.150, -1.166)], "tail3"), (-2, 9, 0)))
    m.add(outward(prism([(-1.005, 1.276), (-.875, 1.300), (-.905, 1.322), (-.975, 1.362), (-1.005, 1.362)], lambda u, v, w: (u, v, w), "gloss", .012)))
    # the wing: a flat blade with a small lip, end plates that lean forwards, two posts each on a foot
    sec = lambda y, k=1.: [(-1.895, y - .020), (-1.900, y - .010), (-1.955, y + .004), (-2.05, y + .010), (-2.14, y + .008), (-2.166, y + .016), (-2.172, y + .015), (-2.168, y - .006), (-2.05, y - .012), (-1.95, y - .020)]
    m.add(outward(grid([[(x, v, z) for x, v in sec(1.092 - .012 * (z / .72) ** 2)] for z in (0, .2, .4, .6, .728)], "gloss", closed=True, caps=True)))
    m.add(outward(prism([(-2.190, 1.122), (-1.868, 1.090), (-1.800, .972), (-2.085, .966), (-2.130, .985)], lambda u, v, w: (u, v, .728 + .012 * (1.12 - v) / .15 + w), "gloss", .010)))
    foot = path((-2.150, .952), (-2.05, .962), (-1.95, .972), n=4); m.add(outward(grid([[(x, top(x, .600) + dy, z) for z, dy in ((.585, -.004), (.587, .012), (.625, .012), (.627, -.004))] for x, _ in foot], "satin", closed=True, caps=True)))
    for a, b_ in (((-2.125, .958), (-2.075, 1.078)), ((-1.985, .966), (-2.065, 1.078))): m.add(outward(tube([(a[0], a[1], .606), (b_[0], b_[1], .606)], .0085, "satin", 6)))
    m.add(outward(tube([(-2.115, 1.070, .606), (-2.020, 1.074, .606)], .011, "satin", 6)))
    # mirrors
    def mir(x, q): t = np.linspace(0, 2 * np.pi, 32, endpoint=False); c, s_ = np.cos(t), np.sin(t); u = np.sign(c) * abs(c) ** .70; v = np.sign(s_) * abs(s_) ** .75; return [(x + .035 * (-a) * q, 1.000 + .050 * q * b * (1 + .16 * a) + .006 * a, .945 + .100 * q * a) for a, b in zip(u, v)]
    m.add(outward(grid([mir(.372, .10), mir(.366, .45), mir(.350, .74), mir(.318, .93), mir(.275, 1.0), mir(.232, .98), mir(.214, .93)], "gloss", closed=True, caps=True))); m.add(facing(grid([[(x - .0015, y, z) for x, y, z in mir(.214, .86) + mir(.214, .86)[:1]], [(.2125, 1.0, .945)] * 33], "mirror"), (-9, 1, .95)))
    m.add(outward(grid([[(x + a * w, y + b_ * .012, z) for a, b_ in ((-.5, -.6), (-.5, .6), (0, 1), (.5, .5), (.5, -.6), (0, -1))] for x, y, z, w in ((.405, .940, .775, .13), (.385, .945, .835, .115), (.335, .953, .880, .10), (.300, .962, .940, .09))], "gloss", closed=True, caps=True)))
    # door handle
    m.add(outward(grid([[(x, y + .013 * a, out(x, .80) + d_) for a, d_ in ((-1, -.012), (-1, .010), (0, .016), (1, .010), (1, -.012))] for x, y in path((-.690, .806), (-.60, .803), (-.50, .800), (-.445, .797), n=3)], "paint", closed=True, caps=True)))
    # inside the front lamps: a round projector and three bright bars; the indicators in the openings below
    look = (1, 0, .30); c = np.array([face_(.657, .762) - .055, .657, .762]); fine.add(beam(c, look, .034)); fine.add(collar(c, look, .034)); d = np.array(look) / np.linalg.norm(look); fine.add(outward(tube([c - .03 * d, c + .006 * d], [.046, .043], "steel", 24)))
    glowbar = lambda k, g, slot, w=.0105: facing(grid([[(face_(y, z) - g, y, z) for y, z in ((.690 - .066 * t, .690 - .034 * k + .046 * t - w), (.690 - .066 * t, .690 - .034 * k + .046 * t + w))] for t in np.linspace(0, 1, 5)], slot), (9, 1, 1))
    for k in range(3): fine.add(glowbar(k, .030, "lens"))
    S_ = SIGNAL; cz, cy = .69, .430; m.add(facing(grid([[(face_(cy + (y - cy) * q, cz + (z - cz) * q) - g, cy + (y - cy) * q, cz + (z - cz) * q) for z, y in S_ + S_[:1]] for q, g in ((1, .036), (1, .012), (.90, .006), (.02, .006))], "lens2"), (9, .6, 2)))
    inside, his = cabin(top); fine.add(inside); one.add(his)
    global FAR; FAR = Mesh(); loop = np.array(LAMPIN); cz, cy = .73, .660
    FAR.add(facing(grid([[(face_(cy + (y - cy) * q, cz + (z - cz) * q) - .030, cy + (y - cy) * q, cz + (z - cz) * q) for z, y in list(loop) + [loop[0]]] for q in (.96, .5, .02)], "housing"), (9, .6, .9)))
    def spot(y, z, r0, r1, slot, d, n=15): P = lambda q, t: (y + q * np.sin(t), z + q * np.cos(t)); return facing(grid([[(face_(*P(q, t)) - d, *P(q, t)) for t in np.linspace(0, 2 * np.pi, n)] for q in (r0, r1)], slot), (9, y, z + 2))
    FAR.add(spot(.657, .765, .038, .026, "steel", .016)); FAR.add(spot(.657, .765, .026, .0005, "lens", .014))
    for k in range(3): FAR.add(glowbar(k, .014, "lens", .0105))
    q = snake((c0, .607, 0), (0, 0, -1), (-.12, 1, 0), .118); FAR.add(Mesh(q.P, q.N, q.T, q.S)); 
    m.P[:, 2] = np.maximum(m.P[:, 2], 0); return m, fine, one

def wheel(R, w, hi):                                               # about the hub, outer face towards +z: five pairs of thin spokes that open towards the rim
    n, lip, z = 72 if hi else 28, .268, w / 2; back = z - .020; m = Mesh()
    m.add(lathe([(lip - .004, z - .014), (lip + .008, z - .003), (R - .026, z), (R - .012, z - .008), (R - .003, z - .024), (R, z - .05), (R, -z + .04), (R - .01, -z + .012), (lip, -z)] if hi else [(lip, z - .008), (R - .02, z), (R, z - .03), (R, -z + .02), (lip, -z)], "tyre", n))
    m.add(lathe([(lip + .003, z - .008), (lip - .002, z - .002), (lip - .010, z - .004), (lip - .013, z - .014), (lip - .017, z - .034)] if hi else [(lip + .002, z - .006), (lip - .012, z - .006), (lip - .024, z - .06), (lip - .034, -z + .06)], "rim", n)); m.add(lathe([(lip - .03, -z + .05), (.02, -z + .05)], "dark", n // 2))
    if hi: m.add(lathe([(lip - .017, z - .034), (lip - .024, z - .090), (lip - .034, -z + .05)], "barrel", n))
    for k in range(5):
        for e in (1, -1):
            t0 = k * 2 * np.pi / 5 + np.pi / 2; c, s = np.cos(t0), np.sin(t0); rows = []
            for r, off, half, dz, th in (((.045, .020, .0150, -.034, .030), (.075, .024, .0125, -.024, .034), (.120, .034, .0110, -.017, .034), (.170, .047, .0105, -.012, .032), (.215, .060, .0105, -.009, .028), (lip - .010, .071, .0125, -.008, .024)) if hi else ((.045, .020, .0140, -.034, .030), (.140, .039, .0110, -.015, .030), (lip - .012, .071, .0125, -.009, .020))):
                r_ = np.sqrt(max(r * r - off * off, 0)); rows.append([(r_ * c - (e * off + a * half) * s, r_ * s + (e * off + a * half) * c, back + dz + b * th) for a, b in ((-1.0, -1), (-1, -.35), (-.45, 0), (.45, 0), (1, -.35), (1.0, -1))])
            g = grid(rows, "rim", closed=True); g = g if (g.N[:, 2] * (g.P[:, 2] - back + .01)).sum() > 0 else Mesh(g.P, -g.N, g.T[:, ::-1], g.S); m.add(flat(g, 62))
    m.add(outward(tube([(0, 0, back - .08), (0, 0, back - .036), (0, 0, back - .028)], [.080, .078, .070], "rim", 30 if hi else 10)))
    m.add(outward(tube([(0, 0, back - .04), (0, 0, back - .020), (0, 0, back - .016)], [.034, .033, .030], "steel2", 24 if hi else 6)))
    if hi:
        for k in range(5): t = k * 2 * np.pi / 5 + np.pi / 2 + np.pi / 5; m.add(outward(tube([(.057 * np.cos(t), .057 * np.sin(t), back - .05), (.057 * np.cos(t), .057 * np.sin(t), back - .024)], .0100, "dark", 6)))
        zb = back + .020; m.add(brake(zb, R=.210, r=.11, grooves=0)); t0 = np.pi * (w < .315)
        m.add(flat(outward(grid([[(q * np.cos(t0 + t), q * np.sin(t0 + t), zb - d) for q, d in ((.110, .155), (.110, .078), (.140, .066), (.200, .066), (.224, .080), (.224, .155))] for t in np.linspace(-.50, .50, 10)], "caliper", closed=True, caps=True))))
    return m

MATS = {**PC_MATS, "mesh": dict(c="#1d1e21", r=.6, m=.1), "paint": dict(c="#9ad011", r=.26, m=.05, paint=1), "gloss": dict(c="#0d0e10", r=.22, m=.05), "red": dict(c="#B01018", r=.38, m=.0), "black": dict(c="#141517", r=.46, m=.05), "stripe": dict(c="#0f1012", r=.24, m=.05), "seam": dict(c="#26330a", r=.6, m=0), "ink": dict(c="#0c0d0f", r=.4, m=0), "rim": dict(c="#17181a", r=.32, m=.4), "barrel": dict(c="#1b1c1f", r=.45, m=.3), "steel2": dict(c="#73767b", r=.3, m=.6), "hide": dict(c="#26272a", r=.7, m=0), "housing": dict(c="#1d1f22", r=.3, m=.3), "exh": dict(c="#77736f", r=.24, m=.65), "caliper": dict(c="#c4141c", r=.35, m=.1), "mirror": dict(c="#20242a", r=.10, m=.6), "disc": dict(c="#55585d", r=.4, m=.35), "tail": dict(c="#4a080c", r=.12, m=0), "tail3": dict(c="#c01418", r=.15, m=0), "lens2": dict(c="#c9ccd0", r=.15, m=.1), "satin": dict(c="#1c1d1f", r=.62, m=.0), "seam2": dict(c="#3a3c40", r=.5, m=.1), "amber": dict(c="#d8801c", r=.2, m=0)}

if __name__ == "__main__":
    glow = [[x + MOVE, y, s * z, .06, .03] for x, y, z in ((-2.28, .80, .52), (-2.21, .80, .66)) for s in (1, -1)]
    build("pc/gt500", "Ford Shelby GT500, for a detailed view", dict(L=L, W=W, foot=.70, wsX=.80 + MOVE, glow=glow, mats=MATS), bodywork, canopy, extras, wheel,
        front=FRONT, rear=REAR, hi=(23000, 4600), lo=(5600, 1000, 2400), crease=1.7, move=MOVE, clear=True, far=lambda: FAR)
