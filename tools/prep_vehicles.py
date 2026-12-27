"""blender -b -P tools/prep_vehicles.py -- [name ...]   (--norm DIR: only normalise and render metre-grid views)
Writes assets/vehicles/*.glb + vehicles.json and assets/animals/*.glb from data/objaverse/*.glb.
Blender axes here: +Y front, +X right, +Z up (glTF export turns front into -Z)."""
import bpy, bmesh, sys, os, json, math, re, colorsys
import numpy as np
from mathutils import Vector as V, Matrix
from mathutils.bvhtree import BVHTree
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
SRC = R + '/data/objaverse/'

# yaw: degrees about Z so the front faces +Y; drop: source material/object regex to delete
CARS = {
 'auto':          dict(src='22f4f16b', len=2.65, yaw=180, drop='MiniGun'),
 'erickshaw':     dict(src='99a87f79', len=2.8, yaw=180),
 'hatchback':     dict(src='055ff8a2', len=3.7, yaw=-90),
 'sedan':         dict(src='72f36689', len=4.1, yaw=180),
 'suv':           dict(src='7674a3bd', len=4.3, yaw=180),
 'nano':          dict(src='b40695a1', len=3.1, yaw=-90),
 'van':           dict(src='5c0007c0', len=3.4, yaw=-135, square=True),
 'truck':         dict(src='be4e08a6', len=7.5, yaw=-125, square=True),
 'motorbike':     dict(src='13771fe5', len=2.0, yaw=-90),
 'scooter':       dict(src='77a6c9b3', len=1.8, yaw=90, drop='pidstavka|lambert3'),
 'cyclerickshaw': dict(src='8ffe8bae', len=2.6, yaw=90),
 'bicycle':       dict(src='1795f6e9', len=1.8, yaw=90),
 'bus':           dict(src='1533810c', len=10.0, yaw=90),
}

# ---------------------------------------------------------------- per-vehicle data (coords: normalised, metres)
# w: wheels [(name, y, z, x, radius, half width)]; x = 0 for centred wheels
def quad(yf, yr, z, x, r, hw, zr=None, rr=None, xr=None):
    xr = x if xr is None else xr; zr = z if zr is None else zr; rr = r if rr is None else rr
    return [('Wheel_FL', yf, z, -x, r, hw), ('Wheel_FR', yf, z, x, r, hw), ('Wheel_RL', yr, zr, -xr, rr, hw), ('Wheel_RR', yr, zr, xr, rr, hw)]
def two(yf, yr, z, r, hw): return [('Wheel_F', yf, z, 0, r, hw), ('Wheel_R', yr, z, 0, r, hw)]
def three(yf, zf, rf, yr, zr, rr, x, hw, hwf=None):
    return [('Wheel_F', yf, zf, 0, rf, hwf or hw), ('Wheel_RL', yr, zr, -x, rr, hw), ('Wheel_RR', yr, zr, x, rr, hw)]

def red(h, s, v): return (h < .045 or h > .93) and s > .45 and v > .08
def yellow(h, s, v): return .07 < h < .18 and s > .45 and v > .2

# rules: f(material, h, s, v, centre, normal) -> 'Paint' | 'Glass' | 'HeadLight' | 'TailLight' | '#rrggbb' | None (keep texture)
def r_auto(m, h, s, v, c, n):
    if 'Lights_Win' in m: return 'Glass' if c.z > 1.12 else 'HeadLight' if c.y > .8 else 'TailLight' if c.y < -1 else None
    if red(h, s, v): return 'Paint'
def r_erick(m, h, s, v, c, n):
    if -1.05 < c.y < -.15 and .9 < c.z < 1.38 and abs(c.x) > .38 and abs(n.x) > .6: return 'Paint'   # maker's name
    if yellow(h, s, v): return 'Paint'
    if c.z > 1.6: return '#a82a22'
def r_hatch(m, h, s, v, c, n):
    if 'GLASS' in m: return ('HeadLight' if c.y > 0 else 'TailLight') if abs(c.y) > 1.45 and c.z < 1.0 else 'Glass'
    if 'body' in m and red(h, s, v) and c.y < -1.4: return 'TailLight'
    if 'body' in m and s < .2 and v > .38: return 'Paint'
def r_sedan(m, h, s, v, c, n):
    if m.startswith('paint'): return 'Paint'
    if 'trans' in m: return 'HeadLight' if c.y > 0 else 'TailLight'
    if re.search('glass|window', m, re.I): return 'Glass'
def r_suv(m, h, s, v, c, n):
    if m == 'varnish': return 'Paint'
    if m == 'glass': return ('HeadLight' if c.y > 0 else 'TailLight') if abs(c.y) > 1.6 and c.z < 1.15 else 'Glass'
    if re.search('brakelights|rearlights', m): return 'TailLight'
    if m == 'front_lamps': return 'HeadLight'
def r_nano(m, h, s, v, c, n):
    if m == 'carpaint': return 'Paint'
    if 'Glass' in m: return 'HeadLight' if c.y > 1.2 and c.z < .9 else 'TailLight' if c.y < -1.35 and c.z < 1.0 else 'Glass'
    if m == 'red_glass': return 'TailLight'
    if m == 'chrome_orage': return 'TailLight' if c.y < 0 else 'HeadLight'
    if re.search('lether|sedacky|kuze|leadher|carpet', m): return '#2b2a2e'
    if m == 'wood': return '#141414'
    if .04 < h < .2 and s > .35: return '#9a9da2' if c.z < .5 and abs(c.x) > .55 else '#1c1c1e'
    if (h > .85 or h < .03) and s > .15 and v > .3 and m != 'chrome_red': return 'Paint'
def r_van(m, h, s, v, c, n):
    if m == 'S_Boya': return 'Paint'
    if m == 'Material_326': return 'Glass'
    if m == 'Lights': return 'HeadLight' if c.y > 0 else 'TailLight'
def r_truck(m, h, s, v, c, n):
    if c.y > 2.55 and 1.72 < c.z < 2.38 and abs(c.x) < 1.12 and (abs(n.y) > .7 and c.y > 3.2 or abs(n.x) > .8): return 'Glass'
    if .52 < h < .72 and s > .35 and c.y > 2.3 and c.z > .8: return 'Paint'
def r_moto(m, h, s, v, c, n):
    if m == 'red_paint': return 'Paint'
    if re.search('glass', m): return 'HeadLight'
def r_scoot(m, h, s, v, c, n):
    if yellow(h, s, v): return 'Paint'
def r_cycle(m, h, s, v, c, n):
    if c.y < -.55 and c.z > 1.32: return 'Paint'                       # hood
    if c.y < -.3 and .72 < c.z <= 1.32 and abs(c.x) < .45: return '#a8201c'   # seat and back rest
    if -.05 < c.y < .25 and c.z > .82: return '#151515'                 # saddle
    if c.y < -.3 and c.z > .5: return '#1d4f9a'
    return '#777c82'
def r_bicycle(m, h, s, v, c, n):
    if m in ('frame',): return 'Paint'
CARS = {}
def car(name, src, ln, yaw, kind, paint, rule, w, eye, seats, **kw):
    CARS[name] = dict(src=src, len=ln, yaw=yaw, kind=kind, paint=paint, rule=rule, w=w, eye=eye, seats=seats, **kw)

car('auto', '22f4f16b', 2.65, 180, 'three', '#1d7a3c', r_auto, three(1.11, .21, .21, -.89, .21, .21, .59, .11), (0, .28, 1.36), 4,
    drop='MiniGun', repaint='red', steer_box=((-.35, .5, .9), (.35, .85, 1.12)), lamps=((.33, 1.2, .85), (.5, -1.27, .6)))
car('erickshaw', '99a87f79', 2.8, 180, 'three', '#1f55b0', r_erick, three(1.13, .255, .255, -.51, .18, .18, .38, .09), (0, .28, 1.45), 5,
    steer_box=((-.35, .62, .98), (.35, 1.0, 1.3)), lamps=((0, .94, .93), (.45, -1.33, .55)))
