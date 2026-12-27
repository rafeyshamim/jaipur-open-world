"""Birla Mandir, Patrika Gate, Statue Circle, Raj Mandir, World Trade Park, Royal Gaitor"""
from kit import *
from palace import _c
def birla_mandir():
    k = K('birla_mandir', -14); k.sub = dict(White='Marble', Stone='Marble'); M = 'Marble'; F = 3.6
    k.prism(rect(-36, 36, -18, 18), -8, F - 1.4, M); k.prism(rect(-30, 30, -15, 17), F - 1.4, F, M); 
    for i, (a, b) in enumerate((((-36, -18), (36, -18)), ((36, -18), (36, 18)), ((36, 18), (-36, 18)), ((-36, 18), (-36, -18)))):
        L = math.dist(a, b)
        with k.edge(a, b, F - 1.4): (k.rail(0, L / 2 - 7, 0, 1, M, jali='Cream'), k.rail(L / 2 + 7, L, 0, 1, M, jali='Cream')) if i == 0 else k.rail(0, L, 0, 1, M, jali='Cream')
    k.stairs(-7, 7, -18 - 24 * .36, F - 1.4 - 24 * .24, 24, .24, .36, M); k.stairs(-7, 7, -15 - 6 * .36, F - 1.4, 6, .235, .36, M)
    # hall (three aisles, open porch) and coloured glass
    B = rect(-13, 13, -7, 12); z = k.storey(B, F, 7.2, M, bay=3.7, ow=2.0, sill=.9, oh=4.8, kind='cusp7', fill='Glass', trim='Cream', eave=1.1, rail=.9, tw=.16, skip=(0,))
    with k.edge(B[0], B[1]): k.band(arch(13, F, 3.4, 5, 'cusp9'), .25, 'Cream', 0, .1); k.flat(arch(13, F, 3.4, 5, 'cusp9')[::-1], 'Dark', 0, .02); [k.panel(13 + q * 6 - 1.6, 13 + q * 6 + 1.6, F + .8, F + 5.8, 'Cream') for q in (-1, 1)]
    with k.at(0, -11, 0): z1 = k.hall(4, 2, 4.1, 3.6, 6.0, M, M, r=.3, floor=F + .02, eave=1.2, rail=.8, kind='cusp7', deep=-F, trim='Cream')
    for x, y, r, zz, h in ((0, -11, 3.3, z1, 4.2), (0, 0, 5.0, z, 6.5)):   # porch dome and great hall dome
        with k.at(x, y, zz): k.prism(ngon(8, r * 1.12), 0, 1.4, M); k.lathe([(r * 1.02, 1.4), (r * 1.02, 2.2)], 24, 'Cream', smooth=False); k.dome(r, 2.2, h, M, n=16, fin=1.6, finmat='Brass')
    with k.at(0, 8.2, z):                               # tall curved shikhara over the shrine
        k.box(-4.4, 4.4, -4.4, 4.4, 0, 1.6, M); H = 16
        for s, dx, dy, hh, w in [(1, 0, 0, H, 3.9)] + [(0, a * 2.9, b * 2.9, H * .56, 1.9) for a in (-1, 1) for b in (-1, 1)] + [(0, a * 3.1, 0, H * .7, 2.0) for a in (-1, 1)] + [(0, 0, a * 3.1, H * .7, 2.0) for a in (-1, 1)]:
            with k.at(dx, dy, 1.6):
                n = 12 if s else 7; pr = [(w * 1.41 * (1 - .82 * (t / n) ** 1.9) * (1 if t % 2 else .965), hh * t / n) for t in range(n + 1)]; k.lathe(pr, 8, M, smooth=False, rib=.12, turn=0); r = pr[-1][0]; k.lathe([(r * .7, hh), (r * 1.25, hh + r * .35), (r * 1.25, hh + r * .7), (r * .5, hh + r), (0, hh + r)], 12, 'Cream', rib=.1)
                if s: k.finial(hh + r, 2.4); k.lathe([(.05, hh + 1), (.04, hh + 5.4)], 5, 'Brass'); k.add([(0, 0, hh + 5.4), (1.7, 0, hh + 4.9), (0, 0, hh + 4.4)], [(0, 1, 2), (2, 1, 0)], 'Glass')
    for x, y in ((-26, -11), (26, -11), (-26, 12), (26, 12)): _c(k, x, y, F, 2.0, 2.8, M, trim='Cream', fin=1)
    for x in (-11.4, 11.4): [_c(k, x, y, z, 1.2, 1.9, M, 1) for y in (-5.4, 10.4)]
    k.save()
