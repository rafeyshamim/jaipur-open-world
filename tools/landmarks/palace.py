"""City Palace, Jantar Mantar, Isarlat, Govind Dev Ji"""
from kit import *
def city_palace():
    k = K('city_palace', -14); k.sub = dict(Marble='White', Stone='Cream'); A = -14; G = Ground('city_palace'); D = data('city_palace'); B = [clean(rot(b['p'][0], 14)) for b in D['bld']]; N = [b['name'] for b in D['bld']]; P = 'Pink'; gz = lambda x, y: G(*rot([(x, y)], A)[0])
    # ---- court of Mubarak Mahal: three ranges with Virendra Pol (east) and Rajendra Pol (north)
    k.part('mubarak'); o = dict(bay=4.8, ow=2.3, eave=.8, paint='lite', kind='cusp3', tt=.03, mw=1., rmat='Cream', up=dict(ow=1.3, sill=.7, oh=2.2, fill='Green', eave=.6, kind='point')); hs = (4.6, 4.0)
    for r in ((-30, -2.5, -14, -3), (10.5, 52, -14, -3), (52, 63, -44, -3), (52, 63, -98, -56), (-41, 52, -98, -88)): k.house(G, rect(*r), hs, P, A, mer=.7, **o)
    g = gz(4, -8) - .2
    with k.at(4, -15): k.passage(-6.5, 6.5, g, g + 10.6, 3.8, 5.2, 13, 'Cream', small=((-4.4, 1.5, 3),(4.4, 1.5, 3)), mer=.8); [_jh(k, x, g + 6.2, 'Cream') for x in (-4.2, 4.2)]; [_c(k, x, 6.5, g + 10.6, 1.7, 2.3, 'Cream') for x in (-4, 4)]
    g = gz(58, -50) - .3
    with k.edge((64.5, -56.5), (64.5, -43.5)): k.passage(0, 13, g, g + 11, 4.2, 6, 14, P); _c(k, 3, 3, g + 11, 1.6, 2.2, P); _c(k, 10, 3, g + 11, 1.6, 2.2, P); _c(k, 6.5, 7, g + 11, 2.2, 2.6, P)
    # Mubarak Mahal: two storeys of carved cream stone, a hanging balcony all round
    z0 = max(G.span(rot(rect(-8, 18, -65, -38), A))[1] + .5, 1); C = 'Cream'
    with k.at(5.2, -51.8):
        k.prism(rect(-13.5, 13.5, -13.5, 13.5), -5, z0, C); S = rect(-10.8, 10.8, -10.8, 10.8); z = k.storey(S, z0, 5.2, C, bay=3.1, ow=1.9, oh=3.9, kind='cusp7', fill='Dark', roof=False)
        T = rect(-12.6, 12.6, -12.6, 12.6); k.prism(T, z - .3, z, C, bottom=True)
        for i in range(4):
            with k.edge(S[i], S[(i + 1) % 4], z): k.eavex(0, 21.6, -.25, 1.6, .02, C, br=1.55, t=.12)
            with k.edge(T[i], T[(i + 1) % 4], z): k.rail(0, 25.2, 0, 1, 'White', jali=C, posts=1.6)
        for a in range(4):
            with k.at(0, 0, 0, a * 90):
                k.box(-3.4, 3.4, -13.4, -10.8, z0 - 3, z0, C); [k.box(x - .22, x + .22, -13.2, -12.8, z0, z, 'White') for x in (-3, -1.1, 1.1, 3)]
                for i in range(9):
                    with k.at(-12 + 3 * i, -12.3, z): k.lathe([(.12, 0), (.09, .5), (.08, 2.6), (.15, 2.9)], 6, 'White')
                k.stairs(-2, 2, -13.4 - 2.4, z0 - 1.4, 7, .2, .34, C)
        z = k.storey(S, z, 4.4, C, bay=2.4, ow=1.4, oh=3.0, kind='cusp5', fill='Green', eave=0, roof=False); k.eave(offset(S, -1.8, True), z - 1.2, .9, .3, 'White'); k.prism(offset(S, -1.8, True), z - 1.4, z - 1.15, C, bottom=True); k.prism(S, z - .02, z, C)
        for i in range(4):
            with k.edge(S[i], S[(i + 1) % 4], z): k.rail(0, 21.6, 0, 1.0, C, jali='White')
        for sx in (-1, 1):
            for sy in (-1, 1): _c(k, sx * 9.4, sy * 9.4, z, 1.3, 2.0, C, 1)
    # ---- Diwan-i-Khas, Diwan-i-Aam
    k.part('diwan'); zf = max(G.span(rot(rect(-6, 22, 18, 46), A))[1] + .9, .5)
    with k.at(*cen(B[N.index('Diwan-I-Khas')] if 'Diwan-I-Khas' in N else rect(-6, 22, 18, 46))):
        z = k.hall(6, 6, 4.1, 4.1, 6.4, P, 'White', r=.3, floor=zf, eave=1.7, rail=1.0, deep=6, kind='cusp7'); k.eave(rect(-12.6, 12.6, -12.6, 12.6), zf + 4.0, 1.5, .5, 'White')
        for a in range(4):
            with k.at(0, 0, 0, a * 90): k.stairs(-2.5, 2.5, -13 - 2.4, zf - 1.4, 7, .2, .34, 'White')
            with k.at(9.6, 9.6, z) if a == 0 else k.at(-9.6, 9.6, z) if a == 1 else k.at(-9.6, -9.6, z) if a == 2 else k.at(9.6, -9.6, z): k.chhatri(1.7, 2.3, P, base=.5)
        for x in (-4.1, 4.1):                          # the two great silver urns
            with k.at(x + 2.05, 2.05, zf): k.lathe([(.5, 0), (.55, .1), (.3, .25), (.75, .7), (.82, 1.1), (.6, 1.45), (.42, 1.55), (.5, 1.65), (.2, 1.8), (0, 2.0)], 12, 'White', col=True)
    # ---- Chandra Mahal: seven storeys, each stepping back
    k.part('chandra'); r0 = (-63, -16, 64, 86); zc = G.span(rot(rect(*r0), A))[1] + .4; cx, cy = -39.5, 75
    with k.at(cx, cy):
        L = [(23.5, 11, 5.4, 3.9, C), (23.5, 11, 4.6, 3.9, C), (19, 9.5, 4.4, 3.7, P), (15.5, 8.5, 4.2, 3.4, P), (12, 7.5, 4.0, 2.9, C), (8.5, 6, 3.8, 2.7, C)]; k.prism(rect(-23.5, 23.5, -11, 11), zc - 7, zc, C); z = zc
        for i, (w, d, h, b, m) in enumerate(L):
            z1 = k.storey(rect(-w, w, -d, d), z, h, m, bay=b, ow=b * .58, oh=h * .7, sill=0 if i in (0, 1) else .35, kind='cusp5' if i < 2 else 'cusp3', tt=.03, fill=('Dark', 'Green')[i % 2], eave=1.0, rail=.9, rmat='Cream', tw=.15, paint='lite' if i in (0, 2) else False)
            if i:
                for q in (-1, 1):
                    pw, pd = L[i - 1][:2]
                    if pw - w > 1: _c(k, q * (w + (pw - w) / 2), -pd + 1.5, z, 1.15, 1.8, m, 1); _c(k, q * (w + (pw - w) / 2), pd - 1.5, z, 1.15, 1.8, m, 1)
                for q in (-.55, 0, .55):
                    if i < 5 or q == 0:
                        for a in (0,):
                            with k.at(0, 0, 0, a), k.at(q * w, -d, z + .5): k.jharokha(2.3, h * .62, m, d=.9, glass='Green')
            z = z1
        with k.at(0, 0, z): k.storey(rect(-5, 5, -3.2, 3.2), 0, 3.2, 'White', bay=2, ow=1.3, oh=2.4, fill='Dark', opens=(0, 1, 2, 3), t=.3, eave=.9); k.bangla(9.8, 6.2, 3.2, 1.9, 'White', fin=1.3); k.lathe([(.05, 5), (.04, 9.5)], 5, 'Brass'); [_c(k, x, 0, 0, 1.0, 1.8, 'White', 1) for x in (-7, 7)]
        with k.at(0, -11, 0): k.box(-9, 9, -4.4, 0, zc - 6, zc, C); [k.box(x - .25, x + .25, -4.2, -3.7, zc, zc + 4.4, 'White') for x in (-8.5, -5, -1.8, 1.8, 5, 8.5)]; k.box(-9, 9, -4.5, 0, zc + 4.4, zc + 4.8, C, skip=''); k.eave(rect(-9, 9, -4.5, 0), zc + 4.6, 1, .35, 'White'); k.stairs(-3, 3, -4.4 - 2.7, zc - 1.6, 8, .2, .34, C)
    # ---- the remaining real buildings
    k.part('blocks'); done = {i for i, b in enumerate(B) if N[i].startswith(('Chandra', 'Diwan-I-K', 'Mubarak', 'Diwan-i-K')) or (math.dist(cen(b), (20, -40)) < 40 and abs(area2(b)) > 3000)}
    for i, b in enumerate(B):
        if i in done: continue
        a = abs(area2(b)) / 2; x, y = cen(b)
        if any(p[0] > 64 and p[1] < -40 for p in b): continue
        big = a > 350; am = N[i].lower().startswith('diwan-i-a')
        z0, z = k.house(G, b, (7.5,) if am else (4.6, 4.0) if big or a > 130 else (3.8,), C if am else P, A, bay=4.6, ow=2.6 if am else 2.0, eave=1.0 if am else .7, rail=.9 if i % 2 or am else 0, mer=0 if i % 2 or am else .7, rmat='Cream', up=dict(sill=.7, oh=2.2, ow=1.2, fill='Green', kind='point', paint=False), paint='lite' if big else False, kind='cusp5' if am else 'cusp3' if big else 'point', tt=.03, mw=1.)
        if big: x0, x1 = min(p[0] for p in b), max(p[0] for p in b); y0, y1 = min(p[1] for p in b), max(p[1] for p in b); [_c(k, u, v, z, 1.4, 2.1, C if am else P, 1) for u in (x0 + 2.2, x1 - 2.2) for v in (y0 + 2.2, y1 - 2.2) if a > 700 and _in((u, v), b)]
    # ---- outer wall on the open east side with Uday Pol
    k.part('wall'); E = [(66, -24), (79, -24), (102, -23), (102, 71), (22, 70)]
    for a, b in zip(E, E[1:]):
        L = math.dist(a, b); n = max(1, round(L / 8)); u = ((b[0] - a[0]) / L, (b[1] - a[1]) / L)
        for i in range(n):
            s0, s1 = L * i / n, L * (i + 1) / n; m = (a[0] + u[0] * (s0 + s1) / 2, a[1] + u[1] * (s0 + s1) / 2); g = gz(*m)
            if a == (102, -23) and i == 2:
                with k.edge(a, b): k.passage(s0 - 1, s1 + 1, g - .2, g + 8.5, 4.2, 5.4, 5, P, y=-2); _c(k, s0 + 1, .5, g + 8.5, 1.4, 2, P, 1); _c(k, s1 - 1, .5, g + 8.5, 1.4, 2, P, 1)
                continue
            with k.edge(a, b): k.box(s0, s1, 0, .7, g - 4, g + 4.4, P); k.merlons(s0, s1, g + 4.4, P, h=.7, edge='White', w=.8); k.slab(s0, s1, g + 3.6, g + 3.75, .06, 'White')
    k.save()
