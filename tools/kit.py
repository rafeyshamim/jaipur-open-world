"""Everything small that stands in the city, as light meshes: blender -b -P tools/kit.py
Blender axes: x to the right, -y out of the wall / towards the road, z up. Colour alpha: 1 own colour, .5 wall colour, .25 random cloth colour, 0 glows at night"""
import bpy, math, random, os
from mathutils import Vector as V, Matrix as M
A = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'assets'); OUT = A + '/kit/'
lin = lambda h: tuple((c / 12.92 if c <= .04045 else ((c + .055) / 1.055) ** 2.4) for c in (int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)))
WALL = (1, 1, 1, .5); CLOTH = (1, 1, 1, .25); C = lambda h, a=1.: (*lin(h), a); WHITE = C('ece6da'); WOOD = C('5a3a22'); DARK = C('17130f'); GLASS = C('2a2a28', .75); STEEL = C('8b8f92'); IRON = C('2e3033'); STONE = C('b7a58c'); CONC = C('a39c92'); PINK = C('c9785f'); BLACK = C('141414'); GREENP = C('3a6b57')
class B:
    def __init__(s): s.v, s.f, s.c, s.u, s.m = [], [], [], [], []; s.t = M.Identity(4)
    def face(s, p, c, m='Kit', uv=None):
        p = [s.t @ V(q) for q in p]; n = (p[1] - p[0]).cross(p[2] - p[0]); a = max(range(3), key=lambda i: abs(n[i])); ax = [i for i in range(3) if i != a]; k = len(s.v); s.v += p; s.f.append(tuple(range(k, k + len(p)))); s.c.append(c); s.m.append(m); s.u.append(uv or [(q[ax[0]], q[ax[1]]) for q in p])
    def box(s, x0, y0, z0, x1, y1, z1, c, skip='', m='Kit'):
        P = [(x, y, z) for z in (z0, z1) for y in (y0, y1) for x in (x0, x1)]
        for k, q in dict(b=(0, 2, 3, 1), t=(4, 5, 7, 6), f=(0, 1, 5, 4), k=(3, 2, 6, 7), l=(2, 0, 4, 6), r=(1, 3, 7, 5)).items():
            if k not in skip: s.face([P[i] for i in q], c, m)
    def cyl(s, p, q, r, c, n=8, r2=None, cap=True, m='Kit'):
        p, q = V(p), V(q); d = (q - p).normalized(); a = d.orthogonal().normalized(); b = d.cross(a); r2 = r if r2 is None else r2; R = lambda o, r: [o + (a * math.cos(i * math.tau / n) + b * math.sin(i * math.tau / n)) * r for i in range(n)]; P, Q = R(p, r), R(q, r2)
        for i in range(n): j = (i + 1) % n; s.face([P[i], P[j], Q[j], Q[i]], c, m, [(i / n * 2, 0), ((i + 1) / n * 2, 0), ((i + 1) / n * 2, (q - p).length), (i / n * 2, (q - p).length)])
        if cap: s.face(P[::-1], c, m); s.face(Q, c, m)
    def ball(s, o, r, c, n=8, k=5, z0=-1., sz=1.):
        o = V(o); P = [[o + V((math.cos(i * math.tau / n) * math.cos(a), math.sin(i * math.tau / n) * math.cos(a), math.sin(a) * sz)) * r for i in range(n)] for a in [math.asin(z0) + (math.pi / 2 - math.asin(z0)) * j / k for j in range(k + 1)]]
        for j in range(k):
            for i in range(n): q = (i + 1) % n; s.face([P[j][i], P[j][q], P[j + 1][q], P[j + 1][i]] if j < k - 1 else [P[j][i], P[j][q], P[j + 1][i]], c)
    def arch(s, w, h, y, c, z0=0, W=3., Ht=3.15, spring=.62, n=5, x0=0):
        """wall panel W x Ht with a pointed cusped opening w x h"""
        zs = z0 + h * spring; pts = [(-w / 2, z0), (-w / 2, zs)]
        for i in range(1, n * 2): t = i / (n * 2); a = t * math.pi; r = 1 + .05 * abs(math.sin(a * 5)); pts.append((-w / 2 * math.cos(a) * r if abs(math.cos(a)) < .97 else -w / 2 * math.cos(a), zs + (h * (1 - spring)) * (math.sin(a) ** .8) * (1 if i != n else 1.1)))
        pts += [(w / 2, zs), (w / 2, z0)]; top = [(max(-W / 2, min(W / 2, p[0] * W / w)), Ht) for p in pts]
        L = [(-W / 2, z0)] + [(-W / 2, zs)]; 
        s.face([(x0 - W / 2, y, z0), (x0 - w / 2, y, z0), (x0 - w / 2, y, zs), (x0 - W / 2, y, zs)], c); s.face([(x0 + w / 2, y, z0), (x0 + W / 2, y, z0), (x0 + W / 2, y, zs), (x0 + w / 2, y, zs)], c); k = pts[1:-1]; m = len(k) // 2
        s.face([(x0 - W / 2, y, zs), (x0 + k[0][0], y, k[0][1]), (x0 - W / 2, y, Ht)], c); s.face([(x0 + k[-1][0], y, k[-1][1]), (x0 + W / 2, y, zs), (x0 + W / 2, y, Ht)], c)
        for i in range(len(k) - 1):
            e = -W / 2 if i < m else W / 2; s.face([(x0 + k[i][0], y, k[i][1]), (x0 + k[i + 1][0], y, k[i + 1][1]), (x0 + e, y, Ht)], c)
        s.face([(x0 + k[m][0], y, k[m][1]), (x0 + W / 2, y, Ht), (x0 - W / 2, y, Ht)], c); return [(x0 + a, b) for a, b in pts]
    def rim(s, pts, y0, y1, c, t=.0):
        for a, b in zip(pts[:-1], pts[1:]): s.face([(a[0], y0, a[1]), (b[0], y0, b[1]), (b[0], y1, b[1]), (a[0], y1, a[1])], c)
    def line(s, pts, y, w, c):
        """raised painted border that follows the opening"""
        cx = (pts[0][0] + pts[-1][0]) / 2; g = lambda p, k: (cx + (p[0] - cx) * (1 + k / max(.2, abs(pts[0][0] - cx))), p[1] + (k if p[1] > pts[0][1] + .2 else 0) * .8)
        for a, b in zip(pts[:-1], pts[1:]): p, q, r, t = g(a, .06), g(b, .06), g(b, .06 + w), g(a, .06 + w); s.face([(p[0], y, p[1]), (q[0], y, q[1]), (r[0], y, r[1]), (t[0], y, t[1])][::-1], c)
    def save(s, name, smooth=False, fix=True):
        me = bpy.data.meshes.new(name); me.from_pydata(s.v, [], s.f); names = sorted(set(s.m)); [me.materials.append(bpy.data.materials.get(n) or bpy.data.materials.new(n)) for n in names]; me.polygons.foreach_set('material_index', [names.index(m) for m in s.m]); uv = me.uv_layers.new(name='UV').data; co = me.color_attributes.new('Col', 'FLOAT_COLOR', 'CORNER').data; k = 0
        for c, u in zip(s.c, s.u):
            for q in u: uv[k].uv = q; co[k].color = c; k += 1
        o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o)
        import bmesh; bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=.0004); bm.to_mesh(me); bm.free()
        if smooth: me.polygons.foreach_set('use_smooth', [True] * len(me.polygons)); me.set_sharp_from_angle(angle=.7)
        out(o, name)
