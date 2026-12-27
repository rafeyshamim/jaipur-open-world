"""Hawa Mahal, the city gates, Tripolia, Albert Hall, Jal Mahal"""
from kit import *
def tiny(k, x, z, w, h, mat, trim='White', y=0.):
    """one of the 953 little windows: white frame, coloured pane"""
    a = w / 2; zs = z + h * .62; p = [(x - a, z), (x - a, zs), (x - a * .62, z + h * .86), (x, z + h), (x + a * .62, z + h * .86), (x + a, zs), (x + a, z)]
    k.add([(q, y - .012, e) for q, e in p], [(6, 5, 4, 3, 2, 1, 0)][::1], mat); k.band(p, .055, trim, y, .06); k.slab(x - a - .055, x + a + .055, z - .06, z, .08, trim, y)
def hawa_mahal():
    k = K('hawa_mahal', 76); k.sub = dict(Wood='Green', Stone='White', Cream='White'); Y = -2.4; rows = [(15, 5.2, 4.2), (15, 9.4, 4.2), (11, 13.6, 4.1), (7, 17.7, 3.9), (3, 21.6, 3.7)]; pit = 3.0; gl = ['Glass', 'Green', 'Dark', 'Glass', 'Glass', 'Green']; count = 0
    B = [(-1.25, 0), (-1.25, -.35), (-.62, -1.1), (.62, -1.1), (1.25, -.35), (1.25, 0)]
    # ---- street base
    k.part('facade_base'); W = 23.5
    with k.at(0, Y):
        k.box(-W, W, 0, 6, -3, 0, 'Pink', skip='bt'); ops = [(-21 + 3 * i, .35, 1.7, 2.6, 'cusp5', 'Green' if i % 2 else 'Wood') for i in range(15)]; k.wall(-W, W, 0, 5.2, ops, 'Pink', t=.5, ends=False, top=False)
        k.slab(-W, W, 0, .3, .12, 'White'); k.slab(-W, W, 3.25, 3.35, .06, 'White'); k.slab(-W, W, 4.25, 4.35, .06, 'White')
        for i in range(35): tiny(k, -22.1 + 1.3 * i, 3.52, .36, .6, gl[i % 6]); count += 1
        for i in range(16): k.slab(-22.5 + 3 * i - .28, -22.5 + 3 * i - .2, .3, 3.25, .05, 'White'); k.slab(-22.5 + 3 * i + .2, -22.5 + 3 * i + .28, .3, 3.25, .05, 'White'); k.flower(-22.5 + 3 * i, 2.5, .2); k.flower(-22.5 + 3 * i, 1.6, .16)
        for i in range(15): k.flower(-21.7 + 3 * i - .35, 2.75, .13); k.flower(-20.3 + 3 * i + .35, 2.75, .13)
        k.eavex(-W, W, 5.05, .75, .22, 'White', br=1.5, brmat='Pink')
    # ---- five rows of bays
    for r, (n, z, h) in enumerate(rows):
        k.part(f'facade_{r}'); w = n * pit / 2 + (1 if r < 2 else .45); d = 6 if r < 2 else 3.2
        with k.at(0, Y, z):
            k.wall(-w, w, 0, h, [], 'Pink', t=.4, ends=False, top=False, col=False); k.box(-w, w, .4, d, 0, h, 'Pink', skip='fbk' if r < 4 else 'fbk')
            m = max(1, int(2 * w / 3.4)); R = [(-w, d), (w, d)]
            with k.edge((w, d), (-w, d)):
                k.wall(0, 2 * w, 0, h, [(2 * w * (i + .5) / m, .0 if r > 1 else .9, 1.5, 2.6 if r > 1 else 1.9, 'cusp5', 'Dark') for i in range(m)], 'Pink', t=.4, ends=False, top=False, col=False); k.slab(0, 2 * w, h - .2, h - .06, .06, 'White')
            k.slab(-w, w, 0, .14, .05, 'White'); k.slab(-w, w, h - .95, h - .85, .05, 'White')
            for i in range(n + 1):
                x = -n * pit / 2 + i * pit
                k.slab(x - .16, x + .16, .14, h - .95, .1, 'White'); k.slab(x - .09, x + .09, .3, h - 1.1, .13, 'Pink'); k.flower(x, h - .6, .17, y=-.01)
            for i in range(n):
                x = (i - (n - 1) / 2) * pit; big = i == n // 2
                with k.at(x):
                    zt = h - 1.12; f = [(j, j + 6, j + 7, j + 1) for j in range(5)]; lo = [(a * .35, b * .2, -.62) for a, b in B]; k.add(lo + [(a, b, 0) for a, b in B], [t[::-1] for t in f], 'Pink'); k.prism(B, 0, zt, 'Pink', top=False, col=False)
                    k.add([(a * 1.04, b * 1.05, 0) for a, b in B] + [(a * 1.04, b * 1.05, .13) for a, b in B], [t[::-1] for t in f], 'White')
                    for j in range(1, 4):
                        a, b = B[j], B[j + 1]; L = math.dist(a, b)
                        with k.edge(a, b):
                            for q in (0, L - .07): k.slab(q, q + .07, .13, zt, .035, 'White')
                            for zz in (.3 + (zt - .3) / 3 * e for e in (1, 2)): k.slab(0, L, zz - .035, zz + .01, .045, 'White')
                            for e in range(3):
                                for c in (0, 1): tiny(k, L * (.29 + .42 * c), .4 + e * (zt - .3) / 3, L * .26, (zt - .3) / 3 - .3, gl[(i + e + c + j) % 6]); count += 1
                    C = [(a * 1.16, b * 1.24) for a, b in B[1:5]]; C = [(C[0][0], 0)] + C + [(C[3][0], 0)]
                    k.add([(a, b, zt + g) for g in (0, .12) for a, b in C], [t[::-1] for t in f] , 'White'); k.add([(a, b, zt) for a, b in C], [(5, 4, 3, 2, 1, 0)], 'White')
                    if big:
                        with k.at(0, -.45, zt + .12): k.bangla(2.6, 1.5, .12, 1.0 if r < 4 else 1.5, 'Pink', seg=8, over=.1, fin=.6 if r < 4 else 1.); 0
                    else:
                        P = [(1, .12), (.985, .24), (.86, .52), (.62, .8), (.3, .98), (0, 1.06)]; v = [(a * g, b * g, zt + e) for g, e in P[:-1] for a, b in C] + [(0, 0, zt + P[-1][1])]
                        k.add(v, [(q * 6 + j, q * 6 + j + 6, q * 6 + j + 7, q * 6 + j + 1)[::-1] for q in range(4) for j in range(5)] + [(24 + j, 24 + j + 1, 30) for j in range(5)], 'Pink', True)
                        with k.at(0, -.25): k.finial(zt + .93, .55)
            if r < 4: k.box(-w, w, 0, d, h - .02, h, 'White', skip='bfk', col=False)
            nw = rows[r + 1][0] * pit / 2 + (1 if r + 1 < 2 else .45) if r < 4 else 0
            if r in (1, 2, 3):
                for q in (-1, 1):
                    g = w - nw; X = q * (nw + g / 2)
                    with k.at(X, 1.3, h): k.chhatri(1.0, 1.7, 'Pink', n=4 if r == 3 else 8, base=.25, fin=.6, lod=1, col=False)
                    with k.at(min(q * nw, q * w), 0, h): k.rail(0, g, 0, .8, 'Pink', jali='White', posts=1.5)
            if r == 4:
                with k.at(0, 0, h): k.rail(-w, w, 0, .7, 'Pink', jali='White', posts=1.5)
                for q in (-1, 0, 1):
                    with k.at(q * 3.1, 1.6, h): k.dome(1.15 if q else 1.45, .0, 1.0 if q else 1.5, 'Pink', n=10, fin=.7)
    k.cbox(-W, W, Y, Y + 6, 0, 13.6); k.cbox(-17, 17, Y, Y + 3.2, 13.6, 17.7); k.cbox(-11, 11, Y, Y + 3.2, 17.7, 21.6); k.cbox(-5, 5, Y, Y + 3.2, 21.6, 25.3)
    # ---- courtyard house behind, on the west
    k.part('court'); y0, y1 = Y + 6, 35; F = 1.0; O = rect(-W, W, y0, y1)
    with k.edge((W, y0), (-W, y0)): k.wall(0, 2 * W, F, 5.2, [(3.4 + 40.2 * (i + .5) / 11, F, 1.7, 3.0, 'cusp5', 'Dark') for i in range(11)], 'Pink', t=.45, ends=False, col=False); k.slab(6, 2 * W - 6, 4.9, 5.05, .07, 'White')
    k.prism(O, -3, F, 'Pink', topmat='Stone')
    U = [(-W, y0), (-W + 6, y0), (-W + 6, y1 - 6), (-3, y1 - 6), (-3, y1), (-W, y1)]; U2 = [(-x, y) for x, y in U][::-1]
    for u in (U, U2):
        z = k.storey(u, F, 4.2, 'Pink', bay=3.3, ow=1.7, eave=.7, paint=True); k.storey(u, z, 4.0, 'Pink', bay=3.3, ow=1.5, sill=.5, oh=2.4, eave=.6, rail=.8, rmat='Cream')
    k.wall(-3, 3, F, F + 8.2, [(0, F, 3.2, 4.6, 'cusp7', None, .25)], 'Pink', t=6, y=y1 - 6, ends=False)
    with k.at(0, y1, 0, 180): k.wall(-3, 3, F, F + 8.2, [(0, F, 3.2, 4.6, 'cusp7', None, .25)], 'Pink', t=.1, y=-.1, col=False); k.slab(-3, 3, F + 5.6, F + 5.8, .16, 'White'); [k.vase(q * 2.2, F + .8, 2.6, y=-.1) for q in (-1, 1)]; k.stairs(-2.2, 2.2, -4.6, -1.2, 11, .2, .4, 'Stone')
    with k.at(0, y1 - 3, F + 8.2): k.chhatri(2.2, 2.4, 'Pink', n=8)
    for q in (-1, 1):
        with k.at(q * (W - 3), y1 - 3, F + 8.2): k.chhatri(1.7, 2.1, 'Pink', n=8, lod=1)
    with k.at(0, 17, F): k.prism(ngon(8, 2.6), 0, .5, 'White', topmat='Glass'); k.lathe([(.2, .5), (.15, 1.2), (.7, 1.4), (.75, 1.5), (0, 1.45)], 8, 'White')
    # ---- bazaar wing on the south side of the same plot
    k.part('bazaar'); z = k.storey(rect(-49, -W, Y, 12), 0, 4.4, 'Pink', bay=3.2, ow=2.3, oh=3.1, fill='Dark', eave=1.3, roof=False, skip=(1, 2)); z = k.storey(rect(-49, -W, Y + .3, 12), z, 4.0, 'Pink', bay=3.2, ow=1.2, sill=.7, oh=2.2, fill='Green', eave=.5, mer=.7, paint=True, skip=(1,), rmat='Cream'); k.prism(rect(-49, -W, Y, 12), -3, 0, 'Pink', top=False)
    for i in range(3):
        with k.at(-45 + 8.8 * i, Y + .3, 4.9): k.jharokha(2.0, 2.4, 'Pink', d=.9, glass='Green')
    print('windows', count); k.save()
