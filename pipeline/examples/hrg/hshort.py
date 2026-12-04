"""縦型ショート：カマキリが自分から水に飛びこむ。寄生虫は何を見せている？→水面の光（偏光）→16匹中14匹→本当にすごいのはイワナのごはんの6割（本編で）"""
import json, math, sys
import numpy as np
from PIL import Image, ImageDraw
import prnd as R
R.PH = '/home/claude/hrg/ph'
from prnd import Fo, Fb, BE, PALE, GOLD, GREY, ICE, ease, fade, kb, vignette, alpha_text
import hscn as M
import pcont as C
W, H = 1080, 1920; G = '/home/claude/hrg'; D = json.load(open(f'{G}/dur.json'))
WAT, WORM, MAN = M.WAT, M.WORM, M.MAN; WHITE = (255, 255, 255); ACC = (255, 70, 60)
def at(key, sub, t0): s = C.NAR[key]; return t0 + D[key] * s.index(sub) / len(s)
S1 = 0.1 + D['vhook'] + 0.6; S1B = S1 + D['v1'] + 1.0; S3 = S1B + D['v1b'] + 1.5; END0 = S3 + D['v3'] + 0.9
TC = END0 + 0.1; TH = TC + D['vcta'] + 0.2; dur = TH + 3.0
CUES = [(0.1, 'vhook'), (S1, 'v1'), (S1B, 'v1b'), (S3, 'v3'), (TC, 'vcta')]
def ap(t, t0, d=0.35): return ease((t - t0) / d)
def fin(im, cap=None):
    vignette(im, 0.6); d = ImageDraw.Draw(im, 'RGBA')
    if cap: d.text((W - 20, 30), cap.replace('写真：', ''), font=Fb(16), fill=(225, 228, 235), anchor='ra', stroke_width=2, stroke_fill=(0, 0, 0))
    d.text((W / 2, H - 52), '※実データをもとにした、単純化した紹介です', font=Fb(24), fill=(215, 218, 225), anchor='ms', stroke_width=2, stroke_fill=(0, 0, 0))
    d.text((W / 2, H - 18), 'Obayashi ほか（2021）・Sato ほか（2011）', font=Fb(24), fill=(215, 218, 225), anchor='ms', stroke_width=2, stroke_fill=(0, 0, 0)); return im
def ph(name, u, bright=0.85, **kw):
    kw.setdefault('blue', 0.05); return kb(name, W, H, u, bright=bright, **kw).copy()
def tagbox(im, txt, col, y, a, size=62):
    if a <= 0: return
    d = ImageDraw.Draw(im, 'RGBA'); f = Fo(int(size * (1 + 0.3 * (1 - a)))); w = f.getbbox(txt)[2] + 60
    d.rounded_rectangle((540 - w / 2, y - 55, 540 + w / 2, y + 55), 24, fill=(0, 0, 0, int(190 * a)), outline=col + (int(255 * a),), width=5); alpha_text(im, (540, y), txt, f, col, a, sw=3)
