import eng
from eng import *
from hz import draw_horse, overlay
import random

PJ = 'shinkai-totatsu/'
Z, K = 3, 13
GREEN = (140, 240, 122); BLUE = (170, 205, 255)

def state_at(lines, t, key, default):
    prev = None
    for L in lines:
        if key in L and prev is None: prev = L[key]
    if prev is None: prev = default
    for L in lines:
        if t < L['t0']: return prev
        if key not in L: continue
        v = L[key]
        if v is None or prev is None or L.get('hold'):
            prev = v
            if t <= L['t1']: return prev
            continue
        if t <= L['t1']:
            x = ease((t - L['t0']) / max(0.3, (L['t1'] - L['t0']) * 0.8)); return prev + (v - prev) * x
        prev = v
    return prev

def water_col(D):
    stops = [(0, (40, 125, 175)), (200, (18, 70, 120)), (1000, (6, 24, 52)), (4000, (3, 10, 26)), (11000, (2, 5, 14))]
    for (d0, c0), (d1, c1) in zip(stops, stops[1:]):
        if D <= d1:
            k = (D - d0) / (d1 - d0); return tuple(int(a + (b - a) * k) for a, b in zip(c0, c1))
    return stops[-1][1]

def water(size, D, t):
    w, h = size
    c = water_col(D); top = water_col(max(0, D - 150))
    a = np.zeros((h, w, 3), np.float32)
    g = np.linspace(0, 1, h)[:, None]
    a[:] = (np.array(top) * (1 - g) + np.array(c) * g)[:, None, :] if False else (np.array(top)[None, None, :] * (1 - g[..., None]) + np.array(c)[None, None, :] * g[..., None])
    im = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).convert('RGBA')
    ov = Image.new('RGBA', size, (0, 0, 0, 0)); d = ImageDraw.Draw(ov)
    if D > 600:  # 船のライトの光
        for i in range(6):
            r = w * (0.55 - i * 0.07)
            d.ellipse((w / 2 - r, h * 0.62 - r * 0.7, w / 2 + r, h * 0.62 + r * 0.7), fill=(120, 170, 200, 10 + i * 4))
    rnd = random.Random(5)
    for i in range(70):  # マリンスノー（下に進むので、粒は上へ流れる）
        x = rnd.random() * w; sp = rnd.uniform(0.6, 1.4)
        y = (rnd.random() * h - t * 90 * sp) % h
        r = rnd.uniform(1.5, 4)
        al = 170 if D > 600 else 90
        d.ellipse((x - r, y - r, x + r, y + r), fill=(220, 230, 240, al))
    im.alpha_composite(ov)
    return im.convert('RGB')

def grade(im, D):
    k = max(0.0, min(1.0, D / 3000)) * 0.4
    a = np.asarray(im).astype(np.float32)
    a = a * (1 - k) + np.array([10, 30, 60]) * k
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))

def fx_count(d, w, h, t, L):
    if t >= L['t1']:
        n = 3 - int(t - L['t1'])
        if n >= 1:
            k = (t - L['t1']) % 1
            d.text((w / 2, h / 2), str(n), font=font(int(h * 0.45 * (1.15 - 0.15 * ease(k * 3)))), fill=(255, 255, 255, 255), stroke_width=14, stroke_fill=(0, 0, 0, 255), anchor='mm')

def fx_moon(d, w, h, lt):
    d.rectangle((0, 0, w, h), fill=(6, 10, 22, 225))
    fs = int(h * 0.075)
    for cx, col, n, lab, sub in ((w * 0.3, (215, 215, 205), 12, '月', '12人'), (w * 0.7, (40, 110, 190), 3, '海の底', '3人')):
        r = w * 0.13
        d.ellipse((cx - r, h * 0.36 - r, cx + r, h * 0.36 + r), fill=col + (255,))
        d.text((cx, h * 0.36), lab, font=font(int(fs * (0.8 if len(lab) > 1 else 1))), fill=(20, 20, 30, 255) if lab == '月' else (255, 255, 255, 255), anchor='mm')
        k = min(n, int(lt / 0.12) + 1)
        for i in range(k):
            col_i, row = i % 4, i // 4
            x = cx - 1.5 * w * 0.06 + col_i * w * 0.06; y = h * 0.6 + row * h * 0.075
            d.ellipse((x - w * 0.02, y - w * 0.02, x + w * 0.02, y + w * 0.02), fill=(255, 255, 255, 240))
        d.text((cx, h * 0.86), sub, font=font(fs), fill=(255, 255, 255, 255), anchor='mm', stroke_width=4, stroke_fill=(0, 0, 0, 255))
    d.text((w / 2, h * 0.13), '2012年まで', font=font(int(fs * 0.7)), fill=(200, 210, 225, 255), anchor='mm')

