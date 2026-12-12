import eng
from eng import *
from hz import draw_horse, overlay
import random

PJ = 'baneashi-jack/'
Z, K = 3, 13
GREEN = (140, 240, 122); BLUE = (170, 205, 255)
_night = {}

def night(name, size, t, dur=6, zoom=(1.0, 1.10), focus=(0.5, 0.5), grade=True):
    im = photo(PJ + name, size, t, zoom, dur, focus)
    if not grade: return im
    a = np.asarray(im).astype(np.float32)
    lum = a.mean(axis=2, keepdims=True)
    a = a * 0.18 + lum * np.array([0.30, 0.40, 0.62]) * 0.75 + np.array([4, 6, 14])
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))

def figure(d, x, y, h, alpha=255, eyes=True):
    """黒いマントの怪人の影（イメージ）。x,y = 足もと中央"""
    s = h / 300.0
    c = (4, 5, 9, alpha)
    pts = [(x - 10 * s, y), (x - 30 * s, y - 120 * s), (x - 95 * s, y - 150 * s), (x - 40 * s, y - 230 * s),
           (x - 18 * s, y - 250 * s), (x + 18 * s, y - 250 * s), (x + 40 * s, y - 230 * s), (x + 95 * s, y - 150 * s),
           (x + 30 * s, y - 120 * s), (x + 10 * s, y)]
    d.polygon(pts, fill=c)
    d.ellipse((x - 22 * s, y - 300 * s, x + 22 * s, y - 248 * s), fill=c)
    d.polygon([(x - 20 * s, y - 285 * s), (x - 30 * s, y - 318 * s), (x - 8 * s, y - 295 * s)], fill=c)
    d.polygon([(x + 20 * s, y - 285 * s), (x + 30 * s, y - 318 * s), (x + 8 * s, y - 295 * s)], fill=c)
    if eyes:
        for ex in (-9, 9):
            d.ellipse((x + ex * s - 4 * s, y - 280 * s, x + ex * s + 4 * s, y - 272 * s), fill=(255, 60, 40, alpha))

def year_at(lines, t):
    prev = lines[0].get('yr', 1837)
    for L in lines:
        if t < L['t0']: return prev
        if 'yr' not in L: continue
        if L.get('hold'):
            prev = L['yr']
            if t <= L['t1']: return prev
            continue
        if t <= L['t1']:
            x = ease((t - L['t0']) / max(0.3, L['t1'] - L['t0'])); return int(prev + (L['yr'] - prev) * x)
        prev = L['yr']
    return prev

