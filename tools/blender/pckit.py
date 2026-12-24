# What the detailed cars of the PC version share (p1gtr_pc.py and the recipes named *_pc.py beside it): a cabin to see through the clear
# glass, a driver, lamps with depth, brake discs and lettering. Same axes as carkit.py: x forward, y up, z to the right. Sizes are metres.
#
# Slots with a meaning in the game: "window" clear glass on the player's car (cut it a little inside a "glass" border, call build with
# clear=True), "cover" clear lamp glass, "mesh" (mesh=1) honeycomb, "carbon"/"duct" (carbon=1) weave, "paint"/"inner" (paint=1) body colour.
# `fine` parts (extras' second mesh) are for the player's car only and may be heavy; `one` parts are not mirrored.
from carkit import *

path = lambda *p, n=5: smooth_loop(list(p), n, False)
def facing(g, to): return g if ((np.array(to) - g.P) * g.N).sum() > 0 else Mesh(g.P, -g.N, g.T[:, ::-1], g.S)      # an open sheet, seen from the point `to`
def ball(c, r, slot, u0=0, u1=np.pi, v0=0, v1=2 * np.pi, n=14, g=1.):              # an egg, or a patch of one: u from the top down, v round it (0 = forwards)
    return outward(grid([[(c[0] + g * r[0] * np.sin(u) * np.cos(v), c[1] + g * r[1] * np.cos(u), c[2] + g * r[2] * np.sin(u) * np.sin(v)) for v in np.linspace(v0, v1, 2 * n)] for u in np.linspace(u0, u1, n)], slot))

# ── body ──
def arches(b, wheels, depth=.05, size=.035):                       # wheel arches (x, y, radius) with a lip turned inwards
    for x, y, R in wheels:
        h = b.cut(arch(x, y, R), size=size); E = b.rim(h); rest = b.T[~h]; have = {(int(t[(i + 1) % 3]), int(t[i])) for t in rest for i in range(3)}; b.drop(h); E = np.array([e for e in E if e in have])
        a, c = b.P[E[:, 0]], b.P[E[:, 1]]; k = len(a); q = np.arange(k); inn = np.array([0, 0, -depth]); b.add(Mesh(np.vstack([a, c, a + inn, c + inn]), None, np.vstack([np.c_[q, q + k, q + 2 * k], np.c_[q + k, q + 3 * k, q + 2 * k]]), "black"))
def rolled(b, f, shift, wall="duct", floor="duct", roll=.009, drop=(0, -.006, 0), size=.022, edge="inner"):      # an opening with a rounded, body coloured edge: f is a cutting function, shift(P, N) the way in
    h = b.cut(lambda P: f(P) - roll, "x", size=size); b.pocket(h, move(*drop), edge, edge, soft=True); h = b.cut(f, "x", size=size); b.pocket(h, shift, wall, floor, soft=True)

# ── cabin ──
def lining(c, keep, thick=.016, n=700):                            # the roof from inside; call it in canopy() before c.clean(). keep: which triangles, by their middle
    q = c.take(~np.isin(c.S, ["window"]) & keep(c.mid())); return simplify(Mesh(q.P - thick * q.N, -q.N, q.T[:, ::-1], "trim"), n, .05, 1.2, .3)
def tub(rim, y1, y0=.17):                                         # walls that hang from the edge of the opening: rim is a path of (x, z), y1(x) its height
    return facing(grid([[(x, y0 + (float(y1(x)) - y0) * t, z - .05 * (1 - t)) for t in (0, .5, 1)] for x, z in rim], "trim"), (.4, .6, 0))
def dash(foot, zs, x=1.02, y=.760):                               # foot(z): x of the bottom of the windscreen; x, y: the top of the dash nearest the driver
    rows = []
    for z in zs: f = float(foot(z)) - .045; rows.append([(f, y - .048, z), ((f + x) / 2, y - .012, z), (x, y, z), (x - .055, y - .012, z), (x - .080, y - .045, z), (x - .075, y - .10, z), (x - .045, y - .20, z), (x - .02, y - .34, z)])
    return facing(grid(rows, "dash"), (x - .12, 3, 0))
