"""#136 全力で走る馬、口で息ができない（作例 hb）。合体型の共通部品"""
import sys, math, random
sys.path.insert(0, '/home/claude/youtube-videos/pipeline/examples/gb')
sys.path.insert(0, '/home/claude/youtube-videos/pipeline/examples/s1/jack')
from gbk import *   # eng, horses_and_sub, cap_draw, ring, Z, K, GREEN, bg_grad, carrots, text_c, font, ease, photo
import gbk
PH = 'uma-kokyu/'
AIR = (150, 215, 255)

def _photo(name, size, lt, zoom=(1.0, 1.10), focus=(0.5, 0.5), dark=0.0):
    im = photo(PH + name, size, lt, zoom, 6, focus)
    if dark: im = Image.blend(im, Image.new('RGB', size, (6, 8, 16)), dark)
    return im

def puffs(d, x, y, lt, rate=2.2, dirx=-1, n=3, big=1.0):
    """鼻先の息（白い半透明の輪）"""
    for j in range(n):
        k = (lt * rate + j / n) % 1
        r = (12 + 60 * k) * big
        a = int(200 * (1 - k))
        cx = x + dirx * k * 120 * big; cy = y - k * 20
        d.ellipse((cx - r, cy - r * 0.7, cx + r, cy + r * 0.7), outline=(235, 245, 255, a), width=max(2, int(6 * (1 - k))))

def lungs(d, cx, cy, s, k, col=(255, 140, 150)):
    """肺のアイコン（k=0..1 ふくらみ）"""
    sc = 0.8 + 0.25 * k
    for sx in (-1, 1):
        x0 = cx + sx * 18 * s
        bb = (x0 - (90 if sx < 0 else 0) * s * sc, cy - 110 * s * sc, x0 + (90 if sx > 0 else 0) * s * sc, cy + 100 * s * sc)
        d.rounded_rectangle(bb, int(60 * s * sc), fill=col)
    d.rectangle((cx - 12 * s, cy - 170 * s, cx + 12 * s, cy - 60 * s), fill=(230, 200, 205))