def patrika_gate():
    k = K('patrika_gate', -12); k.sub = dict(Dark='Glass'); P, D = 'Pink', 11.; cols = ['YellowStone', 'Green', 'White', 'Glass']
    def painted(w, h, x, n=4, y=0.):                    # nested coloured outlines round an arch
        for i in range(n): k.band(arch(x, 0, w + .5 * i, h + .25 * i, 'cusp9'), .25, cols[(i * 1) % 4], y - .0, .05 + .02 * (n - i))
    big = (0, 6.4, 9.6); L = [(-13.4, 5.0, 7.0), (13.4, 5.0, 7.0), (-7.0, 2.6, 5.4), (7.0, 2.6, 5.4)]; k.wall(-5.2, 5.2, 0, 15.5, [(0, 0, 6.4, 9.6, 'cusp9', None, 0)], P, t=D + 1.6, y=-D / 2 - .8)
    for s in (-1, 1):
        a, b = sorted((s * 5.2, s * 9)); k.wall(a, b, 0, 10.4, [(s * 7, 0, 2.6, 5.4, 'cusp7', None, 0)], P, t=D, y=-D / 2); a, b = sorted((s * 9, s * 17.6)); k.wall(a, b, 0, 11.6, [(s * 13.4, 0, 5, 7, 'cusp9', None, 0)], P, t=D + .8, y=-D / 2 - .4)
    e = sorted((x - w / 2, x + w / 2) for x, w, _ in L + [big]); c = -17.6
    for a, b in e + [(17.6, 17.6)]: k.box(c, a, -D / 2, D / 2, -3, .02, P, skip='tb'); c = b
    for a in (0, 180):
        with k.at(0, 0, 0, a):
            with k.at(0, -D / 2 - .8): painted(6.4, 9.6, 0, 5); k.frame(-5.1, 5.1, .1, 15.3, .22, 'White', door=True); k.frame(-4.8, 4.8, .1, 12.4, .16, 'YellowStone', door=True); [k.flower(q * 3.6, 10.3, .8, 'White', n=8) for q in (-1, 1)]; [k.flower(q * 3.6, 10.3, .4, 'Green', y=-.02, n=8) for q in (-1, 1)]; [(k.band(arch(-4 + 1.6 * i, 12.9, 1.0, 1.9, 'cusp5'), .1, 'White', 0), k.flat(arch(-4 + 1.6 * i, 12.9, 1.0, 1.9, 'cusp5')[::-1], cols[i % 4], 0, .02)) for i in range(6)]; k.eavex(-5.4, 5.4, 15.4, 1.1, .35, 'White', br=1.5, brmat='YellowStone')
            for s in (-1, 1):
                with k.at(s * 7, -D / 2): painted(2.6, 5.4, 0, 2); k.eavex(-1.9, 1.9, 10.3, .8, .25, 'White'); k.frame(-1.75, 1.75, .1, 6.6, .12, 'White', door=True); k.panel(-1.4, 1.4, 6.9, 9.9, 'YellowStone')
                with k.at(s * 13.4, -D / 2 - .4): painted(5, 7, 0, 4); k.frame(-4.2, 4.2, .1, 11.4, .18, 'White', door=True); [k.flower(q * 2.9, 7.7, .55, 'YellowStone', n=8) for q in (-1, 1)]; k.eavex(-4.4, 4.4, 11.5, 1.0, .3, 'White', br=1.45, brmat='YellowStone'); [k.panel(-3.9 + 1.95 * i, -2.1 + 1.95 * i, 8.7, 10.9, cols[i % 3], vase=True) for i in range(4)]
    for y in [-D / 2 + 1.1 * i + .5 for i in range(10)]:                 # painted ribs along the passages
        for x, w, h in [big] + L[:2]:
            p = arch(x, 0, w, h, 'cusp9'); q = offset(p, -.12); m = cols[int(y * 3) % 4]; k.add([(a, y, b) for a, b in q] + [(a, y + .5, b) for a, b in q], [(i, i + len(q), i + 1 + len(q), i + 1) for i in range(len(q) - 1)], m)
    # end towers and nine roof pavilions
    for s in (-1, 1):
        with k.at(s * 19, 0):
            for y in (-3.6, 3.6):
                with k.at(0, y): O = ngon(8, 1.9); k.prism(O, -3, 10.8, P); [_pt(k, O, i, 10.8, cols) for i in range(8)]; k.eave(O, 10.7, .5, .16, 'White'); k.chhatri(1.35, 2.2, P, 'YellowStone', base=10.8 + .5, fin=.9) if 0 else _c(k, 0, 0, 10.8, 1.4, 2.2, P, dm='YellowStone')
            k.box(-1.2, 1.2, -2.6, 2.6, -3, 9.6, P)
    for x in (-13.4, 13.4):
        with k.at(x, 0, 11.6): k.storey(rect(-3.6, 3.6, -2.6, 2.6), 0, 3.2, P, bay=1.8, ow=1.3, oh=2.4, opens=(0, 2), fill='Green', t=.3, eave=.9, trim='White'); k.bangla(7.4, 5, 3.2, 1.8, 'YellowStone', fin=.9)
    with k.at(0, 0, 15.5): k.storey(rect(-4, 4, -3, 3), 0, 3.6, P, bay=2, ow=1.4, oh=2.7, opens=(0, 2), fill='Green', t=.3, eave=1.0, trim='White'); k.bangla(8.2, 5.8, 3.6, 2.1, 'YellowStone', fin=1.1)
    for s in (-1, 1): [_c(k, s * 4.3, y, 15.5, .8, 1.7, P, 1, dm='YellowStone') for y in (-5, 5)]; _c(k, s * 7, 0, 10.4, 1.5, 2.1, P, dm='YellowStone')
    k.save()
