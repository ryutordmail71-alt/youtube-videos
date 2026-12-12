import eng
from eng import *
from hz import draw_horse, overlay
import random

PJ = 'atsusa-genkai/'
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

def warm(im, T, RH):
    a = np.asarray(im).astype(np.float32)
    k = max(0.0, min(1.0, (T - 26) / 30))
    a = a * (1 - 0.35 * k) + np.array([255, 150, 60]) * 0.35 * k
    if RH is not None and RH > 55:
        f = min(1, (RH - 55) / 45) * 0.38
        a = a * (1 - f) + np.array([215, 220, 225]) * f
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))

def shimmer(im, T, t):
    if T < 33: return im
    amp = min(9, (T - 33) * 0.6)
    a = np.asarray(im); h = a.shape[0]; out = a.copy()
    y0 = int(h * 0.45)
    for y in range(y0, h, 2):
        s = int(amp * math.sin(y * 0.09 + t * 7) * (y - y0) / (h - y0))
        if s: out[y:y + 2] = np.roll(a[y:y + 2], s, axis=1)
    return Image.fromarray(out)

def drops(d, w, h, lt, mode):
    rnd = random.Random(11)
    for i in range(22):
        x = rnd.random() * w * 0.8 + w * 0.1; y0 = rnd.random() * h * 0.7 + h * 0.1; r = rnd.uniform(10, 22)
        st = rnd.random() * 1.5
        if lt < st * 0.5: continue
        if mode == 'drip':
            y = y0 + max(0, lt - st) * 160 * (r / 16)
            if y > h: continue
            d.line((x, y0, x, y), fill=(220, 235, 255, 70), width=int(r * 0.6))
        else:
            y = y0
        a = 200
        if mode == 'evap':
            k = max(0, min(1, (lt - st) / 1.6)); r *= (1 - k * 0.8); a = int(200 * (1 - k))
            for j in range(3):
                yy = y - 20 - ((lt * 60 + j * 25) % 80)
                d.line((x - 6 + j * 6, yy, x - 2 + j * 6, yy - 18), fill=(255, 255, 255, int(110 * (1 - (yy - y + 100) / 100 * 0) * (1 - k * 0.5))), width=3)
        d.ellipse((x - r, y - r * 1.2, x + r, y + r), fill=(200, 225, 255, a), outline=(255, 255, 255, a), width=3)
        d.ellipse((x - r * 0.45, y - r * 0.8, x - r * 0.05, y - r * 0.35), fill=(255, 255, 255, a))

def arrows_in(d, w, h, lt, col=(255, 110, 70)):
    for i in range(6):
        k = ((lt * 0.9 + i / 6) % 1)
        ang = i * math.pi / 3 + 0.4
        r0 = w * 0.48 - k * w * 0.25
        x, y = w / 2 + r0 * math.cos(ang), h / 2 + r0 * math.sin(ang)
        x2, y2 = w / 2 + (r0 - 60) * math.cos(ang), h / 2 + (r0 - 60) * math.sin(ang)
        a = int(230 * math.sin(math.pi * k))
        d.line((x, y, x2, y2), fill=col + (a,), width=12)
        px, py = -math.sin(ang), math.cos(ang)
        d.polygon([(x2 - 20 * math.cos(ang) , y2 - 20 * math.sin(ang)), (x2 + 18 * px, y2 + 18 * py), (x2 - 18 * px, y2 - 18 * py)], fill=col + (a,))

