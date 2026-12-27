"""Step 1: raw map data -> clean layers in metres (data/work). Use: python tools/prepare.py"""
import json, math, pickle, time, duckdb, shapely, numpy as np, rasterio
from scipy import ndimage as nd
from shapely.strtree import STRtree
from geo import *
os.makedirs(WORK, exist_ok=True); os.makedirs(OUT, exist_ok=True); t0 = time.time(); say = lambda *a: print(round(time.time() - t0), *a, flush=True)
# ---- ground height
gx, gz = np.meshgrid(GX0 + np.arange(GW) * CELL, GZ0 + np.arange(GH) * CELL); lon, lat = lonlat(gx, gz)
cov = np.load(RAW + 'cover.npy'); cls = cov[np.clip(((N - lat) * 12000).astype(int), 0, 3599), np.clip(((lon - W) * 12000).astype(int), 0, 3599)]
dem = np.full(GX := gx.shape, np.nan)
for t in ('N26_00_E075_00', 'N27_00_E075_00'):
    with rasterio.open(f'{RAW}dem_{t}.tif') as d:
        a = d.read(1).astype(float); lo = nd.minimum_filter(a, 3); lo = nd.gaussian_filter(nd.maximum_filter(lo, 3), 1.6); hi = nd.gaussian_filter(a, .6)      # city: remove the houses from the satellite surface
        c, r = ~d.transform * (lon, lat); ok = (r > -.5) & (r < d.height - .5); c, r = c[ok] - .5, r[ok] - .5
        rough = nd.gaussian_filter(nd.generic_gradient_magnitude(nd.gaussian_filter(a, 3), nd.sobel), 2); k = np.clip((nd.map_coordinates(rough, [r, c], order=1, mode='nearest') - 6) / 10, 0, 1)
        dem[ok] = nd.map_coordinates(lo, [r, c], order=3, mode='nearest') * (1 - k) + nd.map_coordinates(hi, [r, c], order=3, mode='nearest') * k
H = nd.gaussian_filter(dem, 1.0) - BASE; say('height', H.min(), H.max())
# ---- map lines and areas
J = lambda f: json.load(open(RAW + f + '.json'))['elements']
def line(g): a = np.array([(p['lon'], p['lat']) for p in g if p]); return np.stack(xz(a[:, 0], a[:, 1]), 1)
def poly(e):
    if e['type'] == 'way':
        p = line(e['geometry']); return shapely.make_valid(shapely.Polygon(p)) if len(p) > 3 and np.allclose(p[0], p[-1]) else None
    o = [shapely.LineString(line(m['geometry'])) for m in e.get('members', []) if m['type'] == 'way' and m.get('geometry') and m['role'] != 'inner' and len(m['geometry']) > 1]; q = shapely.get_parts(shapely.polygonize(o)) if o else []
    i = [shapely.LineString(line(m['geometry'])) for m in e.get('members', []) if m['type'] == 'way' and m.get('geometry') and m['role'] == 'inner' and len(m['geometry']) > 1]
    return shapely.make_valid(shapely.union_all(q).difference(shapely.union_all(shapely.get_parts(shapely.polygonize(i)))) if len(i) else shapely.union_all(q)) if len(q) else None
KIND = {'water': 'natural=water landuse=reservoir landuse=basin leisure=swimming_pool', 'park': 'leisure=park leisure=garden landuse=grass landuse=recreation_ground natural=grass landuse=meadow leisure=golf_course landuse=village_green', 'pitch': 'leisure=pitch leisure=track leisure=playground', 'paved': 'amenity=parking amenity=fuel aeroway=apron'}
area = {k: [] for k in KIND}; walls = []; drains = []; rows = []; run = []
for e in J('areas'):
    t = e['tags']
    if e['type'] == 'way' and t.get('barrier') in ('wall', 'city_wall', 'fence', 'retaining_wall') and len(e['geometry']) > 1: walls.append((shapely.LineString(line(e['geometry'])), t['barrier'])); continue
    if t.get('waterway') in ('river', 'canal', 'drain', 'stream') and e['type'] == 'way': drains.append(shapely.LineString(line(e['geometry'])).buffer({'river': 8, 'canal': 4}.get(t['waterway'], 1.6), cap_style='flat')); continue
    if t.get('natural') == 'tree_row' and e['type'] == 'way': rows.append(shapely.LineString(line(e['geometry']))); continue
    if t.get('aeroway') in ('runway', 'taxiway') and e['type'] == 'way': run.append(shapely.LineString(line(e['geometry'])).buffer(22 if t['aeroway'] == 'runway' else 9, cap_style='flat')); continue
    for k, v in KIND.items():
        if any(f'{a}={b}' in v.split() for a, b in t.items()):
            p = poly(e)
            if p is not None and p.area > 4: area[k].append(p)
            break
