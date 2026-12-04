"""縦型ショート：だれも読めない謎の本、紙は何年前？→約600年前（1404〜1438年）→炭素で測った→本当にすごいのは3万8000語なのに1語も読めない（本編で）"""
import json, math, sys
import numpy as np
from PIL import Image, ImageDraw
import prnd as R
R.PH = '/home/claude/voy/ph'
from prnd import Fo, Fb, BE, PALE, GREY, ICE, ease, fade, kb, vignette, alpha_text
import vscn as M
import pcont as C
W, H = 1080, 1920; G = '/home/claude/voy'; D = json.load(open(f'{G}/dur.json'))
TEAL, INK, RED2, BLUE = M.TEAL, M.INK, M.RED2, M.BLUE; WHITE = (255, 255, 255); ACC = (255, 70, 60)
M.W, M.H = W, H
def at(key, sub, t0): s = C.NAR[key]; return t0 + D[key] * s.index(sub) / len(s)
S1 = 0.1 + D['vhook'] + 0.8; S1B = S1 + D['v1'] + 3.0; S3 = S1B + D['v1b'] + 2.6; END0 = S3 + D['v3'] + 2.2
TC = END0 + 0.1; TH = TC + D['vcta'] + 0.2; dur = TH + 2.8
CUES = [(0.1, 'vhook'), (S1, 'v1'), (S1B, 'v1b'), (S3, 'v3'), (TC, 'vcta')]
CAP = 'イェール大学 バイネキ図書館（パブリックドメイン）'
def ap(t, t0, d=0.35): return ease((t - t0) / d)
def fin(im, cap=True):
    vignette(im, 0.55); d = ImageDraw.Draw(im, 'RGBA')
    if cap: d.text((W - 20, 30), '写真：' + CAP, font=Fb(20), fill=(225, 228, 235), anchor='ra', stroke_width=2, stroke_fill=(0, 0, 0))
    d.text((W / 2, H - 52), '※実データをもとにした、単純化した紹介です', font=Fb(24), fill=(215, 218, 225), anchor='ms', stroke_width=2, stroke_fill=(0, 0, 0))
    d.text((W / 2, H - 18), 'アリゾナ大学（2009）・Wikipedia「Voynich manuscript」', font=Fb(24), fill=(215, 218, 225), anchor='ms', stroke_width=2, stroke_fill=(0, 0, 0)); return im
def ph(name, u, bright=0.85, **kw):
    kw.setdefault('blue', 0.05); kw.setdefault('sat', 0.85); return kb(name, W, H, u, bright=bright, **kw).copy()
