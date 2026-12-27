"""Builds the game's 10 people with MPFB2 and writes assets/people/*.glb + people.json.
Run from the project root:
  BLENDER_USER_RESOURCES=$HOME/.cache/jaipur-blender blender -b --python-exit-code 1 --python tools/prep_people.py [-- name ...]
Needs MPFB2 unpacked in $BLENDER_USER_RESOURCES/extensions/user_default/mpfb and the asset
packs from data/raw/mh/ unpacked in $BLENDER_USER_RESOURCES/packs."""
import bpy, bmesh, json, math, os, random, struct, sys
import numpy as np
from mathutils import Vector, Matrix
from mathutils.bvhtree import BVHTree
from mathutils.kdtree import KDTree

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = ROOT + "/assets/people"
RES = os.environ["BLENDER_USER_RESOURCES"]
PACKS = RES + "/packs/"
TMP = RES + "/tex"
bpy.ops.preferences.addon_enable(module="bl_ext.user_default.mpfb")
from bl_ext.user_default.mpfb.services.humanservice import HumanService
from bl_ext.user_default.mpfb.services.targetservice import TargetService

def rgb(h): return tuple(int(h[i:i + 2], 16) / 255 for i in (0, 2, 4))

def P(name, sex, age, height, weight, muscle, skin, tone, hair, outfit, c1, c2, notes, **kw):
    return dict(name=name, sex=sex, age=age, height=height, weight=weight, muscle=muscle, skin=skin, tone=tone,
                hair=hair, outfit=outfit, c1=c1, c2=c2, notes=notes, **kw)

PEOPLE = [
    P("ramesh", "m", 38, 1.71, .65, .5, "middleage_asian_male", "9a6a4a", "short04", "suit:male_casualsuit01", "e8e4da", "3a3f4d", "shopkeeper, moustache", stache="0d0b0a", shoes="shoes01"),
    P("suresh", "m", 65, 1.68, .45, .45, "old_asian_male", "845436", None, "kurta", "f2efe6", "e8380d", "turban (pagri), white moustache, elder", stache="e8e4dc", turban=True, big=True),
    P("imran", "m", 27, 1.76, .5, .6, "young_asian_male", "8f603f", "short02", "suit:male_casualsuit03", "c9d6e6", "2c3a55", "driver, short beard", stache="0d0b0a", beard=True, shoes="shoes03"),
    P("vikram", "m", 47, 1.73, .85, .45, "middleage_asian_male", "7d5034", "short04", "kurta", "d9a441", "efeadd", "shopkeeper, heavy, long kurta", stache="141110", shoes=None),
    P("arjun", "m", 21, 1.74, .3, .5, "young_asian_male", "a4714e", "short02", "polo", "b9534a", "5a5348", "young pedestrian", shoes="shoes06"),
    P("mohan", "m", 56, 1.66, .55, .5, "old_asian_male", "6f452e", "short04", "suit:male_casualsuit01", "b7a67c", "4a3b2e", "auto driver, grey moustache", stache="8d8883", grey=.45, shoes="shoes04"),
    P("sunita", "f", 31, 1.59, .5, .45, "cutoff3d_indian_female_skin", "8e5f42", "ponytail01", "saree", "e0457b", "2f8f5b", "saree, pedestrian", bindi=True),
    P("kamla", "f", 61, 1.54, .7, .35, "old_asian_female", "8a5a3c", "ponytail01", "saree", "2e9e55", "c62f2f", "saree, elder, vegetable seller", grey=.55, bindi=True),
    P("pooja", "f", 22, 1.62, .35, .45, "cutoff3d_indian_female_skin", "96663f", "braid01", "salwar", "f0821e", "d8356f", "salwar-kameez, student", bindi=True),
    P("farida", "f", 43, 1.57, .7, .45, "middleage_asian_female", "8d5d3f", "ponytail01", "salwar", "c4262e", "e9b23c", "salwar-kameez, shopper"),
]

# ---------------------------------------------------------------- images
os.makedirs(TMP, exist_ok=True)
os.makedirs(OUT, exist_ok=True)

def load_px(path, size=None):
    im = bpy.data.images.load(path, check_existing=False)
    if size and tuple(im.size) != (size, size): im.scale(size, size)
    w, h = im.size
    a = np.empty(w * h * 4, np.float32)
    im.pixels.foreach_get(a)
    bpy.data.images.remove(im)
    return a.reshape(h, w, 4)

def save_img(name, a, jpg=False):
    h, w = a.shape[:2]
    im = bpy.data.images.new(name, w, h, alpha=True)
    im.pixels.foreach_set(np.ascontiguousarray(a, np.float32).ravel())
    im.filepath_raw = "%s/%s.%s" % (TMP, name, "jpg" if jpg else "png")
    im.file_format = "JPEG" if jpg else "PNG"
    im.save()
    path = im.filepath_raw
    bpy.data.images.remove(im)
    out = bpy.data.images.load(path, check_existing=False)
    out.name = name
    return out

def mhmat_path(folder, key="diffuseTexture"):
    for f in sorted(os.listdir(folder)):
        if f.endswith(".mhmat"):
            for line in open(folder + "/" + f, errors="ignore"):
                if line.startswith(key + " "):
                    return folder + "/" + os.path.basename(line.split(None, 1)[1].strip())
    raise IOError("no %s in %s" % (key, folder))

def skin_texture(spec):
    a = load_px(mhmat_path(PACKS + "skins/" + spec["skin"]), 1024)
    lum = a[..., :3].mean(axis=2)
    used = (lum > .25) & (lum < .92)
    mean = a[..., :3][used].mean(axis=0)
    a[..., :3] = np.clip(a[..., :3] * (np.array(rgb(spec["tone"])) / mean), 0, 1)
    a[..., 3] = 1
    return save_img(spec["name"] + "_skin", a, True)