def face(k, big, small, W0, H0, H1, xs, floors=1):
    """white decoration of one gate front; frame with y=0 at the wall"""
    for x, w, h in big:
        p = arch(x, 0, w, h, 'cusp9'); k.band(p, .28, 'White', 0, .08); a, b, t = x - w / 2 - .75, x + w / 2 + .75, h + .9; k.slab(a - .14, a, 0, t, .1, 'White'); k.slab(b, b + .14, 0, t, .1, 'White'); k.slab(a - .14, b + .14, t, t + .16, .1, 'White')
        for q in (-1, 1): k.flower(x + q * w * .37, h * .97, min(.55, w * .09), n=8); k.flower(x + q * w * .46, h * .8, .22)
        k.flower(x, h + .45, .3, n=8)
    for x, w, h in small:
        k.band(arch(x, 0, w, h, 'cusp7'), .2, 'White', 0, .07); k.frame(x - w / 2 - .4, x + w / 2 + .4, .02, h + .7, .1, y=-.02, door=True)
        for q in (-1, 1): k.flower(x + q * w * .36, h * .98, .24)
def _gaps(a, b, sm):
    c = a; o = []
    for x, w, h in sorted(sm):
        if a < x < b: o.append((c, x - w / 2 - .4)); c = x + w / 2 + .4
    return [q for q in o + [(c, b)] if q[1] - q[0] > .1]