def fx_crack(d, w, h, lt):
    k = min(1, lt / 0.6)
    rnd = random.Random(9); cx, cy = w * 0.58, h * 0.42
    for i in range(9):
        ang = rnd.random() * 6.28; x, y = cx, cy
        L = (0.25 + rnd.random() * 0.35) * w * k
        segs = 6
        for s in range(segs):
            ang += rnd.uniform(-0.5, 0.5)
            nx, ny = x + math.cos(ang) * L / segs, y + math.sin(ang) * L / segs
            d.line((x, y, nx, ny), fill=(235, 245, 255, 230), width=max(2, 7 - s))
            x, y = nx, ny

def fx_dust(d, w, h, lt):
    rnd = random.Random(4)
    for i in range(40):
        x0 = rnd.random() * w; y0 = h * (0.75 + rnd.random() * 0.25)
        sp = rnd.uniform(0.5, 1.2)
        r = (40 + 160 * min(1, lt * 0.35 * sp)) * rnd.uniform(0.6, 1.3)
        y = y0 - min(1, lt * 0.3 * sp) * h * 0.45
        d.ellipse((x0 - r, y - r * 0.8, x0 + r, y + r * 0.8), fill=(190, 180, 155, 40))
    d.rectangle((0, h * 0.85, w, h), fill=(120, 110, 90, 160))

def fx_bars(d, w, h, lt):
    d.rectangle((0, 0, w, h), fill=(6, 10, 22, 225))
    fs = int(h * 0.06)
    rows = [('降りる', 287, '4時間47分', (90, 150, 255)), ('底にいた', 20, '20分', (255, 90, 90)), ('帰る', 195, '3時間15分', (90, 150, 255))]
    x0, x1 = w * 0.31, w * 0.62
    for i, (lab, mins, txt, col) in enumerate(rows):
        y = h * (0.3 + i * 0.2)
        k = ease(min(1, max(0, (lt - i * 0.25) / 0.6)))
        d.text((w * 0.29, y), lab, font=font(int(fs * 0.85)), fill=(220, 225, 235, 255), anchor='rm')
        bw = (x1 - x0) * mins / 287 * k
        d.rounded_rectangle((x0, y - fs * 0.45, x0 + max(10, bw), y + fs * 0.45), int(fs * 0.3), fill=col + (255,))
        d.text((x0 + max(10, bw) + 14, y), txt, font=font(int(fs * 0.9)), fill=(255, 255, 255, 255), anchor='lm', stroke_width=3, stroke_fill=(0, 0, 0, 255))

def fx_timeline(d, w, h, lt, upto=2012):
    d.rectangle((0, 0, w, h), fill=(6, 10, 22, 225))
    fs = int(h * 0.06)
    x0, x1, y = w * 0.15, w * 0.85, h * 0.5
    d.line((x0, y, x1, y), fill=(160, 170, 185, 255), width=8)
    k = ease(min(1, lt / 1.6))
    xm = x0 + (x1 - x0) * k
    d.line((x0, y, xm, y), fill=(255, 90, 90, 255), width=12)
    for yr, lab in ((1960, '1960'), (2012, '2012')):
        x = x0 + (x1 - x0) * (yr - 1960) / 52
        d.ellipse((x - 16, y - 16, x + 16, y + 16), fill=(255, 255, 255, 255))
        d.text((x, y + 55), lab, font=font(fs), fill=(255, 255, 255, 255), anchor='mm')
    xmoon = x0 + (x1 - x0) * (1969 - 1960) / 52
    if k > 0.2:
        d.ellipse((xmoon - 30, y - 120, xmoon + 30, y - 60), fill=(215, 215, 205, 255))
        d.text((xmoon, y - 150), '月 1969〜72', font=font(int(fs * 0.62)), fill=(220, 220, 210, 255), anchor='mm')
    n = int(52 * k)
    d.text((w / 2, h * 0.24), f'{n}年', font=font(int(fs * 2.0)), fill=(255, 110, 110, 255), anchor='mm', stroke_width=6, stroke_fill=(0, 0, 0, 255))
    d.text((w / 2, h * 0.78), 'だれも底へ行かなかった', font=font(int(fs * 0.75)), fill=(210, 215, 225, 255), anchor='mm')

