"""Porsche 911 GT3 RS for the PC version: shaped from points measured in photos and written to js/models/pc/gt3rs.js.

    venv/bin/python tools/blender/gt3rs_pc.py [--view FILE.json]          (set up as for one1.py)

Eleven photos of four real cars were lined up with each other (wheels, window corners, lamps, shut lines, wing plates), which gives the
position of each point in metres, to about a centimetre. The curves below go through those points. The phone keeps its own lighter model (gt3rs.py).
"""
import sys
from pathlib import Path
import bpy                                                        # first: mathutils comes with it
import numpy as np
from mathutils.bvhtree import BVHTree
sys.path.insert(0, str(Path(__file__).parent))
from pckit import *

L, W = 4.572, 1.900
FX, RX, FR, RR = 1.236, -1.221, 0.350, 0.367                      # axles and tyre radii
FRONT, REAR = (FX, FR, .8015, .275), (RX, RR, .782, .335)         # hub x, y, z and tyre width
ARCHES = ((1.246, .312, .394), (-1.238, .335, .410))              # wheel arches: they sit low over the tyres

# ── lower body: a round nose, a wing on either side of the bonnet, wide haunches. The top grid ends in front at the seam over the bumper, behind at the lid's edge over the lamps ──
XS = [2.125, 2.03, 1.90, 1.72, 1.50, 1.236, 1.0, .72, .40, .05, -.30, -.62, -.92, -1.221, -1.50, -1.74, -1.96, -2.16]
A = [0, .26, .48, .66, .80, .91, 1]
NOSE, TAIL = curve([(0, 0), (.26, .010), (.48, .053), (.66, .112), (.80, .172), (.91, .217), (1, .295)]), curve([(0, 0), (.26, 0), (.48, .010), (.66, .080), (.80, .195), (.91, .36), (1, .475)])
NW, TW = [1, .86, .62, .35, .13, 0], [0, .1, .3, .65, 1]
HALF = curve([(2.0, .80), (1.82, .80), (1.73, .806), (1.646, .825), (1.5, .875), (1.373, .905), (1.236, .915), (1.0, .895), (.8, .86), (.6, .845), (.1, .842), (-.35, .845), (-.6, .855), (-.938, .885), (-1.221, .915), (-1.45, .895), (-1.64, .815), (-1.75, .797), (-2.16, .79)])
LINES = [(0, curve([(2.125, .541), (2.04, .590), (1.88, .669), (1.70, .722), (1.50, .775), (1.30, .825), (1.055, .888), (.85, .905), (.4, .90), (-.6, .90), (-1.5, .91), (-1.8, .90), (-1.96, .888), (-2.08, .862), (-2.16, .810)])),
    (.26, curve([(2.115, .543), (2.03, .590), (1.88, .668), (1.70, .722), (1.50, .776), (1.30, .826), (1.055, .886), (.85, .90), (.4, .90), (-.6, .90), (-1.5, .91), (-1.8, .90), (-1.96, .885), (-2.08, .860), (-2.16, .810)])),
    (.48, curve([(2.072, .546), (2.0, .592), (1.93, .629), (1.856, .664), (1.762, .702), (1.658, .738), (1.50, .782), (1.30, .826), (1.10, .858), (.90, .877), (.4, .89), (-.6, .90), (-1.5, .91), (-1.78, .895), (-1.93, .878), (-2.05, .855), (-2.15, .808)])),
    (.66, curve([(2.013, .548), (1.96, .582), (1.90, .620), (1.80, .665), (1.735, .702), (1.68, .735), (1.60, .765), (1.50, .795), (1.384, .817), (1.2, .843), (1.0, .857), (.8, .863), (.4, .875), (-.6, .90), (-1.4, .91), (-1.7, .892), (-1.86, .870), (-1.98, .845), (-2.08, .801)])),
    (.80, curve([(1.953, .551), (1.87, .578), (1.80, .625), (1.749, .673), (1.678, .729), (1.60, .766), (1.486, .803), (1.343, .826), (1.2, .842), (1.0, .851), (.8, .858), (.6, .858), (.1, .868), (-.5, .888), (-.9, .908), (-1.221, .912), (-1.5, .892), (-1.7, .860), (-1.86, .825), (-1.965, .792)])),
    (.91, curve([(1.908, .556), (1.80, .590), (1.73, .650), (1.646, .730), (1.56, .772), (1.4, .796), (1.236, .806), (.92, .800), (.6, .815), (.1, .832), (-.35, .842), (-.7, .855), (-.95, .870), (-1.221, .876), (-1.45, .862), (-1.65, .822), (-1.80, .782)])),
    (1, curve([(1.82, .555), (1.73, .615), (1.646, .685), (1.5, .716), (1.373, .725), (1.236, .730), (1.0, .720), (.8, .715), (.6, .728), (.1, .735), (-.35, .737), (-.7, .752), (-.938, .768), (-1.221, .788), (-1.45, .790), (-1.66, .774)]))]
DOWN = [0, .16, .38, .60, .82, 1]
LOW = curve([(1.9, .165), (1.6, .165), (.7, .175), (-.8, .185), (-1.64, .18)])
OUT = [curve(p) for p in (                                        # half width at each step down the side
    [(1.82, .845), (1.567, .915), (1.4, .935), (1.236, .940), (.98, .928), (.72, .877), (.3, .858), (-.25, .853), (-.5, .858), (-.75, .876), (-.95, .915), (-1.221, .940), (-1.5, .92), (-1.64, .87)],
    [(1.82, .866), (1.567, .931), (1.4, .945), (1.236, .947), (.98, .930), (.72, .880), (.3, .862), (-.25, .858), (-.5, .868), (-.75, .895), (-.95, .935), (-1.221, .948), (-1.5, .925), (-1.64, .895)],
    [(1.82, .870), (1.567, .932), (1.4, .945), (1.236, .947), (.98, .925), (.72, .872), (.3, .858), (-.25, .858), (-.5, .872), (-.75, .908), (-.95, .94), (-1.221, .948), (-1.5, .92), (-1.64, .888)],
    [(1.82, .868), (1.567, .928), (1.236, .94), (.98, .92), (.72, .872), (.3, .862), (-.25, .866), (-.5, .882), (-.75, .915), (-.95, .94), (-1.221, .945), (-1.5, .91), (-1.64, .876)],
    [(1.82, .862), (1.567, .918), (1.236, .93), (.98, .91), (.72, .885), (.3, .876), (-.25, .885), (-.5, .900), (-.75, .922), (-.95, .94), (-1.221, .94), (-1.5, .90), (-1.64, .865)])]
FACE = [curve(p) for p in ([(0, 2.228), (.20, 2.216), (.30, 2.198), (.40, 2.172), (.50, 2.125), (.60, 2.068), (.70, 2.000), (.76, 1.930), (.86, 1.80)], [(0, 2.234), (.20, 2.218), (.30, 2.202), (.40, 2.180), (.47, 2.147), (.60, 2.080), (.70, 2.014), (.76, 1.945), (.87, 1.80)],      # the bumper from above, at each step down
    [(0, 2.215), (.22, 2.198), (.40, 2.160), (.47, 2.135), (.60, 2.068), (.70, 1.995), (.76, 1.940), (.87, 1.80)], [(0, 2.20), (.22, 2.18), (.47, 2.115), (.60, 2.052), (.70, 1.980), (.76, 1.930), (.87, 1.795)], [(0, 2.185), (.22, 2.165), (.47, 2.10), (.60, 2.035), (.70, 1.965), (.76, 1.920), (.87, 1.785)])]
BACK = [curve(p) for p in ([(0, -2.215), (.30, -2.205), (.40, -2.180), (.47, -2.145), (.56, -2.095), (.65, -2.035), (.70, -1.965), (.75, -1.84), (.84, -1.69)], [(0, -2.285), (.20, -2.285), (.30, -2.268), (.40, -2.240), (.55, -2.180), (.65, -2.115), (.72, -2.03), (.80, -1.89), (.88, -1.74)],
    [(0, -2.309), (.20, -2.310), (.30, -2.295), (.386, -2.274), (.465, -2.248), (.552, -2.220), (.625, -2.190), (.68, -2.145), (.72, -2.085), (.764, -2.02), (.80, -1.93), (.88, -1.74)], [(0, -2.318), (.27, -2.312), (.42, -2.285), (.55, -2.24), (.65, -2.185), (.72, -2.09), (.785, -1.965), (.805, -1.91), (.88, -1.73)], [(0, -2.25), (.40, -2.225), (.55, -2.18), (.65, -2.12), (.72, -2.035), (.78, -1.93), (.80, -1.89), (.88, -1.71)])]
