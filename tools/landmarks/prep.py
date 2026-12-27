"""Step 1 (map venv): real outlines, gate/road positions and ground heights -> outlines.json + heights.npz, and tools/landmarks.json.
~/.cache/jaipur-venv/bin/python tools/landmarks/prep.py"""
import sys, os, json, pickle, duckdb, shapely; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from geo import *
from shapely.geometry import Polygon, LineString, Point, box
from shapely import affinity
HERE = os.path.dirname(os.path.abspath(__file__)); H = np.load(WORK + 'height.npy'); LN = pickle.load(open(WORK + 'lines.pkl', 'rb'))
con = duckdb.connect(); rows = con.execute(f"select name,wkb from '{RAW}buildings.parquet'").fetchall()
def en(g): return shapely.transform(g, lambda a: np.column_stack([xz(a[:, 0], a[:, 1])[0], -xz(a[:, 0], a[:, 1])[1]]))   # east, north in metres
G = en(shapely.from_wkb([bytes(b) for _, b in rows])); NAME = np.array([n or '' for n, _ in rows]); CEN = shapely.get_coordinates(shapely.centroid(G)); BB = shapely.bounds(G)
AREA = {}
for e in json.load(open(RAW + 'areas.json'))['elements']:
    n = e.get('tags', {}).get('name')
    if n and e.get('geometry') and len(e['geometry']) > 3: AREA.setdefault(n, en(Polygon([(p['lon'], p['lat']) for p in e['geometry']])))
def named(n, near=None):
    i = [k for k in np.where(NAME == n)[0]]
    if near is not None: i = [k for k in i if np.hypot(*(CEN[k] - near)) < 400]
    return [G[k] for k in i]
def pt(lat, lon): x, z = xz(lon, lat); return np.array([float(x), -float(z)])
def under(p):
    k = np.where((BB[:, 0] < p[0]) & (BB[:, 2] > p[0]) & (BB[:, 1] < p[1]) & (BB[:, 3] > p[1]))[0]; k = [i for i in k if G[i].contains(Point(p))]; return G[k[0]] if k else None
def rect(c, w, d, deg): return affinity.translate(affinity.rotate(box(-w / 2, -d / 2, w / 2, d / 2), deg, origin=(0, 0)), *c)
def join(gs, b=1.0):
    """one polygon round several outlines (thin bridges between them)"""
    gs = [g.buffer(b, join_style=2) for g in gs]; u = shapely.union_all(gs + [LineString([gs[i].centroid, gs[i + 1].centroid]).buffer(.2) for i in range(len(gs) - 1)]); u = u if u.geom_type == 'Polygon' else u.convex_hull
    return Polygon(u.exterior).simplify(.3)