def _pt(k, O, i, h, cols):
    with k.edge(O[i], O[(i + 1) % 8]): L = math.dist(O[0], O[1]); [k.panel(.12, L - .12, .6 + 3.4 * j, 3.8 + 3.4 * j, cols[(i + j) % 3], w=.06) for j in range(3)]
def statue_circle():
    k = K('statue_circle', -14); k.sub = dict(White='Marble', Stone='Marble', Cream='RedStone'); M = 'Marble'
    for r, z in ((19, .15), (13.5, .5), (12, .85), (7.5, 1.2), (6.7, 1.55), (5.9, 1.9)): k.prism(ngon(32, r), -2, z, 'RedStone' if r > 11 else M)
    G = Ground('statue_circle')                           # lawns between four paths, inside the real ring road
    for q in range(4):
        a0, a1 = 90 * q + 4, 90 * q + 86; v = [(rr * cos(rad(a0 + (a1 - a0) * j / 12)), rr * sin(rad(a0 + (a1 - a0) * j / 12))) for rr in (20.5, 27, 33, 39, 45) for j in range(13)]; k.add([(*p, G(*rot([p], -14)[0]) + .14) for p in v], [(i * 13 + j, i * 13 + 13 + j, i * 13 + 14 + j, i * 13 + j + 1) for i in range(4) for j in range(12)], 'Grass')
    for i in range(8):                                   # flower beds, low lamps
        a = 45 * i; k.lathe([(9, .84), (9, 1.1), (11.4, 1.1), (11.4, .84)][::-1], 5, 'Grass', smooth=False, a0=a + 5, a1=a + 40)
        with k.at(*ngon(8, 16.2)[i], .15): k.column(.12, 1.3, M); k.lathe([(.1, 1.3), (.28, 1.55), (.1, 1.85), (0, 1.86)], 8, M)
    with k.at(0, 0, 1.9):
        k.chhatri(3.4, 5.0, M, M, base=.5, dh=3.2, fin=1.3, trim='RedStone'); k.box(-1.0, 1.0, -1.0, 1.0, .5, 1.9, M); k.box(-1.15, 1.15, -1.15, 1.15, 1.75, 1.95, 'RedStone')
        with k.at(0, 0, 1.95):                           # Sawai Jai Singh II, looking south: robe, sash, arms, turban
            k.lathe([(.55, 0), (.62, .1), (.4, 1.1), (.3, 1.45), (.36, 1.75), (.38, 2.0), (.16, 2.2), (.11, 2.3)], 14, M); k.lathe([(.11, 2.28), (.17, 2.38), (.18, 2.52), (.12, 2.66)], 10, M); k.lathe([(.18, 2.56), (.27, 2.62), (.27, 2.74), (.16, 2.86), (0, 2.92)], 10, M); k.lathe([(.32, 1.36), (.35, 1.42), (.32, 1.5)], 14, 'RedStone')
            for s in (-1, 1):
                q = [(s * .36, 0, 1.92), (s * .52, -.05, 1.45), (s * .3, -.42, 1.35)]
                for a, b in zip(q, q[1:]): limb(k, a, b, .1, M)
            limb(k, (.42, -.3, 1.5), (.5, .15, .1), .03, M); limb(k, (0, -.15, 2.44), (0, -.24, 2.4), .04, M); k.add([(-.04, -.2, 2.75), (.04, -.2, 2.75), (0, -.2, 3.15)], [(0, 1, 2), (2, 1, 0)], M)
    k.save()
