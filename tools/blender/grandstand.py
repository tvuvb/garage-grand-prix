"""Monza's main grandstand: models one 10 m bay, its end pieces and the spectators, bakes their shade and writes js/models/grandstand.js.

    python3.13 -m venv venv && venv/bin/pip install bpy==5.3.1
    venv/bin/python tools/blender/grandstand.py [--glb FILE]

Axes: x along the lap (0..10), y away from the track measured from the barrier line, z up, metres.
"""
import math, random, sys
from pathlib import Path
import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree

PALETTE = [0xc4bba6, 0xe2dccb, 0xaaa18f, 0xf0ece2, 0xb8161c, 0x1f7a43, 0x2b2d36, 0x6f93ad, 0xb8161c, 0x8b98a8, 0x3b3e45, 0xbdbcb6, 0xe6e0d0, 0x1f8a48, 0xf4f2ea, 0xc8161d, 0xb0907a, 0x57504a]
CONC, PALE, RISER, WHITE, RED, GREEN, DARK, GLASS, BAND, SEAT, RAIL, ROOF, RIB, FGREEN, FWHITE, FRED, BRICK, INNER = range(18)   # BAND: the game paints it red or green
SUN = Vector((-0.456, 0.749, 0.48)).normalized()

ROWS, Y0, RUN, Z0, RISE = 9, 3.7, 0.85, 1.7, 0.5
TOP, DECK = Y0 + ROWS * RUN, Z0 + ROWS * RISE            # the concourse starts behind the top row
WALL, BACK = 12.5, 13.2                                   # the concourse wall and the outer face of the back
CUT = [0, 0.6, 9.4, 10]                                   # half a stair aisle at each end of the bay
RIBW = 0.17                                               # half the width of a concrete frame; walls stop at its sides
ROOFLINE = [(4.8, 13.0), (7.2, 12.15), (10.0, 11.62), (13.5, 11.3)]   # underside of the roof (y, z), front to back
THICK = 0.18

def roof(y):
    for (a, za), (b, zb) in zip(ROOFLINE, ROOFLINE[1:]):
        if y <= b: return za + (zb - za) * max(0, y - a) / (b - a)
    return ROOFLINE[-1][1]

parts = {k: [] for k in ("bay", "bayTrim", "start", "end", "flag")}

def face(part, pts, col, out):
    """a flat polygon; `out` points to the side it is seen from"""
    p = [Vector(q) for q in pts]
    n = Vector((0, 0, 0))
    for i in range(len(p)): n += p[i].cross(p[(i + 1) % len(p)])
    n.normalize()
    if n.dot(Vector(out)) < 0: p.reverse(); n.negate()
    parts[part].append((p, n, col))

def along(part, a, b, col, out, cuts=(0, 10)):
    """a strip along x between the (y, z) points a and b"""
    for x0, x1 in zip(cuts, cuts[1:]):
        face(part, [(x0, *a), (x1, *a), (x1, *b), (x0, *b)], col, (0, *out))

def box(part, x0, x1, y0, y1, z0, z1, col, sides="f b l r t"):
    f = {"f": ([(x0, y0, z0), (x1, y0, z0), (x1, y0, z1), (x0, y0, z1)], (0, -1, 0)), "b": ([(x0, y1, z0), (x1, y1, z0), (x1, y1, z1), (x0, y1, z1)], (0, 1, 0)),
         "l": ([(x0, y0, z0), (x0, y1, z0), (x0, y1, z1), (x0, y0, z1)], (-1, 0, 0)), "r": ([(x1, y0, z0), (x1, y1, z0), (x1, y1, z1), (x1, y0, z1)], (1, 0, 0)),
         "t": ([(x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)], (0, 0, 1)), "u": ([(x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0)], (0, 0, -1))}
    for s in sides.split(): face(part, f[s][0], col, f[s][1])

def pierced(part, y, out, x0, x1, levels, holes, depth, wall=CONC):
    """a wall facing `out` (±1 in y) with recessed openings: holes = [(xa, xb, za, zb, colour)]"""
    for z0, z1 in zip(levels, levels[1:]):
        edges = sorted((h[0], h[1]) for h in holes if h[2] < z1 and h[3] > z0)
        x = x0
        for a, b in edges + [(x1, x1)]:
            if a > x: along(part, (y, z0), (y, z1), wall, (out, 0), (x, a))
            x = b
    d = y - out * depth
    for xa, xb, za, zb, col in holes:
        # the panel reaches past its opening, so nothing shows round it from the side
        along(part, (d, za and za - 0.4), (d, zb + 0.3), col, (out, 0), (xa - 0.55, xb + 0.55))
        along("bayTrim", (y, zb), (d, zb), RISER, (0, -1), (xa, xb))
        for x, s in ((xa, 1), (xb, -1)): face("bayTrim", [(x, y, za), (x, d, za), (x, d, zb), (x, y, zb)], RISER, (s, 0, 0))