def chamber(d, w, h, lt, T, RH):
    d.rectangle((0, 0, w, h), fill=(28, 34, 44, 255))
    x0, y0, x1, y1 = w * 0.12, h * 0.18, w * 0.88, h * 0.82
    d.rectangle((x0, y0, x1, y1), fill=(52, 60, 74, 255), outline=(170, 180, 195, 255), width=6)
    # 湿気の粒
    rnd = random.Random(3); n = int((RH or 0) / 100 * 70)
    for i in range(n):
        x = x0 + 20 + rnd.random() * (x1 - x0 - 40); y = y0 + 20 + ((rnd.random() * (y1 - y0 - 40) - lt * 30 * rnd.random()) % (y1 - y0 - 40))
        d.ellipse((x - 5, y - 5, x + 5, y + 5), fill=(200, 220, 255, 150))
    # 自転車（ペダル）
    cx, cy = w * 0.5, y1 - h * 0.12
    d.line((cx - 90, cy, cx + 70, cy), fill=(200, 205, 215, 255), width=10)
    d.line((cx + 50, cy, cx + 70, cy - 120), fill=(200, 205, 215, 255), width=10)
    d.line((cx - 70, cy, cx - 50, cy - 90), fill=(200, 205, 215, 255), width=10)
    d.rectangle((cx - 80, cy - 100, cx - 20, cy - 86), fill=(200, 205, 215, 255))
    a = lt * 5
    d.ellipse((cx - 30, cy - 30, cx + 30, cy + 30), outline=(240, 240, 245, 255), width=8)
    d.line((cx + 30 * math.cos(a), cy + 30 * math.sin(a), cx - 30 * math.cos(a), cy - 30 * math.sin(a)), fill=(240, 240, 245, 255), width=8)
    # 体温計の表示（部屋の壁）
    d.rounded_rectangle((x0 + 30, y0 + 30, x0 + 330, y0 + 120), 16, fill=(10, 12, 16, 255))
    d.text((x0 + 180, y0 + 75), f'{T:.0f}℃ {RH:.0f}%', font=font(int(h * 0.06)), fill=(255, 210, 120), anchor='mm')
    d.text((w / 2, y1 + h * 0.07), '実験室（イメージ）', font=font(int(h * 0.04)), fill=(170, 180, 195, 255), anchor='mm')

LIM = [(31, 100), (36, 66), (40, 50), (44, 29), (47.5, 20), (50.6, 13)]
def limits(d, w, h, lt, dry=False):
    d.rectangle((0, 0, w, h), fill=(16, 20, 28, 235))
    gx0, gy0, gx1, gy1 = w * 0.30, h * 0.30, w * 0.80, h * 0.70
    d.line((gx0, gy1, gx1, gy1), fill=(200, 205, 215, 255), width=4); d.line((gx0, gy0, gx0, gy1), fill=(200, 205, 215, 255), width=4)
    fs = int(h * 0.04)
    for v in (30, 40, 50):
        x = gx0 + (v - 28) / 25 * (gx1 - gx0); d.text((x, gy1 + 28), f'{v}℃', font=font(fs), fill=(200, 205, 215, 255), anchor='mm')
    for v in (0, 50, 100):
        y = gy1 - v / 100 * (gy1 - gy0); d.text((gx0 - 50, y), f'{v}%', font=font(fs), fill=(200, 205, 215, 255), anchor='mm')
    d.text(((gx0 + gx1) / 2, gy1 + 75), '気温', font=font(fs), fill=(200, 205, 215, 255), anchor='mm')
    d.text((gx0 - 50, gy0 - 50), '湿度', font=font(fs), fill=(200, 205, 215, 255), anchor='mm')
    pts = [(gx0 + (T - 28) / 25 * (gx1 - gx0), gy1 - R / 100 * (gy1 - gy0)) for T, R in LIM]
    n = min(len(pts), int(lt / 0.45) + 1) if not dry else min(len(pts), 3 + int(lt / 0.45) + 1)
    # 危険側（右上）をうすく赤く
    poly = pts[:n] + [(gx1, gy0)] if n > 1 else []
    if len(poly) > 2: d.polygon(poly + [(gx1, gy0 if True else 0)], fill=(230, 60, 60, 60))
    for i in range(n - 1): d.line((pts[i], pts[i + 1]), fill=(255, 90, 90, 255), width=8)
    for (x, y), (T, R) in zip(pts[:n], LIM[:n]):
        d.ellipse((x - 14, y - 14, x + 14, y + 14), fill=(255, 90, 90, 255))
        lab = f'{T:g}℃ {R}%'
        ox, oy, an = {44: (-22, -8, 'rm'), 47.5: (-22, 32, 'rm'), 50.6: (12, -36, 'lm')}.get(T, (20, -26, 'lm'))
        d.text((x + ox, y + oy), lab, font=font(int(fs * (0.92 if T > 42 else 1.05))), fill=(255, 255, 255, 255), anchor=an)
    d.text((w / 2, h * 0.16), '体が限界になった点（実験）', font=font(int(fs * 1.15)), fill=(255, 255, 255, 255), anchor='mm')

