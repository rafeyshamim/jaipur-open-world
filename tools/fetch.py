"""Downloads the open map data for Jaipur into data/raw. Safe to run again: finished files are kept.
Use: python tools/fetch.py buildings|osm|dem|cover"""
import sys, os, json, time, urllib.request, urllib.parse
RAW = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'data', 'raw'); S, W, N, E = 26.75, 75.65, 27.05, 75.95
RELEASE = '2026-12-16.0'
def have(f): return os.path.exists(f'{RAW}/{f}') and os.path.getsize(f'{RAW}/{f}') > 1000
PARTS = ['part-00394-b1451069-160f-5065-a922-12c32a22bbb3-c000', 'part-00395-c078da33-77f7-556b-98af-6aa7c3360500-c000']   # the two files that touch Jaipur (from the Overture index)
def buildings():
    if have('buildings.parquet'): return
    import duckdb; c = duckdb.connect(); c.execute("install httpfs; load httpfs; set memory_limit='2GB'; set threads=6; set http_retries=8; set http_timeout=120")
    src = ','.join(f"'https://overturemaps-us-west-2.s3.us-west-2.amazonaws.com/release/{RELEASE}/theme=buildings/type=building/{p}.zstd.parquet'" for p in PARTS)
    c.execute(f"""copy (select id, height, num_floors, class, subtype, names.primary as name, sources[1].dataset as src, sources[1].confidence as conf, geometry::blob as wkb from read_parquet([{src}], hive_partitioning=false)
      where bbox.xmin between {W} and {E} and bbox.ymin between {S} and {N}) to '{RAW}/buildings.tmp' (format parquet)"""); os.rename(f'{RAW}/buildings.tmp', f'{RAW}/buildings.parquet')
    print(c.execute(f"select src, count(*), count(height), count(num_floors), avg(conf) from '{RAW}/buildings.parquet' group by 1").fetchall())