def out(o, name):
    for q in bpy.data.objects: q.select_set(q is o)
    bpy.context.view_layer.objects.active = o; me = o.data; me.calc_loop_triangles(); bpy.ops.export_scene.gltf(filepath=OUT + name + '.glb', use_selection=True, export_vertex_color='ACTIVE', export_all_vertex_colors=False, export_animations=False, export_image_format='NONE' if name not in KEEP else 'AUTO'); print('KIT', name, len(me.loop_triangles)); bpy.data.objects.remove(o)
KEEP = ()
rnd = random.Random(5)
bpy.ops.wm.read_factory_settings(use_empty=True)
def window(b, w=1.05, z0=.95, z1=2.25, frame=WHITE):
    b.box(-w / 2 - .09, -.07, z0 - .09, w / 2 + .09, .02, z0, frame, 'k'); b.box(-w / 2 - .09, -.07, z1, w / 2 + .09, .02, z1 + .09, frame, 'k')
    for x in (-w / 2 - .09, w / 2): b.box(x, -.07, z0, x + .09, .02, z1, frame, 'k')
    b.face([(-w / 2, -.012, z0), (w / 2, -.012, z0), (w / 2, -.012, z1), (-w / 2, -.012, z1)], GLASS)
    for x in (-w / 2, -.02, w / 2 - .05): b.box(x, -.035, z0, x + .05, -.012, z1, WOOD, 'k')
    b.box(-w / 2, -.035, z1 - .42, w / 2, -.012, z1 - .37, WOOD, 'k')
    for i in range(6): x = -w / 2 + w * (i + .5) / 6; b.box(x - .008, -.055, z0, x + .008, -.043, z1, IRON, 'kbt')
def hood(b, w, z, d=.55, c=WALL):
    b.face([(-w / 2, 0, z + .12), (-w / 2, -d, z), (w / 2, -d, z), (w / 2, 0, z + .12)], c); b.face([(-w / 2, 0, z + .04), (w / 2, 0, z + .04), (w / 2, -d, z - .07), (-w / 2, -d, z - .07)], c); b.box(-w / 2, -d - .01, z - .07, w / 2, -d, z, WHITE, 'k'); b.face([(-w / 2, 0, z + .12), (-w / 2, 0, z + .04), (-w / 2, -d, z - .07), (-w / 2, -d, z)], c); b.face([(w / 2, 0, z + .04), (w / 2, 0, z + .12), (w / 2, -d, z), (w / 2, -d, z - .07)], c)
b = B(); window(b); b.save('win')
b = B(); window(b); hood(b, 1.7, 2.42); [b.box(x - .05, -.3, 2.12, x + .05, 0, 2.38, WALL, 'k') for x in (-.68, .68)]; b.save('winhood')
b = B(); b.box(-.74, -.1, 0, -.6, .02, 2.38, WHITE, 'k'); b.box(.6, -.1, 0, .74, .02, 2.38, WHITE, 'k'); b.box(-.74, -.1, 2.3, .74, .02, 2.45, WHITE, 'k'); b.box(-.8, -.45, -.3, .8, 0, .06, STONE, 'k'); b.box(-.8, -.75, -.4, .8, -.45, -.08, STONE, 'k')
for x0, x1 in ((-.6, -.01), (.01, .6)):
    b.box(x0, -.05, .06, x1, .0, 2.3, WOOD, 'k')
    for z0 in (.2, .9, 1.6): b.box(x0 + .08, -.075, z0, x1 - .08, -.05, z0 + .55, C('6d4a2c'), 'k')
