import eng
from eng import *
from hz import draw_horse, overlay
import random

PJ = 'doubutsu-zatsugaku-30/'
Z, K = 3, 13
GREEN = (140, 240, 122); BLUE = (170, 205, 255)
SEA = (110, 205, 140)

TITLES = {30: 'フラミンゴの色', 29: 'コアラの指紋', 28: '四角いうんち', 27: 'ラクダのこぶ', 26: 'キリンの首', 25: 'ダチョウの目', 24: '産むのはオス', 23: 'ウシのよだれ', 22: 'ナマケモノ', 21: '跳べないゾウ', 20: 'シマウマのしま', 19: 'タコの心臓', 18: 'パンダの食事', 17: '1gの赤ちゃん', 16: '白くないクマ', 15: 'キリンの舌', 14: 'ペンギンの潜水', 13: 'ハチドリの心臓', 12: '泳げないカバ', 11: 'ヒグマの赤ちゃん', 10: 'クジラの脳', 9: 'キリンの血圧', 8: 'ゾウの鼻', 7: 'ゾウの赤ちゃん', 6: 'クマの冬眠', 5: 'ラッコの毛', 4: 'クジラの赤ちゃん', 3: 'クジラの食事', 2: 'クジラの舌', 1: 'クジラの心臓'}

def rank_at(lines, t):
    r = None
    for L in lines:
        if L['t0'] - 0.05 > t: break
        if 'rank' in L: r = L['rank']
    return r

def grade(im, k=0.35):
    a = np.asarray(im).astype(np.float32)
    a = a * (1 - k) + np.array([20, 30, 40]) * k
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))

def fx_count(d, w, h, t, L):
    if t >= L['t1']:
        n = 3 - int(t - L['t1'])
        if n >= 1:
            k = (t - L['t1']) % 1
            d.text((w / 2, h / 2), str(n), font=font(int(h * 0.45 * (1.15 - 0.15 * ease(k * 3)))), fill=(255, 255, 255, 255), stroke_width=14, stroke_fill=(0, 0, 0, 255), anchor='mm')

def fx_pct(d, w, h, lt, v, label=''):
    d.rectangle((0, 0, w, h), fill=(5, 15, 30, 170))
    cx, cy, r = w / 2, h * 0.47, w * 0.30
    d.ellipse((cx - r, cy - r, cx + r, cy + r), outline=(60, 80, 100, 255), width=40)
    k = ease(lt / 1.2) * v / 100
    if k > 0.003:
        d.arc((cx - r, cy - r, cx + r, cy + r), -90, -90 + 360 * k, fill=SEA + (255,), width=40)
    s = f'{v * ease(lt / 1.2):.0f}%' if v != 27.3 else f'{v * ease(lt / 1.2):.1f}%'
    d.text((cx, cy), s, font=font(int(h * 0.13)), fill=(255, 255, 255, 255), anchor='mm')
    if label: d.text((cx, cy + r + h * 0.09), label, font=font(int(h * 0.045)), fill=(220, 230, 240, 255), anchor='mm')

def fx_depth(d, w, h, lt, items, unit='m'):
    d.rectangle((0, 0, w, h), fill=(5, 15, 30, 185))
    mx = max(v for _, v in items)
    n = len(items); gx0 = w * 0.25; gw = w * 0.5 / n
    base = h * 0.80; top = h * 0.25
    for i, (lab, v) in enumerate(items):
        k = ease((lt - i * 0.3) / 0.8)
        hh = (base - top) * v / mx * k
        x0 = gx0 + i * gw + gw * 0.15; x1 = gx0 + (i + 1) * gw - gw * 0.15
        col = SEA if i == n - 1 else (170, 180, 195)
        d.rectangle((x0, base - hh, x1, base), fill=col + (255,))
        d.text(((x0 + x1) / 2, base + h * 0.05), lab, font=font(int(h * 0.04)), fill=(230, 235, 240, 255), anchor='mm')
        if k > 0.9: d.text(((x0 + x1) / 2, base - hh - h * 0.04), f'{v:g}{unit}', font=font(int(h * 0.045)), fill=(255, 255, 255, 255), anchor='mm')

