"""Monza's smaller grandstands: one 10 m bay of an open steel stand on scaffolding and its end pieces, baked into js/models/tribune.js.

    venv/bin/python tools/blender/tribune.py [--glb FILE]      (set-up and axes: see grandstand.py and standkit.py)

The stands face different ways, so the shade is baked for four suns; the game takes the nearest. The spectators come from grandstand.py.
"""
import sys
from pathlib import Path
import bpy                                                # first: it brings mathutils
from mathutils import Vector
sys.path.insert(0, str(Path(__file__).resolve().parent))
from standkit import parts, face, along, box, flag, sun_dirs, tree, bake, pack, js, write, glb

PALETTE = [0xa9aca9, 0xd6d6cf, 0x5c6063, 0xf0ece2, 0xb8161c, 0x1f7a43, 0x25272b, 0x8f969c, 0xb8161c, 0x3b3e45, 0x1f8a48, 0xf4f2ea, 0xc8161d, 0xe9e6dc]
DECK, AISLE, RISER, WHITE, RED, GREEN, DARK, STEEL, BAND, RAIL, FGREEN, FWHITE, FRED, SEATW = range(14)   # BAND: the game paints it green, white or red
SUNS = [sun_dirs(Vector(v).normalized()) for v in ((-0.45, 0.75, 0.48), (-0.86, 0, 0.48), (0.84, -0.25, 0.48), (0.15, 0.87, 0.48))]

ROWS, Y0, RUN, Z0, RISE = 8, 4.0, 0.82, 2.0, 0.48
TOP, HIGH = Y0 + ROWS * RUN, Z0 + ROWS * RISE             # the walkway behind the top row
BACK = TOP + 0.9
CUT = [0, 0.6, 9.4, 10]                                   # half a stair aisle at each end of the bay

parts.update({k: [] for k in ("bay", "bayTrim", "start", "end", "flag")})

# ── the bay ──
along("bay", (3.6, 0), (3.6, 1.45), RISER, (-1, 0))       # a screen along the front with the painted band
along("bay", (3.6, 1.45), (3.6, 2.0), BAND, (-1, 0))
along("bay", (3.6, 2.0), (3.68, 2.0), WHITE, (0, 1))
along("bay", (3.68, Z0), (3.68, 2.0), RISER, (1, 0))
for i in range(ROWS):
    y, z = Y0 + i * RUN, Z0 + i * RISE
    for x0, x1 in zip(CUT, CUT[1:]):
        aisle = x0 == 0 or x1 == 10
        along("bay", (3.68 if i == 0 else y, z), (y + RUN, z), AISLE if aisle else DECK, (0, 1), (x0, x1))
        if i: along("bay", (y, z - RISE), (y, z), WHITE if aisle else RISER, (-1, 0), (x0, x1))
    along("bay", (y + 0.34, z + 0.36), (y + 0.68, z + 0.36), BAND, (0, 1), CUT[1:3])        # seats and their backs
    along("bay", (y + 0.68, z + 0.36), (y + 0.74, z + 0.72), BAND, (-1, 0), CUT[1:3])
    if i:                                                 # the half step in the aisle
        for x0, x1 in ((0, 0.6), (9.4, 10)): box("bayTrim", x0, x1, y - 0.4, y, z - RISE, z - RISE / 2, AISLE, "f t")
along("bay", (TOP, HIGH - RISE), (TOP, HIGH), RISER, (-1, 0))
along("bay", (TOP, HIGH), (BACK, HIGH), DECK, (0, 1))
# the screen behind the walkway, a coloured line along its top
along("bay", (BACK, HIGH), (BACK, HIGH + 1.1), WHITE, (-1, 0))
along("bay", (BACK, HIGH + 1.1), (BACK, HIGH + 1.45), BAND, (-1, 0))
along("bay", (BACK + 0.06, HIGH - 0.35), (BACK + 0.06, HIGH + 1.1), WHITE, (1, 0))
along("bay", (BACK + 0.06, HIGH + 1.1), (BACK + 0.06, HIGH + 1.45), BAND, (1, 0))
along("bay", (BACK, HIGH + 1.45), (BACK + 0.06, HIGH + 1.45), RAIL, (0, 1))
# underneath: a dark soffit that follows the rows
along("bay", (3.75, Z0 - 0.25), (TOP, HIGH - RISE - 0.25), DARK, (0.49, -0.87))
along("bay", (TOP, HIGH - RISE - 0.25), (BACK, HIGH - 0.3), DARK, (0.2, -0.98))

# ── scaffolding: a frame at each joint ──
def under(y): return min(Z0 - 0.25 + (y - 3.75) * RISE / RUN, HIGH - 0.3)
def frame(part, x):
    w = 0.05
    for y in (6.2, 8.6, BACK - 0.05): box(part, x - w, x + w, y - w, y + w, 0, under(y), STEEL, "b l r")
    for a, b in ((6.2, 8.6), (8.6, BACK - 0.05)):         # a brace and a ledger, seen from both ends
        for s in (-1, 1):
            X = x + s * 0.02
            face(part, [(X, a, 0.25), (X, b, under(a) - 0.35), (X, b, under(a) - 0.25), (X, a, 0.35)], STEEL, (s, 0, 0))
            face(part, [(X, a, under(a) - 0.2), (X, b, under(a) - 0.2), (X, b, under(a) - 0.12), (X, a, under(a) - 0.12)], STEEL, (s, 0, 0))