def seat(dx=0, dy=0, z=.30, harness="orange"):                    # a racing shell; its hip point is near (0, .43), the top of the headrest at (-.215, 1.005)
    m = Mesh(); spine = path((.60, .39), (.34, .315), (.14, .315), (.03, .43), (-.07, .64), (-.155, .82), (-.205, .96), (-.215, 1.005), n=3); k = np.linspace(0, 1, len(spine)); wide = curve([(0, .19), (.4, .215), (.7, .235), (.82, .20), (.92, .135), (1, .115)]); lug = curve([(0, .05), (.35, .085), (.7, .11), (.85, .06), (1, .03)]); d = unit(np.gradient(spine, axis=0)); rows = []
    for (x, y), (ex, ey), t in zip(spine, d, k): rows.append([(x + ey * float(lug(t)) * abs(a) ** 2.6, y - ex * float(lug(t)) * abs(a) ** 2.6, z + a * float(wide(t))) for a in (-1.06, -1, -.88, -.7, -.4, 0, .4, .7, .88, 1, 1.06)])
    m.add(facing(grid(rows, "seat"), (3, 3, .3)))
    for q in (z - .075, z + .075) if harness else (): m.add(blade(np.array([(-.115, .83, q - .022), (.035, .56, q - .022), (.17, .37, q - .015)]), np.array([(-.115, .83, q + .022), (.035, .56, q + .022), (.17, .37, q + .015)]), .006, harness))
    m.P = m.P + [dx, dy, 0]; return m
def driver(dx=0, dy=0, s=-.30, band="orange"):                    # the driver and the steering wheel, for `one` (not mirrored). s: z of the seat, negative = left; dx, dy as for the seat
    one = Mesh(); ring = lambda x, y, r, t: (x - .30 * r * np.sin(t), y + .95 * r * np.sin(t), s + r * np.cos(t))
    one.add(tube([ring(.545, .735, .145, t) for t in np.linspace(0, 2 * np.pi, 33)], .014, "dark", 8, caps=False)); one.add(blade(np.array([(.535, .765, s - .13), (.535, .765, s + .13)]), np.array([(.565, .690, s - .13), (.565, .690, s + .13)]), .018, "dash")); one.add(tube([(.55, .73, s), (.96, .62, s)], .025, "dark", 8))
    head, size = (.050, .905, s), (.138, .128, .118); one.add(ball(head, size, "white")); one.add(ball(head, size, "glass", 1.18, 1.72, -1.15, 1.15, 8, 1.02)); one.add(ball(head, size, band, .05, .32, 0, 2 * np.pi, 6, 1.012))
    one.add(tube(path((.13, .36, s), (.05, .50, s), (-.005, .66, s), (.005, .78, s), (.03, .85, s)), list(np.interp(np.linspace(0, 1, 21), [0, .3, .65, .85, 1], [.13, .135, .150, .095, .055])), "suit", 14, 1.25))
    for e in (1, -1): one.add(tube(path((.00, .755, s + e * .165), (.14, .60, s + e * .225), (.36, .655, s + e * .195), (.52, .755, s + e * .145)), [.058] * 6 + [.046] * 5 + [.036] * 5, "suit", 10)); one.add(ball((.525, .755, s + e * .143), (.045, .045, .035), "dark", n=7)); one.add(tube(path((.16, .38, s + e * .08), (.55, .50, s + e * .10), (.95, .33, s + e * .10)), .068, "suit", 10))
    one.P = one.P + [dx, dy, 0]; return one
def wiper(top, arm, rubber):                                      # both are paths of (x, z), for `one`. Keep it well behind the foot of the glass: the game takes the bonnet's height just ahead of head["wsX"] and seats the driver's view by it
    m = Mesh(); on = lambda pts, h: [np.array([x, top(x, abs(z)) + h, z]) for x, z in pts]; m.add(tube(on(arm, .012), .008, "dark", 6)); return m.add(tube([p + [0, .004, 0] for p in on(rubber, .006)], .006, "dark", 6))

# ── lamps ──
def frame(look):                                                  # two directions across a lamp that looks along `look`
    look = unit(np.array([look], float))[0]; right = unit(np.cross([0, 1, 0], look)); return look, right, np.cross(look, right)
def beam(c, look, r=.031):                                        # a projector behind its round lens, for fine; c: middle of its front edge
    look, right, over = frame(look); k = r / .031; m = tube([c + k * .014 * look, c + k * .019 * look], [k * .0255, k * .0235], "dark", 18)
    return m.add(outward(grid([[c + k * (.017 * look + .021 * (np.sin(u) * (np.cos(v) * right + np.sin(v) * over) + .75 * np.cos(u) * look)) for v in np.linspace(0, 2 * np.pi, 16, endpoint=False)] for u in (.05, .5, 1.0, 1.57)], "lens", closed=True)))
