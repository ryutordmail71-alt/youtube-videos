"""氷河期の日本地図：Natural Earth（パブリックドメイン）の陸地と水深200mの線から描く目安の地図。
今の地図（k=0）と、海面が下がった地図（k=1。水深200mより浅い所を陸として描き、津軽海峡・対馬海峡は細い海として残す）を作って、k でまぜる。"""
import json, math, os
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

NE = '/home/claude/hyo/ne/'
VIEWS = {
    'jp': (124.0, 150.0, 29.0, 48.0, 2400),
    'kanto': (138.6, 141.0, 34.6, 36.2, 1800),
    'seto': (130.6, 135.6, 32.9, 35.2, 2000),
}
_geo = {}
def load(f, b):
    if f not in _geo: _geo[f] = json.load(open(NE + f + '.json'))['features']
    L0, L1, A0, A1 = b
    out = []
    for ft in _geo[f]:
        geo = ft['geometry']; polys = geo['coordinates'] if geo['type'] == 'MultiPolygon' else [geo['coordinates']]
        for p in polys:
            xs = [c[0] for c in p[0]]; ys = [c[1] for c in p[0]]
            if max(xs) < L0 or min(xs) > L1 or max(ys) < A0 or min(ys) > A1: continue
            out.append(p)
    return out

def size(v):
    L0, L1, A0, A1, Wd = VIEWS[v]
    return Wd, int(Wd * (A1 - A0) / ((L1 - L0) * math.cos(math.radians((A0 + A1) / 2))))

def proj(v, lon, lat):
    L0, L1, A0, A1, Wd = VIEWS[v]; Wd, Hd = size(v)
    return (lon - L0) / (L1 - L0) * Wd, (A1 - lat) / (A1 - A0) * Hd

def mask(v, f):
    Wd, Hd = size(v); m = Image.new('L', (Wd, Hd), 0); d = ImageDraw.Draw(m)
    for p in load(f, VIEWS[v][:4]):
        d.polygon([proj(v, *c) for c in p[0]], fill=255)
        for hole in p[1:]: d.polygon([proj(v, *c) for c in hole], fill=0)
    return m

TSUGARU = [(139.6, 41.33), (140.27, 41.32), (140.6, 41.48), (140.95, 41.66), (141.3, 41.68), (141.8, 41.62)]
TSUSHIMA = [(130.2, 35.6), (129.65, 35.15), (129.15, 34.7), (128.75, 34.2), (128.4, 33.5), (128.0, 32.6), (127.6, 31.6), (127.3, 30.6)]
LAND = np.array([98, 128, 82]); NEWLAND = np.array([170, 150, 104]); DEEP = np.array([14, 40, 78]); SHELF = np.array([46, 104, 160])

def build(v):
    fn = f'/home/claude/hyo/base_{v}.npz'
    if os.path.exists(fn):
        z = np.load(fn); return z['now'], z['ice'], z['coast']
    land = np.asarray(mask(v, 'ne_10m_land'), np.float32) / 255
    deep = mask(v, 'ne_10m_bathymetry_K_200')
    dd = ImageDraw.Draw(deep)
    Wd, Hd = size(v); px = Wd / (VIEWS[v][1] - VIEWS[v][0])
    for line, wdeg in ((TSUGARU, 0.11), (TSUSHIMA, 0.16)):
        dd.line([proj(v, *c) for c in line], fill=255, width=max(3, int(px * wdeg)), joint='curve')
    deep = np.asarray(deep.filter(ImageFilter.GaussianBlur(1.2)), np.float32) / 255
    # 起伏の陰影（ゆるいノイズ）で陸を絵っぽく
    rnd = np.random.default_rng(3)
    nz = Image.fromarray((rnd.random((Hd // 24 + 2, Wd // 24 + 2)) * 255).astype(np.uint8)).resize((Wd, Hd), Image.BICUBIC)
    nz = (np.asarray(nz, np.float32) / 255 - 0.5)[..., None] * 18
    sea_now = SHELF * (1 - deep[..., None]) + DEEP * deep[..., None]
    now = sea_now * (1 - land[..., None]) + (LAND + nz) * land[..., None]
    newl = (1 - deep) * (1 - land)
    ice = now * (1 - newl[..., None]) + (NEWLAND + nz) * newl[..., None]
    ice = ice * (1 - deep[..., None] * 0)
    # 今の海岸線
    lm = Image.fromarray((land * 255).astype(np.uint8))
    edge = np.asarray(lm.filter(ImageFilter.FIND_EDGES).filter(ImageFilter.MaxFilter(3)), np.float32) / 255
    now = np.clip(now, 0, 255).astype(np.uint8); ice = np.clip(ice, 0, 255).astype(np.uint8)
    np.savez(fn, now=now, ice=ice, coast=(edge * 255).astype(np.uint8))
    return now, ice, edge * 255

_c = {}
def view(v, k, cx, cy, span, out, coast=0.0):
    """v:地図の種類 k:0=今 1=氷河期  (cx,cy):中心の経度緯度  span:見せる横幅（度） out:出力の大きさ(px)"""
    if v not in _c: _c[v] = build(v)
    now, ice, edge = _c[v]
    Wd, Hd = size(v); px = Wd / (VIEWS[v][1] - VIEWS[v][0])
    x, y = proj(v, cx, cy); half = span * px / 2
    x0, y0 = int(max(0, min(Wd - 2 * half, x - half))), int(max(0, min(Hd - 2 * half, y - half)))
    s = int(2 * half)
    a = now[y0:y0 + s, x0:x0 + s].astype(np.float32)
    if k > 0: a = a * (1 - k) + ice[y0:y0 + s, x0:x0 + s].astype(np.float32) * k
    if coast > 0:
        e = edge[y0:y0 + s, x0:x0 + s].astype(np.float32)[..., None] / 255 * coast
        a = a * (1 - e * 0.8) + 255 * e * 0.8
    im = Image.fromarray(a.astype(np.uint8)).resize((out, out), Image.BICUBIC)
    def P(lon, lat):
        X, Y = proj(v, lon, lat); return (X - x0) / s * out, (Y - y0) / s * out
    return im, P

if __name__ == '__main__':
    for v in VIEWS: build(v)
    im, P = view('jp', 1, 137, 38.5, 22, 900, coast=1); im.save('/home/claude/hyo/t_jp.png')
    im, P = view('kanto', 1, 139.8, 35.4, 1.4, 900, coast=1); im.save('/home/claude/hyo/t_kanto.png')
    im, P = view('seto', 1, 133.0, 34.2, 4.2, 900, coast=1); im.save('/home/claude/hyo/t_seto.png')