SCALE = [(3776, '富士山 3776m'), (6500, 'しんかい6500'), (10900, '底 約1万900m')]
def fx_scale(d, w, h, D):
    x = w * 0.36; y0, y1 = h * 0.14, h * 0.86
    d.rectangle((x - 12, y0, x + 12, y1), fill=(30, 50, 80, 230))
    yd = y0 + (y1 - y0) * min(1, D / 10900)
    d.rectangle((x - 12, y0, x + 12, yd), fill=(90, 170, 255, 255))
    fs = int(h * 0.05)
    for v, lab in SCALE:
        yy = y0 + (y1 - y0) * v / 10900
        on = D >= v - 50
        d.line((x - 30, yy, x + 30, yy), fill=(255, 255, 255, 255 if on else 110), width=5)
        d.text((x + 50, yy), lab, font=font(fs), fill=(255, 255, 255, 255 if on else 110), anchor='lm', stroke_width=4, stroke_fill=(0, 0, 0, 255))
    d.text((x, y0 - 30), '0m', font=font(int(fs * 0.8)), fill=(220, 230, 240, 255), anchor='mm')
    d.polygon([(x - 45, yd), (x - 75, yd - 22), (x - 75, yd + 22)], fill=(255, 110, 110, 255))

def fx_kaiko(d, w, h, lt):
    cx = w * 0.5; y = h * 0.55 + math.sin(lt * 1.5) * 10
    d.line((cx, 0, cx, y - 60), fill=(230, 200, 80, 255), width=6)
    d.rounded_rectangle((cx - 110, y - 60, cx + 110, y + 60), 18, fill=(235, 235, 240, 255))
    d.rectangle((cx - 110, y - 60, cx + 110, y - 25), fill=(230, 120, 40, 255))
    for sx in (-60, 60):
        d.ellipse((cx + sx - 16, y + 20, cx + sx + 16, y + 52), fill=(255, 250, 200, 255))
        d.polygon([(cx + sx - 12, y + 45), (cx + sx + 12, y + 45), (cx + sx + 90, h), (cx + sx - 90, h)], fill=(255, 250, 210, 40))
    d.text((cx, h * 0.2), '人が乗らない探査機（イメージ）', font=font(int(h * 0.045)), fill=(220, 230, 240, 255), anchor='mm')

def fx_sub(d, w, h, lt, dives=0):
    cx = w * 0.5; y = h * 0.5 + math.sin(lt * 1.3) * 12
    d.ellipse((cx - 190, y - 80, cx + 190, y + 80), fill=(235, 238, 242, 255))
    d.rectangle((cx - 40, y - 130, cx + 40, y - 60), fill=(235, 238, 242, 255))
    d.ellipse((cx + 90, y - 35, cx + 160, y + 35), fill=(60, 120, 170, 255), outline=(30, 40, 50, 255), width=6)
    d.rectangle((cx - 190, y + 60, cx + 190, y + 80), fill=(70, 75, 85, 255))
    for sx in (-120, 120):
        d.polygon([(cx + sx - 10, y + 80), (cx + sx + 10, y + 80), (cx + sx + 80, h), (cx + sx - 80, h)], fill=(255, 250, 210, 35))
    d.text((cx, h * 0.2), '何度も潜れる潜水艇（イメージ）', font=font(int(h * 0.042)), fill=(220, 230, 240, 255), anchor='mm')
    if dives:
        k = min(dives, int(lt / 0.35) + 1)
        for i in range(dives):
            x = cx + (i - (dives - 1) / 2) * 110; yy = h * 0.8
            on = i < k
            d.ellipse((x - 40, yy - 40, x + 40, yy + 40), fill=(255, 110, 110, 255) if on else (60, 70, 90, 200))
            d.text((x, yy), f'{i + 1}', font=font(48), fill=(255, 255, 255, 255), anchor='mm')

