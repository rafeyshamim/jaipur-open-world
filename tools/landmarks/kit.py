"""Building kit for Jaipur's landmarks (Blender). Design frame: x right, y back, z up; a wall panel's front looks to -y.
Everything is collected in numpy lists and written once; collision boxes (<name>-colonly) are made along the way."""
import bpy, math, os, json, numpy as np
from mathutils import Vector
from mathutils.geometry import tessellate_polygon
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.abspath(HERE + '/../..')
COL = dict(Pink=(.72, .33, .23), White=(.9, .87, .82), Cream=(.86, .74, .55), YellowStone=(.8, .6, .33), RedStone=(.5, .2, .13), Marble=(.88, .87, .85), Glass=(.16, .28, .36), Dark=(.05, .035, .03), Wood=(.25, .13, .07), Brass=(.75, .52, .18), Green=(.08, .32, .2), Water=(.08, .2, .22), Grass=(.16, .27, .07), Stone=(.5, .45, .39))
sin, cos, pi, rad = math.sin, math.cos, math.pi, math.radians
def data(name): return json.load(open(HERE + '/outlines.json'))[name]
class Ground:
    def __init__(s, name): s.h = np.load(HERE + '/heights.npz')[name]; s.st = data(name)['hstep']; s.R = (len(s.h) - 1) * s.st / 2
    def __call__(s, x, y):
        n = len(s.h) - 1.001; fx = min(max((x + s.R) / s.st, 0), n); fy = min(max((y + s.R) / s.st, 0), n); i, j = int(fx), int(fy); u, v = fx - i, fy - j; h = s.h
        return float(h[j, i] * (1 - u) * (1 - v) + h[j, i + 1] * u * (1 - v) + h[j + 1, i] * (1 - u) * v + h[j + 1, i + 1] * u * v)
    def span(s, poly): q = [s(*p) for p in dens(poly, 4)]; return min(q), max(q)