def bowls(d, w, h, lt, n=2.5):
    k = min(n, lt / 0.35)
    for i in range(3):
        f = max(0, min(1, k - i))
        if f <= 0: continue
        cx, cy = w * (0.25 + i * 0.25), h * 0.62
        r = w * 0.1
        if i == 2 and n < 3: f = min(f, 0.5)
        # ご飯（白い山）
        a = int(255 * (0.45 if f < 1 else 1))
        d.chord((cx - r * 0.85, cy - r * 0.5, cx + r * 0.85, cy + r * 0.5), 180, 360, fill=(250, 250, 245, a))
        d.chord((cx - r, cy - r * 0.75, cx + r, cy + r * 0.75), 0, 180, fill=(120, 70, 50, a))
        d.line((cx - r, cy, cx + r, cy), fill=(80, 45, 30, a), width=6)
        d.rectangle((cx - r * 0.3, cy + r * 0.72, cx + r * 0.3, cy + r * 0.85), fill=(100, 58, 40, a))
        if f < 1: d.text((cx, cy + r * 1.3), '半分', font=font(int(h * 0.045)), fill=(255, 255, 255, 230), anchor='mm')
    d.text((w / 2, h * 0.84), 'ご飯1杯（150g）＝約234kcalで計算', font=font(int(h * 0.04)), fill=(255, 255, 255, 230), anchor='mm')

def steam(d, w, h, lt):
    for i in range(8):
        k = ((lt * 0.6 + i / 8) % 1)
        x = w * (0.3 + 0.06 * i) + math.sin(lt * 2 + i) * 20; y = h * 0.75 - k * h * 0.6; r = 40 + 80 * k
        d.ellipse((x - r, y - r, x + r, y + r), fill=(240, 240, 240, int(110 * math.sin(math.pi * k))))

def window_content(t, L, size, Tn, RH):
    w, h = size; lt = t - L['t0']
    name = L.get('img', 'ginza.jpg')
    if name:
        im = photo(PJ + name, size, lt, (1.0, 1.10), 6, L.get('focus', (0.5, 0.5)))
        im = warm(im, Tn if not L.get('Tq') else 40, RH)
        im = shimmer(im, Tn if not L.get('Tq') else 40, t)
    else:
        im = Image.new('RGB', size, (20, 24, 32))
    fx = L.get('fx')
    if fx:
        ov = Image.new('RGBA', size, (0, 0, 0, 0)); d = ImageDraw.Draw(ov)
        if fx in ('drops', 'drip', 'evap'): drops(d, w, h, lt, fx)
        elif fx == 'in': arrows_in(d, w, h, lt)
        elif fx == 'chamber': chamber(d, w, h, lt, Tn, RH or 0)
        elif fx == 'limits': limits(d, w, h, lt)
        elif fx == 'limits2': limits(d, w, h, lt, dry=True)
        elif fx == 'bowls': d.rectangle((0, 0, w, h), fill=(0, 0, 0, 150)); bowls(d, w, h, lt)
        elif fx == 'steam': steam(d, w, h, lt)
        elif fx == 'count':
            if t >= L['t1']:
                n = 3 - int(t - L['t1'])
                if n >= 1:
                    k = (t - L['t1']) % 1
                    d.text((w / 2, h / 2), str(n), font=font(int(h * 0.45 * (1.15 - 0.15 * ease(k * 3)))), fill=(255, 255, 255, 255), stroke_width=14, stroke_fill=(0, 0, 0, 255), anchor='mm')
        im = im.convert('RGBA'); im.alpha_composite(ov); im = im.convert('RGB')
    if L.get('flash') and lt < 0.12:
        im = Image.blend(im, Image.new('RGB', size, 'white'), 0.5)
    return im