b.cyl((-.06, -.1, 1.1), (-.06, -.1, 1.25), .015, C('b08d3a'), 6); b.save('door')
# jharokha: closed bay on brackets with curved bangla roof
b = B(); R = [(-.8, 0), (-.8, -.42), (-.42, -.78), (.42, -.78), (.8, -.42), (.8, 0)]
for (x0, y0), (x1, y1) in zip(R[:-1], R[1:]):
    b.face([(x0, y0, .55), (x1, y1, .55), (x1, y1, 1.0), (x0, y0, 1.0)], WALL); b.face([(x0 * 1.05, y0 * 1.05, 1.0), (x1 * 1.05, y1 * 1.05, 1.0), (x1 * 1.05, y1 * 1.05, 1.07), (x0 * 1.05, y0 * 1.05, 1.07)], WHITE); b.face([(x0 * .55, y0 * .4, .12), (x1 * .55, y1 * .4, .12), (x1, y1, .55), (x0, y0, .55)], WALL)
    d = V((x1 - x0, y1 - y0, 0)); L = d.length; b.t = M.Translation(((x0 + x1) / 2, (y0 + y1) / 2, 0)) @ M.Rotation(math.atan2(d.y, d.x), 4, 'Z'); p = b.arch(L * .68, 1.05, 0, WALL, 1.07, L, 2.35, .6, 4); b.line(p, -.012, .035, WHITE); b.rim(p, 0, .08, WHITE); b.face([(-L / 2, .08, 1.07), (L / 2, .08, 1.07), (L / 2, .08, 2.3), (-L / 2, .08, 2.3)], DARK)
    for i in range(1, 4): x = -L * .34 + L * .68 * i / 4; b.box(x - .01, .02, 1.07, x + .01, .04, 2.0, WOOD, 'kbt')
    b.t = M.Identity(4); e = 1.22; b.face([(x0, y0, 2.4), (x0 * e, y0 * e, 2.3), (x1 * e, y1 * e, 2.3), (x1, y1, 2.4)], WHITE); b.face([(x0, y0, 2.35), (x1, y1, 2.35), (x1 * e, y1 * e, 2.27), (x0 * e, y0 * e, 2.27)], WALL)
n = 8; P = [(-.8 + 1.6 * i / n, 2.42 + .42 * math.sin(math.pi * i / n) ** .7) for i in range(n + 1)]
for (xa, za), (xb, zb) in zip(P[:-1], P[1:]): b.face([(xa, -.72, za), (xb, -.72, zb), (xb, 0, zb + .1), (xa, 0, za + .1)], WALL); b.face([(xa, -.72, 2.4), (xb, -.72, 2.4), (xb, -.72, zb), (xa, -.72, za)], WALL)
for x in (-.3, 0, .3): b.cyl((x, -.36, 2.86), (x, -.36, 3.1), .035, C('c9a23f'), 5, .005)
b.save('jharokha')
b = B(); b.box(-1.3, -.95, -.12, 1.3, 0, .02, CONC, 'k')
for x in (-1.27, 1.27): b.box(x - .02, -.93, .02, x + .02, -.89, 1., IRON)
for z in (.12, .97): b.box(-1.29, -.92, z, 1.29, -.89, z + .03, IRON); [b.box(x - .012, -.92, z, x + .012, 0, z + .03, IRON) for x in (-1.28, 1.28)]
for i in range(18): x = -1.2 + i * .141; b.box(x - .007, -.912, .12, x + .007, -.898, .97, IRON, 'bt')
b.box(-.95, -.04, .02, -.05, .01, 2.1, WOOD, 'k'); b.box(.2, -.05, .9, 1.05, .01, 2.1, WHITE, 'k'); b.box(.27, -.055, .97, .98, -.05, 2.03, GLASS, 'k'); b.cyl((-1.2, -.7, 1.7), (1.2, -.7, 1.7), .006, IRON, 4)
for x, w in ((-.7, .5), (-.05, .4), (.6, .55)): b.face([(x - w / 2, -.7, 1.02), (x + w / 2, -.71, 1.04), (x + w / 2, -.7, 1.7), (x - w / 2, -.7, 1.7)], CLOTH); b.face([(x + w / 2, -.705, 1.04), (x - w / 2, -.695, 1.02), (x - w / 2, -.695, 1.7), (x + w / 2, -.695, 1.7)], CLOTH)
b.save('balcony')
def shop(b, W, baz):
    w = 2.5; h = 2.45; D = 2.6; z = .32; inn = C('8f8a7e'); b.face([(-w / 2, 0, z), (w / 2, 0, z), (w / 2, D, z), (-w / 2, D, z)], C('9b8c78')); b.face([(-w / 2, D, h), (w / 2, D, h), (w / 2, 0, h), (-w / 2, 0, h)], inn); b.face([(-w / 2, D, z), (w / 2, D, z), (w / 2, D, h), (-w / 2, D, h)], inn); b.face([(-w / 2, 0, z), (-w / 2, D, z), (-w / 2, D, h), (-w / 2, 0, h)], inn); b.face([(w / 2, D, z), (w / 2, 0, z), (w / 2, 0, h), (w / 2, D, h)], inn); b.box(-w / 2, -.03, 0, w / 2, .0, z, STONE, 'k'); b.box(-w / 2, -.42, 0, w / 2, -.03, .16, STONE, 'k')
    for k in range(4):                                                     # shelves full of goods on the back and one side
        zz = z + .25 + k * .47; b.box(-w / 2, D - .4, zz, w / 2, D, zz + .03, WOOD, 'k'); x = -w / 2 + .04
        while x < w / 2 - .2: q = .12 + rnd.random() * .2; e = .16 + rnd.random() * .22; b.box(x, D - .34, zz + .03, x + q - .015, D - .05, zz + .03 + e, CLOTH if rnd.random() < .6 else rnd.choice([C('b5452f'), C('d8a83a'), C('2f6f8f'), C('efe7d6'), C('4c7a45'), C('7a3f6c')]), 'kb'); x += q
        b.box(-w / 2, .3, zz, -w / 2 + .32, D - .4, zz + .03, WOOD, 'l'); y = .35
        while y < D - .7: q = .15 + rnd.random() * .2; b.box(-w / 2 + .02, y, zz + .03, -w / 2 + .28, y + q - .015, zz + .19 + rnd.random() * .2, rnd.choice([CLOTH, C('c8553d'), C('e9c46a'), C('457b9d'), C('f1ece0')]), 'bl'); y += q
    b.box(-.1, .5, z, w / 2 - .05, 1., z + .92, WOOD, 'b'); b.box(-.05, .55, z + .92, w / 2 - .1, .95, z + 1.08, GLASS, 'b'); b.box(-.45, .9, h - .06, .45, .98, h - .02, C('fff3d0', 0.), '')
    for x in (-.9, -.45, .05): b.face([(x, .12, 1.25), (x + .4, .12, 1.25), (x + .38, .1, h - .1), (x + .02, .1, h - .1)], CLOTH); b.face([(x + .4, .125, 1.25), (x, .125, 1.25), (x + .02, .105, h - .1), (x + .38, .105, h - .1)], CLOTH)
    return w, h, z