def limb(k, a, b, r, m, n=6):
    a, b = np.array(a, float), np.array(b, float); d = (b - a) / np.linalg.norm(b - a); u = np.cross(d, (0, 0, 1.) if abs(d[2]) < .9 else (1., 0, 0)); u /= np.linalg.norm(u); w = np.cross(d, u); v = [p + r * (u * cos(2 * pi * i / n) + w * sin(2 * pi * i / n)) for p in (a - d * r * .4, b + d * r * .4) for i in range(n)]; k.add(v, [(i, (i + 1) % n, (i + 1) % n + n, i + n) for i in range(n)] + [tuple(range(n))[::-1], tuple(range(n, 2 * n))], m, False)
def raj_mandir():
    k = K('raj_mandir', -114); k.sub = dict(Marble='White', Stone='Cream'); W, D = 22, 30.5                          # front (-y) looks west to Bhagwan Das Road
    def wave(z, amp, y, w=W, seg=48, ph=0.): return [(-w + 2 * w * i / seg, y - amp * (.55 + .45 * cos(2 * pi * (i / seg * 2.0 + ph))) - amp * .5 * cos(pi * (i / seg - .5))) for i in range(seg + 1)]
    k.prism(rect(-W, W, -D + 7, D), -3, 12.5, 'Cream', topmat='White'); k.box(-W + 4, W - 4, -D + 14, D - 4, 12.5, 15.5, 'Cream')
    for i in range(1, 9): [k.box(q * W - .15 if q < 0 else q * W, q * W if q < 0 else q * W + .15, -D + 8 + i * 5.6, -D + 8.5 + i * 5.6, 0, 12.4, 'White', col=False) for q in (-1, 1)]
    lay = [(3.6, 4.3, 5.2, 'White', 0), (4.3, 5.6, 4.2, 'Pink', .06), (5.6, 6.3, 5.0, 'White', .1), (6.3, 7.8, 3.6, 'Cream', .16), (7.8, 8.4, 4.7, 'White', .2), (8.4, 10.0, 3.0, 'Pink', .27), (10.0, 10.6, 4.3, 'White', .33), (10.6, 12.4, 2.2, 'Cream', .4), (12.4, 13.1, 3.6, 'White', .46), (13.1, 14.4, 1.6, 'Pink', .5), (14.4, 15.0, 2.6, 'White', .55)]   # meringue: wavy layers
    for i, (a, b, amp, m, ph) in enumerate(lay): w = W + (.5 if m == 'White' else 0) - max(0, i - 6) * 1.1; p = wave(0, amp, -D + 7, w, ph=ph); k.prism(p + [(w, -D + 9), (-w, -D + 9)], a, b, m, bottom=True)
    k.box(-W, W, -D + 6.6, -D + 7, -3, 3.6, 'Pink', col=False)
    for i in range(9): x = -16 + 4 * i; k.box(x - 1.5, x + 1.5, -D + 6.45, -D + 6.6, .3, 3.1, 'Glass', col=False); k.box(x + 1.8, x + 2.2, -D + 1.8 - 0, -D + 2.2, 0, 3.7, 'White') if i % 2 else None
    k.prism(rect(-W, W, -D, -D + 7), -3, .35, 'White'); k.stairs(-W, W, -D - .7, .0, 2, .17, .35, 'White')
    for i in range(9):                                    # nine stars for the nine gems
        x, z = -15 + 3.75 * i, 8.9 + 2.4 * sin(i * .8); y = -D + 7 - 5.6; v = [(x + (1.0 if j % 2 == 0 else .42) * cos(pi * j / 5 + pi / 2), y, z + (1.0 if j % 2 == 0 else .42) * sin(pi * j / 5 + pi / 2)) for j in range(10)]; k.add(v + [(a, y + .25, b) for a, _, b in v] + [(x, y - .25, z)], [(j, (j + 1) % 10, 20) for j in range(10)] + [tuple(range(19, 9, -1))] + [(j, j + 10, (j + 1) % 10 + 10, (j + 1) % 10) for j in range(10)], 'Brass'); k.box(x - .05, x + .05, y + .2, y + 4, z - .05, z + .05, 'Brass', col=False)
    text(k, 'RAJ MANDIR', 2.4, 'White', 0, 15.3, -D + 4.2, t=.3); k.box(-9, 9, -D + 4.3, -D + 4.6, 15.0, 15.3, 'White', col=False); [k.box(x - .1, x + .1, -D + 4.2, -D + 4.5, 14.8, 15.4, 'White', col=False) for x in (-8, 0, 8)]
    k.save()