def _in(p, q):
    c = False
    for i in range(len(q)):
        a, b = q[i - 1], q[i]
        if (a[1] > p[1]) != (b[1] > p[1]) and p[0] < (b[0] - a[0]) * (p[1] - a[1]) / (b[1] - a[1]) + a[0]: c = not c
    return c
def _c(k, x, y, z, r, h, m, lod=0, dm=None, **o):
    with k.at(x, y, z): return k.chhatri(r, h, m, dm, lod=lod, base=o.pop('base', .5), fin=o.pop('fin', r * .55), **o)
def _jh(k, x, z, m, w=2.3, h=2.8, g='Green'):
    with k.at(x, 0, z): k.jharokha(w, h, m, glass=g)
def yz(k, poly, x0, x1, mat, holes=(), col=True):
    """solid with its outline in the (y, z) plane, between x0 and x1"""
    L = [ccw(poly)] + [ccw(h) for h in holes]; f = k.tris(L); v = [p for l in L for p in l]; n = len(v)
    k.add([(x1, a, b) for a, b in v], f, mat); k.add([(x0, a, b) for a, b in v], [t[::-1] for t in f], mat); o = 0
    for i, l in enumerate(L): m = len(l); q = [(x0, a, b) for a, b in l] + [(x1, a, b) for a, b in l]; k.add(q, [((j, j + m, (j + 1) % m + m, (j + 1) % m) if i else ((j + 1) % m, (j + 1) % m + m, j + m, j)) for j in range(m)][::1] if 0 else [((j, (j + 1) % m, (j + 1) % m + m, j + m) if i else (j, j + m, (j + 1) % m + m, (j + 1) % m)) for j in range(m)], mat)
    if col: k.hull([(x0, a, b) for a, b in v] + [(x1, a, b) for a, b in v], f + [tuple(i + n for i in t) for t in f] + [(j, j + n, (j + 1) % len(L[0]) + n, (j + 1) % len(L[0])) for j in range(len(L[0]))])