def window_content(t, L, size, D):
    w, h = size; lt = t - L['t0']
    name = L.get('img')
    if name:
        im = photo(PJ + name, size, lt, (1.0, 1.10), 6, L.get('focus', (0.5, 0.5)))
        if L.get('grade', True): im = grade(im, D)
    else:
        im = water(size, D, t)
    fx = L.get('fx')
    if fx:
        ov = Image.new('RGBA', size, (0, 0, 0, 0)); d = ImageDraw.Draw(ov)
        if fx == 'count': fx_count(d, w, h, t, L)
        elif fx == 'moon': fx_moon(d, w, h, lt)
        elif fx == 'crack': fx_crack(d, w, h, lt)
        elif fx == 'dust': fx_dust(d, w, h, lt)
        elif fx == 'bars': fx_bars(d, w, h, lt)
        elif fx == 'timeline': fx_timeline(d, w, h, lt)
        elif fx == 'scale': fx_scale(d, w, h, D)
        elif fx == 'kaiko': fx_kaiko(d, w, h, lt)
        elif fx == 'sub': fx_sub(d, w, h, lt, L.get('dives', 0))
        im = im.convert('RGBA'); im.alpha_composite(ov); im = im.convert('RGB')
    if L.get('flash') and lt < 0.12:
        im = Image.blend(im, Image.new('RGB', size, 'white'), 0.5)
    return im

def hud(d, x0, y0, x1, y1, D, Y, sz, q=False):
    d.rounded_rectangle((x0, y0, x1, y1), 26, fill=(6, 10, 18), outline=(70, 110, 160), width=5)
    w = x1 - x0; r1 = y0 + (y1 - y0) * 0.36; r2 = y0 + (y1 - y0) * 0.76
    text_c(d, (x0 + w * 0.5, r1), f'深さ {int(round(D)):,}m', sz, fill=(140, 200, 255) if D < 1000 else (255, 255, 255), stroke=0)
    atm = 1 + D * 0.0987
    text_c(d, (x0 + w * 0.3, r2), f'約{int(round(atm, -1 if atm > 100 else 0)):,}気圧', int(sz * 0.62), fill=(190, 200, 215), stroke=0)
    text_c(d, (x0 + w * 0.74, r2), ('????年' if q else f'{int(round(Y))}年'), int(sz * 0.62), fill=(255, 170, 120), stroke=0)

def ring(d, CX, CY, R):
    for w_, col in [(40, (60, 72, 86)), (12, (140, 160, 180))]:
        d.ellipse((CX - R - w_ // 2, CY - R - w_ // 2, CX + R + w_ // 2, CY + R + w_ // 2), outline=col, width=w_)
    for i in range(12):
        a = i * math.pi / 6; bx, by = CX + (R + 20) * math.cos(a), CY + (R + 20) * math.sin(a)
        d.ellipse((bx - 8, by - 8, bx + 8, by + 8), fill=(170, 185, 200))

def cap_draw(d, L, t, cx, cy, maxw, maxsz, first):
    if 'cap' not in L: return
    s = pop_scale(t, L['t0'] + (0.0 if first else 0.2)) or (1 if first else 0)
    if not s: return
    ls = L['cap'].split('\n')
    sz = min(maxsz, int(maxw / max(len(x) for x in ls)))
    for j, ln in enumerate(ls):
        text_c(d, (cx, cy + (j - (len(ls) - 1) / 2) * (sz + 22)), ln, max(2, int(sz * s)), fill=(255, 70, 70) if j == len(ls) - 1 else 'white', stroke=max(8, sz // 10))

def horses_and_sub(fr, lines, t, L, horse, hakase, hy, zx, kx, sub_y, sub_sz, label_y, sub_w, sx=None):
    talking = L['t0'] <= t <= L['t1']; lt = t - L['t0']
    for who, img, bx, flip in ((Z, horse, zx, 1), (K, hakase, kx, -1)):
        if L['spk'] == who:
            emo = L.get('emo', 'normal') if lt < L['t1'] - L['t0'] + 0.4 else 'idle'
        else:
            emo = ('react_' + L['react']) if L.get('react') and 0.3 < lt < 1.6 else 'idle'
        draw_horse(fr, img, bx, hy, emo, lt, t, talking and L['spk'] == who, flip, who == K)
    d = ImageDraw.Draw(fr)
    d.text((zx + horse.width // 2, label_y), 'ちゃるめら', font=font(int(sub_sz * 0.46)), fill=GREEN, anchor='mm')
    d.text((kx + hakase.width // 2, label_y), '博士', font=font(int(sub_sz * 0.52)), fill=BLUE, anchor='mm')
    col = GREEN if L['spk'] == Z else BLUE
    sub = L['sub'].split('\n'); a = ease((t - L['t0']) / 0.12)
    sz = min(sub_sz, int(sub_w / max(len(x) for x in sub)))
    for j, ln in enumerate(sub):
        text_c(d, (sx or fr.width // 2, int(sub_y + j * sz * 1.3 + (1 - a) * 20)), ln, sz, fill=col, stroke=max(6, sz // 8))
    return d
