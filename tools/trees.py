"""Trees, bush and grass as light meshes with photo leaves (tools/leaves.py first): blender -b -P tools/trees.py
Crown = clumps of leaf cards on real branches; vertex colour = shade inside the crown, normals = shape of the clump, so light falls on it like on a round crown"""
import bpy, math, random, os
from mathutils import Vector as V, Matrix as M
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'assets/kit/'); bpy.ops.wm.read_factory_settings(use_empty=True)
ss = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(max(0, min(1, (x - a) / (b - a))))
class T:
    def __init__(s, seed): s.v, s.f, s.c, s.u, s.n, s.m = [], [], [], [], [], []; s.r = random.Random(seed)
    def quad(s, p, c, uv, n, m): k = len(s.v); s.v += p; s.f.append(tuple(range(k, k + len(p)))); s.c += c if isinstance(c, list) else [c] * len(p); s.u += uv; s.n += n if isinstance(n, list) else [n] * len(p); s.m.append(m)
    def tube(s, pts, rs, sides, c=1., m='Bark', rep=None):
        """bark tube through points; shares no corners, but has round normals"""
        R = []; a = None; L = 0; rep = rep or max(1, round(rs[0] * 6.3 / .9))
        for i, p in enumerate(pts):
            d = (pts[min(i + 1, len(pts) - 1)] - pts[max(i - 1, 0)]).normalized(); a = (a - d * a.dot(d)).normalized() if a else d.orthogonal().normalized(); b = d.cross(a); L += (p - pts[i - 1]).length if i else 0; R.append(([(a * math.cos(j * math.tau / sides) + b * math.sin(j * math.tau / sides)) for j in range(sides + 1)], p, rs[i], L))
        for i in range(len(R) - 1):
            A, p, r, l = R[i]; B, q, r2, l2 = R[i + 1]
            for j in range(sides): s.quad([p + A[j] * r, p + A[j + 1] * r, q + B[j + 1] * r2, q + B[j] * r2], (c, c, c, 1), [(j / sides * rep, l), ((j + 1) / sides * rep, l), ((j + 1) / sides * rep, l2), (j / sides * rep, l2)], [A[j], A[j + 1], B[j + 1], B[j]], m)
    def card(s, p, up, side, w, h, k, n, m, cell=None, warm=0., cols=2, rows=2):
        i = cell if cell is not None else s.r.randrange(cols * rows); x, y = i % cols / cols, i // cols / rows; e, g = 1 / cols, 1 / rows; a = side * w / 2; b = up * h; lo = k * .6; f = lambda q: (q * (1 + warm), q, q * (1 - warm), 1)
        s.quad([p - a, p + a, p + a + b, p - a + b], [f(lo), f(lo), f(k), f(k)], [(x, y), (x + e, y), (x + e, y + g), (x, y + g)], n, m)
    def save(s, name):
        me = bpy.data.meshes.new(name); me.from_pydata(s.v, [], s.f); names = sorted(set(s.m)); [me.materials.append(bpy.data.materials.get(n) or bpy.data.materials.new(n)) for n in names]; me.polygons.foreach_set('material_index', [names.index(m) for m in s.m]); uv = me.uv_layers.new(name='UV').data; co = me.color_attributes.new('Col', 'FLOAT_COLOR', 'CORNER').data
        for k in range(len(s.v)): uv[k].uv = s.u[k]; co[k].color = s.c[k]
        me.polygons.foreach_set('use_smooth', [True] * len(me.polygons)); me.normals_split_custom_set([tuple(n) for n in s.n]); o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o)
        for q in bpy.data.objects: q.select_set(q is o)
        bpy.context.view_layer.objects.active = o; me.calc_loop_triangles(); bpy.ops.export_scene.gltf(filepath=OUT + name + '.glb', use_selection=True, export_vertex_color='ACTIVE', export_all_vertex_colors=False, export_animations=False, export_image_format='NONE'); z = [q.z for q in s.v]; x = [abs(q.x) for q in s.v]; print('KIT', name, len(me.loop_triangles), 'tris, high', round(max(z), 2), 'wide', round(max(x) * 2, 2)); bpy.data.objects.remove(o)