def btop(i, j):
    a = A[j]; x = XS[i] - (NOSE(a) * NW[i] if i < 6 else 0) + (TAIL(a) * TW[i - 13] if i >= 13 else 0); return x, LINES[j][1](x), a * HALF(x)
def bskirt(i, j, k):
    x, y, z = btop(i, j); I, J = len(XS) - 1, len(A) - 1
    if k == 0: return x, y, z
    if i == 0: z = z * [1, 1.03, 1.05, 1.06, 1.06, 1.055][k] + .012 * A[j] ** 6; return FACE[k - 1](z), [0, .475, .41, .33, .235, .165][k], z
    if i == I: z = z * [1, 1.02, 1.06, 1.075, 1.065, 1.05][k]; return BACK[k - 1](z), [0, .735, .665, .59, .42, .20][k], z
    return x, y + (LOW(x) - y) * DOWN[k], OUT[k - 1](x)

# ── cabin: the round 911 roof that runs on down to the tail ──
CX = [.165, .02, -.16, -.42, -.75, -1.08, -1.38, -1.64, -1.90]
CA = [0, .4, .75, 1]
CHALF = curve([(.165, .515), (.02, .515), (-.12, .508), (-.42, .515), (-.75, .52), (-1.08, .525), (-1.38, .51), (-1.64, .49), (-1.90, .44)])
CY = curve([(.165, 1.219), (.02, 1.272), (-.16, 1.300), (-.42, 1.284), (-.75, 1.231), (-1.08, 1.150), (-1.38, 1.054), (-1.64, .971), (-1.90, .897)])
EDGE = curve([(.165, .035), (.02, .050), (-.12, .055), (-.42, .058), (-.75, .060), (-1.08, .055), (-1.38, .045), (-1.64, .032), (-1.90, .010)])      # how far the roof falls towards its edge
ROUND = curve([(0, 0), (.4, .14), (.75, .53), (1, 1)])
BASEX, BASEY, BASEZ = curve([(0, .885), (.4, .80), (.75, .685), (1, .605)]), curve([(0, .862), (.4, .860), (.75, .856), (1, .852)]), curve([(0, 0), (.4, .39), (.75, .60), (1, .728)])      # foot of the windscreen, sunk behind the bonnet
SIDEB = curve([(.60, .728), (.4, .735), (0, .738), (-.4, .728), (-.8, .70), (-1.1, .665), (-1.4, .625), (-1.7, .57), (-2.1, .48)])
SIDEY = curve([(.60, .852), (.2, .866), (-.03, .872), (-.48, .888), (-.84, .905), (-1.08, .925), (-1.4, .925), (-1.7, .892), (-2.1, .83)])
def ctop(i, j): a = CA[j]; x = CX[i]; return x, CY(x) - ROUND(a) * EDGE(x), a * CHALF(x)
def cskirt(i, j, k):
    x, y, z = ctop(i, j); t = [0, .1, .4, .7, 1][k]; a = CA[j]; I = len(CX) - 1
    if i == I: return x - .05 * t, y + (.86 - y) * t, z
    if i == 0: bx, by, bz = BASEX(a), BASEY(a), BASEZ(a); b = .028 * a
    else: bx = x + (.60 - CX[0]) * max(0, 1 - i / 5); bz, by = SIDEB(bx), SIDEY(bx); b = curve([(.6, .032), (0, .034), (-.7, .026), (-1.0, .010), (-1.4, -.010), (-2, -.008)])(bx)
    s = np.sin(np.pi * t); n = np.array([(bx - x) * (i == 0), bz - z]); n = n / max(np.hypot(*n), 1e-6); return x + (bx - x) * t + n[0] * b * s * .6, y + (by - y) * t + b * s * .6, z + (bz - z) * t + n[1] * b * s