car('hatchback', '055ff8a2', 3.7, -90, 'car', '#c4c8cf', r_hatch, quad(1.06, -1.27, .285, .68, .285, .13), (.34, -.12, 1.13), 5,
    mirror=True, lamps=((.55, 1.8, .66), (.62, -1.76, .8)))
car('sedan', '72f36689', 4.1, 180, 'car', '#8c1f24', r_sedan, quad(1.29, -1.17, .28, .70, .28, .14), (.37, -.2, 1.17), 5, mirror=True, lamps=((.6, 2.0, .65), (.6, -2.0, .8)))
car('suv', '7674a3bd', 4.3, 180, 'car', '#e9e9e6', r_suv, quad(1.21, -1.33, .37, .73, .37, .15), (.40, -.15, 1.36), 5, mirror=True, lamps=((.6, 2.1, .75), (.6, -2.1, .9)))
car('nano', 'b40695a1', 3.1, -90, 'car', '#4f93c4', r_nano, quad(1.06, -1.21, .24, .76, .25, .12), (.32, -.05, 1.28), 4,
    mirror=True, steer_mat='wood', lamps=((.55, 1.4, .68), (.55, -1.45, .8)))
car('van', '5c0007c0', 3.4, -135, 'car', '#e6e6e2', r_van, quad(.94, -.94, .30, .61, .30, .25), (.33, .7, 1.38), 7,
    mirror=True, square=True, post=(2.75, .065), drop='Zemin', cut=[lambda lo, hi, m: hi.z < 12], wipe=((-.25, 1.65, .82), (.4, 1.75, .95)), lamps=((.5, 1.68, .65), (.6, -1.68, .75)))
car('truck', 'be4e08a6', 7.5, -125, 'truck', '#1f55a0', r_truck,
    quad(2.54, -.92, .43, 1.02, .43, .31) + [('Wheel_RL2', -2.05, .43, -1.02, .43, .31), ('Wheel_RR2', -2.05, .43, 1.02, .43, .31)], (.55, 2.95, 2.18), 2,
    square=True, cab=True, lamps=((.8, 3.72, 1.0), (.9, -3.72, .9)))
car('motorbike', '13771fe5', 2.0, -90, 'two', '#a81f1a', r_moto, two(.68, -.68, .32, .32, .11), (0, -.12, 1.38), 2,
    steer_box=((-.4, .2, .86), (.4, .62, 1.12)), lamps=((0, .6, .88), (0, -.86, .62)))
car('scooter', '77a6c9b3', 1.8, 90, 'two', '#2f7f86', r_scoot, two(.68, -.50, .21, .212, .12), (0, -.18, 1.42), 2,
    drop='pidstavka|lambert3', repaint='yellow', steer_box=((-.45, .3, .84), (.45, .65, 1.2)), lamps=((0, .55, .95), (0, -.9, .55)))
car('cyclerickshaw', '8ffe8bae', 2.6, 90, 'cycle', '#1d4f9a', r_cycle, three(.875, .43, .42, -.89, .43, .42, .52, .09, .08), (0, .0, 1.62), 3,
    spoked=True, steer_box=((-.3, .42, .9), (.3, .72, 1.12)), lamps=((0, .7, .82), (.5, -1.25, .7)))
car('bicycle', '1795f6e9', 1.8, 90, 'cycle', '#14532d', r_bicycle, two(.555, -.575, .345, .34, .06), (0, -.2, 1.5), 1,
    spoked=True, steer_box=((-.3, .2, .88), (.3, .55, 1.08)), lamps=((0, .45, .82), (0, -.86, .72)))
car('bus', None, 10.0, 0, 'bus', '#f0f0ea', None, quad(2.7, -2.5, .48, 1.08, .48, .16), (.62, 3.9, 2.1), 40,
    cab=True, lamps=((.9, 5.0, .72), (1.0, -5.0, .9)))

def r_dz(m, h, s, v, c, n):
    """Cars by one author, all with the same way of naming materials."""
    q = m.lower()
    if 'glass_rim' in q: return '#101113'
    if q in ('solar_body', 'dust_body', 'body', 'doorshut'): return 'Paint' if q != 'body' or s > .3 or v < .01 or abs(c.x) > 9 else None
    if 'light_glass' in q or 'headlights' in q:
        if c.y > 0: return 'HeadLight' if v > .5 and s < .35 else None
        return 'TailLight' if red(h, s, v) or 'glass' in q else None
    if 'glass' in q: return 'Glass'
    if 'void' in q: return '#1b1c20'
    if ('tier' in q or q == 'rims') and v > .5: return '#7d8186'
def r_jeep(m, h, s, v, c, n):
    if m == 'Body': return 'Paint' if .05 < h < .2 and s > .5 and v > .15 else None
    return r_dz(m, h, s, v, c, n)
def r_plain(m, h, s, v, c, n):
    return 'Paint' if m in ('body', 'doorshut') else r_dz(m, h, s, v, c, n)
def r_bus(m, h, s, v, c, n):
    if m == 'glass': return 'Glass'
    if m in ('standard', '1616862037160'): return 'Paint'
    if m == 'seat': return '#27477d'
    if m.startswith('material') and .5 < h < .7 and s > .3: return '#9aa0a6'
def r_vino(m, h, s, v, c, n):
    if .45 < h < .58 and s > .3 and v > .2: return 'Paint'
    if 'Lamp' in m or m == 'Glass':
        if red(h, s, v): return 'TailLight'
        if c.y > .3 and abs(c.x) < .1 and .75 < c.z < 1.0 and n.y > .3: return 'HeadLight'
def r_commuter(m, h, s, v, c, n):
    if m == 'glass': return 'HeadLight' if c.z < .97 and c.y > .55 else 'Glass'
    if m == 'luces': return 'TailLight' if c.y < -.6 and abs(c.x) < .1 else '#d8690f'
    if .04 < h < .14 and s > .7 and v > .5: return 'Paint'
