"""平らな地球：描画部品（平らな地球の地図・円盤・終了画面）"""
import math, json
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from prnd import Fo, Fb, PALE, GREY, alpha_text
F = '/home/claude/flt'
R_KM = 20000.0
def proj(lat, lon, size):
    """北極を中心にした正距方位図法：北極から南へ1度 = 111.1km、南極の端 = 半径 20,000km"""
    r = (90 - lat) / 180 * (size / 2); a = math.radians(lon)
    return size / 2 + r * math.sin(a), size / 2 + r * math.cos(a)
_TEX = {}
def flatmap(size=1600):
    if size in _TEX: return _TEX[size]
    s2 = size * 2; im = Image.new('RGBA', (s2, s2), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    yy, xx = np.mgrid[0:s2, 0:s2]; r = np.hypot(xx - s2 / 2, yy - s2 / 2) / (s2 / 2)
    oc = np.zeros((s2, s2, 4), np.uint8); oc[..., 0] = 18 + 20 * r; oc[..., 1] = 70 + 40 * r; oc[..., 2] = 140 + 40 * r; oc[..., 3] = (r <= 1) * 255
    im = Image.fromarray(oc, 'RGBA'); d = ImageDraw.Draw(im)
    gj = json.load(open(f'{F}/land.geojson'))
    for ft in gj['features']:
        g = ft['geometry']; polys = g['coordinates'] if g['type'] == 'MultiPolygon' else [g['coordinates']]
        for poly in polys:
            ring = poly[0]; lats = [p[1] for p in ring]
            ant = min(lats) < -60
            pts = []
            for i in range(len(ring) - 1):
                (lo0, la0), (lo1, la1) = ring[i], ring[i + 1]
                n = max(1, int(abs(lo1 - lo0) / 2))
                for k in range(n): pts.append(proj(la0 + (la1 - la0) * k / n, lo0 + (lo1 - lo0) * k / n, s2))
            if ant:   # 南極は、ふちをぐるりと囲む白い氷の輪にする
                continue
            mlat = sum(lats) / len(lats)
            col = (104, 150, 82, 255) if mlat < 62 else (205, 215, 220, 255)
            d.polygon(pts, fill=col)
    # 南極の氷の輪（南緯60度より南 → 半径の約83%から外）
    ring = Image.new('L', (s2, s2), 0); rd = ImageDraw.Draw(ring)
    rd.ellipse((0, 0, s2 - 1, s2 - 1), fill=255); ri = s2 / 2 * (90 + 72) / 180; rd.ellipse((s2 / 2 - ri, s2 / 2 - ri, s2 / 2 + ri, s2 / 2 + ri), fill=0)
    im.paste((236, 242, 250, 255), (0, 0), ring)
    tex = im.resize((size, size), Image.LANCZOS)
    tex = tex.filter(ImageFilter.UnsharpMask(2, 60))
    _TEX[size] = tex; return tex
def latpx(lat, size): return (90 - lat) / 180 * (size / 2)
_DV = {}
def disk(im, cx, cy, rx, ratio=0.42, th=40, rot=0.0, a=1.0, tex=None, glow=True):
    """円盤を斜めから見た絵。rx：横の半径、ratio：縦のつぶれ、th：厚さ(px)、rot：回転(度)"""
    if a <= 0.01: return
    key = (int(rx), round(ratio, 3), int(th), round(rot, 1))
    if key not in _DV:
        size = int(rx * 2); t = (tex or flatmap(1600)).rotate(rot, resample=Image.BICUBIC).resize((size, max(2, int(size * ratio))), Image.LANCZOS)
        H = t.height + int(th) + 4; L = Image.new('RGBA', (size, H), (0, 0, 0, 0)); d = ImageDraw.Draw(L)
        for k in range(int(th), 0, -1):   # 側面（岩の層）
            c = int(70 + 50 * (1 - k / max(1, th))); d.ellipse((0, k, size - 1, k + t.height - 1), fill=(c, int(c * 0.72), int(c * 0.5), 255))
        L.alpha_composite(t, (0, 0)); _DV[key] = L
        if len(_DV) > 60: _DV.pop(next(iter(_DV)))
    L = _DV[key]
    if glow:
        g = Image.new('L', im.size, 0); ImageDraw.Draw(g).ellipse((cx - rx * 1.08, cy - rx * ratio * 1.2, cx + rx * 1.08, cy + rx * ratio * 1.2 + th), fill=int(60 * a))
        im.paste((90, 150, 230), (0, 0), g.filter(ImageFilter.GaussianBlur(40)))
    m = L.getchannel('A') if a >= 0.99 else L.getchannel('A').point(lambda v: int(v * a))
    im.paste(L.convert('RGB'), (int(cx - rx), int(cy - rx * ratio / 1 * 1.0 / 1 - 0) if False else int(cy - L.height / 2 + th / 2)), m)
def disk_pt(cx, cy, rx, ratio, r_frac, ang_deg, rot=0.0, th=0):
    """円盤の上の点（中心からの割合 r_frac、方位）→ 画面の位置"""
    a = math.radians(ang_deg + rot)
    return cx + rx * r_frac * math.sin(a), cy + rx * ratio * r_frac * math.cos(a)
# ---- 終了画面 ----
def endscreen(im, t, a=1.0):
    W, H = im.size; d = ImageDraw.Draw(im, 'RGBA')
    fw = int(W * 0.45); fh = int(fw * 9 / 16); fx = int(W * 0.08); fy = int((H - fh) / 2)
    d.rounded_rectangle((fx - 4, fy - 4, fx + fw + 4, fy + fh + 4), 16, outline=PALE + (int(255 * a),), width=6)
    d.rounded_rectangle((fx, fy, fx + fw, fy + fh), 12, fill=(0, 0, 0, int(110 * a)))
    alpha_text(im, (fx, fy - 60), '次に見るならコレ ▶', Fo(64), PALE, a, anchor='lm')
    r = int(H * 0.25 / 2); ccx = int(W * 0.76); ccy = int(H / 2)
    rr = r + 6 + 4 * math.sin(t * 2.5)
    d.ellipse((ccx - rr, ccy - rr, ccx + rr, ccy + rr), outline=PALE + (int(255 * a),), width=6); d.ellipse((ccx - r, ccy - r, ccx + r, ccy + r), fill=(0, 0, 0, int(110 * a)))
    alpha_text(im, (ccx, ccy + r + 70), 'チャンネル登録', Fo(60), PALE, a)
    alpha_text(im, (W / 2, H - 70), 'ご視聴ありがとうございました', Fb(34), GREY, a, sw=0)