# ── outlines: side view (x, y), from above (x, z), from the front or back (z, y); a point given twice is a sharp corner ──
sharp = lambda *p: [q for q in p for _ in (0, 1)]
LAMP = np.array([(1.543, .797, .690), (1.550, .797, .660), (1.585, .791, .640), (1.615, .776, .616), (1.65, .759, .597), (1.679, .740, .584), (1.709, .720, .574), (1.735, .699, .571), (1.762, .679, .570), (1.786, .659, .572), (1.809, .640, .577), (1.831, .622, .587), (1.848, .603, .600), (1.860, .589, .619), (1.867, .578, .645), (1.866, .572, .675), (1.840, .569, .707), (1.818, .576, .738), (1.790, .587, .766), (1.761, .603, .787), (1.729, .620, .804), (1.701, .641, .815), (1.672, .662, .822), (1.643, .684, .822), (1.619, .707, .821), (1.595, .729, .814), (1.577, .752, .801), (1.563, .775, .780), (1.548, .790, .745)])      # rim of the right headlight
LC, LN = LAMP.mean(0), np.array([.600, .690, .405]); LN = unit(LN); LV = unit(np.cross(LN, [0, 1, 0])); LU = np.cross(LV, LN); LAMP2 = smooth_loop(np.c_[(LAMP - LC) @ LV, (LAMP - LC) @ LU], 3); LAMP2 = (np.roll(LAMP2, 1, 0) + 2 * LAMP2 + np.roll(LAMP2, -1, 0)) / 4      # its middle, the way it faces, across and up
def lamp(P): d = P[:, :3] - LC; return np.maximum(sdf(LAMP2, d @ LV, d @ LU), abs(d @ LN) - .16)
SHUT = curve([(.62, .735), (.80, .715), (.95, .675), (1.177, .630), (1.384, .582), (1.536, .544), (1.658, .514), (1.762, .487), (1.856, .459), (1.937, .433), (2.008, .410), (2.055, .392)])      # side of the bonnet
BONNET = smooth_loop([(2.125, 0), (2.122, .13), (2.113, .24), (2.099, .32), (2.080, .37), (2.050, .394)] + [(x, float(SHUT(x))) for x in (1.95, 1.80, 1.65, 1.45, 1.25, 1.05, .90, .76)] + sharp((.66, .72), (.66, -.1), (2.125, -.1)), 3)
WHITE = smooth_loop(sharp((.86, .556), (.94, .442), (1.063, .160), (1.227, .124), (1.395, .078), (1.47, .20), (1.60, .24), (1.60, .455), (1.555, .478), (1.474, .515)) + [(1.30, .553), (1.10, .566)], 3)      # the two white fields on the black bonnet
NOST = smooth_loop([(1.385, .092), (1.385, .092), (1.401, .150), (1.420, .177), (1.448, .184), (1.464, .203), (1.482, .213), (1.557, .216), (1.557, .216), (1.560, .306), (1.565, .366), (1.580, .386), (1.605, .390), (1.704, .375), (1.815, .361), (1.848, .348), (1.865, .320), (1.873, .243), (1.878, .166), (1.881, .108), (1.868, .087), (1.840, .085), (1.70, .088), (1.55, .090)], 4)
MESH = smooth_loop(sharp((1.606, .222), (1.606, .374), (1.788, .354), (1.788, .222)), 3)
LOUV = smooth_loop([(1.004, .830, .790), (1.004, .830, .790), (1.065, .836, .765), (1.186, .834, .769), (1.252, .826, .788), (1.309, .811, .813), (1.354, .771, .866), (1.375, .736, .894), (1.368, .722, .905), (1.325, .728, .909), (1.252, .737, .908), (1.175, .737, .908), (1.117, .727, .909), (1.058, .705, .911), (.999, .674, .914), (.934, .634, .915), (.934, .634, .915), (.939, .661, .912), (.990, .702, .905), (1.044, .733, .893), (1.096, .756, .881), (1.135, .769, .871), (1.130, .782, .858), (1.093, .800, .826)], 3)
VC, VN = np.array([1.17, .775, .85]), unit(np.array([0, .62, .78])); VU = np.cross([1, 0, 0], VN) * -1; LOUV2 = np.c_[LOUV[:, 0], (LOUV - VC) @ VU]
def louvre(P): d = P[:, :3] - VC; return np.maximum(sdf(LOUV2, P[:, 0], d @ VU), abs(d @ VN) - .10)
CHIN = smooth_loop([(0, .365), (.10, .364), (.20, .360), (.30, .359), (.38, .364), (.45, .374), (.469, .388), (.469, .388), (.58, .399), (.690, .413), (.703, .409), (.712, .39), (.728, .342), (.739, .294), (.750, .246), (.760, .195), (.766, .165), (.785, .08), (.785, .08), (-.1, .08), (-.1, .08), (-.1, .365)], 4)      # black lower nose, up to a slit at each end
SLIT = smooth_loop(sharp((.474, .3835), (.58, .3945), (.688, .4085), (.696, .392), (.58, .377), (.474, .3655)), 3)
MOUTH = smooth_loop([(0, .333), (.30, .332), (.40, .334), (.455, .325), (.470, .295), (.460, .235), (.428, .194), (.35, .184), (0, .182), (-.2, .182), (-.2, .333)], 5)
LEDGE = curve([(-.08, .670), (.13, .661), (.316, .651), (.502, .636), (.716, .618), (.98, .604)])      # crease along the door, under which the side falls inwards
DENT = curve([(-.08, 0), (.10, .003), (.3, .012), (.6, .030), (.75, .045), (1.0, .055)])
FLARE, DENTR = curve([(-2.10, .672), (-2.03, .666), (-1.80, .640), (-1.62, .624), (-1.50, .618)]), curve([(-2.10, 0), (-2.0, .004), (-1.85, .016), (-1.70, .030), (-1.5, .034)])      # and the same under the rear wing
WELL = smooth_loop(sharp((.722, .616), (1.03, .602), (1.03, .08), (.585, .08), (.633, .281), (.661, .349), (.700, .520)), 3)      # vent behind the front wheel
FLAP = smooth_loop(sharp((1.50, .503), (1.567, .503), (1.675, .499)) + [(1.700, .42), (1.735, .30)] + sharp((1.776, .165), (1.79, .08), (1.50, .08)), 3)
HEEL = smooth_loop(sharp((-1.50, .552), (-1.59, .555), (-1.679, .567)) + [(-1.700, .525), (-1.743, .409), (-1.772, .291)] + sharp((-1.80, .08), (-1.50, .08)), 3)
GAP = smooth_loop(sharp((-1.50, .616), (-1.62, .622), (-1.755, .632), (-1.742, .575), (-1.704, .540), (-1.683, .572), (-1.59, .560), (-1.50, .557)), 3)
DUCT = smooth_loop([(-.938, .800), (-.920, .818), (-.882, .822), (-.834, .800), (-.800, .762), (-.765, .690), (-.728, .604), (-.707, .570), (-.716, .558), (-.752, .575), (-.812, .638), (-.900, .745)], 4)
DOORF = curve([(.18, .672), (.242, .690), (.373, .706), (.514, .718), (.618, .721), (.665, .715), (.74, .693), (.811, .647), (.85, .598), (.90, .56)])
DOORR = smooth_loop([(-.480, .92), (-.500, .884), (-.545, .850), (-.568, .794), (-.572, .747), (-.561, .661), (-.525, .566), (-.480, .484), (-.444, .407), (-.398, .349), (-.328, .300), (-.258, .277), (-.116, .262), (.20, .255), (.45, .250), (.75, .244)], 4, False)
HANDLE = smooth_loop([(-.495, .706), (-.470, .682), (-.36, .674), (-.27, .678), (-.242, .690), (-.262, .710), (-.34, .728), (-.45, .730)], 4)
STRIPE = lambda x: .3375 - .018 * x                               # middle of the door stripe
TAILL = smooth_loop([(0, .812), (.25, .813), (.38, .812), (.45, .810), (.51, .804), (.565, .800), (.614, .797), (.654, .792), (.694, .788), (.723, .782), (.762, .777), (.813, .771), (.813, .771), (.800, .745), (.775, .722), (.743, .706), (.700, .708), (.646, .712), (.575, .712), (.493, .714), (.455, .726), (.440, .746), (.425, .748), (.30, .747), (0, .747), (0, .747), (-.2, .747), (-.2, .747), (-.2, .812), (-.2, .812)], 4)
BUMP = smooth_loop([(0, .594), (.20, .596), (.30, .591), (.386, .585), (.465, .580), (.552, .580), (.625, .578), (.68, .573), (.722, .562), (.760, .540), (.786, .48), (.796, .39), (.803, .300), (.803, .300), (.87, .293), (.99, .285), (.99, .285), (.99, .05), (.99, .05), (-.2, .05), (-.2, .05), (-.2, .594), (-.2, .594)], 4)      # black lower tail
DIFF = smooth_loop([(0, .386), (.30, .386), (.42, .386), (.52, .384), (.590, .372), (.640, .340), (.672, .300), (.700, .258), (.735, .214), (.80, .186), (.84, .160), (.90, .140), (.90, .05), (.90, .05), (-.2, .05), (-.2, .05), (-.2, .386), (-.2, .386)], 4)
REAR_GLASS = smooth_loop([(-1.950, 0), (-1.948, .12), (-1.935, .24), (-1.910, .345), (-1.880, .400), (-1.845, .430), (-1.805, .441), (-1.68, .447), (-1.45, .450), (-1.22, .462), (-1.05, .468), (-.935, .463), (-.868, .452), (-.843, .425), (-.834, .36), (-.838, .23), (-.845, 0), (-.845, 0), (-.845, -.2), (-.845, -.2), (-1.95, -.2), (-1.95, -.2)], 4)      # rear window and engine grille in one black field
GRILLE = lambda z: -1.565 - .25 * np.asarray(z) ** 2               # where the glass ends and the grille begins
DLO = smooth_loop([(-1.197, .978), (-1.190, .998), (-1.160, 1.022), (-1.10, 1.052), (-1.02, 1.085), (-.95, 1.112), (-.80, 1.150), (-.63, 1.180), (-.40, 1.198), (-.20, 1.200), (-.118, 1.188), (.009, 1.163), (.127, 1.122), (.236, 1.063), (.339, .994), (.441, .927), (.552, .854), (.552, .854), (.43, .859), (.20, .866), (-.03, .872), (-.26, .880), (-.49, .889), (-.72, .899), (-.84, .905), (-.96, .915), (-1.08, .928), (-1.16, .947)], 4)      # side window with its black frame
PILLAR = curve([(.12, .505), (.150, .528), (.20, .573), (.28, .610), (.35, .635), (.43, .657), (.53, .684), (.61, .711), (.70, .74)])      # edge of the windscreen
SCREEN = curve([(0, .885), (.39, .80), (.60, .685), (.728, .605)])   # its foot
SEAM = curve([(.14, .524), (.056, .514), (-.05, .510), (-.15, .503), (-.216, .490), (-.361, .464), (-.531, .446), (-.682, .432), (-.844, .421)])      # edge of the black roof

def line(m, g, where, size, only):                                 # a shut line 4 mm wide, refining only the skin where it runs
    band(m, lambda P: np.where(where(P), g(P), 1), .0022, "dark", where, size, only)