def head_diagram(im, d, w, h, k, lt, mouth=False, human=False, flip=False):
    """馬の頭の断面の図（単純化）。k=見せる段階"""
    # 頭の形（左向き）
    pts = [(w * 0.10, h * 0.48), (w * 0.12, h * 0.36), (w * 0.30, h * 0.26), (w * 0.62, h * 0.20), (w * 0.80, h * 0.24),
           (w * 0.88, h * 0.40), (w * 0.86, h * 0.70), (w * 0.95, h * 0.98), (w * 0.62, h * 0.98), (w * 0.58, h * 0.70),
           (w * 0.40, h * 0.66), (w * 0.16, h * 0.62)]
    d.polygon(pts, fill=(96, 70, 52))
    d.line(pts + [pts[0]], fill=(150, 115, 85), width=4)
    # 鼻の道（上）
    nose = [(w * 0.12, h * 0.41), (w * 0.35, h * 0.36), (w * 0.60, h * 0.36), (w * 0.70, h * 0.44)]
    d.line(nose, fill=(40, 60, 95), width=int(h * 0.055), joint='curve')
    # 口の中（下）
    mo = [(w * 0.14, h * 0.56), (w * 0.38, h * 0.55), (w * 0.60, h * 0.53)]
    d.line(mo, fill=(120, 50, 55), width=int(h * 0.05), joint='curve')
    # 気管（前）と食道（後ろ）
    d.line([(w * 0.70, h * 0.46), (w * 0.70, h * 0.98)], fill=(40, 60, 95), width=int(h * 0.06))
    d.line([(w * 0.80, h * 0.50), (w * 0.80, h * 0.98)], fill=(120, 50, 55), width=int(h * 0.045))
    # ふた（軟口蓋）と のどの入り口（喉頭蓋）
    if k >= 1 and flip:
        wob = math.sin(lt * 14) * h * 0.02
        d.line([(w * 0.58, h * 0.50), (w * 0.66, h * 0.40 + wob)], fill=(255, 90, 90), width=int(h * 0.02))
        d.ellipse((w * 0.665, h * 0.475, w * 0.715, h * 0.525), fill=(255, 90, 90))
        for j in range(3):
            r = h * (0.04 + 0.03 * ((lt * 2 + j / 3) % 1))
            d.arc((w * 0.64 - r, h * 0.44 - r, w * 0.64 + r, h * 0.44 + r), 200, 340, fill=(255, 200, 200), width=3)
    elif k >= 1:
        gl = 0.6 + 0.4 * math.sin(lt * 6) if k in (1, 2) else 1
        col = (int(255 * gl), int(210 * gl), 80)
        d.line([(w * 0.58, h * 0.50), (w * 0.69, h * 0.48)], fill=col, width=int(h * 0.02))
        d.ellipse((w * 0.665, h * 0.455, w * 0.715, h * 0.505), fill=col)
    lab = int(h * 0.036)
    d.text((w * 0.22, h * 0.31), '鼻', font=font(lab), fill=AIR, anchor='mm')
    d.text((w * 0.22, h * 0.63), '口', font=font(lab), fill=(255, 170, 170), anchor='mm')
    d.text((w * 0.70, h * 0.92), '気管\n（肺へ）', font=font(int(lab * 0.8)), fill='white', anchor='mm', align='center')
    d.text((w * 0.90, h * 0.80), '食道\n（胃へ）', font=font(int(lab * 0.8)), fill=(255, 190, 190), anchor='mm', align='center')
    if k >= 1:
        d.text((w * 0.50, h * 0.17), 'ふた（軟口蓋）', font=font(lab), fill=(255, 215, 90), anchor='mm')
        d.line([(w * 0.55, h * 0.20), (w * 0.62, h * 0.47)], fill=(255, 215, 90), width=3)
    # 空気のつぶ：鼻 → 気管
    if k >= 3 and not flip:
        path = nose + [(w * 0.70, h * 0.60), (w * 0.70, h * 0.98)]
        seg = [math.dist(path[i], path[i + 1]) for i in range(len(path) - 1)]; L = sum(seg)
        for j in range(14):
            u = ((lt * 0.5 + j / 14) % 1) * L
            for i, s in enumerate(seg):
                if u <= s:
                    f = u / s; x = path[i][0] + (path[i + 1][0] - path[i][0]) * f; y = path[i][1] + (path[i + 1][1] - path[i][1]) * f
                    d.ellipse((x - 9, y - 9, x + 9, y + 9), fill=AIR); break
                u -= s
    if mouth:
        # 口から入った空気は、ふたで止まる
        for j in range(6):
            u = min(1, ((lt * 0.6 + j / 6) % 1) * 1.3)
            x = w * (0.10 + 0.45 * u); y = h * 0.555
            d.ellipse((x - 8, y - 8, x + 8, y + 8), fill=(200, 200, 210))
        if lt > 0.6:
            cx, cy, r = w * 0.585, h * 0.535, h * 0.045
            d.line((cx - r, cy - r, cx + r, cy + r), fill=(255, 70, 70), width=10)
            d.line((cx - r, cy + r, cx + r, cy - r), fill=(255, 70, 70), width=10)

def bathtub(d, x, y, bw, bh, f):
    d.rounded_rectangle((x, y, x + bw, y + bh), 14, fill=(30, 36, 56), outline=(220, 225, 235), width=4)
    if f > 0:
        top = min(y + bh - 30, y + bh - (bh - 8) * f)
        d.rounded_rectangle((x + 6, top, x + bw - 6, y + bh - 6), 10, fill=AIR)

def bottle(d, x, y, s, f):
    d.rounded_rectangle((x, y + 20 * s, x + 44 * s, y + 130 * s), int(12 * s), outline=(220, 230, 240), width=3)
    d.rectangle((x + 14 * s, y, x + 30 * s, y + 20 * s), fill=(220, 230, 240))
    if f > 0:
        d.rounded_rectangle((x + 4, min(y + 130 * s - 26, y + 130 * s - (106 * s) * f), x + 44 * s - 4, y + 130 * s - 4), int(10 * s), fill=AIR)