def weave_texture():
    rng = np.random.default_rng(7)
    n = 512
    x, y = np.meshgrid(np.linspace(0, 1, n, endpoint=False), np.linspace(0, 1, n, endpoint=False))
    v = .82 + rng.normal(0, .025, (n, n)) + .045 * np.sin(x * 2 * math.pi * 9 + 2 * np.sin(y * 7)) + .025 * np.sin(x * 2 * math.pi * 23)
    band = y > .91                                # hem border (only skirts reach it)
    v = np.where(band, .42 + .3 * ((np.floor(x * 64) + np.floor(y * 90)) % 2), v)
    v = np.where((np.abs(y - .925) < .006) | (np.abs(y - .985) < .006), .98, v)
    a = np.ones((n, n, 4), np.float32)
    a[..., :3] = np.clip(v, 0, 1)[..., None]
    return save_img("weave", a, True)

def neutral_texture(name, path, uvs):
    """Grey, light copy of an asset's cloth texture so that the material colour tints it."""
    a = load_px(path, 512)
    g = a[..., :3] @ np.array([.3, .6, .1], np.float32)
    s = g[(np.mod(uvs[:, 1], 1) * 511).astype(int), (np.mod(uvs[:, 0], 1) * 511).astype(int)]
    g = np.clip(.8 + (g - s.mean()) * (.35 / max(s.std(), .08)) * .5, .3, 1)
    a[..., :3] = g[..., None]
    a[..., 3] = 1
    return save_img(name, a, True)

# atlas regions: (x, y, w, h) in UV space
REG = {"hair": (0, .5, .5, .5), "shoes": (.5, .5, .5, .5), "eyes": (0, 0, .25, .25), "brows": (.25, 0, .25, .25),
       "stache": (.5, 0, .25, .25), "leather": (.75, 0, .25, .25), "bindi": (0, .25, .25, .25)}

def atlas(spec, shoe_folder):
    a = np.zeros((1024, 1024, 4), np.float32)
    def put(key, px):
        x, y, w, h = (int(v * 1024) for v in REG[key])
        a[y:y + h, x:x + w] = px
    rng = np.random.default_rng(3)
    grey = spec.get("grey", 0)
    def hairify(px):
        lum = px[..., :3].mean(axis=2, keepdims=True)
        lum = lum / max(float(lum[px[..., 3] > .5].mean()) if (px[..., 3] > .5).any() else .5, .05)
        base = np.array([.075, .06, .055]) * (1 - grey) + np.array([.55, .53, .51]) * grey
        px[..., :3] = np.clip(base * (.45 + .55 * lum), 0, 1)
        return px
    if spec["hair"]:
        put("hair", hairify(load_px(mhmat_path(PACKS + "hair/" + spec["hair"]), 512)))
    brow = hairify(load_px(mhmat_path(PACKS + "eyebrows/eyebrow001"), 256))
    put("brows", brow)
    eye = load_px(PACKS + "eyes/materials/brown_eye.png", 256)
    eye[..., :3] *= .85
    eye[..., 3] = 1
    put("eyes", eye)
    if shoe_folder:
        s = load_px(mhmat_path(shoe_folder), 512)
        s[..., 3] = 1
        put("shoes", s)
    for key, col, noise in (("stache", spec.get("stache", "0d0b0a"), .22), ("leather", "4a2c1a", .06), ("bindi", "8c0f14", .02)):
        px = np.ones((256, 256, 4), np.float32)
        streak = rng.normal(0, noise, (256, 1)) + rng.normal(0, noise / 2, (256, 256))
        px[..., :3] = np.clip(np.array(rgb(col)) * (1 + streak[..., None]), 0, 1)
        put(key, px)
    return save_img(spec["name"] + "_detail", a)

def material(name, image, factor=None, clip=False, rough=.85):
    m = bpy.data.materials.new(name)
    m.use_fake_user = True
    m.use_nodes = True
    nt = m.node_tree
    bsdf = nt.nodes["Principled BSDF"]
    bsdf.inputs["Roughness"].default_value = rough
    bsdf.inputs["Specular IOR Level"].default_value = .3
    tex = nt.nodes.new("ShaderNodeTexImage")
    tex.image = image
    out = tex.outputs["Color"]
    if factor:
        mix = nt.nodes.new("ShaderNodeMix")
        mix.data_type, mix.blend_type = "RGBA", "MULTIPLY"
        mix.inputs[0].default_value = 1
        nt.links.new(out, mix.inputs[6])
        lin = [c / 12.92 if c < .04045 else ((c + .055) / 1.055) ** 2.4 for c in factor]
        mix.inputs[7].default_value = (*lin, 1)
        out = mix.outputs[2]
    nt.links.new(out, bsdf.inputs["Base Color"])
    if clip: nt.links.new(tex.outputs["Alpha"], bsdf.inputs["Alpha"])
    return m

# ---------------------------------------------------------------- mesh helpers
def new_object(name, bm, rig, groups):
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    o = bpy.data.objects.new(name, me)
    bpy.context.collection.objects.link(o)
    for g in groups: o.vertex_groups.new(name=g)
    o.parent = rig
    o.modifiers.new("arm", "ARMATURE").object = rig
    return o

def set_mat(o, slot):
    o.data.materials.clear()
    o.data.materials.append(MATS[slot])
    for p in o.data.polygons:
        p.material_index = 0
        p.use_smooth = True

def remap_uv(o, key):
    x, y, w, h = REG[key]
    if not o.data.uv_layers: o.data.uv_layers.new(name="UVMap")
    for d in o.data.uv_layers[0].data:
        u, v = d.uv
        u = min(max(u, 0), 1); v = min(max(v, 0), 1)
        d.uv = (x + .004 + u * (w - .008), y + .004 + v * (h - .008))

def tris(o): return sum(len(p.vertices) - 2 for p in o.data.polygons)

def decimate(o, budget):
    n = tris(o)
    if n <= budget: return
    mod = o.modifiers.new("dec", "DECIMATE")
    mod.ratio = budget / n
    mod.use_collapse_triangulate = True
    bpy.context.view_layer.objects.active = o
    bpy.ops.object.modifier_move_to_index(modifier=mod.name, index=0)
    bpy.ops.object.modifier_apply(modifier=mod.name)