def ctr(g): return np.array(g.centroid.coords[0])
def walls(g): return [(shapely.get_coordinates(q), k) for w, k in LN['walls'] for q in shapely.get_parts(shapely.intersection(affinity.scale(shapely.from_wkb(w), 1, -1, origin=(0, 0)), g)) if q.geom_type == 'LineString' and not q.is_empty]
A = {}; L = []
def put(name, title, hindi, o, size, info, clear, ang=0, extra=None, take=None, R=60, ground='terrain'):
    """take: polygon; every mapped building whose centre lies inside is handed to the modeller"""
    o = np.asarray(o, float); rel = lambda g: [[[round(a - o[0], 2), round(b - o[1], 2)] for a, b in r.coords[:-1]] for r in [g.exterior, *g.interiors]]
    d = dict(ang=ang, R=R, **{k: ([rel(g) for g in v] if isinstance(v, list) else rel(v)) if isinstance(v, Polygon) or isinstance(v, list) and v and hasattr(v[0], "exterior") else v for k, v in (extra or {}).items()})
    if take is not None: d['bld'] = [dict(name=str(NAME[k]), p=rel(shapely.geometry.polygon.orient(p))) for k in np.where((abs(CEN - o) < 900).all(1))[0] if take.contains(Point(CEN[k])) for p in shapely.get_parts(G[k])]
    if extra and 'walls' in extra: d['roads'] = [(np.column_stack([r['p'][:, 0], -r['p'][:, 1]]) - o).round(1).tolist() for r in LN['R'] if r['k'] == 'service' and (abs(np.column_stack([r['p'][:, 0], -r['p'][:, 1]]) - o) < 600).all(1).any()]; d['walls'] = [[(q - o).round(2).tolist(), k] for q, k in walls(extra['walls'])]
    s = max(1, R // 60); u = np.arange(-R, R + .1, s * 2); gx, gy = np.meshgrid(u, u); hh = height(H, o[0] + gx, -(o[1] + gy)); h0 = float(height(H, o[0], -o[1])); HT[name] = (hh - h0).astype('f4'); d['hstep'] = s * 2; d['h0'] = h0
    A[name] = d; lon, lat = lonlat(o[0], -o[1]); q = shapely.get_coordinates(clear.exterior)[:-1]; cl = np.stack(lonlat(q[:, 0], -q[:, 1]), 1)
    i = clear.buffer(0); g = [p for p in np.stack([gx.ravel(), gy.ravel()], 1)[::3] + o if i.contains(Point(p))]; v = [float(height(H, p[0], -p[1])) - h0 for p in g] or [0]
    print(f'{name:16s} E{o[0]:7.0f} N{o[1]:7.0f} ground inside {min(v):6.1f}..{max(v):5.1f}  buildings {len(d.get("bld", []))}')
    L.append(dict(name=name, title=title, hindi=hindi, lat=round(float(lat), 7), lon=round(float(lon), 7), clear=[[round(float(a), 7), round(float(b), 7)] for a, b in cl], info=info, ground=ground, size=size))
HT = {}
# ---- 1
o = pt(26.92393, 75.82687); t = np.radians(-14); U = np.array([np.cos(t), np.sin(t)]); V = np.array([-U[1], U[0]])
m = under(o - U * 4); put('hawa_mahal', 'Hawa Mahal', 'हवा महल', o, [48, 42, 27], ['Hawa Mahal 1799 mein Maharaja Sawai Pratap Singh ne banwaya tha.', 'Ismein 953 chhoti khidkiyan (jharokhe) hain, jinse hawa aati hai aur rani-raniyan bina dikhe bazaar dekhti thin.', 'Yeh saamne se paanch manzil ka hai, par upar ki manzilein sirf ek kamre jitni gehri hain.'], join([m]), -14, dict(site=m), R=70)
# ---- 2
g = named('Albert Hall Museum')[0]; put('albert_hall', 'Albert Hall Museum', 'अल्बर्ट हॉल संग्रहालय', ctr(g), [68, 55, 33], ['Albert Hall Rajasthan ka sabse purana museum hai, 1887 mein khula tha.', 'Iska design Samuel Swinton Jacob ne banaya, Indo-Saracenic style mein.', 'Andar ek asli Egyptian mummy bhi rakhi hai.'], join([g]), -13, dict(site=g))
g = named('Jal Mahal')[0]; put('jal_mahal', 'Jal Mahal', 'जल महल', ctr(g), [67, 65, 14], ['Jal Mahal Man Sagar jheel ke beech mein khada hai.', 'Jheel bhari ho to iski neeche ki manzilein paani ke andar rehti hain, sirf upar ka hissa dikhta hai.'], join([g], 3), -7, dict(site=g), ground='water: origin y = water level of Man Sagar')
trip = np.array([-400., 158.]); trip = trip + V * 0; m = under(trip + V * 12); put('tripolia_gate', 'Tripolia Gate', 'त्रिपोलिया गेट', trip, [57, 44, 19], ['Tripolia ka matlab hai teen darwaze.', 'Yeh City Palace ka dakshini darwaza hai aur 1734 mein bana; khaas mauke par shahi parivaar isi se nikalta tha.'], join([m]), -13, dict(site=m))
def gate(name, title, hindi, o, d, w, dep, h, info, clear=None, **e): put(name, title, hindi, o, [w, dep, h], info, clear or join([rect(o, w, dep, d - 90)]), d - 90, dict(w=w, d=dep, **e))
a7 = np.array([np.cos(np.radians(-13)), np.sin(np.radians(-13))])
gate('sanganeri_gate', 'Sanganeri Gate', 'सांगानेरी गेट', np.array([-191, -744.]) + a7 * -1.85, 77, 50, 12, 17, ['Sanganeri Gate purane sheher ka dakshini darwaza hai, yahan se seedha Johari Bazaar shuru hota hai.', 'Sanganer kasbe ki taraf jaane wala raasta yahin se nikalta tha, isliye yeh naam pada.'], join([named('Sanganeri Gate')[0], rect(np.array([-191, -744.]) + a7 * -1.85, 50, 12, -13)]), lanes=[-7.45, 7.45, 16.85])
aj = named('Ajmeri Gate'); o = np.array([-1000, -550.]) + a7 * 2.05
gate('ajmeri_gate', 'Ajmeri Gate', 'अजमेरी गेट', o, 77, 38, 9, 16, ['Ajmeri Gate Kishanpole Bazaar ka dakshini darwaza hai.', 'Isi taraf se Ajmer jaane wala raasta shuru hota tha.'], join([aj[k] for k in np.argsort([ctr(g)[0] for g in aj])]), lanes=[-6.05, 6.05], wings=[g for g in aj if np.hypot(*(ctr(g) - o)) > 25])
gate('new_gate', 'New Gate (Man Gate)', 'न्यू गेट', np.array([-599, -648.]) + a7 * .45, 77, 30, 8, 15, ['New Gate Chaura Rasta par khulta hai.', 'Yeh baaki darwazon se bahut naya hai aur ise Man Gate bhi kehte hain.'], lanes=[-6.35, 6.35])
gate('ghat_gate', 'Ghat Gate', 'घाट गेट', (609.5, -986.5), 71, 32, 11, 17, ['Ghat Gate parkote ka dakshin-purvi darwaza hai.', 'Yahan se raasta Ghat ki Guni aur Agra ki taraf jaata hai.'], lanes=[0])
gate('chandpole_gate', 'Chandpole Gate', 'चाँदपोल गेट', (-1902.6, 498.3), 163, 34, 12, 18, ['Chandpole yaani chand ka darwaza, purane sheher ka pashchimi darwaza.', 'Saamne purab mein Surajpol hai, aur dono ko ek seedha bazaar jodta hai.'], lanes=[0])
gate('surajpol_gate', 'Surajpol Gate', 'सूरजपोल गेट', (1766, -372.2), 169.5, 32, 11, 17, ['Surajpol yaani suraj ka darwaza: subah ka suraj isi taraf se ugta hai.', 'Yahan se raasta Galta Ji ki taraf jaata hai.'], lanes=[0])
gate('zorawar_gate', 'Zorawar Singh Gate', 'ज़ोरावर सिंह गेट', (657.3, 1357), 75, 36, 12, 18, ['Zorawar Singh Gate parkote ka uttari darwaza hai, ise Dhruv Pol bhi kehte the.', 'Yahan se seedha raasta Jal Mahal aur Amber ki taraf jaata hai.'], lanes=[0])
# ---- 3
cp = AREA['City Palace']; o = ctr(cp); put('city_palace', 'City Palace', 'सिटी पैलेस', o, [210, 220, 34], ['City Palace ko Sawai Jai Singh II ne 1727 ke baad sheher ke saath banwana shuru kiya.', 'Saat manzil ka Chandra Mahal iska sabse ooncha hissa hai, aur shahi parivaar aaj bhi yahan rehta hai.', 'Diwan-i-Khas mein chaandi ke do bahut bade ghade hain, jinke naam Guinness record hai.'], join([cp], .5), -14, dict(site=cp), take=cp.buffer(1), R=150)
jm = AREA['Jantar Mantar']; o = ctr(jm); put('jantar_mantar', 'Jantar Mantar', 'जंतर मंतर', o, [150, 110, 27], ['Jantar Mantar Sawai Jai Singh II ki vedhshala hai, aur UNESCO World Heritage Site hai.', 'Samrat Yantra 27 metre ooncha hai: duniya ki sabse badi patthar ki dhoop-ghadi, jo lagbhag 2 second tak sahi samay batati hai.'], join([jm], .5), 0, dict(site=jm, ram=named('Ram Yantra')), take=jm, R=100)
o = pt(26.9237, 75.8206); put('isarlat', 'Isarlat (Sargasuli)', 'ईसरलाट (सरगासूली)', o, [13, 13, 43], ['Isarlat ko Sargasuli bhi kehte hain, yaani swarg ko chhoone wali minar.', 'Maharaja Ishwari Singh ne ise 1749 mein apni jeet ki yaad mein banwaya.'], join([rect(o, 15, 15, -14)]), -14)
g = under(np.array([-279, 685.])); put('govind_dev_ji', 'Govind Dev Ji Mandir', 'गोविंद देव जी मंदिर', ctr(g), [46, 48, 12], ['Govind Dev Ji Jaipur ke sabse pyare mandiron mein se ek hai; yahan Shri Krishna ki murti Vrindavan se laayi gayi thi.', 'Din mein saat baar jhanki khulti hai aur hazaron log darshan karne aate hain.'], join([g], .5), -14, dict(site=g))
# ---- 4
g = named('Amber Fort')[0]; o = ctr(g); put('amber_fort', 'Amber Fort (Amer)', 'आमेर का किला', o, [350, 330, 40], ['Amber Fort Raja Man Singh ne 1592 mein banwana shuru kiya; Jaipur se pehle yahi rajdhani thi.', 'Sheesh Mahal mein hazaron chhote sheeshe lage hain: ek diye ki roshni se poora kamra taaron jaisa chamakta hai.', 'Yeh qila UNESCO World Heritage Site hai.'], join([g, *named('Bhairav Gate')], .5), 60, dict(site=g), take=g.buffer(2), R=240)
g = named('Nahargah Fort')[0]; put('nahargarh', 'Nahargarh Fort', 'नाहरगढ़ किला', ctr(g), [95, 125, 16], ['Nahargarh 1734 mein bana, sheher ki raksha ke liye; yahan se poora Jaipur dikhta hai.', 'Madhavendra Bhawan mein raaniyon ke liye ek jaise suite hain, jo galiyare se jude hain.'], join([g], .5), 49, dict(site=g), R=120)
o = pt(26.9850, 75.8455); reg = box(o[0] - 260, o[1] - 600, o[0] + 240, o[1] + 520); W = walls(reg); hull = Polygon([(1850 + x, 6900 + y) for x, y in [(-215, -540), (-130, -580), (-50, -480), (40, -345), (65, -200), (85, -100), (135, 60), (130, 160), (60, 155), (-10, 50), (-60, -60), (-140, -150), (-205, -250), (-190, -400)]])
put('jaigarh', 'Jaigarh Fort', 'जयगढ़ किला', o, [450, 1100, 32], ['Jaigarh Amber ki raksha ke liye pahadi par bana; Amber se yahan tak ek chhupa raasta bhi hai.', 'Jaivana top yahin 1720 mein bani: pahiyon par chalne wali duniya ki sabse badi topon mein se ek.'], join([hull], 0), 70, dict(walls=reg, hull=hull), take=hull, R=600)
g = named('Birla Mandir')[0]; put('birla_mandir', 'Birla Mandir', 'बिड़ला मंदिर', ctr(g), [72, 37, 30], ['Birla Mandir safed sangmarmar ka bana hai aur Lakshmi-Narayan ko samarpit hai.', 'Yeh 1988 mein Birla parivaar ne Moti Dungri pahadi ke neeche banwaya.'], join([g]), -14, dict(site=g))
g = named('Patrika Gate')[0]; put('patrika_gate', 'Patrika Gate', 'पत्रिका गेट', ctr(g), [41, 13, 23], ['Patrika Gate Jawahar Circle par hai aur 2016 mein bana.', 'Iski rangeen deewaron par Rajasthan ke alag-alag ilaakon ki kahaniyan paint ki hui hain.'], join([g]), -12, dict(site=g))
o = np.array([-2105., -1668.8]); put('statue_circle', 'Statue Circle', 'स्टैच्यू सर्किल', o, [92, 92, 13], ['Yahan Jaipur ke sansthapak Sawai Jai Singh II ki safed sangmarmar ki murti hai.', 'Shaam ko log yahan coffee aur thandi hawa ke liye aate hain.'], Polygon(Point(o).buffer(50, 8)), -14)
g = named('Rajmandir Cinemas')[0] if named('Rajmandir Cinemas') else under(pt(26.91543, 75.81008)); put('raj_mandir', 'Raj Mandir Cinema', 'राज मंदिर सिनेमा', ctr(g), [62, 45, 17], ['Raj Mandir 1976 mein khula aur Asia ke sabse sundar cinema hallon mein gina jaata hai.', 'Iski deewar meringue cake jaisi lagti hai, aur saamne ke nau sitare navratna ke liye hain.'], join([g]), -24, dict(site=g))
g = named('World Trade Park')[0]; put('world_trade_park', 'World Trade Park', 'वर्ल्ड ट्रेड पार्क', ctr(g), [39, 106, 46], ['World Trade Park 2012 mein khula, Jaipur ka sabse mashhoor mall.', 'Iske do hisse ek pul se jude hain, jo sadak ke upar bana hai.'], join([g]), -13, dict(site=g))
g = AREA['Royal Gaitor']; put('royal_gaitor', 'Royal Gaitor', 'रॉयल गैटोर', ctr(g), [58, 55, 15], ['Gaitor mein Jaipur ke rajaon ki chhatriyan hain, unki yaad mein bani hui.', 'Sawai Jai Singh II ki chhatri safed sangmarmar ki hai aur uski nakkashi bahut baareek hai.'], join([g], .5), 10, dict(site=g), take=g.buffer(2), R=70)
json.dump(A, open(HERE + '/outlines.json', 'w'), separators=(',', ':')); np.savez_compressed(HERE + '/heights.npz', **HT); json.dump(L, open(ROOT + '/tools/landmarks.json', 'w'), ensure_ascii=False, indent=1)
print(os.path.getsize(HERE + '/outlines.json') // 1024, 'KB')