def window_content(t, L, size):
    w, h = size; lt = t - L['t0']; dur = max(0.4, L['t1'] - L['t0'])
    fx = L.get('fx', 'photo')
    if fx == 'photo':
        im = _photo(L.get('img', 'p3.jpg'), size, lt, L.get('zoom', (1.0, 1.10)), L.get('focus', (0.5, 0.5)), L.get('dark', 0.0))
        if 'puff' in L:
            ov = Image.new('RGBA', size, (0, 0, 0, 0)); od = ImageDraw.Draw(ov)
            px, py = L['puff']; puffs(od, w * px, h * py, lt, L.get('rate', 2.2), L.get('dirx', -1), big=L.get('pbig', 1.0))
            im = Image.alpha_composite(im.convert('RGBA'), ov).convert('RGB')
        if L.get('hl'):
            d = ImageDraw.Draw(im); hx, hy, hr = L['hl']; k = ease(lt / 0.5)
            r = hr * h * (1.4 - 0.4 * k)
            d.ellipse((w * hx - r, h * hy - r, w * hx + r, h * hy + r), outline=(255, 215, 90), width=8)
    elif fx == 'diagram':
        im = bg_grad(size, (24, 30, 52), (8, 10, 20))
        sw, sh = int(w * 0.80), int(h * 0.80)
        sub = bg_grad((sw, sh), (24, 30, 52), (12, 14, 26)); sd = ImageDraw.Draw(sub)
        head_diagram(sub, sd, sw, sh, L.get('k', 0), lt, L.get('mouth', False), flip=L.get('flip', False))
        im.paste(sub, ((w - sw) // 2, int(h * 0.06)))
    elif fx == 'meter':
        im = _photo(L.get('img', 'p3.jpg'), size, lt, dark=0.62); d = ImageDraw.Draw(im)
        v1 = L.get('val', 1800); v0 = L.get('v0', 0)
        v = v0 + (v1 - v0) * (ease(lt / min(dur, L.get('rd', 1.6))) if L.get('anim') else 1)
        tx, ty, tw, th = w * 0.30, h * 0.30, w * 0.40, h * 0.42
        d.rounded_rectangle((tx, ty, tx + tw, ty + th), 20, outline=(230, 235, 245), width=6)
        f = min(1, v / 1800)
        if f > 0: d.rounded_rectangle((tx + 8, min(ty + th - 40, ty + th - (th - 16) * f), tx + tw - 8, ty + th - 8), 14, fill=AIR)
        text_c(d, (w / 2, h * 0.20), L.get('mlab', '1分に吸う空気'), int(h * 0.05), fill='white', stroke=6)
        if not L.get('nonum'): text_c(d, (w / 2, h * 0.83), f'{int(v):,}L' + ('以上' if v >= 1800 and L.get('ijo', True) else ('未満' if L.get('miman') else '')), int(h * 0.10), fill='white', stroke=8)
    elif fx == 'bars':
        im = bg_grad(size, (20, 26, 46), (8, 10, 20)); d = ImageDraw.Draw(im)
        k = L.get('k', 2); base = h * 0.78; top = h * 0.20
        items = [('人（全力）', 97, (120, 225, 170)), ('馬（全力）', 1800, AIR)]
        for j, (nm, v, col) in enumerate(items):
            x = w * (0.33 + 0.34 * j)
            if j >= k and not (j == 1 and k == 1):
                d.text((x, base + 40), nm, font=font(int(h * 0.04)), fill=(120, 125, 140), anchor='mm'); continue
            if j == 1 and k == 1:
                d.text((x, base - 60), '？', font=font(int(h * 0.15)), fill='white', anchor='mm')
                d.text((x, base + 40), nm, font=font(int(h * 0.04)), fill=col, anchor='mm'); continue
            g = ease((lt - 0.1) / 0.9) if (j == k - 1 and L.get('grow', True)) else 1
            hh = (base - top) * v / 1800 * g
            d.rounded_rectangle((x - w * 0.11, base - max(8, hh), x + w * 0.11, base), 12, fill=col)
            d.text((x, base + 40), nm, font=font(int(h * 0.04)), fill=col, anchor='mm')
            d.text((x, base - max(8, hh) - 36), '約100L' if j == 0 else f'{v:,}L以上', font=font(int(h * 0.045)), fill='white', anchor='mm')
        d.text((w / 2, h * 0.12), '1分に吸う空気', font=font(int(h * 0.04)), fill=(200, 205, 220), anchor='mm')
    elif fx == 'baths':
        im = bg_grad(size, (20, 26, 46), (8, 10, 20)); d = ImageDraw.Draw(im)
        n = 9; bw, bh = w * 0.18, h * 0.12
        for i in range(n):
            r, c = divmod(i, 3)
            x = w * (0.19 + c * 0.22); y = h * (0.24 + r * 0.17)
            f = max(0, min(1, (lt / min(dur, 2.4)) * n - i)) if L.get('anim', True) else (0 if L.get('k0') else 1)
            bathtub(d, x, y, bw, bh, f)
        nf = min(9, int(lt / min(dur, 2.4) * n) + 1) if L.get('anim', True) else 9
        if not L.get('k0'): text_c(d, (w / 2, h * 0.82), f'お風呂 {nf}杯', int(h * 0.08), fill='white', stroke=7)
        d.text((w / 2, h * 0.15), '1杯200Lで計算', font=font(int(h * 0.034)), fill=(200, 205, 220), anchor='mm')
    elif fx == 'bottles':
        im = bg_grad(size, (20, 26, 46), (8, 10, 20)); d = ImageDraw.Draw(im)
        s = h / 900
        for i in range(15):
            r, c = divmod(i, 5)
            f = max(0, min(1, (lt / min(dur, 1.8)) * 15 - i))
            bottle(d, w * (0.20 + c * 0.13), h * (0.22 + r * 0.19), s, f)
        text_c(d, (w / 2, h * 0.86), '2Lボトル15本＝1秒', int(h * 0.065), fill='white', stroke=7)
    elif fx == 'stride':
        im = _photo(L.get('img', 'p3.jpg'), size, lt, dark=0.55); d = ImageDraw.Draw(im)
        hz = L.get('hz', 2.2); ph = (lt * hz) % 1
        k = 0.5 - 0.5 * math.cos(ph * 2 * math.pi)
        lungs(d, w * 0.5, h * 0.46, h / 900, k)
        step = int(lt * hz) + 1
        text_c(d, (w / 2, h * 0.17), '吸う' if ph < 0.5 else '吐く', int(h * 0.08), fill=AIR if ph < 0.5 else (255, 190, 150), stroke=7)
        # 足音のしるし
        for j in range(4):
            x = w * (0.26 + j * 0.16); on = (int(lt * hz * 4) % 4) == j
            d.ellipse((x - 18, h * 0.72 - 18, x + 18, h * 0.72 + 18), fill=(255, 215, 90) if on else (70, 74, 90))
        text_c(d, (w / 2, h * 0.84), f'{step}歩目＝{step}回目の息', int(h * 0.055), fill='white', stroke=6)
    elif fx == 'o2':
        im = bg_grad(size, (26, 20, 36), (8, 8, 16)); d = ImageDraw.Draw(im)
        k = ease(lt / min(dur, 2.2)) if L.get('anim', True) else 1
        drop = L.get('drop', True)
        for j, (nm, v, col) in enumerate([('吸う空気', 1.0, AIR), ('血の中の酸素', 1 - (0.35 * k if drop else 0), (255, 120, 120))]):
            y = h * (0.38 + j * 0.24)
            d.text((w * 0.50, y - h * 0.07), nm, font=font(int(h * 0.045)), fill=col, anchor='mm')
            d.rounded_rectangle((w * 0.18, y - 26, w * 0.82, y + 26), 14, fill=(40, 40, 56))
            d.rounded_rectangle((w * 0.18, y - 26, w * 0.18 + w * 0.64 * v, y + 26), 14, fill=col)
        if drop and k > 0.6: text_c(d, (w / 2, h * 0.84), '足りない！', int(h * 0.08), fill=(255, 110, 110), stroke=7)
        d.text((w / 2, h * 0.17), '全力で走っているとき', font=font(int(h * 0.04)), fill=(210, 205, 220), anchor='mm')
    elif fx == 'count':
        im = _photo('p3.jpg', size, lt, dark=0.5); d = ImageDraw.Draw(im)
        text_c(d, (w / 2, h * 0.42), '1分で\n何L？', int(h * 0.13), fill='white', stroke=8)
        if t >= L['t1']:
            n = 3 - int(t - L['t1'])
            if n >= 1:
                kk = (t - L['t1']) % 1
                im = Image.blend(im, Image.new('RGB', size, (0, 0, 0)), 0.6); d = ImageDraw.Draw(im)
                d.text((w / 2, h / 2), str(n), font=font(int(h * 0.4 * (1.15 - 0.15 * ease(kk * 3)))), fill='white', stroke_width=12, stroke_fill='black', anchor='mm')
    elif fx in ('carrot', 'carrot_fall'):
        im = _photo('p2.jpg', size, lt, dark=0.45); d = ImageDraw.Draw(im)
        carrots(d, w, h, lt if fx == 'carrot' else 1.8 + lt, fall=(fx == 'carrot_fall'))
    elif fx == 'quiz':
        im = bg_grad(size, (24, 30, 52), (8, 10, 20)); d = ImageDraw.Draw(im)
        text_c(d, (w / 2, h * 0.20), L['qn'], int(h * 0.07), fill=(255, 215, 90), stroke=6)
        ql = L['q'].split('\n')
        for j, ln in enumerate(ql): text_c(d, (w / 2, h * (0.38 + j * 0.10)), ln, int(h * 0.065), fill='white', stroke=6)
        for j, ch in enumerate(L.get('opts', [])):
            y = h * (0.62 + j * 0.10); ok = L.get('ans') == j
            d.rounded_rectangle((w * 0.22, y - h * 0.04, w * 0.78, y + h * 0.04), 16, fill=(60, 140, 90) if ok else (36, 42, 64), outline=(200, 205, 220), width=3)
            d.text((w / 2, y), ch, font=font(int(h * 0.045)), fill='white', anchor='mm')
        if t >= L['t1'] and 'ans' not in L:
            n = 3 - int(t - L['t1'])
            if n >= 1: text_c(d, (w * 0.86, h * 0.22), str(n), int(h * 0.12), fill='white', stroke=8)
    elif fx == 'big':
        im = bg_grad(size, (24, 30, 52), (8, 10, 20)); d = ImageDraw.Draw(im)
        bl = L['bigt'].split('\n')
        for j, ln in enumerate(bl): text_c(d, (w / 2, h * 0.45 + (j - (len(bl) - 1) / 2) * h * 0.13), ln, int(h * (0.09 if len(ln) < 9 else 0.07)), fill='white', stroke=8)
    else:
        im = bg_grad(size)
    if L.get('flash') and lt < 0.12:
        im = Image.blend(im, Image.new('RGB', size, 'white'), 0.5)
    return im

import hashlib, shutil, os, wave
def _tts(text, spk, out, speed=1.12):
    hsh = hashlib.md5(f'{text}|{spk}|{speed}'.encode()).hexdigest()
    c = f'/home/claude/hb/ttscache/{hsh}.wav'
    if not os.path.exists(c):
        os.makedirs('/home/claude/hb/ttscache', exist_ok=True); gbk._tts0(text, spk, c, speed)
    shutil.copy(c, out)
    with wave.open(out) as w_: return w_.getnframes() / w_.getframerate()
eng.tts = _tts

def hooks_from(lines, window, meter, extra=None):
    pays = []; reach = []
    for i, L in enumerate(lines):
        if L.get('pay'): pays.append(round(L['t0'] + (0.3 if i == 0 else 0.25), 2))
    for i, L in enumerate(lines):
        if L.get('miss'):
            fl = lines[i + 1]; nx = next(M for M in lines[i + 1:] if M.get('lv2'))
            b = round(fl['t0'] + 0.25, 2); reach.append(dict(a=round(L['t0'], 2), b=b, miss=True))
            reach.append(dict(a=round(b + 0.2, 2), b=round(nx['t0'] + 0.25, 2), level=2))
        if L.get('reach'):
            reach.append(dict(a=round(max(0, L['t0'] + 0.25 - L['reach']), 2), b=round(L['t0'] + 0.25, 2)))
    d = dict(window=window, meter=meter, payoffs=pays, reach=reach)
    if extra: d.update(extra)
    return d