def set_weights(o, per_vertex):
    for i, w in enumerate(per_vertex):
        total = sum(w.values()) or 1
        for g, v in w.items():
            if v > 0:
                (o.vertex_groups.get(g) or o.vertex_groups.new(name=g)).add([i], v / total, "REPLACE")

def weights_of(o):
    names = [g.name for g in o.vertex_groups]
    return [{names[g.group]: g.weight for g in v.groups} for v in o.data.vertices]

class Body:
    """The full undressed MPFB body, used as the shape that garments are built on."""
    def __init__(self, base, rig):
        names = [g.name for g in base.vertex_groups]
        bones = {b.name for b in rig.data.bones}
        keep = base.vertex_groups["body"].index
        self.bm = bmesh.new()
        self.bm.from_mesh(base.data)
        dl = self.bm.verts.layers.deform.verify()
        bmesh.ops.delete(self.bm, geom=[v for v in self.bm.verts if keep not in v[dl]], context="VERTS")
        self.bm.normal_update()
        self.bm.verts.ensure_lookup_table()
        self.names = names
        self.dom, self.w = [], []
        for v in self.bm.verts:
            w = {names[i]: x for i, x in v[dl].items() if names[i] in bones}
            self.w.append(w)
            self.dom.append(max(w, key=w.get) if w else "head")
        self.co = [v.co.copy() for v in self.bm.verts]
        self.bvh = BVHTree.FromBMesh(self.bm)
        self.J = {b.name: b.head_local.copy() for b in rig.data.bones}
        lips = base.vertex_groups["lips"].index
        self.lips = [v.co.copy() for v in self.bm.verts if lips in v[dl]]

    def select(self, bones, zmin=-9, zmax=9, arm_cut=None):
        """Indices of body verts inside a garment region."""
        out = set()
        for i, c in enumerate(self.co):
            d = self.dom[i]
            if d.rstrip("_lr") not in bones and d not in bones: continue
            if not zmin <= c.z <= zmax: continue
            if arm_cut and d.startswith(("upperarm", "lowerarm", "hand")):
                side = d[-1]
                a, b = self.J["upperarm_" + side], self.J["hand_" + side]
                if (c - a).dot(b - a) / (b - a).length_squared > arm_cut: continue
            out.add(i)
        return out

    def hide(self, sel, shrink=1):
        """Vert set that may be deleted from the skin: the region minus its border rings."""
        s = set(sel)
        for _ in range(shrink):
            s = {i for i in s if all(e.other_vert(self.bm.verts[i]).index in s for e in self.bm.verts[i].link_edges)}
        return s

def shell(body, sel, offset, rig, name, smooth=6, cuts=()):
    bm = body.bm.copy()
    bm.verts.ensure_lookup_table()
    bmesh.ops.delete(bm, geom=[f for f in bm.faces if not all(v.index in sel for v in f.verts)], context="FACES")
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context="VERTS")
    bm.normal_update()
    normals = {v: v.normal.copy() for v in bm.verts}
    for v in bm.verts: v.co += normals[v] * offset
    inner = [v for v in bm.verts if not v.is_boundary]
    for _ in range(smooth):
        bmesh.ops.smooth_vert(bm, verts=inner, factor=.5, use_axis_x=True, use_axis_y=True, use_axis_z=True)
        for v in inner:                       # never sink back into the body
            p, n, _i, _d = body.bvh.find_nearest(v.co)
            d = (v.co - p).dot(n)
            if d < offset * .8: v.co += n * (offset * .8 - d)
    # straighten the ragged openings
    for _ in range(4):
        new = {}
        for v in bm.verts:
            if v.is_boundary:
                nb = [e.other_vert(v) for e in v.link_edges if e.is_boundary]
                if len(nb) == 2: new[v] = v.co * .5 + (nb[0].co + nb[1].co) * .25
        for v, c in new.items(): v.co = c
    uv = bm.loops.layers.uv.verify()
    for f in bm.faces:
        us = []
        for l in f.loops:
            c = l.vert.co
            us.append((math.atan2(c.x, -c.y) / (2 * math.pi)) * 3)
        if max(us) - min(us) > 1.5: us = [u + 3 if u < 0 else u for u in us]
        for l, u in zip(f.loops, us): l[uv].uv = (u, (l.vert.co.z % 1.0) * .85)
    o = new_object(name, bm, rig, body.names)
    return o

def hull(points):
    pts = sorted(set(points))
    def half(seq):
        h = []
        for p in seq:
            while len(h) > 1 and (h[-1][0] - h[-2][0]) * (p[1] - h[-2][1]) - (h[-1][1] - h[-2][1]) * (p[0] - h[-2][0]) <= 0: h.pop()
            h.append(p)
        return h[:-1]
    return half(pts) + half(pts[::-1])

def ray_hull(h, c, d):
    best = 0
    for a, b in zip(h, h[1:] + h[:1]):
        ex, ey = b[0] - a[0], b[1] - a[1]
        den = d[0] * ey - d[1] * ex
        if abs(den) < 1e-9: continue
        t = ((a[0] - c[0]) * ey - (a[1] - c[1]) * ex) / den
        s = ((a[0] - c[0]) * d[1] - (a[1] - c[1]) * d[0]) / den
        if t > 0 and -.001 <= s <= 1.001: best = max(best, t)
    return best