def window_content(t, L, size):
    """丸窓の中身（size=(w,h)）。L の img / fx で決まる"""
    w, h = size; lt = t - L['t0']
    name = L.get('img', 'chim.jpg')
    im = night(name, size, lt, grade=L.get('grade', True), focus=L.get('focus', (0.5, 0.5)))
    fx = L.get('fx')
    if fx:
        ov = Image.new('RGBA', size, (0, 0, 0, 0)); d = ImageDraw.Draw(ov)
        roof = int(h * L.get('roof', 0.42)); fh = L.get('fh', 0.30)
        if fx == 'stand':
            a = int(255 * ease(lt / 0.8)); figure(d, w * 0.62, roof, h * fh, a)
        elif fx == 'jump':
            k = min(1, lt / 1.6); x = w * (0.25 + 0.5 * k); y = roof - math.sin(math.pi * k) * h * 0.30
            figure(d, x, y, h * fh)
            for i in range(1, 5):   # 残像
                kk = max(0, k - i * 0.06); figure(d, w * (0.25 + 0.5 * kk), roof - math.sin(math.pi * kk) * h * 0.30, h * fh, 60 - i * 12, eyes=False)
        elif fx == 'shot':
            figure(d, w * 0.55, roof, h * fh)
            if lt < 0.15 or 0.5 < lt < 0.62:
                d.ellipse((w * 0.15 - 30, h * 0.8 - 30, w * 0.15 + 30, h * 0.8 + 30), fill=(255, 240, 200, 220))
        elif fx == 'vanish':
            a = int(255 * max(0, 1 - lt / 1.2)); figure(d, w * 0.55, roof - lt * 60, h * fh, a)
        elif fx == 'many':
            for i in range(min(5, int(lt / 0.35) + 1)):
                figure(d, w * (0.15 + i * 0.17), roof + (i % 2) * 20, h * (fh * 0.8 + (i % 3) * 0.03), 230)
        elif fx == 'bars':
            d.rectangle((0, 0, w, h), fill=(8, 10, 18, 200))
            fl = h * 0.80; m = h * 0.17
            d.line((w * 0.15, fl, w * 0.85, fl), fill=(200, 200, 210, 255), width=4)
            k = ease(lt / 0.8)
            for (x0, x1, mm, col, lab) in ((0.26, 0.43, 2.4, (200, 205, 215, 255), '天井 約2.4m'), (0.57, 0.74, 2.7, (230, 70, 70, 255), '壁 約2.7m')):
                top = fl - mm * m * k
                d.rectangle((w * x0, top, w * x1, fl), fill=col)
                d.text((w * (x0 + x1) / 2, top - 34), lab, font=font(int(h * 0.045)), fill=col, anchor='mm')
            if lt > 0.8: figure(d, w * 0.655, fl - 2.7 * m - 60, h * 0.16)
        elif fx == 'eyes':
            d.rectangle((0, 0, w, h), fill=(0, 0, 0, 170))
            bl = 0 if (lt % 2.2) < 2.05 else 1
            for ex in (-1, 1):
                cx_, cy_ = w * 0.5 + ex * w * 0.09, h * 0.45
                for r, a in ((60, 40), (36, 90), (18, 255)):
                    rr = r * (0.2 if bl else 1)
                    d.ellipse((cx_ - r, cy_ - rr, cx_ + r, cy_ + rr), fill=(255, 50, 30, a))
        elif fx == 'flame':
            figure(d, w * 0.5, h * 0.85, h * 0.55)
            mx, my = w * 0.5, h * 0.85 - h * 0.55 * 0.86
            for i in range(6):
                k = (lt * 3 + i / 6) % 1; ln = 60 + 180 * k
                r = 30 * (1 - k) + 6; xc = mx + 20 + ln * 0.8; yc = my - 20 + math.sin(lt * 9 + i) * 8
                d.ellipse((xc - r, yc - r, xc + r, yc + r), fill=(170, 210, 255, int(200 * (1 - k))))
        elif fx == 'letters':
            n = min(24, int(lt / 0.12) + 1); rnd = random.Random(5)
            for i in range(n):
                x0 = rnd.random() * w * 0.8 + w * 0.1; y0 = (rnd.random() * 0.3 + (lt - i * 0.12) * 0.5) * h
                if y0 > h * 0.85: y0 = h * 0.85 - (i % 4) * 14
                d.rectangle((x0 - 40, y0 - 26, x0 + 40, y0 + 26), fill=(235, 228, 205, 255), outline=(120, 110, 90, 255), width=3)
                d.line((x0 - 40, y0 - 26, x0, y0 + 2, x0 + 40, y0 - 26), fill=(120, 110, 90, 255), width=3)
        elif fx == 'count':
            if t >= L['t1']:
                n = 3 - int(t - L['t1'])
                if n >= 1:
                    k = (t - L['t1']) % 1
                    d.text((w / 2, h / 2), str(n), font=font(int(h * 0.45 * (1.15 - 0.15 * ease(k * 3)))), fill=(255, 255, 255, 255), stroke_width=14, stroke_fill=(0, 0, 0, 255), anchor='mm')
        im = im.convert('RGBA'); im.alpha_composite(ov); im = im.convert('RGB')
    # 霧（ゆっくり流れる）
    if L.get('fog', True):
        fog = Image.new('L', (w // 8, h // 8), 0); fd = ImageDraw.Draw(fog)
        for i in range(5):
            fx_ = ((t * 6 + i * 47) % (w // 8 + 60)) - 30
            fd.ellipse((fx_ - 30, h // 8 * 0.65 + i * 4, fx_ + 30, h // 8 * 0.65 + 20 + i * 4), fill=40)
        fog = fog.filter(ImageFilter.GaussianBlur(6)).resize(size)
        im = Image.composite(Image.new('RGB', size, (170, 180, 200)), im, fog)
    if L.get('flash') and lt < 0.12:
        im = Image.blend(im, Image.new('RGB', size, 'white'), 0.5)
    return im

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
        text_c(d, (sx or sub_x(fr), int(sub_y + j * sz * 1.3 + (1 - a) * 20)), ln, sz, fill=col, stroke=max(6, sz // 8))
    return d

def sub_x(fr): return fr.width // 2

def cap_draw(d, L, t, cx, cy, maxw, maxsz, first):
    if 'cap' not in L: return
    s = pop_scale(t, L['t0'] + (0.0 if first else 0.2)) or (1 if first else 0)
    if not s: return
    ls = L['cap'].split('\n')
    sz = min(maxsz, int(maxw / max(len(x) for x in ls)))
    for j, ln in enumerate(ls):
        text_c(d, (cx, cy + (j - (len(ls) - 1) / 2) * (sz + 22)), ln, int(sz * s), fill=(255, 70, 70) if j == len(ls) - 1 else 'white', stroke=max(8, sz // 10))

def ring(d, CX, CY, R):
    for w_, col in [(40, (70, 66, 60)), (12, (140, 132, 120))]:
        d.ellipse((CX - R - w_ // 2, CY - R - w_ // 2, CX + R + w_ // 2, CY + R + w_ // 2), outline=col, width=w_)
    for i in range(12):
        a = i * math.pi / 6; bx, by = CX + (R + 20) * math.cos(a), CY + (R + 20) * math.sin(a)
        d.ellipse((bx - 8, by - 8, bx + 8, by + 8), fill=(170, 160, 145))

def hud_year(d, x0, y0, x1, y1, yr, sz):
    d.rounded_rectangle((x0, y0, x1, y1), 28, fill=(8, 10, 14), outline=(255, 70, 70) if yr >= 1900 else (80, 90, 100), width=5)
    cy = (y0 + y1) // 2; mid = (x0 + x1) // 2
    text_c(d, (mid - (x1 - x0) * 0.2, cy), f'{yr}年', sz, fill='white', stroke=0)
    text_c(d, (mid + (x1 - x0) * 0.25, cy), f'捕まらず {yr - 1837}年', int(sz * 0.55), fill=(255, 120, 120) if yr - 1837 > 30 else (190, 200, 210), stroke=0)