def city_gate(name, big, small, W, D, H1, H2, ang, seedstyle=0, bast=3.2, finish=None):
    """big/small: (x, width, height) of the arches; centre block holds the big ones, lower wings the small ones, round bastions at the ends"""
    k = K(name, ang); xa = min(x - w / 2 for x, w, _ in big) - 1.6; xb = max(x + w / 2 for x, w, _ in big) + 1.6; W2 = W / 2 - bast; P = 'Pink'; t = D + 1.2
    # openings and tunnels
    k.wall(xa, xb, 0, H1, [(x, 0, w, h, 'cusp9', None, 0) for x, w, h in big], P, t=t, y=-t / 2)
    for a, b in ((-W2, xa), (xb, W2)):
        if b - a > .3: k.wall(a, b, 0, H2, [(x, 0, w, h, 'cusp7', None, 0) for x, w, h in small if a < x < b], P, t=D, y=-D / 2)
    e = sorted([(x - w / 2, x + w / 2) for x, w, _ in big + small]); c = -W2
    for a, b in e + [(W2, W2)]: k.box(c, a, -D / 2, D / 2, -3, .02, P, skip='tb'); c = b
    for side in (0, 180):
        q = 1 if side == 0 else -1; fl = lambda l: [(q * x, w, h) for x, w, h in l]; A, B2 = sorted((q * xa, q * xb))
        with k.at(0, -q * t / 2, 0, side):
            hb = max(h for _, _, h in big); face(k, fl(big), [], W, H1, H1, None); k.slab(A, A + .16, 0, H1, .06, 'White'); k.slab(B2 - .16, B2, 0, H1, .06, 'White'); z = hb + 1.35; n = max(3, int((B2 - A) / 1.7)); s = (B2 - A - .6) / n
            bx = fl(big); gaps = [((bx[i][0] + bx[i][1] / 2 if bx[i][0] < bx[i + 1][0] else bx[i + 1][0] + bx[i + 1][1] / 2) + 1, (bx[i + 1][0] - bx[i + 1][1] / 2 if bx[i][0] < bx[i + 1][0] else bx[i][0] - bx[i][1] / 2) - 1) for i in range(len(bx) - 1)]
            for a, b in gaps:
                if b - a > .9: k.panel(a, b, .8, hb * .62); k.panel(a, b, hb * .66, hb + .6)
            if H1 - z > 2.2:                             # row of blind windows over the arch
                zr = H1 - 2.1
                for i in range(n):
                    x = A + .3 + s * (i + .5); k.band(arch(x, z + .3, s * .5, zr - z, 'cusp5'), .1, 'White', 0, .05); k.jali(x - s * .25, x + s * .25, z + .3, z + .3 + (zr - z) * .5, 3, 4, 'White', w=.04); k.slab(x - s * .32, x + s * .32, z + .16, z + .3, .12, 'White')
                k.slab(A, B2, z, z + .12, .07, 'White')
            k.eavex(A - .2, B2 + .2, H1 - .1, .95, .3, 'White', br=1.6, brmat=P); k.merlons(A, B2, H1, P, h=1.0, edge='White')
        with k.at(0, -q * D / 2, 0, side):
            sm = fl(small); face(k, [], sm, W, H2, H2, None)
            for a, b in ((-W2, A), (B2, W2)):
                if b - a < .5: continue
                k.slab(a, b, H2 - .9, H2 - .76, .06, 'White'); [k.slab(u, v, 0, .5, .08, 'White') for u, v in _gaps(a, b, sm)]; k.eavex(a, b, H2 - .05, .6, .2, 'White'); k.merlons(a, b, H2, P, h=.9, edge='White'); m = max(1, round((b - a) / 1.9)); top = max([h for x, w, h in sm if a < x < b] + [0])
                for i in range(m):
                    x0, x1 = a + (b - a) * i / m + .2, a + (b - a) * (i + 1) / m - .2
                    if H2 - 1.1 - top > 2.2: k.panel(x0, x1, top + 1.0, H2 - 1.15)
                    if not any(x0 < x + w / 2 + .4 and x1 > x - w / 2 - .4 for x, w, h in sm): k.panel(x0, x1, .8, min(top + .6, H2 - 1.3) if top else H2 - 1.3)
    # bastions with chhatris
    for q in (-1, 1):
        with k.at(q * (W / 2 - bast * .95)):
            O = ngon(8, bast * 1.06); hb = H2 + 1.2; k.prism(O, -3, hb, P)
            for i in range(8):
                with k.edge(O[i], O[(i + 1) % 8]):
                    L = math.dist(O[i], O[(i + 1) % 8]); k.slab(0, L, 0, .5, .07, 'White'); k.slab(0, L, hb - .95, hb - .8, .06, 'White'); k.slab(0, L, hb * .5, hb * .5 + .12, .06, 'White'); k.panel(.22, L - .22, .8, hb * .5 - .2); k.panel(.22, L - .22, hb * .5 + .3, hb - 1.15, vase=False); k.flower(L / 2, hb * .5 + (hb * .5) * .35, min(.45, L * .2), n=8); k.merlons(0, L, hb, P, h=.85, edge='White', w=.65)
            k.eave(O, hb - .1, .55, .18, 'White')
            with k.at(0, 0, hb): k.chhatri(bast * .62, 2.3, P, base=.9, fin=1.0)
    X = (xa + xb) / 2; hw = (xb - xa) / 2 - 1.5
    for q in (-1, 1):
        with k.at(X + q * hw, 0, H1): k.chhatri(1.35, 2.1, P, base=.9, fin=.9)
    if seedstyle == 1:
        with k.at(X, 0, H1): k.box(-2.4, 2.4, -1.6, 1.6, 0, 1.1, P); [k.box(a - .15, a + .15, b - .15, b + .15, 1.1, 3.4, P) for a in (-2.2, 0, 2.2) for b in (-1.4, 1.4)]; k.box(-2.5, 2.5, -1.7, 1.7, 3.4, 3.7, 'White', skip=''); k.bangla(4.8, 3.1, 3.7, 1.5, P, fin=.9)
    if seedstyle == 2:
        with k.at(X, 0, H1): k.chhatri(2.1, 2.6, P, base=1.0, fin=1.2)
    if finish: finish(k)
    k.save()