def skirt(body, rig, name, top, bottom, margin, flare, hem_band, seg=28, rings=13):
    J = body.J
    legs = [c for i, c in enumerate(body.co) if body.dom[i].rstrip("_lr") in ("pelvis", "spine_01", "spine_02", "thigh", "calf", "foot")]
    cy = J["pelvis"].y
    bm = bmesh.new()
    uv = bm.loops.layers.uv.verify()
    grid, prev, weights, zs = [], [0] * seg, [], []
    for r in range(rings):
        t = r / (rings - 1)
        z = top + (bottom - top) * t
        pts = [(c.x, c.y) for c in legs if abs(c.z - z) < .05]
        h = hull(pts)
        cx = 0
        my = sum(p[1] for p in h) / len(h)
        ring = []
        for s in range(seg):
            th = 2 * math.pi * s / seg
            d = (math.sin(th), -math.cos(th))
            rad = ray_hull(h, (cx, my), d) + margin
            rad = max(rad + flare * t * .25, prev[s] + flare / rings)  if r else rad
            prev[s] = rad
            pleat = 1 + (.035 * math.sin(s * math.pi) if False else 0) + (.03 if s % 2 else -.01) * t
            co = Vector((cx + d[0] * rad * pleat, my + d[1] * rad * pleat, z))
            ring.append(bm.verts.new(co))
            leg = min(max((J["pelvis"].z + .06 - z) / .2, 0), 1) * .95
            left = min(max(.5 + co.x / .18, 0), 1)
            calf = min(max((J["calf_l"].z + .07 - z) / .16, 0), 1)
            w = {"pelvis": 1 - leg}
            for side, share in (("l", left), ("r", 1 - left)):
                w["thigh_" + side] = leg * share * (1 - calf)
                w["calf_" + side] = leg * share * calf
            weights.append(w)
        grid.append(ring)
        zs.append(z)
    for r in range(rings - 1):
        for s in range(seg):
            f = bm.faces.new((grid[r][s], grid[r + 1][s], grid[r + 1][(s + 1) % seg], grid[r][(s + 1) % seg]))
            for l, (ri, si) in zip(f.loops, ((r, s), (r + 1, s), (r + 1, s + 1), (r, s + 1))):
                t = ri / (rings - 1)
                v = .05 + .83 * t
                if hem_band and ri == rings - 1: v = .995
                elif hem_band and ri == rings - 2: v = .915
                l[uv].uv = (si / seg * 4, v)
    bm.normal_update()
    o = new_object(name, bm, rig, [])
    set_weights(o, weights)
    return o

def surface(objs):
    bm = bmesh.new()
    for o in objs:
        tmp = bmesh.new()
        tmp.from_mesh(o.data)
        me = bpy.data.meshes.new("t")
        tmp.to_mesh(me)
        tmp.free()
        bm.from_mesh(me)
        bpy.data.meshes.remove(me)
    bvh = BVHTree.FromBMesh(bm)
    bm.free()
    co, w = [], []
    for o in objs:
        co += [v.co.copy() for v in o.data.vertices]
        w += weights_of(o)
    kd = KDTree(len(co))
    for i, c in enumerate(co): kd.insert(c, i)
    kd.balance()
    return bvh, kd, w

def drape(body, rig, name, under, path, width, lift=.016):
    """A cloth band laid over the clothes. path: (x, z, side) with side -1 front, 0 top, 1 back."""
    bvh, kd, w = surface(under)
    def cast(x, z, side):
        if side == 0: hit = bvh.ray_cast(Vector((x, body.J["upperarm_l"].y, 3)), Vector((0, 0, -1)))
        else: hit = bvh.ray_cast(Vector((x, side * 2, z)), Vector((0, -side, 0)))
        if hit[0] is None:
            hit = bvh.find_nearest(Vector((x, side * .12, z)))
        return hit[0]
    pts, sides = [], []
    for (a, b) in zip(path, path[1:]):
        for i in range(6):
            t = i / 6
            side = a[2] if t < .5 else b[2]
            pts.append((a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t)); sides.append(side)
    pts.append(path[-1][:2]); sides.append(path[-1][2])
    centre = [cast(x, z, s) for (x, z), s in zip(pts, sides)]
    for _ in range(3):
        centre = [centre[0]] + [(centre[i - 1] + centre[i] * 2 + centre[i + 1]) / 4 for i in range(1, len(centre) - 1)] + [centre[-1]]
    cols = 5
    bm = bmesh.new()
    uv = bm.loops.layers.uv.verify()
    grid, weights = [], []
    for i, c in enumerate(centre):
        d = (centre[min(i + 1, len(centre) - 1)] - centre[max(i - 1, 0)]).normalized()
        n = bvh.find_nearest(c)[1]
        across = d.cross(n)
        across = across.normalized() if across.length > .01 else Vector((1, 0, 0))
        if grid and across.dot(last) < 0: across = -across
        last = across
        row = []
        for k in range(cols):
            off = (k / (cols - 1) - .5) * width
            q = c + across * off
            p, pn, _i, _d = bvh.find_nearest(q)
            q = p + pn * (lift + (.006 if k % 2 else 0))
            row.append(bm.verts.new(q))
            weights.append(w[kd.find(q)[1]])
        grid.append(row)
    for i in range(len(grid) - 1):
        for k in range(cols - 1):
            f = bm.faces.new((grid[i][k], grid[i + 1][k], grid[i + 1][k + 1], grid[i][k + 1]))
            for l, (ri, ki) in zip(f.loops, ((i, k), (i + 1, k), (i + 1, k + 1), (i, k + 1))):
                u = ki / (cols - 1)
                v = .2 + .6 * (ri / len(grid))
                if ki in (0, cols - 1): v = .93
                l[uv].uv = (u, v)
    bm.normal_update()
    o = new_object(name, bm, rig, [])
    set_weights(o, weights)
    return o