def fmtT(v, hold_exact):
    if abs(v - round(v)) > 0.05: return f'{v:.1f}'
    return f'{int(round(v))}'

def hud(d, x0, y0, x1, y1, Tn, RH, cool, Tq, sz, tgt=None):
    alert = cool < 0.08
    d.rounded_rectangle((x0, y0, x1, y1), 26, fill=(8, 10, 14), outline=(255, 70, 70) if alert else (80, 90, 100), width=5)
    mid = (x0 + x1) // 2; w = x1 - x0; ry = y0 + (y1 - y0) * 0.33
    ts = '??' if Tq else (f'{Tn:.1f}' if (tgt is not None and abs(tgt - round(tgt)) > 0.05 and abs(Tn - tgt) < 0.05) else f'{int(round(Tn))}')
    tc = (255, 120, 80) if (not Tq and Tn >= 35) else 'white'
    text_c(d, (x0 + w * 0.28, ry), f'気温 {ts}℃', sz, fill=tc, stroke=0)
    text_c(d, (x0 + w * 0.74, ry), ('湿度 —' if RH is None else f'湿度 {RH:.0f}%'), int(sz * 0.8), fill=(150, 200, 255), stroke=0)
    by = y0 + (y1 - y0) * 0.74; bx0 = x0 + w * 0.36; bx1 = x1 - w * 0.06; bh = (y1 - y0) * 0.16
    text_c(d, (x0 + w * 0.19, by), '冷やす余裕', int(sz * 0.48), fill=(190, 200, 210), stroke=0)
    d.rounded_rectangle((bx0, by - bh / 2, bx1, by + bh / 2), int(bh / 2), fill=(40, 44, 52))
    c = max(0, min(1, cool))
    col = (int(255 * (1 - c) + 90 * c), int(80 * (1 - c) + 220 * c), int(80 * (1 - c) + 120 * c))
    if c > 0.02: d.rounded_rectangle((bx0, by - bh / 2, bx0 + (bx1 - bx0) * c, by + bh / 2), int(bh / 2), fill=col)
    if alert: text_c(d, ((bx0 + bx1) / 2, by), '限界', int(sz * 0.5), fill=(255, 90, 90), stroke=5)

def ring(d, CX, CY, R):
    for w_, col in [(40, (96, 84, 70)), (12, (170, 150, 120))]:
        d.ellipse((CX - R - w_ // 2, CY - R - w_ // 2, CX + R + w_ // 2, CY + R + w_ // 2), outline=col, width=w_)
    for i in range(12):
        a = i * math.pi / 6; bx, by = CX + (R + 20) * math.cos(a), CY + (R + 20) * math.sin(a)
        d.ellipse((bx - 8, by - 8, bx + 8, by + 8), fill=(200, 180, 150))

def cap_draw(d, L, t, cx, cy, maxw, maxsz, first):
    if 'cap' not in L: return
    s = pop_scale(t, L['t0'] + (0.0 if first else 0.2)) or (1 if first else 0)
    if not s: return
    ls = L['cap'].split('\n')
    sz = min(maxsz, int(maxw / max(len(x) for x in ls)))
    for j, ln in enumerate(ls):
        text_c(d, (cx, cy + (j - (len(ls) - 1) / 2) * (sz + 22)), ln, int(sz * s), fill=(255, 70, 70) if j == len(ls) - 1 else 'white', stroke=max(8, sz // 10))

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