def sanganeri_gate(): city_gate('sanganeri_gate', [(-7.45, 5.8, 7.4), (0, 6, 8.6), (7.45, 5.8, 7.4)], [(16.85, 3.4, 5), (-16.85, 3.4, 5)], 50, 9, 13, 9.5, -13, 1)
def ajmeri_gate():
    d = data('ajmeri_gate')
    def wings(k):
        k.part('walls'); M = k.M; k.M = [K._m(0, 0, 0, 0)]
        for g in d['wings']: p = clean(g[0]); k.prism(p, -3, 5.6, 'Pink', topmat='Cream'); [_e(k, p, i) for i in range(len(p))]
        k.M = M
    def _e(k, p, i):
        a, b = p[i], p[(i + 1) % len(p)]; L = math.dist(a, b)
        with k.edge(a, b): k.merlons(0, L, 5.6, 'Pink', edge='White', w=.75); k.slab(0, L, 4.7, 4.85, .06, 'White'); [k.panel(L * j / int(L / 4) + .9, L * (j + 1) / int(L / 4) - .9, .9, 4.4) for j in range(int(L / 4))]
    city_gate('ajmeri_gate', [(-6.05, 7.4, 7.6), (6.05, 7.4, 7.6)], [(0, 2.6, 4.6)], 40, 9, 13, 9, -13, 2, 3, wings) if 0 else city_gate('ajmeri_gate', [(-6.05, 7.4, 7.6), (0, 2.5, 4.6), (6.05, 7.4, 7.6)], [], 38, 9, 12.6, 9, -13, 2, 3, wings)