def tube(bm, pts, radii, seg):
    rings = []
    for i, p in enumerate(pts):
        d = (pts[min(i + 1, len(pts) - 1)] - pts[max(i - 1, 0)]).normalized()
        a = d.orthogonal().normalized()
        if rings and a.dot(last) < 0: pass
        a = d.cross(Vector((0, 0, 1)))
        a = a.normalized() if a.length > .01 else d.orthogonal().normalized()
        b = d.cross(a)
        last = a
        rings.append([bm.verts.new(p + (a * math.cos(2 * math.pi * s / seg) + b * math.sin(2 * math.pi * s / seg)) * radii[i]) for s in range(seg)])
    uv = bm.loops.layers.uv.verify()
    for i in range(len(rings) - 1):
        for s in range(seg):
            f = bm.faces.new((rings[i][s], rings[i][(s + 1) % seg], rings[i + 1][(s + 1) % seg], rings[i + 1][s]))
            for l, (ri, si) in zip(f.loops, ((i, s), (i, s + 1), (i + 1, s + 1), (i + 1, s))):
                l[uv].uv = (si / seg, ri / (len(rings) - 1) * .8)

def on_face(body, x, z, lift):
    p = body.bvh.ray_cast(Vector((x, -1, z)), Vector((0, 1, 0)))[0]
    if p is None: p = body.bvh.find_nearest(Vector((x, -.2, z)))[0]
    return p + Vector((0, -lift, 0))

def head_object(rig, name, bm):
    bm.normal_update()
    o = new_object(name, bm, rig, ["head"])
    o.vertex_groups["head"].add(list(range(len(o.data.vertices))), 1, "REPLACE")
    return o

def moustache(body, rig, thick):
    top = max(c.z for c in body.lips)
    half = max(c.x for c in body.lips) * (1.15 if thick else 1.0)
    bm = bmesh.new()
    pts, rad = [], []
    for i in range(11):
        u = i / 5 - 1
        x = u * half
        z = top + .0045 - (.012 if thick else .007) * u * u + (.006 * max(abs(u) - .75, 0) * 4 if thick else 0)
        pts.append(on_face(body, x, z, .003))
        r = (.0062 if thick else .0042) * (1 - .75 * u * u)
        rad.append(r * (.75 if i == 5 else 1))
    tube(bm, pts, rad, 6)
    return head_object(rig, "stache", bm)

def beard(body, rig):
    lipz = sum(c.z for c in body.lips) / len(body.lips)
    lipx = max(c.x for c in body.lips)
    chin = lipz - .055
    front = min(c.y for c in body.lips)
    def inside(i):
        c = body.co[i]
        if body.dom[i] not in ("head", "neck_01"): return False
        if not chin - .012 < c.z < lipz + .012 or c.y > front + .075: return False
        if abs(c.x) < lipx * 1.05 and abs(c.z - lipz) < .013: return False
        if c.z > lipz - .004 and abs(c.x) < lipx * 1.2: return False
        return True
    o = shell(body, {i for i in range(len(body.co)) if inside(i)}, .0035, rig, "beard", smooth=0)
    return o

def turban(body, rig):
    head = [c for i, c in enumerate(body.co) if body.dom[i] == "head"]
    top = max(c.z for c in head)
    z = top - .065
    band = [c for c in head if abs(c.z - z) < .012]
    cx, cy = 0, (min(c.y for c in band) + max(c.y for c in band)) / 2
    rx = max(abs(c.x) for c in band) * .98
    ry = (max(c.y for c in band) - min(c.y for c in band)) / 2
    bm = bmesh.new()
    uv = bm.loops.layers.uv.verify()
    def ring(zc, sx, sy, minor, tiltx, tilty, phase):
        pts = []
        for i in range(19):
            a = 2 * math.pi * i / 18 + phase
            x, y = math.cos(a) * sx, math.sin(a) * sy
            pts.append(Vector((cx + x, cy + y, zc + y * tiltx + x * tilty)))
        tube(bm, pts, [minor] * 19, 7)
    ring(z + .012, rx + .014, ry + .014, .022, .22, .06, 0)
    ring(z + .040, rx + .020, ry + .018, .023, .05, -.22, 1)
    ring(z + .062, rx + .006, ry + .006, .024, .10, .24, 2)
    ring(z + .082, rx - .020, ry - .022, .023, -.12, -.10, 3)
    dome = bmesh.ops.create_icosphere(bm, subdivisions=2, radius=1)["verts"]
    for v in dome: v.co = Vector((cx + v.co.x * (rx + .004), cy + v.co.y * (ry + .004), z + .035 + v.co.z * (top - z + .025)))
    for f in {f for v in dome for f in v.link_faces}:
        for l in f.loops: l[uv].uv = (l.vert.co.x * 6 % 1, .2 + (l.vert.co.z * 5 % .6))
    # loose end down the back of the neck
    rows = []
    for i in range(6):
        t = i / 5
        y = cy + ry + .03 + .012 * t
        rows.append([bm.verts.new((s * (.035 - .006 * t) - .03 * t, y - abs(s) * .012, z + .02 - .24 * t)) for s in (-1, 0, 1)])
    for i in range(5):
        for k in range(2):
            f = bm.faces.new((rows[i][k], rows[i + 1][k], rows[i + 1][k + 1], rows[i][k + 1]))
            for l in f.loops: l[uv].uv = (l.vert.co.x * 8 % 1, .2 + (l.vert.co.z * 3 % .6))
    return head_object(rig, "turban", bm)