area['paved'] += run; lakes = [p for p in area['water'] if p.area > 1500]
for p in lakes:                                                # still water is level
    x0, z0, x1, z1 = p.bounds; i0, i1, j0, j1 = [int(v) for v in ((x0 - GX0) // CELL - 3, (x1 - GX0) // CELL + 4, (z0 - GZ0) // CELL - 3, (z1 - GZ0) // CELL + 4)]
    if i0 < 1 or j0 < 1 or i1 >= GW or j1 >= GH: continue
    X, Z = gx[j0:j1, i0:i1], gz[j0:j1, i0:i1]; ins = shapely.contains_xy(p, X, Z)
    if ins.sum() < 4: continue
    lv = np.percentile(H[j0:j1, i0:i1][ins], 20); d = shapely.distance(p, shapely.points(X, Z)); h = H[j0:j1, i0:i1]; k = np.clip(1 - d / 24, 0, 1); H[j0:j1, i0:i1] = np.where(ins, lv - .9, h * (1 - k) + np.maximum(lv + .3, h * .3 + (lv + .3) * .7) * k)
say('areas', {k: len(v) for k, v in area.items()}, 'walls', len(walls))
# ---- buildings
rowsb = duckdb.sql(f"select id, wkb, name, src, conf, num_floors, height, class from '{RAW}buildings.parquet' where conf is null or conf >= 0.62").fetchall()
g = shapely.from_wkb([bytes(r[1]) for r in rowsb]); g = shapely.transform(g, lambda c: np.stack(xz(c[:, 0], c[:, 1]), 1))
keep = np.ones(len(g), bool); g = shapely.make_valid(g); multi = shapely.get_type_id(g) != 3
for i in np.where(multi)[0]: q = [p for p in shapely.get_parts(g[i]) if p.geom_type == 'Polygon']; g[i] = max(q, key=lambda p: p.area) if q else None
bad = shapely.is_missing(g); g[bad] = shapely.box(0, 0, .1, .1); g = shapely.simplify(g, .3); A = shapely.area(g); keep &= ~bad & (A > 7); say('buildings', len(g))
hz = np.load(RAW + 'heights.npz'); HB, PB = hz['h'], hz['p']; hh, ww = HB.shape
def look(x, z): lo, la = lonlat(x, z); r = np.clip(((N - la) / (N - S) * hh).astype(int), 0, hh - 1); c = np.clip(((lo - W) / (E - W) * ww).astype(int), 0, ww - 1); return HB[r, c] / 10., PB[r, c] / 255.
c = shapely.centroid(g); cx, cz = shapely.get_x(c), shapely.get_y(c); s = [look(cx, cz)]; en = shapely.envelope(g); b = shapely.bounds(g)
for a_, b_ in ((.3, .3), (.7, .3), (.3, .7), (.7, .7)): s.append(look(cx + ((b[:, 0] + (b[:, 2] - b[:, 0]) * a_) - cx) * .8, cz + ((b[:, 1] + (b[:, 3] - b[:, 1]) * b_) - cz) * .8))
hs = np.sort(np.array([q[0] for q in s]), 0)[3]; rnd = np.random.default_rng(7).random(len(g)); hs = np.where(hs < 2.2, 3.2 + rnd * 3.4, hs); given = np.array([(r[6] or 0) or (r[5] or 0) * 3.2 for r in rowsb], float); hs = np.where(given > 0, given, hs)
fl = np.clip(np.round(hs / 3.15 + (rnd - .5) * .35), 1, 60).astype(int); fl[(A < 16) & (given == 0)] = 1; say('floors', np.bincount(np.minimum(fl, 12)))
# ---- roads
WID = dict(motorway=11, trunk=10.5, primary=10, secondary=9, tertiary=7.5, residential=5.6, unclassified=5.5, service=4, living_street=4, footway=2.2, path=1.6, track=3, pedestrian=6, steps=2, cycleway=2.2, motorway_link=6.5, trunk_link=6.5, primary_link=6.5, secondary_link=6, tertiary_link=6, construction=6)
RANK = dict(motorway=6, trunk=6, primary=5, secondary=4, tertiary=3, motorway_link=5, trunk_link=5, primary_link=4, secondary_link=3, tertiary_link=3, residential=2, unclassified=2, living_street=2, service=1)
tree = STRtree(g); R = []
for e in J('roads'):
    t = e['tags']; k = t.get('highway'); p = line(e['geometry'])
    if len(p) < 2: continue
    if k is None:
        if t.get('railway') in ('rail', 'subway', 'light_rail') and t.get('tunnel') != 'yes': R.append(dict(id=e['id'], k='rail', w=3.4, p=p, rank=-1, one=False, name='', bridge=bool(t.get('bridge')) and t['bridge'] != 'no', layer=int(float(t.get('layer', 1) or 1)), metro=t['railway'] == 'subway', nodes=e['nodes'], lanes=0, sf=''))
        continue
    if k not in WID or (k in ('footway', 'path', 'steps') and t.get('tunnel')): continue
    one = t.get('oneway') in ('yes', '1', '-1') or t.get('junction') == 'roundabout' or k == 'motorway'
    if t.get('oneway') == '-1': p = p[::-1]
    w = WID[k] * (1.0 if one or RANK.get(k, 0) < 3 else 1.28)
    try: ln = int(float(t.get('lanes', 0)))
    except ValueError: ln = 0
    if ln: w = max(w * .7, ln * 3.3)
    try: ly = int(float(t.get('layer', 1)))
    except ValueError: ly = 1
    R.append(dict(id=e['id'], k=k, w=w, p=p, rank=RANK.get(k, 0), one=one, name=t.get('name:en') or t.get('name', ''), bridge=t.get('bridge', 'no') != 'no' and ly > 0, layer=max(1, ly), metro=False, nodes=e['nodes'] if t.get('oneway') != '-1' else e['nodes'][::-1], lanes=ln, sf=t.get('surface', ''), passage=t.get('tunnel') == 'building_passage', rb=t.get('junction') in ('roundabout', 'circular')))
L = np.array([shapely.LineString(r['p']) for r in R]); say('roads', len(R), 'km', round(shapely.length(L).sum() / 1000))
pts, own = [], []
for i, l in enumerate(L): n = max(2, int(l.length // 9)); pts.append(shapely.line_interpolate_point(l, np.linspace(.08, .92, n), normalized=True)); own += [i] * n
pts = np.concatenate(pts); own = np.array(own); q = tree.query_nearest(pts, max_distance=30, return_distance=True, all_matches=False); D = np.full(len(pts), 30.); D[q[0][0]] = q[1]
OLD = shapely.Polygon(np.stack(xz(*np.array([(75.8068, 26.9290), (75.8066, 26.9190), (75.8160, 26.9150), (75.8245, 26.9148), (75.8330, 26.9130), (75.8446, 26.9148), (75.8456, 26.9235), (75.8372, 26.9300), (75.8337, 26.9352), (75.8230, 26.9335), (75.8150, 26.9322)]).T), 1))
BAZ = ('johari', 'tripolia baz', 'chandpole baz', 'chandpol baz', 'kishanpole', 'gangauri', 'ramganj baz', 'ghat darwaja', 'hawa mahal', 'nehru bazaar', 'bapu baz', 'chaura rasta', 'chaora rasta', 'surajpole baz', 'jorawar', 'amer road', 'subhash chowk', 'sireh')
o = np.argsort(own, kind='stable'); st = np.searchsorted(own[o], np.arange(len(R) + 1)); oldin = shapely.contains(OLD, shapely.line_interpolate_point(L, .5, normalized=True))
for i, r in enumerate(R):
    d = np.percentile(D[st[i]:st[i + 1]], 35); r['free'] = float(d); r['old'] = bool(oldin[i]); r['baz'] = bool(oldin[i] and r['rank'] >= 3)
    if r['rank'] < 0: continue
    if r['rank'] >= 3: r['w'] = float(np.clip(2 * (d - 2.4), r['w'] * .62, r['w'] * (1.0 if r['one'] else 1.45 if oldin[i] else 1.15)))
    else: r['w'] = float(np.clip(2 * (d - .25), min(1.9, r['w']), r['w']))
say('old city roads', sum(r['baz'] for r in R), sorted({r['name'] for r in R if r['baz']})[:60])
# ---- houses the outlines miss: where the 2 m satellite layer says "building" but no outline exists
from rasterio import features; from rasterio.transform import from_bounds
Tm = from_bounds(W, S, E, N, ww, hh); gl = shapely.transform(g[keep], lambda c_: np.stack(lonlat(c_[:, 0], c_[:, 1]), 1)); have = features.rasterize(((p, 1) for p in shapely.buffer(gl, 1.2e-5)), out_shape=(hh, ww), transform=Tm, dtype='u1')
miss = (PB > 105) & (have == 0); miss = nd.binary_opening(miss, np.ones((3, 3))); lab, nl = nd.label(miss); sz = np.bincount(lab.ravel()); miss &= sz[lab] > 12
ex = [shapely.geometry.shape(p) for p, v in features.shapes(miss.astype('u1'), mask=miss, transform=Tm) if v]; ex = np.array(ex); ex = shapely.transform(ex, lambda c_: np.stack(xz(c_[:, 0], c_[:, 1]), 1)); ex = shapely.make_valid(shapely.simplify(shapely.buffer(ex, .8, join_style='mitre'), 1.7)); say('missing pieces', len(ex), 'area ha', round(shapely.area(ex).sum() / 1e4))
an = math.radians(13.5); ux, uz = np.array([math.cos(an), math.sin(an)]), np.array([-math.sin(an), math.cos(an)]); add = []
for p in ex:                                                               # big pieces become rows of houses in the direction of the old streets
    if p.area < 260: add.append(p); continue
    v = shapely.get_coordinates(p); a0, a1, b0, b1 = (v @ ux).min(), (v @ ux).max(), (v @ uz).min(), (v @ uz).max(); na, nb = max(1, round((a1 - a0) / 11)), max(1, round((b1 - b0) / 12)); sa, sb = (a1 - a0) / na, (b1 - b0) / nb
    q = [[ux * (a0 + (i + di) * sa) + uz * (b0 + (j + dj) * sb) for di, dj in ((0, 0), (1, 0), (1, 1), (0, 1))] for i in range(na) for j in range(nb)]; add += list(shapely.intersection(shapely.polygons(np.array(q)), p))
add = np.array([k for q in add for k in shapely.get_parts(q) if k.geom_type == 'Polygon' and k.area > 18]); say('new houses from the satellite layer', len(add))
# ---- in the walled city the houses stand wall to wall
inold = np.where(shapely.contains(OLD, c) & (A > 12) & (A < 3000))[0]; g[inold] = shapely.buffer(g[inold], .75, join_style='mitre')
# ---- the arcades of the old bazaars are one unbroken row of shops
lm = json.load(open(ROOT + '/tools/landmarks.json')); LMK = shapely.union_all([shapely.Polygon(np.stack(xz(*np.array(l['clear']).T), 1)).buffer(16 if l['name'] in ('hawa_mahal', 'tripolia_gate') else 5) for l in lm if l.get('clear')]); mains = [i for i, r in enumerate(R) if r['baz'] and not r['bridge']]; gen = [i for i, r in enumerate(R) if r['rank'] >= 1 and oldin[i] and not r['bridge']]; EDGE = 3.2; DEEP = 8.5
MB = shapely.union_all([shapely.LineString(R[i]['p']).buffer(R[i]['w'] / 2) for i in mains]).buffer(4).buffer(-4); MB = shapely.union_all([shapely.Polygon(p.exterior, [h for h in p.interiors if shapely.Polygon(h).area > 6000]) for p in shapely.get_parts(MB)]); band = MB.buffer(EDGE + DEEP, join_style='mitre').difference(MB.buffer(EDGE, join_style='mitre')); LW = shapely.union_all([shapely.LineString(R[i]['p']).buffer(max(1.6, R[i]['w'] / 2 + .3)) for i in gen if not R[i]['baz']]); band = band.intersection(OLD).difference(LW).difference(LMK)
t2 = STRtree(np.concatenate([g[keep], add])); G2 = t2.geometries; row = []
for i in mains:
    r = R[i]; l = L[i]
    if r['rb']: continue
    for s_ in (-1, 1):
        o_ = l.offset_curve(s_ * (r['w'] / 2 + EDGE + DEEP / 2))
        for o1 in shapely.get_parts(o_):
            if o1.is_empty or o1.geom_type != 'LineString' or o1.length < 4: continue
            n_ = max(1, round(o1.length / 9))
            for k in range(n_):
                a_, b_ = o1.interpolate(k / n_, True), o1.interpolate((k + 1) / n_, True); q = shapely.LineString([a_, b_]); 
                if q.length > 4: row.append(q.buffer(DEEP / 2 + 1, cap_style='flat'))
arc = []; used_ = STRtree(row); done = []
for q in row:
    p = q.intersection(band); p = p.difference(shapely.union_all([G2[j] for j in t2.query(p, predicate='intersects')])) if not p.is_empty else p
    p = p.difference(shapely.union_all([d for d in done[-400:] if d.intersects(p)])) if done and not p.is_empty else p; p = p.buffer(-.4).buffer(.4, join_style='mitre')
    for k in shapely.get_parts(p):
        if k.geom_type == 'Polygon' and k.area > 14: k = shapely.simplify(k, .3); arc.append(k); done.append(k)
say('shop rows', len(arc)); nw = np.array(list(add) + arc, dtype=object); nn = len(nw); cw_ = shapely.centroid(nw); hn = np.maximum(look(shapely.get_x(cw_), shapely.get_y(cw_))[0], 3.2); rn = np.random.default_rng(3).random(nn); hn[len(add):] = np.maximum(hn[len(add):], 6.8)
g = np.concatenate([g, nw]); keep = np.concatenate([keep, np.ones(nn, bool)]); rnd = np.concatenate([rnd, rn]); hs = np.concatenate([hs, hn]); fl = np.concatenate([fl, np.clip(np.round(hn / 3.15), 1, 12).astype(int)]); A = np.concatenate([A, shapely.area(nw)]); rowsb += [('', b'', None, 'raster', None, None, None, None)] * nn; tree = STRtree(g)
# ---- houses give way to the road that really runs there
near = [i for i, r in enumerate(R) if r['rank'] >= 1 and not r['bridge'] and not r.get('passage')]; cor = shapely.buffer(L[near], [max(.95, .40 * R[i]['w']) for i in near], cap_style='flat'); a, bb = tree.query(cor, predicate='intersects'); cut = {}
for i, j in zip(a, bb): cut.setdefault(j, []).append(cor[i])
lost = 0
for j, v in cut.items():
    n = g[j].difference(shapely.union_all(v)); n = max(shapely.get_parts(n), key=lambda p: p.area) if not n.is_empty else None
    if n is None or n.area < 6 or n.geom_type != 'Polygon': keep[j] = False; lost += 1
    else: g[j] = shapely.simplify(n, .15)
say('houses trimmed', len(cut), 'removed', lost)
lk = shapely.union_all(lakes) if lakes else None
ix = np.where(keep)[0]; pickle.dump(dict(g=shapely.to_wkb(g[ix]), fl=fl[ix], hs=hs[ix], A=A[ix], name=[rowsb[i][2] for i in ix], cls=[rowsb[i][7] for i in ix], rnd=rnd[ix]), open(WORK + 'buildings.pkl', 'wb'))
pickle.dump(dict(R=R, area={k: [shapely.to_wkb(p) for p in v] for k, v in area.items()}, walls=[(shapely.to_wkb(l), k) for l, k in walls], drains=[shapely.to_wkb(d) for d in drains], rows=[shapely.to_wkb(l) for l in rows], old=shapely.to_wkb(OLD)), open(WORK + 'lines.pkl', 'wb'))
P = []
for e in J('points'):
    t = e['tags']; x, z = xz(e['lon'], e['lat']); k = next((f'{a}={t[a]}' for a in ('historic', 'tourism', 'amenity', 'shop', 'natural', 'highway', 'place', 'railway', 'barrier', 'leisure', 'office') if a in t), 'name'); P.append((float(x), float(z), k, t.get('name:en') or t.get('name', ''), t.get('name:hi', '')))
pickle.dump(P, open(WORK + 'points.pkl', 'wb')); np.save(WORK + 'height.npy', H.astype('f4'))
w = np.stack([nd.gaussian_filter(np.isin(cls, c).astype('f4'), 1.2) for c in ((30, 10), (40,), (20,), (50,))], -1); slope = np.hypot(*np.gradient(nd.gaussian_filter(H, 2), CELL)); np.savez(WORK + 'cover.npz', w=(w * 255).astype('u1'), slope=(np.clip(slope, 0, 1) * 255).astype('u1'), tree=(cls == 10))
say('done', len(ix), 'buildings,', len(P), 'points')