def new_gate(): city_gate('new_gate', [(-6.35, 7.2, 7.4), (0, 3.0, 5.2), (6.35, 7.2, 7.4)], [], 31, 7.5, 12, 8.6, -13, 1, 2.6)
def ghat_gate(): city_gate('ghat_gate', [(0, 8.4, 8.6)], [(-7.6, 3, 4.6), (7.6, 3, 4.6)], 32, 9.5, 13.6, 9.4, -19, 0)
def chandpole_gate(): city_gate('chandpole_gate', [(0, 9.4, 9)], [(-8.2, 3.2, 4.8), (8.2, 3.2, 4.8)], 34, 10.5, 14.4, 10, 73, 2, 3.4)
def surajpol_gate(): city_gate('surajpol_gate', [(0, 8.4, 8.6)], [(-7.6, 3, 4.6), (7.6, 3, 4.6)], 32, 9.5, 14, 9.4, 79.5, 1)
def zorawar_gate(): city_gate('zorawar_gate', [(0, 9.8, 9.2)], [(-8.8, 3.4, 4.8), (8.8, 3.4, 4.8)], 36, 10.5, 14.4, 10, -15, 2, 3.4)
def tripolia_gate():
    k = K('tripolia_gate', -13); k.sub = dict(Cream='White'); D = 12; big = [(-6.6, 4.6, 7), (0, 5.4, 8), (6.6, 4.6, 7)]; P = 'YellowStone'
    # origin = where the lane from the bazaar enters; the front stands 2 m behind it
    k.wall(-10.5, 10.5, 0, 9.6, [(x, 0, w, h, 'cusp9', None, 0) for x, w, h in big], P, t=D, y=0); c = -10.5
    for x, w, h in big + [(10.5, 0, 0)]: k.box(c, x - w / 2, 0, D, -3, .02, P, skip='tb'); c = x + w / 2
    for side in (0, 180):
        with k.at(0, 0 if side == 0 else D, 0, side):
            face(k, big, [], 21, 9.6, 9.6, None); k.eavex(-10.7, 10.7, 9.5, 1.0, .3, 'White', br=1.75, brmat=P)
            for a, b in ((-10.4, -9.75), (9.75, 10.4)): k.panel(a, b, .6, 8.6, vase=False)
    with k.at(0, 0, 9.6):
        k.storey(rect(-10.5, 10.5, .4, D - .4), 0, 4.2, P, bay=2.33, ow=1.2, sill=.7, oh=2.5, fill='Green', eave=.8, roof=False, tw=.12)
        for side in (0, 180):
            with k.at(0, .4 if side == 0 else D - .4, 0, side): [(k.jharokha(2.4 if x else 3.2, 2.9, P, d=1.1, glass='Green') if 0 else None) for x in ()]; [_j(k, x, P) for x in (-7, 0, 7)]
        k.storey(rect(-7, 7, 1.4, D - 1.4), 4.2, 3.6, P, bay=2.33, ow=1.2, sill=.5, oh=2.3, fill='Dark', eave=.8, rail=.8, tw=.12); k.cap([rect(-10.5, 10.5, .4, D - .4)], 4.2, 'Cream', col=True)
        for a, b in ((-10.5, -7), (7, 10.5)): [k.rail(a, b, 4.2, .8, P, jali='White', y=y) for y in (.4, D - .52)]
        for a in (-8.9, 8.9):
            for y in (2.2, D - 2.2):
                with k.at(a, y, 4.2): k.chhatri(1.2, 1.9, P, base=.3, lod=1, fin=.7)
        for a in (-5, 5):
            with k.at(a, D / 2, 7.8): k.chhatri(1.7, 2.2, P, fin=.9)
        with k.at(0, D / 2, 7.8): k.box(-2.4, 2.4, -1.7, 1.7, 0, .5, P); [k.box(a - .14, a + .14, b - .14, b + .14, .5, 2.7, P) for a in (-2.2, -.7, .7, 2.2) for b in (-1.5, 1.5)]; k.box(-2.5, 2.5, -1.8, 1.8, 2.7, 3.0, 'White', skip=''); k.bangla(4.8, 3.3, 3.0, 1.6, P, fin=.9)
    k.part('wings')
    for a, b in ((-24, -10.5), (10.5, 33)):
        r = rect(a, b, 1, 13); k.prism(r, -3, 0, 'Pink', top=False); z = k.storey(r, 0, 4.6, 'Pink', bay=3.2, ow=2.2, oh=3.3, eave=1.3, roof=False, skip=(1, 3)); k.storey(rect(a, b, 1.3, 13), z, 4.0, 'Pink', bay=3.2, ow=1.2, sill=.7, oh=2.3, fill='Green', eave=.5, mer=.75, paint=True, rmat='Cream')
    k.part('court')                                    # forecourt towards the palace
    for x in (-24, 33 - 5):
        r = rect(x, x + 5, 13, 40); k.prism(r, -3, 0, 'Pink', top=False); k.storey(r, 0, 4.6, 'Pink', bay=3.4, ow=2, oh=3.2, eave=.7, mer=.7, rmat='Cream')
    k.save()
