import sys, math, random
sys.path.insert(0, '/home/claude/youtube-videos/pipeline/examples/s1/jack')
import eng
from eng import *
import hz
from jk import horses_and_sub, cap_draw, ring, Z, K, GREEN, BLUE
from PIL import Image, ImageDraw, ImageFilter
import numpy as np
import wave

NAMES = ['競馬（単勝）', 'ボートレース', 'パチンコ', '宝くじ', 'FX']
SHORTN = ['競馬', 'ボート', 'パチンコ', '宝くじ', 'FX']
COLS = [(240, 150, 60), (80, 170, 255), (200, 120, 240), (255, 95, 110), (140, 220, 170)]
RATE = [0.80, 0.75, 0.85, 0.457, None]
HORSE_IMG = Image.open(HORSE).convert('RGBA')
_hc = {}
def mini_horse(col, s):
    k = (col, s)
    if k not in _hc:
        im = HORSE_IMG.copy(); im.thumbnail((s, s))
        a = np.asarray(im).astype(np.float32)
        lum = a[..., :3].mean(axis=2, keepdims=True) / 255
        a[..., :3] = lum * np.array(col) * 1.1 + 20
        _hc[k] = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))
    return _hc[k]

def noise(i, u, amp):
    # 決まったゆらぎ（最後は0に収束）
    r = random.Random(i)
    ph = [r.uniform(0, 6.28) for _ in range(3)]
    v = sum(math.sin(u * (5 + 4 * j) + ph[j]) / (j + 1) for j in range(3))
    return v * amp * math.sin(math.pi * min(1, u))

def bal(i, u):
    """u=0..1（1000回の進み）。残高（万円）"""
    r = RATE[i]
    if r is None: return 100
    base = 100 - (100 - r * 100) * u
    if i == 3:  # 宝くじ：ほぼまっすぐ減り、ときどき小さく戻る
        return base + noise(i, u * 3, 1.2)
    return base + noise(i, u, 3.5 if i == 2 else 2.5)

def bg_grad(size, top=(16, 20, 40), bot=(6, 8, 16)):
    w, h = size
    a = np.linspace(0, 1, h)[:, None, None]
    arr = np.array(top)[None, None] * (1 - a) + np.array(bot)[None, None] * a
    return Image.fromarray(np.repeat(arr, w, axis=1).astype(np.uint8))

_frames = {}
def b3d(kind, size, lt, speed=1.0):
    d = '/home/claude/gb/b3d/frames/b_' if kind == 'balls' else '/home/claude/gb/b3d/sframes/s_'
    n = 41 if kind == 'balls' else 45
    f = min(n - 1, int(lt * 30 * 0.5 * speed))  # 15fps 相当でゆっくり
    key = (kind, f, size)
    if key not in _frames:
        _frames[key] = Image.open(f'{d}{f:04d}.jpg').convert('RGB').resize(size, Image.BICUBIC)
    return _frames[key]

def stack_draw(d, x, base, wdt, val, col, lt=0, fly=False, scale=1.0):
    """札束の山（白紙の束＋帯。お札の絵柄はかかない）。val=万円"""
    n = max(0, int(round(val / 5)))  # 1段＝5万円
    hh = 12 * scale
    for k in range(n):
        y = base - k * hh
        d.rectangle((x - wdt / 2, y - hh + 2, x + wdt / 2, y), fill=(226, 220, 190), outline=(150, 140, 110))
        d.rectangle((x - wdt * 0.08, y - hh + 2, x + wdt * 0.08, y), fill=col)
    if fly and n > 0:
        for j in range(3):
            k = (lt * 1.6 + j / 3) % 1
            fx = x + (k * 160 - 20) * (1 if j % 2 else -1); fy = base - n * hh - k * 140 + 60 * k * k
            d.polygon([(fx - 26, fy - 8), (fx + 26, fy - 14), (fx + 26, fy + 6), (fx - 26, fy + 12)], fill=(226, 220, 190), outline=(150, 140, 110))
    return base - n * hh

