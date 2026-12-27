"""Draws baked tiles from above for checking: python tools/topview.py x z r out.png"""
import sys, struct, numpy as np, zstandard; from PIL import Image, ImageDraw; from geo import *
x, z, r = map(int, sys.argv[1:4]); s = 4 if r < 3 else 3; w = (2 * r + 1) * T * s; im = Image.new('RGB', (w, w), (90, 90, 90)); d = ImageDraw.Draw(im)
C = [(150, 130, 100), (60, 60, 64), (100, 98, 95), (190, 180, 165), (140, 110, 75), (230, 200, 60), (90, 130, 60), (200, 180, 130), (120, 100, 90), (255, 255, 255), (170, 165, 160), (50, 60, 40), (255, 210, 0)]; S_ = [(235, 220, 200), (200, 200, 230), (240, 170, 150), (255, 110, 100), (180, 150, 220), (150, 170, 180), 0, (160, 60, 50), 0, (120, 120, 160)]
for a in range(x - r, x + r + 1):
    for b in range(z - r, z + r + 1):
        try: f = open(f'{OUT}t/{a}_{b}.bin', 'rb').read()
        except FileNotFoundError: continue
        n = struct.unpack('<I', f[:4])[0]; q = zstandard.decompress(f[4:], max_output_size=n); o = 0; ox, oz = (a - x + r) * T, (b - z + r) * T
        for uv in (0, 1, 0):
            nv, ni = struct.unpack_from('<II', q, o); o += 8
            if not nv: continue
            p = np.frombuffer(q, 'f4', nv * 3, o).reshape(-1, 3); o += nv * 24; c = np.frombuffer(q, 'u1', nv * 4, o).reshape(-1, 4); o += nv * 4; i = np.frombuffer(q, 'u4', ni, o).reshape(-1, 3); o += ni * 4 + (nv * 16 if uv else 0)
            for t in i:
                v = p[t]; m = c[t[0]]
                if uv and m[0] == 6: col = S_[0] if m[3] != 1 else None
                elif uv: col = S_[m[0]]
                else: col = C[m[0]]
                if col: d.polygon([((v_[0] + ox) * s, (v_[2] + oz) * s) for v_ in v], fill=col, outline=col if uv else None)
        nw = struct.unpack_from('<I', q, o)[0]; o += 4 + nw * 12; nk = struct.unpack_from('<I', q, o)[0]; o += 4
        for k in range(nk):
            m = struct.unpack_from('<I', q, o)[0]; o += 4; A = np.frombuffer(q, 'f4', m * 16, o).reshape(-1, 16); o += m * 64
            if k >= 10:
                for t in A: X, Z = (t[3] + ox) * s, (t[11] + oz) * s; d.ellipse((X - 3, Z - 3, X + 3, Z + 3), fill=(0, 110, 0) if k in (12, 13, 14, 15, 16) else (220, 0, 220) if k < 12 else (0, 90, 255))
im.save(sys.argv[4])
