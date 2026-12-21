import sys, math, random
sys.path.insert(0, '/home/claude/youtube-videos/pipeline/examples/gb')
sys.path.insert(0, '/home/claude/youtube-videos/pipeline/examples/s1/jack')
from gbk import *   # eng, horses_and_sub, cap_draw, ring, Z, K, GREEN, bg_grad, stack_draw, carrots, text_c, font, ease
import gbk
# 1ユニット（2000万枚）の当せん金（2026年 年末ジャンボ 第1134回、都道府県の公式発表）
GR = [('1等', 7.0, '7億円×1本', (235, 70, 80)),
      ('前後賞', 3.0, '1.5億円×2本', (240, 120, 90)),
      ('2等', 1.0, '1億円×1本', (240, 150, 110)),
      ('3等', 0.2, '1000万円×2本', (230, 170, 140)),
      ('4等', 0.6, '100万円×60本', (210, 170, 200)),
      ('組違い賞', 0.199, '10万円×199本', (190, 160, 220)),
      ('5等', 6.0, '1万円×6万本', (110, 170, 255)),
      ('6等', 6.0, '3000円×20万本', (90, 200, 230)),
      ('7等', 6.0, '300円×200万本', (120, 225, 170))]
PAPER = (226, 220, 190)

def oku(v):
    if v >= 1: 
        s = f'{v:.1f}'.rstrip('0').rstrip('.')
        return f'{s}億円'
    return f'{v * 10000:.0f}万円'

def pile(d, x, base, wdt, segs, hh=15, label=None, lt=0):
    """segs: list of (億円, color). 1段=2億円（端数は薄い段）"""
    y = base
    for v, col in segs:
        h = v / 2 * hh
        if h <= 0: continue
        n = max(1, int(round(v / 2)))
        d.rectangle((x - wdt / 2, y - h, x + wdt / 2, y), fill=col)
        k = 0
        while k * hh < h - 1:
            yy = y - k * hh
            d.line((x - wdt / 2, yy, x + wdt / 2, yy), fill=tuple(max(0, c - 60) for c in col), width=2)
            k += 1
        y -= h
    return y