def sundial(k, H, w, R, qw, mat, scale='White', lat=26.92, steps=True, z=0., arcs=True, holes=True):
    """gnomon rising to the north at the latitude angle, with its two equatorial quadrants; y=0 is the middle"""
    t = math.tan(rad(lat)); L = H / t; y0 = -L / 2; top = lambda y: z + (y - y0) * t; b = -3; g = w * .28
    if not steps: g = w / 2
    tri = [(y0, b), (y0 + L + g, b), (y0 + L + g, z + H), (y0 + L, z + H), (y0, z)]; hs = []
    if holes and H > 10:
        for i, (f, n) in enumerate(((.42, 1), (.56, 2), (.70, 2), (.84, 3))):
            for j in range(n): h = 3.0; hs.append(arch(y0 + L * f, z + 1.2 + j * 5.2, 2.2, h, 'point'))
    for q in (-1, 1): yz(k, tri, *sorted((q * w / 2, q * (w / 2 - g))), mat, hs)
    if steps:
        n = int(H / .3); tr = L / n
        for i in range(n): k.box(-w / 2 + g, w / 2 - g, y0 + i * tr, y0 + (i + 1) * tr, z - .8 + i * H / n - .5, z - .8 + (i + 1) * H / n, mat, skip='bklr', col=False)
        k.hull([(x, y, e) for x in (-w / 2 + g, w / 2 - g) for y, e in ((y0, z - .8), (y0 + L, z - .8 + H), (y0 + L, z - 2 + H), (y0, z - 2))], [(0, 4, 5, 1), (3, 2, 6, 7), (0, 1, 2, 3), (4, 7, 6, 5)])
    for q in (-1, 1): k.add([(q * (w / 2 + .01) - a * .01, y, e) for a in (0,) for y, e in ((y0, z), (y0 + L, z + H), (y0 + L, z + H - .35), (y0, z - .35))], [(3, 2, 1, 0) if q > 0 else (0, 1, 2, 3)][::1] if q < 0 else [(3, 2, 1, 0)], scale)
    if not arcs: return
    s, c = sin(rad(lat)), cos(rad(lat)); zc = z + R * c + .4; yc = y0 + (zc - z) / t; n = 14
    for q in (-1, 1):
        def pt(a, e): r = R; return (q * (w / 2 + r * cos(a)), yc + r * sin(a) * s + e * c, zc - r * sin(a) * c + e * s)
        for i in range(n):
            a, b2 = pi / 2 * i / n, pi / 2 * (i + 1) / n; T = [pt(a, -qw / 2), pt(a, qw / 2), pt(b2, qw / 2), pt(b2, -qw / 2)]; T = T if q > 0 else T[::-1]; T = T[::-1]
            if area2([p[:2] for p in T]) < 0: T = T[::-1]
            V = T + [(p[0], p[1], z - 2) for p in T]; F = [(0, 1, 2, 3)] + [(j, j + 4, (j + 1) % 4 + 4, (j + 1) % 4) for j in range(4)]; k.add(V, F, mat); (k.hull(V, F) if R > 5 else None)
            for e0, e1 in ((-qw / 2, -qw / 2 + qw * .14), (qw / 2 - qw * .14, qw / 2)): W = [pt(a, e0), pt(a, e1), pt(b2, e1), pt(b2, e0)]; W = W if area2([p[:2] for p in W]) > 0 else W[::-1]; k.add([(x, y, e + .03) for x, y, e in W], [(0, 1, 2, 3)], scale)