frame("bayTrim", 0); frame("end", 10)                     # light graphics leave out the ones hidden under the rows
Y = BACK + 0.01
for z in (0.3, 2.6): along("bay", (Y, z), (Y, z + 0.08), STEEL, (1, 0))
for x0, x1 in ((0, 5), (10, 5)):                          # crossed braces along the back
    for z0, z1 in ((0.34, 2.64), (2.64, HIGH - 0.5)):
        face("bayTrim", [(x0, Y, z0), (x1, Y, z1), (x1, Y, z1 + 0.09), (x0, Y, z0 + 0.09)], STEEL, (0, 1, 0))

# handrail up the middle of the aisle
def rail(part, x):
    a, b = (Y0, Z0 + 0.95), (TOP - RUN, HIGH - RISE + 0.95)
    face(part, [(x, *a), (x, *b), (x, b[0], b[1] + 0.07), (x, a[0], a[1] + 0.07)], RAIL, (-1, 0, 0))
    for k in (0, 4, 7):
        y, z = Y0 + k * RUN + 0.02, Z0 + k * RISE
        face(part, [(x, y, z), (x, y + 0.06, z), (x, y + 0.06, z + 0.98), (x, y, z + 0.98)], RAIL, (-1, 0, 0))
rail("bayTrim", 0.001)

# ── ends: a white side screen that climbs with the rows, over a steel beam ──
def endscreen(part, x, s):
    def slab(x, lo, hi, col, out):
        a, m, b = 3.6, TOP, BACK + 0.06
        za, zm = Z0, HIGH
        face(part, [(x, a, za + lo), (x, m, zm + lo), (x, m, zm + hi), (x, a, za + hi)], col, (out, 0, 0))
        face(part, [(x, m, zm + lo), (x, b, zm + lo), (x, b, zm + hi), (x, m, zm + hi)], col, (out, 0, 0))
    for X, o in ((x + s * 0.05, s), (x - s * 0.01, -s)):
        slab(X, 0.0, 1.05, WHITE, o); slab(X, 1.05, 1.3, RED, o)
    slab(x + s * 0.07, -0.42, 0.0, STEEL, s)
    face(part, [(x + s * 0.05, 3.6, 0), (x + s * 0.05, 4.4, 0), (x + s * 0.05, 4.4, Z0 + 0.1), (x + s * 0.05, 3.6, Z0)], RISER, (s, 0, 0))
    lo, hi = sorted((x + s * 0.05, x - s * 0.01))
    for (a, za), (b, zb) in (((3.6, Z0), (TOP, HIGH)), ((TOP, HIGH), (BACK + 0.06, HIGH))):   # the cap
        face(part, [(lo, a, za + 1.3), (hi, a, za + 1.3), (hi, b, zb + 1.3), (lo, b, zb + 1.3)], RAIL, (0, -0.4, 1))
endscreen("start", 0, -1)
endscreen("end", 10, 1)
rail("end", 9.999)

flag("flag", BACK, HIGH + 1.4, (FGREEN, FWHITE, FRED), RAIL)

# ── baking ──
trees = {"bay": tree([("bay", 0), ("bay", -10), ("bay", 10), ("bayTrim", 0)]), "start": tree([("bay", 0), ("bay", 10), ("start", 0)]), "end": tree([("bay", 0), ("bay", -10), ("end", 0)])}
trees["bayTrim"] = trees["flag"] = trees["bay"]
verts, lists = pack(trees, SUNS, PALETTE)
seats, front = [], Vector((0, -0.92, 0.39)).normalized()
for i in range(ROWS):
    for k in range(14):
        p = Vector((0.95 + k * 0.623, Y0 + i * RUN + 0.4, Z0 + i * RISE))
        seats += [*(round(c * 100) for c in p), *bake(trees["bay"], p + Vector((0, -0.12, 0.8)), front, SUNS)]

text = ("// GENERATED by tools/blender/tribune.py: do not edit.\n"
        "// V: 12 numbers a vertex: x y z (cm), normal (127 = 1), palette index, occlusion, then how far each of SUNS is seen (255 = open).\n"
        "// SEATS: x y z occlusion suns. SUNS: directions along the lap, away from the track, up. BANDS: palette indexes for the painted parts, bay by bay.\n"
        f"export const PALETTE = {js(PALETTE)};\nexport const BANDS = {js([GREEN, SEATW, RED])};\n"
        "export const SUNS = [[-.45,.75,.48],[-.86,0,.48],[.84,-.25,.48],[.15,.87,.48]];\n"
        f"export const V = {js(c for v in verts for c in v)};\n"
        "export const PARTS = {" + ", ".join(f"{k}: {js(v)}" for k, v in lists.items()) + "};\n"
        f"export const SEATS = {js(seats)};\n")
write("tribune.js", text)
print(len(verts), "vertices,", {k: len(v) // 3 for k, v in lists.items()}, "triangles,", len(seats) // 8, "seats,", len(text), "bytes")
glb()