def no_marks(px):
    """Paints over the maker's name and signs on the commuter bike (boxes in 480ths, from the top left)."""
    if abs(float(px[-1, 0, 0]) - .19) > .02: return
    H = px.shape[0]; k = H / 480; bg = px[H // 2, 5].copy()
    for x0, y0, x1, y1, white in ((82, 12, 152, 58, 1), (328, 12, 402, 58, 1), (113, 183, 147, 258, 1), (244, 183, 277, 252, 1), (408, 118, 452, 160, 0), (303, 282, 352, 318, 0)):
        ys = slice(H - int(y1 * k), H - int(y0 * k)); xs = slice(int(x0 * k), int(x1 * k)); q = px[ys, xs]
        hit = q[:, :, :3].min(2) > .93 if white else (q[:, :, 0] - q[:, :, 2]) > .25
        for _ in range(3): hit = hit | np.roll(hit, 1, 0) | np.roll(hit, -1, 0) | np.roll(hit, 1, 1) | np.roll(hit, -1, 1)
        q[hit] = bg
PLATES = 'Numberplates|BADGES'
car('sedan', '7fd6e157', 4.4, -90, 'car', '#8c1f24', r_dz, quad(1.434, -1.30, .301, .716, .301, .15), (.36, .06, 1.17), 5, mirror=True, steer_box=((-.62, .3, .7), (-.1, .9, 1.2)), lamps=((.6, 2.1, .65), (.6, -2.1, .85)))
car('suv', '2866efdf', 4.3, -90, 'car', '#e9e9e6', r_dz, quad(1.376, -1.295, .332, .725, .332, .16), (.38, .2, 1.28), 5, mirror=True, steer_box=((-.66, .45, .65), (-.1, 1.05, 1.2)), lamps=((.6, 2.1, .75), (.6, -2.1, .9)))
car('saloon', 'eea27638', 4.5, -90, 'car', '#d8d4c4', r_plain, quad(1.424, -1.171, .269, .691, .269, .14), (.34, .06, 1.09), 5, mirror=True, steer_box=((-.64, .35, .6), (-.08, .95, 1.1)), lamps=((.55, 2.1, .6), (.55, -2.1, .65)))
car('jeep', '22732575', 4.0, -90, 'car', '#3f4a2c', r_jeep, quad(1.384, -1.281, .335, .606, .335, .18), (.32, -.5, 1.43), 7, mirror=True, drop=PLATES, lamps=((.38, 1.7, .92), (.6, -1.95, .7)))
car('pickup', 'ca196284', 4.7, -90, 'car', '#e6e6e2', r_plain, quad(1.534, -1.296, .3145, .688, .3145, .16), (.36, .22, 1.30), 5, mirror=True, steer_box=((-.64, .5, .8), (-.08, 1.15, 1.3)), lamps=((.55, 2.1, .75), (.6, -2.2, .78)))
car('bus', '14fe03d7', 10.5, 90, 'bus', '#f0f0ea', r_bus, quad(2.806, -2.06, .4655, .893, .4655, .24), (.62, 4.1, 2.0), 40, mirror=True, wheel=True, lamps=((.9, 5.2, .8), (1.0, -5.2, .9)))
car('scooter', '2205f4e6', 1.75, 180, 'two', '#2f7f86', r_vino, two(.653, -.578, .2214, .2214, .09), (0, -.08, 1.54), 2, drop='Sticker', steer_box=((-.45, .1, .9), (.45, .6, 1.3)), lamps=((0, .55, .85), (0, -.9, .55)))
car('commuter', '36d04d99', 1.95, 0, 'two', '#a81f1a', r_commuter, two(.676, -.62, .295, .293, .13), (0, .03, 1.53), 2, clean=no_marks, steer_box=((-.48, .2, .9), (.48, .62, 1.3)), lamps=((0, .7, .88), (0, -.9, .68)))

def upright(o):
    """The superbike was modelled leaning on its stand with the bars turned: put it straight."""
    me = o.data; me.transform(Matrix.Rotation(math.radians(-5.5), 4, 'Y')); names = [m.name for m in me.materials]
    fr = {v for p in me.polygons if names[p.material_index].endswith(('9SG', '12SG')) for v in p.vertices}; wh = {v for p in me.polygons if names[p.material_index].endswith('9SG') for v in p.vertices}
    c = sum((me.vertices[v].co for v in wh), V()) / len(wh); M = Matrix.Translation(c) @ Matrix.Rotation(math.radians(-12), 4, V((0, math.sin(math.radians(24)), math.cos(math.radians(24))))) @ Matrix.Translation(-c)
    for v in fr: me.vertices[v].co = M @ me.vertices[v].co
    re_ = [me.vertices[v].co.x for p in me.polygons if names[p.material_index].endswith('10SG') for v in p.vertices]; me.transform(Matrix.Translation((-(max(re_) + min(re_)) / 2, 0, 0)))
def r_super(m, h, s, v, c, n):
    if m.endswith('8SG'): return 'Paint'
    if m.endswith('7SG'): return 'Paint' if c.y > -.02 and c.z > .7 or c.y < -.3 and c.z > .72 else '#101216' if v > .35 else None
    if m.endswith('11SG') and v > .4 and c.y < 0: return 'Paint' if c.z > .72 else '#101216'
    if m.endswith('6SG'):
        if .25 < h < .6 and s > .15 and v > .45 and c.y > .55 and .55 < c.z < .8: return 'HeadLight'
        if c.z > .86 and c.y > .5: return '#0a0c10'
        return 'Paint' if c.z > .42 or c.y < .4 and c.z > .2 else None
def r_sport(m, h, s, v, c, n):
    if m == 'Fairing_Material': return 'Paint'
    if m == 'Glass_Material': return 'Glass'
    if m == 'Lights_Material': return 'HeadLight'
    if m == 'Rim_Material': return '#191a1d'
    if 'Exhaust' in m: return '#8b8f94'
car('superbike', '158b48d5', 2.05, 180, 'two', '#0f2f8c', r_super, two(.745, -.71, .285, .30, .15), (0, .16, 1.36), 2, budget=46000, before=upright, wipe=((-.4, -.12, -.03), (.4, .12, .24)), steer_box=((-.42, .3, .72), (.42, .72, 1.03)), lamps=((0, .8, .75), (0, -.72, .93)))
car('sportbike', '48490fdc', 2.05, 0, 'two', '#b3140f', r_sport, two(.72, -.72, .30, .30, .14), (0, .12, 1.36), 2, budget=40000, drop='Chain', steer_box=((-.42, .3, .8), (.42, .6, 1.0)), lamps=((0, .8, .75), (0, -.95, .89)))

def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)

def select(objs, active=None):
    bpy.ops.object.select_all(action='DESELECT')
    for o in objs: o.select_set(True)
    bpy.context.view_layer.objects.active = active or objs[0]

def coords(me):
    a = np.empty(len(me.vertices) * 3, np.float32); me.vertices.foreach_get('co', a); return a.reshape(-1, 3)

def bounds(me):
    c = coords(me); return V(c.min(0).tolist()), V(c.max(0).tolist())

def load(cfg):
    """All source meshes as one object with world transforms applied."""
    reset()
    bpy.ops.import_scene.gltf(filepath=SRC + cfg['src'] + '.glb')
    bpy.context.view_layer.update()
    ms = [o for o in bpy.context.scene.objects if o.type == 'MESH' and not o.name.startswith('Icosphere')]
    keep = []
    for o in ms:
        names = o.name + ' ' + ' '.join(m.name for m in o.data.materials if m)
        if cfg.get('drop') and re.search(cfg['drop'], names): continue
        me = o.data.copy(); me.transform(o.matrix_world)
        if o.matrix_world.determinant() < 0: me.flip_normals()
        st = me.attributes.get('steer') or me.attributes.new('steer', 'INT', 'FACE')
        if re.search('steer_wheel|driving_wheel|Steering_wheel', o.name) or (cfg.get('steer_mat') and re.search(cfg['steer_mat'], names)):
            st.data.foreach_set('value', [1] * len(me.polygons))
        for i, u in enumerate(me.uv_layers):
            if i == 0: u.name = 'UVMap'
        n = bpy.data.objects.new(o.name + '_w', me); bpy.context.scene.collection.objects.link(n); keep.append(n)
    for o in list(bpy.context.scene.objects):
        if o not in keep: bpy.data.objects.remove(o)
    select(keep); bpy.ops.object.join()
    o = bpy.context.view_layer.objects.active
    lo, hi = bounds(o.data); size = max(hi - lo)
    bm = bmesh.new(); bm.from_mesh(o.data)
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=size * 2e-5)
    bm.to_mesh(o.data); bm.free()
    return o

def normalise(o, cfg):
    me = o.data
    if cfg.get('before'): cfg['before'](o)
    me.transform(Matrix.Rotation(math.radians(cfg['yaw']), 4, 'Z'))
    for test in cfg.get('cut', []): cut_parts(me, test)
    if cfg.get('square'):   # refine heading: smallest XY bounding box
        c = coords(me)[:, :2]
        def area(a):
            t = math.radians(a); p = c @ np.array([[math.cos(t), math.sin(t)], [-math.sin(t), math.cos(t)]]); return np.ptp(p[:, 0]) * np.ptp(p[:, 1])
        a = min(np.arange(-20, 20.1, .25), key=area)
        me.transform(Matrix.Rotation(math.radians(float(a)), 4, 'Z'))
    if cfg.get('post'): me.transform(Matrix.Rotation(math.radians(cfg['post'][0]), 4, 'Z'))
    lo, hi = bounds(me); s = cfg['len'] / (hi.y - lo.y)
    me.transform(Matrix.Scale(s, 4) @ Matrix.Translation((0 if cfg.get('before') else -(lo.x + hi.x) / 2, -(lo.y + hi.y) / 2, -lo.z)))
    if cfg.get('post'): me.transform(Matrix.Translation((cfg['post'][1], 0, 0)))