def bez(a, b, c, n): return [a * (1 - t) ** 2 + b * 2 * t * (1 - t) + c * t * t for t in [i / n for i in range(n + 1)]]
def tree(name, leaf, H, seed, trunk, fork, rad, low, clumps, cards, size, rc, droop=0., gap=.62, warm=0.):
    """fork: height of the first fork, rad: half width of the crown, low: lowest leaves, rc: size of a clump"""
    s = T(seed); r = s.r; wob = V((r.uniform(-.35, .35), r.uniform(-.35, .35), 0)); top = V((wob.x, wob.y, fork)); c0 = V((wob.x * .6, wob.y * .6, (H + low) / 2)); E = V((rad, rad, (H - low) / 2)); el = lambda p: V(((p.x - c0.x) / E.x, (p.y - c0.y) / E.y, (p.z - c0.z) / E.z)).length
    tp = bez(V((0, 0, -.15)), V((wob.x * -.4, wob.y * -.4, fork * .55)), top, 6); s.tube(tp, [trunk * (1.55 if i == 0 else 1.12 if i == 1 else 1 - .05 * i) for i in range(7)], 10)
    cl = []; tries = 0
    while len(cl) < clumps and tries < 9000:
        tries += 1; a = r.uniform(0, math.tau); z = r.uniform(-.8, 1); q = r.uniform(.45, 1.) ** .5; w = math.sqrt(max(0, 1 - z * z)); k = (1 - rc / rad * .75) * q; p = c0 + V((math.cos(a) * w * E.x, math.sin(a) * w * E.y, z * E.z)) * k * r.uniform(.86, 1.06)
        if all((p - o).length > rc * gap * 2 * (1 - tries / 14000) for o, _ in cl): cl.append((p, rc * r.uniform(.72, 1.18)))
    n = 5; limbs = []                                             # main limbs, every clump hangs on the nearest one
    for i in range(n): a = i * math.tau / n + r.uniform(-.4, .4); e = c0 + V((math.cos(a) * E.x * .42, math.sin(a) * E.y * .42, E.z * r.uniform(-.1, .35))) if i else c0 + V((0, 0, E.z * .45)); b = bez(top - V((0, 0, r.uniform(0, fork * .18))), (top + e) / 2 + V((e.x - top.x, e.y - top.y, 0)) * .22, e, 5); limbs.append(b); s.tube(b, [trunk * .62 * (1 - .13 * j) for j in range(6)], 6, .85)
    for p, q in cl: b = min((l[j] for l in limbs for j in range(1, 6)), key=lambda o: (o - p).length + (.8 if o.z > p.z else 0)); m = bez(b, (b + p) / 2 + V((r.uniform(-.25, .25), r.uniform(-.25, .25), .25)), p + V((0, 0, q * .3)), 3); s.tube(m, [trunk * .24, trunk * .17, trunk * .11, trunk * .04], 4, .75)
    vol = sum(q * q for _, q in cl)
    for p, q in cl:
        for i in range(round(cards * q * q / vol)):
            d = V((r.gauss(0, 1), r.gauss(0, 1), r.gauss(.12, 1))).normalized(); t = r.uniform(.25, 1.) ** .5; o = p + V((d.x * q, d.y * q, d.z * q * .78)) * t; cen = (o - c0); cen = V((cen.x / E.x, cen.y / E.y, cen.z / E.z))
            nor = (d * .62 + cen.normalized() * .55 + V((0, 0, .18))).normalized(); up = (d * .75 + V((r.uniform(-.7, .7), r.uniform(-.7, .7), r.uniform(-.5, .6) - droop))).normalized(); side = up.cross(V((r.uniform(-1, 1), r.uniform(-1, 1), r.uniform(-1, 1)))).normalized(); w = size * r.uniform(.75, 1.2)
            sh = (.42 + .58 * ss(.30, .98, el(o))) * (.62 + .38 * ss(-.8, .55, d.z)) * (.72 + .28 * t) * r.uniform(.96, 1.05) * 1.1; s.card(o - up * w * .45, up, side, w, w, sh, nor, 'Leaf_' + leaf, None, warm + r.uniform(-.03, .05))
    s.save(name)
