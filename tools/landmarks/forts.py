"""Amber, Nahargarh, Jaigarh"""
from kit import *
from palace import _c, _jh, _in
Y, C, Wt = 'YellowStone', 'Cream', 'White'
def bastion(k, G, x, y, ang, r, top, mat=Y, ch=True, n=10, deep=4):
    g = G(*rot([(x, y)], ang)[0])
    with k.at(x, y):
        k.lathe([(r * 1.12, g - deep), (r, max(g + 1, top - 5)), (r, top)], n, mat, smooth=False, col=True); k.cap([ngon(n, r)], top, C, col=True); Q = ngon(n, r)
        for i in range(n):
            with k.edge(Q[i], Q[(i + 1) % n], top): k.merlons(0, math.dist(Q[0], Q[1]), 0, mat, h=.8, w=.9, edge=Wt)
        if ch: _c(k, 0, 0, top, r * .55, 2.4, mat, 0, dm=mat)
def drop(k, G, x0, x1, y, z, ang, out=1, mat=Y, side=0):
    """outside steps from a gate sill down to the ground in front of a wall frame"""
    g = min(G(*rot([(x0, y)], ang)[0]), G(*rot([(x1, y)], ang)[0])); return max(1, int((z - g + .6) / .24))
def amber_fort():
    k = K('amber_fort', 60); k.sub = dict(Marble='White', Stone='Cream', Pink='YellowStone', Brass='Cream', RedStone='Cream', Water='Green', Glass='White', Wood='Dark'); A = 60; G = Ground('amber_fort'); S = [clean(rot(l, -60)) for l in data('amber_fort')['site']]; gz = lambda x, y: G(*rot([(x, y)], A)[0])
    def wing(x0, x1, y0, y1, z, hs, **o):
        q = dict(bay=4.6, ow=2.2, eave=.8, rmat=C, kind='cusp3', trim=Wt, tt=.03, mw=1.15, mer=.8, up=dict(ow=1.4, sill=.7, oh=2.3, fill='Green', kind='point')); q.update(o); up = q.pop('up'); m, rl = q.pop('mer'), q.pop('rail', 0)
        for i, h in enumerate(hs): e = i == len(hs) - 1; z = k.storey(rect(x0, x1, y0, y1), z, h, Y, roof=e, mer=m if e else 0, rail=rl if e else 0, **{**q, **(up if i else {})})
        return z
    def podium(x0, x1, y0, y1, z, name):
        """high retaining walls with string courses and blind arches down to the real ground"""
        R = rect(x0, x1, y0, y1); lo, _ = G.span(rot(R, A)); k.prism(R, lo - 4, z, Y, topmat=C)
        for i in (0, 2):
            a, b = R[i], R[(i + 1) % 4]; L = math.dist(a, b)
            with k.edge(a, b):
                k.slab(0, L, z - .5, z - .25, .14, Wt); k.slab(0, L, z - 6, z - 5.8, .1, Wt); n = int(L / 5)
                for j in range(n):
                    x = L * (j + .5) / n; p = (a[0] + (b[0] - a[0]) * x / L, a[1] + (b[1] - a[1]) * x / L)
                    if gz(*p) < z - 6.5: k.band(arch(x, z - 5.2, 2.4, 4, 'point'), .16, C, 0, .05); k.flat(arch(x, z - 4.6, 1.0, 1.9, 'point')[::-1], 'Dark', 0, .012)
                    if gz(*p) < z - 12: k.flat(arch(x, z - 9.5, .7, 1.3, 'point')[::-1], 'Dark', 0, .012); k.box(x - 2.6, x - 2.1, -.7, 0, gz(*p) - 4, z - 6.2, Y, skip='bk', col=False)
    # ---- 1 Jaleb Chowk with Suraj Pol and Chand Pol
    k.part('jaleb'); F = 17.; podium(73, 183, -56, 24, F, 'jaleb')
    for r in ((79, 113, -56, -48), (129, 176, -56, -48), (79, 137, 13, 24), (153, 176, 13, 24)): wing(*r, F, (4.8,) if r[2] < 0 else (4.8, 4.2), paint='lite')
    wing(176, 183, -56, 24, F, (4.8, 4.2)); wing(73, 79, -56, -4, F, (5.6,)); wing(73, 79, 12, 24, F, (5.6,))
    for x, y, a, nm in ((121, -57, 0, 1), (145, 25, 180, 0)):
        with k.at(x, y, 0, a):
            k.passage(-8, 8, F, F + 11.5, 4.6, 6.2, 11, Y); [_c(k, q, 1.6, F + 11.5, 1.35, 2.1, Y) for q in (-6, 6)]; _c(k, 0, 5.5, F + 11.5, 2.3, 2.6, Y); g = min(gz(x, y - 9 if a == 0 else y + 9), F - .5); n = max(2, int((F - g + .8) / .25)); k.stairs(-4, 4, -n * .42, F - n * .25, n, .25, .42, C); k.box(-4.5, -4, -n * .42, 0, g - 4, F - n * .12, Y); k.box(4, 4.5, -n * .42, 0, g - 4, F - n * .12, Y)
    k.box(75, 180, -14, -13.2, F, F + .35, C) if 0 else None
    with k.at(128, -18, F): k.prism(ngon(8, 5), 0, .5, C); k.prism(ngon(8, 4.3), .5, .9, 'Grass'); k.lathe([(.4, .9), (.3, 3), (2.4, 4), (3, 5.5), (2, 7.2), (0, 8)], 8, 'Grass', col=False)
    # ---- 2 court of Diwan-i-Aam; Singh Pol up the great stairs
    k.part('diwan'); F2 = 21.; podium(22, 73, -56, 30, F2, 'diwan')
    with k.edge((79.5, -4), (79.5, 12)): k.passage(0, 16, F2, F2 + 9.5, 4, 5.6, 7.5, Y); [_c(k, q, 2, F2 + 9.5, 1.4, 2.1, Y) for q in (2, 14)]; k.stairs(3, 13, -16 * .4, F, 16, .25, .4, C); k.box(0, 16, 0, 7.5, F - 1, F2, Y)
    with k.at(57, -36.5, F2):
        z = k.hall(4, 4, 4.3, 4.3, 5.8, C, 'White', r=.28, floor=.9, eave=1.6, rail=.9, kind='cusp7', deep=1); [k.stairs(-3, 3, -9.3 - 1.75, -.02, 5, .18, .35, C) for _ in (0,) if 0]
        with k.at(0, 0, 0, 180): k.stairs(-3, 3, -9.3 - 1.75, 0, 5, .18, .35, C)
        with k.at(0, 0, 0, 270): k.stairs(-3, 3, -9.3 - 1.75, 0, 5, .18, .35, C)
        [_c(k, sx * 7.4, sy * 7.4, z, 1.2, 1.9, C, 1) for sx in (-1, 1) for sy in (-1, 1)]
    k.storey(rect(30, 72, -56, -50), F2, 4.6, Y, bay=4, ow=2.6, oh=3.6, opens=(0, 2), skip=(1, 3), rmat=C, eave=.8, rail=.8, tt=.03, t=.4); wing(28, 73, 4, 30, F2, (4.6, 4.2), paint='lite'); wing(66, 73, -50, -4, F2, (0.9,), mer=0, eave=0) if 0 else None
    # Ganesh Pol: the painted gate to the private palace
    k.part('ganesh'); F3 = 24.5
    with k.edge((29.5, -31), (29.5, -9)):
        k.box(0, 22, 0, 8, F2 - 1, F3, Y); k.passage(0, 22, F3, F3 + 13.2, 4.4, 6.6, 8, C, eave=1.3, mer=0); n = 14; k.stairs(5, 17, -n * .4, F2, n, .25, .4, C)
        for q in (-1, 1):
            k.band(arch(11 + q * 7, F3 + .8, 3.6, 5.8, 'cusp7'), .22, 'White', 0, .08); k.flat(arch(11 + q * 7, F3 + .8, 3.6, 5.8, 'cusp7')[::-1], 'Green', 0, .02); k.vase(11 + q * 7, F3 + 1.5, 3.6, 'White', y=-.03); k.jali(11 + q * 7 - 2.2, 11 + q * 7 + 2.2, F3 + 8.1, F3 + 11, 10, 7, 'White')
        k.jali(8.6, 13.4, F3 + 8.1, F3 + 11.2, 12, 8, 'White'); k.slab(0, 22, F3 + 7.5, F3 + 7.75, .12, 'Green'); k.slab(0, 22, F3 + 11.7, F3 + 11.95, .12, 'Green'); [k.flower(1 + i * 1.25, F3 + 12.35, .3, 'Green', n=8) for i in range(17)]
        k.storey(rect(4, 18, .8, 7.2), F3 + 13.2, 3.4, C, bay=2.3, ow=1.4, oh=2.5, fill='Dark', eave=1, roof=True, kind='cusp5')
        with k.at(11, 4, F3 + 16.6): k.bangla(12, 5.6, 0, 2.2, C, fin=1.0)
        for q in (2, 20): _c(k, q, 2, F3 + 13.2, 1.4, 2.2, C)
    # ---- 3 garden court, Sheesh Mahal and Sukh Niwas
    k.part('sheesh'); podium(-42, 22, -56, 42, F3, 'sheesh'); wing(-28, 22, 11, 42, F3, (4.8, 4.4), paint='lite', rail=.9, mer=0); wing(21.6, 29.4, -56, -31.2, F3, (4.6,)); wing(21.6, 29.4, -8.8, 11, F3, (4.6,)); k.box(21.6, 29.4, -56, 11, F2 - 2, F3, Y)
    with k.at(-4, -44, F3):                            # Jai Mandir: mirror hall below, Jas Mandir above
        z = k.hall(7, 3, 4.0, 4.0, 5.2, 'White', 'White', r=.24, floor=.9, eave=1.5, rail=.9, kind='cusp7', deep=1); k.box(-14, 14, -6.6, -5.9, .9, 6.1, 'White')
        for j in range(3):
            for i in range(28): k.frame(-14 + i, -13.1 + i, 1.4 + j * 1.0, 2.2 + j * 1.0, .1, ('Green', 'Cream')[(i + j) % 2], y=5.9) if 0 else None
        with k.at(0, -5.9, 0, 0), k.at(0, 0, 0, 180): [(k.panel(-13.8 + 4 * i, -10.2 + 4 * i, 1.3, 4.2, 'Green', y=0), k.flower(-12 + 4 * i, 4.6, .3, 'Cream', n=8)) for i in range(7)]
        with k.at(0, 0, 0, 180): k.stairs(-3, 3, -6.7 - 1.75, 0, 5, .18, .35, 'White')
        z = k.storey(rect(-10, 10, -5, 3.5), z, 3.8, 'White', bay=3.3, ow=2, oh=2.8, eave=1.0, rail=.7, rmat=C, fill='Dark'); k.bangla(8.5, 5.5, z, 2.0, C, fin=.9); [_c(k, sx * 8.6, -.8, z, 1.3, 2.0, 'White') for sx in (-1, 1)]
    k.box(-25, 17, -34, 8, F3, F3 + .3, 'White')
    for i in range(3):
        for j in range(3):
            if (i, j) != (1, 1): x, y = -24 + i * 13.6, -33 + j * 13.6; k.box(x, x + 12.4, y, y + 12.4, F3 + .3, F3 + .55, 'Grass')
    with k.at(-4.2, -13.2, F3): k.prism(ngon(8, 6), .3, .7, 'White'); k.prism(ngon(8, 5), .7, .74, 'Green'); k.lathe([(.4, .7), (.25, 1.5), (.9, 1.8), (0, 1.75)], 8, 'White')
    # ---- 4 palace of Man Singh with the Baradari
    k.part('mansingh'); F4 = 28.; podium(-90, -42, -43, 30, F4, 'man'); wing(-84, -46, -43, -33, F4, (4.6, 4.2)); wing(-84, -46, 6, 30, F4, (4.6, 4.2), paint='lite')
    with k.edge((-37.5, -18), (-37.5, -8)): k.box(0, 10, 0, 8.5, F3 - 1, F4, Y); k.passage(0, 10, F4, F4 + 8, 2.6, 4, 8.5, Y); k.stairs(3, 7, -14 * .4, F3, 14, .25, .4, C)
    for a, b in ((-43, -18), (-8, 30)): wing(-46, -37.5, a, b, F3 if 0 else F4, (4.6, 4.2)); k.box(-46, -37.5, a, b, F3 - 2, F4, Y)
    with k.at(-64, -13.5, F4): z = k.hall(3, 3, 4.2, 4.2, 4.8, C, 'White', r=.25, floor=.7, eave=1.4, rail=.8, deep=1); [_c(k, sx * 5.4, sy * 5.4, z, 1.1, 1.8, C, 1) for sx in (-1, 1) for sy in (-1, 1)]
    F5 = 35.2; podium(-118, -84, -43, 30, F5, 'upper'); wing(-118, -106, -43, 30, F5, (4.8,)); wing(-106, -84, -43, -30, F5, (4.8,)); wing(-106, -84, 14, 30, F5, (4.8,))
    with k.edge((-84, -30), (-84, 14)): k.rail(0, 44, F5, 1, Y, jali=Wt)
    for x, y, t in ((-118, -43, F5 + 6), (-118, 30, F5 + 6), (-42, -56, F3 + 7), (22, -57, F3 + 7), (73, -57, F2 + 6), (183, -56, F + 7), (183, 24, F + 7), (73, 30, F2 + 10), (22, 42, F3 + 11), (-42, 42, F3 + 11)): bastion(k, G, x, y, A, 4.2, t)
    # ---- 5 rampart towards Jaigarh
    k.part('rampart'); E = clean(clip(S[0], 0, None, -118)); k.prism(E, 20, 38.2, Y, topmat=C)
    for i in range(len(E)):
        a, b = E[i], E[(i + 1) % len(E)]; L = math.dist(a, b)
        with k.edge(a, b): k.merlons(0, L, 38.2, Y, h=1.0, w=1.1, edge=Wt) if L > 1 else None
    k.part('windows')                                  # hanging bays on the lake side
    for x, z in [(x, F3 + 5.6) for x in (-32, -24, 12)] + [(x, F2 + 1) for x in (35, 45, 55, 65)] + [(x, F4 + 5.2) for x in (-78, -68, -58)] + [(x, F + .8) for x in (88, 100, 140, 152, 164)]:
        y = -43 if x < -46 else -56
        with k.at(x, y, z): k.jharokha(2.4, 2.8, C, d=1.0, glass='Dark')
    k.save()