# ── the bay ──
# parapet, with the painted band
along("bay", (3.4, 0), (3.4, 1.42), CONC, (-1, 0))
along("bay", (3.4, 1.42), (3.4, 1.86), BAND, (-1, 0))
along("bay", (3.4, 1.86), (3.6, 1.86), PALE, (0, 1))
along("bay", (3.6, 1.86), (3.6, Z0), RISER, (1, 0))
# the stepped rows; the aisles are paler
for i in range(ROWS):
    y, z = Y0 + i * RUN, Z0 + i * RISE
    for x0, x1 in zip(CUT, CUT[1:]):
        aisle = x0 == 0 or x1 == 10
        along("bay", (3.6 if i == 0 else y, z), (y + RUN, z), PALE if aisle else CONC, (0, 1), (x0, x1))
        if i: along("bay", (y, z - RISE), (y, z), WHITE if aisle else RISER, (-1, 0), (x0, x1))
    along("bay", (y + 0.66, z + 0.2), (y + 0.7, z + 0.56), SEAT, (-1, 0), CUT[1:3])      # a line of seat backs
    if i:                                                 # the half step in the aisle
        for x0, x1 in ((0, 0.6), (9.4, 10)):
            box("bayTrim", x0, x1, y - 0.42, y, z - RISE, z - RISE / 2, PALE, "f t l" if x0 else "f t r")
# handrail up the middle of the aisle
def rail(part, x):
    a, b = (Y0, Z0 + 0.95), (TOP - RUN, DECK - RISE + 0.95)
    face(part, [(x, *a), (x, *b), (x, b[0], b[1] + 0.07), (x, a[0], a[1] + 0.07)], RAIL, (-1, 0, 0))
    for k in (0, 3, 6, 8):
        y, z = Y0 + k * RUN + 0.02, Z0 + k * RISE
        face(part, [(x, y, z), (x, y + 0.06, z), (x, y + 0.06, z + 0.98), (x, y, z + 0.98)], RAIL, (-1, 0, 0))
rail("bayTrim", 0.001)
# the concourse: dark doorways, a plain band, then glazing under the roof
along("bay", (TOP, DECK - RISE), (TOP, DECK), WHITE, (-1, 0), CUT)
along("bay", (TOP, DECK), (WALL, DECK), CONC, (0, 1), CUT)
pierced("bay", WALL, -1, RIBW, 10 - RIBW, [DECK, 8.75, 9.45], [(1.0, 4.4, DECK, 8.75, INNER), (5.6, 9.0, DECK, 8.75, INNER)], 0.35)
along("bay", (WALL, 9.45), (WALL, 9.55), WHITE, (-1, 0), (RIBW, 10 - RIBW))
for k in range(4):
    a, b = max(RIBW, k * 2.5), min(10 - RIBW, k * 2.5 + 2.5)
    if k: along("bay", (WALL, 9.55), (WALL, 10.85), PALE, (-1, 0), (a, a + 0.14))
    along("bay", (WALL, 9.55), (WALL, 10.85), GLASS, (-1, 0), (a + (0.14 if k else 0), b))
along("bay", (WALL, 10.85), (WALL, roof(WALL)), CONC, (-1, 0), (RIBW, 10 - RIBW))
# the back: doors under a pale floor line, then three tall windows in warm infill
pierced("bay", BACK, 1, RIBW, 10 - RIBW, [0, 2.7, 3.2], [(1.2, 3.8, 0, 2.7, DARK), (6.2, 8.8, 0, 2.7, DARK)], 0.3, BRICK)
along("bay", (BACK, 3.2), (BACK, 3.55), PALE, (1, 0), (RIBW, 10 - RIBW))
pierced("bay", BACK, 1, RIBW, 10 - RIBW, [3.55, 4.3, 9.4, roof(BACK)], [(a, a + 1.5, 4.3, 9.4, GLASS) for a in (1.25, 4.25, 7.25)], 0.2, BRICK)
for a in (1.25, 4.25, 7.25):                             # a bar across each window
    face("bayTrim", [(a, BACK - 0.1, 6.8), (a + 1.5, BACK - 0.1, 6.8), (a + 1.5, BACK - 0.1, 6.95), (a, BACK - 0.1, 6.95)], PALE, (0, 1, 0))
