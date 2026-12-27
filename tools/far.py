"""Step 3: what the whole city needs at once: road network, names, distant land and houses, map picture (city/)"""
import json, pickle, struct, numpy as np, shapely, zstandard, bake; from PIL import Image, ImageDraw; from scipy import ndimage as nd; from geo import *
bake.load(); R, H = bake.R, bake.H; hy = lambda x, z: height(H, x, z)
# ---- road network: pieces between junctions
use = [i for i, r in enumerate(R) if r['rank'] >= 1 or r['k'] in ('footway', 'pedestrian', 'path')]; cnt = {}
for i in use:
    n = R[i]['nodes']
    if len(n) != len(R[i]['p']): n = R[i]['nodes'] = list(range(-i * 1000 - len(R[i]['p']), -i * 1000))
    for j, v in enumerate(n): cnt[v] = cnt.get(v, 0) + (1 if 0 < j < len(n) - 1 else 2)
nid = {}; E_, P_, names, nm = [], [], {'': 0}, ['']; np_ = 0
for i in use:
    r = R[i]; n, p = r['nodes'], r['p']; s = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(p, axis=0).T))]); br = bake.BR.get(i); a = 0
    if r['name'] not in names: names[r['name']] = len(nm); nm.append(r['name'])
    for j in range(1, len(n)):
        if j < len(n) - 1 and cnt[n[j]] < 2: continue
        k = max(2, int((s[j] - s[a]) / 14) + 2); d = np.unique(np.concatenate([np.linspace(s[a], s[j], k), s[a:j + 1]])); x, z = np.interp(d, s, p[:, 0]), np.interp(d, s, p[:, 1]); y = hy(x, z)
        if br is not None: e0, e1 = hy(*p[0]), hy(*p[-1]); up = np.interp(d, s, br); y = np.maximum(y, e0 + (e1 - e0) * d / max(s[-1], 1)) + up if br.max() < 1 else y + up
        P_.append(np.stack([x, y, z], 1)); E_.append((np_, len(d), nid.setdefault(n[a], len(nid)), nid.setdefault(n[j], len(nid)), r['rank'], int(r['one']), int(br is not None), names[r['name']], int(r['w'] * 100), int(s[j] - s[a]) + 1, int(r['old']), int(r['baz']))); np_ += len(d); a = j