def frame(t):
    if t < S1:
        im = ph('mant1.jpg', t / 8, 0.95, z0=1.0, z1=1.15); d = ImageDraw.Draw(im, 'RGBA'); d.rectangle((0, 0, W, 560), fill=(0, 0, 0, 150))
        alpha_text(im, (540, 130), 'カマキリが 自分から', Fo(84), WHITE, 1.0, sw=5); alpha_text(im, (540, 250), '水に飛びこむ', Fo(110), WAT, 1.0, sw=5)
        alpha_text(im, (540, 400), '寄生虫は 何を見せている？', Fo(76), ACC, 1.0, sw=5)
        ta = at('vhook', '寄生虫', 0.1)
        M.worm(im, lambda u: (140 + 800 * u, 1450 + 40 * math.sin(2 * math.pi * 3 * u + t * 3)), ap(t, ta), 14)
        tagbox(im, 'ハリガネムシ（寄生虫）', WORM, 1600, ap(t, ta), 60)
        return fin(im, M.cap('mant1'))
    if t < S1B:
        im = ph('pond1.jpg', (t - S1) / 8, 0.35, blur=3, z0=1.1, z1=1.2); d = ImageDraw.Draw(im, 'RGBA')
        alpha_text(im, (540, 220), '答えは', Fo(90), WHITE, ap(t, S1), sw=5); alpha_text(im, (540, 380), '水面の光', Fo(150), WAT, ap(t, S1 + 0.3), sw=6)
        WY = 1250; d.rectangle((0, WY, W, H), fill=(20, 60, 120, 200))
        a = ap(t, S1 + 0.5); d.ellipse((120, 600, 220, 700), fill=(255, 235, 160, int(255 * a)))
        M.ray(d, 220, 700, 540, WY, a, (255, 235, 160), None, 4, seed=int(t * 3))
        tb = at('v1', '横向き', S1)
        if t > tb:
            b = ap(t, tb); u = ease((t - tb) / 1.0); M.ray(d, 540, WY, 540 + 420 * u, WY - 500 * u, b, WAT, 0.0, 4)
            tagbox(im, '横向きにそろった光＝偏光', WAT, 1450, b, 60)
        return fin(im, M.cap('pond1'))
    if t < S3:
        im = ph('glare2.jpg', (t - S1B) / 6, 0.22, blur=5, z0=1.15, z1=1.3); d = ImageDraw.Draw(im, 'RGBA')
        a1 = ap(t, S1B - 0.2); a2 = ap(t, at('v1b', '偏光が強い', S1B) + 0.3)
        alpha_text(im, (540, 110), 'どっちに 飛びこむ？', Fo(80), WHITE, ap(t, S1B - 0.4), sw=5)
        alpha_text(im, (540, 230), '暗いけど 偏光が強い', Fo(70), WAT, a1, sw=4); M.pool(d, 140, 330, 800, 420, 'A', a1)
        alpha_text(im, (540, 900), '明るいけど 偏光が弱い', Fo(70), (255, 235, 160), a2, sw=4); M.pool(d, 140, 1000, 800, 300, 'B', a2)
        ta = at('v1b', '十六匹', S1B); n = int(min(16, max(0, (t - ta) / 0.15))) if t > ta else 0; cA = cB = 0
        for i in range(n):
            if i not in (5, 11): x = 230 + (cA % 5) * 155; y = 420 + (cA // 5) * 100; cA += 1
            else: x = 380 + cB * 300; y = 1150; cB += 1
            M.mput(im, x, y, 80, 1.0, flip=bool(i % 2), dark=0.95)
        if n: alpha_text(im, (860, 700), f'{cA}匹', Fo(90), WAT, 1.0, sw=5); alpha_text(im, (860, 1250), f'{cB}匹', Fo(80), (255, 235, 160), 1.0, sw=5)
        if n == 16: alpha_text(im, (540, 1450), '16匹中 14匹が 暗いほうへ', Fo(84), WHITE, 1.0, sw=5)
        return fin(im, M.cap('glare2'))
    if t < END0:
        im = ph('iwana1.jpg', (t - S3) / 5, 0.3 + 0.3 * ap(t, at('v3', '川の魚', S3), 1.0), z0=1.25, z1=1.4)
        alpha_text(im, (540, 360), 'でも 本当にすごいのは', Fo(80), WHITE, ap(t, S3), sw=5)
        alpha_text(im, (540, 1150), '川の魚の ごはんの', Fo(90), PALE, ap(t, at('v3', '川の魚', S3)), sw=5)
        alpha_text(im, (540, 1350), '6割', Fo(260), WORM, ap(t, at('v3', '六割', S3)), sw=8)
        return fin(im, M.cap('iwana1'))
    im = ph('iwana1.jpg', 1.0, 0.25, blur=8, z0=1.4, z1=1.4)
    alpha_text(im, (540, 480), 'なぜ6割も？', Fo(100), WHITE, ap(t, END0), sw=5); alpha_text(im, (540, 650), '続きは本編で', Fo(130), ACC, ap(t, END0 + 0.15), sw=6)
    th = Image.open(f'{G}/hrg_thumb.jpg').resize((680, 383)); a = ap(t, TH - 0.3, 0.3) if t > TH - 0.3 else 0; d = ImageDraw.Draw(im, 'RGBA')
    if a > 0:
        d.rectangle((0, 1000, W, 1680), fill=(0, 0, 0, int(160 * a)))
        d.rounded_rectangle((540 - 350, 1060 - 8, 540 + 350, 1060 + 383 + 8), 14, fill=(245, 246, 250, int(255 * a)))
        im.paste(th, (200, 1060), Image.new('L', (680, 383), int(255 * a))); alpha_text(im, (540, 1560), '↓ 続きは本編で', Fo(80), WHITE, a, sw=4)
    return fin(im, M.cap('iwana1'))
if __name__ == '__main__':
    if len(sys.argv) > 1:
        ts = [0.0, 2.5, S1 + 0.8, S1 + 3.5, S1B + 1.0, S1B + 4.5, S3 + 1, S3 + 4.0, END0 + 0.5, TH + 0.2, dur - 0.1, 4.5]
        sh = Image.new('RGB', (6 * 360, 2 * 640))
        for i, tt in enumerate(ts): sh.paste(frame(tt).convert('RGB').resize((360, 640)), ((i % 6) * 360, (i // 6) * 640))
        sh.save(f'{G}/still/short.jpg', quality=85); print(dur); sys.exit()
    json.dump({'dur': dur, 'cues': CUES, 'S': [S1, S1B, S3, END0, TC, TH]}, open(f'{G}/s_meta.json', 'w'))
    p = R.writer(f'{G}/s_video.mp4', W, H)
    for i in range(int(round(dur * 30))): p.stdin.write(frame(i / 30).convert('RGB').tobytes())
    p.stdin.close(); p.wait(); print('short', dur)