def bodywork():
    b = shell(*cage(len(XS) - 1, len(A) - 1, 5, btop, bskirt), 2, "paint"); clean = Mesh(b.P, b.N, b.T, b.S, b.U); fade = lambda y, lo, hi: np.clip((y - lo) / (hi - lo), 0, 1)
    for edge, deep, wide, x0, x1, top_ in ((LEDGE, DENT, curve([(-.08, .110), (.3, .095), (.6, .090), (1.0, .095)]), -.08, 1.12, .42), (FLARE, DENTR, curve([(-2.10, .070), (-1.85, .070), (-1.5, .075)]), -2.10, -1.34, .45)):      # creases: the side folds inwards under them, softly where they start, and lit halfway to the smooth side so that white stays white
        b.refine(lambda P: np.maximum.reduce([abs(P[:, 1] - edge(P[:, 0]) + wide(P[:, 0]) / 2), .55 - P[:, 2], x0 - P[:, 0], P[:, 0] - x1]), .024, 2.5, 5); x, y, z = b.P.T; t = np.clip((edge(x) - y) / wide(x), 0, 1); d = np.where((z > .55) & (x > x0) & (x < x1), deep(x) * t * t * (3 - 2 * t) * fade(y, .20, top_), 0); b.P[:, 2] -= d; n = b.normals(); b.N[d > 0] = unit(.35 * n + .65 * b.N)[d > 0]
    FLANK[:] = [Mesh(b.P, b.N, b.T, b.S, b.U)]
    b.cut(lambda P: np.maximum.reduce([sdf(BONNET, P[:, 0], P[:, 2]), -sdf(WHITE, P[:, 0], P[:, 2]), .53 - P[:, 1]]), "carbon", size=.018)
    b.cut(lambda P: np.maximum.reduce([abs(P[:, 1] - STRIPE(P[:, 0])) - .046, .6 - P[:, 2], abs(P[:, 0]) - 1.0]), "black", ["paint"], size=.05)      # door stripe
    b.cut(lambda P: np.maximum.reduce([abs(P[:, 1] - .268 - .22 * (P[:, 0] - 1.94)) - .043, .60 - P[:, 2], 1.5 - P[:, 0]]), "black", ["paint"], size=.05)      # and its start on the nose
    h = b.cut(front(CHIN, 1.75), "chin", size=.022); b.cut(front(CHIN, 1.75), "chin")
    h = b.cut(side(WELL), "x", size=.03); b.pocket(h, move(0, 0, -.075), "black", "dark")
    h = b.cut(back(BUMP, -1.55), "black", size=.028)
    h = b.cut(side(GAP), "x", size=.03); b.pocket(h, move(0, 0, -.06), "black", "dark")
    b.cut(lambda P: np.maximum.reduce([abs(P[:, 1] - .430) - .043, .60 - P[:, 2], P[:, 0] + 1.6]), "black", ["paint"], size=.05)      # and its end behind the rear wheel
    arches(b, ARCHES)
    for o, d in ((FLAP, .012), (HEEL, .034)): h = b.cut(side(o), "x", size=.03); b.pocket(h, move(0, 0, d), "carbon", "carbon")
    h = b.cut(lamp, "lampbox", size=.014); cover = b.take(h); cover.S[:] = "cover"; b.pocket(h, lambda P, N: 0 * N - LN * .062, "black", "housing")
    h = b.cut(front(MOUTH, 1.8), "x", size=.025); b.pocket(h, move(-.13, 0, 0), "black", "mesh"); h = b.cut(front(SLIT, 1.8), "x", size=.018); b.pocket(h, move(-.030, 0, -.004), "black", "dark")
    b.pocket(b.S == "chin", lambda P, N: np.array([-.034, 0, -.012]) * (np.clip((P[:, 2] - .45) / .12, 0, 1) * np.clip((P[:, 1] - .15) / .05, 0, 1))[:, None], "black", "black")
    chute = lambda P: np.minimum(np.minimum((1.882 - P[:, 0]) / .10, 1), .12 + .88 * np.clip((P[:, 2] - .115) / .11, 0, 1) ** 1.6)      # outlets in the bonnet: a ramp down to the mesh
    h = b.cut(above(NOST), "x", size=.012); b.pocket(h, lambda P, N: np.c_[0 * P[:, 0], -.062 * np.clip(chute(P), .16, 1), 0 * P[:, 0]], "black", "nost", soft=True); b.cut(above(MESH), "mesh", ["nost"], size=.022); b.S[b.S == "nost"] = "carbon"
    h = b.cut(louvre, "x", size=.018); b.pocket(h, lambda P, N: 0 * N - .020 * VN, "black", "dark")
    rolled(b, side(DUCT), move(-.035, 0, -.075), "black", "dark", roll=.013, drop=(0, 0, -.007))
    h = b.cut(back(TAILL, -1.55), "x", size=.02); lens = b.take(h & (b.mid()[:, 2] > .42)); lens.S[:] = "cover"; cover.add(lens); b.pocket(h, lambda P, N: -N * .022, "black", "black")
    h = b.cut(back(DIFF, -1.95), "x", size=.028); b.pocket(h, move(.16, .01, 0), "black", "dark")
    b.cut(above(REAR_GLASS), "black", size=.03); skin = ["paint", "carbon", "black"]      # then the shut lines
    bonnet = lambda P: sdf(BONNET, P[:, 0], P[:, 2]); band(b, lambda P: np.where((P[:, 1] > .53) & (P[:, 0] > .70), bonnet(P), 1), .0028, "dark", lambda P: (P[:, 1] > .53) & (P[:, 0] > .70), .018, skin)
    line(b, lambda P: P[:, 1] - curve([(.39, .5505), (.411, .551), (.512, .548), (.591, .549), (.672, .553), (.756, .557), (.80, .559), (.88, .552), (.95, .545)])(P[:, 2]), lambda P: (P[:, 0] > 1.52) & (P[:, 2] > .385), .03, ["paint"])      # over the bumper
    line(b, lambda P: P[:, 0] - DOORF(P[:, 1]), lambda P: (P[:, 2] > .55) & (P[:, 1] > .60) & (abs(P[:, 0] - .65) < .12), .04, skin)
    rear = lambda P: sdf(np.vstack([DOORR, [(.75, .92)]]), P[:, 0], P[:, 1]); line(b, rear, lambda P: (P[:, 2] > .55) & (P[:, 0] < .66) & (P[:, 1] < .885), .035, skin)
    lid = curve([(-1.90, .715), (-1.872, .686), (-1.840, .632), (-1.818, .575), (-1.804, .50), (-1.790, .401)]); line(b, lambda P: (P[:, 2] - lid(P[:, 0])) / np.hypot(1, (lid(P[:, 0] + .002) - lid(P[:, 0] - .002)) / .004), lambda P: (P[:, 0] < -1.79) & (P[:, 1] > .77) & (P[:, 0] > -1.90) & (P[:, 2] > .41), .02, skin)      # tail lid
    line(b, lambda P: P[:, 1] - curve([(-1.65, .771), (-1.48, .762), (-1.39, .752), (-1.33, .728)])(P[:, 0]), lambda P: (P[:, 2] > .7) & (P[:, 0] > -1.65) & (P[:, 0] < -1.30), .035, skin)
    line(b, lambda P: np.hypot(P[:, 0] - .921, (P[:, 1] - .764) * 1.0 / .86) - .088, lambda P: (P[:, 2] > .6) & (abs(P[:, 0] - .92) < .12) & (P[:, 1] > .62), .03, ["paint"])      # fuel flap
    h = b.cut(side(HANDLE), size=.02); b.pocket(h, move(0, 0, .008), "inner", "inner"); line(b, side(HANDLE), lambda P: (P[:, 2] > .6) & (abs(P[:, 0] + .37) < .16) & (abs(P[:, 1] - .70) < .05), .02, skin)
    h = b.cut(lambda P: np.maximum.reduce([P[:, 2] - PILLAR(np.minimum(P[:, 0], .66)) - .012, SCREEN(P[:, 2]) - .06 - P[:, 0], P[:, 0] - COWL(P[:, 2]), .80 - P[:, 1]]), "x", size=.016); b.pocket(h, move(0, -.030, 0), "black", "black")      # the well at the foot of the glass
    c = b.mid(); b.drop((c[:, 0] > -1.50) & (c[:, 0] < SCREEN(c[:, 2]) - .05) & (c[:, 2] < np.where(c[:, 0] < -1.0, REARZ(c[:, 0]), SIDEB(c[:, 0]) - .05)) & (c[:, 1] > .55) & (c[:, 1] < 1))      # open under the glass
    return b.clean(), cover, clean
FLANK = []                                                         # the sides as they are after the dents, for the lettering
COWL = curve([(0, 1.055), (.20, 1.030), (.35, 1.000), (.445, .950), (.493, .917), (.545, .870), (.60, .800), (.655, .750), (.722, .646), (.80, .60)])      # rear edge of the bonnet
REARZ = curve([(-1.5, .40), (-1.2, .50), (-1.0, .62)])

def canopy():
    c = shell(*cage(len(CX) - 1, len(CA) - 1, 4, ctop, cskirt), 2, "paint"); x, y, z = c.P.T; k = (x < -.95) & (y > .90) & (abs(z - .50) < .07); c.N[k, 1] = np.maximum(c.N[k, 1], .45); c.N = unit(c.N); smooth = Mesh(c.P, c.N, c.T, c.S, c.U); gone = lambda P: np.minimum(P[:, 2] / .55, 1) ** 2; header = lambda P: .168 - .020 * gone(P)
    c.cut(lambda P: np.maximum.reduce([P[:, 2] - SEAM(P[:, 0]), -.90 - P[:, 0], P[:, 0] - .20, .95 - P[:, 1]]), "carbon", size=.045)      # black roof
    c.cut(lambda P: np.maximum(P[:, 2] - PILLAR(P[:, 0]), header(P) - P[:, 0]), "glass", size=.03)
    c.cut(lambda P: np.maximum(sdf(DLO, P[:, 0], P[:, 1]), .40 - P[:, 2]), "glass", size=.025)
    field = lambda P: np.maximum(sdf(REAR_GLASS, P[:, 0], P[:, 2]), .80 - P[:, 1]); c.cut(field, "glass", size=.03); c.cut(lambda P: np.maximum(field(P), P[:, 0] - GRILLE(P[:, 2])), "black", size=.03)
    c.cut(lambda P: np.maximum.reduce([P[:, 2] - PILLAR(P[:, 0]) + .026, header(P) + .055 - P[:, 0], P[:, 0] - SCREEN(P[:, 2]) + .055]), "window", size=.03)      # clear, inside a black border
    c.cut(lambda P: np.maximum(sdf(DLO, P[:, 0], P[:, 1]) + .024, .40 - P[:, 2]), "window", size=.025)
    c.cut(lambda P: np.maximum(field(P) + .035, GRILLE(P[:, 2]) + .03 - P[:, 0]), "window", size=.03)
    pil = lambda P: P[:, 0] + .492 + .285 * (P[:, 1] - .890); band(c, pil, .010, "glass", lambda P: (P[:, 2] > .40) & (P[:, 1] > .80) & (abs(P[:, 0] + .53) < .12), .03, ["window"])
    LINING[:] = [lining(c, lambda p: p[:, 0] > -1.25)]
    return c.clean(), smooth