def fx_wave(d, w, h, lt, t):
    d.rectangle((0, 0, w, h), fill=(5, 15, 30, 120))
    pts = []
    amp = h * 0.18 * (0.6 + 0.4 * math.sin(lt * 2))
    for i in range(0, int(w), 6):
        x = i; u = i / w
        y = h / 2 + amp * math.sin(u * 30 + t * 6) * math.sin(u * math.pi) * (0.7 + 0.3 * math.sin(u * 7 - t * 3))
        pts.append((x, y))
    d.line(pts, fill=SEA + (255,), width=6)

def fx_hz(d, w, h, lt):
    d.rectangle((0, 0, w, h), fill=(5, 15, 30, 185))
    x0, x1 = w * 0.15, w * 0.85; y = h * 0.55
    d.line((x0, y, x1, y), fill=(200, 205, 215, 255), width=4)
    def X(v): return x0 + (x1 - x0) * v / 60
    for v in (0, 20, 40, 60):
        d.text((X(v), y + h * 0.05), f'{v}', font=font(int(h * 0.04)), fill=(200, 205, 215, 255), anchor='mm')
    d.text(((x0 + x1) / 2, y + h * 0.12), '声の高さ（ヘルツ）', font=font(int(h * 0.04)), fill=(200, 205, 215, 255), anchor='mm')
    k = ease(lt / 0.6)
    d.rectangle((X(15), y - h * 0.18 * k, X(25), y), fill=(170, 180, 195, 255))
    d.text((X(20), y - h * 0.24), 'ふつう\n15〜25', font=font(int(h * 0.04)), fill=(230, 235, 240, 255), anchor='mm', align='center')
    k2 = ease((lt - 0.6) / 0.6)
    if k2 > 0:
        d.rectangle((X(50), y - h * 0.18 * k2, X(54), y), fill=SEA + (255,))
        d.text((X(52), y - h * 0.24), '52', font=font(int(h * 0.07)), fill=SEA + (255,), anchor='mm')

def fx_sonar(d, w, h, lt):
    d.rectangle((0, 0, w, h), fill=(0, 25, 20, 150))
    cx, cy = w / 2, h / 2
    for r in (0.15, 0.3, 0.45):
        d.ellipse((cx - w * r, cy - w * r, cx + w * r, cy + w * r), outline=(60, 200, 140, 160), width=3)
    a = lt * 2.5
    for j in range(12):
        aa = a - j * 0.05
        d.line((cx, cy, cx + w * 0.45 * math.cos(aa), cy + w * 0.45 * math.sin(aa)), fill=(80, 255, 170, int(150 * (1 - j / 12))), width=6)
    bx, by = cx + w * 0.18, cy - w * 0.08
    al = int(255 * min(1, lt / 0.8))
    d.ellipse((bx - 40, by - 40, bx + 40, by + 40), outline=(160, 255, 200, al), width=8)

def fx_island(d, w, h, lt):
    d.rectangle((0, 0, w, h), fill=(10, 40, 70, 150))
    for i in range(1, 6):
        d.line((w * i / 6, 0, w * i / 6, h), fill=(255, 255, 255, 40), width=2)
        d.line((0, h * i / 6, w, h * i / 6), fill=(255, 255, 255, 40), width=2)
    a = int(230 * max(0.15, 1 - max(0, lt - 1.0) / 1.5))
    cx, cy = w * 0.5, h * 0.48
    d.ellipse((cx - w * 0.06, cy - h * 0.2, cx + w * 0.06, cy + h * 0.2), fill=(220, 200, 150, a), outline=(255, 255, 255, a), width=4)
    d.text((cx + w * 0.17, cy), 'サンディ島？', font=font(int(h * 0.05)), fill=(255, 255, 255, 230), anchor='mm')
    d.text((w / 2, h * 0.86), '地図のイメージ', font=font(int(h * 0.035)), fill=(220, 230, 240, 200), anchor='mm')

