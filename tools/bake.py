"""Step 2: clean layers -> one packed file for every 256 m tile (city/t/) that the game can put on screen directly.
python tools/bake.py            everything
python tools/bake.py x z r      only tiles within r of tile x,z"""
import sys, pickle, time, struct, math, multiprocessing as mp, numpy as np, shapely, mapbox_earcut as ec, zstandard
from shapely.strtree import STRtree
from geo import *
# ground materials (layers of the ground shader)
EARTH, ROAD, LANE, PAVE, DIRT, KERB, PARK, SAND, BALLAST, PAINT, CONC, MUD, YPAINT = range(13)
# building styles (wall shader)
HOUSE, SHOP, PINK, BAZAAR, TOWER, SHED, ROOF, WALL, FORT, DECK = range(10)
KINDS = ['win', 'winhood', 'jharokha', 'balcony', 'shopfront', 'bazshop', 'ac', 'tank', 'dish', 'chhatri', 'pole', 'lamp', 'tree1', 'tree2', 'tree3', 'palm', 'shrub', 'thela', 'pbike', 'pscooter', 'pcar', 'pauto', 'cow', 'bench', 'bin', 'transformer', 'chai', 'signal', 'busstop', 'cycle', 'pcar2', 'dog', 'goat', 'pvan', 'door', 'tuft']
K = {k: i for i, k in enumerate(KINDS)}
def load():
    global H, B, G, BC, BT, LN, R, RT, RL, AREA, AT, DR, DT, WL, WT, ROWS, OLD, CW, SL, TR, NODE, PT, PTT, LAND, NX, NZ, BR
    H = np.load(WORK + 'height.npy').astype(float); B = pickle.load(open(WORK + 'buildings.pkl', 'rb')); G = shapely.from_wkb(B['g']); BC = shapely.get_coordinates(shapely.centroid(G)); BT = STRtree(G)
    LN = pickle.load(open(WORK + 'lines.pkl', 'rb')); R = LN['R']; RL = np.array([shapely.LineString(r['p']) for r in R]); RT = STRtree(RL); OLD = shapely.from_wkb(LN['old']); shapely.prepare(OLD)
    AREA = {k: shapely.from_wkb(v) for k, v in LN['area'].items()}; AT = {k: STRtree(v) for k, v in AREA.items()}; DR = shapely.from_wkb(LN['drains']); DT = STRtree(DR); WL = shapely.from_wkb([w for w, _ in LN['walls']]); WT = STRtree(WL); ROWS = shapely.from_wkb(LN['rows'])
    c = np.load(WORK + 'cover.npz'); CW, SL, TR = c['w'], c['slope'], c['tree']; gz, gx = np.gradient(H, CELL); q = 1 / np.sqrt(gx ** 2 + gz ** 2 + 1); NX, NZ = -gx * q, -gz * q
    NODE = {}
    for i, r in enumerate(R):
        if r['rank'] < 1: continue
        n = r['nodes']
        for j, v in enumerate(n): NODE.setdefault(v, []).append((i, 1 if j in (0, len(n) - 1) else 2))
    PT = pickle.load(open(WORK + 'points.pkl', 'rb')); PTT = STRtree(shapely.points([(p[0], p[1]) for p in PT])); LAND = landmarks(); BR = bridges()
def landmarks():
    """places that get their own hand-made model: no ordinary house may stand there"""
    try: import json; L = json.load(open(ROOT + '/tools/landmarks.json'))
    except FileNotFoundError: return None
    q = [shapely.Polygon(np.stack(xz(*np.array(l['clear']).T), 1)) for l in L if l.get('clear')]; u = shapely.union_all(q) if q else None
    if u is not None: shapely.prepare(u)
    return u
def bridges():
    """height above the ground along every bridge way: up from the ends where it meets the ground, like the real ramps"""
    ids = [i for i, r in enumerate(R) if r['bridge']]; at = {}
    for i in ids:
        for v in R[i]['nodes']: at.setdefault(v, []).append(i)
    ground = {v for i, r in enumerate(R) if not r['bridge'] for v in r['nodes'] if v in at}; import heapq
    adj = {}; mx = {}
    for i in ids:
        n, p = R[i]['nodes'], R[i]['p']
        if len(n) != len(p): n = R[i]['nodes'] = list(range(-i * 1000 - len(p), -i * 1000)); 
        s = np.hypot(*np.diff(p, axis=0).T)
        for a, b, d in zip(n[:-1], n[1:], s): adj.setdefault(a, []).append((b, d)); adj.setdefault(b, []).append((a, d))
    dist = {v: 0. for v in ground}; h = [(0., v) for v in ground]; heapq.heapify(h)
    while h:
        d, v = heapq.heappop(h)
        if d > dist.get(v, 1e9): continue
        for w, l in adj.get(v, []):
            if d + l < dist.get(w, 1e9): dist[w] = d + l; heapq.heappush(h, (d + l, w))
    comp = {}
    for v in adj:                                                          # longest way to the ground in each connected bridge
        if v in comp: continue
        st, seen = [v], {v}
        while st:
            q = st.pop()
            for w, _ in adj[q]:
                if w not in seen: seen.add(w); st.append(w)
        m = max(dist.get(q, 400) for q in seen)
        for q in seen: comp[q] = m
    out = {}
    for i in ids:
        r = R[i]; top = 9.5 if r['metro'] else 6.4 * r['layer'] if r['k'] != 'rail' else 6.; rows = []
        for v in r['nodes']:
            far = comp[v]; rows.append(0.25 if far < 45 else min(top, dist.get(v, 400) * (.055 if r['k'] != 'rail' else .03)))
        if r['metro']: rows = [9.5] * len(rows)
        out[i] = np.array(rows)
    return out
def tri(p):
    v = shapely.get_coordinates(p.exterior)[:-1]; e = [len(v)]
    for h in p.interiors: q = shapely.get_coordinates(h)[:-1]; v = np.concatenate([v, q]); e.append(len(v))
    return v, ec.triangulate_float64(v, np.array(e, 'u4'))
