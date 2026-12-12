"""日本地図（dataofjapan/land の都道府県 geojson）"""
import json, math
import numpy as np
from PIL import Image, ImageDraw
_JP = None
def polys():
    global _JP
    if _JP is None:
        g = json.load(open('/home/claude/dl/japan.geojson')); _JP = []
        for f in g['features']:
            geo = f['geometry']; P = geo['coordinates'] if geo['type'] == 'MultiPolygon' else [geo['coordinates']]
            pid = f['properties']['id']
            for p in P:
                a = np.array(p[0])
                if len(a) > 2: _JP.append((a, pid))
    return _JP
LAT0 = 35.0
def proj(lo, la, cx, cy, s, lo0, la0): return cx + (lo - lo0) * s * math.cos(math.radians(LAT0)), cy - (la - la0) * s
_C = {}
def jmap(W, H, lo0, la0, s, hi=32, sea=(10, 16, 30), land=(40, 50, 66), hil=(90, 110, 150)):
    """lo0,la0 を画面中央に。s：緯度1度あたりのpx。hi：強調する県（32=島根）"""
    k = (W, H, round(lo0, 3), round(la0, 3), round(s, 1), hi)
    if k in _C: return _C[k].copy()
    im = Image.new('RGB', (W, H), sea); d = ImageDraw.Draw(im)
    c = math.cos(math.radians(LAT0))
    for a, pid in polys():
        xs = W / 2 + (a[:, 0] - lo0) * s * c; ys = H / 2 - (a[:, 1] - la0) * s
        if xs.max() < -20 or xs.min() > W + 20 or ys.max() < -20 or ys.min() > H + 20: continue
        if s > 600:
            pts = list(zip(xs.tolist(), ys.tolist()))
        else:
            step = max(1, int(len(xs) / 400)); pts = list(zip(xs[::step].tolist(), ys[::step].tolist()))
        if len(pts) < 3: continue
        d.polygon(pts, fill=hil if pid == hi else land, outline=(150, 170, 205) if pid == hi else (75, 88, 108))
    if len(_C) > 60: _C.clear()
    _C[k] = im; return im.copy()
def P(lo, la, W, H, lo0, la0, s):
    c = math.cos(math.radians(LAT0)); return W / 2 + (lo - lo0) * s * c, H / 2 - (la - la0) * s