def window_content(t, L, size):
    w, h = size; lt = t - L['t0']; dur = max(0.4, L['t1'] - L['t0'])
    fx = L.get('fx', 'title')
    if fx == 'stack3d':
        d_ = '/home/claude/jb/b3d/sframes/s_'
        f = min(44, int(lt * 15 * L.get('spd', 1)))
        key = ('s', f, size)
        if key not in gbk._frames:
            gbk._frames[key] = Image.open(f'{d_}{f:04d}.jpg').convert('RGB').resize(size, Image.BICUBIC)
        return gbk._frames[key]
    im = bg_grad(size, (18, 22, 44), (6, 8, 18)); d = ImageDraw.Draw(im)
    if fx == 'title':
        top = pile(d, w / 2, h * 0.80, w * 0.36, [(60, PAPER)], hh=15)
        d.rectangle((w / 2 - w * 0.025, top, w / 2 + w * 0.025, h * 0.80), fill=(150, 40, 50))
        # 山のどこかに1等の1枚（光る）
        gl = 0.5 + 0.5 * math.sin(t * 5)
        gx, gy = w * 0.5, h * 0.80 - 30 * 15 * 0.45
        for r in range(40, 0, -8):
            d.ellipse((gx - r * 2, gy - r, gx + r * 2, gy + r), fill=(255, int(120 + 80 * gl * r / 40), 120))
        d.rectangle((gx - 44, gy - 16, gx + 44, gy + 16), fill=(255, 245, 235), outline=(235, 70, 80), width=4)
        d.text((gx, gy), '1等', font=font(26), fill=(220, 40, 60), anchor='mm')
        d.text((w / 2, h * 0.86), '1ユニット＝2000万枚', font=font(int(h * 0.04)), fill='white', anchor='mm')
        d.text((w / 2, top - 30), '60億円分', font=font(int(h * 0.045)), fill='white', anchor='mm')
    elif fx in ('mount', 'count', 'half'):
        g = L.get('g', 0)
        if L.get('anim'): gv = min(g, lt / max(0.5, min(dur, 2.2)) * g)
        else: gv = g
        xl, xr, base = w * 0.33, w * 0.67, h * 0.80
        top = pile(d, xl, base, w * 0.22, [(60, PAPER)])
        d.text((xl, top - 28), '払った', font=font(int(h * 0.036)), fill=(220, 220, 230), anchor='mm')
        d.text((xl, base + 34), '60億円', font=font(int(h * 0.042)), fill='white', anchor='mm')
        order = [6, 7, 8, 3, 4, 5, 2, 1, 0] if L.get('smallfirst') else list(range(9))
        segs = []; tot = 0
        for j, gi in enumerate(order):
            f = max(0, min(1, gv - j))
            if f > 0: segs.append((GR[gi][1] * f, GR[gi][3])); tot += GR[gi][1] * f
        top2 = pile(d, xr, base, w * 0.22, segs)
        if fx == 'half':
            yl = base - 30 * 15
            for xx in range(int(xr - w * 0.12), int(xr + w * 0.12), 20): d.line((xx, yl, xx + 10, yl), fill=(255, 255, 255), width=2)
            d.text((xr, (yl + top2) / 2), '残りの\n30億円', font=font(int(h * 0.034)), fill=(255, 170, 170), anchor='mm', align='center')
        d.text((xr, top2 - 28), '戻る', font=font(int(h * 0.036)), fill=(220, 220, 230), anchor='mm')
        d.text((xr, base + 34), '？' if tot == 0 else ('約30億円' if gv >= 9 else oku(tot)), font=font(int(h * 0.042)), fill=(255, 200, 200) if gv >= 9 else 'white', anchor='mm')
        if fx == 'count' and t >= L['t1']:
            n = 3 - int(t - L['t1'])
            if n >= 1:
                k = (t - L['t1']) % 1
                ov = Image.new('RGB', size, (0, 0, 0)); im = Image.blend(im, ov, 0.55); d = ImageDraw.Draw(im)
                d.text((w / 2, h / 2), str(n), font=font(int(h * 0.4 * (1.15 - 0.15 * ease(k * 3)))), fill='white', stroke_width=12, stroke_fill='black', anchor='mm')
    elif fx == 'grades':
        k = L.get('k', 9); hl = L.get('hl')
        y0 = h * 0.17; gap = h * 0.083; x0, x1 = w * 0.31, w * 0.66
        for j, (nm, v, note, col) in enumerate(GR):
            y = y0 + j * gap
            on = j < k; lit = (hl is None and on) or (hl is not None and j in hl)
            c = col if lit else tuple(int(cc * 0.45) for cc in col)
            if not on: c = (70, 76, 95)
            d.text((x0 - 10, y), nm, font=font(int(h * 0.034)), fill=c, anchor='rm')
            d.rounded_rectangle((x0, y - h * 0.022, x1, y + h * 0.022), 8, fill=(30, 34, 52))
            if on:
                kk = ease((lt - 0.1) / 0.5) if j == k - 1 and L.get('grow', True) else 1
                d.rounded_rectangle((x0, y - h * 0.022, x0 + max(10, (x1 - x0) * v / 7 * kk), y + h * 0.022), 8, fill=c)
                d.text((x1 + 10, y), oku(v), font=font(int(h * 0.032)), fill='white' if lit else (150, 150, 165), anchor='lm')
        if k > 0 and not L.get('sum') and 'cap' not in L:
            nj = (hl[-1] if hl else k - 1)
            text_c(d, (w / 2, h * 0.92), GR[nj][0] + '：' + GR[nj][2], int(h * 0.04), fill=GR[nj][3], stroke=5)
        if L.get('sum'):
            text_c(d, (w / 2, h * 0.92), L['sum'], int(h * 0.045), fill=(255, 210, 120), stroke=5)
    elif fx == 'tickets':
        k = L.get('k', 0)
        gx0, gy0, cw, ch = w * 0.20, h * 0.20, w * 0.06, h * 0.055
        for i in range(100):
            r, c = divmod(i, 10)
            x = gx0 + c * cw * 1.0; y = gy0 + r * ch * 1.08
            col = PAPER
            if k >= 1 and i < 10: col = GR[8][3]
            elif k >= 2 and i == 10: col = GR[7][3]
            elif k >= 2 and i == 11: col = GR[6][3]
            elif k >= 3: col = (60, 64, 78)
            pop = 1.0
            d.rectangle((x + 3, y + 3, x + cw - 3 if i != 11 or k < 2 else x + 3 + (cw - 6) * 0.3, y + ch - 3), fill=col)
            if i == 11 and k >= 2: d.rectangle((x + 3 + (cw - 6) * 0.3, y + 3, x + cw - 3, y + ch - 3), fill=(60, 64, 78) if k >= 3 else PAPER)
        d.text((w / 2, h * 0.13), '1マス＝20万枚', font=font(int(h * 0.032)), fill=(200, 205, 220), anchor='mm')
        msg = {0: '2000万枚を100マスに', 1: '10マスに1マス＝300円', 2: '当たりは約11%', 3: '約9割は0円'}[k]
        text_c(d, (w / 2, h * 0.86), msg, int(h * 0.045), fill='white', stroke=5)
    elif fx == 'clock':
        days = max(0, min(231, int(lt / max(0.5, min(dur, 2.0)) * 231))) if L.get('anim', True) else 231
        text_c(d, (w / 2, h * 0.40), f'{days}日目', int(h * 0.14), fill='white', stroke=8)
        left = 2000 - days / 231 * 2000
        d.rounded_rectangle((w * 0.18, h * 0.58, w * 0.82, h * 0.64), 10, fill=(30, 34, 52))
        d.rounded_rectangle((w * 0.18, h * 0.58, w * 0.18 + w * 0.64 * days / 231 + 1, h * 0.64), 10, fill=(120, 225, 170))
        d.text((w / 2, h * 0.70), f'確かめた枚数 {int(days / 231 * 2000):,}万枚', font=font(int(h * 0.036)), fill=(200, 210, 225), anchor='mm')
        d.text((w / 2, h * 0.22), '1枚1秒・休まず', font=font(int(h * 0.04)), fill=(200, 205, 220), anchor='mm')
    elif fx == 'japan':
        k = L.get('k', 23)
        for i in range(23):
            r, c = divmod(i, 6)
            x = w * (0.22 + c * 0.112); base = h * (0.36 + r * 0.15)
            if i < min(k, int(lt / 0.05) + 1 if L.get('anim') else k):
                pile(d, x, base, w * 0.08, [(60, PAPER)], hh=2.6)
                if L.get('one'):
                    d.rectangle((x - 9, base - 50, x + 9, base - 38), fill=(235, 70, 80))
        if 'cap' not in L: d.text((w / 2, h * 0.86), '23ユニット＝1380億円', font=font(int(h * 0.042)), fill='white', anchor='mm')
    elif fx == 'yen1000':
        text_c(d, (w / 2, h * 0.30), '1日1000円ずつ', int(h * 0.06), fill='white', stroke=5)
        n = 6000000 if not L.get('anim') else int(min(1, ease(lt / 1.6)) * 6000000)
        text_c(d, (w / 2, h * 0.48), f'{n:,}日', int(h * 0.11), fill='white', stroke=7)
        if L.get('yr'): text_c(d, (w / 2, h * 0.66), '＝約1万6400年', int(h * 0.075), fill=(255, 120, 120), stroke=6)
    elif fx in ('carrot', 'carrot_fall'):
        pile(d, w * 0.5, h * 0.85, w * 0.3, [(L.get('cv', 60), PAPER)], hh=9)
        carrots(d, w, h, lt if fx == 'carrot' else 1.8 + lt, fall=(fx == 'carrot_fall'))
    elif fx == 'big':
        bl = L['bigt'].split('\n')
        for j, ln in enumerate(bl): text_c(d, (w / 2, h * 0.42 + (j - (len(bl) - 1) / 2) * h * 0.13), ln, int(h * 0.09 if len(ln) < 9 else h * 0.07), fill='white', stroke=8)
    if L.get('flash') and lt < 0.12:
        im = Image.blend(im, Image.new('RGB', size, 'white'), 0.5)
    return im

import hashlib, shutil, os, wave
def _tts(text, spk, out, speed=1.12):
    hsh = hashlib.md5(f'{text}|{spk}|{speed}'.encode()).hexdigest()
    c = f'/home/claude/jb/ttscache/{hsh}.wav'
    if not os.path.exists(c):
        os.makedirs('/home/claude/jb/ttscache', exist_ok=True); gbk._tts0(text, spk, c, speed)
    shutil.copy(c, out)
    with wave.open(out) as w_: return w_.getnframes() / w_.getframerate()
eng.tts = _tts