# ── cabin, seen through the glass of the player's car: tub, dash, two racing shells, a simple cage; the driver and the wheel on the left ──
LINING = []
HX, HY, HZ = -.20, .085, .365                                     # where the seats stand, compared with the kit's
def cabin(top):
    m = Mesh()
    for q in LINING: m.add(q)
    rim = path((.835, 0), (.80, .30), (.70, .52), (.62, .665), (.45, .675), (.0, .685), (-.4, .675), (-.8, .645), (-1.10, .56), (-1.40, .42), n=4)
    m.add(tub(rim, lambda x: float(SIDEY(x)) - (.045 if x > .55 else -.005)))
    m.add(facing(grid([[(x, float(SIDEY(x)) + dy, float(SIDEB(x)) - dz) for dy, dz in ((-.03, .085), (.004, .008))] for x in (.60, .50, .38, .2, 0, -.2, -.4, -.6, -.8, -.95, -1.08)], "trim"), (.4, 2, 0)))      # sill under the side window
    m.add(facing(grid([[(.80, .17, z), (.1, .17, z), (-.62, .17, z)] for z in (0, .35, .66)], "dark"), (.4, 2, 0)))
    m.add(facing(grid([[(-.62, .17, z), (-.66, .50, z), (-.80, .74, z), (-1.05, .84, z * .93), (-1.30, .90, z * .74), (-1.52, min(.955, float(top(-1.52, z * .62)) - .03), z * .62)] for z in (0, .2, .4, .58, .655)], "trim"), (0, 3, 0)))      # shelf behind the seats
    m.add(dash(SCREEN, (0, .10, .20, .30, .40, .50, .58, .645), x=.50, y=.835)); m.add(box((-.45, .17, 0), (.47, .46, .10), "dash")); m.add(box((.40, .66, 0), (.415, .77, .12), "glass"))
    m.add(seat(HX, HY, HZ, harness="edge"))
    low = lambda pts: [(x, min(y, float(top(x, z)) - .040), z) for x, y, z in pts]
    m.add(tube(low(path((-.60, .20, .60), (-.60, .72, .60), (-.60, .98, .555), (-.60, 1.16, .44), (-.60, 1.20, .25), (-.60, 1.21, 0))), .020, "cage", 10))      # roll-over bar and its stays
    m.add(tube([(-.60, 1.13, .46), (-.60, .42, 0)], .016, "cage", 8)); m.add(tube(low([(-.61, 1.12, .47), (-.90, 1.02, .47), (-1.22, .87, .46)]), .016, "cage", 8)); m.add(tube([(-.60, .74, .59), (-.60, .74, 0)], .014, "cage", 8))
    one = driver(HX, HY, -HZ, band="caliper").add(wiper(top, path((.862, .03), (.820, -.10), (.765, -.24), n=4), path((.838, .06), (.790, -.17), (.690, -.42), n=4))).add(wiper(top, path((.835, .36), (.835, .24), (.815, .12), n=4), path((.735, .50), (.790, .30), (.812, .06), n=4)))
    return m, one