def heights():
    """Google Open Buildings 2.5D (2023): real building heights, cut to our area, 2 m pixels"""
    if have('heights.npz'): return
    import rasterio, numpy as np; from rasterio.warp import transform_bounds, reproject, Resampling; from rasterio.transform import from_bounds; from concurrent.futures import ThreadPoolExecutor
    os.environ.update(GDAL_DISABLE_READDIR_ON_OPEN='EMPTY_DIR', GDAL_HTTP_MAX_RETRY='5', GDAL_HTTP_RETRY_DELAY='2', VSI_CACHE='TRUE'); B = 'https://storage.googleapis.com/'
    names = []; t = ''
    for cell in ('396c4', '396dc'):
        while True:
            d = json.loads(urllib.request.urlopen(B + f'storage/v1/b/open-buildings-temporal-data/o?maxResults=1000&prefix=v1/geotiffs/{cell}_2023_06_30/' + (f'&pageToken={t}' if t else '')).read()); names += [x['name'] for x in d.get('items', [])]; t = d.get('nextPageToken')
            if not t: break
    print(len(names), 'pictures', flush=True)
    def box(n):
        try:
            with rasterio.open(B + 'open-buildings-temporal-data/' + n) as d: return n, transform_bounds(d.crs, 4326, *d.bounds), d.count, d.descriptions, d.shape, d.res
        except Exception as e: return n, None, 0, str(e)[:80], 0, 0
    with ThreadPoolExecutor(24) as ex: b = list(ex.map(box, names))
    use = [q for q in b if q[1] and q[1][0] < E and q[1][2] > W and q[1][1] < N and q[1][3] > S]; print('failed', sum(q[1] is None for q in b), 'use', len(use), use[:1], flush=True)
    w, h = 14900, 16620; T = from_bounds(W, S, E, N, w, h); H = np.zeros((h, w), 'f4'); P = np.zeros((h, w), 'f4'); band = {k: i + 1 for i, k in enumerate(use[0][3])}
    def rd(q):
        with rasterio.open(B + 'open-buildings-temporal-data/' + q[0]) as d:
            lv = [o for o in d.overviews(1) if o <= 4]; s = max(lv) if lv else 4; r = []
            for k in ('building_height', 'building_presence'): r.append(d.read(band[k], out_shape=(d.height // s, d.width // s)))
            return r, d.transform * d.transform.scale(s, s), d.crs
    with ThreadPoolExecutor(6) as ex:
        for i, (r, tr, crs) in enumerate(ex.map(rd, use)):
            for src, dst in zip(r, (H, P)):
                o = np.zeros((h, w), 'f4'); reproject(np.nan_to_num(src.astype('f4')), o, src_transform=tr, src_crs=crs, dst_transform=T, dst_crs=4326, resampling=Resampling.bilinear); np.maximum(dst, o, dst)
            print(i, flush=True)
    np.savez_compressed(f'{RAW}/heights.npz', h=(H * 10).clip(0, 1000).astype('u2'), p=(P * 255).clip(0, 255).astype('u1')); print('heights', H.max(), [float(np.percentile(H[P > .4], q)) for q in (10, 50, 90, 99)])
def over(name, body):
    if have(name + '.json'): return print(name, 'kept')
    for k in range(6):
        for host in ('https://overpass-api.de/api/interpreter', 'https://overpass.kumi.systems/api/interpreter'):
            try:
                q = f'[out:json][timeout:170][bbox:{S},{W},{N},{E}];({body});out geom;'
                r = urllib.request.Request(host, urllib.parse.urlencode({'data': q}).encode(), {'User-Agent': 'map-fetch/1.0'}); d = urllib.request.urlopen(r, timeout=180).read(); j = json.loads(d)
                if 'remark' in j and 'error' in j['remark']: raise RuntimeError(j['remark'])
                open(f'{RAW}/{name}.json', 'wb').write(d); return print(name, len(j['elements']), len(d) // 1024, 'kB', flush=True)
            except Exception as e: print(name, host[8:20], str(e)[:90], flush=True); time.sleep(6)
def osm():
    over('roads', 'way[highway];way[railway];'); time.sleep(2)
    over('areas', 'way[landuse];way[natural];way[leisure];way[waterway];way[water];way[amenity][!building];way[aeroway];way[barrier~"wall|city_wall|fence|gate"];way[historic][!building];relation[natural=water];relation[landuse];relation[leisure];relation[boundary=national_park];relation[historic];'); time.sleep(2)
    over('points', 'node[name];node[natural=tree];node[highway~"traffic_signals|bus_stop|street_lamp|crossing"];node[amenity];node[shop];node[tourism];node[historic];node[barrier];'); time.sleep(2)
    over('osm_buildings', 'way[building][name];way["building:levels"];way[building][height];way["building:part"];relation[building];way[historic][building];way[building~"temple|mosque|palace|fort|church"];')
def dem():
    for t in ('N26_00_E075_00', 'N27_00_E075_00'):
        f = f'dem_{t}.tif'
        if not have(f): urllib.request.urlretrieve(f'https://copernicus-dem-30m.s3.amazonaws.com/Copernicus_DSM_COG_10_{t}_DEM/Copernicus_DSM_COG_10_{t}_DEM.tif', f'{RAW}/{f}')
    print('dem ok')
def cover():
    if have('cover.npy'): return
    import rasterio, numpy as np; from rasterio.windows import from_bounds
    os.environ['AWS_NO_SIGN_REQUEST'] = 'YES'
    a = []
    for t, lo, hi in (('N27E075', 27, N), ('N24E075', S, 27)):            # the city lies on two pictures
        with rasterio.open(f'https://esa-worldcover.s3.eu-central-1.amazonaws.com/v200/2021/map/ESA_WorldCover_10m_2021_v200_{t}_Map.tif') as d: a.append(d.read(1, window=from_bounds(W, lo, E, hi, d.transform)))
    a = np.concatenate(a); assert a.shape == (3600, 3600), a.shape
    np.save(f'{RAW}/cover.npy', a); print('cover', a.shape, np.unique(a, return_counts=True))
for a in sys.argv[1:]: globals()[a]()