tree('tree1', 'neem', 8.2, 3, .25, 2.3, 3.7, 1.9, 27, 1120, 1.0, 1.0, .25, .82); tree('tree2', 'broad', 9.0, 8, .33, 2.5, 4.2, 2.1, 27, 1160, 1.05, 1.15, .0, .82); tree('tree3', 'dry', 5.9, 21, .15, 1.3, 3.3, 1.8, 24, 760, .9, .66, -.1, .95)
def palm():
    s = T(4); r = s.r; H = 6.6; P = [V((.10 * math.sin(i * .35), .012 * i * i / 6, -.1 + (H + .1) * i / 15)) for i in range(16)]; s.tube(P, [.25 if i == 0 else .20 - .002 * i + .012 * (i % 2) for i in range(16)], 10, .9, 'Bark_palm', 1)
    at = lambda z: P[min(14, int((z + .1) / (H + .1) * 15))].lerp(P[min(14, int((z + .1) / (H + .1) * 15)) + 1], (z + .1) / (H + .1) * 15 % 1)
    for i in range(170):                                          # old foot of every leaf that was cut off
        z = .5 + (H - .45) * i / 170; a = i * 2.39996; o = V((math.cos(a), math.sin(a), 0)); t = V((-math.sin(a), math.cos(a), 0)); c = at(z); w = .072 * r.uniform(.8, 1.2); h = .17 * r.uniform(.8, 1.25); k = r.uniform(.55, 1.05) * (1 + .25 * i / 170); b = c + o * .185; tip = c + o * (.225 + .04 * i / 170 + r.uniform(-.012, .02)) + V((0, 0, h)); col = [(k * .55,) * 3 + (1,)] * 2 + [(k * 1.15, k * 1.05, k * .9, 1)] * 2; e = t * w * .8; u = [(a, 0), (a + .15, 0), (a + .13, .2), (a, .2)]
        s.quad([b - t * w, b + t * w, tip + e, tip - e], col, u, (o + V((0, 0, -.25))).normalized(), 'Bark_palm'); s.quad([tip - e, tip + e, b + e + V((0, 0, h * .95)), b - e + V((0, 0, h * .95))], (k * 1.3, k * 1.15, k * .9, 1), u, V((0, 0, 1)), 'Bark_palm')
    head = P[-1]; N = 48
    for i in range(N):
        g = i / N; a = i * 2.39996 + r.uniform(-.12, .12); dead = i >= N - 7; el = 1.42 - 1.75 * g + r.uniform(-.1, .1) if not dead else -.75 + r.uniform(-.25, .15); L = (2.3 + 1.0 * ss(0, .3, g)) * r.uniform(.9, 1.08) * (.72 if dead else 1); q = head + V((math.cos(a), math.sin(a), 0)) * .10 + V((0, 0, .15 * (1 - g))); n = 6; W = .46 * r.uniform(.9, 1.1); pts = [q]; dirs = []; tw = r.uniform(-.35, .35)
        for j in range(n): e = max(-1.45, el - (.10 + .42 * (1 - g * .3)) * (j / n) ** 1.3 * 1.9 * (.6 if g < .1 else 1)); d = V((math.cos(a) * math.cos(e), math.sin(a) * math.cos(e), math.sin(e))); dirs.append(d); pts.append(pts[-1] + d * L / n)
        side = V((-math.sin(a), math.cos(a), 0)); k = r.uniform(.78, 1.12) * (.62 + .45 * ss(.95, .15, g)); col = lambda t: (k * (.62 + .45 * t),) * 3 + (1,) if not dead else (k * 1.25, k * .85, k * .5, 1)
        for j in range(n):
            d, d2 = dirs[j], dirs[min(j + 1, n - 1)]; u1, u2 = side.cross(d) * -1, side.cross(d2) * -1; u1 = u1 if u1.z > 0 or dead else -u1; u2 = u2 if u2.z > 0 or dead else -u2
            for z in (-1, 1): o1, o2 = side * z * W + u1 * (.18 + tw * z * .5), side * z * W + u2 * (.18 + tw * z * .5); nn = (u1 + side * z * -.35 + d * .15).normalized(); s.quad([pts[j], pts[j] + o1, pts[j + 1] + o2, pts[j + 1]], [col(j / n), col(j / n), col((j + 1) / n), col((j + 1) / n)], [(.5, j / n), (.5 + z * .5, j / n), (.5 + z * .5, (j + 1) / n), (.5, (j + 1) / n)], nn, 'Leaf_palm')
    s.save('palm')
palm()
s = T(9); r = s.r
for i in range(120): a = r.uniform(0, 6.3); q = r.uniform(.1, .62); z = r.uniform(0, .62) * (1 - q * .6); o = V((math.cos(a) * q, math.sin(a) * q, z)); d = (o + V((0, 0, .15))).normalized(); up = (d + V((r.uniform(-.5, .5), r.uniform(-.5, .5), r.uniform(0, .7)))).normalized(); side = up.cross(V((r.uniform(-1, 1), r.uniform(-1, 1), .3))).normalized(); s.card(o - up * .12, up, side, .6, .6, (.35 + .65 * ss(0, .5, z + q * .3)) * r.uniform(.8, 1.1), (d + V((0, 0, .4))).normalized(), 'Leaf_neem' if i % 3 else 'Leaf_dry', None, .05)
s.save('shrub'); s = T(12); r = s.r
for i in range(14): a = r.uniform(0, 6.3); q = r.uniform(0, .26); o = V((math.cos(a) * q, math.sin(a) * q, -.03)); up = V((math.cos(a) * .3, math.sin(a) * .3, 1)).normalized(); b = a + r.uniform(-1, 1); s.card(o, up, V((-math.sin(b), math.cos(b), 0)), r.uniform(.3, .45), r.uniform(.28, .6), r.uniform(.8, 1.15), V((math.cos(a) * .3, math.sin(a) * .3, 1)).normalized(), 'Leaf_grass', None, .05, 4, 1)
s.save('tuft')