# ── parts bolted on ──
def extras(clean, roof):
    ray = finder(clean, roof); body = finder(clean); top = lambda x, z: ray((x, 3, max(z, .002)), (0, -1, 0))[1]; out = lambda x, y: body((x, y, 3), (0, 0, -1))[2]; fx = lambda y, z: np.array(body((4, y, max(z, .002)), (-1, 0, 0))); rx = lambda y, z: np.array(body((-4, y, max(z, .002)), (1, 0, 0))); m, fine, one = Mesh(), Mesh(), Mesh()
    # front lip, one round blade from wheel to wheel, and the floor
    lip = path((2.236, 0), (2.232, .10), (2.222, .20), (2.207, .30), (2.188, .40), (2.150, .50), (2.098, .60), (2.047, .68), (1.996, .75), (1.940, .82), (1.873, .88), (1.79, .918), (1.66, .940), (1.56, .945), n=3); d = np.gradient(lip, axis=0); inn = unit(np.c_[-d[:, 1], d[:, 0]]); inn = np.where((inn @ [1, 0])[:, None] > 0, -inn, inn)
    m.add(facing(grid([[(x + a * t, y, max(z + b * t, 0)) for t, y in ((.15, .170), (.035, .167), (.008, .161), (0, .148), (.006, .134), (.03, .127), (.13, .125))] for (x, z), (a, b) in zip(lip, inn)], "black"), (3.2, .3, 1.2)))
    m.add(prism([(2.10, 0), (2.02, .5), (1.80, .70), (1.68, .58), (.80, .58), (.72, .80), (-.80, .80), (-.84, .56), (-1.68, .56), (-1.72, .70), (-1.88, .66), (-1.98, 0)], lambda u, v, w: (u, .118 + w, v), "dark", .008))
    # inside the nose: two thin posts before the mesh, a bright day light in each slit
    a, c = fx(.20, .148)[0], fx(.32, .148)[0]; m.add(outward(prism([(a - .125, .175), (a - .095, .175), (c - .095, .335), (c - .125, .335)], lambda u, v, w: (u, v, .148 + w), "black", .004)))
    row = [fx(y, z) - [.016, 0, .002] for z, y in ((.490, .3755), (.55, .3825), (.61, .3905), (.668, .398))]; fine.add(tube(row, .0045, "lamp", 6)); m.add(tube([p - [.006, 0, 0] for p in row], .008, "steel2", 6))
    # vanes over the outlets in the bonnet
    for x0, k in ((1.505, .8), (1.60, 1), (1.695, .95)): a = path((x0, .195), (x0 + .035, .235), (x0 + .085, .285 + .01 * k), n=4); hi = np.array([(x, top(x, z) - .003 - .020 * t, z) for (x, z), t in zip(a, np.linspace(0, 1, len(a)))]); m.add(blade(hi, hi + [.030, -.034, -.004], .007, "carbon"))
    m.add(tube([(float(COWL(z)) + .004, top(float(COWL(z)) + .012, z) + .0045, z) for z in np.linspace(0, .34, 12)], .0045, "black", 5))      # rubber seal along the rear edge of the bonnet
    # louvres on the front wings: two black blades, flush in front, standing proud behind
    def skin(x, u): p = VC + VU * u + [x - VC[0], 0, 0]; q = body(tuple(p + VN), tuple(-VN)); return np.array(q)
    across = lambda x, y, z: float((np.array([x, y, z]) - VC) @ VU)
    for front_, back_, lift in ((((1.300, .809, .815), (1.352, .768, .868), (1.366, .728, .902)), ((1.180, .833, .772), (1.232, .792, .855), (1.243, .748, .897)), .016), (((1.215, .829, .782), (1.262, .780, .866), (1.258, .742, .900)), ((1.066, .834, .768), (1.128, .784, .858), (1.095, .728, .902)), .016)):
        F, B = (path(*[(p[0], across(*p)) for p in e], n=4) for e in (front_, back_)); rows = []
        for t in np.linspace(0, 1, 6): rows.append([skin(x, u) + VN * (-.003 + lift * t ** 1.3) for x, u in F + (B - F) * t])
        tip = [p - VN * .008 for p in rows[-1]]; m.add(facing(grid(rows + [tip], "carbon"), VC + 5 * VN)); m.add(facing(grid([tip, [p - VN * .022 + [.02, 0, 0] for p in tip]], "dark"), VC - [5, 0, 0]))
    # behind the front wheel: an upright blade away from the body, with slats in the gap above it
    o = path((.866, .523), (.775, .525), (.752, .480), (.728, .405), (.700, .300), (.676, .190), (.665, .118), n=3); fr = path((.866, .523), (.866, .500), (.862, .44), (.858, .36), (.855, .27), (.853, .19), (.852, .118), n=3); zz = lambda y: .912 - .014 * ((y - .30) / .22) ** 2
    m.add(outward(flat(grid([[(*o[i], zz(o[i][1]) - .018), (*o[i], zz(o[i][1]) - .004), (o[i][0] + .012, o[i][1], zz(o[i][1])), (*fr[i], zz(fr[i][1])), (*fr[i], zz(fr[i][1]) - .018)] for i in range(len(o))], "carbon", closed=True, caps=True))))
    for y in (.555, .582): m.add(box((.74, y - .004, .80), (.90, y + .004, .885), "black"))
    # side skirt: a black strip under the white sill, standing out a little
    xs = np.array([-.835, -.78, -.6, -.3, 0, .3, .55, .70]); low = curve([(-.85, .137), (-.07, .128), (.70, .112)])
    m.add(facing(grid([[(x, y, float(OUT[4](x)) + dz) for y, dz in ((.200, -.045), (float(LOW(x)) - .002, -.004), (.162, .008), (float(low(x)) + .010, .014), (float(low(x)), .006), (float(low(x)) + .002, -.16))] for x in xs], "black"), (0, .1, 4)))
    # tail: the black bumper kicks out to its lower edge: level across the middle, round and down to a foot at each corner, then forwards along the side. A small flat wing grows out of the foot
    e = path((-2.342, .404, 0), (-2.342, .405, .15), (-2.341, .406, .30), (-2.337, .407, .41), (-2.321, .406, .50), (-2.300, .398, .56), (-2.276, .383, .60), (-2.239, .350, .64), (-2.200, .311, .67), (-2.161, .269, .70), (-2.137, .245, .720), (-2.100, .224, .741), (-2.045, .211, .770), (-1.95, .190, .808), (-1.85, .165, .838), (-1.74, .148, .860), (-1.614, .136, .873), n=3)
    t = unit(np.gradient(e, axis=0) * [1, 0, 1]); nn = np.c_[-t[:, 2], 0 * t[:, 0], t[:, 0]]; rows = []; high = curve([(0, .046), (.45, .046), (.56, .055), (.62, .080), (.67, .120), (.70, .155), (.741, .170), (.77, .160), (.808, .125), (.838, .115), (.873, .105)]); k = np.array([0, 1, 0]); near = curve([(.60, 1), (.72, 0)])
    for q, n in zip(e, nn):
        h = q[1] + float(high(q[2])); s = np.array(body(tuple(q * [1, 0, 1] + [0, h, 0] + n * .4), tuple(-n))); c = .010 * float(np.clip(near(q[2]), 0, 1)); rows.append([s - n * .012 + k * .006, *(s * (1 - a) + q * a + (n * .35 - k) * c * np.sin(np.pi * a) * 1.2 for a in (.12, .3, .5, .7, .9)), q + k * .003, q - k * .003 - n * .002, q - n * .020 - k * .004, q - n * .090 + k * .008, q - n * .120 + k * (.10 if q[2] > .62 else .02)])
    m.add(facing(grid(rows, "black"), (-4, 1.2, 1.6)))
    w_ = path((-2.090, .262, .728), (-2.074, .267, .752), (-2.050, .266, .785), (-2.005, .261, .824), (-1.940, .250, .853), (-1.866, .238, .874), (-1.785, .227, .893), (-1.72, .214, .905), (-1.665, .205, .908), n=3); t = unit(np.gradient(w_, axis=0) * [1, 0, 1]); nn = np.c_[-t[:, 2], 0 * t[:, 0], t[:, 0]]; far_ = np.clip(np.linspace(0, 3.2, len(w_)), .25, 1)
    m.add(outward(grid([[q - n * .085 * f + k * .022 * f, q - n * .04 * f + k * .010 * f, q - n * .006 + k * .001, q - k * .004, q - n * .006 - k * .009, q - n * .085 * f - k * .012] for q, n, f in zip(w_, nn, far_)], "black", closed=True, caps=True)))
    far_ = curve([(0, -2.24), (.45, -2.22), (.56, -2.12), (.67, -1.98)]); m.add(grid([[(max(x, float(far_(z))), y + .03 * (z / .67) ** 4, z) for z in (0, .3, .45, .56, .67)] for x, y in ((-1.62, .125), (-1.85, .165), (-2.06, .235), (-2.20, .315), (-2.235, .365))], "dark"))
    for z, k in ((.155, 1), (.310, 1), (.470, .96)): m.add(outward(prism(path((-1.80, .150), (-2.02, .150), (-2.13, .172), (-2.205, .225), (-2.262, .310), (-2.268, .375 * k), (-2.05, .30), n=3), lambda u, v, w: (u, v, z + w), "black", .008)))
    m.add(outward(prism([(0, .362), (.112, .362), (.122, .352), (.124, .262), (.114, .250), (0, .250)], lambda u, v, w: (-2.262 + w, v, u), "black", .16)))      # the square block round the pipes
    pipe = lambda x, r: [(x, .308 + r * np.cos(t), .0605 + r * np.sin(t)) for t in np.linspace(0, 2 * np.pi, 26, endpoint=False)]
    g = grid([pipe(-2.20, .046), pipe(-2.292, .046), pipe(-2.295, .0445), pipe(-2.292, .0425), pipe(-2.264, .0415)], "pipe", closed=True); g = g if (g.N[26:52, 1] * (g.P[26:52, 1] - .308)).sum() > 0 else Mesh(g.P, -g.N, g.T[:, ::-1], g.S); m.add(g); m.add(facing(grid([pipe(-2.2645, .0425), pipe(-2.2645, .001)], "dark", closed=True), (-5, .3, .06)))
    # wheel wells
    for x, y, R in ARCHES:
        R += .010; a = np.linspace(-.15, np.pi + .15, 30); arc = [(x + R * np.cos(t), y + R * np.sin(t)) for t in a]; arc = [(arc[0][0], .165)] + arc + [(arc[-1][0], .165)]
        m.add(grid([[(u, v, min(.90, float(OUT[1](u)) - .040) - (.05 if v < .55 and x > 0 and u < x else 0) if k else .56) for u, v in arc] for k in (1, 0)], "dark")); m.add(grid([[(x, y * .5, .56) for _ in arc], [(u, v, .56) for u, v in arc]], "dark"))
    # mirrors: a black pod on a black foot on the door
    pod = [[(px + dx * c, py + ry * s * (1 if s > 0 else .8) - .012 * c, pz + rz * c) for c, s in ((np.cos(t), np.sin(t)) for t in np.linspace(0, 2 * np.pi, 22, endpoint=False))] for px, py, pz, ry, rz, dx in ((.492, .912, .895, .004, .010, 0), (.482, .915, .892, .020, .042, -.004), (.452, .922, .888, .037, .066, -.010), (.405, .931, .884, .049, .080, -.014), (.345, .940, .882, .054, .086, -.012), (.285, .945, .881, .054, .086, -.006), (.252, .946, .881, .050, .082, 0), (.247, .946, .881, .044, .076, 0))]
    m.add(outward(grid(pod, "mirror", closed=True, caps=True))); fine.add(outward(grid([[(.2435, .946 + .040 * r * np.sin(t), .881 + .071 * r * np.cos(t)) for t in np.linspace(0, 2 * np.pi, 22, endpoint=False)] for r in (1, .02)], "steel", closed=True)))
    m.add(outward(tube(path((.40, .835, .725), (.395, .862, .760), (.385, .888, .800), (.375, .905, .845)), [.050, .046, .044, .042, .040, .038, .036, .034, .033, .032, .030, .030, .030, .030, .030, .030][:16], "mirror", 12, 1)))
    # rear wing: a deep main plane, a steep flap, tall side plates, two swan necks that reach over its front edge
    foil = [(0, .000), (.010, .011), (.05, .017), (.14, .017), (.24, .019), (.305, .022), (.305, .017), (.24, .002), (.17, -.009), (.08, -.013), (.02, -.009)]; zs = (0, .2, .4, .6, .75, .838)
    rise = curve([(0, 0), (.72, 0), (.79, .35), (.838, .95)])      # its underside curves up into the side plates
    m.add(outward(grid([[(-1.842 - u, 1.203 + v + max(0, .017 - v) * float(rise(z)) * min(1, u / .05), z) for u, v in foil] for z in (0, .2, .4, .6, .72, .76, .79, .81, .826, .838)], "carbon", closed=True)))
    flap = [(0, .000), (.004, .008), (.025, .017), (.06, .028), (.10, .042), (.135, .056), (.160, .066), (.162, .061), (.14, .046), (.10, .024), (.06, .006), (.025, -.003), (.006, -.004)]      # set high enough for light to show through the slot
    m.add(outward(grid([[(-2.072 - u, 1.2550 + v * 1.00, z) for u, v in flap] for z in (0, .2, .4, .6, .75, .826)], "carbon", closed=True)))
    for x in (-1.965, -2.045): m.add(box((x - .009, 1.216, .280), (x + .009, 1.292, .292), "carbon"))
    plate_z = lambda v: .834 + .004 * np.clip((1.24 - v) / .10, 0, 1) - .014 * np.clip((v - 1.245) / .07, 0, 1) ** 1.5
    plate = path((-2.236, 1.321), (-2.240, 1.311), (-2.238, 1.285), (-2.222, 1.258), (-2.138, 1.200), (-2.050, 1.155), (-2.015, 1.146), (-1.765, 1.134), (-1.758, 1.140), (-1.793, 1.212), (-1.828, 1.278), (-1.850, 1.296), (-1.900, 1.304), (-2.10, 1.318), n=3); m.add(outward(prism(plate, lambda u, v, w: (u, v, plate_z(v) + w), "paint", .014)))
    neck = path((-1.640, .930), (-1.672, .985), (-1.697, 1.029), (-1.736, 1.104), (-1.771, 1.174), (-1.795, 1.228), (-1.820, 1.271), (-1.856, 1.296), (-1.900, 1.307), (-1.985, 1.317), (-2.075, 1.322), (-2.085, 1.310), (-2.060, 1.290), (-1.990, 1.262), (-1.925, 1.250), (-1.880, 1.236), (-1.866, 1.200), (-1.846, 1.140), (-1.822, 1.070), (-1.800, 1.005), (-1.775, .920), n=3); m.add(outward(prism(neck, lambda u, v, w: (u, v, .286 + w), "carbon", .032)))
    m.add(outward(prism([(-1.790, 1.194), (-1.840, 1.194), (-1.885, .870), (-1.838, .870)], lambda u, v, w: (u, v, .290 + w), "carbon", .024)))
    # ducktail: the lid rises from the engine grille to a sharp lip, straight across the car with short round ends; under it a hollow face falls to the shelf over the light bar
    lipx, lipy, footx, front_ = curve([(0, -2.186), (.20, -2.182), (.30, -2.174), (.36, -2.165), (.42, -2.146), (.464, -2.106)]), curve([(0, .930), (.20, .926), (.30, .923), (.36, .920), (.42, .914), (.464, .897)]), curve([(0, -2.112), (.30, -2.100), (.42, -2.076), (.464, -2.046)]), curve([(0, -1.962), (.12, -1.960), (.24, -1.947), (.345, -1.922), (.40, -1.892), (.464, -1.858)]); lid, face = [], []
    for z, s in [(z, 1) for z in (0, .06, .12, .18, .24, .29, .33, .36, .39, .41, .43, .448, .464)] + [(.464 + .034 * np.sin(a), np.cos(a)) for a in (.35, .7, 1.0, 1.25, 1.42, 1.57)]:
        w = min(z, .464); x, y, a, f = float(lipx(w)), float(lipy(w)), float(front_(w)), float(footx(w)); f += .045 * (1 - s); x += (f - .004 - x) * (1 - s); ya = top(a, z); dy = (ya - top(a + .03, z)) / -.03; hold = lambda u, v: (u, top(u, z) + max(.0022, (v - top(u, z)) * s), z); yf = top(f, z) + .0022
        lid.append([hold(u, ya + dy * (u - a) + (y - ya - dy * (x - a)) * t ** 2.3) for t in (0, .2, .4, .55, .7, .82, .92, 1) for u in (a + (x - a) * t,)])
        face.append([lid[-1][-1]] + [hold(x + (f - x) * (t - .22 * np.sin(np.pi * t) * (1 - t)), y - .004 + (yf - y + .004) * t) for t in (.02, .12, .25, .4, .55, .7, .85, .94)] + [(f + .012, top(f + .012, z) - .001, z)])
    m.add(facing(grid(lid, "paint"), (-2.0, 4, .2))); g = facing(grid(face, "inner"), (-5, .9, .2)); g.N = unit(g.N + [0, .8, 0]); m.add(g)      # lit from behind rather than from the road, so that it stays white
    # engine cover: ribs from the glass back to the lid, a third brake light in two strips
    on = lambda x, z, h: (x, top(x, z) + h, z)
    for z in (.105, .165, .225, .355, .405): m.add(outward(prism([(-1.60, -.01), (-1.63, .012), (-1.72, .022), (-1.86, .020), (-1.925 + .25 * max(0, z - .25), -.002), (-1.80, -.012)], lambda u, v, w: (u, top(u, z) + v, z + w), "black", .012)))
    m.add(up(grid([[on(x, z, h) for x in (-1.60, -1.68, -1.76, -1.84)] for z, h in ((0, .020), (.052, .020), (.060, -.004))], "black"))); m.add(up(grid([[on(x, z, .0235) for x in (-1.62, -1.70, -1.78)] for z in (.010, .040)], "tail2")))
    # fins along the edges of the roof
    st = [(-.375, 0), (-.41, .012), (-.455, .027), (-.55, .038), (-.66, .044), (-.78, .047), (-.842, .046)]; m.add(outward(flat(grid([[(x, top(x, float(SEAM(x)) + dz) + (h if q else -.006), float(SEAM(x)) + dz + (-.006 if q else 0)) for dz, q in ((-.024, 0), (-.012, 1), (.002, 1), (.006, 0))] for x, h in st], "black", closed=True, caps=True), 50)))
    # headlights: a bright ring under the glass, a main beam, four points of light round it
    at = lambda v, u, d: LC + LV * v + LU * u + LN * (float((np.array(body(tuple(LC + LV * v + LU * u + LN), tuple(-LN))) - LC) @ LN) - d); LV_, LU_ = LAMP2.mean(0)
    oval = lambda s, d: [at(LV_ + (v - LV_) * s, LU_ + (u - LU_) * s, d) for v, u in LAMP2]; ring = oval(.88, .014); m.add(tube(np.array(ring + ring[:1]), .0036, "steel", 6, caps=False))
    m.add(facing(grid([o[::2] for o in (oval(.88, .016), oval(.82, .030), oval(.70, .042), oval(.50, .050), oval(.25, .053), oval(.01, .054))], "bowl", closed=True), LC + 3 * LN))      # a glassy bowl inside the ring
    look = (1, .10, .12); c = at(LV_, LU_ + .004, .046); m.add(collar(c, look, .032)); fine.add(beam(c, look, .032)); f_, r_, o_ = frame(look)
    for dv in (-.044, .044):                                       # and the four light blocks that stand in it
        for du in (-.066, .072):
            c = at(LV_ + dv * (1 if du > 0 else .9), LU_ + du, .030); box_ = lambda s, d: [c + f_ * d + r_ * a * .0165 * s + o_ * b_ * .0145 * s for a, b_ in ((-1, -.7), (-.7, -1), (.7, -1), (1, -.7), (1, .7), (.7, 1), (-.7, 1), (-1, .7))]
            g = outward(grid([box_(1, -.040), box_(1, 0), box_(.88, .003), box_(.80, .0015), box_(.05, .004)], "steel2", closed=True)); g.S[48:] = "lens"; fine.add(g); m.add(outward(tube([c + f_ * .002, c + f_ * .0062], [.0085, .0070], "lamp", 8)))
    # light bar right across the tail, Porsche beneath it, two strips in each lamp, reflectors, number plate
    bar = path(*[(z, y) for z, y in ((0, .794), (.20, .795), (.36, .793), (.45, .790), (.51, .785), (.565, .781), (.614, .778), (.654, .774), (.70, .769))], n=3); m.add(tube([rx(y, z) + [.006, 0, 0] for z, y in bar], .0080, "tail2", 8, caps=False))
    m.add(tube([rx(y, z) + [.012, 0, -.004] for z, y in path((.462, .753), (.55, .752), (.64, .755), (.70, .760), n=3)], .0045, "tail", 6)); m.add(tube([rx(y, z) + [.012, 0, -.004] for z, y in path((.462, .733), (.55, .730), (.64, .731), (.70, .733), (.735, .741), (.755, .752), (.768, .764), n=4)], .0055, "steel2", 6))
    mark = curve([(.575, .458), (.68, .441), (.782, .421)]); m.add(facing(grid([[rx(float(mark(z)) + dy * (1 - .45 * max(0, (z - .755) / .027) ** 2), z) - [d, 0, 0] for dy, d in ((-.017, -.004), (-.0135, .004), (0, .005), (.0135, .004), (.017, -.004))] for z in np.linspace(.578, .782, 9)], "tail"), (-5, .5, 2)))
    m.add(outward(prism(sharp((0, .470), (.240, .470), (.240, .577), (0, .577))[::2], lambda u, v, w: (rx(.50, .26)[0] - .012 + w - .03 * (v - .52), v, u), "white", .010)))
    from pckit import lettering
    def put(word, slot, wide, high, place, ax, sg, shear=0, bold=.01, line=0):      # flat letters laid on the car: place(u, v) gives the point, u from the middle, v up; line: a black edge this wide round them, in the same plane
        P, T = lettering(word, shear, bold); P = (P - (P.max(0) + P.min(0)) / 2) / np.ptp(P, 0) * [wide, high]; q = Mesh(np.c_[P, 0 * P[:, 0]], None, T, slot)
        if line:
            P, inv = np.unique(np.round(P, 6), axis=0, return_inverse=True); T = inv.ravel()[T]; T = np.array([t if np.linalg.det([P[t[1]] - P[t[0]], P[t[2]] - P[t[0]]]) > 0 else t[::-1] for t in T if len(set(t)) == 3]); E = {(int(t[k]), int(t[(k + 1) % 3])) for t in T for k in range(3)}; E = [e for e in E if e[::-1] not in E]; n = np.zeros((len(P), 2)); d = unit(np.array([P[b] - P[a] for a, b in E])); d = np.c_[d[:, 1], -d[:, 0]]
            for k in (0, 1): np.add.at(n, [e[k] for e in E], d)
            s = np.linalg.norm(n, axis=1); n = n / np.maximum(s, 1e-9)[:, None] * np.minimum(2 / np.maximum(s, 1e-9), 1.6)[:, None]; m2 = len(P); O = P + n * line; q.add(Mesh(np.c_[np.vstack([P, O]), np.zeros(2 * m2)], None, np.array([t for a, b in E for t in ((a, a + m2, b), (b, a + m2, b + m2))]), "black"))
        q.refine(lambda P: 0 * P[:, 0], .05, rounds=3); q.P = np.array([place(u, v) for u, v, _ in q.P]); q.N = q.normals(); one.add(q if q.N[:, ax].sum() * sg > 0 else Mesh(q.P, -q.N, q.T[:, ::-1], q.S))
    skin_ = finder(*FLANK); side_ = lambda x, y: skin_((x, y, 3), (0, 0, -1))[2]
    for d in (1, -1):                                              # GT3 RS on both doors, Porsche on the side plates
        put("GT3 RS", "white", 1.02, .155, lambda u, v: (lambda x, y: (x, y, d * (side_(x, y) + .0034)))(-.030 + d * u, float(STRIPE(-.030 + d * u)) + .010 + v), 2, d, .22, .006, .008)
        put("PORSCHE", "black", .30, .042, lambda u, v: (-2.00 + d * u, 1.245 + v, d * (plate_z(1.245 + v) + .0172)), 2, d, 0, .003)
    put("PORSCHE", "white", .46, .031, lambda u, v: (rx(.766 + v, abs(u))[0] + .016, .766 + v, u), 0, -1, 0, .012); put("AW RT D66", "dark", .400, .067, lambda u, v: (rx(.50, .26)[0] - .0155 - .03 * v, .5235 + v, u), 0, -1); put("GT3 RS", "black", .20, .030, lambda u, v: (rx(.714 + v, abs(u))[0] - .003, .714 + v, u), 0, -1, .22, .004)
    fine.add(up(grid([[(x + dx, top(x, 0) + .004 + .001 * (dz < .02), dz) for dz in (0, .016, .019)] for x, dx in ((2.062, 0), (2.045, 0), (2.028, 0), (2.018, -.001))], "caliper")))      # the badge on the bonnet
    inside, his = cabin(top); fine.add(inside); one.add(his)
    m.P[:, 2] = np.maximum(m.P[:, 2], 0); return m, fine, one