def jantar_mantar():
    k = K('jantar_mantar'); G = Ground('jantar_mantar'); D = data('jantar_mantar'); Y = 'YellowStone'; k.sub = dict(Marble='White', Cream='White', Stone='YellowStone', Pink='YellowStone'); k.part('samrat'); sx, sy = 20, 20
    with k.at(sx, sy, G(sx, sy)):
        sundial(k, 26.4, 3.6, 15.15, 2.75, Y, z=.3)
        with k.at(0, 27.4, 26.7): k.box(-1.8, 1.8, -1.4, 1.4, -.6, 0, Y); k.chhatri(1.25, 2.2, Y, 'White', base=.2, fin=.8)
        for q in (-1, 1):                              # stairs beside the quadrants
            yz(k, [(-9, -3), (2, -3), (2, 13.6), (1, 13.6), (-9, 0)], *sorted((q * 17.5, q * 18.9)), Y, [arch(-1, .8, 1.6, 2.6, 'point')])
            for i in range(28): k.box(*sorted((q * 17.6, q * 18.8)), -9 + i * 10 / 28, -9 + (i + 1) * 10 / 28, i * 13.6 / 28, (i + 1) * 13.6 / 28 + .1, 'White', skip='bk', col=False)
    k.part('small')
    for i in range(12):                                # Rashivalaya: one small dial for each sign
        x, y = -38 + 9.4 * (i % 6), -26 - 8.6 * (i // 6)
        with k.at(x, y, G(x, y), (-1) ** i * (4 + i * 1.7)): k.box(-2.7, 2.7, -3.6, 3.6, -2, .35, Y); sundial(k, 2.9 + .15 * (i % 4), .9, 1.75, .55, Y, z=.45, holes=False, steps=False, lat=26.92 + (i % 5) * 2.5)
    with k.at(-44, 12, G(-44, 12)): sundial(k, 6.7, 1.6, 2.9, .9, Y, z=.2, holes=False, steps=False)
    for x, y in ((-24, 4), (-24, -6)):                 # Jai Prakash: hollow hemispheres
        with k.at(x, y, G(x, y)):
            R = 2.75; k.lathe([(R + 1.1, -3), (R + 1.1, 1.3), (R + .05, 1.3)], 28, Y, smooth=False, col=False); [k.cbox(R * .92 * cos(a) - .55, R * .92 * cos(a) + .55, R * .92 * sin(a) - .55, R * .92 * sin(a) + .55, -1, 1.3) for a in (pi / 6 * j for j in range(12))]
            v = [(R * sin(pi / 2 * q / 6) * cos(rad(15 * j)), R * sin(pi / 2 * q / 6) * sin(rad(15 * j)), 1.29 - R * .86 * cos(pi / 2 * q / 6)) for q in range(7) for j in range(24)]; [k.add(v, [(q * 24 + j, q * 24 + (j + 1) % 24, q * 24 + 24 + (j + 1) % 24, q * 24 + 24 + j)[::-1 if 0 else 1][::1] if 0 else (q * 24 + j, q * 24 + 24 + j, q * 24 + 24 + (j + 1) % 24, q * 24 + (j + 1) % 24) for q in range(6) for j in range(24) if (j // 2) % 2 == e], m, True) for e, m in ((0, 'White'), (1, 'Dark'))]
            k.box(-R, R, -.012, .012, 1.34, 1.36, 'Brass', skip='', col=False); k.box(-.012, .012, -R, R, 1.34, 1.36, 'Brass', skip='', col=False)
    for j, g in enumerate(D['ram']):                   # Ram Yantra: round, open to the sky, twelve sectors
        x, y = cen(g[0]); 
        with k.at(x, y, G(x, y)):
            R = 4.1; k.prism(ngon(24, R + .5), -3, .3, Y); k.column(.09, 3.9, 'White', z=.3)
            for i in range(12):
                a = 30 * i + 15 * j; q = [(R * cos(rad(a + e)), R * sin(rad(a + e))) for e in (-8, 8)]
                with k.edge(*q, .3):
                    L = math.dist(*q); k.box(0, L, 0, .55, 0, 3.8, Y); k.slab(0, L, 1.8, 1.95, .05, 'White')
                a2 = a + 15; q = [(R * cos(rad(a2 + e)), R * sin(rad(a2 + e))) for e in (-8, 8)]
                with k.edge(*q, .3): L = math.dist(*q); k.wall(-.02, L + .02, 3.0, 3.8, [], Y, t=.55, trim=None); k.wall(-.02, L + .02, 1.7, 2.0, [], Y, t=.5, trim=None)
                with k.at(0, 0, .3, a): k.add([(.55, -.09, .95), (R - .5, -.95, .95), (R - .5, .95, .95), (.55, .09, .95), (.55, -.09, .8), (R - .5, -.95, .8), (R - .5, .95, .8), (.55, .09, .8)], [(0, 1, 2, 3), (4, 5, 1, 0), (6, 7, 3, 2), (7, 6, 5, 4)], 'White'); k.box(R * .55, R * .55 + .2, -.1, .1, 0, .85, Y, col=False)
    with k.at(-51, -1, G(-51, -1)):                    # Chakra Yantra rings
        for x in (-1.6, 1.6): [k.box(x + e - .15, x + e + .15, -.15, .15, -2, 2.2, Y, col=True) for e in (-1.15, 1.15)]; ring(k, x, 0, 1.45, .95, .07)
    with k.at(-8, -12, G(-8, -12)): [k.box(e - .3, e + .3, -.3, .3, -2, 6.2, Y, col=True) for e in (-3.2, 3.2)]; k.box(-3.6, 3.6, -.35, .35, 6.2, 6.8, Y, skip=''); ring(k, 0, 0, 3.4, 2.65, .1)
    with k.at(-36, -13, G(-36, -13)): k.box(-2.2, 2.2, -1, 1, -2, 1.2, Y); k.box(-1.7, 1.7, -.6, .6, 1.2, 1.5, Y); _disc(k, 1.9, 1.5)
    # ---- lawns, paths, two low halls at their real places
    k.part('ground')
    for b in ((-64, -52, -26, 2), (-20, -2, -4, 10), (-20, -2, -20, -9), (42, 66, -8, 16), (26, 40, -40, -12), (42, 58, -54, -16), (42, 68, 22, 46)): k.drape(G, b, 'Grass')
    for b in ((-70, 66, -15.6, -13), (-3, 0, 12, 50), (38.5, 41, -50, 48)): k.drape(G, b, 'White', lift=.1)
    for i, b in enumerate(D['bld']):
        p = clean(b['p'][0]); x, y = cen(p)
        if -60 < x < -24 and y > 15 and abs(area2(p)) > 300: k.house(G, p, (4.2,), Y, bay=3.6, ow=2, eave=.8, rail=.8)
        elif math.dist((x, y), (23, -25)) < 6: k.house(G, p, (3.6,), Y, bay=3.4, ow=1.9, eave=.7, rail=.7)
    k.save()
def ring(k, x, y, z, r, t):
    n = 28; v = [(x + (r + e * t) * cos(2 * pi * i / n), y + d * t, z + (r + e * t) * sin(2 * pi * i / n)) for i in range(n) for e, d in ((-1, -1), (1, -1), (1, 1), (-1, 1))]; k.add(v, [(i * 4 + j, i * 4 + (j + 1) % 4, ((i + 1) % n) * 4 + (j + 1) % 4, ((i + 1) % n) * 4 + j)[::1] for i in range(n) for j in range(4)], 'Brass'); k.box(x - r, x + r, y - t * .5, y + t * .5, z - t * .5, z + t * .5, 'Brass', skip='', col=False)
def _disc(k, r, z):
    """Narivalaya: round dial tilted to the equator"""
    c, s = cos(rad(63)), sin(rad(63)); n = 24
    for y0, y1, R, m in ((-.7, .7, r, 'YellowStone'), (-.72, .72, r * .86, 'White')):
        v = [(R * cos(2 * pi * i / n), y * c - R * sin(2 * pi * i / n) * s * .45, z + r * .9 + R * sin(2 * pi * i / n) * .9 + y * .4) for y in (y0, y1) for i in range(n)]; k.add(v, [tuple(range(n)), tuple(range(2 * n - 1, n - 1, -1))] + [(i, i + n, (i + 1) % n + n, (i + 1) % n) for i in range(n)], m)
def isarlat():
    k = K('isarlat', -14); P = 'Cream'; k.sub = dict(Green='Dark'); B = rect(-5.6, 5.6, -5.6, 5.6); k.prism(B, -3, .3, P); z = k.storey(B, .3, 5.2, 'Pink', bay=3.4, ow=1.7, oh=3.6, eave=.9, rail=.8, paint=True, rmat='Cream')
    r = 4.4
    for i in range(7):
        h = 5.2 - i * .32; O = ngon(8, r); z1 = k.storey(O, z, h, P if i % 2 == 0 else 'Pink', bay=9, ow=r * .32, sill=.9, oh=h * .55, fill='Dark', roof=True, tw=.12, emin=.5); R = r + .75
        k.prism(ngon(8, R), z1 - .25, z1, 'White', bottom=True); k.lathe([(r, z1 - 1.0), (R * .99, z1 - .25)], 8, P, smooth=False); Q = ngon(8, R)
        for j in range(8):
            with k.edge(Q[j], Q[(j + 1) % 8], z1): k.rail(0, math.dist(Q[0], Q[1]), 0, .85, P, jali='White', t=.1, posts=1.4)
            with k.edge(O[j], O[(j + 1) % 8], z): L = math.dist(O[0], O[1]); [k.slab(q, q + .1, 0, h - 1, .05, 'White') for q in (0, L - .1)]; k.flower(L / 2, .5, .2)
        z = z1; r -= .36
    _c(k, 0, 0, z, 1.75, 2.6, P, dh=2.3, fin=1.5); k.save()
def govind_dev_ji():
    k = K('govind_dev_ji', -14); G = Ground('govind_dev_ji'); S = clean(rot(data('govind_dev_ji')['site'][0], 14)); P = 'Pink'; k.sub = dict(Marble='White', Stone='Cream'); f = G.span(rot(S, -14))[1] + .5; x0, x1 = min(p[0] for p in S), max(p[0] for p in S); y0, y1 = min(p[1] for p in S), max(p[1] for p in S); cx = (x0 + x1) / 2
    k.prism(S, -4, f, 'White', topmat='White')
    with k.at(cx, y0 + 15): z = k.hall(9, 5, 4.4, 4.8, 5.6, P, 'Cream', r=.26, floor=f + .3, eave=1.4, rail=.9, kind='cusp7', deep=1); [_c(k, sx * 18, sy * 10.5, z, 1.6, 2.2, P) for sx in (-1, 1) for sy in (-1, 1)]; _c(k, 0, -10, z, 2.1, 2.6, P)
    with k.at(cx, y0): k.stairs(-7, 7, -2.6 + .9, f - 1.4, 7, .2, .3, 'White')
    k.part('shrine')
    with k.at(cx, y1 - 9.5):
        k.prism(rect(-15, 15, -8, 8), f, f + .7, 'White'); z = k.storey(rect(-13, 13, -7, 7), f + .7, 5.4, 'Cream', bay=3.6, ow=2.3, oh=4.1, kind='cusp7', fill='Dark', eave=1.3, paint=True, rail=.9)
        z2 = k.storey(rect(-6.5, 6.5, -5, 5), z, 3.6, 'Cream', bay=2.6, ow=1.6, oh=2.7, fill='Green', eave=1.0, rail=.7); k.bangla(8.6, 5.6, z2, 2.0, P, fin=1.1)
        [_c(k, sx * 10.6, sy * 4.8, z, 1.5, 2.2, 'Cream') for sx in (-1, 1) for sy in (-1, 1)]; k.lathe([(.05, z2 + 1), (.04, z2 + 6)], 5, 'Brass'); k.add([(0, 0, z2 + 5.9), (1.5, 0, z2 + 5.5), (0, 0, z2 + 5.0)], [(0, 1, 2), (2, 1, 0)], P)
    k.save()