def _j(k, x, P):
    with k.at(x): k.jharokha(3.0 if x == 0 else 2.4, 3.0, P, d=1.1, glass='Green')
def albert_hall():
    k = K('albert_hall', -13); k.sub = dict(Green='Glass', Wood='Dark', Stone='RedStone', YellowStone='Cream', White='Marble'); C = 'Cream'; k.part('ground'); k.prism(rect(-32, 32, -22, 22), -3, 1.0, 'RedStone', topmat='Stone')
    O = rect(-30, 30, -20, 20); I = rect(-26.4, 26.4, -16.4, 16.4)
    k.storey(O, 1, 6.4, C, bay=3.7, ow=2.5, oh=4.7, kind='cusp7', opens=(0, 1, 2, 3), eave=1.2, rail=1.0, roof=False, t=.6, tw=.2); k.cap([O, I[::-1]], 6.9, C, down=True); k.cap([O], 7.4, 'Stone', col=True); k.storey(I, 1, 6, 'YellowStone', bay=3.7, ow=1.7, oh=3.8, fill='Wood', roof=False)
    for y, n in ((-22, 0), (22, 180)):
        with k.at(0, y, 0, n): k.stairs(-5, 5, -2.2, -.2, 6, .2, .36, 'Stone')
    # porch on the south
    k.part('porch'); PR = rect(-6.5, 6.5, -29.5, -20.6); k.prism(PR, -3, 1, 'RedStone', topmat='Stone'); k.storey(PR, 1, 6.4, C, bay=4.2, ow=3.1, oh=4.9, kind='cusp7', opens=(0, 1, 3), skip=(2,), eave=1.2, rail=1.0, t=.7, tw=.2, rmat='Stone')
    with k.at(0, -29.5): k.stairs(-4, 4, -2.4, -.4, 7, .2, .34, 'Stone')
    for x in (-5.2, 5.2):
        with k.at(x, -28.2, 7.4): k.chhatri(1.3, 2.3, C, 'Marble', base=1.1)
    with k.at(0, -28.2, 7.4): k.chhatri(1.9, 2.6, C, 'Marble', base=1.1, fin=1.1)
    # corner towers
    k.part('towers')
    for sx in (-1, 1):
        for sy in (-1, 1):
            with k.at(sx * 27.4, sy * 17.4):
                T = rect(-4, 4, -4, 4); k.prism(T, -3, 1, 'RedStone', top=False); k.storey(T, 1, 6.9, C, bay=2.6, ow=1.3, oh=4.4, fill='Green', eave=.9, roof=False); z = k.storey(rect(-3.7, 3.7, -3.7, 3.7), 7.9, 5, C, bay=2.4, ow=1.5, sill=.5, oh=3.5, fill='Dark', eave=1.0, rail=.9, rmat='Stone')
                with k.at(0, 0, z): h = k.chhatri(2.5, 3.0, C, 'Marble', base=.9, fin=1.3)
                for a in (-3, 3):
                    for b in (-3, 3):
                        with k.at(a, b, z): k.chhatri(.75, 1.5, C, 'Marble', base=.9, fin=.6, lod=1, col=False)
    for x in (-18, -9, 9, 18):
        for y in (-19, 19):
            with k.at(x, y, 7.4): k.chhatri(1.2, 1.9, C, 'Marble', base=1.0, fin=.8, lod=1)
    # upper floors
    k.part('upper'); U = rect(-20, 20, -13, 13); z = k.storey(U, 7.4, 5.4, C, bay=3.3, ow=1.9, sill=.4, oh=3.9, kind='cusp7', fill='Dark', eave=1.1, rail=.9, rmat='Stone', paint=True)
    for sx in (-1, 1):
        for sy in (-1, 1):
            with k.at(sx * 18, sy * 11, z): k.chhatri(1.7, 2.6, C, 'Marble', base=.9, fin=1.0)
        with k.at(sx * 13.5, 0, z): t = k.storey(rect(-2.8, 2.8, -4, 4), 0, 3, C, bay=1.9, ow=1.1, sill=.4, oh=2, eave=.8, rmat='Stone'); k.bangla(5.2, 7.4, t, 1.8, 'Marble', fin=.9)
    M = rect(-9, 9, -9, 9); z2 = k.storey(M, z, 5.0, C, bay=2.9, ow=1.7, sill=.5, oh=3.6, kind='cusp7', fill='Glass', eave=1.1, rail=.9, rmat='Stone')
    for sx in (-1, 1):
        for sy in (-1, 1):
            with k.at(sx * 7.3, sy * 7.3, z2): k.chhatri(1.5, 2.4, C, 'Marble', base=.9, fin=1.0)
    with k.at(0, 0, z2): D = ngon(8, 5.6); t = k.storey(D, 0, 3.8, C, bay=2, ow=1.9, sill=.5, oh=2.7, fill='Glass', eave=1.2, rail=.6); k.prism(ngon(16, 5.0), t, t + .9, 'White'); k.dome(5.0, t + .9, 5.2, 'Marble', n=20, fin=2.4)
    k.save()
