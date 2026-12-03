"""東海道の地図（日本地図は dataofjapan/land の都道府県 geojson から描く）"""
import json, math, os
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
LON0, LON1, LAT0, LAT1 = 133.0, 141.5, 33.0, 38.2
K = 800; CX = math.cos(math.radians(35))
BW, BH = int((LON1 - LON0) * CX * K), int((LAT1 - LAT0) * K)
def P(lon, lat): return ((lon - LON0) * CX * K, (LAT1 - lat) * K)
# 東海道本線の駅（営業キロ）。表示するのは name があるものだけ
ST = [(0.0, 139.767, 35.681, '東京'), (28.8, 139.622, 35.466, '横浜'), (51.1, 139.487, 35.339, None), (83.9, 139.155, 35.256, '小田原'), (104.6, 139.078, 35.104, '熱海'),
      (126.2, 138.859, 35.102, None), (146.2, 138.661, 35.161, None), (180.2, 138.389, 34.972, '静岡'), (229.3, 138.014, 34.769, None), (257.1, 137.734, 34.704, '浜松'),
      (293.6, 137.381, 34.763, '豊橋'), (366.0, 136.882, 35.171, '名古屋'), (396.3, 136.759, 35.409, '岐阜'), (410.0, 136.613, 35.367, None), (445.9, 136.290, 35.315, '米原'),
      (476.1, 136.088, 35.128, None), (491.2, 135.962, 35.022, None), (503.8, 135.866, 35.003, None), (513.6, 135.758, 34.985, '京都'), (556.4, 135.496, 34.702, '大阪')]
TOTAL_KM = 556.4
def pos(km):
    km = max(0, min(TOTAL_KM, km))
    for (a, x0, y0, _), (b, x1, y1, _) in zip(ST, ST[1:]):
        if km <= b:
            u = (km - a) / (b - a); return x0 + (x1 - x0) * u, y0 + (y1 - y0) * u
    return ST[-1][1], ST[-1][2]
