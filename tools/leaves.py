"""Leaf cards from photos of real leaves (Poly Haven, CC0): python3 tools/leaves.py
neem, broad, dry: 2 x 2 different sprays of leaves in one picture; palm: one frond, grass: 4 tufts. Transparent parts carry the leaf colour, so far away there are no dark edges"""
import os, math, random
import numpy as np
from PIL import Image, ImageDraw
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'); D = R + '/data/models/'; OUT = R + '/assets/kit/'; rnd = random.Random(7); C = 1024
def cut(f, box, lo=26, key=True):
    im = Image.open(D + f).convert('RGB').crop(box); a = np.asarray(im).astype('f4'); m = np.clip((a.max(2) - lo) / 24, 0, 1) if key else np.ones(a.shape[:2], 'f4'); return Image.fromarray(np.dstack([a, m * 255]).astype('u1'), 'RGBA')
def lens(im, w=1.):
    """leaf cut out of a filled picture: only the leaf shape stays"""
    a = np.asarray(im).copy(); h, k = a.shape[:2]; y, x = np.mgrid[0:h, 0:k]; t = y / h; a[..., 3] = np.where(np.abs(x / k - .5) < .5 * w * np.sin(np.clip(t, 0, 1) ** 1.1 * math.pi) ** .75, 255, 0); return Image.fromarray(a, 'RGBA')
J = 'jacaranda_tree/textures/jacaranda_tree_leaves_diff_1k.jpg'; I = 'island_tree_01/textures/island_tree_01_leaves_diff_1k.jpg'; T = 'tree_small_02/textures/tree_small_02_leaves_diff_1k.jpg'
# stem of every picture at the bottom centre, tip up
frond = [cut(J, (160, 20, 1010, 485)).rotate(90, expand=True), cut(J, (0, 330, 440, 715)).rotate(90, expand=True), cut(J, (245, 600, 1024, 1024)).rotate(-90, expand=True)]
leaf = [cut(I, b) for b in ((2, 15, 130, 410), (165, 15, 350, 405), (355, 25, 490, 370), (528, 40, 660, 372), (705, 15, 840, 425), (0, 640, 175, 1000), (220, 590, 370, 1020), (430, 615, 565, 1020))]
def tone(im, k, sat=1., warm=0.):
    a = np.asarray(im).astype('f4'); g = a[..., :3].mean(2, keepdims=True); c = (g + (a[..., :3] - g) * sat) * k * np.array([1 + warm, 1, 1 - warm]); return Image.fromarray(np.dstack([np.clip(c, 0, 255), a[..., 3]]).astype('u1'), 'RGBA')
