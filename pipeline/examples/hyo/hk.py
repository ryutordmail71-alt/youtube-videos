import eng
from eng import *
from hz import draw_horse, overlay
import hmap, random

PJ = 'hyoga-nihon/'
Z, K = 3, 13
GREEN = (140, 240, 122); BLUE = (170, 205, 255)
exec(open('/home/claude/hyo/skparts.py').read())

_bub = {}
def bubble(name, r):
    key = (name, r)
    if key not in _bub:
        im = photo(PJ + name, (2 * r, 2 * r), 0, (1.0, 1.0), 1, _FOCUS.get(name, (0.5, 0.5)))
        m = Image.new('L', (2 * r, 2 * r), 0); ImageDraw.Draw(m).ellipse((0, 0, 2 * r - 1, 2 * r - 1), fill=255)
        o = Image.new('RGBA', (2 * r + 16, 2 * r + 16), (0, 0, 0, 0)); d = ImageDraw.Draw(o)
        d.ellipse((0, 0, 2 * r + 15, 2 * r + 15), fill=(255, 255, 255, 255))
        o.paste(im, (8, 8), m); _bub[key] = o
    return _bub[key]
_FOCUS = {'higuma.jpg': (0.45, 0.3), 'tsuki.jpg': (0.6, 0.5), 'naumann.jpg': (0.5, 0.5)}

def prog(L, t, frac=0.85):
    return ease((t - L['t0']) / max(0.3, (L['t1'] - L['t0']) * frac))

def kval(L, t):
    k = L.get('k', 0)
    if isinstance(k, tuple): return k[0] + (k[1] - k[0]) * prog(L, t)
    return k

def cam(L, t):
    a = L['map']; b = L.get('map2')
    if not b: return a
    u = prog(L, t, 0.9)
    return (a[0],) + tuple(x + (y - x) * u for x, y in zip(a[1:], b[1:]))