def dark(): return R.darkbg(W, H, (14, 16, 24)).copy().convert('RGB')
def frame(t):
    if t < S1:
        im = ph('herb1.jpg', t / 8, 0.95, z0=1.0, z1=1.15, cy0=0.55, cy1=0.45); d = ImageDraw.Draw(im, 'RGBA'); d.rectangle((0, 0, W, 640), fill=(0, 0, 0, 170))
        alpha_text(im, (540, 130), 'だれも読めない', Fo(96), WHITE, 1.0, sw=5); alpha_text(im, (540, 280), 'なぞの本', Fo(110), INK, 1.0, sw=5)
        alpha_text(im, (540, 480), '紙は 何年前？', Fo(140), ACC, 1.0, sw=6)
        if t > 1.6:
            a = ap(t, 1.6); r = 160 + 20 * math.sin(t * 4)
            d.ellipse((560 - r, 1250 - r, 560 + r, 1250 + r), outline=(255, 255, 255, int(220 * a)), width=10)
            alpha_text(im, (560, 1250), '？', Fo(170), ACC, a, sw=6)
        if t > 3.0: alpha_text(im, (540, 1680), '見たことのない文字', Fo(70), WHITE, ap(t, 3.0), sw=5)
        return fin(im)
    if t < S1B:
        im = dark(); d = ImageDraw.Draw(im, 'RGBA')
        alpha_text(im, (540, 200), '答えは', Fo(90), WHITE, ap(t, S1), sw=5); alpha_text(im, (540, 400), '約600年前', Fo(180), TEAL, ap(t, S1 + 0.3), sw=7)
        tb = at('v1', '千四百四年', S1); y = 900; x0, x1 = 90, 990
        def X(yr): return x0 + (yr - 1350) / (2050 - 1350) * (x1 - x0)
        a = ap(t, tb - 0.3)
        if a > 0:
            d.line((X(1350), y, X(2050), y), fill=PALE + (int(255 * a),), width=6)
            for yr in (1400, 1600, 1800, 2000):
                d.line((X(yr), y - 14, X(yr), y + 14), fill=PALE + (int(255 * a),), width=4); alpha_text(im, (X(yr), y + 55), str(yr), BE(52), GREY, a, sw=2)
            b = ap(t, tb); d.rectangle((X(1404), y - 45, X(1438), y + 45), fill=TEAL + (int(240 * b),))
            alpha_text(im, (X(1421) + 60, y - 120), '1404〜1438年', Fo(70), TEAL, b, sw=4)
            c = ap(t, tb + 1.8); d.ellipse((X(2026) - 18, y - 18, X(2026) + 18, y + 18), fill=ACC + (int(255 * c),)); alpha_text(im, (X(2026) - 20, y - 90), 'いま', Fo(56), ACC, c, sw=3)
            if c > 0: d.line((X(1421), y + 160, X(2026), y + 160), fill=INK + (int(230 * c),), width=6); alpha_text(im, (540, y + 230), '約600年', Fo(80), INK, c, sw=4)
        if t > tb + 3.2: M.put_page(im, 'c_1.jpg', 540, 1530, 340, ap(t, tb + 3.2), rot=3)
        return fin(im, cap=t > tb + 3.2)
    if t < S3:
        im = ph('herb2.jpg', (t - S1B) / 6, 0.4, z0=1.2, z1=1.4, blur=1)
        alpha_text(im, (540, 260), '炭素の量で', Fo(110), WHITE, ap(t, S1B), sw=6); alpha_text(im, (540, 420), '紙の年代を 測った', Fo(96), TEAL, ap(t, at('v1b', '紙の', S1B)), sw=6)
        alpha_text(im, (540, 620), '2009年 アリゾナ大学', Fo(64), INK, ap(t, S1B + 1.0), sw=4)
        for i, n in enumerate(('herb1.jpg', 'herb3.jpg', 'astro1.jpg', 'herb2.jpg')):
            M.put_page(im, n, 300 + (i % 2) * 480, 1000 + (i // 2) * 470, 400, ap(t, S1B + 1.4 + 0.45 * i, 0.4), rot=(-3 if i % 2 else 3))
        if t > S1B + 3.6: alpha_text(im, (540, 1720), '測ったページ：4つ（絵はイメージ）', Fo(58), WHITE, ap(t, S1B + 3.6), sw=4)
        return fin(im)
    if t < END0:
        im = ph('text1.jpg', (t - S3) / 6, 0.45, z0=1.6, z1=2.2, cy0=0.3, cy1=0.45, sat=0.7)
        alpha_text(im, (540, 300), '本当にすごいのは', Fo(90), WHITE, ap(t, S3), sw=5)
        alpha_text(im, (540, 560), '3万8000語', Fo(170), WHITE, ap(t, at('v3', '三万', S3)), sw=7)
        alpha_text(im, (540, 860), '1語も', Fo(170), ACC, ap(t, at('v3', '一語も', S3)), sw=7); alpha_text(im, (540, 1080), '読めない', Fo(190), ACC, ap(t, at('v3', '読めない', S3)), sw=7)
        if t > END0 - 1.8: alpha_text(im, (540, 1450), '暗号の専門家も 解けなかった', Fo(64), INK, ap(t, END0 - 1.8), sw=4)
        return fin(im)
    im = ph('herb1.jpg', 1.0, 0.25, blur=8, z0=1.3, z1=1.3)
    alpha_text(im, (540, 480), 'なぜ 読めない？', Fo(110), WHITE, ap(t, END0), sw=5); alpha_text(im, (540, 650), '続きは本編で', Fo(130), ACC, ap(t, END0 + 0.15), sw=6)
    th = Image.open(f'{G}/voy_thumb.jpg').resize((680, 383)); a = ap(t, TH - 0.3, 0.3) if t > TH - 0.3 else 0; d = ImageDraw.Draw(im, 'RGBA')
    if a > 0:
        d.rectangle((0, 1000, W, 1680), fill=(0, 0, 0, int(160 * a)))
        d.rounded_rectangle((540 - 350, 1060 - 8, 540 + 350, 1060 + 383 + 8), 14, fill=(245, 246, 250, int(255 * a)))
        im.paste(th, (200, 1060), Image.new('L', (680, 383), int(255 * a))); alpha_text(im, (540, 1560 + 18 * math.sin(t * 6)), '↓ 続きは本編で', Fo(80), WHITE, a, sw=4)
        g = (t * 1.5) % 1.0; d.rounded_rectangle((540 - 350 - 30 * g, 1052 - 30 * g, 540 + 350 + 30 * g, 1451 + 30 * g), 20, outline=(255, 70, 60, int(255 * a * (1 - g))), width=6)
    return fin(im)
if __name__ == '__main__':
    if len(sys.argv) > 1:
        ts = [0.0, 3.5, S1 + 0.8, S1 + 5.0, S1 + 8.0, S1B + 1.0, S1B + 4.5, S3 + 1, S3 + 5.0, END0 + 0.5, TH + 0.2, dur - 0.1]
        sh = Image.new('RGB', (6 * 360, 2 * 640))
        for i, tt in enumerate(ts): sh.paste(frame(tt).convert('RGB').resize((360, 640)), ((i % 6) * 360, (i // 6) * 640))
        sh.save(f'{G}/still/short.jpg', quality=85); print(dur); sys.exit()
    json.dump({'dur': dur, 'cues': CUES, 'S': [S1, S1B, S3, END0, TC, TH]}, open(f'{G}/s_meta.json', 'w'))
    p = R.writer(f'{G}/s_video.mp4', W, H)
    for i in range(int(round(dur * 30))): p.stdin.write(frame(i / 30).convert('RGB').tobytes())
    p.stdin.close(); p.wait(); print('short', dur)