up = lambda m: m if m.N[:, 1].sum() > 0 else Mesh(m.P, -m.N, m.T[:, ::-1], m.S)
up_z = lambda m: m if m.N[:, 2].sum() > 0 else Mesh(m.P, -m.N, m.T[:, ::-1], m.S)

def wheel(R, w, hi):                                               # about the hub, outer face towards +z
    n, lip, z = 72 if hi else 28, R - (.0775 if w < .3 else .0785), w / 2; m = Mesh()                # rim edges measured at .273 and .289 m
    m.add(lathe([(lip - .004, z - .014), (lip + .012, z - .004), (R - .045, z), (R - .016, z - .008), (R - .003, z - .028), (R, z - .06), (R, -z + .05), (R - .01, -z + .012), (lip, -z)] if hi else [(lip, z - .008), (R - .03, z), (R, z - .03), (R, -z + .02), (lip, -z)], "tyre", n))
    m.add(lathe([(lip + .002, z - .012), (lip - .008, z - .008), (lip - .013, z - .020), (lip - .018, z - .07), (lip - .030, -z + .03)] if hi else [(lip + .002, z - .010), (lip - .014, z - .012), (lip - .03, z - .08)], "rim", n))
    m.add(lathe([(lip - .02, -z + .05), (.02, -z + .05)] if hi else [(lip - .01, z - .085), (.02, z - .085)], "dark", n // 2))
    def spoke(pts):                                                # points: radius, angle, half width, thickness, depth of the face
        rows = []; C = np.array([(r * np.cos(a), r * np.sin(a)) for r, a, *_ in pts]); D = unit(np.gradient(C, axis=0))
        for (x, y), (ex, ey), (_, _, half, th, dz) in zip(C, D, pts): rows.append([(x - a * half * ey, y + a * half * ex, z + dz + b * th * .5) for a, b in ((-1, -1), (-.72, .8), (.72, .8), (1, -1))])
        g = grid(rows, "rim", closed=True); g = g if (g.N[:, 2] * (g.P[:, 2] - z - np.mean([p[4] for p in pts]))).sum() > 0 else Mesh(g.P, -g.N, g.T[:, ::-1], g.S); m.add(flat(g, 50))
    for k in range(5):                                             # five pairs: each a V that opens from the hub to the rim
        a = k * 2 * np.pi / 5 + np.pi / 2
        for s in (1, -1):
            if hi: spoke([(.040, a + s * .16, .018, .026, -.052), (.085, a + s * .15, .0135, .026, -.047), (.150, a + s * .205, .0115, .024, -.036), (.215, a + s * .262, .0115, .022, -.025), (lip - .008, a + s * .300, .0165, .020, -.019)])
            else: spoke([(.030, a + s * .16, .016, .020, -.048), (lip - .010, a + s * .295, .015, .014, -.018)])
    m.add(outward(tube([(0, 0, z - .090), (0, 0, z - .040)], [.066, .060], "rim", 20 if hi else 6))); m.add(outward(tube([(0, 0, z - .045), (0, 0, z - .018), (0, 0, z - .012)], [.044, .041, .034], "nut", 20 if hi else 6)))
    if hi:
        m.add(brake(z, .204, .120, 0)); m.add(caliper(z, .204, rear=w >= .3))
        for q in range(60): t, r = q * 2 * np.pi / 60, .138 + .021 * (q % 3); m.add(up_z(Mesh([(r * np.cos(t) + .0042 * np.cos(a), r * np.sin(t) + .0042 * np.sin(a), z - .1030) for a in np.arange(6) * np.pi / 3], None, [(0, 1, 2), (0, 2, 3), (0, 3, 4), (0, 4, 5)], "dark")))      # drilled discs
    return m

MATS = {**PC_MATS, "pipe": dict(c="#34373b", r=.36, m=.75), "bowl": dict(c="#59616a", r=.10, m=.70), "housing": dict(c="#1c1f24", r=.32, m=.4), "paint": dict(c="#C9CDCF", r=.24, m=.0, paint=1), "inner": dict(c="#C9CDCF", r=.24, m=.0, paint=1), "rim": dict(c="#2b2d32", r=.32, m=.5), "nut": dict(c="#6d7278", r=.35, m=.6), "caliper": dict(c="#F0B800", r=.4, m=.05)}

if __name__ == "__main__":
    MOVE = .05                                                     # the photos put the axles where the phone car has them, but the real tail is longer than the nose: this centres the car on the origin
    glow = [[MOVE - 2.22, .790, s * z, .15, .06] for z in (.10, .30, .48) for s in (1, -1)] + [[MOVE - 2.02, .775, s * .62, .15, .06] for s in (1, -1)]
    build("pc/gt3rs", "Porsche 911 GT3 RS for the PC version", dict(L=L, W=W, foot=.69, wsX=1.07 + MOVE, glow=glow, mats=MATS), bodywork, canopy, extras, wheel,
        front=FRONT, rear=REAR, hi=(23900, 4600), lo=(6400, 1100, 2600), crease=1.35, move=MOVE, clear=True)
