"""Shared numbers: true-scale local map in metres. x = east, z = south, y = up. Centre: Badi Chaupar."""
import os, numpy as np, pyproj
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'); RAW = ROOT + '/data/raw/'; WORK = ROOT + '/data/work/'; OUT = ROOT + '/city/'
LAT0, LON0 = 26.92258, 75.82671; S, W, N, E = 26.75, 75.65, 27.05, 75.95
_t = pyproj.Transformer.from_crs(4326, f'+proj=tmerc +lat_0={LAT0} +lon_0={LON0} +k=1 +datum=WGS84 +units=m', always_xy=True)
def xz(lon, lat): x, n = _t.transform(lon, lat); return np.asarray(x), -np.asarray(n)
def lonlat(x, z): return _t.transform(x, -np.asarray(z), direction='INVERSE')
T = 256; CELL = 8; IX0, IX1, IZ0, IZ1 = -68, 47, -54, 74          # tiles that lie wholly inside the data
GX0, GZ0 = IX0 * T, IZ0 * T; GW, GH = (IX1 - IX0 + 1) * T // CELL + 1, (IZ1 - IZ0 + 1) * T // CELL + 1; BASE = 400.0
def height(H, x, z):
    """height on the exact triangles the game draws (cells split from low-x low-z to high-x high-z)"""
    fx = np.clip((np.asarray(x) - GX0) / CELL, 0, GW - 1.001); fz = np.clip((np.asarray(z) - GZ0) / CELL, 0, GH - 1.001); i, j = fx.astype(int), fz.astype(int); u, v = fx - i, fz - j
    a, b, c, d = H[j, i], H[j, i + 1], H[j + 1, i], H[j + 1, i + 1]
    return np.where(u >= v, a + (b - a) * u + (d - b) * v, a + (d - c) * u + (c - a) * v)