def carrots(d, w, h, lt, fall=False):
    rnd = random.Random(2); n = min(30, int(lt / 0.06) + 1)
    for i in range(n):
        x = rnd.uniform(0.15, 0.85) * w; y0 = rnd.uniform(-0.2, 0.3) * h
        y = min(h * 0.82 - (i % 5) * 18, y0 + (lt - i * 0.06) * h * 0.9)
        if fall: y += (lt ** 2) * h * 1.5
        a = rnd.uniform(-0.6, 0.6)
        L = 70; dx, dy = math.sin(a) * L, math.cos(a) * L
        d.polygon([(x - 13 * math.cos(a), y + 13 * math.sin(a)), (x + 13 * math.cos(a), y - 13 * math.sin(a)), (x + dx, y + dy)], fill=(255, 140, 40))
        d.line((x, y, x - dx * 0.35, y - dy * 0.35), fill=(80, 200, 90), width=8)

def man(v):
    if v >= 10: return f'{v:.0f}万円'
    if v >= 1:
        a = int(v); b = int(round((v - a) * 10))
        if b == 10: a, b = a + 1, 0
        return f'{a}万{b}000円' if b else f'{a}万円'
    return f'約{round(v * 100) * 100:.0f}円'

def lanes(d, w, h, vals, idx, hl=None, counter=None, labels_a=None, t=0, im_=None):
    top = h * 0.30; gap = h * 0.105; x0 = w * 0.29; x1 = w * 0.73
    if counter is not None:
        text_c(d, (w / 2, h * 0.19), f'{counter:,}回目', int(h * 0.075), fill='white', stroke=6)
        d.text((w / 2, h * 0.255), '1回1000円', font=font(int(h * 0.03)), fill=(170, 180, 200), anchor='mm')
    for j, i in enumerate(idx):
        y = top + j * gap
        a = 1 if labels_a is None else labels_a[j]
        if a <= 0: continue
        col = COLS[i] if (hl is None or hl == i) else tuple(c // 2 for c in COLS[i])
        d.text((x0 - 14, y), SHORTN[i], font=font(int(h * 0.042)), fill=col, anchor='rm')
        d.rounded_rectangle((x0, y - h * 0.028, x1, y + h * 0.028), 10, fill=(30, 34, 50))
        v = vals[j]
        if v is None:
            d.text(((x0 + x1) / 2, y), 'あとで', font=font(int(h * 0.032)), fill=(130, 140, 160), anchor='mm'); continue
        xe = x0 + (x1 - x0) * max(0, min(1.05, v / 100))
        d.rounded_rectangle((x0, y - h * 0.028, max(x0 + 20, xe), y + h * 0.028), 10, fill=col)
        d.line((x1, y - h * 0.04, x1, y + h * 0.04), fill=(255, 255, 255), width=2)
        hm = mini_horse(col, int(h * 0.085))
        bob = int(abs(math.sin(t * 12 + j)) * 6)
        im_.paste(hm, (int(xe - hm.width * 0.6), int(y - hm.height * 0.75) - bob), hm)
        tx = man(v); d.text((x1 + 10, y), tx, font=font(int(h * (0.036 if len(tx) <= 5 else 0.027))), fill='white', anchor='lm')
    d.text((x1, top - gap * 0.7), '100万円', font=font(int(h * 0.026)), fill=(200, 200, 210), anchor='mm')

def window_content(t, L, size):
    w, h = size; lt = t - L['t0']; dur = max(0.4, L['t1'] - L['t0'])
    fx = L.get('fx', 'title')
    if fx == 'balls': return b3d('balls', size, lt, L.get('spd', 1))
    if fx == 'stack3d': return b3d('stack', size, lt, L.get('spd', 1))
    im = bg_grad(size); d = ImageDraw.Draw(im)
    if fx in ('title', 'stacks5', 'shrink'):
        xs = [w * (0.23 + 0.135 * i) for i in range(5)]
        for i in range(5):
            if fx == 'title': v = 100
            elif fx == 'shrink': v = 100 - (100 - (RATE[i] or 0.99) * 100) * ease(lt / 2.5)
            else: v = (RATE[i] or 0.99) * 100
            top = stack_draw(d, xs[i], h * 0.80, w * 0.105, v, COLS[i], lt, fly=(fx == 'shrink' and lt < 2.5), scale=1.15)
            d.text((xs[i], h * 0.845), SHORTN[i], font=font(int(h * 0.032)), fill=COLS[i], anchor='mm')
            if fx != 'title':
                d.text((xs[i], top - 26), '少し減' if RATE[i] is None else man(v), font=font(int(h * 0.03)), fill='white', anchor='mm')
        if fx != 'stacks5':
            d.line((w * 0.08, h * 0.80 - 20 * 12 * 1.15, w * 0.92, h * 0.80 - 20 * 12 * 1.15), fill=(255, 255, 255), width=2)
            d.text((w * 0.88, h * 0.80 - 20 * 12 * 1.15 - 20), '100万円', font=font(int(h * 0.026)), fill=(220, 220, 230), anchor='rm')
        else:
            yl = h * 0.80 - 20 * 12 * 1.15
            for xx in range(int(w * 0.08), int(w * 0.92), 24): d.line((xx, yl, xx + 12, yl), fill=(255, 255, 255), width=2)
            d.text((w * 0.12, yl - 20), 'スタートの100万円', font=font(int(h * 0.026)), fill=(220, 220, 230), anchor='lm')
    elif fx == 'lanes_intro':
        idx = [0, 1, 2, 3, 4]; la = [ease((lt - j * 0.35) / 0.25) for j in range(5)]
        lanes(d, w, h, [100] * 5, idx, labels_a=la, t=t, im_=im)
    elif fx == 'race':
        idx = L.get('lanes', [0, 1, 2, 3, 4]); u0, u1 = L.get('u', (0, 1))
        u = u0 + (u1 - u0) * min(1, lt / min(dur, L.get('rd', dur)))
        vals = [None if RATE[i] is None else bal(i, u) for i in idx]
        lanes(d, w, h, vals, idx, hl=L.get('hl'), counter=int(round(u * 1000)), t=t, im_=im)
    elif fx == 'count':
        lanes(d, w, h, [None if RATE[i] is None else 100 for i in range(5)], [0, 1, 2, 3, 4], t=t, im_=im)
        if t >= L['t1']:
            n = 3 - int(t - L['t1'])
            if n >= 1:
                k = (t - L['t1']) % 1
                d.rectangle((0, 0, w, h), fill=(0, 0, 0))
                im = Image.blend(im, Image.new('RGB', size, (0, 0, 0)), 0.0)
                d.text((w / 2, h / 2), str(n), font=font(int(h * 0.4 * (1.15 - 0.15 * ease(k * 3)))), fill='white', stroke_width=12, stroke_fill='black', anchor='mm')
    elif fx in ('carrot', 'carrot_fall'):
        stack_draw(d, w * 0.5, h * 0.85, w * 0.3, L.get('cv', 54), COLS[3], scale=1.2)
        carrots(d, w, h, lt if fx == 'carrot' else 1.8 + lt, fall=(fx == 'carrot_fall'))
    elif fx == 'take':
        x0, x1, y = w * 0.18, w * 0.82, h * 0.52
        k = ease((lt - 0.4) / 1.0)
        d.text((w / 2, h * 0.36), '1000円 賭けると…', font=font(int(h * 0.05)), fill='white', anchor='mm')
        xm = x0 + (x1 - x0) * 0.75
        d.rounded_rectangle((x0, y - 50, xm, y + 50), 12, fill=(80, 170, 255))
        d.text(((x0 + xm) / 2, y), '750円', font=font(int(h * 0.05)), fill='white', anchor='mm')
        dx = k * w * 0.2; dy = k * h * 0.25
        d.rounded_rectangle((xm + 6 + dx * 0.2, y - 50 + dy, x1 + dx * 0.2, y + 50 + dy), 12, fill=(255, 95, 110))
        d.text(((xm + x1) / 2 + dx * 0.2, y + dy), '250円', font=font(int(h * 0.04)), fill='white', anchor='mm')
        if k > 0.3: d.text((w / 2, h * 0.86), '先に主催者の取り分', font=font(int(h * 0.04)), fill=(255, 150, 160), anchor='mm')
        d.text((w / 2, h * 0.68), '平均でもどってくる分', font=font(int(h * 0.032)), fill=(170, 210, 255), anchor='mm')
    elif fx == 'fxline':
        rnd = random.Random(11); pts = []; v = 0.5; n = min(160, int(lt * 60) + 2)
        for i in range(n):
            v += rnd.gauss(0, 0.035); v = min(0.82, max(0.18, v)); pts.append((w * 0.1 + i * w * 0.8 / 160, h * (1 - v)))
        d.line((w * 0.1, h * 0.5, w * 0.9, h * 0.5), fill=(90, 100, 120), width=2)
        if len(pts) > 1: d.line(pts, fill=COLS[4], width=6)
        d.text((w / 2, h * 0.12), '上がる？下がる？', font=font(int(h * 0.055)), fill='white', anchor='mm')
    elif fx == 'repeat':
        idx = [0, 1, 3]; c = min(10, (lt / max(0.5, min(dur, L.get('rd', dur)))) * 10) if L.get('anim', True) else 10
        cc = L.get('cmax', 10); c = min(c, cc)
        text_c(d, (w / 2, h * 0.19), f'{int(c)}周目（{int(c) * 1000:,}回）', int(h * 0.06), fill='white', stroke=6)
        lanes(d, w, h, [RATE[i] ** c * 100 for i in idx], idx, hl=L.get('hl'), t=t, im_=im)
    elif fx == 'kenshu':
        items = [('単勝', 80), ('3連単', 72.5), ('WIN5', 70)]
        n = L.get('k', 3); x0, x1 = w * 0.30, w * 0.80
        d.text((w / 2, h * 0.22), '競馬（JRA）の払戻率', font=font(int(h * 0.05)), fill='white', anchor='mm')
        for j, (nm, v) in enumerate(items):
            y = h * (0.36 + j * 0.15)
            d.text((x0 - 14, y), nm, font=font(int(h * 0.045)), fill=COLS[0], anchor='rm')
            d.rounded_rectangle((x0, y - 28, x1, y + 28), 10, fill=(30, 34, 50))
            if j < n:
                k = ease((lt - (0.2 if j == n - 1 else -1)) / 0.6) if j == n - 1 else 1
                d.rounded_rectangle((x0, y - 28, x0 + (x1 - x0) * v / 100 * k, y + 28), 10, fill=COLS[0])
                d.text((x1 + 12, y), f'{v}%', font=font(int(h * 0.04)), fill='white', anchor='lm')
        d.text((w / 2, h * 0.84), '当てるのが難しいほど、引かれる分が多い', font=font(int(h * 0.03)), fill=(200, 205, 220), anchor='mm')
    elif fx == 'big':
        bl = L['bigt'].split('\n')
        for j, ln in enumerate(bl): text_c(d, (w / 2, h * 0.42 + (j - (len(bl) - 1) / 2) * h * 0.12), ln, int(h * 0.09), fill='white', stroke=8)
    return im

import hashlib, shutil, os
_tts0 = eng.tts
def _tts(text, spk, out, speed=1.12):
    h = hashlib.md5(f'{text}|{spk}|{speed}'.encode()).hexdigest()
    c = f'/home/claude/gb/ttscache/{h}.wav'
    if not os.path.exists(c):
        os.makedirs('/home/claude/gb/ttscache', exist_ok=True); _tts0(text, spk, c, speed)
    shutil.copy(c, out)
    with wave.open(out) as w: return w.getnframes() / w.getframerate()
eng.tts = _tts