b = B(); w, h, z = shop(b, 3, 0)
for x in (-1.5, w / 2): b.box(x, -.06, 0, x + .25, .02, 3.12, CONC, 'k')
b.box(-1.25, -.16, h - .02, 1.25, .03, h + .22, STEEL, 'k'); b.box(-1.42, -.24, h + .1, 1.42, -.06, 3.08, IRON, 'k'); b.face([(-1.38, -.245, h + .14), (1.38, -.245, h + .14), (1.38, -.245, 3.04), (-1.38, -.245, 3.04)], (1, 1, 1, 1), 'Sign', [(0, 1), (1, 1), (1, 0), (0, 0)])
b.face([(-1.4, -.1, h + .1), (-1.4, -1.25, h - .32), (1.4, -1.25, h - .32), (1.4, -.1, h + .1)], CLOTH); b.face([(1.4, -.1, h + .09), (1.4, -1.25, h - .33), (-1.4, -1.25, h - .33), (-1.4, -.1, h + .09)], CLOTH); [b.cyl((x, -1.24, h - .33), (x, -.1, h - .3), .012, IRON, 4) for x in (-1.38, 1.38)]; b.save('shopfront')
b = B(); w, h, z = shop(b, 3, 1); p = b.arch(2.36, 2.3, -.1, WALL, z, 3., 3.15, .66, 6); b.rim(p, -.1, .02, WHITE); b.line(p, -.112, .05, WHITE); b.line([(x * 1.0, y) for x, y in p], -.108, .012, WALL)
for x in (-1.5, 1.38): b.box(x, -.16, 0, x + .12, -.1, 3.15, WALL, 'k')
for x in (-1.5, 1.18): b.box(x, -.1, 0, x + .32, .02, z, WALL, 'k')
b.box(-1.5, -.6, 3.02, 1.5, -.1, 3.1, WALL, ''); b.box(-1.5, -.62, 2.98, 1.5, -.6, 3.1, WHITE, 'k'); b.box(-1.12, -.2, 2.5, 1.12, -.11, 2.95, WHITE, 'k'); b.face([(-1.1, -.205, 2.52), (1.1, -.205, 2.52), (1.1, -.205, 2.93), (-1.1, -.205, 2.93)], (1, 1, 1, 1), 'Sign', [(0, 1), (1, 1), (1, 0), (0, 0)])
for s_ in (-1, 1):                                                          # white painted flowers beside the arch
    for a in range(6): t = a * math.tau / 6; b.face([(s_ * 1.27, -.112, 2.35), (s_ * 1.27 + math.cos(t) * .07, -.112, 2.35 + math.sin(t) * .07), (s_ * 1.27 + math.cos(t + .5) * .07, -.112, 2.35 + math.sin(t + .5) * .07)], WHITE)
b.save('bazshop')
b = B(); b.box(-.42, -.34, 0, .42, -.04, .56, C('d9d6cc'), 'k'); b.cyl((-.1, -.345, .28), (-.1, -.35, .28), .22, IRON, 14); [b.box(-.4, -.352, .06 + i * .055, .12, -.349, .066 + i * .055, STEEL, 'k') for i in range(9)]; [b.box(x, -.3, -.12, x + .04, 0, 0, IRON) for x in (-.3, .26)]; b.save('ac')
b = B(); n = 12; pr = [(.0, .0), (.52, .0), (.55, .06), (.52, .18), (.55, .3), (.52, .44), (.55, .58), (.52, .72), (.5, .86), (.24, 1.02), (.2, 1.1), (0, 1.12)]
for (r0, z0), (r1, z1) in zip(pr[:-1], pr[1:]):
    for i in range(n): a, c = i * math.tau / n, (i + 1) * math.tau / n; q = [(math.cos(a) * r0, math.sin(a) * r0, z0 + .12), (math.cos(c) * r0, math.sin(c) * r0, z0 + .12), (math.cos(c) * r1, math.sin(c) * r1, z1 + .12), (math.cos(a) * r1, math.sin(a) * r1, z1 + .12)]; b.face(q if r0 and r1 else q[1:] if not r0 else q[:3], BLACK)