def parts(g): return [p for p in shapely.get_parts(g) if p.geom_type == 'Polygon' and p.area > 1e-3] if g is not None and not g.is_empty else []
class Mesh:
    def __init__(s): s.p, s.n, s.u, s.w, s.c, s.i, s.k = [], [], [], [], [], [], 0
    def add(s, p, n, c, i, u=None, w=None):
        m = len(p); s.p.append(np.asarray(p, 'f4')); s.n.append(np.broadcast_to(np.asarray(n, 'f4'), (m, 3))); s.c.append(np.broadcast_to(np.asarray(c, 'u1'), (m, 4))); s.i.append(np.asarray(i, 'u4').ravel() + s.k); s.k += m
        s.u.append(np.zeros((m, 2), 'f4') if u is None else np.asarray(u, 'f4')); s.w.append(np.zeros((m, 2), 'f4') if w is None else np.broadcast_to(np.asarray(w, 'f4'), (m, 2)))
    def quad(s, a, b, y0, y1, c, L=None, base=0., H_=0., flip=False):
        """upright wall from a to b (metres, tile-local); its outside is on the right when going from a to b"""
        d = np.array([b[0] - a[0], b[1] - a[1]]); l = np.hypot(*d)
        if l < .02: return
        n = (-d[1] / l, 0, d[0] / l) if not flip else (d[1] / l, 0, -d[0] / l); ya, yb = (y0, y0) if np.isscalar(y0) else y0; ta, tb = (y1, y1) if np.isscalar(y1) else y1
        s.add([(a[0], ya, a[1]), (b[0], yb, b[1]), (b[0], tb, b[1]), (a[0], ta, a[1])], n, c, (0, 1, 2, 0, 2, 3) if flip else (0, 2, 1, 0, 3, 2), [(0, ya - base), (l, yb - base), (l, tb - base), (0, ta - base)], (L or l, H_))
    def pack(s, uv):
        if not s.p: return struct.pack('<II', 0, 0)
        p, n, c, i = (np.ascontiguousarray(np.concatenate(v)) for v in (s.p, s.n, s.c, s.i)); c = c.copy()
        if not uv:
            k = np.concatenate([np.round(p * 200).astype('i4'), c.reshape(-1, 4) @ np.array([1, 256, 65536, 16777216], 'i8')[:, None], np.round(n * 30).astype('i4')], 1); _, f, v = np.unique(k, axis=0, return_index=True, return_inverse=True); p, n, c, i = p[f], n[f], c[f], v.ravel()[i].astype('u4')
        b = struct.pack('<II', len(p), len(i)) + p.tobytes() + n.tobytes() + c.tobytes() + i.astype('u4').tobytes()
        return b + (np.concatenate(s.u).tobytes() + np.concatenate(s.w).tobytes() if uv else b'')