def nahargarh():
    k = K('nahargarh', 49); k.sub = dict(Marble='White', Stone='Cream', Brass='Cream'); A = 49; G = Ground('nahargarh'); F = .8
    # Madhavendra Bhawan: identical suites round a court, two storeys, domed roof rooms
    k.part('bhawan'); O = rect(-68, -4, -24, 26); I = rect(-54, -18, -12, 14); k.prism(O, -16, F, Y, topmat=C); o = dict(bay=3.6, ow=1.7, rmat=C, tt=.03, eave=.9, paint=True, trim=Wt); z = k.storey(O, F, 4.6, Y, holes=[I], roof=False, **o); z = k.storey(O, z, 4.3, Y, holes=[I], **{**o, 'ow': 1.3, 'sill': .6, 'oh': 2.4, 'fill': 'Green', 'paint': 'lite', 'rail': .9})
    for i in range(4):                                 # corner domes and the suites' bangla rooms on the roof
        x, y = ((-63, -19), (-9, -19), (-9, 21), (-63, 21))[i]
        with k.at(x, y, z): k.storey(ngon(8, 3.2), 0, 2.8, Y, bay=2, ow=1.2, oh=2, eave=.8, tt=.03); k.dome(3.0, 2.8, 2.6, Y, n=12, fin=1.2)
    for x, y, a in [(x, -18, 0) for x in (-50, -36, -22)] + [(x, 20, 0) for x in (-50, -36, -22)] + [(-62, 1, 90), (-10, 1, 90)]:
        with k.at(x, y, z, a): k.storey(rect(-3.4, 3.4, -2.2, 2.2), 0, 2.7, Y, bay=2, ow=1.1, oh=1.9, eave=.7, tt=.03, roof=False); k.bangla(6.6, 4.2, 2.7, 1.5, Y, fin=.8)
    for a, b in ((O[0], O[1]),):
        with k.edge(a, b): [k.jharokha(2.3, 2.8, C, d=1) if 0 else None for _ in ()]; [_jh(k, x, F + 5.2, C) for x in (9, 20.5, 32, 43.5, 55)]
    # audience pavilion and forecourt
    k.part('court'); Q = rect(-3, 62, -31, 34); k.prism(Q, -14, F, Y, topmat=C)
    for r in ((-3, 62, 27, 34), (55, 62, -31, 27), (-3, 8, 12, 27)): k.storey(rect(*r), F, 4.2, Y, mer=.8, **{**o, 'paint': 'lite', 'eave': .7})
    with k.at(28, -20, F): z = k.hall(8, 3, 4.2, 4.2, 4.8, C, Y, r=.25, floor=.6, eave=1.3, rail=.8, deep=1); [_c(k, sx * 15, 0, z, 1.6, 2.2, Y) for sx in (-1, 1)]
    with k.at(28, 8, F): k.prism(rect(-9, 9, -6, 6), 0, .5, 'White', topmat='White'); k.box(-8, 8, -5, 5, .5, .54, 'Glass', col=False)
    for a, b in ((Q[0], Q[1]),):
        with k.edge(a, b): k.merlons(0, 65, F, Y, h=.9, w=1, edge=Wt)
    for x, y in ((-68, -24), (-3, -31), (62, -31), (62, 34), (-68, 26)): bastion(k, G, x, y, A, 4, 7.5, ch=x in (62, -68), deep=8)
    g = G(*rot([(-3.5, 30)], A)[0])
    with k.edge((-3, 34.4), (-3, 27)): k.box(-2, 9, 0, .8, -12, F, Y); k.box(0, 7.4, -.8, 0, F, F + 6, Y); k.band(arch(3.7, F, 3, 4.4, 'cusp7'), .2, Wt, -.8); k.flat(arch(3.7, F, 3, 4.4, 'cusp7')[::-1], 'Green', -.8, .01)
    k.save()