def world_trade_park():
    k = K('world_trade_park', -13); S = clean(rot(data('world_trade_park')['site'][0], 13)); k.sub = dict(Stone='White', Dark='Glass'); ca = lambda p: sum(q[0] for q in p) / len(p)
    for nm, p, n, hh in (('north', clip(S, 1, 6.5, None), 10, 4.2), ('south', clip(S, 1, None, -6.5), 9, 4.2)):
        k.part(nm); p = clean(p, .8); k.prism(p, -5, .4, 'White'); q = inset(p, .35); z = .4
        for i in range(n):
            h = 5.2 if i == 0 else hh; k.prism(q, z, z + h - .75, 'Glass', top=False); k.prism(p if i % 3 else offset(p, -.3, True), z + h - .75, z + h, 'White' if i else 'Brass', bottom=True, col=False)
            for a, b in zip(q, q[1:] + q[:1]):
                L = math.dist(a, b); m = int(L / 1.8)
                if L > 1:
                    with k.edge(a, b, z): [k.slab(L * j / m - .05, L * j / m + .05, 0, h - .75, .1, 'White') for j in range(m + 1) if m]
            z += h
        k.cap([p], z, 'White', col=True); c = cen(p); k.prism(offset(inset(p, 3), 0, True), z, z + 3, 'Glass', topmat='White')
        for a, b in zip(p, p[1:] + p[:1]):
            with k.edge(a, b, z): k.rail(0, math.dist(a, b), 0, 1.2, 'White')
        ys = min(p, key=lambda t: abs(t[1]) + 0 * t[0]); w0, w1 = min(t[0] for t in p if abs(abs(t[1]) - 6.5) < .6), max(t[0] for t in p if abs(abs(t[1]) - 6.5) < .6)
        if nm == 'north': W0 = (w0, w1)
        else: W0 = (max(W0[0], w0), min(W0[1], w1))
        k.part('signs'); e = max(((a, b) for a, b in zip(p, p[1:] + p[:1])), key=lambda t: math.dist(*t) * (1 if t[1][1] < t[0][1] else .5))
        with k.edge(*e): text(k, 'WTP', 3.0, 'Pink', math.dist(*e) / 2, z - 5.5, -.6, t=.3)
    k.part('bridge'); a, b = W0[0] + 2, W0[1] - 2; k.box(a, b, -7.2, 7.2, 17, 17.6, 'White', skip=''); k.box(a, b, -7.2, 7.2, 28.6, 29.4, 'White', skip=''); k.box(a + .3, b - .3, -7, 7, 17.6, 28.6, 'Glass')
    for q, s in ((a, -1), (b, 1)):
        for i in range(8): k.box(min(q, q - s * .3), max(q, q - s * .3), -7 + 2 * i - .07, -7 + 2 * i + .07, 17.6, 28.6, 'White', col=False)
        with k.edge((a, 7), (a, -7)) if s < 0 else k.edge((b, -7), (b, 7)): text(k, 'WORLD TRADE PARK', 1.25, 'Pink', 7, 22.5, 0, t=.25)
    k.part('base'); R = rect(-19, 19, -7, 7); k.box(a - 1, b + 1, -7, 7, -4, .25, 'White')
    k.save()