def parts(bm):
    """Connected pieces as lists of faces."""
    seen = set()
    for f in bm.faces:
        if f in seen: continue
        seen.add(f); stack = [f]; grp = []
        while stack:
            g = stack.pop(); grp.append(g)
            for v in g.verts:
                for h in v.link_faces:
                    if h not in seen: seen.add(h); stack.append(h)
        yield grp

def cut_parts(me, test):
    bm = bmesh.new(); bm.from_mesh(me)
    mats = [m.name if m else '' for m in me.materials]
    dead = []
    for p in parts(bm):
        vs = {v for f in p for v in f.verts}
        lo = V([min(v.co[i] for v in vs) for i in range(3)]); hi = V([max(v.co[i] for v in vs) for i in range(3)])
        if test(lo, hi, mats[p[0].material_index]): dead += p
    bmesh.ops.delete(bm, geom=dead, context='FACES'); bm.to_mesh(me); bm.free()

def gridviews(o, name, out):
    """side (from +X, front to the right), front (from +Y) and top (front up), 0.25 m grid lines."""
    sc = bpy.context.scene; sc.render.engine = 'BLENDER_WORKBENCH'
    sh = sc.display.shading; sh.light = 'STUDIO'; sh.color_type = 'TEXTURE'
    cam = bpy.data.objects.new('c', bpy.data.cameras.new('c')); sc.collection.objects.link(cam); sc.camera = cam
    cam.data.type = 'ORTHO'
    lo, hi = bounds(o.data)
    L = math.ceil(max(hi - lo) * 2 + .5) / 2
    cam.data.ortho_scale = L; cam.data.clip_end = 100
    sc.render.resolution_x = sc.render.resolution_y = 800
    for view, loc, rot in (('side', (30, 0, L/2-.25), (math.pi/2, 0, math.pi/2)), ('front', (0, 30, L/2-.25), (math.pi/2, 0, math.pi)), ('top', (0, 0, 30), (0, 0, 0))):
        cam.location = loc; cam.rotation_euler = rot
        sc.render.filepath = f'{out}/{name}_{view}.png'; bpy.ops.render.render(write_still=True)
    print('GRID', name, 'L', L, 'bbox', [round(v, 2) for v in lo], [round(v, 2) for v in hi])

# ---------------------------------------------------------------- materials
def lin(x): return x / 12.92 if x <= .04045 else ((x + .055) / 1.055) ** 2.4
def rgb(hexs): return tuple(int(hexs[i:i+2], 16) / 255 for i in (1, 3, 5))

def mat(name, hexs='#888888', rough=.6, metal=0.0, alpha=1.0, image=None, emit=0.0):
    m = bpy.data.materials.new(name); m.use_nodes = True; m.use_backface_culling = False
    b = m.node_tree.nodes['Principled BSDF']
    c = [lin(x) for x in rgb(hexs)] + [1]
    b.inputs['Base Color'].default_value = c; b.inputs['Roughness'].default_value = rough; b.inputs['Metallic'].default_value = metal
    if alpha < 1: b.inputs['Alpha'].default_value = alpha; m.surface_render_method = 'BLENDED'
    if emit: b.inputs['Emission Color'].default_value = c; b.inputs['Emission Strength'].default_value = emit
    if image:
        t = m.node_tree.nodes.new('ShaderNodeTexImage'); t.image = image; m.node_tree.links.new(t.outputs['Color'], b.inputs['Base Color'])
    m.diffuse_color = c[:3] + [alpha]
    return m