def jaigarh():
    k = K('jaigarh', 0); k.sub = dict(Marble='White', Stone='Cream', Pink='RedStone', Wood='Dark', Brass='Cream'); G = Ground('jaigarh'); D = data('jaigarh'); H = clean(D['hull'][0]); n = 0; RD = [l for l in D['roads'] if len(l) > 1]
    for i, b in enumerate(D['bld']):                   # the real buildings inside the fort
        p = clean(b['p'][0]); a = abs(area2(p)) / 2; c = cen(p); k.part('fort_%d' % (0 if c[1] < -300 else 1 if c[1] < -60 else 2))
        if a < 30 or a < 900 and any(_in(q, p) for l in RD for q in dens(l, 1)): continue          # gatehouses over a road stay open
        holes = [clean(h) for h in b['p'][1:] if abs(area2(h)) > 60]; L = [math.dist(p[j - 1], p[j]) for j in range(len(p))]; lo, hi = G.span(p); z = min(hi + .15, lo + 4); k.prism(p, lo - 4, z, Y, topmat=C, holes=holes); hs = (4.4, 4.0) if a > 500 else (4.2,)
        for j, h in enumerate(hs): e = j == len(hs) - 1; z = k.storey(p, z, h, Y, holes=holes, bay=5.6, ow=2.0, oh=h * .68, kind='point', mw=1.3, eave=.7, mer=.8 if e and i % 3 else 0, rail=.8 if e and not i % 3 else 0, rmat=C, tt=.03, tw=.12, roof=e)
        if a > 350 and min(L) > 3: _c(k, *c, z, 1.7, 2.3, Y) if _in(c, p) and not holes else None
    # Diya Burj: the watch tower
    k.part('tower'); x, y = -148, -372; g = G(x, y)
    with k.at(x, y, g):
        k.prism(rect(-6, 6, -6, 6), -5, 1, Y); z = 1; r = 5.0
        for i in range(7):
            h = 4.2 - i * .15; z = k.storey(ngon(8, r), z, h, Y, bay=9, ow=1.2, sill=.7, oh=2.3, tw=.12, eave=.7, rmat=C, tt=.03); r -= .32
        Q = ngon(8, r + .3); [(_e(k, Q, i, z)) for i in range(8)]; _c(k, 0, 0, z, 1.8, 2.4, Y, fin=1.2)
    # Jaivana, the great cannon, under its open shed
    ol = [clean(b['p'][0]) for b in D['bld']]; ol = [q + q[:1] for q in ol] + RD + [q for q, _ in D['walls']] + [[(-155, -372), (-141, -372)]]; x, y = max(((u, v) for u in range(-200, 100, 6) for v in range(-560, -250, 6) if _in((u, v), H) and not any(_in((u, v), q) for q in ol[:len(D['bld'])])), key=lambda q: min(near(q, ol), 13) + G(*q) * .2); g = G(x, y); print('cannon', x, y, round(near((x, y), ol), 1))
    with k.at(x, y, g + .2, 40):
        k.hall(3, 2, 4.4, 4.2, 5, Y, C, r=.25, floor=.3, eave=1.2, rail=0, deep=3, inner=False)
        for a, b in ((-1.6, 1.37), (3.4, .7)):
            for q in (-1, 1): wheel(k, a, q * 1.25, .3 + b, b)
        k.box(-3.2, 4, -.7, .7, 1.2, 1.55, 'Dark', skip='')
        with k.at(0, 0, 2.35):
            n = 14; pr = [(-3.6, 0), (-3.6, .62), (-3.2, .72), (-1, .66), (-.9, .6), (2.4, .5), (2.5, .62), (2.75, .62), (2.75, .28), (1.8, .26), (1.8, 0)]; v = [(x, r * cos(2 * pi * j / n), r * sin(2 * pi * j / n) + .05 * (x + 3.6)) for x, r in pr for j in range(n)]; k.add(v, [(i * n + j, i * n + (j + 1) % n, i * n + n + (j + 1) % n, i * n + n + j)[::-1] for i in range(len(pr) - 1) for j in range(n)], 'Dark', True); k.cbox(-3.6, 2.7, -.6, .6, -.6, .6)
    # battlements on the ramparts that the map draws (5.4 m high), bastions along them
    k.part('ramparts'); s = 0
    for q, kd in D['walls']:
        if kd != 'city_wall': continue
        for a, b in zip(q, q[1:]):
            L = math.dist(a, b)
            if L < .8 or max(G(*a), G(*b)) < -70: continue
            n = max(1, round(L / 5)); m = max(1, round(5 / 1.6)); dx, dy = (b[0] - a[0]) / L, (b[1] - a[1]) / L
            for i in range(n):
                p, e = L * i / n, L * (i + 1) / n; g0, g1 = (G(a[0] + dx * u, a[1] + dy * u) + 5.35 for u in (p, e)); m = max(1, round((e - p) / 2.3)); v, f = [], []
                for sd in (-.75, .55):
                    v = []; f = []
                    for j in range(m):
                        u0 = p + (e - p) * (j + .08) / m; u1 = p + (e - p) * (j + .92) / m; z = g0 + (g1 - g0) * (j + .5) / m; o = len(v); v += [(u, sd + w, z + h) for w in (0, .3) for u, h in ((u0, -.2), (u1, -.2), (u1, .85), ((u0 + u1) / 2, 1.35), (u0, .85))]; f += [tuple(o + t for t in t5) for t5 in ((0, 1, 2, 3, 4), (9, 8, 7, 6, 5), (2, 7, 8, 3), (3, 8, 9, 4))]
                    with k.edge(a, b): k.add(v, f, Y)
            s += L
            if s > 95 and near(b, RD) > 8: s = 0; g = G(*b); k.nocol = 0; bastion(k, G, b[0], b[1], 0, 4.4, g + 7.6, ch=False, n=9)
    k.save()
def near(p, lines):
    b = 1e9
    for l in lines:
        for (x0, y0), (x1, y1) in zip(l, l[1:]):
            dx, dy = x1 - x0, y1 - y0; t = min(1, max(0, ((p[0] - x0) * dx + (p[1] - y0) * dy) / (dx * dx + dy * dy + 1e-9))); b = min(b, math.hypot(p[0] - x0 - t * dx, p[1] - y0 - t * dy))
    return b
def _e(k, Q, i, z):
    with k.edge(Q[i], Q[(i + 1) % 8], z): k.rail(0, math.dist(Q[0], Q[1]), 0, .9, Y, jali=Wt)
def wheel(k, x, y, z, r):
    n = 14
    v = [(x + r * cos(2 * pi * i / n), y + d, z + r * sin(2 * pi * i / n)) for d in (-.09, .09) for i in range(n)]; k.add(v, [tuple(range(n)), tuple(range(2 * n - 1, n - 1, -1))] + [(i, i + n, (i + 1) % n + n, (i + 1) % n) for i in range(n)], 'Dark')