def royal_gaitor():
    k = K('royal_gaitor', 10); G = Ground('royal_gaitor'); D = data('royal_gaitor'); k.sub = dict(White='Marble', Stone='YellowStone'); A = 10
    for i, b in enumerate(D['bld']):
        p = clean(rot(b['p'][0], -10)); w = min(max(t[0] for t in p) - min(t[0] for t in p), max(t[1] for t in p) - min(t[1] for t in p)) / 2 - .3; x, y = cen(p); lo, hi = G.span(rot(rect(x - w, x + w, y - w, y + w), A)); big = w > 4; m = 'Marble' if 'Sawai' in b['name'] or i % 2 == 0 else 'YellowStone'; s = 1.1 if big else .45
        with k.at(x, y):
            k.prism(rect(-w, w, -w, w), lo - 3, hi + s, m); f = hi + s; n = int(max(4, 1 + (f - G(*rot([(x, y - w - 1)], A)[0]) + .3) / .2)); k.stairs(-1.3, 1.3, -w - n * .32, f - n * .2, n, .2, .32, m); q = w - 1.0; Q = rect(-q, q, -q, q)
            for j in range(4):                            # carved plinth
                with k.edge(rect(-w, w, -w, w)[j], rect(-w, w, -w, w)[(j + 1) % 4]): k.slab(0, 2 * w, f - .2, f - .04, .1, 'YellowStone' if m == 'Marble' else 'Marble'); [k.flower(.6 + 1.05 * t, f - .6, .3, 'YellowStone' if m == 'Marble' else 'Marble') for t in range(int((2 * w - .6) / 1.05)) if big and abs(.6 + 1.05 * t - w) > 1.5 or j]
            nb = 3 if big else 1; sx = 2 * q / nb; h = 4.4 if big else 2.6
            z = k.hall(nb, nb, sx, sx, h, m, m, r=.2 if big else .13, floor=f + .15, eave=1.2 if big else .6, rail=0, deep=-(f - .05), inner=False, kind='cusp7' if big else 'cusp5', fm=m)
            r = sx * 1.02 if big else q * .82
            with k.at(0, 0, z): k.prism(ngon(8, r * 1.12), 0, .7 if big else .25, m); k.lathe([(r * 1.03, .7 if big else .25), (r * 1.03, 1.3 if big else .5)], 20, 'YellowStone' if m == 'Marble' else m, smooth=False); k.dome(r, 1.3 if big else .5, r * 1.12, m, n=16, fin=r * .5)
            if big: [_c(k, sx_ * (q - .9), sy_ * (q - .9), z, .95, 1.5, m, base=.3) for sx_ in (-1, 1) for sy_ in (-1, 1)]; [k.at(0, 0) for _ in ()]
            if big:
                with k.at(0, 0, f + .15): k.box(-1.1, 1.1, -1.1, 1.1, 0, .6, m); k.lathe([(.7, .6), (.5, .75), (.12, .9), (0, .92)], 12, m)
    k.save()