# the cantilever roof: a thin slab, a white front edge with a red line
for (a, za), (b, zb) in zip(ROOFLINE, ROOFLINE[1:]):
    along("bay", (a, za), (b, zb), PALE, (0, -1), CUT)
    along("bay", (a, za + THICK), (b, zb + THICK), ROOF, (0, 1))
F, FZ = ROOFLINE[0]
for z0, z1, c in ((-0.14, 0.14, WHITE), (0.14, 0.26, RED), (0.26, 0.46, WHITE)):
    along("bay", (F, FZ + z0), (F, FZ + z1), c, (-1, 0))
along("bay", (F, FZ - 0.14), (F + 0.12, FZ - 0.02), WHITE, (0, -1))
along("bay", (13.5, roof(13.5)), (13.5, roof(13.5) + THICK), WHITE, (1, 0))

def frame(part, x, w):
    """the concrete frame at a joint: a fin up the back, a pilaster in the concourse, a tapered beam under the roof"""
    l, r = x - w, x + w
    zt = roof(BACK)
    for s, X in ((-1, l), (1, r)):
        face(part, [(X, BACK, 0), (X, 13.6, 0), (X, 13.5, zt), (X, BACK, zt)], RIB, (s, 0, 0))
    face(part, [(l, 13.6, 0), (r, 13.6, 0), (r, 13.5, zt), (l, 13.5, zt)], RIB, (0, 1, 0))
    front = [(WALL - 0.34, DECK), (WALL - 0.22, 8.4), (WALL - 0.45, 9.9)]   # the pilaster swells into the beam
    for (a, za), (b, zb) in zip(front, front[1:]):
        face(part, [(l, a, za), (r, a, za), (r, b, zb), (l, b, zb)], RIB, (0, -1, 0))
        for s, X in ((-1, l), (1, r)): face(part, [(X, a, za), (X, b, zb), (X, WALL, zb), (X, WALL, za)], RIB, (s, 0, 0))
    under = [(F + 0.12, FZ - 0.14), (7.2, roof(7.2) - 0.5), (10.0, roof(10) - 0.9), front[-1]]
    top = [(F + 0.12, FZ), (7.2, roof(7.2)), (10.0, roof(10)), (WALL, roof(WALL))]
    for i in range(3):
        (a, za), (b, zb) = under[i], under[i + 1]
        face(part, [(l, a, za), (r, a, za), (r, b, zb), (l, b, zb)], RIB, (0, 0, -1))
        for s, X in ((-1, l), (1, r)): face(part, [(X, *under[i]), (X, *under[i + 1]), (X, *top[i + 1]), (X, *top[i])], RIB, (s, 0, 0))
    for s, X in ((-1, l), (1, r)): face(part, [(X, *under[3]), (X, WALL, under[3][1]), (X, *top[3])], RIB, (s, 0, 0))

frame("bay", 0, RIBW)
frame("end", 10, RIBW)
rail("end", 9.999)

# ── end walls: closed, following the steps ──
def endwall(part, x, s):
    cols = [(3.4, 3.6, 1.86), (3.6, Y0 + RUN, Z0 + 0.55)]
    cols += [(Y0 + i * RUN, Y0 + (i + 1) * RUN, Z0 + i * RISE + 0.55) for i in range(1, ROWS)]
    out = (s, 0, 0)
    for a, b, h in cols:
        zs = [0, h / 2, h] if h > 3 else [0, h]
        for z0, z1 in zip(zs, zs[1:]): face(part, [(x, a, z0), (x, b, z0), (x, b, z1), (x, a, z1)], CONC, out)
        box(part, x - 0.09, x + 0.09, a, b, h - 0.12, h + 0.03, PALE, "l r t f")
    cols = [TOP, WALL, BACK]
    for a, b in zip(cols, cols[1:]):
        zs = [0, DECK / 2, DECK, 8.8, None]
        for z0, z1 in zip(zs, zs[1:]):
            face(part, [(x, a, z0), (x, b, z0), (x, b, z1 or roof(b)), (x, a, z1 or roof(a))], CONC, out)
    # a tall stair window and a door, just proud of the wall
    for y0, y1, z0, z1, c in ((11.6, 12.9, 0, 2.6, DARK), (11.75, 12.75, 3.4, 9.6, GLASS), (7.2, 8.6, 0, 2.4, DARK)):
        X = x + s * 0.07
        face(part, [(X, y0, z0), (X, y1, z0), (X, y1, z1), (X, y0, z1)], c, out)
    # the roof's cut edge
    for (a, za), (b, zb) in zip(ROOFLINE, ROOFLINE[1:]):
        face(part, [(x, a, za), (x, b, zb), (x, b, zb + THICK), (x, a, za + THICK)], WHITE, out)
    face(part, [(x, F, FZ - 0.14), (x, F + 0.12, FZ - 0.14), (x, F + 0.12, FZ + 0.46), (x, F, FZ + 0.46)], WHITE, out)