def lab(d, xy, s, sz, col=(255, 255, 255), al=255):
    d.text(xy, s, font=font(sz), fill=col + (al,), anchor='mm', stroke_width=max(3, sz // 9), stroke_fill=(10, 20, 35, al))

def map_window(t, L, size):
    w = size[0]
    v, cx, cy, span = cam(L, t)
    k = kval(L, t)
    im, P = hmap.view(v, k, cx, cy, span, w, coast=min(1, k * 1.5) if L.get('coast', True) else 0)
    im = im.convert('RGBA'); ov = Image.new('RGBA', im.size, (0, 0, 0, 0)); d = ImageDraw.Draw(ov)
    lt = t - L['t0']
    if L.get('river'):
        pts = [P(*c) for c in L['river']]
        u = prog(L, t, 0.7); n = max(2, int(len(pts) * u + 1))
        seg = pts[:n]
        d.line(seg, fill=(60, 150, 235, 255), width=max(8, w // 60), joint='curve')
        d.line(seg, fill=(130, 200, 255, 255), width=max(3, w // 160), joint='curve')
    if L.get('glow'):
        pts = [P(*c) for c in L['glow']]
        al = int(150 + 100 * math.sin(lt * 6))
        d.line(pts, fill=(255, 90, 80, al), width=max(10, w // 45), joint='curve')
    if L.get('arrow'):  # 対馬暖流の矢印（入れない）
        (x0, y0), (x1, y1) = [P(*c) for c in L['arrow']]
        u = prog(L, t, 0.5); xe, ye = x0 + (x1 - x0) * u, y0 + (y1 - y0) * u
        d.line((x0, y0, xe, ye), fill=(255, 140, 80, 255), width=w // 45)
        ang = math.atan2(ye - y0, xe - x0); s = w / 22
        d.polygon([(xe + math.cos(ang) * s, ye + math.sin(ang) * s), (xe + math.cos(ang + 2.4) * s, ye + math.sin(ang + 2.4) * s), (xe + math.cos(ang - 2.4) * s, ye + math.sin(ang - 2.4) * s)], fill=(255, 140, 80, 255))
        if lt > 0.9:
            cxm, cym = xe + math.cos(ang) * s * 2, ye + math.sin(ang) * s * 2; r = w / 20
            d.line((cxm - r, cym - r, cxm + r, cym + r), fill=(255, 255, 255, 255), width=w // 60)
            d.line((cxm - r, cym + r, cxm + r, cym - r), fill=(255, 255, 255, 255), width=w // 60)
    for it in L.get('labels', []):
        lon, lat, s = it[:3]; sz = it[3] if len(it) > 3 else w // 16
        a = int(255 * ease(lt / 0.3))
        lab(d, P(lon, lat), s, sz, it[4] if len(it) > 4 else (255, 255, 255), a)
    im.alpha_composite(ov)
    for i, it in enumerate(L.get('bubbles', [])):
        lon, lat, name, txt = it
        u = ease((lt - i * 0.35) / 0.3)
        if u <= 0: continue
        r = int(w * 0.13 * (0.6 + 0.4 * u))
        b = bubble(name, r); x, y = P(lon, lat)
        im.alpha_composite(b, (int(x - b.width / 2), int(y - b.height / 2)))
        d2 = ImageDraw.Draw(im); lab(d2, (x, y + r + w // 28), txt, w // 17)
    return im.convert('RGB')

def window_content(t, L, size):
    w, h = size; lt = t - L['t0']
    if 'map' in L:
        im = map_window(t, L, size)
    else:
        name = L.get('img')
        im = photo(PJ + name, size, lt, L.get('zoom', (1.0, 1.10)), 6, L.get('focus', (0.5, 0.5)))
    fx = L.get('fx')
    if fx:
        ov = Image.new('RGBA', size, (0, 0, 0, 0)); d = ImageDraw.Draw(ov)
        if fx == 'count': fx_count(d, w, h, t, L)
        elif fx == 'snow': fx_snow(d, w, h, t, L.get('few', False))
        elif fx == 'bars': fx_bars(d, w, h, lt, L['bars'])
        elif fx == 'layers': fx_layers(d, w, h, lt, L['stage'])
        im = im.convert('RGBA'); im.alpha_composite(ov); im = im.convert('RGB')
    if L.get('flash') and lt < 0.12:
        im = Image.blend(im, Image.new('RGB', size, 'white'), 0.5)
    return im

def fx_snow(d, w, h, t, few):
    rnd = random.Random(7); n = 12 if few else 90
    for i in range(n):
        x = (rnd.random() * w + math.sin(t + i) * 20) % w; sp = rnd.uniform(0.5, 1.2)
        y = (rnd.random() * h + t * 120 * sp) % h; r = rnd.uniform(3, 7)
        d.ellipse((x - r, y - r, x + r, y + r), fill=(255, 255, 255, 220))

def fx_bars(d, w, h, lt, rows):
    d.rectangle((0, 0, w, h), fill=(6, 12, 24, 225))
    fs = int(h * 0.07); mx = max(r[1] for r in rows)
    x0, x1 = w * 0.18, w * 0.82; base = h * 0.78
    n = len(rows); bw = (x1 - x0) / n * 0.55
    for i, (lab_, v, txt, col) in enumerate(rows):
        cx = x0 + (i + 0.5) * (x1 - x0) / n
        k = ease(min(1, max(0, (lt - i * 0.3) / 0.6)))
        top = base - (h * 0.5) * v / mx * k
        d.rounded_rectangle((cx - bw / 2, top, cx + bw / 2, base), int(bw * 0.12), fill=col + (255,))
        d.text((cx, top - fs * 0.7), txt, font=font(fs), fill=(255, 255, 255, 255), anchor='mm', stroke_width=4, stroke_fill=(0, 0, 0, 255))
        d.text((cx, base + fs * 0.8), lab_, font=font(int(fs * 0.75)), fill=(220, 225, 235, 255), anchor='mm')

def sea_level(lines, t):
    """HUD 用：いまの海面（0〜-120m）"""
    last = 0.0
    for L in lines:
        if t < L['t0']: break
        if 'map' in L and 'k' in L:
            last = kval(L, min(t, L['t1'] + 5))
        elif 'kS' in L: last = L['kS']
    return last

def hud(d, x0, y0, x1, y1, k, sz, q=False):
    d.rounded_rectangle((x0, y0, x1, y1), 26, fill=(6, 10, 18), outline=(70, 110, 160), width=5)
    w = x1 - x0; r1 = y0 + (y1 - y0) * 0.36; r2 = y0 + (y1 - y0) * 0.76
    S = -120 * k
    text_c(d, (x0 + w * 0.5, r1), '海面 ' + ('???m' if q else ('±0m' if S > -0.5 else f'{int(round(S))}m')), sz, fill=(140, 200, 255) if S > -60 else (255, 190, 120), stroke=0)
    era = '今' if k < 0.02 else '約2万年前'
    text_c(d, (x0 + w * 0.3, r2), era, int(sz * 0.62), fill=(190, 200, 215), stroke=0)
    text_c(d, (x0 + w * 0.72, r2), '陸 ' + ('ふつう' if k < 0.3 else '広がる'), int(sz * 0.62), fill=(200, 175, 120), stroke=0)

def fx_layers(d, w, h, lt, stage):
    """日本海の断面（イメージ）：上に塩の少ない軽い水、下は混ざらず酸素がなくなる"""
    d.rectangle((0, 0, w, h), fill=(6, 12, 24, 235))
    x0, x1, y0, y1 = w * 0.12, w * 0.88, h * 0.26, h * 0.8
    d.text((w / 2, h * 0.17), '日本海の断面（イメージ）', font=font(int(h * 0.045)), fill=(200, 210, 225, 255), anchor='mm')
    d.polygon([(x0, y0), (x1, y0), (x1 - w * 0.06, y1), (x0 + w * 0.06, y1)], fill=(30, 70, 120, 255))
    ym = y0 + (y1 - y0) * 0.28
    if stage >= 1:
        k = ease(lt / 0.8) if stage == 1 else 1
        d.rectangle((x0, y0, x1, y0 + (ym - y0) * k), fill=(120, 200, 235, 255))
        d.text((w / 2, (y0 + ym) / 2), '塩の少ない水', font=font(int(h * 0.05)), fill=(10, 40, 70, int(255 * k)), anchor='mm')
    if stage >= 2:
        for i in range(3):
            x = x0 + (x1 - x0) * (0.25 + i * 0.25); yy = ym + 70
            d.line((x, yy + 60, x, yy), fill=(255, 255, 255, 220), width=8)
            d.polygon([(x - 18, yy + 8), (x + 18, yy + 8), (x, yy - 18)], fill=(255, 255, 255, 220))
            r = 26; cy = ym + 12
            d.line((x - r, cy - r, x + r, cy + r), fill=(255, 110, 100, 255), width=8)
            d.line((x - r, cy + r, x + r, cy - r), fill=(255, 110, 100, 255), width=8)
    if stage >= 3:
        k = ease(lt / 1.0) if stage == 3 else 1
        ybot = y1 - (y1 - ym) * 0.45
        d.polygon([(x0 + w * 0.03, ybot), (x1 - w * 0.03, ybot), (x1 - w * 0.06, y1), (x0 + w * 0.06, y1)], fill=(40, 20, 50, int(255 * k)))
        d.text((w / 2, (ybot + y1) / 2), '酸素なし', font=font(int(h * 0.06)), fill=(255, 130, 130, int(255 * k)), anchor='mm')