def put(dst, im, x, y, ang, L):
    """leaf with its foot at x, y, length L, pointing to ang (0 up)"""
    s = L / im.height; im = im.resize((max(2, int(im.width * s * rnd.uniform(.8, 1.05))), max(2, int(L))), Image.LANCZOS); S = int(2 * L + 4); c = Image.new('RGBA', (S, S)); c.paste(im, (S // 2 - im.width // 2, S // 2 - im.height)); c = c.rotate(ang, Image.BICUBIC); dst.alpha_composite(c, (max(0, int(x - S / 2)), max(0, int(y - S / 2))), (max(0, -int(x - S / 2)), max(0, -int(y - S / 2))))
def twigline(px, x, y, ang, L, w):
    pts = []
    for i in range(int(L)): x -= math.sin(math.radians(ang)); y -= math.cos(math.radians(ang)); ang += rnd.uniform(-1.2, 1.2); q = max(1, w * (1 - .7 * i / L)); px.ellipse((x - q, y - q, x + q, y + q), fill=(92, 78, 58, 255)); pts.append((x, y, ang, i / L))
    return pts
def finish(im, name):
    a = np.asarray(im).astype('f4'); al = a[..., 3:] / 255; col = a[..., :3]; acc = col * al; w = al.copy()
    for r in (4, 16, 64):                         # leaf colour spreads into the empty parts
        b = lambda q: np.dstack([np.asarray(Image.fromarray(q[..., i]).resize((q.shape[1] // r, q.shape[0] // r), Image.BOX).resize((q.shape[1], q.shape[0]), Image.BILINEAR)) for i in range(q.shape[2])]); acc2, w2 = b(col * al), b(al); e = w < .02; acc = np.where(e, acc2, acc); w = np.where(e, w2, w)
    c = np.where(al > .5, col, acc / np.maximum(w, 1e-3)); mean = (col * al).sum((0, 1)) / al.sum(); c = np.where(w < .004, mean, c); Image.fromarray(np.dstack([np.clip(c, 0, 255), al * 255]).astype('u1'), 'RGBA').save(OUT + f'leaf_{name}.png'); print(name, 'cover', float(al.mean()))
def sprays(name, kind):
    out = Image.new('RGBA', (C, C)); H = C // 2
    for cell in range(4):
        im = Image.new('RGBA', (H, H)); px = ImageDraw.Draw(im); n = {'neem': 9, 'broad': 9, 'dry': 9}[kind]; items = []
        for j in range(n):
            a = (j - (n - 1) / 2) * (190 / n) + rnd.uniform(-12, 12); L = H * rnd.uniform(.50, .74) * (1 - abs(a) / 210)
            for x, y, d, t in twigline(px, H / 2 + rnd.uniform(-20, 20), H * .88, a, L, 3.2 if kind != 'dry' else 2.6)[::1]: items.append((x, y, d, t, L))
        rnd.shuffle(items); m = {'neem': 92, 'broad': 170, 'dry': 130}[kind]
        for i, (x, y, d, t, L) in enumerate(items[:m]):
            k = .50 + .62 * i / m                 # later leaves lie on top: lighter
            if t < .12: continue
            if kind == 'neem': put(im, tone(rnd.choice(frond), k * rnd.uniform(.9, 1.1), 1.05, rnd.uniform(-.03, .06)), x, y, d + rnd.choice((-1, 1)) * rnd.uniform(15, 75), H * rnd.uniform(.17, .27))
            elif kind == 'broad': put(im, tone(rnd.choice(leaf[:2] + leaf[3:4] + leaf[5:7] if rnd.random() < .85 else leaf), k * rnd.uniform(.85, 1.12), .9, rnd.uniform(-.06, .03)), x, y, d + rnd.choice((-1, 1)) * rnd.uniform(20, 85), H * rnd.uniform(.12, .19))
            else: put(im, tone(rnd.choice(frond), k * rnd.uniform(.95, 1.2), .72, rnd.uniform(.03, .14)), x, y, d + rnd.choice((-1, 1)) * rnd.uniform(20, 80), H * rnd.uniform(.09, .15))
        out.paste(im, (cell % 2 * H, cell // 2 * H))
    finish(out, name)
sprays('neem', 'neem'); sprays('broad', 'broad'); sprays('dry', 'dry')
# date palm: a stiff rib with narrow single leaflets in a V, spiky ones near the foot
W, L = 512, 1024; S2 = Image.open(D + 'shrub_02/textures/shrub_02_diff_1k.jpg').convert('RGB').crop((530, 370, 625, 840)); im = Image.new('RGBA', (W, L)); px = ImageDraw.Draw(im); blade = lens(S2.convert('RGBA'), .95)
for i in range(150):
    t = i / 150; y = L * (.985 - .93 * t); s = -1 if i % 2 else 1; ln = W * (.10 + .40 * min(1, t / .22)) * (1 - .62 * max(0, t - .5) / .5) * rnd.uniform(.86, 1.06); a = -s * ((62 - 34 * t) + rnd.uniform(-9, 9)); k = rnd.uniform(.72, 1.2); b = tone(blade.resize((max(9, int(ln * .055)), int(ln)), Image.LANCZOS), k * 1.12, 1.25, .04 + (.12 if rnd.random() < .08 else 0)); S = int(2 * ln + 6); c = Image.new('RGBA', (S, S)); c.paste(b, (S // 2 - b.width // 2, S // 2 - b.height)); c = c.rotate(a, Image.BICUBIC); im.alpha_composite(c, (max(0, int(W / 2 - S / 2)), max(0, int(y - S / 2))), (max(0, -int(W / 2 - S / 2)), max(0, -int(y - S / 2))))
for y in range(L): q = 2 + 5 * (y / L); px.line((W / 2 - q, y, W / 2 + q, y), fill=(150 - int(20 * y / L), 142, 88, 255)) if y > L * .03 else None
finish(im, 'palm')
# dry winter grass: thin curved blades, straw with some green
im = Image.new('RGBA', (C, C // 2)); px = ImageDraw.Draw(im)
for cell in range(4):
    for i in range(95):
        x = cell * 256 + 128 + rnd.gauss(0, 26); y = 511.; a = rnd.gauss(0, .28); h = rnd.uniform(150, 470); bend = rnd.uniform(-.004, .004) + a * .003; g = rnd.random(); k = rnd.uniform(.6, 1.1) * (.55 + .45 * i / 95); col = tuple(int(q * k) for q in ((196, 172, 112) if g < .7 else (128, 138, 72))); w0 = rnd.uniform(1.6, 3.2)
        for s in range(int(h / 3)):
            q = w0 * (1 - s * 3 / h) + .5; nx = x + math.sin(a) * 3; ny = y - math.cos(a) * 3; f = .55 + .45 * s * 3 / h; 
            if not cell * 256 + 3 < nx < cell * 256 + 252: break
            px.line((x, y, nx, ny), fill=tuple(int(v * f) for v in col) + (255,), width=max(1, int(q * 1.5))); x, y = nx, ny; a += bend * 3
finish(im, 'grass')
# bark: neem and the others (moss taken out), and the ringed date palm
for f, o, k, q in (('bark_brown_02', 'bark', (1.08, 1., .9), .25), ('palm_tree_bark', 'bark_palm', (.74, .64, .52), .8)):
    a = np.asarray(Image.open(R + f'/data/raw/bark/{f}_diff.jpg').convert('RGB')).astype('f4'); g = a.mean(2, keepdims=True); Image.fromarray(np.clip((g + (a - g) * q) * np.array(k), 0, 255).astype('u1')).save(OUT + o + '.jpg', quality=90); Image.open(R + f'/data/raw/bark/{f}_nor_gl.jpg').convert('RGB').resize((512, 512), Image.LANCZOS).save(OUT + o + '_n.jpg', quality=92)
