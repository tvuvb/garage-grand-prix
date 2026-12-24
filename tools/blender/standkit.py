"""Shared by the grandstand recipes (grandstand.py, tribune.py): flat faces, baked shade, and packing into js/models.

A recipe fills `parts` (name -> faces), one 10 m bay at a time. Axes: x along the lap (0..10), y away from the track, z up, metres.
"""
import math, random, sys
from pathlib import Path
import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree

rnd = random.Random(1922)
parts = {}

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

def flag(part, y, z, cols, pole):
    """a flag of three stripes on a pole standing at height z, with a slight wave"""
    box(part, 4.97, 5.03, y - 0.03, y + 0.03, z, z + 1.9, pole, "f l r")
    wave = [0, 0.11, 0.08, -0.05, -0.08, 0.01, 0.07]
    for k in range(6):
        a, b = 5.03 + k * 0.3, 5.03 + (k + 1) * 0.3
        da, db = -0.05 * k / 6, -0.05 * (k + 1) / 6
        face(part, [(a, y + wave[k], z + 0.85 + da), (b, y + wave[k + 1], z + 0.85 + db), (b, y + wave[k + 1], z + 1.85 + db), (a, y + wave[k], z + 1.85 + da)],
             cols[k // 2], (0, -1, 0))

# ── baking ──
def cosine_dirs(n):
    d = []
    for i in range(n):
        u, v = (i + rnd.random()) / n, (i * 0.6180339887) % 1
        r, a = math.sqrt(u), v * 2 * math.pi
        d.append((r * math.cos(a), r * math.sin(a), math.sqrt(1 - u)))
    return d
AO_DIRS = cosine_dirs(64)
def sun_dirs(sun): return [(sun + Vector((rnd.uniform(-1, 1), rnd.uniform(-1, 1), rnd.uniform(-1, 1))) * 0.035).normalized() for _ in range(12)]

def tree(sets):
    """sets = [(part, shift along x)] plus the ground"""
    verts, polys = [], []
    def add(p): polys.append(list(range(len(verts), len(verts) + len(p)))); verts.extend(p)
    for name, dx in sets:
        for p, _, _ in parts[name]: add([q + Vector((dx, 0, 0)) for q in p])
    add([Vector(q) for q in ((-60, -40, -0.02), (70, -40, -0.02), (70, 60, -0.02), (-60, 60, -0.02))])
    return BVHTree.FromPolygons(verts, polys)

def bake(t, p, n, suns):
    """how open p is to the sky, then to each sun: 0..255"""
    a = n.orthogonal().normalized(); b = n.cross(a)
    o = p + n * 0.02
    open_ = 0.0
    for x, y, z in AO_DIRS:
        hit = t.ray_cast(o, a * x + b * y + n * z, 9.0)
        open_ += 1.0 if hit[0] is None else (hit[3] / 9.0) ** 2       # near things shade most
    seen = [sum(t.ray_cast(o, d, 80.0)[0] is None for d in dirs) / len(dirs) for dirs in suns]
    return (round(255 * open_ / len(AO_DIRS)), *(round(255 * v) for v in seen))

def pack(trees, suns, palette):
    """bake every part against its tree; returns the shared vertices and an index list per part"""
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
                shade = bake(trees[name], s, n, suns)
                key = (*(round(c * 100) for c in q), *(round(c * 127) for c in n), col, *shade)
                if key not in index: index[key] = len(verts); verts.append(key)
                ids.append(index[key])
            out.extend(ids)
        if "--glb" in sys.argv:
            for i, c in enumerate(palette):
                m = bpy.data.materials.get(f"p{i}") or bpy.data.materials.new(f"p{i}")
                m.diffuse_color = (*(((c >> s & 255) / 255) ** 2.2 for s in (16, 8, 0)), 1)
                me.materials.append(m)
            for poly, (_, _, col) in zip(me.polygons, faces): poly.material_index = col
            bpy.context.scene.collection.objects.link(bpy.data.objects.new(name, me))
    return verts, lists

def glb():
    """--glb FILE: the bare model, to look at elsewhere"""
    if "--glb" not in sys.argv: return
    for o in list(bpy.context.scene.collection.all_objects):
        if o.name not in parts: bpy.data.objects.remove(o)
    bpy.ops.export_scene.gltf(filepath=str(Path(sys.argv[sys.argv.index("--glb") + 1]).resolve()), export_yup=True)

def js(a): return "[" + ",".join(map(str, a)) + "]"

def write(name, text):
    (Path(__file__).resolve().parents[2] / "js/models" / name).write_text(text)