E_ = np.array(E_, 'i4'); P_ = np.concatenate(P_).astype('f4'); nn = len(nid); src = np.concatenate([E_[:, 2], E_[:, 3]]); eid = np.concatenate([np.arange(len(E_)), np.arange(len(E_))]); o = np.argsort(src, kind='stable'); adj = np.searchsorted(src[o], np.arange(nn + 1)).astype('i4'); lst = eid[o].astype('i4')
cells = {}
for i, e in enumerate(E_):
    q = P_[e[0]:e[0] + e[1]]
    for t in {(int(a), int(b)) for a, b in zip(q[:, 0] // 128, q[:, 2] // 128)}: cells.setdefault(t, []).append(i)
nx, nz = (IX1 - IX0 + 1) * 2, (IZ1 - IZ0 + 1) * 2; L = [cells.get((a + IX0 * 2, b + IZ0 * 2), []) for b in range(nz) for a in range(nx)]; cs = np.concatenate([[0], np.cumsum([len(l) for l in L])]).astype('i4'); cl = np.array([v for l in L for v in l], 'i4')
b = struct.pack('<6i', len(E_), len(P_), nn, len(lst), len(cs), len(cl)) + E_.tobytes() + P_.tobytes() + adj.tobytes() + lst.tobytes() + cs.tobytes() + cl.tobytes(); open(OUT + 'net.bin', 'wb').write(struct.pack('<I', len(b)) + zstandard.compress(b, 9)); print('network', len(E_), 'pieces', nn, 'nodes', len(P_), 'points', len(nm), 'names')
PO = [(round(p[0], 1), round(p[1], 1), p[2], p[3]) for p in bake.PT if p[3] and GX0 < p[0] < GX0 + (GW - 1) * CELL and GZ0 < p[1] < GZ0 + (GH - 1) * CELL]; json.dump(dict(roads=nm, points=PO, x0=IX0, x1=IX1, z0=IZ0, z1=IZ1, base=BASE), open(OUT + 'names.json', 'w'), ensure_ascii=False)
# ---- distant land
h = H[::8, ::8]; H.astype('f4').tofile(OUT + 'height.f32'); print('grid', H.shape, 'coarse', h.shape)
CW, SL = bake.CW / 255., bake.SL / 255.; col = np.zeros((GH, GW, 3)); rng = np.random.default_rng(1); noise = nd.gaussian_filter(rng.random((GH, GW)), 1.5); noise = (noise - noise.mean()) / noise.std()
earth, grass, crop, shrub, town, rock = [np.array(c) / 255. for c in ((156, 134, 104), (110, 116, 72), (128, 130, 78), (118, 112, 76), (172, 158, 142), (140, 122, 100))]
col[:] = earth; 
for w, c in ((CW[..., 0], grass), (CW[..., 1], crop), (CW[..., 2], shrub), (np.clip((SL - .2) * 3, 0, .75), rock), (CW[..., 3], town)): col = col * (1 - w[..., None]) + c * w[..., None]
col = np.where(bake.TR[..., None], np.array((70, 84, 48)) / 255., col); col *= 1 + noise[..., None] * .06
S2 = 2; im = Image.fromarray((np.clip(col, 0, 1) * 255).astype('u1')).resize((GW * S2, GH * S2), Image.BILINEAR); d = ImageDraw.Draw(im); px = lambda c: [((x - GX0) / CELL * S2, (z - GZ0) / CELL * S2) for x, z in c]
mp = Image.new('RGB', im.size, (238, 232, 220)); m = ImageDraw.Draw(mp)
for k, c1, c2 in (('park', (96, 112, 62), (190, 216, 160)), ('water', (70, 88, 84), (150, 196, 226))):
    for g in bake.AREA[k]:
        for p in shapely.get_parts(g):
            if p.geom_type == 'Polygon': q = px(shapely.get_coordinates(p.exterior)); d.polygon(q, fill=c1); m.polygon(q, fill=c2)
rn = np.random.default_rng(2)
for g, r in zip(bake.G, bake.B['rnd']):
    if g.area > 30: q = px(shapely.get_coordinates(g.exterior)); v = int(150 + r * 60); d.polygon(q, fill=(v, v - 10, v - 24)); m.polygon(q, fill=(216, 200, 184))
for rk in range(1, 7):
    for r in R:
        if r['rank'] == rk: q = px(r['p']); d.line(q, fill=(98, 95, 92), width=1 if rk < 4 else 2); m.line(q, fill={1: (250, 250, 250), 2: (255, 255, 255), 3: (255, 244, 190), 4: (255, 232, 150), 5: (252, 206, 110), 6: (244, 160, 90)}[rk], width=1 if rk < 3 else 2 if rk < 4 else 3)
for r in R:
    if r['rank'] < 0: m.line(px(r['p']), fill=(150, 150, 160), width=1)
im.save(OUT + 'land.jpg', quality=88); mp.save(OUT + 'map.jpg', quality=90); print('pictures', im.size)
# ---- distant houses: one box each, by 1 km block
g = bake.G; ob = shapely.oriented_envelope(g); c = shapely.get_coordinates(ob).reshape(-1, 5, 2) if (shapely.get_num_coordinates(ob) == 5).all() else None; e1, e2 = c[:, 1] - c[:, 0], c[:, 2] - c[:, 1]; l1, l2 = np.hypot(*e1.T), np.hypot(*e2.T); yaw = np.arctan2(-e1[:, 1], e1[:, 0]); mid = (c[:, 0] + c[:, 2]) / 2; ar = shapely.area(g); f = np.sqrt(np.clip(ar / (l1 * l2 + .01), .3, 1)); fl = bake.B['fl']; hh = fl * 3.15 + 1; y = hy(mid[:, 0], mid[:, 1]); old = shapely.contains(bake.OLD, shapely.points(mid)); land = np.zeros(len(g), bool) if bake.LAND is None else shapely.contains(bake.LAND, shapely.points(mid))
os.makedirs(OUT + 'b', exist_ok=True); bx, bz = np.floor(mid[:, 0] / 1024).astype(int), np.floor(mid[:, 1] / 1024).astype(int); big = (ar > 170) | (fl >= 4); tot = 0
o = np.lexsort((~big, bz, bx)); key = np.stack([bx, bz], 1)[o]; cut = np.flatnonzero(np.any(np.diff(key, axis=0), 1)) + 1
for q in np.split(o, cut):
    q = q[(ar[q] > 14) & ~land[q]]
    if not len(q): continue
    X, Z = bx[q[0]], bz[q[0]]; co, si = np.cos(yaw[q]), np.sin(yaw[q]); a, b = l1[q] * f[q], l2[q] * f[q]; A = np.stack([co * a, 0 * a, si * b, mid[q, 0] - X * 1024, 0 * a, hh[q] + 4, 0 * a, y[q] - 4, -si * a, 0 * a, co * b, mid[q, 1] - Z * 1024, bake.B['rnd'][q], old[q] * 1., fl[q] / 32, np.minimum(ar[q] / 2000, 1)], 1).astype('f4'); b_ = A.tobytes(); open(f'{OUT}b/{X}_{Z}.bin', 'wb').write(struct.pack('<III', len(b_), len(q), int(big[q].sum())) + zstandard.compress(b_, 6)); tot += len(q)
print('distant houses', tot)