def fx_circle(d, w, h, lt):
    d.rectangle((0, 0, w, h), fill=(200, 185, 150, 120))
    cx, cy = w / 2, h / 2; R = w * 0.38
    k = ease(lt / 1.5)
    for i in range(28):
        a = i * 2 * math.pi / 28
        d.line((cx + R * 0.35 * math.cos(a), cy + R * 0.35 * math.sin(a), cx + R * k * math.cos(a), cy + R * k * math.sin(a)), fill=(120, 100, 70, 230), width=10)
    d.ellipse((cx - R * 0.3, cy - R * 0.3, cx + R * 0.3, cy + R * 0.3), outline=(120, 100, 70, 230), width=6)
    d.text((w / 2, h * 0.92), '模様のイメージ', font=font(int(h * 0.035)), fill=(255, 255, 255, 230), anchor='mm')

def fx_glow(d, w, h, lt, t):
    rnd = random.Random(5)
    for i in range(70):
        x = rnd.random() * w; y = rnd.random() * h; ph = rnd.random() * 6; r = rnd.uniform(3, 9)
        a = int(200 * max(0, math.sin(t * 2.2 + ph)))
        y = (y - t * 12 * rnd.random()) % h
        d.ellipse((x - r * 2.2, y - r * 2.2, x + r * 2.2, y + r * 2.2), fill=(80, 200, 255, a // 4))
        d.ellipse((x - r, y - r, x + r, y + r), fill=(170, 240, 255, a))

def fx_bubbles(d, w, h, lt, t):
    rnd = random.Random(8)
    for i in range(40):
        x0 = rnd.random() * w; sp = rnd.uniform(60, 140); ph = rnd.random() * 10; r = rnd.uniform(6, 16)
        y = h - ((t * sp + ph * 80) % (h * 1.1))
        x = x0 + math.sin(t * 2 + ph) * 12
        d.ellipse((x - r, y - r, x + r, y + r), outline=(220, 240, 255, 200), width=3)
    d.text((w / 2, h * 0.14), '酸素', font=font(int(h * 0.09)), fill=(255, 255, 255, 220), anchor='mm')

def fx_steps(d, w, h, lt):
    d.rectangle((0, 0, w, h), fill=(10, 40, 70, 170))
    k = ease(lt / 1.0)
    for i in range(5):
        y0 = h * 0.30 + i * h * 0.10; x0 = w * 0.18 + i * w * 0.09
        a = int(230 * max(0, min(1, k * 5 - i)))
        d.polygon([(x0, y0), (w * 0.85, y0), (w * 0.85, y0 + h * 0.10), (x0, y0 + h * 0.10)], fill=(150, 140, 120, a), outline=(220, 210, 190, a))
    d.text((w / 2, h * 0.88), '岩の形のイメージ', font=font(int(h * 0.035)), fill=(255, 255, 255, 230), anchor='mm')

def window_content(t, L, size):
    w, h = size; lt = t - L['t0']
    name = L.get('img')
    if name:
        im = photo(name if '/' in name else PJ + name, size, lt, (1.0, 1.10), 6, L.get('focus', (0.5, 0.5)))
        im = grade(im, L.get('gk', 0.08))
    else:
        im = Image.new('RGB', size, (8, 20, 36))
    fx = L.get('fx')
    if fx:
        ov = Image.new('RGBA', size, (0, 0, 0, 0)); d = ImageDraw.Draw(ov)
        if fx == 'count': fx_count(d, w, h, t, L)
        elif fx == 'pct': fx_pct(d, w, h, lt, L['v'], L.get('lab', ''))
        elif fx == 'depth': fx_depth(d, w, h, lt, L['items'], L.get('unit', 'm'))
        elif fx == 'wave': fx_wave(d, w, h, lt, t)
        elif fx == 'hz': fx_hz(d, w, h, lt)
        elif fx == 'sonar': fx_sonar(d, w, h, lt)
        elif fx == 'island': fx_island(d, w, h, lt)
        elif fx == 'circle': fx_circle(d, w, h, lt)
        elif fx == 'glow': fx_glow(d, w, h, lt, t)
        elif fx == 'bubbles': fx_bubbles(d, w, h, lt, t)
        elif fx == 'steps': fx_steps(d, w, h, lt)
        im = im.convert('RGBA'); im.alpha_composite(ov); im = im.convert('RGB')
    if L.get('flash') and lt < 0.12:
        im = Image.blend(im, Image.new('RGB', size, 'white'), 0.5)
    if L.get('imgnote'):
        dd = ImageDraw.Draw(im); dd.text((w / 2, h * 0.86), L['imgnote'], font=font(int(h * 0.03)), fill=(230, 235, 240), stroke_width=3, stroke_fill=(0, 0, 0), anchor='mm')
    return im

def ring(d, CX, CY, R):
    for w_, col in [(40, (40, 70, 100)), (12, (120, 170, 210))]:
        d.ellipse((CX - R - w_ // 2, CY - R - w_ // 2, CX + R + w_ // 2, CY + R + w_ // 2), outline=col, width=w_)
    for i in range(12):
        a = i * math.pi / 6; bx, by = CX + (R + 20) * math.cos(a), CY + (R + 20) * math.sin(a)
        d.ellipse((bx - 8, by - 8, bx + 8, by + 8), fill=(170, 200, 225))

def hud_rank(d, x0, y0, x1, y1, r, t):
    d.rounded_rectangle((x0, y0, x1, y1), 26, fill=(6, 12, 22), outline=(60, 110, 160), width=5)
    w = x1 - x0
    if r is None:
        text_c(d, (x0 + w / 2, y0 + 62), '動物の雑学 30選', 64, fill='white', stroke=0)
    else:
        text_c(d, (x0 + 150, y0 + 62), f'{r}位', 76, fill=(255, 110, 110) if r <= 3 else 'white', stroke=0)
        text_c(d, (x0 + 300, y0 + 62), TITLES[r], 52, fill=(200, 225, 255), stroke=0, anchor='lm')
    # 20→1 のゲージ
    gy = y0 + 140; gx0 = x0 + 40; gx1 = x1 - 300
    for i in range(30):
        rr = 30 - i
        cx = gx0 + (gx1 - gx0) * i / 29
        done = r is not None and rr > r
        cur = r is not None and rr == r
        rad = 11 if cur else 7
        col = (255, 110, 110) if cur else (SEA if done else (55, 65, 80))
        d.ellipse((cx - rad, gy - rad, cx + rad, gy + rad), fill=col)
    left = 30 if r is None else r - 1
    text_c(d, (x1 - 150, gy), ('1位まで あと' + str(left)) if left > 0 else 'いよいよ1位', 34, fill=(220, 230, 240), stroke=0)

def cap_draw(d, L, t, cx, cy, maxw, maxsz, first):
    if 'cap' not in L: return
    s = pop_scale(t, L['t0'] + (0.0 if first else 0.2)) or (1 if first else 0)
    if not s: return
    ls = L['cap'].split('\n')
    sz = min(maxsz, int(maxw / max(len(x) for x in ls)))
    for j, ln in enumerate(ls):
        text_c(d, (cx, cy + (j - (len(ls) - 1) / 2) * (sz + 22)), ln, max(1, int(sz * s)), fill=(255, 80, 80) if j == len(ls) - 1 else 'white', stroke=max(8, sz // 10))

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