def chappals(body, rig):
    out = []
    for side in "lr":
        foot = [c for i, c in enumerate(body.co) if body.dom[i] in ("foot_" + side, "ball_" + side)]
        low = min(c.z for c in foot)
        outline = hull([(round(c.x, 4), round(c.y, 4)) for c in foot if c.z < low + .07])
        cx, cy = sum(p[0] for p in outline) / len(outline), sum(p[1] for p in outline) / len(outline)
        outline = outline[::max(1, len(outline) // 18)]
        bm = bmesh.new()
        uv = bm.loops.layers.uv.verify()
        hi = [bm.verts.new((cx + (x - cx) * 1.07, cy + (y - cy) * 1.05, low + .004)) for x, y in outline]
        lo = [bm.verts.new((v.co.x, v.co.y, low - .016)) for v in hi]
        faces = [bm.faces.new(hi), bm.faces.new(lo[::-1])]
        for i in range(len(hi)):
            j = (i + 1) % len(hi)
            faces.append(bm.faces.new((hi[i], lo[i], lo[j], hi[j])))
        bmesh.ops.recalc_face_normals(bm, faces=faces)
        for f in faces:
            for l in f.loops: l[uv].uv = (l.vert.co.x * 4 % 1, l.vert.co.y * 4 % 1)
        ys = [c.y for c in foot]
        for frac, w in ((.27, .016), (.55, .018)):       # straps over the toes and instep
            y = min(ys) + (max(ys) - min(ys)) * frac
            sl = [c for c in foot if abs(c.y - y) < .016]
            h = hull([(c.x, c.z) for c in sl])
            mx, mz = sum(p[0] for p in h) / len(h), low + .012
            arc = []
            for i in range(9):
                a = math.pi * i / 8
                d = (math.cos(a), math.sin(a))
                r = ray_hull(h, (mx, mz), d) + .004
                arc.append((mx + d[0] * r, mz + d[1] * r))
            a = [bm.verts.new((x, y - w / 2, z)) for x, z in arc]
            b = [bm.verts.new((x, y + w / 2, z)) for x, z in arc]
            for i in range(8):
                f = bm.faces.new((a[i], b[i], b[i + 1], a[i + 1]))
                for l in f.loops: l[uv].uv = (l.vert.co.x * 4 % 1, l.vert.co.y * 4 % 1)
        bm.normal_update()
        o = new_object("chappal_" + side, bm, rig, ["foot_" + side, "ball_" + side])
        front = min(ys) + (max(ys) - min(ys)) * .28
        set_weights(o, [{("ball_" if v.co.y < front else "foot_") + side: 1} for v in o.data.vertices])
        out.append(o)
    return out

def bindi(body, rig):
    head = [c for i, c in enumerate(body.co) if body.dom[i] == "head"]
    lip = max(c.z for c in body.lips)
    z = lip + (max(c.z for c in head) - lip) * .50
    bm = bmesh.new()
    uv = bm.loops.layers.uv.verify()
    c = on_face(body, 0, z, .0025)
    vs = [bm.verts.new(c + Vector((math.cos(i / 8 * 2 * math.pi) * .004, 0, math.sin(i / 8 * 2 * math.pi) * .004))) for i in range(8)]
    f = bm.faces.new(vs)
    for l in f.loops: l[uv].uv = (.5, .5)
    f.normal_update()
    if f.normal.y > 0: f.normal_flip()
    return head_object(rig, "bindi", bm)

# ---------------------------------------------------------------- one person
MATS = {}

def build(spec):
    random.seed(spec["name"])
    for coll in (bpy.data.objects, bpy.data.meshes, bpy.data.materials, bpy.data.armatures, bpy.data.images):
        for x in list(coll): coll.remove(x)
    female = spec["sex"] == "f"
    d = TargetService.get_default_macro_info_dict()
    d.update(gender=0.0 if female else 1.0, age=.5 + (spec["age"] - 25) / 130, muscle=spec["muscle"], weight=spec["weight"],
             height=.5, cupsize=.45, race={"asian": .25, "caucasian": .6, "african": .15})
    if spec["age"] < 25: d["age"] = .5 - (25 - spec["age"]) / 75
    base = HumanService.create_human(macro_detail_dict=d)
    TargetService.bake_targets(base)
    rig = HumanService.add_builtin_rig(base, "game_engine")
    body = Body(base, rig)
    J = body.J
    weave = weave_texture()

    def asset(kind, name, atype):
        return HumanService.add_mhclo_asset("%s%s/%s/%s.mhclo" % (PACKS, kind, name, name), base, asset_type=atype, subdiv_levels=0,
                                            set_up_rigging=True, import_subrig=False)

    shoes = spec.get("shoes")
    chappal = spec["outfit"] in ("saree", "salwar") or not shoes
    MATS.clear()
    MATS["skin"] = material("Skin", skin_texture(spec), rough=.6)
    MATS["detail"] = material("Detail", atlas(spec, None if chappal else PACKS + "clothes/" + shoes), clip=True, rough=.6)

    parts = []                 # (object, triangle budget)
    covered = set()
    cloth1, cloth2 = [], []
    tex1 = tex2 = weave
    outfit = spec["outfit"]
    arms = ("spine", "spine_01", "spine_02", "spine_03", "clavicle", "upperarm", "lowerarm", "neck_01")
    legs = ("pelvis", "spine_01", "thigh", "calf")
    neck_z = J["neck_01"].z + .012
    waist = J["spine_01"].z + .035

    def pants(offset, budget, top_z, name="pants", smooth=8):
        sel = body.select(legs + ("spine_02", "foot"), J["foot_l"].z + .005, top_z)
        o = shell(body, sel, offset, rig, name, smooth)
        return o, sel

    if outfit.startswith("suit:"):
        c = asset("clothes", outfit[5:], "Clothes")
        # shirt = everything above the belt, plus the sleeves (which hang lower than the belt)
        belt, side = J["pelvis"].z + .09, J["upperarm_l"].x * 1.3
        shirt = c.copy(); shirt.data = c.data.copy(); bpy.context.collection.objects.link(shirt)
        diffuse = load_px(mhmat_path(PACKS + "clothes/" + outfit[5:]), 512)
        untucked = outfit.endswith("03")        # its shirt tail hangs over the jeans: tell them apart by colour
        for o, upper in ((shirt, True), (c, False)):
            bm = bmesh.new(); bm.from_mesh(o.data)
            def is_upper(f):
                p = f.calc_center_median()
                if untucked and J["pelvis"].z - .1 < p.z <= belt:
                    layer = bm.loops.layers.uv.verify()
                    uv = sum((l[layer].uv for l in f.loops), Vector((0, 0))) / len(f.loops)
                    px = diffuse[int(uv.y % 1 * 511), int(uv.x % 1 * 511)]
                    return px[0] >= px[2] * .95
                return p.z > belt or (abs(p.x) > side and p.z > J["pelvis"].z - .2)
            bmesh.ops.delete(bm, geom=[f for f in bm.faces if is_upper(f) != upper], context="FACES")
            bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context="VERTS")
            bm.to_mesh(o.data); bm.free()
        src = mhmat_path(PACKS + "clothes/" + outfit[5:])
        uvs = lambda o: np.array([d.uv for d in o.data.uv_layers[0].data])
        tex1 = neutral_texture(spec["name"] + "_shirt", src, uvs(shirt))
        tex2 = neutral_texture(spec["name"] + "_trousers", src, uvs(c))
        cloth1.append((shirt, 2600)); cloth2.append((c, 1700))
    elif outfit == "polo":
        shirt = asset("clothes", "namuhekam_male_polo_shirt", "Clothes")
        trousers = asset("clothes", "toigo_wool_pants", "Clothes")
        for o, n, store, b in ((shirt, "namuhekam_male_polo_shirt", "tex1", 2200), (trousers, "toigo_wool_pants", "tex2", 1700)):
            t = neutral_texture(spec["name"] + store, mhmat_path(PACKS + "clothes/" + n), np.array([d.uv for d in o.data.uv_layers[0].data]))
            if store == "tex1":
                tex1 = t; cloth1.append((o, b))
                o.data.transform(Matrix.Identity(4))
                normals = [v.normal.copy() for v in o.data.vertices]
                for v, nv in zip(o.data.vertices, normals):     # clear of the trousers at the hem
                    if v.co.z < J["spine_02"].z: v.co += nv * .012
            else: tex2 = t; cloth2.append((o, b))
    elif outfit == "kurta":
        sel = body.select(arms + ("pelvis",), J["pelvis"].z - .03, neck_z, arm_cut=.96)
        cloth1.append((shell(body, sel, .016, rig, "kurta", 10), 2600))
        covered |= body.hide(sel)
        cloth1.append((skirt(body, rig, "kurta_skirt", J["spine_01"].z, J["calf_l"].z + .01, .03, .035, False), 800))
        o, psel = pants(.014, 0, J["pelvis"].z + .02)
        cloth1.append((o, 1400))
        covered |= body.hide(psel)
        covered |= body.select(("pelvis", "thigh", "spine_01"), J["calf_l"].z, waist)
    elif outfit == "salwar":
        sel = body.select(arms + ("pelvis",), J["pelvis"].z - .03, neck_z, arm_cut=.93)
        top = shell(body, sel, .012, rig, "kameez", 10)
        cloth1.append((top, 2300))
        covered |= body.hide(sel)
        sk = skirt(body, rig, "kameez_skirt", J["spine_01"].z, J["calf_l"].z - .05, .024, .05, True)
        cloth1.append((sk, 800))
        o, psel = pants(.022, 0, J["pelvis"].z + .02, "salwar", 10)
        cloth2.append((o, 1200))
        covered |= body.hide(psel)
        covered |= body.select(("pelvis", "thigh", "spine_01"), J["calf_l"].z, waist)
    elif outfit == "saree":
        sel = body.select(arms + ("pelvis",), waist - .07, neck_z - .015, arm_cut=.5)
        blouse = shell(body, sel, .011, rig, "blouse", 8)
        cloth2.append((blouse, 2000))
        covered |= body.hide(sel)
        sk = skirt(body, rig, "saree_skirt", waist, J["foot_l"].z + .005, .02, .055, True, rings=15)
        cloth1.append((sk, 850))
        covered |= body.select(("pelvis", "thigh", "calf", "spine_01"), J["foot_l"].z + .05, waist - .03)

    if outfit in ("saree", "salwar"):
        under = [o for o, _ in cloth1] + ([o for o, _ in cloth2] if outfit == "saree" else [])
        sh = J["upperarm_l"]
        nx = sh.x * .62
        chest = J["spine_03"].z + .03
        if outfit == "saree":
            path = [(-.15, waist - .02, -1), (-.06, (waist + chest) / 2 - .02, -1), (.03, chest, -1), (nx, sh.z - .02, -1),
                    (nx, sh.z, 0), (nx, sh.z - .08, 1), (nx - .02, chest - .1, 1), (.05, waist - .1, 1), (.05, J["calf_l"].z + .12, 1)]
            cloth1.append((drape(body, rig, "pallu", under, path, .19, .026), 500))
        else:
            path = [(nx, waist - .25, 1), (nx, chest, 1), (nx, sh.z - .08, 1), (nx, sh.z, 0), (nx - .01, sh.z - .04, -1), (.0, chest - .07, -1),
                    (-nx + .01, sh.z - .04, -1), (-nx, sh.z, 0), (-nx, sh.z - .08, 1), (-nx, chest, 1), (-nx, waist - .25, 1)]
            cloth2.append((drape(body, rig, "dupatta", under, path, .12, .028), 600))

    if spec.get("turban"):
        cloth2.append((turban(body, rig), 1500))

    foot_gear = []
    if chappal:
        for o in chappals(body, rig): foot_gear.append(o); set_mat(o, "detail"); remap_uv(o, "leather"); parts.append((o, 200))
    else:
        o = asset("clothes", shoes, "Clothes")
        bm = bmesh.new(); bm.from_mesh(o.data)            # their socks poke through the trouser legs
        bmesh.ops.delete(bm, geom=[v for v in bm.verts if v.co.z > J["foot_l"].z + .035], context="VERTS")
        bm.to_mesh(o.data); bm.free()
        set_mat(o, "detail"); remap_uv(o, "shoes"); parts.append((o, 900)); foot_gear.append(o)

    eyes = asset("eyes", "low-poly", "Eyes")
    set_mat(eyes, "detail"); remap_uv(eyes, "eyes"); parts.append((eyes, 400))
    brows = asset("eyebrows", "eyebrow001", "Eyebrows")
    set_mat(brows, "detail"); remap_uv(brows, "brows"); parts.append((brows, 200))
    if spec["hair"]:
        h = asset("hair", spec["hair"], "Hair")
        set_mat(h, "detail"); remap_uv(h, "hair"); parts.append((h, 2400))
    if spec.get("stache"):
        o = moustache(body, rig, spec.get("big", False))
        set_mat(o, "detail"); remap_uv(o, "stache"); parts.append((o, 200))
    if spec.get("beard"):
        o = beard(body, rig)
        set_mat(o, "detail"); remap_uv(o, "stache"); parts.append((o, 500))
    if spec.get("bindi"):
        o = bindi(body, rig)
        set_mat(o, "detail"); remap_uv(o, "bindi"); parts.append((o, 10))

    MATS["c1"] = material("Cloth1", tex1, rgb(spec["c1"]))
    MATS["c2"] = material("Cloth2", tex2, rgb(spec["c2"]))
    for slot, items in (("c1", cloth1), ("c2", cloth2)):
        for o, b in items:
            set_mat(o, slot); parts.append((o, b))

    # skin: drop helpers, everything an asset garment hides, and everything under our own cloth
    names = [g.name for g in base.vertex_groups]
    drop_groups = {i for i, n in enumerate(names) if n.startswith("Delete.")}
    body_group = names.index("body")
    kd = KDTree(len(body.co))
    for i, c in enumerate(body.co): kd.insert(c, i)
    kd.balance()
    bm = bmesh.new(); bm.from_mesh(base.data)
    dl = bm.verts.layers.deform.verify()
    kill = []
    for v in bm.verts:
        if body_group not in v[dl] or drop_groups & set(v[dl].keys()): kill.append(v); continue
        i = kd.find(v.co)[1]
        if i in covered or (not chappal and body.dom[i].startswith(("foot", "ball"))): kill.append(v)
    bmesh.ops.delete(bm, geom=kill, context="VERTS")
    bm.to_mesh(base.data); bm.free()
    for m in list(base.modifiers):
        if m.type == "MASK": base.modifiers.remove(m)
    set_mat(base, "skin")
    parts.append((base, 4600))

    total_budget = sum(min(b, tris(o)) for o, b in parts)
    scale = min(1.0, 11900 / total_budget)
    for o, b in parts:
        if o.data.shape_keys:
            bpy.context.view_layer.objects.active = o
            bpy.ops.object.shape_key_remove(all=True, apply_mix=True)
        decimate(o, int(b * scale) if b > 450 else b)

    # weights: bones only, four at most
    bones = {b.name for b in rig.data.bones}
    for o, _ in parts:
        for g in list(o.vertex_groups):
            if g.name not in bones: o.vertex_groups.remove(g)
        for m in list(o.modifiers):
            if m.type != "ARMATURE": o.modifiers.remove(m)
        for v, w in zip(o.data.vertices, weights_of(o)):
            top4 = sorted(w.items(), key=lambda kv: -kv[1])[:4]
            total = sum(x for _, x in top4)
            for g in w: o.vertex_groups[g].remove([v.index])
            if total <= 0: top4, total = [("pelvis", 1)], 1
            for g, x in top4: o.vertex_groups[g].add([v.index], x / total, "REPLACE")
        if o.data.uv_layers: o.data.uv_layers[0].name = "UVMap"
        while len(o.data.uv_layers) > 1: o.data.uv_layers.remove(o.data.uv_layers[1])
        while o.data.color_attributes: o.data.color_attributes.remove(o.data.color_attributes[0])

    bpy.ops.object.select_all(action="DESELECT")
    for o, _ in parts: o.select_set(True)
    bpy.context.view_layer.objects.active = base
    bpy.ops.object.join()
    mesh = base
    mesh.name = mesh.data.name = spec["name"]

    zs = [v.co.z for v in mesh.data.vertices]
    head_top = max(c.z for c in body.co)
    low = min(zs)
    s = spec["height"] / (head_top - low)              # height without turban
    M = Matrix.Rotation(math.pi, 4, "Z") @ Matrix.Scale(s, 4) @ Matrix.Translation((0, 0, -low))
    mesh.data.transform(M)
    rig.data.transform(M)
    rig.name = "Armature"
    n = tris(mesh)

    bpy.ops.object.select_all(action="DESELECT")
    mesh.select_set(True); rig.select_set(True)
    path = "%s/%s.glb" % (OUT, spec["name"])
    bpy.ops.export_scene.gltf(filepath=path, export_format="GLB", use_selection=True, export_animations=False,
                              export_yup=True, export_image_format="AUTO", export_skins=True, export_morph=False, export_extras=False)
    patch(path)
    return n, len(mesh.data.materials)

def patch(path):
    """Alpha scissor for the atlas material, everything two-sided for thin cloth."""
    raw = open(path, "rb").read()
    n = struct.unpack("<I", raw[12:16])[0]
    j = json.loads(raw[20:20 + n])
    for m in j["materials"]:
        m.pop("alphaMode", None); m.pop("alphaCutoff", None)
        if m["name"] == "Detail": m["alphaMode"], m["alphaCutoff"] = "MASK", .4
        m["doubleSided"] = m["name"] != "Skin"
    js = json.dumps(j, separators=(",", ":")).encode()
    js += b" " * (-len(js) % 4)
    rest = raw[20 + n:]
    open(path, "wb").write(struct.pack("<III", 0x46546C67, 2, 20 + len(js) + len(rest)) + struct.pack("<II", len(js), 0x4E4F534A) + js + rest)

if __name__ == "__main__":
    only = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    report = []
    for spec in PEOPLE:
        if only and spec["name"] not in only: continue
        n, mats = build(spec)
        report.append("RESULT %s tris=%d mats=%d" % (spec["name"], n, mats))
    json.dump([{"name": p["name"], "sex": "male" if p["sex"] == "m" else "female", "age": p["age"], "height": p["height"],
                "notes": p["notes"], "scene": "res://assets/people/%s.glb" % p["name"]} for p in PEOPLE],
              open(OUT + "/people.json", "w"), indent=1)
    print("\n".join(report))