class K:
    def __init__(s, name, ang=0):
        s.name = name; s.P = {}; s.M = [np.eye(4)]; s.cv = []; s.cf = []; s.cn = 0; s.nocol = 0; s.sub = {}; s.part('main')
        if ang: s.M = [s._m(0, 0, 0, ang)]
    def part(s, n): s.cur = s.P.setdefault(n, dict(v=[], f=[], m=[], s=[], n=0))
    @staticmethod
    def _m(x, y, z, a): c, q = cos(rad(a)), sin(rad(a)); return np.array([[c, -q, 0, x], [q, c, 0, y], [0, 0, 1, z], [0, 0, 0, 1.]])
    def at(s, x=0, y=0, z=0, a=0): return _At(s, s._m(x, y, z, a))
    def edge(s, a, b, z=0): return s.at(a[0], a[1], z, math.degrees(math.atan2(b[1] - a[1], b[0] - a[0])))     # wall frame along a CCW outline edge: outside in front
    def w(s, v): v = np.asarray(v, float).reshape(-1, 3); M = s.M[-1]; return v @ M[:3, :3].T + M[:3, 3]
    def add(s, v, f, mat, smooth=False):
        c = s.cur; v = s.w(v); n = c['n']; c['v'].append(v); c['f'] += [tuple(i + n for i in q) for q in f]; c['m'] += [mat] * len(f); c['s'] += [smooth] * len(f); c['n'] += len(v)
    def hull(s, v, f):                                   # collision piece
        if s.nocol: return
        s.cv.append(s.w(v)); s.cf += [tuple(i + s.cn for i in q) for q in f]; s.cn += len(v)
    # ---- solids
    def box(s, x0, x1, y0, y1, z0, z1, mat, skip='b', col=None):
        """skip: letters of faces left out (b bottom t top f front k back l left r right)"""
        v = [(x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0), (x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)]
        F = dict(b=(3, 2, 1, 0), t=(4, 5, 6, 7), f=(0, 1, 5, 4), r=(1, 2, 6, 5), k=(2, 3, 7, 6), l=(3, 0, 4, 7)); s.add(v, [F[k] for k in F if k not in skip], mat)
        if col or (col is None and min(x1 - x0, y1 - y0) > .3 and z1 - z0 > .12): s.hull(v, F.values())
    def cbox(s, x0, x1, y0, y1, z0, z1): s.hull([(x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0), (x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)], [(3, 2, 1, 0), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)])
    def tris(s, loops): P = sum([list(l) for l in loops], []); return [t if area2([P[i] for i in t]) > 0 else t[::-1] for t in tessellate_polygon([[Vector((a, b, 0)) for a, b in l] for l in loops])]
    def cap(s, loops, z, mat, down=False, col=False):
        loops = [[tuple(p[:2]) for p in l] for l in loops]; f = s.tris(loops); v = [(a, b, z) for l in loops for a, b in l]; s.add(v, [t[::-1] for t in f] if down else f, mat)
        if col: s.hull(v, f)
    def prism(s, poly, z0, z1, mat, top=True, bottom=False, holes=(), topmat=None, col=True, sides=True):
        for i, l in enumerate([poly, *holes]):
            l = l if (area2(l) > 0) == (i == 0) else l[::-1]; n = len(l); v = [(*p[:2], z) for z in (z0, z1) for p in l]; f = [(j, (j + 1) % n, (j + 1) % n + n, j + n) for j in range(n)]
            if sides: s.add(v, f, mat)
            if col: s.hull(v, f)
        if top: s.cap([poly, *holes], z1, topmat or mat, col=col)
        if bottom: s.cap([poly, *holes], z0, mat, down=True)
    def lathe(s, prof, n, mat, smooth=True, rib=0., a0=0, a1=360, turn=None, col=False):
        """prof: (radius, z) from bottom to top; rib: depth of melon ribs on every second side line"""
        full = abs(a1 - a0) >= 359.9; m = n if full else n + 1; o = 180 / n if turn is None else turn; v = []
        for r, z in prof: v += [(r * (1 - rib * (j % 2)) * cos(rad(a0 + o * full + (a1 - a0) * j / n)), r * (1 - rib * (j % 2)) * sin(rad(a0 + o * full + (a1 - a0) * j / n)), z) for j in range(m)]
        f = []
        for i in range(len(prof) - 1):
            if prof[i] == prof[i + 1]: continue
            for j in range(n):
                k = (j + 1) % m; a, b, c, d = i * m + j, i * m + k, (i + 1) * m + k, (i + 1) * m + j
                f.append((a, b, c) if prof[i + 1][0] < 1e-4 else (a, c, d) if prof[i][0] < 1e-4 else (a, b, c, d))
        s.add(v, f, mat, smooth)
        if col: r = max(p[0] for p in prof) * .92; q = ngon(8, r); s.hull([(*p, z) for z in (prof[0][1], prof[-1][1]) for p in q], [(j, (j + 1) % 8, (j + 1) % 8 + 8, j + 8) for j in range(8)] + [tuple(range(8, 16))])
    # ---- wall panel with openings
    def wall(s, x0, x1, z0, z1, ops, mat, t=.45, back=None, y=0., col=True, ends=True, top=True, trim='White', tw=.16, tt=.05):
        """ops: (centre x, sill z, width, total height, kind, fill[, trim width]); fill None = really open, else material of the recessed plane. back: material of the rear face"""
        ops = sorted(ops, key=lambda o: o[0]); out = [(x0, z0)]; holes = []; full = []
        for o in ops:
            p = arch(*o[:5])
            if o[1] <= z0 + 1e-4: out += p
            else: holes.append(p)
            full.append(p)
        out += [(x1, z0), (x1, z1), (x0, z1)]; loops = [out] + holes; f = s.tris(loops); P = [p for l in loops for p in l]; s.add([(a, y, b) for a, b in P], f, mat)
        thr = [o for o in ops if o[5] is None]
        if back or thr:
            lb = [[(x0, z0)] + [p for o in thr if o[1] <= z0 + 1e-4 for p in arch(*o[:5])] + [(x1, z0), (x1, z1), (x0, z1)]] + [arch(*o[:5]) for o in thr if o[1] > z0 + 1e-4]
            f = s.tris(lb); s.add([(a, y + t, b) for l in lb for a, b in l], [q[::-1] for q in f], back or mat)
        for o, p in zip(ops, full):
            d = t if o[5] is None else min(.35, t * .8); n = len(p); v = [(a, y, b) for a, b in p] + [(a, y + d, b) for a, b in p]; f = [(i, i + n, i + 1 + n, i + 1) for i in range(n - 1)]
            if o[1] > z0 + 1e-4: f.append((n - 1, 2 * n - 1, n, 0))
            s.add(v, f, mat)
            if o[5]: s.add([(a, y + d, b) for a, b in p], s.tris([p]), o[5])
            w = o[6] if len(o) > 6 else tw
            if w and trim: s.band(p, w, trim, y, tt)
        if ends: s.add([(x0, y, z0), (x0, y + t, z0), (x0, y + t, z1), (x0, y, z1), (x1, y, z0), (x1, y + t, z0), (x1, y + t, z1), (x1, y, z1)], [(1, 0, 3, 2), (4, 5, 6, 7)], mat)
        if top: s.add([(x0, y, z1), (x1, y, z1), (x1, y + t, z1), (x0, y + t, z1)], [(0, 1, 2, 3)], mat)
        if col and not s.nocol:
            c = x0
            for o in [o for o in thr if o[1] <= z0 + 1.2 and o[3] > 1.7]:
                a, b, h = o[0] - o[2] / 2, o[0] + o[2] / 2, o[1] + o[3] * .82
                if a - c > .05: s.cbox(c, a, y, y + t, z0, z1)
                if o[1] > z0 + .05: s.cbox(a, b, y, y + t, z0, o[1])
                if z1 > h: s.cbox(a, b, y, y + t, h, z1)
                c = b
            if x1 - c > .05: s.cbox(c, x1, y, y + t, z0, z1)
    def band(s, p, w, mat, y=0., t=.05):
        """raised strip along the outside of an arch line"""
        q = offset(p, w); n = len(p); v = [(a, y - t, b) for a, b in p] + [(a, y - t, b) for a, b in q] + [(a, y, b) for a, b in q]; f = [(i, i + 1, i + 1 + n, i + n) for i in range(n - 1)]
        if t > .03: f += [(i + n, i + 1 + n, i + 1 + 2 * n, i + 2 * n) for i in range(n - 1)]
        s.add(v, f, mat)
    def slab(s, x0, x1, z0, z1, t, mat, y=0.): s.box(x0, x1, y - t, y, z0, z1, mat, skip='k', col=False)
    def flat(s, pts, mat, y=0., t=.03): s.add([(a, y - t, b) for a, b in pts], s.tris([list(pts)]), mat)          # painted shape, just in front of the wall
    def frame(s, x0, x1, z0, z1, w, mat='White', y=0., t=.03, door=False):
        v = [(a, y - t, b) for a, b in ((x0, z0), (x1, z0), (x1, z1), (x0, z1), (x0 + w, z0 + w), (x1 - w, z0 + w), (x1 - w, z1 - w), (x0 + w, z1 - w))]; s.add(v, [(i, (i + 1) % 4, (i + 1) % 4 + 4, i + 4) for i in range(door, 4)], mat)
    def flower(s, x, z, r, mat='White', y=0., n=6):
        v, f = [], []
        for i in range(n): a = 2 * pi * i / n + pi / 2; d = .42; b = len(v); v += [(x + q * r * cos(a + e), y - .03, z + q * r * sin(a + e)) for q, e in ((.18, 0), (.7, -d), (1, 0), (.7, d))]; f.append((b, b + 1, b + 2, b + 3))
        s.add(v, f, mat)
    def vase(s, x, z, h, mat='White', y=0.):
        """white wall painting: a vase with a flowering stem"""
        w = h * .13; s.flat([(x - w * .5, z), (x + w * .5, z), (x + w, z + h * .13), (x + w * .5, z + h * .22), (x + w * .8, z + h * .27), (x - w * .8, z + h * .27), (x - w * .5, z + h * .22), (x - w, z + h * .13)], mat, y)
        s.flat([(x - .02 * h, z + h * .27), (x + .02 * h, z + h * .27), (x + .01 * h, z + h * .8), (x - .01 * h, z + h * .8)], mat, y); s.flower(x, z + h * .87, h * .13, mat, y)
        for k in (-1, 1):
            for e in (.42, .62):
                q = [(x, z + h * e), (x + k * h * .15, z + h * (e + .02)), (x + k * h * .2, z + h * (e + .14)), (x + k * h * .07, z + h * (e + .1))]; s.flat(q if k > 0 else q[::-1], mat, y)
    def panel(s, x0, x1, z0, z1, mat='White', y=0., vase=True, w=.07):
        """painted panel: frame, cusped arch line, vase"""
        s.frame(x0, x1, z0, z1, w, mat, y); W, Hh = x1 - x0, z1 - z0
        if W > .7 and Hh > 1: s.band(arch((x0 + x1) / 2, z0 + w * 2, W * .7, Hh * .82, 'cusp5'), w * .8, mat, y, .03)
        if vase and Hh > 1: s.vase((x0 + x1) / 2, z0 + w * 2 + Hh * .06, min(Hh * .62, W * 1.6), mat, y)
    # ---- eaves, parapets
    def eave(s, poly, z, d, drop, mat, t=.09, closed=True):
        """sloping stone chhajja round an outline (CCW, seen from above)"""
        q = offset(poly, -d, closed); n = len(poly); m = n if closed else n - 1
        v = [(*p[:2], z) for p in poly] + [(*p, z - drop) for p in q] + [(*p, z - drop - t) for p in q] + [(*p[:2], z - t) for p in poly]; f = []
        for i in range(m): j = (i + 1) % n; f += [(i, i + n, j + n, j), (i + n, i + 2 * n, j + 2 * n, j + n), (i + 2 * n, i + 3 * n, j + 3 * n, j + 2 * n)]
        s.add(v, f, mat)
    def eavex(s, x0, x1, z, d, drop, mat, br=0, y=0., t=.09, brmat=None):
        """straight chhajja on a panel, optional brackets every br metres"""
        v = [(a, b, c) for a in (x0, x1) for b, c in ((y, z), (y - d, z - drop), (y - d, z - drop - t), (y, z - t))]; s.add(v, [(0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 2, 1, 0), (4, 5, 6, 7)], mat)
        if br:
            n = max(2, int(round((x1 - x0) / br)) + 1)
            for i in range(n):
                a = x0 + .1 + (x1 - x0 - .2) * i / (n - 1); h = d * .9
                s.add([(a + e, y + b, z - t + c) for e in (-.06, .06) for b, c in ((0, -h), (0, 0), (-d * .8, -drop * .8), (-d * .75, -drop * .8 - .12), (-d * .25, -h * .75))], [(4, 3, 2, 1, 0), (5, 6, 7, 8, 9), (0, 5, 9, 4), (4, 9, 8, 3)], brmat or mat)
    def merlons(s, x0, x1, z, mat, w=.7, h=.9, t=.25, y=0., edge=None, base=.5):
        """parapet with leaf-shaped battlements"""
        s.box(x0, x1, y, y + t, z, z + base, mat, col=False); n = max(1, int((x1 - x0) / w)); W = (x1 - x0) / n; q = [(-.44, 0), (.44, 0), (.42, .55), (0, 1), (-.42, .55)]; v, f = [], []
        for i in range(n):
            c = x0 + W * (i + .5); b = len(v); v += [(c + a * W, y + e, z + base + g * h) for e in (0, t) for a, g in q]; f += [tuple(b + j for j in range(5)), tuple(b + 9 - j for j in range(5))] + [(b + j, b + j + 5, b + (j + 1) % 5 + 5, b + (j + 1) % 5) for j in range(1, 5)]
        s.add(v, f, mat)
        if edge: s.slab(x0, x1, z + base - .1, z + base, .04, edge, y)
        s.cbox(x0, x1, y, y + t, z, z + base + h * .7)
    def rail(s, x0, x1, z, h, mat, t=.12, y=0., posts=2.5, jali=None):
        """low parapet of panels between posts"""
        s.box(x0, x1, y, y + t, z, z + h, mat, col=False); s.cbox(x0, x1, y, y + t, z, z + h); n = max(1, round((x1 - x0) / posts))
        if jali and x1 - x0 > .8:
            for i in range(n): s.frame(x0 + (x1 - x0) * i / n + .12, x0 + (x1 - x0) * (i + 1) / n - .12, z + .12, z + h - .1, .06, jali, y)
    def jali(s, x0, x1, z0, z1, n, m, mat, y=0., w=.05, back='Dark'):
        """stone screen: lattice in front of a dark plane"""
        if back: s.flat([(x0, z0), (x1, z0), (x1, z1), (x0, z1)], back, y, .01)
        v, f = [], []
        for i in range(n + 1): c = x0 + (x1 - x0) * i / n; b = len(v); v += [(a, y - .05, e) for a, e in ((c - w / 2, z0), (c + w / 2, z0), (c + w / 2, z1), (c - w / 2, z1))]; f.append((b, b + 1, b + 2, b + 3))
        for i in range(m + 1): c = z0 + (z1 - z0) * i / m; b = len(v); v += [(a, y - .04, e) for a, e in ((x0, c - w / 2), (x1, c - w / 2), (x1, c + w / 2), (x0, c + w / 2))]; f.append((b, b + 1, b + 2, b + 3))
        s.add(v, f, mat)
    # ---- parts
    def finial(s, z, h, mat='Brass', n=6):
        if h < .75: return s.lathe([(.12 * h, z), (.17 * h, z + .28 * h), (.05 * h, z + .5 * h), (0, z + h)], 4, mat)
        s.lathe([(.16 * h, z), (.06 * h, z + .1 * h), (.17 * h, z + .28 * h), (.05 * h, z + .45 * h), (.1 * h, z + .58 * h), (.02 * h, z + .7 * h), (0, z + h)], n, mat)
    def dome(s, r, z, h, mat, n=16, rib=.05, fin=1., finmat='Brass', bulb=1.06, rings=7):
        """slightly bulbous ribbed dome with lotus cap and finial"""
        p = []
        for i in range(rings): a = i / rings * pi / 2; p.append((r * (1 + (bulb - 1) * sin(min(1, i / rings * 3) * pi)) * cos(a) ** .85, z + h * (sin(a) * .9 + .1 * (i / rings) ** 3)))
        s.lathe(p + [(r * .1, z + h * .985), (0, z + h)], n * (2 if rib else 1), mat, rib=rib)
        if fin: s.lathe([(r * .3, z + h * .93), (r * .22, z + h * 1.0), (0, z + h * 1.06)], 8, mat); s.finial(z + h * 1.02, fin, finmat)
    def column(s, r, h, mat, n=8, z=0., col=True):
        s.box(-r * 1.5, r * 1.5, -r * 1.5, r * 1.5, z, z + r * 1.6, mat, col=False)
        s.lathe([(r * 1.25, z + r * 1.6), (r, z + r * 2.6), (r * .85, z + h - r * 3), (r * 1.15, z + h - r * 2.4), (r * 1.4, z + h - r * 1.2)], n, mat); s.box(-r * 1.6, r * 1.6, -r * 1.6, r * 1.6, z + h - r * 1.2, z + h, mat, skip='t', col=False)
        if col: s.cbox(-r, r, -r, r, z, z + h)
    def chhatri(s, r, h, mat, domemat=None, n=8, dh=None, base=.4, fin=.9, eave=None, trim='White', lod=0, col=True, bangla=False):
        """open pavilion: r = circumradius of the column ring, h = height of columns incl. arches; z=0 is its floor"""
        P = ngon(n, r); s.prism(ngon(n, r * 1.18), 0, base, mat, col=col); dm = domemat or mat; dh = dh or r * 1.05; L = math.dist(P[0], P[1]); cr = max(.07, min(.16, r * .075))
        for i in range(n):
            a, b = P[i], P[(i + 1) % n]
            with s.at(*a, base, i * 360 / n):
                s.lathe([(cr * 1.5, 0), (cr * 1.4, h * .1), (cr, h * .14), (cr * .85, h * .7), (cr * 1.4, h * .78)], 4 if lod else 6, mat, smooth=not lod)
                if col: s.cbox(-cr, cr, -cr, cr, 0, h)
            with s.edge(a, b, base):
                A = [(0, h)] + arch(L / 2, h * .62, L - cr * 1.6, h * .3, 'point' if lod else 'cusp3') + [(L, h)]
                f = s.tris([A]); m = len(A); v = [(x, -.05, z) for x, z in A] + [(x, .07, z) for x, z in A]; s.add(v, f + [tuple(i + m for i in t[::-1]) for t in f] + [(i, i + m, i + 1 + m, i + 1) for i in range(1, m - 2)], mat)
                if trim and not lod: s.slab(0, L, h * .95, h, .09, trim)
        s.eave(ngon(n, r * 1.06), base + h + .02, eave or r * .42, r * .16, mat); s.prism(ngon(n, r * 1.06), base + h - .05, base + h + r * .16, mat, bottom=True, col=False)
        z = base + h + r * .16
        if trim: s.prism(ngon(n, r * 1.09), z - .02, z + .1, trim, col=False)
        if bangla: s.bangla(r * 2, r * 1.5, z + .05, dh, dm)
        else: s.dome(r * .98, z + .08, dh, dm, n=8 if lod else 12, fin=fin, rib=0 if lod else .05, rings=5 if lod else 7)
        return z + dh
    def bangla(s, w, d, z, h, mat, seg=10, sag=.35, over=.35, fin=.5, finmat='Brass'):
        """curved Bengal roof over w x d, centre at origin, ridge along x, drooping corners"""
        z += sag * h * .6; s.box(-w * .42, w * .42, -d * .42, d * .42, z - sag * h * .75, z + h * .02, mat, col=False); v = []; W = w / 2 + over; D = d / 2 + over; Y = (-1, -.75, -.4, 0, .4, .75, 1)
        for i in range(seg + 1): u = -1 + 2 * i / seg; v += [(u * W, y * D, z + h * (1 - abs(y) ** 1.8) * (1 - .25 * u * u) - u * u * sag * h) for y in Y]
        m = len(Y); f = [(i * m + j, i * m + m + j, i * m + m + j + 1, i * m + j + 1) for i in range(seg) for j in range(m - 1)]; s.add(v, f, mat, True); n = seg + 1; e = [-1 + 2 * i / seg for i in range(n)]
        for y, k in ((-D, 1), (D, -1)):                      # thick curved lip
            s.add([(u * W, y, z - u * u * sag * h + g) for g in (-.12, .0) for u in e], [(i, i + 1, i + 1 + n, i + n)[::k] for i in range(seg)], mat)
            s.add([(u * W, y * g, z - u * u * sag * h - .12) for g in (0, 1) for u in e], [(i, i + 1, i + 1 + n, i + n)[::k] for i in range(seg)], mat)
        for u, k in ((0, 1), (seg, -1)): s.add([v[u * m + j] for j in range(m)], [tuple(range(m))[::k]], mat)
        if fin:
            for u in (-.45, 0, .45):
                with s.at(u * w * .8): s.finial(z + h * (1 - (.25 + sag) * (u * w * .8 / W) ** 2) - .06, fin, finmat)
    def jharokha(s, w, h, mat, d=.9, trim='White', glass='Dark', roof=None, corb=.8):
        """bay window on a panel, x centred, z=0 is its floor"""
        a = w * .24; P = [(-w / 2, 0), (-w / 2 + a * .35, -d), (w / 2 - a * .35, -d), (w / 2, 0)]
        s.add([(x, y, 0) for x, y in P] + [(x * .45, y * .15, -corb) for x, y in P], [(0, 4, 5, 1), (1, 5, 6, 2), (2, 6, 7, 3)], mat)
        for i in range(3):
            A, B = P[i], P[i + 1]; L = math.dist(A, B)
            with s.edge(A, B): s.wall(0, L, 0, h, [(L / 2, h * .3, L * .62, h * .55, 'point', glass, .07)], mat, t=.2, ends=False, top=False, col=False, trim=trim, tt=.03); s.slab(0, L, 0, .1, .05, trim); s.slab(0, L, h * .24, h * .28, .05, trim)
        s.eave(P, h, .35, .16, trim, closed=False)
        with s.at(0, -d * .45, h): s.bangla(w * .92, d * 1.1, .02, w * .3, roof or mat, seg=6, over=.12, fin=.35)
    def stairs(s, x0, x1, y0, z0, n, rise, tread, mat):
        for i in range(n): s.box(x0, x1, y0 + i * tread, y0 + n * tread, z0 + i * rise, z0 + (i + 1) * rise, mat, skip='bk', col=False)
        s.hull([(x0, y0, z0), (x1, y0, z0), (x1, y0 + n * tread, z0), (x0, y0 + n * tread, z0), (x0, y0 + n * tread, z0 + n * rise), (x1, y0 + n * tread, z0 + n * rise)], [(0, 1, 5, 4), (1, 2, 5), (0, 4, 3), (3, 4, 5, 2)])
    def storey(s, poly, z, h, mat, bay=3., ow=1.6, oh=None, sill=0., kind='cusp5', fill='Dark', trim='White', eave=0., rail=0., mer=0., skip=(), t=.5, roof=True, band=True, rmat=None, eavemat=None, tw=.14, paint=False, holes=(), opens=(), col=True, emin=1.2, tt=.05, mw=.7):
        """one floor of a palace on a CCW outline: arched bays, white string course, chhajja, parapet. skip: edges without openings; opens: edges whose bays are really open"""
        poly = clean(poly); oh = min(oh or h * .72, h - sill - .25); loops = [poly] + [clean(q)[::-1] for q in holes]; k = -1
        for l in loops:
            for i in range(len(l)):
                k += 1; a, b = l[i], l[(i + 1) % len(l)]; L = math.dist(a, b); n = max(int(L / bay), 1) if L > max(emin, ow + .8) and k not in skip else 0
                with s.edge(a, b, z):
                    s.wall(0, L, 0, h, [(L * (j + .5) / n, sill, ow, oh, kind, None if k in opens else fill) for j in range(n)], mat, t=t, ends=False, top=False, trim=trim, tw=tw, col=col, tt=tt)
                    if band and trim: s.slab(0, L, h - .22, h - .08, .06, trim)
                    if paint and n and L / n - ow > 1.1:
                        for j in range(n + 1):
                            c = L * j / n; g = (L / n - ow) / 2 - .3; lo, hi = max(.15, c - g), min(L - .15, c + g)
                            if hi - lo > .5 and paint != 'lite': s.panel(lo, hi, max(.5, sill), sill + oh * .92, trim, vase=hi - lo > .7)
                            elif hi - lo > .5: s.frame(lo, hi, max(.5, sill), sill + oh * .92, .07, trim); s.flower((lo + hi) / 2, sill + oh * .55, (hi - lo) * .3, trim)
                    if rail: s.rail(0, L, h, rail, mat, jali=trim)
                    if mer: s.merlons(0, L, h, mat, h=mer, edge=trim, w=mw)
            if eave: s.eave(l, z + h - .02, eave, eave * .35, eavemat or trim or mat)
        if roof: s.cap(loops, z + h, rmat or mat, col=col)
        return z + h
    def hall(s, nx, ny, sx, sy, h, mat, cmat=None, r=.22, floor=.6, eave=1.1, rail=.7, trim='White', kind='cusp5', roofmat=None, deep=3., inner=True, fm='Marble'):
        """open pillared hall centred at the origin, nx x ny bays"""
        W, D = nx * sx, ny * sy; s.box(-W / 2 - .7, W / 2 + .7, -D / 2 - .7, D / 2 + .7, -deep, floor, fm)
        for i in range(nx + 1):
            for j in range(ny + 1):
                if inner or i in (0, nx) or j in (0, ny):
                    with s.at(-W / 2 + i * sx, -D / 2 + j * sy, floor): s.column(r, h * .62, cmat or mat)
        def run(L, n): s.wall(0, L, h * .55, h, [(L * (q + .5) / n, h * .55, L / n - r * 2.4, h * .32, kind, None, .1) for q in range(n)], mat, t=.36, y=-.18, ends=False, top=False, col=False, trim=trim)
        R = rect(-W / 2, W / 2, -D / 2, D / 2)
        for i, n in enumerate((nx, ny, nx, ny)):
            with s.edge(R[i], R[(i + 1) % 4], floor): run(math.dist(R[i], R[(i + 1) % 4]), n)
        if inner:
            for j in range(1, ny):
                with s.at(-W / 2, -D / 2 + j * sy, floor): run(W, nx)
        R = rect(-W / 2 - .2, W / 2 + .2, -D / 2 - .2, D / 2 + .2); z = floor + h; s.box(-W / 2 - .2, W / 2 + .2, -D / 2 - .2, D / 2 + .2, z, z + .35, roofmat or mat, skip=''); s.eave(R, z + .1, eave, eave * .35, trim or mat)
        if rail:
            for i in range(4):
                with s.edge(R[i], R[(i + 1) % 4], z + .35): s.rail(0, math.dist(R[i], R[(i + 1) % 4]), 0, rail, mat, jali=trim)
        return z + .35
    def drape(s, G, poly, mat, lift=.12, st=4., ang=0):
        """lawn or path lying on the ground: rectangle (x0, x1, y0, y1) in the design frame; ang = angle of the design frame"""
        x0, x1, y0, y1 = poly; n, m = max(1, round((x1 - x0) / st)), max(1, round((y1 - y0) / st)); P = [(x0 + (x1 - x0) * i / n, y0 + (y1 - y0) * j / m) for i in range(n + 1) for j in range(m + 1)]; Q = rot(P, ang)
        s.add([(*p, G(*q) + lift) for p, q in zip(P, Q)], [(i * (m + 1) + j, (i + 1) * (m + 1) + j, (i + 1) * (m + 1) + j + 1, i * (m + 1) + j + 1) for i in range(n) for j in range(m)], mat)
    def house(s, G, poly, hs, mat, ang=0, up=None, base=None, deep=3, **o):
        """palace block on sloping ground: plinth to above the highest ground point, then storeys of heights hs; returns floor and roof height"""
        lo, hi = G.span(rot(poly, ang)); z = z0 = base if base is not None else min(hi + .15, lo + 2.2); s.prism(clean(poly), lo - deep, z, mat, topmat=o.get('rmat')); o = dict(o); rl, mr = o.pop('rail', 0), o.pop('mer', 0)
        for i, h in enumerate(hs): e = i == len(hs) - 1; z = s.storey(poly, z, h, mat, rail=rl if e else 0, mer=mr if e else 0, roof=e, **{**o, **((up or {}) if i else {})})
        return z0, z
    def passage(s, x0, x1, z0, z1, w, h, t, mat, deep=3, y=0., arch='cusp7', trim='White', small=(), eave=.8, mer=.8):
        """gate block in a wall frame (front y=0, back y=t) with a real opening, decorated on both sides"""
        c = (x0 + x1) / 2; ops = [(c, z0, w, h, arch, None, 0)] + [(c + a, z0, b, d, arch, None, 0) for a, b, d in small]; s.wall(x0, x1, z0, z1, ops, mat, t=t, y=y); e = sorted((o[0] - o[2] / 2, o[0] + o[2] / 2) for o in ops); q = x0
        for a, b in e + [(x1, x1)]: s.box(q, a, y, y + t, z0 - deep, z0, mat, skip='tb'); q = b
        for k in (0, 1):
            with s.at(c, y + t * k, 0, 180 * k):
                L = (x1 - x0) / 2; [s.band(globals()['arch'](o[0] - c, z0, o[2], o[3], arch), .2, trim, 0, .06) for o in ops]; s.frame(-w / 2 - .5, w / 2 + .5, z0 + .02, z0 + h + .7, .12, trim, door=True); [s.flower(g * w * .36, z0 + h * .98, .32, trim, n=8) for g in (-1, 1)]
                if not small and L - w / 2 > 1.6: [s.panel(*sorted((g * (w / 2 + .75), g * (L - .25))), z0 + .7, z0 + h + .5, trim) for g in (-1, 1)]
                if z1 - z0 - h > 2.4: n = max(3, int(2 * L / 1.7)); g = 2 * L / n; [(s.band(globals()['arch'](-L + g * (i + .5), z0 + h + 1.1, g * .5, z1 - z0 - h - 1.6, 'cusp5'), .09, trim, 0, .05), s.flat(globals()['arch'](-L + g * (i + .5), z0 + h + 1.1, g * .5, z1 - z0 - h - 1.6, 'cusp5')[::-1], 'Dark', 0, .012)) for i in range(n)]
                if eave: s.eavex(-L, L, z1 - .05, eave, eave * .35, trim, br=1.6, brmat=mat)
                if mer: s.merlons(-L, L, z1, mat, h=mer, edge=trim)
    # ---- write
    def save(s):
        for o in list(bpy.data.objects): bpy.data.objects.remove(o)
        for m in list(bpy.data.meshes): bpy.data.meshes.remove(m)
        for c in s.P.values(): c['m'] = [s.sub.get(q, q) for q in c['m']]
        mats = {}
        def mat(n):
            if n not in mats:
                m = bpy.data.materials.get(n) or bpy.data.materials.new(n); m.use_nodes = True; b = m.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value = (*COL[n], 1); b.inputs['Roughness'].default_value = .25 if n in ('Glass', 'Water', 'Brass') else .85; b.inputs['Metallic'].default_value = .9 if n == 'Brass' else 0; m.use_backface_culling = True; m.diffuse_color = (*COL[n], 1); mats[n] = m
            return mats[n]
        tri = 0; used = set()
        for n, c in s.P.items():
            if not c['f']: continue
            me = bpy.data.meshes.new(s.name + '_' + n); v = np.concatenate(c['v']); me.from_pydata(v.tolist(), [], c['f']); names = sorted(set(c['m'])); used |= set(names); [me.materials.append(mat(q)) for q in names]; idx = {q: i for i, q in enumerate(names)}
            me.polygons.foreach_set('material_index', [idx[q] for q in c['m']]); me.polygons.foreach_set('use_smooth', c['s']); N = np.empty(len(me.polygons) * 3); me.polygons.foreach_get('normal', N); N = N.reshape(-1, 3); lt = np.array([len(f) for f in c['f']]); li = np.concatenate([np.array(f) for f in c['f']]); q = v[li]; N = np.repeat(N, lt, 0)
            hz = np.hypot(N[:, 0], N[:, 1]) + 1e-9; T = np.stack([-N[:, 1] / hz, N[:, 0] / hz], 1); up = abs(N[:, 2]) > .72; uv = np.where(up[:, None], q[:, :2], np.stack([(q[:, :2] * T).sum(1), q[:, 2]], 1)); me.uv_layers.new(name='UVMap').data.foreach_set('uv', uv.astype('f4').ravel())
            me.update(); bpy.context.scene.collection.objects.link(bpy.data.objects.new(me.name, me)); tri += int((lt - 2).sum()); s.stat = getattr(s, 'stat', '') + f' {n}={int((lt - 2).sum())}'
        ct = 0
        if s.cv: me = bpy.data.meshes.new(s.name + '-colonly'); me.from_pydata(np.concatenate(s.cv).tolist(), [], s.cf); me.update(); bpy.context.scene.collection.objects.link(bpy.data.objects.new(s.name + '-colonly', me)); ct = sum(len(f) - 2 for f in s.cf)
        out = ROOT + '/assets/landmarks/'; os.makedirs(out, exist_ok=True); bpy.ops.export_scene.gltf(filepath=out + s.name + '.glb', export_format='GLB', export_yup=True, export_apply=False, export_animations=False)
        v = np.concatenate([np.concatenate(c['v']) for c in s.P.values() if c['v']]); lo, hi = v.min(0), v.max(0); print(f'LM {s.name}: {tri} tris, col {ct}, {len(used)} mats {" ".join(sorted(used))}, E {lo[0]:.1f}..{hi[0]:.1f} N {lo[1]:.1f}..{hi[1]:.1f} Z {lo[2]:.1f}..{hi[2]:.1f}, {os.path.getsize(out + s.name + ".glb") // 1024} KB |{s.stat}', flush=True)