def collar(c, look, r=.031): look = frame(look)[0]; k = r / .031; return outward(tube([c - k * .02 * look, c + k * .012 * look, c + k * .016 * look], [r, r, k * .027], "steel", 20))      # the bright barrel round it
def cup(c, look, r=.0125):                                        # a small light in its own bright cup, for fine
    look, right, over = frame(look); k = r / .0125; ring = lambda q, d: [c + k * (d * look + q * (np.cos(t) * right + np.sin(t) * over)) for t in np.linspace(0, 2 * np.pi, 8, endpoint=False) + np.pi / 8]
    return grid([ring(.0125, .016), ring(.0105, .016), ring(.0055, .002)], "steel", closed=True).add(tube([c, c + k * .004 * look], k * .0055, "lamp", 8))

# ── brakes, for wheel(): z is half the tyre's width ──
def brake(z, R=.198, r=.118, grooves=24):                         # a vented disc with curved grooves (0: none) and its bell
    m = lathe([(R, z - .134), (R, z - .124), (R - .004, z - .123), (R - .004, z - .115), (R, z - .114), (R, z - .104), (r + .002, z - .104), (r, z - .100)], "disc", 48).add(lathe([(r, z - .100), (r - .010, z - .088), (.040, z - .086)], "bell", 30)); a = r + .012
    for q in range(grooves): t = q * 2 * np.pi / grooves; m.add(outward(grid([[(p * np.cos(t + b + (p - a) * 3.2), p * np.sin(t + b + (p - a) * 3.2), z - .1032) for b in (-.010, .010)] for p in (a, (a + R - .008) / 2, R - .008)], "dark")))
    return m
def caliper(z, R=.198, rear=False):                               # sits just outside the bell, at the back of the front disc and the front of the rear one
    a = np.linspace(-.42, .42, 7) + (0 if rear else np.pi); return flat(outward(grid([[(r * np.cos(t), r * np.sin(t), q) for r, q in ((R - .083, z - .155), (R - .083, z - .082), (R - .048, z - .072), (R + .010, z - .082), (R + .010, z - .155))] for t in a], "caliper", closed=True, caps=True)))

def lettering(word, shear=.25, bold=.02, res=4):                  # flat text, 1 high: points (u, v) and triangles, to be placed on the car
    import bpy
    cu = bpy.data.curves.new("t", "FONT"); cu.body = word; cu.size = 1; cu.offset = bold; cu.shear = shear; cu.resolution_u = res; me = bpy.data.objects.new("t", cu).to_mesh(); me.calc_loop_triangles()
    return np.array([v.co[:2] for v in me.vertices]), np.array([t.vertices[:] for t in me.loop_triangles])

# materials the shared parts need; add the car's own, and change any of these where the car differs: MATS = {**PC_MATS, "paint": ..., ...}
PC_MATS = {"black": dict(c="#0b0c0e", r=.38, m=.05), "carbon": dict(c="#131417", r=.40, m=.05, carbon=1), "dark": dict(c="#050506", r=.9, m=0), "mesh": dict(c="#0c0d0f", r=.6, m=.2, mesh=1), "duct": dict(c="#0e0f11", r=.30, m=.05, carbon=1), "housing": dict(c="#33373d", r=.32, m=.55), "lens": dict(c="#c8d4e0", r=.05, m=.9), "trim": dict(c="#23262b", r=.85, m=0), "dash": dict(c="#1a1c20", r=.75, m=0), "seat": dict(c="#2e3238", r=.8, m=0), "cage": dict(c="#3c4046", r=.45, m=.2), "suit": dict(c="#4a5059", r=.85, m=0), "window": dict(c="#0A1420", r=.04, m=0), "bell": dict(c="#3a3d42", r=.4, m=.5), "edge": dict(c="#1b1d21", r=.3, m=.1),
    "glass": dict(c="#0A1420", r=.07, m=.12), "orange": dict(c="#F2690D", r=.4, m=0), "red": dict(c="#c4151c", r=.35, m=0), "tyre": dict(c="#17181A", r=.85, m=0), "white": dict(c="#eeeeec", r=.5, m=0), "nut": dict(c="#8d9298", r=.35, m=.6), "steel": dict(c="#B9BEC4", r=.24, m=1), "steel2": dict(c="#7c7f84", r=.38, m=.9), "disc": dict(c="#a3a8ae", r=.34, m=.55),
    "caliper": dict(c="#34373c", r=.4, m=.3), "lamp": dict(c="#ffffff", r=.1, m=0), "tail": dict(c="#8e0a10", r=.25, m=.1), "tail2": dict(c="#d4141c", r=.2, m=.1), "mirror": dict(c="#17181b", r=.35, m=.05), "cover": dict(c="#dce8f0", r=.05, m=0)}