def jal_mahal():
    k = K('jal_mahal', -7); S = clean(rot(data('jal_mahal')['site'][0], 7), .2); Y = 'YellowStone'; k.part('palace'); k.prism(S, -6, .7, Y, top=False)
    with k.at(0, 0, .7): z = k.storey(S, 0, 5.0, Y, bay=3.3, ow=1.9, sill=.35, oh=3.5, kind='cusp7', fill='Dark', trim='Cream', eave=1.1, rail=.9, rmat='Cream', emin=2.5, tw=.18)
    z += .7
    for i in range(len(S)):                            # brackets, string course, small upper windows
        a, b = S[i], S[(i + 1) % len(S)]; L = math.dist(a, b)
        with k.edge(a, b, .7):
            k.slab(0, L, 0, .22, .12, 'Cream')
            if L > 6: k.eavex(0, L, 4.7, .5, .15, 'Cream', br=1.65, brmat=Y); n = int(L / 3.3); [k.flower(L * j / n, 3.9, .26, 'Cream') for j in range(1, n)]
    k.part('roof'); w = 29; tw = [rot([p], 7)[0] for p in ((-24, 33.2), (32.3, 25), (25, -33), (-32.2, -26))]
    for x, y in tw:
        with k.at(x, y, z): k.chhatri(3.1, 3.3, Y, base=.7, fin=1.4, trim='Cream', dh=3.0)
    for a in range(4):
        with k.at(0, 0, z, a * 90):
            with k.at(0, -24.6):
                k.box(-5.4, 5.4, -2.6, 2.6, 0, .5, Y); R = rect(-5, 5, -2.2, 2.2); k.storey(R, .5, 3.3, Y, bay=2.2, ow=1.5, oh=2.5, opens=(0, 1, 2, 3), trim='Cream', eave=1.0, t=.3); k.bangla(9.6, 4.2, 3.8, 1.9, Y, fin=1.0); [_ch(k, x, 0, 3.8, Y) for x in ()]
    # char bagh roof garden
    k.box(-17.5, 17.5, -17.5, 17.5, z - .02, z + .25, 'Cream')
    for sx in (-1, 1):
        for sy in (-1, 1):
            k.box(*sorted((sx * 1.4, sx * 16.8)), *sorted((sy * 1.4, sy * 16.8)), z + .2, z + .42, 'Grass'); x0, x1 = sorted((sx * 1.4, sx * 16.8)); y0, y1 = sorted((sy * 1.4, sy * 16.8))
            for a, b in ((x0, y0), (x1, y0), (x1, y1), (x0, y1), ((x0 + x1) / 2, (y0 + y1) / 2)):
                with k.at(a * .93 + sx * .6, b * .93 + sy * .6, z + .4): k.lathe([(.25, 0), (.7, .5), (.75, 1.2), (.4, 2.0), (0, 2.4)], 6, 'Grass')
    with k.at(0, 0, z + .25): k.prism(ngon(8, 3.2), 0, .5, 'Cream', topmat='Cream'); k.prism(ngon(8, 2.5), .5, .55, 'Water'); k.lathe([(.2, .5), (.15, 1.2), (.7, 1.4), (.75, 1.5), (0, 1.45)], 8, 'Cream')
    k.save()
def _ch(*a): pass