class _At:
    def __init__(s, k, m): s.k, s.m = k, m
    def __enter__(s): s.k.M.append(s.k.M[-1] @ s.m)
    def __exit__(s, *a): s.k.M.pop()
def text(k, s, size, mat, x=0, z=0, y=0., t=.12, font=None):
    """raised lettering on a wall frame, centred at x"""
    c = bpy.data.curves.new('t', 'FONT'); c.body = s; c.size = size; c.align_x = 'CENTER'; c.extrude = t / 2; c.resolution_u = 2; o = bpy.data.objects.new('t', c); bpy.context.scene.collection.objects.link(o); bpy.context.view_layer.update(); m = o.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh()
    k.add([(x + v.co.x, y - t / 2 - v.co.z, z + v.co.y) for v in m.vertices], [tuple(p.vertices) for p in m.polygons], mat); bpy.data.objects.remove(o)
# ---- 2D helpers
def clip(p, ax, lo=None, hi=None):
    """part of an outline between two values of x (ax=0) or y (ax=1)"""
    for lim, sg in ((lo, 1), (hi, -1)):
        if lim is None: continue
        o = []
        for i in range(len(p)):
            a, b = p[i - 1], p[i]; da, db = (a[ax] - lim) * sg, (b[ax] - lim) * sg
            if (da >= 0) != (db >= 0): t = da / (da - db); o.append((a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t))
            if db >= 0: o.append(tuple(b))
        p = o
    return p