def source_look(m):
    """(pixels HxWx4 or None, flat sRGB colour) of a source material."""
    if not m or not m.use_nodes: return None, (.5, .5, .5)
    b = next((n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED'), None)
    if not b: return None, (.5, .5, .5)
    inp = b.inputs['Base Color']
    todo = [l.from_node for l in inp.links]
    while todo:
        n = todo.pop(0)
        if n.type == 'TEX_IMAGE' and n.image and n.image.size[0]:
            w, h = n.image.size; a = np.empty(w * h * 4, np.float32); n.image.pixels.foreach_get(a)
            return a.reshape(h, w, 4), None
        todo += [l.from_node for i in n.inputs for l in i.links]
    c = inp.default_value
    return None, tuple(1.055 * max(x, 0) ** (1 / 2.4) - .055 if x > .0031308 else 12.92 * x for x in c[:3])

def resize(a, n):
    h, w = a.shape[:2]
    if w > n * 1 and h > n:   # box filter
        k = max(1, min(w, h) // n)
        a = a[:h//k*k, :w//k*k].reshape(h//k, k, w//k, k, 4).mean((1, 3))
    h, w = a.shape[:2]
    return a[(np.arange(n) * h // n)][:, (np.arange(n) * w // n)]

SAMPLES = [(a/6, b/6, (6-a-b)/6) for a in range(1, 6) for b in range(1, 6 - a + 1) if a + b <= 5]
SPECIAL = ('Paint', 'Glass', 'HeadLight', 'TailLight')
EXTRA = ['#161618', '#8d9298', '#f2b705', '#3a2f55', '#1d4f9a']   # Trim, Metal, Roof, Seat: added geometry
EXTRA_NAMES = ['Trim', 'Metal', 'Roof', 'Seat', 'Stripe']

def fold_extras(o, atlas, keys):
    me = o.data; g = max(1, math.ceil(math.sqrt(len(keys)))); T = 1024 // g
    if atlas.name not in me.materials: me.materials.append(atlas)
    ai = me.materials.find(atlas.name); uv = me.uv_layers.get('UVMap') or me.uv_layers.new(name='UVMap')
    for p in me.polygons:
        n = me.materials[p.material_index].name.split('.')[0]
        if n in EXTRA_NAMES:
            y, x = divmod(keys.index(EXTRA[EXTRA_NAMES.index(n)]), g)
            for l in p.loop_indices: uv.data[l].uv = ((x + .5) * T / 1024, (y + .5) * T / 1024)
            p.material_index = ai

def rematerial(o, cfg, name):
    """Sorts faces into Paint/Glass/lights and packs everything else into one atlas material."""
    me = o.data; src = list(me.materials); look = [source_look(m) for m in src]
    if cfg.get('clean'): [cfg['clean'](q[0]) for q in look if q[0] is not None]
    bm = bmesh.new(); bm.from_mesh(me)
    bm.normal_update()
    uvl = bm.loops.layers.uv.get('UVMap') or bm.loops.layers.uv.new('UVMap')
    keys = []; face_key = []
    keys += EXTRA
    for f in bm.faces:
        i = f.material_index; px, flat = look[i] if look else (None, (.5, .5, .5))
        uv = [l[uvl].uv.copy() for l in f.loops]
        m = src[i].name if src and src[i] else ''; c = f.calc_center_median()
        votes = []
        for wts in SAMPLES if px is not None else SAMPLES[:1]:
            if px is not None:
                u = sum((x * w for x, w in zip((uv[0], uv[len(uv)//2 if len(uv) > 3 else 1], uv[-1]), wts)), V((0, 0)))
                col = px[int((u.y % 1) * (px.shape[0] - 1)), int((u.x % 1) * (px.shape[1] - 1)), :3]
            else: col = flat
            votes.append(cfg['rule'](m, *colorsys.rgb_to_hsv(*[float(x) for x in col]), c, f.normal))
        r = max(set(votes), key=lambda q: (votes.count(q), str(q)))
        if r in SPECIAL: k = r
        elif r: k = r
        elif px is None: k = '#%02x%02x%02x' % tuple(int(max(0, min(1, x)) * 255) for x in flat)
        else: k = i
        face_key.append(k)
        if k not in SPECIAL and k not in keys: keys.append(k)
    g = max(1, math.ceil(math.sqrt(len(keys)))); T = 1024 // g
    atlas = np.ones((1024, 1024, 4), np.float32)
    for n, k in enumerate(keys):
        y, x = divmod(n, g)
        tile = resize(look[k][0], T).copy() if isinstance(k, int) else np.array(rgb(k) + (1,), np.float32)
        if isinstance(k, int) and cfg.get('repaint'):   # paint left on faces that stayed textured
            c = tile[:, :, :3]; mx = c.max(2); sat = (mx - c.min(2)) / np.maximum(mx, 1e-4)
            r_, g_, b_ = c[:, :, 0], c[:, :, 1], c[:, :, 2]
            sel = (sat > .45) & (r_ == mx) & (mx > .08) & (g_ < r_ * (.3 if cfg['repaint'] == 'red' else .9))
            if cfg['repaint'] == 'yellow': sel &= g_ > r_ * .45
            tile[sel, :3] = np.outer(np.clip(mx[sel] * 1.3, 0, 1), np.array(rgb(cfg['paint']), np.float32))
        atlas[y*T:(y+1)*T, x*T:(x+1)*T] = tile
    atlas[:, :, 3] = 1
    img = bpy.data.images.new(name + '_atlas', 1024, 1024, alpha=False); img.pixels.foreach_set(atlas.ravel()); img.pack()
    img.file_format = 'JPEG'
    new = [mat('Paint', cfg['paint'], .35, .1), mat('Glass', '#0d1418', .08, 0, .35), mat('HeadLight', '#f4f1dc', .2, emit=.3),
           mat('TailLight', '#c0100c', .3, emit=.25), mat('Atlas', image=img, rough=.6)]
    for f, k in zip(bm.faces, face_key):
        if k in SPECIAL: f.material_index = SPECIAL.index(k); continue
        f.material_index = 4; y, x = divmod(keys.index(k), g)
        uv = [l[uvl].uv.copy() for l in f.loops]
        if isinstance(k, int):
            base = V((math.floor(min(u.x for u in uv) + .001), math.floor(min(u.y for u in uv) + .001)))
            for l, u in zip(f.loops, uv):
                u = u - base; u = V((min(max(u.x, 0), 1), min(max(u.y, 0), 1)))
                l[uvl].uv = ((x + (2 + u.x * (T - 4)) / T) * T / 1024, (y + (2 + u.y * (T - 4)) / T) * T / 1024)
        else:
            for l in f.loops: l[uvl].uv = ((x + .5) * T / 1024, (y + .5) * T / 1024)
    me.materials.clear()
    for m in new: me.materials.append(m)
    bm.to_mesh(me); bm.free()
    for u in [u for u in me.uv_layers if u.name != 'UVMap']: me.uv_layers.remove(u)
    while me.color_attributes: me.color_attributes.remove(me.color_attributes[0])
    return new, keys

# ---------------------------------------------------------------- added geometry
def obj_from(bm, name, mats):
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    for m in mats: me.materials.append(m)
    o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o); return o

class Build:
    """Small mesh builder; colours go into extra flat materials taken from `pal`."""
    def __init__(s, pal): s.bm = bmesh.new(); s.pal = pal
    def face(s, pts, m):
        f = s.bm.faces.new([s.bm.verts.new(p) for p in pts]); f.material_index = m; return f
    def box(s, c, d, m, rot=None):
        r = bmesh.ops.create_cube(s.bm, size=1)['verts']
        M = Matrix.Translation(c) @ (rot or Matrix()) @ Matrix.Diagonal((*d, 1))
        bmesh.ops.transform(s.bm, matrix=M, verts=r)
        for f in {f for v in r for f in v.link_faces}: f.material_index = m
    def tube(s, a, b, r, m, n=6):
        a, b = V(a), V(b); d = b - a; q = d.to_track_quat('Z', 'Y')
        ring = [q @ V((math.cos(i*2*math.pi/n)*r, math.sin(i*2*math.pi/n)*r, 0)) for i in range(n)]
        for i in range(n): s.face([a+ring[i], a+ring[(i+1)%n], b+ring[(i+1)%n], b+ring[i]], m)
    def torus(s, R, r, m, n=28, k=8):
        for i in range(n):
            P = []
            for a in (i, i + 1):
                t = a*2*math.pi/n
                P.append([V((r*math.sin(j*2*math.pi/k), (R+r*math.cos(j*2*math.pi/k))*math.cos(t), (R+r*math.cos(j*2*math.pi/k))*math.sin(t))) for j in range(k)])
            for j in range(k): s.face([P[0][j], P[1][j], P[1][(j+1)%k], P[0][(j+1)%k]], m)
    def done(s, name): return obj_from(s.bm, name, s.pal)

def spoked_wheel(name, r, hw, pal):
    b = Build(pal); t = min(hw * .55, .032)
    b.torus(r - t, t, 0); b.torus(r - 2*t - .006, .011, 1, 28, 4)
    b.tube((-.06, 0, 0), (.06, 0, 0), .03, 1, 8)
    for i in range(20):
        a = i*2*math.pi/20; x = .045 if i % 2 else -.045
        b.tube((x, 0, 0), (0, math.cos(a)*(r-2*t), math.sin(a)*(r-2*t)), .0035, 1, 3)
    return b.done(name)

def canopy(pal):
    """Closed soft top for the auto-rickshaw: yellow roof, black back and rear sides."""
    b = Build(pal)   # 0 yellow, 1 black
    prof = [(.80, 1.66), (.62, 1.73), (.0, 1.77), (-.7, 1.76), (-1.02, 1.68), (-1.17, 1.45), (-1.23, 1.10), (-1.24, .76)]
    xs = [(-.62, -.10), (-.56, -.025), (-.3, .012), (0, .025), (.3, .012), (.56, -.025), (.62, -.10)]
    for (y0, z0), (y1, z1) in zip(prof, prof[1:]):
        top = z1 > 1.6 and y1 > -1.1
        for (x0, d0), (x1, d1) in zip(xs, xs[1:]):
            b.face([(x0, y0, z0+d0), (x1, y0, z0+d1), (x1, y1, z1+d1), (x0, y1, z1+d0)], 0 if top else 1)
    for x in (-.62, .62):
        b.face([(x, -1.24, .76), (x, -.62, .76), (x, -.62, 1.665), (x, -1.02, 1.58), (x, -1.17, 1.35), (x, -1.23, 1.0)], 1)   # rear quarter
        b.face([(x, .8, 1.56), (x, .8, 1.49), (x, -.62, 1.58), (x, -.62, 1.665)], 0)                                           # valance
        b.tube((x, -.62, .76), (x, -.62, 1.62), .022, 1); b.tube((x*.94, .72, 1.05), (x, .8, 1.58), .022, 1)
    return b.done('Canopy')

def city_bus(pal):
    """Plain Indian city bus: white body, blue waist band, door on the left (kerb side)."""
    b = Build(pal)   # 0 paint, 1 glass, 2 blue, 3 black, 4 steel
    W = 1.25
    def arch(y, n=10, r=.58): return [(y - r*math.cos(i*math.pi/n), .48 + r*math.sin(i*math.pi/n)) for i in range(n + 1)]
    def side(x, y0, y1, z0, z1, m): b.face([(x, y0, z0), (x, y1, z0), (x, y1, z1), (x, y0, z1)], m)
    for x in (-W, W):
        low = [(-4.95, .42), (-3.08, .42)] + arch(-2.5) + [(-1.92, .42), (2.12, .42)] + arch(2.7) + [(3.28, .42), (4.95, .42)]
        end = 3.55 if x < 0 else 4.95
        low = [q for q in low if q[0] <= end] + ([(end, .42)] if x < 0 else [])
        for (y0, z0), (y1, z1) in zip(low, low[1:]):
            b.face([(x, y0, z0), (x, y1, z1), (x, y1, 1.12), (x, y0, 1.12)], 0)
        side(x, -5, end, 1.12, 1.34, 2); side(x, -5, end, 1.34, 1.45, 0); side(x, -5, 5, 2.55, 2.95, 0)
        side(x, -5, -4.75, 1.45, 2.55, 0)
        y = -4.75
        while y < end - .2:
            y2 = min(y + 1.12, end); side(x, y, y2 - .1, 1.45, 2.55, 1); side(x, y2 - .1, y2, 1.45, 2.55, 0); y = y2
        side(x, -5, -4.95, .5, 1.45, 0)
    # door: two glazed leaves with dark frame
    for y0, y1 in ((3.62, 4.25), (4.27, 4.9)):
        side(-W, y0, y1, .75, 2.5, 1)
        for yy in (y0, y1): b.box((-W, yy, 1.5), (.04, .07, 2.05), 3)
    side(-W, 3.55, 4.95, .42, .75, 3); side(-W, 3.55, 4.95, 2.5, 2.55, 3)
    for y in (-5.0, 5.0):   # front and rear
        def q(z0, z1, m, w0=W, w1=W): b.face([(-w0, y, z0), (w0, y, z0), (w1, y, z1), (-w1, y, z1)], m)
        q(.42, 1.12, 0); q(1.12, 1.34, 2)
        if y > 0: q(1.34, 2.55, 1); q(2.55, 2.95, 3)
        else: q(1.34, 1.75, 0); q(1.75, 2.5, 1); q(2.5, 2.95, 0)
        b.box((0, y, .5), (2.54, .14, .2), 3)
        for x in (-W + .04, W - .04): b.box((x, y - math.copysign(.02, y), 1.95), (.09, .06, 1.25 if y > 0 else 1.0), 0)
    b.box((0, 5.01, .85), (.9, .03, .28), 3); b.box((0, 5.02, 1.93), (.05, .03, 1.2), 3)
    xs = [(-W, 2.95), (-1.1, 3.07), (-.6, 3.12), (.6, 3.12), (1.1, 3.07), (W, 2.95)]
    for (x0, z0), (x1, z1) in zip(xs, xs[1:]): b.face([(x0, -5, z0), (x1, -5, z1), (x1, 5, z1), (x0, 5, z0)], 0)
    for y in (-5, 5): b.face([(x, y, z) for x, z in xs], 0)
    for x in (-1.45, 1.45):   # mirrors
        b.tube((x*.86, 4.9, 2.4), (x, 5.12, 2.3), .025, 3); b.box((x, 5.12, 2.05), (.16, .08, .45), 3)
    return b.done('Bus')

def cab_inside(name, pal):
    """Floor, dashboard, seats and steering wheel where the source has no interior."""
    b = Build(pal)   # 0 dark, 1 seat
    if name == 'bus':
        b.box((0, -.1, .85), (2.2, 9.4, .08), 0); b.box((0, 4.55, 1.3), (2.2, .35, .5), 0)
        b.box((.62, 3.75, 1.3), (.5, .5, .12), 1); b.box((.62, 3.5, 1.65), (.5, .1, .7), 1)
        for i in range(8):
            y = 2.4 - i * .85
            for x in (-.68, .68):
                b.box((x, y, 1.3), (.85, .45, .1), 1); b.box((x, y - .22, 1.62), (.85, .08, .65), 1)
    else:
        b.box((0, 2.95, 1.35), (2.05, 1.2, .08), 0); b.box((0, 3.45, 1.62), (2.0, .25, .25), 0)
        b.box((0, 2.42, 2.0), (2.05, .06, 1.2), 0)
        for x in (-.55, .55): b.box((x, 2.75, 1.58), (.6, .55, .18), 1); b.box((x, 2.52, 1.95), (.6, .12, .65), 1)
    return b.done('Inside')

def wheel_of_car(name, x, y, z, pal):
    b = Build(pal)
    b.torus(.17, .022, 0, 24, 6)
    b.tube((-.02, 0, 0), (.02, 0, 0), .045, 0, 10)
    for a in (math.pi/2 + 2.094, math.pi/2 - 2.094, -math.pi/2): b.tube((0, 0, 0), (0, math.cos(a)*.17, math.sin(a)*.17), .012, 0)
    o = b.done('Steer')
    o.data.transform(Matrix.Rotation(math.radians(90), 4, 'Z'))   # ring now faces the driver (+-Y)
    o.data.transform(Matrix.Translation((x, y, z)) @ Matrix.Rotation(math.radians(30), 4, 'X'))
    return o

# ---------------------------------------------------------------- vehicle
def tris(o): o.data.calc_loop_triangles(); return len(o.data.loop_triangles)

def take(o, name, test):
    """Moves the connected parts that satisfy test(verts) into a new object."""
    bm = bmesh.new(); bm.from_mesh(o.data); bm.faces.ensure_lookup_table()
    sel = []
    for p in parts(bm):
        if test(p, {v for f in p for v in f.verts}): sel += [f.index for f in p]
    bm.free()
    if not sel: return None
    keep = set(sel)
    def half(keep_sel):
        b = bmesh.new(); b.from_mesh(o.data)
        bmesh.ops.delete(b, geom=[f for f in b.faces if (f.index in keep) != keep_sel], context='FACES')
        return b
    bm = half(True); n = obj_from(bm, name, list(o.data.materials))
    bm = half(False); bm.to_mesh(o.data); bm.free()
    return n

def decimate(o, ratio):
    m = o.modifiers.new('d', 'DECIMATE'); m.ratio = ratio; m.use_collapse_triangulate = True
    select([o]); bpy.ops.object.modifier_apply(modifier=m.name)

def join(objs, name):
    select(objs); bpy.ops.object.join(); o = bpy.context.view_layer.objects.active; o.name = o.data.name = name; return o

def set_origin(o, c, rot=None):
    M = Matrix.Translation(c) @ (rot.to_matrix().to_4x4() if rot else Matrix())
    o.data.transform(M.inverted()); o.matrix_world = M

def vehicle(name):
    cfg = CARS[name]
    if cfg['src']: o = load(cfg); normalise(o, cfg)
    else: reset(); o = obj_from(bmesh.new(), name, [])
    if cfg.get('wipe'):
        (a, b) = cfg['wipe']
        take_ = take(o, 'junk', lambda p, vs: all(a[i] <= v.co[i] <= b[i] for v in vs for i in range(3)))
        if take_: bpy.data.objects.remove(take_)
    if name == 'auto':   # gun frame on the roof
        junk = take(o, 'junk', lambda p, vs: max(v.co.z for v in vs) > 1.12 and min(v.co.y for v in vs) < .55)
        if junk: bpy.data.objects.remove(junk)
    mats, keys = rematerial(o, cfg, name)
    paint, glass, head, tail, atlas = mats
    black = mat('Trim', '#161618', .7); steel = mat('Metal', '#8d9298', .35, .8)

    # wheels
    wheels = []
    for wn, y, z, x, r, hw in cfg['w']:
        def inside(p, vs, y=y, z=z, x=x, r=r, hw=hw):
            return all(math.hypot(v.co.y - y, v.co.z - z) <= r * 1.07 and abs(v.co.x - x) <= hw for v in vs)
        w = take(o, wn, inside)
        if cfg.get('spoked'):
            if w: bpy.data.objects.remove(w)
            w = spoked_wheel(wn, r, hw, [black, steel]); w.data.transform(Matrix.Translation((x, y, z)))
        elif not w or (bounds(w.data)[1] - bounds(w.data)[0]).z < r * 1.6:
            print('WHEELFAIL', name, wn, w and bounds(w.data))
            old = w; b = Build([black, steel]); b.torus(r - hw*.45, hw*.45, 0, 24, 10)
            b.tube((-hw*.45, 0, 0), (hw*.45, 0, 0), r*.55, 1, 16)
            for sx in (-hw*.45, hw*.45):
                b.face([(sx, math.cos(i*math.pi/8)*r*.55, math.sin(i*math.pi/8)*r*.55) for i in range(16)], 1)
            w = b.done(wn); w.data.transform(Matrix.Translation((x, y, z)))
            if old: w = join([w, old], wn)
        wheels.append((w, V((x, y, z)), r))

    # steering wheel / handlebar
    steer = None; axis = None
    st = o.data.attributes.get('steer')
    if st and any(d.value for d in st.data):
        tag = [d.value for d in st.data]
        steer = take(o, 'Steer', lambda p, vs: sum(tag[f.index] for f in p) > len(p) / 2)
    if not steer and cfg.get('steer_box'):
        a, b = cfg['steer_box']
        steer = take(o, 'Steer', lambda p, vs: all(a[i] <= v.co[i] <= b[i] for v in vs for i in range(3)))

    if not steer and name in ('auto', 'erickshaw'):
        b = Build([black]); b.tube((-.28, .66, 1.0), (.28, .66, 1.0), .018, 0); b.tube((0, .66, 1.0), (0, .80, .78), .025, 0)
        steer = b.done('Steer')
    extra = []
    if name == 'auto': extra.append(canopy([mat('Roof', '#f2b705', .55), black]))
    if cfg.get('wheel') and not steer: e = cfg['eye']; steer = wheel_of_car(name, -e[0], e[1] + .5, e[2] - .5, [black])
    if cfg.get('cab'):
        seat = mat('Seat', '#3a2f55', .8)
        extra.append(cab_inside(name, [black, seat]))
        if not steer:
            e = cfg['eye']; steer = wheel_of_car(name, e[0], e[1] + .36, e[2] - .42, [black])
    # lamps wherever the model has no usable lights
    have = {p.material_index for p in o.data.polygons}
    hulls = [BVHTree.FromPolygons([v.co for v in q.data.vertices], [list(p.vertices) for p in q.data.polygons]) for q in [o] + extra]
    b = Build([head, tail])
    for k, (x, y, z) in enumerate(cfg['lamps']):
        if (2 + k) in have: continue
        d = .11 if cfg['kind'] in ('bus', 'truck', 'car') else .06
        for sx in ([x] if not x else [-x, x]):
            way = -1 if k == 0 else 1
            hit = [h[0].y for h in (t.ray_cast(V((sx, -way * 20, z)), V((0, way, 0))) for t in hulls) if h[0]]
            yy = y
            if hit:
                yy = max(hit) if k == 0 else min(hit)
                if abs(yy - y) > .35: yy = y
            if cfg['kind'] in ('two', 'cycle'): b.tube((sx, yy - .02, z), (sx, yy + .02, z), d * .55, k, 10); b.face([(sx + math.cos(i*math.pi/5)*d*.55, yy - way*.02, z + math.sin(i*math.pi/5)*d*.55) for i in range(10)], k)
            else: b.box((sx, yy, z), (d * 1.5, .05, d), k)
    if b.bm.faces: extra.append(b.done('Lamps'))
    else: b.bm.free()
    body = join([o] + extra, 'Body')
    if steer and steer.name != 'Steer': steer.name = steer.data.name = 'Steer'

    # centre between the axles, right-hand drive
    ys = [c.y for _, c, _ in wheels]; off = V((0, -(max(ys) + min(ys)) / 2, 0))
    objs = [body] + [w for w, _, _ in wheels] + ([steer] if steer else [])
    for q in objs: q.data.transform(Matrix.Translation(off))
    if cfg.get('mirror'):
        for q in objs:
            if q in [w for w, _, _ in wheels]: continue
            q.data.transform(Matrix.Scale(-1, 4, (1, 0, 0))); q.data.flip_normals()

    # triangle budget
    budget = cfg['budget'] if cfg.get('budget') else 24500 if cfg['kind'] in ('two', 'cycle') else 29500
    for q in objs:
        lim = (4500 if cfg.get('budget') else 1400) if q.name.startswith('Wheel') else 5000 if cfg.get('budget') and q.name == 'Steer' else 1500 if q.name == 'Steer' else None
        if lim and tris(q) > lim and not cfg.get('spoked'): decimate(q, lim / tris(q))
    rest = sum(tris(q) for q in objs if q is not body)
    for _ in range(3):
        if tris(body) + rest > budget: decimate(body, (budget - rest) / tris(body))

    for q in objs:   # merge materials, drop unused slots
        fold_extras(q, atlas, keys); select([q]); bpy.ops.object.material_slot_remove_unused()
        a = q.data.attributes.get('steer')
        if a: q.data.attributes.remove(a)

    info = dict(wheel_radius=dict(front=cfg['w'][0][4], rear=cfg['w'][-1][4]), wheels={})
    for w, c, r in wheels:
        c = c + off; set_origin(w, c); info['wheels'][w.name] = [round(c.x, 3), round(c.z, 3), round(-c.y, 3)]
    if steer:
        lo, hi = bounds(steer.data); c = (lo + hi) / 2; print('STEER', name, [round(q, 2) for q in c - off], [round(q, 2) for q in hi - lo])
        if cfg['kind'] in ('two', 'three', 'cycle') and name != 'bus':
            up = V((0, -math.sin(math.radians(24)), math.cos(math.radians(24))))
        else:   # normal of the wheel's plane
            p = coords(steer.data); p = p - p.mean(0); up = V(np.linalg.svd(p, full_matrices=False)[2][2].tolist()).normalized()
            if up.y > 0: up.negate()
        set_origin(steer, c, V((0, 0, 1)).rotation_difference(up))
        info['steer_axis'] = [round(up.x, 3), round(up.z, 3), round(-up.y, 3)]
    bpy.context.view_layer.update()
    pts = [q.matrix_world @ v.co for q in objs for v in q.data.vertices]
    ext = [max(p[i] for p in pts) - min(p[i] for p in pts) for i in range(3)]
    e = V(cfg['eye']) + off
    mw = sorted({m.name for q in objs for m in q.data.materials})
    info.update(length=round(ext[1], 3), width=round(ext[0], 3), height=round(max(p.z for p in pts), 3),
                driver_eye=[round(e.x, 3), round(e.z, 3), round(-e.y, 3)], seats=cfg['seats'],
                wheel_count=len(wheels), kind=cfg['kind'], triangles=sum(tris(q) for q in objs), materials=mw, paint=cfg['paint'])
    export(f'{R}/assets/vehicles/{name}.glb')
    print('DONE', name, info['triangles'], len(mw), mw, 'steer', bool(steer))
    return info

def export(path, anim=False):
    bpy.ops.export_scene.gltf(filepath=path, export_format='GLB', export_yup=True, export_animations=anim,
                              export_image_format='AUTO', export_animation_mode='ACTIONS')

# ---------------------------------------------------------------- animals
# size = (axis, metres): 'l' length along the heading, 'h' height. anim = name given to the source's clip.
ANIMALS = {
 'cow':      dict(src='dfa314a5', size=('l', 2.1), yaw=0),
 'elephant': dict(src='4745c4a7', size=('h', 2.6), yaw=180, anim='walk', drop='^Sphere'),
 'peacock':  dict(src='77ebfe2a', size=('l', 1.9), yaw=0),
 'pigeon':   dict(src='5884a0f5', size=('l', .32), yaw=180, anim='fly'),
 'goat':     dict(src='6efcfd71', size=('l', 1.1), yaw=180, anim='idle'),
 'camel':    dict(src='80d042b5', size=('h', 2.3), yaw=90, anim='idle'),
 'dog':      dict(src='39331021', size=('h', .66), yaw=180, drop='chain|plate'),
}

def world_points():
    bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get(); pts = []
    for o in bpy.context.scene.objects:
        if o.type == 'MESH':
            e = o.evaluated_get(dg); m = e.to_mesh(); pts += [e.matrix_world @ v.co for v in m.vertices]; e.to_mesh_clear()
    return pts

def street_cow(o):
    """Indian street cow: pale coat with soft grey, a hump and a dewlap."""
    img = None
    for n in o.data.materials[0].node_tree.nodes:
        if n.type == 'BSDF_PRINCIPLED' and n.inputs['Base Color'].links: img = n.inputs['Base Color'].links[0].from_node.image
    w, h = img.size; a = np.empty(w*h*4, np.float32); img.pixels.foreach_get(a); a = a.reshape(h, w, 4)
    c = a[:, :, :3]; mx = c.max(2); sat = (mx - c.min(2)) / np.maximum(mx, 1e-4)
    coat = ((sat < .3) | (mx < .25))[:, :, None]
    lum = c.mean(2)
    k = 32
    soft = lum[:h//k*k, :w//k*k].reshape(h//k, k, w//k, k).mean((1, 3)).repeat(k, 0).repeat(k, 1)   # blurred markings
    for ax in (0, 1): soft = sum(np.roll(soft, d, ax) for d in range(-24, 25, 4)) / 13
    t = np.clip((soft - .1) / .7, 0, 1)[:, :, None]
    rng = np.random.default_rng(3); noise = rng.random((17, 17)); xs = np.linspace(0, 16, w)
    n2 = np.array([np.interp(xs, np.arange(17), r) for r in noise]); n2 = np.array([np.interp(np.linspace(0, 16, h), np.arange(17), col) for col in n2.T]).T
    tan = np.array((.80, .68, .52)); white = np.array((.90, .87, .80)); grey = np.array((.56, .53, .50))
    pale = tan + (white - tan) * np.clip(n2 * 1.6 - .3, 0, 1)[:, :, None]
    new = (grey + (pale - grey) * t) * (.92 + .16 * np.clip(lum - soft + .5, 0, 1))[:, :, None]
    a[:, :, :3] = np.where(coat, np.clip(new, 0, 1), c)
    out = bpy.data.images.new('cow_coat', w, h, alpha=False); out.pixels.foreach_set(a.ravel()); out.file_format = 'JPEG'; out.pack()
    for n in o.data.materials[0].node_tree.nodes:
        if n.type == 'TEX_IMAGE' and n.image == img: n.image = out
    me = o.data; co = coords(me); H = co[:, 2].max()
    x, y, z = co[:, 0], co[:, 1], co[:, 2]
    hump = .17 * np.exp(-((y - .27) / .17)**2 - (x / .16)**2) * np.clip((z - .72*H) / (.12*H), 0, 1)
    dew = .14 * np.exp(-((y - .58) / .2)**2 - (x / .1)**2) * ((z > .42*H) & (z < .66*H))
    co[:, 2] += hump - dew
    co[:, 0] *= 1 - np.minimum(dew * 4, .5)
    me.vertices.foreach_set('co', co.astype(np.float32).ravel()); me.update()

def animal(name):
    cfg = ANIMALS[name]; reset()
    bpy.ops.import_scene.gltf(filepath=SRC + cfg['src'] + '.glb')
    sc = bpy.context.scene
    full = {o: o.name + ' ' + (o.parent.name if o.parent else '') for o in sc.objects}
    for o, n in full.items():
        if n.startswith('Icosphere') or (o.type == 'MESH' and cfg.get('drop') and re.search(cfg['drop'].lstrip('^'), n)): bpy.data.objects.remove(o)
    skinned = 'anim' in cfg
    if not skinned:   # one mesh, transforms applied
        ms = []
        for o in [o for o in sc.objects if o.type == 'MESH']:
            me = o.data.copy(); me.transform(o.matrix_world)
            n = bpy.data.objects.new(name, me); sc.collection.objects.link(n); ms.append(n)
        for o in list(sc.objects):
            if o not in ms: bpy.data.objects.remove(o)
        if name == 'peacock':
            for q in ms:
                m = q.data.materials[0].name
                if 'plume' in m: continue
                bm = bmesh.new(); bm.from_mesh(q.data); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-4); bm.to_mesh(q.data); bm.free()
                if tris(q) > 10000: decimate(q, .09 if tris(q) > 30000 else .12)
                elif tris(q) > 1000: decimate(q, .5)
        o = join(ms, name)
        if name == 'peacock' and tris(o) > 15000: decimate(o, 14800 / tris(o))
        if name == 'dog':
            o.data.materials.clear(); o.data.materials.append(mat('DogCoat', '#b08554', .85))
            for p in o.data.polygons: p.material_index = 0
        roots = [o]
    else:
        roots = [o for o in sc.objects if not o.parent]
        for o in sc.objects:
            if o.type == 'MESH' and tris(o) > 15000:   # skin weights survive a collapse
                bpy.context.view_layer.objects.active = o
                m = o.modifiers.new('d', 'DECIMATE'); m.ratio = 14000 / tris(o)
                bpy.ops.object.modifier_move_to_index(modifier=m.name, index=0); bpy.ops.object.modifier_apply(modifier=m.name)
        acts = list(bpy.data.actions)
        acts[0].name = cfg['anim']
        sc.frame_start, sc.frame_end = int(acts[0].frame_range[0]), int(acts[0].frame_range[1]); sc.frame_set(sc.frame_start)
    root = bpy.data.objects.new('Root', None)
    if skinned:
        sc.collection.objects.link(root)
        for o in roots: o.parent = root
        root.rotation_euler.z = math.radians(cfg['yaw'])
    else:
        roots[0].data.transform(Matrix.Rotation(math.radians(cfg['yaw']), 4, 'Z'))
    pts = world_points()
    lo = V([min(p[i] for p in pts) for i in range(3)]); hi = V([max(p[i] for p in pts) for i in range(3)])
    f = cfg['size'][1] / ((hi.y - lo.y) if cfg['size'][0] == 'l' else (hi.z - lo.z))
    off = V((-(lo.x + hi.x) / 2 * f, -(lo.y + hi.y) / 2 * f, -lo.z * f))
    if skinned:
        root.scale = (f, f, f); root.location = off; root.name = name.capitalize()
    else:
        roots[0].data.transform(Matrix.Translation(off) @ Matrix.Scale(f, 4))
        if name == 'cow':
            street_cow(roots[0])
            b = roots[0].data.materials[0].node_tree.nodes['Principled BSDF']
            for key, val in (('Roughness', .85), ('Metallic', 0.0)):
                for l in list(b.inputs[key].links): roots[0].data.materials[0].node_tree.links.remove(l)
                b.inputs[key].default_value = val
    if name == 'pigeon':   # white dove -> blue-grey rock pigeon
        for img in bpy.data.images:
            if not img.size[0]: continue
            a = np.empty(len(img.pixels), np.float32); img.pixels.foreach_get(a); a[0::4] *= .46; a[1::4] *= .50; a[2::4] *= .58
            img.pixels.foreach_set(a); img.pack()
    for img in bpy.data.images:
        if img.size[0] > 1024 or img.size[1] > 1024: img.scale(min(img.size[0], 1024), min(img.size[1], 1024)); img.pack()
    export(f'{R}/assets/animals/{name}.glb', anim=skinned)
    bpy.context.view_layer.update()
    print('DONE', name, sum(tris(o) for o in sc.objects if o.type == 'MESH'), [a.name for a in bpy.data.actions])

if __name__ == '__main__':
    a = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
    if a and a[0] == '--norm':
        for n in (a[2:] or CARS):
            o = load(CARS[n]); normalise(o, CARS[n]); gridviews(o, n, a[1])
    else:
        jp = R + '/assets/vehicles/vehicles.json'
        data = json.load(open(jp)) if os.path.exists(jp) else {}
        for n in (a or CARS):
            if n in CARS: data[n] = vehicle(n)
        json.dump(data, open(jp, 'w'), indent=1)
        for n in (a or ANIMALS):
            if n in ANIMALS: animal(n)
        used = json.load(open(SRC + 'used.json'))
        rows = ['| Used for | Model | Author | Licence | URL |', '|---|---|---|---|---|']
        for n, c in list(CARS.items()) + list(ANIMALS.items()):
            if c['src']:
                m = used[c['src']]
                rows.append(f"| {n} | {m['name']} | {m['user']} | CC-{m['lic'].upper()} 4.0 | {m['url']} |")
        open(SRC + 'credits.md', 'w').write('# Model credits\n\nAll models were modified (parts removed, repainted, rescaled, simplified).\n\n' + '\n'.join(rows) + '\n')