_BASE = {}
def base():
    if 'b' in _BASE: return _BASE['b']
    cache = '/home/claude/tko/base_map.png'
    if os.path.exists(cache):
        _BASE['b'] = Image.open(cache).convert('RGB'); _BASE['hl'] = {k: Image.open(f'/home/claude/tko/hl_{k}.png') for k in ('shizuoka', 'aichi')}; return _BASE['b']
    g = json.load(open('/home/claude/dl/ne_japan.geojson'))
    y = np.linspace(0, 1, BH)[:, None, None]; sea = np.array((16, 34, 58), np.float32) * (1 - y) + np.array((10, 22, 42), np.float32) * y
    im = Image.fromarray(np.broadcast_to(sea, (BH, BW, 3)).astype(np.uint8)); land = Image.new('L', (BW, BH), 0); ld = ImageDraw.Draw(land)
    hl = {'shizuoka': Image.new('L', (BW, BH), 0), 'aichi': Image.new('L', (BW, BH), 0)}
    polys = []
    for f in g['features']:
        name = f['properties']['nam_ja']; gm = f['geometry']; cs = gm['coordinates'] if gm['type'] == 'MultiPolygon' else [gm['coordinates']]
        for poly in cs:
            ring = poly[0]
            if not any(LON0 - 1 < lo < LON1 + 1 and LAT0 - 1 < la < LAT1 + 1 for lo, la in ring[::max(1, len(ring) // 20)]): continue
            pts = [P(lo, la) for lo, la in ring]; ld.polygon(pts, fill=255); polys.append(pts)
            if name == '静岡県': ImageDraw.Draw(hl['shizuoka']).polygon(pts, fill=255)
            if name == '愛知県': ImageDraw.Draw(hl['aichi']).polygon(pts, fill=255)
    # 海岸の光
    glow = land.filter(ImageFilter.GaussianBlur(18)); im.paste((40, 90, 130), (0, 0), glow.point(lambda v: int(v * 0.5)))
    yy = np.linspace(0, 1, BH)[:, None]; xx = np.linspace(0, 1, BW)[None, :]
    lc = np.stack([58 + 14 * xx + 0 * yy, 74 + 10 * yy + 0 * xx, 66 + 0 * xx + 0 * yy], -1)
    im.paste(Image.fromarray(np.broadcast_to(lc, (BH, BW, 3)).astype(np.uint8)), (0, 0), land)
    d = ImageDraw.Draw(im)
    for f in json.load(open('/home/claude/dl/jp_lakes.geojson'))['features']:
        gm = f['geometry']; cs = gm['coordinates'] if gm['type'] == 'MultiPolygon' else [gm['coordinates']]
        for poly in cs: d.polygon([P(lo, la) for lo, la in poly[0]], fill=(22, 46, 76))
    for pts in polys: d.line(pts + [pts[0]], fill=(112, 128, 120), width=3)
    im.save(cache); [hl[k].save(f'/home/claude/tko/hl_{k}.png') for k in hl]
    _BASE['b'] = im; _BASE['hl'] = hl; return im
class Cam:
    def __init__(s, lon, lat, z): s.lon, s.lat, s.z = lon, lat, z
    def box(s, W, H):
        cx, cy = P(s.lon, s.lat); w, h = W / s.z, H / s.z
        cx = min(max(cx, w / 2), BW - w / 2); cy = min(max(cy, h / 2), BH - h / 2); return cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2
    def scr(s, lon, lat, W, H):
        x0, y0, _, _ = s.box(W, H); bx, by = P(lon, lat); return (bx - x0) * s.z, (by - y0) * s.z
def render(cam, W, H, hl=None, hla=0.0, night=0.0):
    b = base(); x0, y0, x1, y1 = cam.box(W, H)
    im = b.resize((W, H), Image.BILINEAR, box=(x0, y0, x1, y1))
    if hl and hla > 0.01:
        m = _BASE['hl'][hl].resize((W, H), Image.BILINEAR, box=(x0, y0, x1, y1)); im.paste((215, 150, 70), (0, 0), m.point(lambda v: int(v * 0.45 * hla)))
    if night > 0.01:
        ov = Image.new('RGB', (W, H), (8, 12, 40)); im = Image.blend(im, ov, 0.55 * night)
    return im
def walker(d, x, y, s, t, moving=True, col=(255, 90, 70)):
    """歩く人のピクトグラム（丸い札の中）"""
    d.ellipse((x - s, y - s, x + s, y + s), fill=(255, 255, 255, 245), outline=col + (255,), width=max(3, int(s * 0.12)))
    c = (30, 34, 44, 255); h = s * 1.3; ph = math.sin(t * 7) if moving else 1.0
    w = max(4, int(s * 0.17)); hip = (x - h * 0.02, y + h * 0.1); neck = (x + h * 0.05, y - h * 0.2)
    hx, hy = x + h * 0.08, y - h * 0.38; r = h * 0.11; d.ellipse((hx - r, hy - r, hx + r, hy + r), fill=c)
    d.line((neck, hip), fill=c, width=int(w * 1.3))
    for sg in (1, -1):
        a = 0.55 * ph * sg; kx, ky = hip[0] + math.sin(a) * h * 0.2, hip[1] + math.cos(a) * h * 0.2
        d.line((hip, (kx, ky), (kx + math.sin(a * 0.6) * h * 0.2, ky + h * 0.19)), fill=c, width=w, joint='curve')
        a2 = -0.6 * ph * sg; ex, ey = neck[0] + math.sin(a2) * h * 0.16, neck[1] + math.cos(a2) * h * 0.16
        d.line((neck, (ex, ey), (ex + math.sin(a2 + 0.6) * h * 0.14, ey + h * 0.1)), fill=c, width=int(w * 0.85), joint='curve')