def area2(p): return sum(p[i - 1][0] * p[i][1] - p[i][0] * p[i - 1][1] for i in range(len(p)))
def ccw(p): return list(p) if area2(p) > 0 else list(p)[::-1]
def ngon(n, r, turn=None): o = 180 / n if turn is None else turn; return [(r * cos(rad(o + 360 * i / n)), r * sin(rad(o + 360 * i / n))) for i in range(n)]
def rect(x0, x1, y0, y1): return [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
def cen(p): return sum(q[0] for q in p) / len(p), sum(q[1] for q in p) / len(p)
def dens(p, st):
    o = []
    for i in range(len(p)): a, b = p[i - 1], p[i]; n = max(1, int(math.dist(a[:2], b[:2]) / st)); o += [(a[0] + (b[0] - a[0]) * j / n, a[1] + (b[1] - a[1]) * j / n) for j in range(n)]
    return o
def clean(p, e=.35):
    """drop doubled and collinear points"""
    p = ccw([tuple(q[:2]) for q in p]); ch = True
    while ch and len(p) > 3:
        ch = False
        for i in range(len(p)):
            a, b, c = p[i - 1], p[i], p[(i + 1) % len(p)]; L = math.dist(a, c)
            if math.dist(a, b) < e or L < 1e-6 or abs((c[0] - a[0]) * (b[1] - a[1]) - (c[1] - a[1]) * (b[0] - a[0])) / L < .12: p.pop(i); ch = True; break
    return p
def rot(p, a): c, q = cos(rad(a)), sin(rad(a)); return [(x * c - y * q, x * q + y * c) for x, y in p]                                              # turn points by a degrees
def inset(p, d): return offset(ccw(p), d, True)
def offset(p, w, closed=False):
    """shift a line to its left by w (mitred)"""
    n = len(p); o = []
    for i in range(n):
        a = p[i - 1] if i or closed else None; b = p[i]; c = p[(i + 1) % n] if i < n - 1 or closed else None; N = []
        for u, v in ((a, b), (b, c)):
            if u is None or v is None: continue
            L = math.hypot(v[0] - u[0], v[1] - u[1])
            if L > 1e-6: N.append((-(v[1] - u[1]) / L, (v[0] - u[0]) / L))
        if not N: o.append(tuple(b[:2])); continue
        x, y = sum(q[0] for q in N) / len(N), sum(q[1] for q in N) / len(N); k = w / max(x * x + y * y, .3); o.append((b[0] + x * k, b[1] + y * k))
    return o
def arch(cx, z0, w, h, kind='cusp5', *_):
    """opening outline from bottom left over the top to bottom right"""
    x0, x1 = cx - w / 2, cx + w / 2
    if kind == 'rect': return [(x0, z0), (x0, z0 + h), (x1, z0 + h), (x1, z0)]
    r = min(h * .5, w * .62); zs = z0 + h - r; env = lambda a: (cx - w / 2 * cos(a), zs + r * (.86 * sin(a) + .14 * max(0, 1 - abs(a - pi / 2) / .9) ** 1.5))
    if kind == 'point': n = 6; p = [env(pi * i / n) for i in range(n + 1)]
    elif kind == 'round': n = 8; p = [(cx - w / 2 * cos(pi * i / n), z0 + h - w / 2 + w / 2 * sin(pi * i / n)) for i in range(n + 1)] if h > w / 2 else [env(pi * i / n) for i in range(n + 1)]
    else:
        n = int(kind[4:]); C = [env(pi * i / n) for i in range(n + 1)]; p = [C[0]]
        for i in range(n):
            a, b = C[i], C[i + 1]; L = math.dist(a, b); nx, nz = -(b[1] - a[1]) / L, (b[0] - a[0]) / L; mid = i == n // 2
            for t in ((.2, .5, .8) if n < 7 or mid else (.25, .75)):
                q = 4 * t * (1 - t) * L * .3 + (L * .12 if mid and t == .5 else 0); p.append((a[0] + (b[0] - a[0]) * t + nx * q, a[1] + (b[1] - a[1]) * t + nz * q))
            p.append(b)
        top = max(q[1] for q in p); k = (z0 + h - zs) / (top - zs); p = [(min(max(x, x0), x1), zs + max(z - zs, 0) * k) for x, z in p]
    return [(x0, z0)] + p + [(x1, z0)]