b.box(-.6, -.6, 0, .6, .6, .12, CONC, 'b'); b.cyl((.5, 0, .2), (.9, 0, .2), .025, C('4a6f8a'), 5); b.cyl((.9, 0, .22), (.9, 0, 0), .025, C('4a6f8a'), 5); b.save('tank', True)
b = B(); b.cyl((0, 0, 0), (0, 0, .5), .025, STEEL, 6); b.t = M.Translation((0, -.05, .62)) @ M.Rotation(1.0, 4, 'X')
for k in range(3):
    for i in range(12): a, c = i * math.tau / 12, (i + 1) * math.tau / 12; f = lambda r, t: (math.cos(t) * r, math.sin(t) * r, r * r * .9); r0, r1 = k * .11, (k + 1) * .11; q = [f(r0, a), f(r1, a), f(r1, c), f(r0, c)]; q = q if k else q[:3]; b.face(q, C('b9bcbd')); b.face(q[::-1], C('a5a8a9'))
b.cyl((0, -.3, .08), (0, 0, .4), .008, STEEL, 4); b.box(-.03, -.03, .38, .03, .03, .46, WHITE); b.save('dish', True)
b = B(); r = .95; b.box(-1.1, -1.1, 0, 1.1, 1.1, .16, WALL, 'b')
for i in range(6): a = i * math.tau / 6; x, y = math.cos(a) * r, math.sin(a) * r; b.cyl((x, y, .16), (x, y, 1.75), .075, WALL, 6); a2 = a + math.tau / 6; m = V((x + math.cos(a2) * r, y + math.sin(a2) * r, 0)) / 2; L = r; b.t = M.Translation(m) @ M.Rotation(a + math.tau / 12 + math.pi / 2, 4, 'Z'); p = b.arch(L * .78, .75, 0, WALL, 1.2, L, 2.05, .4, 4); b.t = M.Identity(4)
for i in range(12): a, c = i * math.tau / 12, (i + 1) * math.tau / 12; f = lambda R, z, t: (math.cos(t) * R, math.sin(t) * R, z); b.face([f(.9, 2.1, a), f(1.4, 1.98, a), f(1.4, 1.98, c), f(.9, 2.1, c)], WHITE); b.face([f(.9, 2.05, c), f(1.4, 1.94, c), f(1.4, 1.94, a), f(.9, 2.05, a)], WALL)
pr = [(1., 2.05), (1.02, 2.3), (.95, 2.6), (.76, 2.88), (.45, 3.1), (.12, 3.22)]
for (r0, z0), (r1, z1) in zip(pr[:-1], pr[1:]):
    for i in range(16): a, c = i * math.tau / 16, (i + 1) * math.tau / 16; b.face([(math.cos(a) * r0, math.sin(a) * r0, z0), (math.cos(c) * r0, math.sin(c) * r0, z0), (math.cos(c) * r1, math.sin(c) * r1, z1), (math.cos(a) * r1, math.sin(a) * r1, z1)], WALL if i % 2 else WHITE)