def bake(t):
    ix, iz = t; ox, oz = ix * T, iz * T; box = shapely.box(ox, oz, ox + T, oz + T); near = box.buffer(16); rng = np.random.default_rng((ix + 500) * 1000 + iz + 500); O = np.array([ox, oz], float)
    gm, bm, wm = Mesh(), Mesh(), Mesh(); wires = []; inst = [[] for _ in KINDS]
    hy = lambda x, z: height(H, x, z)
    def put(k, x, y, z, yaw, sx=1., sy=1., sz=1., c=None):
        co, si = math.cos(yaw), math.sin(yaw); inst[K[k]].append((co * sx, 0, si * sz, x - ox, 0, sy, 0, y, -si * sx, 0, co * sz, z - oz) + tuple(c if c is not None else rng.random(4)))
    # ---- ground: every square metre belongs to exactly one surface
    rid = [i for i in RT.query(near) if not R[i]['bridge'] and RL[i].distance(near) < 14]; lay = {k: [] for k in ('main', 'lane', 'dirt', 'foot', 'rail')}; old = OLD.intersects(box); majors, bzr = [], []
    for i in rid:
        r = R[i]; b = RL[i].buffer(r['w'] / 2, quad_segs=4)
        k = 'rail' if r['rank'] < 0 else 'foot' if r['k'] in ('footway', 'path', 'steps', 'pedestrian', 'cycleway') else 'dirt' if r['k'] == 'track' or r['sf'] in ('unpaved', 'dirt', 'ground', 'gravel', 'sand', 'earth', 'mud') else 'main' if r['rank'] >= 3 else 'lane'; lay[k].append(b)
        if r['rank'] >= 3: majors.append(b); bzr += [RL[i].buffer(max(r['w'] / 2 + 2.4, min(r['free'] + 1.5, r['w'] / 2 + 5)), quad_segs=3)] if r['baz'] else []
    un = lambda v: flat(shapely.union_all(v, grid_size=.01)) if v else shapely.Polygon(); flat = lambda g: g if g.geom_type in ('Polygon', 'MultiPolygon') else shapely.MultiPolygon([p for p in shapely.get_parts(shapely.get_parts(g)) if p.geom_type == 'Polygon']); clip = lambda g: flat(shapely.intersection(g, box, grid_size=.01)); sub = lambda a, b: flat(shapely.difference(a, b, grid_size=.01))
    A = {k: un(v) for k, v in lay.items()}; q = lambda k: [AREA[k][i] for i in AT[k].query(near, predicate='intersects')]; water = un(q('water')); drain = un([DR[i] for i in DT.query(near, predicate='intersects')])
    big = un(majors); closed = shapely.simplify(big.buffer(3.2, quad_segs=2).buffer(-3.2, quad_segs=2), .05); allr = un([A['main'], A['lane'], A['dirt'], A['foot']])
    med = sub(closed, allr); med = un([p for p in parts(med) if p.area > 3]); med = med.buffer(-.04, join_style='mitre') if not med.is_empty else med
    side = sub(un([big.buffer(2.1, quad_segs=2, cap_style='flat')] + bzr), un([allr, closed, A['rail'], water])) if majors else shapely.Polygon()
    todo = []; used = shapely.Polygon()
    for g, m, lift in ((A['main'], ROAD, 0), (A['lane'], LANE, 0), (med, PAVE, .17), (A['dirt'], DIRT, 0), (A['rail'], BALLAST, .12), (side, PAVE, .15), (A['foot'], CONC, .03), (drain, MUD, -.05), (un(q('paved')), CONC, 0), (un(q('pitch')), SAND, 0), (un(q('park')), PARK, 0)):
        g = clip(g)
        if g.is_empty: continue
        g = sub(g, used); used = un([used, g]); todo.append((g, m, lift))
    todo.append((sub(box, used), EARTH, 0)); I, J = np.meshgrid(np.arange(T // CELL), np.arange(T // CELL)); x0, z0 = (ox + I * CELL).ravel(), (oz + J * CELL).ravel(); c = CELL
    P = np.concatenate([np.stack([np.stack([x0, z0], 1), np.stack([x0 + c, z0], 1), np.stack([x0 + c, z0 + c], 1)], 1), np.stack([np.stack([x0, z0], 1), np.stack([x0 + c, z0 + c], 1), np.stack([x0, z0 + c], 1)], 1)]).astype(float); TRI = shapely.polygons(P)
    def ground(v, m, lift):
        x, z = v[:, 0], v[:, 1]; fx, fz = np.clip((x - GX0) / CELL, 0, GW - 1), np.clip((z - GZ0) / CELL, 0, GH - 1); i, j = np.round(fx).astype(int), np.round(fz).astype(int); i0, j0 = np.minimum(fx.astype(int), GW - 2), np.minimum(fz.astype(int), GH - 2); u, w = (fx - i0)[:, None], (fz - j0)[:, None]
        f = lambda a: (a[j0, i0] * (1 - u) + a[j0, i0 + 1] * u) * (1 - w) + (a[j0 + 1, i0] * (1 - u) + a[j0 + 1, i0 + 1] * u) * w; n = f(NN); cw = f(CW); s = f(SL3)
        col = np.zeros((len(v), 4), 'u1'); col[:, 0] = m; col[:, 1] = np.clip(np.maximum(cw[:, 0] * .7, cw[:, 1]), 0, 255); col[:, 2] = np.clip((s[:, 0] - 40) * 2.6, 0, 255); col[:, 3] = np.clip(cw[:, 3] * 1.1, 0, 255)
        return np.stack([x - ox, hy(x, z) + lift, z - oz], 1), np.stack([n[:, 0], np.sqrt(np.clip(1 - n[:, 0] ** 2 - n[:, 1] ** 2, .05, 1)), n[:, 1]], 1), col
    for g, m, lift in todo:
        if g.is_empty: continue
        shapely.prepare(g); full = shapely.covers(g, TRI); hit = ~full & shapely.intersects(g, TRI); v, ii, n = [], [], 0
        if full.any(): v.append(P[full].reshape(-1, 2)); k = full.sum() * 3; ii.append(np.arange(k).reshape(-1, 3)); n = k
        if hit.any():
            for q_ in shapely.get_parts(shapely.intersection(TRI[hit], g)):
                if q_.geom_type == 'GeometryCollection': qs = parts(q_)
                else: qs = [q_] if q_.geom_type == 'Polygon' and q_.area > 1e-3 else []
                for p in qs: a, b = tri(p); v.append(a); ii.append(b.reshape(-1, 3) + n); n += len(a)
        if not v: continue
        v = np.concatenate(v); ii = np.concatenate(ii); e1, e2 = v[ii[:, 1]] - v[ii[:, 0]], v[ii[:, 2]] - v[ii[:, 0]]; fl = e1[:, 0] * e2[:, 1] - e1[:, 1] * e2[:, 0] < 0; ii[fl] = ii[fl][:, ::-1]; pos, nor, col = ground(v, m, lift); gm.add(pos, nor, col, ii)          # clockwise seen from above
        if m == PAVE:
            for p in parts(g):
                for m_, ring in enumerate([p.exterior, *p.interiors]):
                    s = shapely.get_coordinates(shapely.segmentize(ring, 1.6)); e = (np.abs(s - O) < .02) | (np.abs(s - O - T) < .02); y = hy(s[:, 0], s[:, 1])
                    if shapely.is_ccw(ring) == (m_ == 0): s, e, y = s[::-1], e[::-1], y[::-1]
                    for j in range(len(s) - 1):
                        if (e[j] & e[j + 1]).any(): continue
                        gm.quad(s[j] - O, s[j + 1] - O, (y[j] - .1, y[j + 1] - .1), (y[j] + lift, y[j + 1] + lift), (KERB, 255 * (j % 2), 0, 255 if lift > .16 else 0))
    # ---- water sheets
    for p in q('water'):
        w = clip(p)
        for k in parts(w):
            v, i = tri(k); cc = p.representative_point(); y = float(hy(cc.x, cc.y)) + (.75 if p.area > 1500 else .12); wm.add(np.stack([v[:, 0] - ox, np.full(len(v), y), v[:, 1] - oz], 1), (0, 1, 0), (0, 0, 0, 0), i.reshape(-1, 3)[:, ::-1])
    # ---- paint on the road, lamps, poles, parked things, bridges, rails
    def drape(a, b, w, m, y=.022):
        d = b - a; l = np.hypot(*d)
        if l < .05: return
        n = np.array([-d[1], d[0]]) / l * w / 2; k = max(1, int(l // 2.5) + 1)
        for j in range(k):
            p0, p1 = a + d * j / k, a + d * (j + 1) / k; q_ = np.array([p0 - n, p1 - n, p1 + n, p0 + n]); yy = hy(q_[:, 0], q_[:, 1]) + y; gm.add(np.stack([q_[:, 0] - ox, yy, q_[:, 1] - oz], 1), (0, 1, 0), (m, 0, 0, 0), (0, 1, 2, 0, 2, 3))
    inside = lambda p: ox <= p[0] < ox + T and oz <= p[1] < oz + T; bn = BT.query(near.buffer(20)); bn = [i for i in bn if LAND is None or not LAND.contains(shapely.Point(BC[i]))]; BU = G[bn]; bt = STRtree(BU) if len(bn) else None
    blocked = lambda x, z, r: bt is not None and len(bt.query(shapely.Point(x, z).buffer(r), predicate='intersects')) > 0
    shapely.prepare(allr); road_at = lambda x, z, r=0: allr.intersects(shapely.Point(x, z).buffer(r)) if r else allr.contains(shapely.Point(x, z))
    for i in rid:
        r = R[i]; L = RL[i]; w = r['w']
        if r['rank'] < 0:
            for sd in (-.84, .84):
                o_ = L.offset_curve(sd); s = shapely.get_coordinates(shapely.segmentize(shapely.intersection(o_, box), 6)) if not o_.is_empty else []
                for a, b in zip(s[:-1], s[1:]):
                    if np.hypot(*(b - a)) < 6.5: ya, yb = hy(a[0], a[1]) + .3, hy(b[0], b[1]) + .3; n = np.array([-(b - a)[1], (b - a)[0]]) / (np.hypot(*(b - a)) + 1e-6) * .035; bm.quad(a - O - n, b - O - n, (ya - .2, yb - .2), (ya, yb), (DECK, 40, 1, 0)); bm.quad(b - O + n, a - O + n, (yb - .2, ya - .2), (yb, ya), (DECK, 40, 1, 0)); bm.add([(a[0] - ox - n[0], ya, a[1] - oz - n[1]), (b[0] - ox - n[0], yb, b[1] - oz - n[1]), (b[0] - ox + n[0], yb, b[1] - oz + n[1]), (a[0] - ox + n[0], ya, a[1] - oz + n[1])], (0, 1, 0), (DECK, 40, 1, 0), (0, 1, 2, 0, 2, 3))
            continue
        if r['rank'] < 2: continue
        jn = []; n = r['nodes']
        for j, v in enumerate(n):
            o_ = [k for k in NODE.get(v, ()) if k[0] != i]
            if sum(k[1] for k in o_) + (1 if j in (0, len(n) - 1) else 2) >= 3 and j < len(r['p']): jn.append((L.project(shapely.Point(r['p'][j])), max(R[k[0]]['w'] for k in o_) / 2 + 1.5, max(R[k[0]]['rank'] for k in o_)))
        clear = lambda d, m=0, rk=0: all(abs(d - a) > b + m for a, b, c_ in jn if c_ >= rk); LL = L.length; at = lambda d: np.array(L.interpolate(d).coords[0])
        def side_of(d, off): a, b = at(max(0, d - .5)), at(min(LL, d + .5)); u = (b - a) / (np.hypot(*(b - a)) + 1e-9); return at(d) + np.array([-u[1], u[0]]) * off, math.atan2(-u[1], u[0])
        if r['rank'] >= 3 and r['sf'] not in ('unpaved', 'dirt'):
            lanes = r['lanes'] or max(1, round(w / 3.4)); offs = [-w / 2 + w * k / lanes for k in range(1, lanes)] if r['rank'] >= 4 else ([0] if not r['one'] else [])
            for d in np.arange(1.5, LL - 3, 9.):
                for f in offs:
                    solid = not r['one'] and abs(f) < .6 and r['rank'] >= 4; a, _ = side_of(d, f)
                    if inside(a) and clear(d, 3, 3): b, _ = side_of(min(LL, d + (9. if solid else 3.)), f); drape(a, b, .13, YPAINT if solid else PAINT)
            if r['rank'] >= 4:
                for d in np.arange(0, LL - 1, 6.):
                    for f in (-w / 2 + .3, w / 2 - .3):
                        a, _ = side_of(d, f)
                        if inside(a) and clear(d + 3, 3, 1): b, _ = side_of(min(LL, d + 6), f); drape(a, b, .12, PAINT)
                for a_, b_, c_ in jn:
                    if not r.get('rb') and (c_ >= 4 or (c_ >= 3 and r['rank'] == 4)):
                        for s_ in (-1, 1):
                            d = a_ + s_ * (b_ + 2.2)
                            if 1 < d < LL - 1:
                                for f in np.arange(-w / 2 + .5, w / 2 - .3, 1.05):
                                    a, _ = side_of(d - 1.4, f); b, _ = side_of(d + 1.4, f)
                                    if inside(a): drape(a, b, .5, PAINT)
        rr = np.random.default_rng(r['id'] % 2 ** 32)
        if r['rank'] >= 3:                                                 # street lamps
            for j, d in enumerate(np.arange(8, LL, 27.)):
                j = 0 if r['one'] else j; p, yaw = side_of(d, (w / 2 + .7) * (1 if j % 2 else -1))
                if inside(p) and clear(d, 1) and not road_at(*p) and not blocked(*p, .3): put('lamp', p[0], hy(*p) + .1, p[1], yaw + (0 if j % 2 else math.pi))
        elif rr.random() < 2:                                               # electricity poles with a lamp and wires on one side of every lane
            s_ = 1 if rr.random() < .5 else -1; prev = None
            for d in np.arange(min(4 + rr.random() * 8, LL / 2), LL, 20.):
                for o_ in (s_ * (w / 2 + .25), s_ * (w / 2 - .1), -s_ * (w / 2 + .25), -s_ * (w / 2 - .1), s_ * (w / 2 - .45), -s_ * (w / 2 - .45)):
                    p, yaw = side_of(d, o_)
                    if not blocked(*p, .1) and (abs(o_) < w / 2 or not road_at(*p)): break
                else: continue
                yaw += 0 if o_ > 0 else math.pi
                y = float(hy(*p)); top = np.array([p[0], y + 7.4, p[1]])
                if inside(p): put('pole', p[0], y - .1, p[1], yaw)
                if prev is not None and np.hypot(*(p - prev[[0, 2]])) < 62 and inside((p + prev[[0, 2]]) / 2):
                    for k in range(4):
                        o_ = np.array([0, -k * .22, 0]); k_ = np.linspace(0, 1, 9)[:, None]; s = prev + o_ + (top - prev) * k_; s[:, 1] -= 4 * k_[:, 0] * (1 - k_[:, 0]) * (.6 + rr.random() * .6); s = s - (ox, 0, oz); wires.append(np.stack([s[:-1], s[1:]], 1).reshape(-1, 3))
                prev = top
        # things standing at the roadside
        gap = 5.5 if r['baz'] else 9 if r['rank'] >= 3 else 13 if r['free'] > 3 else 24
        for s_ in ((-1,) if r['one'] and r['rank'] >= 3 else (-1, 1)):                 # India drives on the left
            for d in np.arange(3 + rr.random() * gap, LL - 2, gap * .7):
                d += rr.random() * gap * .5; u = rr.random()
                if d > LL - 1.5 or not clear(d, 3): continue
                near_edge = r['rank'] >= 3 or r['free'] > w / 2 + 1; p, yaw = side_of(d, s_ * (w / 2 + (.95 if near_edge else -.45)))
                if not inside(p): continue
                dense = CW[int((p[1] - GZ0) / CELL), int((p[0] - GX0) / CELL), 3] / 255
                if u > .25 + .6 * dense or blocked(*p, .55) or (near_edge and road_at(*p, .35)): continue
                y = float(hy(*p)) + (.15 if r['rank'] >= 3 else 0); v = rr.random(); f = yaw + (math.pi if s_ > 0 else 0)
                if v < .30: put('pbike', p[0], y, p[1], f + rr.normal() * .15)
                elif v < .58: put('pscooter', p[0], y, p[1], f + rr.normal() * .15)
                elif v < .64 and r['rank'] >= 2: put('thela', p[0], y, p[1], f + rr.normal() * .1)
                elif v < .67: put('cow', p[0], y, p[1], rr.random() * 6.3)
                elif v < .70: put('dog', p[0], y, p[1], rr.random() * 6.3)
                elif v < .73: put('cycle', p[0], y, p[1], f)
                elif v < .745 and r['rank'] >= 2: put('chai', p[0], y, p[1], f)
                elif v < .77: put('bin', p[0], y, p[1], f)
                elif v < .78: put('transformer', p[0], y, p[1], f)
                elif v < .96 and r['free'] > 4.4:
                    p, yaw = side_of(d, s_ * (w / 2 + 1.15)); y = float(hy(*p)) + (.15 if r['rank'] >= 3 else 0)
                    if not blocked(*p, 1.3) and not road_at(*p, .3): put(('pcar', 'pcar2', 'pauto', 'pvan')[int(rr.random() * 4)], p[0], y, p[1], yaw + math.pi / 2 * (1 if s_ > 0 else -1))
    for i in RT.query(near.buffer(10)):                                      # bridges, flyovers, metro
        r = R[i]
        if not r['bridge']: continue
        s = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(r['p'], axis=0).T))]); L = RL[i]; k = max(2, int(s[-1] // 5) + 2); d = np.linspace(0, s[-1], k); c_ = np.stack([np.interp(d, s, r['p'][:, 0]), np.interp(d, s, r['p'][:, 1])], 1); up = np.interp(d, s, BR[i]); g0 = hy(c_[:, 0], c_[:, 1]); e0, e1 = g0[0], g0[-1]; base = np.maximum(g0, e0 + (e1 - e0) * d / max(s[-1], 1)) if up.max() < 1 else np.convolve(np.pad(g0, 4, 'edge'), np.ones(9) / 9, 'valid'); y = base + up
        t_ = np.gradient(c_, axis=0); t_ /= np.hypot(*t_.T)[:, None] + 1e-9; n = np.stack([-t_[:, 1], t_[:, 0]], 1) * (r['w'] / 2 + .4 if r['k'] != 'rail' else 2.4); a, b = c_ - n, c_ + n
        for j in range(k - 1):
            if not inside((c_[j] + c_[j + 1]) / 2): continue
            q_ = np.array([a[j], a[j + 1], b[j + 1], b[j]]) - O; yy = np.array([y[j], y[j + 1], y[j + 1], y[j]]); gm.add(np.stack([q_[:, 0], yy + .03, q_[:, 1]], 1), (0, 1, 0), (ROAD if r['rank'] >= 2 else BALLAST if r['rank'] < 0 else CONC, 0, 0, 0), (0, 1, 2, 0, 2, 3)); bm.add(np.stack([q_[:, 0], yy - .7, q_[:, 1]], 1), (0, -1, 0), (DECK, 160, 1, 0), (0, 2, 1, 0, 3, 2))
            for p0, p1, y0, y1, o_ in ((a[j + 1], a[j], y[j + 1], y[j], -1), (b[j], b[j + 1], y[j], y[j + 1], 1)):
                bm.quad(p0 - O, p1 - O, (y0 - .7, y1 - .7), (y0 + .95, y1 + .95), (DECK, 160, 1, 0)); m_ = n[j] / np.hypot(*n[j]) * -.2 * o_; bm.quad(p0 - O + m_, p1 - O + m_, (y0, y1), (y0 + .95, y1 + .95), (DECK, 160, 1, 0), flip=True); q2 = np.array([p0, p1, p1 + m_, p0 + m_]) - O; bm.add(np.stack([q2[:, 0], [y0 + .95, y1 + .95, y1 + .95, y0 + .95], q2[:, 1]], 1), (0, 1, 0), (DECK, 160, 1, 0), (0, 2, 1, 0, 3, 2))
            if up[j] > 3 and j % 5 == 2 and not road_at(*c_[j], .9):
                s4 = np.array([(-.8, -.8), (.8, -.8), (.8, .8), (-.8, .8)]) + c_[j] - O; [bm.quad(s4[(m + 1) % 4], s4[m], g0[j] - .5, y[j] - .6, (DECK, 150, 1, 0)) for m in range(4)]
    # ---- walls and fences
    for i in WT.query(box, predicate='intersects'):
        kd = LN['walls'][i][1]; hh, th = {'city_wall': (5.4, .9), 'fence': (1.5, .05), 'retaining_wall': (1.6, .25)}.get(kd, (1.9, .12)); l = shapely.difference(shapely.intersection(WL[i], box), allr.buffer(.4))
        for g in shapely.get_parts(l):
            if g.geom_type != 'LineString' or g.length < .5: continue
            s = shapely.get_coordinates(shapely.segmentize(g, 5)); y = hy(s[:, 0], s[:, 1])
            for j in range(len(s) - 1):
                a, b = s[j] - O, s[j + 1] - O; d = b - a; n = np.array([-d[1], d[0]]) / (np.hypot(*d) + 1e-9) * th; c_ = (WALL, 200 if kd == 'city_wall' else 60, 1, 1 if kd == 'city_wall' else 0); lo, hi = (y[j] - .4, y[j + 1] - .4), (y[j] + hh, y[j + 1] + hh); bm.quad(b - n, a - n, lo[::-1], hi[::-1], c_, base=y[j], H_=hh); bm.quad(a + n, b + n, lo, hi, c_, base=y[j], H_=hh); bm.quad(a - n, a + n, y[j] - .4, y[j] + hh, c_, base=y[j], H_=hh); bm.quad(b + n, b - n, y[j + 1] - .4, y[j + 1] + hh, c_, base=y[j], H_=hh)
                q_ = np.array([a - n, b - n, b + n, a + n]); bm.add(np.stack([q_[:, 0], [hi[0], hi[1], hi[1], hi[0]], q_[:, 1]], 1), (0, 1, 0), c_, (0, 1, 2, 0, 2, 3), w=(1, hh))
    # ---- buildings
    mine = [i for i in bn if inside(BC[i])]; mids, nrm, ref = [], [], []
    rings = {}
    for i in mine:
        rs = []
        for m, ring in enumerate([G[i].exterior, *G[i].interiors]):
            c_ = shapely.get_coordinates(ring); c_ = c_[::-1] if shapely.is_ccw(ring) == (m == 0) else c_                 # the outside is always on the right-hand side
            rs.append(c_); d = np.diff(c_, axis=0); l = np.hypot(*d.T) + 1e-9; mids.append((c_[:-1] + c_[1:]) / 2); nrm.append(np.stack([-d[:, 1], d[:, 0]], 1) / l[:, None]); ref += [(i, m, j) for j in range(len(d))]
        rings[i] = rs
    face = {}
    if ref:
        mids, nrm = np.concatenate(mids), np.concatenate(nrm); cand = [i for i in RT.query(near.buffer(30)) if R[i]['rank'] >= 1 and not R[i]['bridge']]
        if cand:
            see, who = [], []; ct = STRtree(RL[cand]); qi, di = ct.query_nearest(shapely.points(mids + nrm * .3), max_distance=30, return_distance=True, all_matches=False)
            for a, b, d in zip(*qi, di):
                rd = cand[b]; p = shapely.get_coordinates(shapely.line_interpolate_point(RL[rd], shapely.line_locate_point(RL[rd], shapely.points(mids[a]))))[0] - mids[a]; l = np.hypot(*p)
                if l < .3 or (p @ nrm[a]) / l > .55: face[ref[a]] = (rd, d - R[rd]['w'] / 2); see.append(((mids[a] + nrm[a] * .4), mids[a] + p * max(.0, 1 - R[rd]['w'] / 2 / max(l, .1)))); who.append(ref[a])
            if see:                                                         # a house standing in between hides the wall from the street
                sl = shapely.linestrings(np.array(see)); hid = set(bt.query(sl, predicate='intersects')[0]); [face.pop(who[k]) for k in hid]
    for i in mine:
        g, fl, rs = G[i], int(B['fl'][i]), rings[i]; ar = g.area; rnd = B['rnd'][i]; sd = int(rnd * 255); o_ = bool(OLD.contains(shapely.Point(BC[i]))); v = rs[0][:-1]; yv = hy(v[:, 0], v[:, 1]); y0 = float(np.median(yv)); lo = float(yv.min()) - .6
        fc = [face.get((i, m, j)) for m, r_ in enumerate(rs) for j in range(len(r_) - 1)]; best = max([R[f[0]]['rank'] for f in fc if f and f[1] < 12] or [0]); baz = o_ and any(f and R[f[0]]['baz'] and f[1] < 9 for f in fc)
        dens = CW[int((BC[i][1] - GZ0) / CELL), int((BC[i][0] - GX0) / CELL), 3] / 255; hs = float(B['hs'][i])
        if baz: st = BAZAAR; fl = min(max(fl, 2), 4)
        elif o_: st = PINK; fl = min(fl, 5)
        elif ar > 900 and fl <= 2 and best < 4: st = SHED; fl = 1
        elif fl >= 6: st = TOWER
        elif best >= 3 and rnd < .8: st = SHOP
        elif best == 2 and rnd < .13: st = SHOP
        elif ar < 22 and dens < .5: st = SHED
        else: st = HOUSE
        fh = 3.5 if st == BAZAAR else max(3.4, min(hs, 9)) if st == SHED else 3.15; h = fl * fh; top = y0 + h; par = .0 if st == SHED else 1.0; n_ = 0
        for m, r_ in enumerate(rs):
            for j in range(len(r_) - 1):
                a, b = r_[j] - O, r_[j + 1] - O; l = float(np.hypot(*(b - a))); f = fc[n_]; n_ += 1; rk = R[f[0]]['rank'] if f else 0
                shop = bool(f and l > 2.4 and (st in (BAZAAR, SHOP) and f[1] < 10 or st == PINK and rk >= 2 and f[1] < 4 and rnd < .3)); fg = (1 if f else 0) | (2 if shop else 0); c_ = (st, sd, fl, fg); bm.quad(a, b, lo, top + par, c_, l, y0, h)
                if par: bm.quad(a, b, top, top + par, (ROOF, sd, fl, 1), l, y0, h, flip=True)
                if not f or f[1] > 16 or l < 2.2 or st == SHED: continue
                bays = max(1, round(l / 3.)); bw = l / bays; d = (b - a) / l; nn = np.array([-d[1], d[0]]); yaw = math.atan2(nn[0], nn[1]); rw = np.random.default_rng(int(abs(BC[i][0]) * 100) + j)
                # what keeps a house from being a box: floor bands, coping, corner pillars, upper floors built out over the street
                room = f[1]; tc = (st, sd, 1, 4); wc = (st, sd, 1, 0); jut = 0.; j0 = j1 = 0
                if st in (HOUSE, SHOP) and fl >= 2 and room > 1.3 and rw.random() < (.62 if fl > 2 else .45):
                    j1 = bays if bays < 3 or rw.random() < .4 else int(rw.integers(1, bays)); j0 = int(rw.integers(0, bays - j1 + 1)); jut = min(.95, room - .35)
                    if max(1, math.floor(j1 * bw / 3. + .5)) != j1: jut = 0.
                    else:
                        e0, e1 = a + d * (bw * j0 + (.02 if j0 == 0 else 0)), a + d * (bw * (j0 + j1) - (.02 if j0 + j1 == bays else 0)); p0, p1 = e0 + nn * jut, e1 + nn * jut; yb = y0 + fh - .12
                        bm.quad(p0, p1, yb, top + par, (st, sd, fl, 1), j1 * bw, y0, h); bm.quad(e0, p0, yb, top + par, wc, 1, y0, h); bm.quad(p1, e1, yb, top + par, wc, 1, y0, h); bm.quad(p0, p1, top, top + par, (ROOF, sd, fl, 1), 1, y0, h, flip=True)
                        q4 = np.array([e0, e1, p1, p0]); bm.add(np.stack([q4[:, 0], np.full(4, yb), q4[:, 1]], 1), (0, -1, 0), wc, (0, 2, 1, 0, 3, 2), w=(1, h)); bm.add(np.stack([q4[:, 0], np.full(4, top + .01), q4[:, 1]], 1), (0, 1, 0), (ROOF, sd, 1, 0), (0, 1, 2, 0, 2, 3), w=(1, h))
                def ledge(s0, s1, y, o, th, c, ex=True):
                    k_ = o if ex else 0; A_, B_ = s0 - d * k_, s1 + d * k_; P_, Q_ = A_ + nn * o, B_ + nn * o; bm.quad(P_, Q_, y, y + th, c, 1, y0, h); bm.quad(A_, P_, y, y + th, c, 1, y0, h); bm.quad(Q_, B_, y, y + th, c, 1, y0, h); q4 = np.array([A_, B_, Q_, P_])
                    bm.add(np.stack([q4[:, 0], np.full(4, y + th), q4[:, 1]], 1), (0, 1, 0), c, (0, 1, 2, 0, 2, 3), w=(1, h)); bm.add(np.stack([q4[:, 0], np.full(4, y), q4[:, 1]], 1), (0, -1, 0), c, (0, 2, 1, 0, 3, 2), w=(1, h))
                lo_, th_ = {BAZAAR: (.42, .09), PINK: (.24, .09), TOWER: (.12, .2)}.get(st, (.13, .17)); lo_ = min(lo_, max(.06, room - .1) if room > 0 else .1)
                for q_ in range(1, fl + 1):
                    if st == TOWER and q_ % 2 and q_ < fl: continue
                    yy = y0 + q_ * fh - .1
                    if jut: ledge(e0 + nn * jut, e1 + nn * jut, yy, .09, th_, tc)
                    if not jut or j1 < bays: ledge(a, b, yy, lo_, th_, tc, st not in (BAZAAR, PINK))
                ledge(a, b, top + par - .02, .07, .1, tc)
                if jut: ledge(e0 + nn * jut, e1 + nn * jut, top + par - .02, .07, .1, tc)
                if st in (HOUSE, SHOP, TOWER) and l > 4.5 and rnd * 7 % 1 < .6:             # pillars at the corners, on towers also between the windows
                    for s_ in ([0, l - .34] if st != TOWER else np.linspace(0, l - .34, max(2, bays // 2 + 1))):
                        if jut and j0 * bw - .3 < s_ < (j0 + j1) * bw: continue
                        e_ = a + d * s_; P_, Q_ = e_ + nn * .1, e_ + d * .34 + nn * .1; bm.quad(P_, Q_, lo, top + par, tc, 1, y0, h); bm.quad(e_, P_, lo, top + par, tc, 1, y0, h); bm.quad(Q_, e_ + d * .34, lo, top + par, tc, 1, y0, h)
                for k in range(bays):
                    p = a + d * bw * (k + .5) + O
                    for q_ in range(fl):
                        yy = y0 + q_ * fh
                        if q_ == 0 and shop: put('bazshop' if st in (BAZAAR, PINK) else 'shopfront', p[0], yy, p[1], yaw, bw / 3, fh / 3.15, 1, (sd / 255, rw.random(), rw.random(), rw.random())); continue
                        u = rw.random()
                        if st == BAZAAR: kd = 'jharokha' if k % 4 == 1 and q_ == fl - 1 else 'winhood'
                        elif st == PINK: kd = 'jharokha' if u < .16 else 'winhood' if u < .75 else 'win'
                        else: kd = 'balcony' if u < .2 and q_ > 0 and f[1] > 0 else 'winhood' if u < .6 else 'win'
                        if q_ == 0: kd = 'door' if k == bays // 2 else 'win' if f[1] < .6 else kd if kd in ('win', 'winhood') else 'win'
                        if jut and q_ > 0 and j0 <= k < j0 + j1: w_ = p + nn * (jut + .01); put('win' if kd == 'balcony' and room < 2.2 else kd, w_[0], yy, w_[1], yaw, bw / 3, fh / 3.15, 1, (sd / 255, st / 16, rw.random(), rw.random())); continue
                        put(kd, p[0], yy, p[1], yaw, bw / 3, fh / 3.15, 1, (sd / 255, st / 16, rw.random(), rw.random()))
                        if u > .86 and q_ > 0 and st not in (BAZAAR,): w_ = p + d * bw * .36; put('ac', w_[0], yy + .75, w_[1], yaw)
                    if st == BAZAAR and k % 6 == 3: w_ = p - nn * 1.; put('chhatri', w_[0], top + par - .1, w_[1], yaw, .8, .8, .8, (sd / 255, 0, 0, 0))
        v, t_ = tri(g); t_ = t_.reshape(-1, 3); e1, e2 = v[t_[:, 1]] - v[t_[:, 0]], v[t_[:, 2]] - v[t_[:, 0]]; q_ = e1[:, 0] * e2[:, 1] - e1[:, 1] * e2[:, 0] < 0; t_[q_] = t_[q_][:, ::-1]; bm.add(np.stack([v[:, 0] - ox, np.full(len(v), top), v[:, 1] - oz], 1), (0, 1, 0), (ROOF, sd, fl, 2 if st == SHED else 0), t_, v - O, (1, h))
        if st != SHED and ar > 34:                                         # stair room, water tanks, dish on the roof
            c0 = np.array(g.representative_point().coords[0]); e = v[1] - v[0]; yaw = math.atan2(-e[1], e[0]); co, si = math.cos(yaw), math.sin(yaw); rot = np.array([(-1.3, -1.6), (1.3, -1.6), (1.3, 1.6), (-1.3, 1.6)]) @ np.array([(co, -si), (si, co)]) + c0
            if shapely.contains(g, shapely.Polygon(rot)):
                for m in range(4): bm.quad(rot[(m + 1) % 4] - O, rot[m] - O, top, top + 2.5, (PINK if o_ else HOUSE, sd, 1, 0), 1.2, top, 2.5)
                q_ = rot - O; bm.add(np.stack([q_[:, 0], np.full(4, top + 2.5), q_[:, 1]], 1), (0, 1, 0), (ROOF, sd, 1, 0), (0, 1, 2, 0, 2, 3), q_, (1, 3)); put('tank', c0[0], top + 2.5, c0[1], yaw)
            else: put('tank', c0[0], top, c0[1], yaw)
            if rnd > .6:
                w_ = c0 + np.array([co, -si]) * 2.4
                if g.contains(shapely.Point(w_)): put('dish', w_[0], top, w_[1], 2.4)
    # ---- trees
    def tree(x, z, k=None):
        if not inside((x, z)) or road_at(x, z, .5) or blocked(x, z, 1.1) or water.contains(shapely.Point(x, z)): return
        s = .75 + rng.random() * .55; put(k or ('tree1', 'tree2', 'tree3')[int(rng.random() * 3)], x, float(hy(x, z)) - .08, z, rng.random() * 6.3, s, s * (.9 + rng.random() * .2), s)
    for i in PTT.query(box):
        x, z, k, nm, _ = PT[i]
        if k == 'natural=tree': tree(x, z)
        elif k == 'highway=street_lamp' and inside((x, z)): put('lamp', x, float(hy(x, z)), z, rng.random() * 6.3)
        elif k == 'highway=traffic_signals' and inside((x, z)): p = np.array([x, z]); a_ = rng.random() * 6.3; q_ = next((p + np.array([math.cos(a_ + j * .8), math.sin(a_ + j * .8)]) * m for m in (6, 8, 10, 12) for j in range(8) if not road_at(*(p + np.array([math.cos(a_ + j * .8), math.sin(a_ + j * .8)]) * m), .4)), None); q_ is not None and inside(q_) and put('signal', q_[0], float(hy(*q_)) + .1, q_[1], math.atan2(*(p - q_)))
        elif k == 'highway=bus_stop' and inside((x, z)) and not road_at(x, z, .8) and not blocked(x, z, 1.4): j = RT.nearest(shapely.Point(x, z)); q_ = shapely.shortest_line(shapely.Point(x, z), RL[j]).coords; put('busstop', x, float(hy(x, z)) + .12, z, math.atan2(q_[1][0] - x, q_[1][1] - z))
        elif k == 'amenity=bench' and inside((x, z)): put('bench', x, float(hy(x, z)), z, rng.random() * 6.3)
    for l in ROWS:
        if l.intersects(box):
            for d in np.arange(0, l.length, 8): tree(*l.interpolate(d).coords[0])
    n = 340; X, Z = ox + rng.random(n) * T, oz + rng.random(n) * T; j, i = ((Z - GZ0) / CELL).astype(int), ((X - GX0) / CELL).astype(int); cw = CW[j, i] / 255.; tr = TR[j, i]; sl = SL[j, i] / 255.; pk = un(q('park')); shapely.prepare(pk); ip = shapely.contains_xy(pk, X, Z) if not pk.is_empty else np.zeros(n, bool); u = rng.random(n)
    pr = np.where(tr, .34, 0) + np.where(ip, .16, 0) + (1 - cw[:, 1]) * .012 + cw[:, 2] * .16 + cw[:, 3] * .03; pr = np.where(cw[:, 1] > .6, np.minimum(pr, .012), pr)
    for a in np.where(u < pr)[0]: tree(X[a], Z[a], 'shrub' if (cw[a, 2] > .4 or sl[a] > .2) and rng.random() < .8 and not ip[a] else 'palm' if ip[a] and rng.random() < .15 else None)
    for a in np.where(rng.random(n) < .22 + .5 * np.maximum(cw[:, 0], cw[:, 2]) - .25 * cw[:, 3])[0]:        # dry grass and weeds on open ground
        x, z = float(X[a] + 1.7), float(Z[a] - 2.3)
        if inside((x, z)) and not road_at(x, z, .4) and not blocked(x, z, .3): s = .7 + rng.random() * .9; put('tuft', x, float(hy(x, z)) - .03, z, rng.random() * 6.3, s, s, s)
    for a in np.where((u > .5) & ip & (u < .53))[0]:
        if not blocked(X[a], Z[a], 1) and not road_at(X[a], Z[a], .6): put('bench', X[a], float(hy(X[a], Z[a])), Z[a], rng.random() * 6.3)
    body = gm.pack(False) + bm.pack(True) + wm.pack(False); w_ = np.concatenate(wires).astype('f4') if wires else np.zeros((0, 3), 'f4'); body += struct.pack('<I', len(w_)) + w_.tobytes() + struct.pack('<I', len(KINDS))
    for l in inst: a = np.array(l, 'f4').reshape(-1, 16); body += struct.pack('<I', len(a)) + a.tobytes()
    open(f'{OUT}t/{ix}_{iz}.bin', 'wb').write(struct.pack('<I', len(body)) + zstandard.compress(body, 6)); return t, gm.k, bm.k, sum(map(len, inst)), len(body)
def main():
    global NN, SL3; t0 = time.time(); load(); NN = np.stack([NX, NZ], -1); SL3 = SL[..., None]; os.makedirs(OUT + 't', exist_ok=True); open(OUT + '.gdignore', 'w').close(); print('loaded', round(time.time() - t0), flush=True)
    L = [(x, z) for x in range(IX0, IX1 + 1) for z in range(IZ0, IZ1 + 1)]
    if len(sys.argv) > 3: a, b, r = map(int, sys.argv[1:4]); L = [t for t in L if max(abs(t[0] - a), abs(t[1] - b)) <= r]
    if len(L) == 1: import cProfile; cProfile.runctx('print(bake(L[0]))', globals(), locals(), sort='tottime') if '-p' in sys.argv else print(bake(L[0])); return
    L.sort(key=lambda t: t[0] ** 2 + t[1] ** 2); n = 0; tot = 0; bad = []
    with mp.get_context('fork').Pool(int(os.environ.get('JOBS', 11)), maxtasksperchild=400) as p:
        for r in p.imap_unordered(safe, L, 4):
            n += 1
            if isinstance(r[1], str): bad.append(r); print('BAD', *r, flush=True); continue
            tot += r[4]
            if n % 200 == 0: print(n, '/', len(L), round(time.time() - t0), 's', round(tot / 1e6), 'MB raw', flush=True)
    print('finished', n, 'tiles, failed', len(bad), round(time.time() - t0), 's')
def safe(t):
    try: return bake(t)
    except Exception: import traceback; return t, traceback.format_exc()[-300:]
if __name__ == '__main__': main()