endwall("start", 0, -1)
endwall("end", 10, 1)

# ── a flag on the roof edge: green, white, red, with a slight wave ──
box("flag", 4.97, 5.03, F + 0.02, F + 0.08, FZ + 0.4, FZ + 2.3, RAIL, "f l r")
wave = [0, 0.11, 0.08, -0.05, -0.08, 0.01, 0.07]
for k in range(6):
    a, b = 5.03 + k * 0.3, 5.03 + (k + 1) * 0.3
    da, db = -0.05 * k / 6, -0.05 * (k + 1) / 6
    face("flag", [(a, F + 0.05 + wave[k], FZ + 1.25 + da), (b, F + 0.05 + wave[k + 1], FZ + 1.25 + db), (b, F + 0.05 + wave[k + 1], FZ + 2.25 + db), (a, F + 0.05 + wave[k], FZ + 2.25 + da)],
         (FGREEN, FWHITE, FRED)[k // 2], (0, -1, 0))

# ── spectators: seated, facing the track; material 0 shirt, 1 face, 2 hair or cap ──
def person(pts, tris):
    """corners shared within one material, with smoothed normals: calmer, and fewer vertices"""
    keys, normals, out = [], [], []
    for t, m in tris:
        p = [Vector(pts[i]) for i in t]
        n = (p[1] - p[0]).cross(p[2] - p[0]).normalized()
        if n.y > 0: n.negate()
        for i in t:
            if (i, m) not in keys: keys.append((i, m)); normals.append(Vector((0, 0, 0)))
            out.append(keys.index((i, m))); normals[out[-1]] += n
    return [c for (i, m), n in zip(keys, normals) for c in (*(round(q * 100) for q in pts[i]), *(round(q * 127) for q in n.normalized()), m)], out

# torso with shoulders, a face and hair
PERSON = person([(-.21, 0, .12), (.21, 0, .12), (.26, .03, .6), (0, -.02, .74), (-.26, .03, .6),
                 (-.12, -.05, .9), (-.09, .02, 1.03), (.09, .02, 1.03), (.12, -.05, .9), (.065, -.03, .7), (-.065, -.03, .7)],
                [((0, 1, 3), 0), ((1, 2, 3), 0), ((0, 3, 4), 0),
                 ((5, 6, 7), 2), ((5, 7, 8), 2), ((5, 8, 9), 1), ((5, 9, 10), 1)])
PERSON_LO = person([(-.27, 0, .12), (.27, 0, .12), (.25, .02, .7), (-.25, .02, .7), (-.11, -.03, .98), (.11, -.03, .98), (.085, -.03, .68), (-.085, -.03, .68)],
                   [((0, 1, 2), 0), ((0, 2, 3), 0), ((4, 5, 6), 1), ((4, 6, 7), 1)])

# ── baking ──
rnd = random.Random(1922)
def cosine_dirs(n):
    d = []
    for i in range(n):
        u, v = (i + rnd.random()) / n, (i * 0.6180339887) % 1
        r, a = math.sqrt(u), v * 2 * math.pi
        d.append((r * math.cos(a), r * math.sin(a), math.sqrt(1 - u)))
    return d
AO_DIRS = cosine_dirs(64)
SUN_DIRS = [(SUN + Vector((rnd.uniform(-1, 1), rnd.uniform(-1, 1), rnd.uniform(-1, 1))) * 0.035).normalized() for _ in range(12)]

def tree(sets):
    """sets = [(part, shift along x)] plus the ground"""
    verts, polys = [], []
    def add(p): polys.append(list(range(len(verts), len(verts) + len(p)))); verts.extend(p)
    for name, dx in sets:
        for p, _, _ in parts[name]: add([q + Vector((dx, 0, 0)) for q in p])
    add([Vector(q) for q in ((-60, -40, -0.02), (70, -40, -0.02), (70, 60, -0.02), (-60, 60, -0.02))])
    return BVHTree.FromPolygons(verts, polys)

def bake(t, p, n):
    a = n.orthogonal().normalized(); b = n.cross(a)
    o = p + n * 0.02
    open_ = 0.0
    for x, y, z in AO_DIRS:
        hit = t.ray_cast(o, a * x + b * y + n * z, 9.0)
        open_ += 1.0 if hit[0] is None else (hit[3] / 9.0) ** 2       # near things shade most
    sun = sum(t.ray_cast(o, d, 80.0)[0] is None for d in SUN_DIRS) / len(SUN_DIRS)
    return round(255 * open_ / len(AO_DIRS)), round(255 * sun)

around = [("bay", 0), ("bay", -10), ("bay", 10)]
trees = {"bay": tree(around + [("bayTrim", 0)]), "start": tree([("bay", 0), ("bay", 10), ("start", 0)]), "end": tree([("bay", 0), ("bay", -10), ("end", 0)])}
trees["bayTrim"] = trees["flag"] = trees["bay"]

verts, index, lists = [], {}, {}
for name, faces in parts.items():
    me = bpy.data.meshes.new(name)
    pts, polys = [], []
    for p, _, _ in faces: polys.append(list(range(len(pts), len(pts) + len(p)))); pts.extend(p)
    me.from_pydata(pts, [], polys)
    me.update()
    out = lists[name] = []
    for tri in me.loop_triangles:
        p, n, col = faces[tri.polygon_index]
        mid = sum(p, Vector()) / len(p)
        ids = []
        for vi in tri.vertices:
            q = Vector(pts[vi])
            inward = mid - q                              # sample just inside the face, never on its edge
            s = q + inward.normalized() * min(0.12, inward.length)
            ao, sun = bake(trees[name], s, n)
            key = (*(round(c * 100) for c in q), *(round(c * 127) for c in n), col, ao, sun)
            if key not in index: index[key] = len(verts); verts.append(key)
            ids.append(index[key])
        out.extend(ids)
    if "--glb" in sys.argv:
        for i, c in enumerate(PALETTE):
            m = bpy.data.materials.get(f"p{i}") or bpy.data.materials.new(f"p{i}")
            m.diffuse_color = (*(((c >> s & 255) / 255) ** 2.2 for s in (16, 8, 0)), 1)
            me.materials.append(m)
        for poly, (_, _, col) in zip(me.polygons, faces): poly.material_index = col
        bpy.context.scene.collection.objects.link(bpy.data.objects.new(name, me))

seats, front = [], Vector((0, -0.92, 0.39)).normalized()
for i in range(ROWS):
    for k in range(14):
        p = Vector((0.95 + k * 0.623, Y0 + i * RUN + 0.36, Z0 + i * RISE))
        ao, sun = bake(trees["bay"], p + Vector((0, -0.12, 0.8)), front)
        seats += [*(round(c * 100) for c in p), ao, sun]

def js(a): return "[" + ",".join(map(str, a)) + "]"
text = ("// GENERATED by tools/blender/grandstand.py: do not edit.\n"
        "// V: 9 numbers a vertex: x y z (cm), normal (127 = 1), palette index, occlusion, sun (255 = open). SEATS: x y z occlusion sun.\n"
        "// PERSON: 7 numbers a vertex: x y z, normal, material (0 shirt, 1 face, 2 hair or cap).\n"
        f"export const PALETTE = {js(PALETTE)};\n"
        f"export const V = {js(c for v in verts for c in v)};\n"
        "export const PARTS = {" + ", ".join(f"{k}: {js(v)}" for k, v in lists.items()) + "};\n"
        f"export const SEATS = {js(seats)};\n"
        f"export const PERSON = {{ v: {js(PERSON[0])}, i: {js(PERSON[1])} }};\n"
        f"export const PERSON_LO = {{ v: {js(PERSON_LO[0])}, i: {js(PERSON_LO[1])} }};\n")
(Path(__file__).resolve().parents[2] / "js/models/grandstand.js").write_text(text)
print(len(verts), "vertices,", {k: len(v) // 3 for k, v in lists.items()}, "triangles,", len(seats) // 5, "seats,", len(text), "bytes")
if "--glb" in sys.argv:
    for o in list(bpy.context.scene.collection.all_objects):
        if o.name not in parts: bpy.data.objects.remove(o)
    bpy.ops.export_scene.gltf(filepath=str(Path(sys.argv[sys.argv.index("--glb") + 1]).resolve()), export_yup=True)