b.cyl((0, 0, 3.18), (0, 0, 3.75), .06, C('c9a23f'), 6, .008); b.ball((0, 0, 3.32), .1, C('c9a23f'), 8, 4); b.save('chhatri')
b = B(); b.cyl((0, 0, 0), (0, 0, 8.2), .13, C('a8a196'), 8, .09); b.box(-.6, -.04, 7.3, .6, .04, 7.38, IRON); b.box(-.06, -.05, 6.75, .06, .05, 7.6, IRON)
for x in (-.52, -.2, .2, .52): b.cyl((x, 0, 7.38), (x, 0, 7.54), .035, C('8c5b3f'), 6)
for z_ in (7.4, 7.18, 6.96, 6.74): b.cyl((-.13, 0, z_), (.13, 0, z_), .03, C('e8e0d0'), 5)
b.box(-.2, -.32, 1.5, .2, -.12, 2.05, C('7c8285')); b.cyl((.07, -.1, 1.9), (.1, -.05, 7.2), .015, BLACK, 4); b.cyl((0, 0, 5.9), (0, 1.05, 6.35), .028, C('6c7276'), 6); b.box(-.11, .95, 6.3, .11, 1.5, 6.4, C('c9ccce')); b.face([(-.09, 1.46, 6.295), (.09, 1.46, 6.295), (.09, 1.0, 6.295), (-.09, 1.0, 6.295)], C('fff0d8', 0.)); b.save('pole')
b = B(); b.cyl((0, 0, 0), (0, 0, .5), .14, C('5b6064'), 8); b.cyl((0, 0, .5), (0, 0, 8.), .085, C('6c7276'), 8, .055); b.cyl((0, 0, 8.), (0, 1.7, 8.35), .04, C('6c7276'), 6); b.box(-.14, 1.35, 8.28, .14, 2.05, 8.4, C('c9ccce')); b.face([(-.11, 2.0, 8.275), (.11, 2.0, 8.275), (.11, 1.45, 8.275), (-.11, 1.45, 8.275)], C('ffe2b0', 0.)); b.save('lamp')
# ---- trees: branches + cards with leaf twigs
def twig(kind, seed, S=1024):
    import numpy as np; import colorsys; r = random.Random(seed); im = np.zeros((S, S, 4), 'f4'); Y, X = np.mgrid[0:S, 0:S]; base = {'neem': (.30, .39, .13), 'broad': (.20, .32, .11), 'dry': (.41, .44, .18), 'palm': (.27, .36, .14)}[kind]; im[..., :3] = [c ** 1 for c in base]
    def leaf(cx, cy, a, L, W_, sh):
        x0, x1, y0, y1 = [int(max(0, min(S, v))) for v in (cx - L, cx + L, cy - L, cy + L)]
        if x1 <= x0 or y1 <= y0: return
        x, y = X[y0:y1, x0:x1] - cx, Y[y0:y1, x0:x1] - cy; u = (x * math.cos(a) + y * math.sin(a)) / L; v = (-x * math.sin(a) + y * math.cos(a)) / W_; ins = (u > 0) & (u < 1) & (np.abs(v) < np.sin(np.clip(u, 0, 1) ** .75 * math.pi) ** .8); s_ = sh * (1 - .28 * (np.abs(v) < .1)) * (.85 + .3 * (v > 0)); c = im[y0:y1, x0:x1]; col = np.stack([b_ * s_ * (1 + .1 * q) for b_, q in zip(base, (r.uniform(-1, 1.6), r.uniform(-.5, .5), 0))], -1); c[ins] = np.concatenate([np.clip(col, 0, 1), np.ones(col.shape[:2] + (1,))], -1)[ins]
    def stem(x, y, a, L, w):
        for i in range(int(L)): x += math.cos(a); y += math.sin(a); a += r.uniform(-.012, .012); q = int(max(1, w * (1 - i / L))); im[int(max(0, y - q)):int(max(0, y + q)), int(max(0, x - q)):int(max(0, x + q))] = (.27, .22, .14, 1); yield x, y, a, i / L
    if kind == 'palm':
        for i in range(90): t = i / 90; [leaf(S / 2, S - S * t * .98 - 6, -math.pi / 2 + s_ * (1.05 - .5 * t), S * .46 * math.sin(math.pi * (.12 + .8 * t)) + 30, 9, r.uniform(.75, 1.2)) for s_ in (-1, 1)]
        im[:, S // 2 - 5:S // 2 + 5] = (.42, .42, .2, 1)
    else:
        for j in range(15):
            j = j * 10 / 14; a = -math.pi / 2 + (j - 5) * .27 + r.uniform(-.1, .1); L0 = S * r.uniform(.62, .84) * (1 - abs(j - 5) * .03)
            for x, y, d, t in list(stem(S / 2, S * .97, a, L0, 5)):
                if int(t * L0) % (8 if kind != 'broad' else 13) == 0 and t > .12:
                    for s_ in (-1, 1): leaf(x, y, d + s_ * r.uniform(.6, 1.1), S * (.05 if kind != 'broad' else .066) * r.uniform(.7, 1.2), S * (.0085 if kind != 'broad' else .021), r.uniform(.55, 1.3))
    im[..., 3][:2] = 0; img = bpy.data.images.new(kind, S, S, alpha=True); img.pixels.foreach_set(im[::-1].ravel()); img.filepath_raw = f'{OUT}leaf_{kind}.png'; img.file_format = 'PNG'; img.save()
[twig(k, i) for i, k in enumerate(('neem', 'broad', 'dry', 'palm'))]
def tree(name, leaf, H, spread, bark, seed, cards, card=1.5, trunk=.26):
    r = random.Random(seed); b = B(); ends = []
    def grow(p, d, L, w, k):
        q = p
        for i in range(2 if k else 3): d = (d + V((r.uniform(-.2, .2), r.uniform(-.2, .2), r.uniform(-.05, .15)))).normalized(); n = q + d * L / (2 if k else 3); b.cyl(q, n, w, bark, 7 if k < 1 else 5 if k < 2 else 4, w * .8, False, 'Bark'); q = n; w *= .8
        if k >= 1: ends.append((q, d, k))
        if k == 3: return
        for i in range(4 if k == 0 else 3): a = i * math.tau / (4 if k == 0 else 3) + r.uniform(-.5, .5); o = d.orthogonal().normalized(); o = M.Rotation(a, 3, d) @ o; grow(q, (d * r.uniform(.35, .8) + o * spread * r.uniform(.6, 1.1)).normalized(), L * r.uniform(.62, .8), w * .7, k + 1)
    grow(V((0, 0, 0)), V((r.uniform(-.1, .1), r.uniform(-.1, .1), 1)), H * .36, trunk, 0); c0 = sum((e[0] for e in ends), V()) / len(ends)
    for i in range(cards):
        e = r.choice(ends); p = e[0] + V((r.gauss(0, .45), r.gauss(0, .45), r.gauss(0, .35))); up = ((p - c0).normalized() * .8 + V((r.uniform(-.6, .6), r.uniform(-.6, .6), r.uniform(-.3, .5)))).normalized(); s = up.cross(V((r.uniform(-1, 1), r.uniform(-1, 1), r.uniform(-1, 1)))).normalized() * card * r.uniform(.4, .62); u = up * card * r.uniform(.8, 1.2); p -= u * .35; k = r.uniform(.72, 1.12); bend = s.cross(up).normalized() * card * .16
        b.face([p - s, p + s, p + s + u + bend, p - s + u + bend], (k, k, k, 1), 'Leaf_' + leaf, [(0, 0), (1, 0), (1, 1), (0, 1)])
    b.save(name)
tree('tree1', 'neem', 8.5, .95, C('6b5a48'), 3, 420, 1.6); tree('tree2', 'broad', 9.5, 1.05, C('7a6b58'), 8, 420, 1.7, .34); tree('tree3', 'dry', 6.2, 1.1, C('5b4a3a'), 21, 210, 1.35, .18)
b = B(); r = random.Random(4); p = V((0, 0, 0))
for i in range(9): q = p + V((.05 * math.sin(i * .6), .04, .85)); b.cyl(p, q, .19 - i * .006, C('75675a') if i % 2 else C('6a5c4e'), 9, .2 - i * .008, False, 'Bark'); p = q
for i in range(26):
    a = i * 2.4; el = 1.1 - i * .062; d = V((math.cos(a) * math.cos(el), math.sin(a) * math.cos(el), math.sin(el))); s = d.cross(V((0, 0, 1))).normalized() * .55; q = p; L = 3.1
    for k in range(4): d2 = (d - V((0, 0, .27 * k))).normalized(); n = q + d2 * L / 4; b.face([q - s, q + s, n + s, n - s], (1, 1, 1, 1), 'Leaf_palm', [(0, k / 4), (1, k / 4), (1, (k + 1) / 4), (0, (k + 1) / 4)]); q = n
b.save('palm')
b = B(); r = random.Random(9)
for i in range(46): a = r.uniform(0, 6.3); d = V((math.cos(a), math.sin(a), r.uniform(.5, 1.7))).normalized(); s = d.cross(V((r.uniform(-1, 1), r.uniform(-1, 1), .3))).normalized() * .42; p = V((math.cos(a) * .3, math.sin(a) * .3, -.1)); k = r.uniform(.7, 1.1); b.face([p - s, p + s, p + s + d * 1.15, p - s + d * 1.15], (k, k * .97, k * .85, 1), 'Leaf_dry', [(0, 0), (1, 0), (1, 1), (0, 1)])
b.save('shrub')
b = B(); r = random.Random(12)
for i in range(16): a = r.uniform(0, 6.3); d = V((math.cos(a) * .45, math.sin(a) * .45, 1)).normalized(); s = V((-math.sin(a), math.cos(a), 0)) * .16; p = V((math.cos(a), math.sin(a), 0)) * r.uniform(0, .35); h = r.uniform(.25, .55); k = r.uniform(.8, 1.25); b.face([p - s, p + s, p + s + d * h, p - s + d * h], (k * 1.15, k, k * .75, 1), 'Leaf_dry', [(0, 0), (1, 0), (1, 1), (0, 1)])
b.save('tuft')
# ---- carts, stalls, furniture
def wheel(b, x, y, r=.33):
    b.cyl((x - .025, y, r), (x + .025, y, r), r, BLACK, 14); b.cyl((x - .03, y, r), (x + .03, y, r), r * .82, STEEL, 14)
b = B(); b.box(-1., -.55, .74, 1., .55, .82, C('6f8fa8')); [b.box(x - .03, y - .03, .3, x + .03, y + .03, .74, IRON) for x in (-.9, .9) for y in (-.5, .5)]
for x in (-.62, .62):
    for y in (-.5, .5): b.t = M.Translation((x, y, 0)) @ M.Rotation(math.pi / 2, 4, 'Z'); wheel(b, 0, 0, .3); b.t = M.Identity(4)
b.box(-1., -.55, .82, 1., -.52, .92, C('c4482f'), 'b'); b.box(-1., .52, .82, 1., .55, .92, C('c4482f'), 'b'); fr = [C('e08a1e'), C('c0301f'), C('86a83a'), C('e9c23c'), C('7f3a63')]
for g in range(5):
    for i in range(7 if g % 2 else 9): x = -.8 + g * .4; b.ball((x + rnd.uniform(-.13, .13), rnd.uniform(-.38, .38), .87 + rnd.random() * .1), .065, fr[g], 6, 4, -.6)
    b.box(-.98 + g * .4, -.48, .8, -.62 + g * .4, .48, .86, fr[g], 'b')
[b.cyl((x, .5, .8), (x, .5, 2.05), .018, IRON, 5) for x in (-.95, .95)]; [b.cyl((x, -.5, .8), (x, -.5, 1.85), .018, IRON, 5) for x in (-.95, .95)]; b.face([(-1.15, -.75, 1.8), (1.15, -.75, 1.8), (1.15, .7, 2.12), (-1.15, .7, 2.12)], CLOTH); b.face([(1.15, -.75, 1.79), (-1.15, -.75, 1.79), (-1.15, .7, 2.11), (1.15, .7, 2.11)], CLOTH); b.save('thela', True)
b = B(); b.box(-1.1, -.45, 0, 1.1, .35, .82, C('3f7f8f'), 'b'); b.box(-1.15, -.5, .82, 1.15, .4, .87, STEEL); b.box(-1.1, .3, .87, 1.1, .35, 2.1, C('7c5a38')); [b.box(x - .03, y - .03, 0, x + .03, y + .03, 2.25, WOOD) for x in (-1.1, 1.1) for y in (-.5, .4)]; b.face([(-1.35, -1.1, 2.12), (1.35, -1.1, 2.12), (1.35, .5, 2.42), (-1.35, .5, 2.42)], C('9aa0a0')); b.face([(1.35, -1.1, 2.1), (-1.35, -1.1, 2.1), (-1.35, .5, 2.4), (1.35, .5, 2.4)], C('7d8282'))
b.cyl((-.6, 0, .87), (-.6, 0, 1.0), .2, IRON, 12); b.cyl((-.6, 0, 1.0), (-.6, 0, 1.24), .15, C('b8b4aa'), 12, .19); b.cyl((-.6, .1, 1.2), (-.6, .42, 1.3), .012, IRON, 4); b.cyl((-.12, .05, .87), (-.12, .05, 1.12), .14, C('b8b4aa'), 12)
for i in range(12): b.cyl((.2 + (i % 4) * .1, -.3 + (i // 4) * .1, .87), (.2 + (i % 4) * .1, -.3 + (i // 4) * .1, .96), .027, C('b5651d'), 6, .036)
for i in range(5): b.cyl((.15 + i * .19, .2, .87), (.15 + i * .19, .2, 1.13), .07, [C('d8c08a'), C('c58b4a'), C('e7dfc9')][i % 3], 8)
b.box(-1.05, -.505, .35, 1.05, -.5, .76, WHITE, 'k'); b.face([(-1.03, -.51, .37), (1.03, -.51, .37), (1.03, -.51, .74), (-1.03, -.51, .74)], (1, 1, 1, 1), 'Sign', [(0, 1), (1, 1), (1, 0), (0, 0)]); b.box(-.9, -1.55, .4, .9, -1.27, .44, WOOD); [b.box(x - .03, -1.5, 0, x + .03, -1.32, .4, WOOD) for x in (-.75, .75)]; b.save('chai', True)
b = B(); [b.box(-.85, -.42 + i * .13, .43, .85, -.32 + i * .13, .46, C('7a4f2c')) for i in range(4)]; [b.box(-.85, .1 + i * .02, .55 + i * .14, .85, .125 + i * .02, .65 + i * .14, C('7a4f2c')) for i in range(3)]; [b.box(x - .03, -.42, 0, x + .03, .16, .43, IRON) for x in (-.7, .7)]; [b.box(x - .03, .1, .43, x + .03, .16, 1., IRON) for x in (-.7, .7)]; b.save('bench')
b = B(); [b.cyl((x, 0, .25), (x, 0, 1.0), .2, C(c), 10, .23) for x, c in ((-.28, '2f6d3a'), (.28, '2a5b9a'))]; b.cyl((-.62, 0, 0), (-.62, 0, .75), .025, IRON, 5); b.cyl((.62, 0, 0), (.62, 0, .75), .025, IRON, 5); b.cyl((-.62, 0, .72), (.62, 0, .72), .02, IRON, 5); b.save('bin', True)
b = B(); [b.cyl((x, 0, 0), (x, 0, 7.5), .12, C('a8a196'), 8) for x in (-1.1, 1.1)]; b.box(-1.3, -.35, 3., 1.3, .35, 3.12, IRON); b.box(-.6, -.4, 3.12, .6, .4, 4.2, C('8f959a')); [b.box(-.62 + i * .16, -.5, 3.25, -.6 + i * .16, .5, 4.05, C('7f858a')) for i in range(8)]; [b.cyl((x, 0, 4.2), (x, 0, 4.55), .05, C('8c5b3f'), 6) for x in (-.35, 0, .35)]; b.box(-1.2, -.05, 6.6, 1.2, .05, 6.7, IRON); b.save('transformer')
b = B(); b.cyl((0, 0, 0), (0, 0, 3.4), .07, C('e0c020'), 8); b.box(-.17, -.17, 2.5, .17, .1, 3.5, BLACK); [b.cyl((0, -.18, z_), (0, -.2, z_), .11, C(c, 0.), 12) for z_, c in ((3.3, 'c02018'), (3.0, '6a5010'), (2.7, '105a28'))]; b.save('signal')
b = B(); [b.cyl((x, .6, 0), (x, .6, 2.5), .04, STEEL, 6) for x in (-1.8, 1.8)]; b.box(-2.1, -.7, 2.5, 2.1, .8, 2.58, C('2c5f8a')); b.box(-1.8, .57, .5, 1.8, .6, 2.1, C('d8dde0')); b.box(-1.6, .1, .42, 1.6, .5, .47, STEEL); b.box(-2.1, -.74, 2.45, 2.1, -.7, 2.8, WHITE); b.save('busstop')
# ---- light versions of the vehicles and animals for standing at the roadside
def light(src, name, tris):
    if not os.path.exists(src): print('MISSING', src); return
    old = set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=src); new = [o for o in bpy.data.objects if o not in old]; ms = [o for o in new if o.type == 'MESH' and 'col' not in o.name.lower()]
    for q in bpy.data.objects: q.select_set(q in ms)
    bpy.context.view_layer.objects.active = ms[0]; bpy.ops.object.parent_clear(type='CLEAR_KEEP_TRANSFORM')
    for o in ms:
        for m in list(o.modifiers):
            if m.type == 'ARMATURE': o.modifiers.remove(m)
    bpy.ops.object.transform_apply(); bpy.ops.object.join(); o = bpy.context.view_layer.objects.active; o.data.calc_loop_triangles(); n = len(o.data.loop_triangles)
    if n > tris: m = o.modifiers.new('d', 'DECIMATE'); m.ratio = tris / n; bpy.ops.object.modifier_apply(modifier='d')
    o.name = name; global KEEP; KEEP = (name,); out(o, name)
    for q in list(bpy.data.objects): bpy.data.objects.remove(q)
import sys
for src, name, n in (('vehicles/motorbike', 'pbike', 3500), ('vehicles/scooter', 'pscooter', 2800), ('vehicles/hatchback', 'pcar', 4500), ('vehicles/sedan', 'pcar2', 5000), ('vehicles/van', 'pvan', 5000), ('vehicles/auto', 'pauto', 5000), ('vehicles/bicycle', 'cycle', 3500), ('animals/cow', 'cow', 4000), ('animals/dog', 'dog', 2500), ('animals/goat', 'goat', 1500)): light(f'{A}/{src}.glb', name, n)
