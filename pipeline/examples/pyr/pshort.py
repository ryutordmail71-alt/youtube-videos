"""縦型ショート：ピラミッドの中に4500年かくれていた空間、長さは何m？→30m以上（新幹線1両より長い）→石を動かさずに→本当にすごいのは見つけ方（本編で）"""
import json, math, sys
import numpy as np
from PIL import Image, ImageDraw
import prnd as R
R.PH = '/home/claude/pyr/ph'
from prnd import Fo, Fb, PALE, GOLD, GREY, ICE, ease, fade, kb, vignette, alpha_text
import pscn as M
import pcont as C
W, H = 1080, 1920; G = '/home/claude/pyr'; D = json.load(open(f'{G}/dur.json'))
VOID, MU, SAND = M.VOID, M.MU, M.SAND; WHITE = (255, 255, 255); ACC = (255, 70, 60)
M.W, M.H = W, H
def at(key, sub, t0): s = C.NAR[key]; return t0 + D[key] * s.index(sub) / len(s)
S1 = 0.1 + D['vhook'] + 0.7; S1B = S1 + D['v1'] + 2.8; S3 = S1B + D['v1b'] + 2.0; END0 = S3 + D['v3'] + 1.6
TC = END0 + 0.1; TH = TC + D['vcta'] + 0.2; dur = TH + 2.8
CUES = [(0.1, 'vhook'), (S1, 'v1'), (S1B, 'v1b'), (S3, 'v3'), (TC, 'vcta')]
def ap(t, t0, d=0.35): return ease((t - t0) / d)
def fin(im, cap=None):
    vignette(im, 0.6); d = ImageDraw.Draw(im, 'RGBA')
    if cap: d.text((W - 20, 30), cap.replace('写真：', ''), font=Fb(16), fill=(225, 228, 235), anchor='ra', stroke_width=2, stroke_fill=(0, 0, 0))
    d.text((W / 2, H - 52), '※実データをもとにした、単純化した紹介です', font=Fb(24), fill=(215, 218, 225), anchor='ms', stroke_width=2, stroke_fill=(0, 0, 0))
    d.text((W / 2, H - 18), 'Morishima ほか（2017）Nature・図は目安', font=Fb(24), fill=(215, 218, 225), anchor='ms', stroke_width=2, stroke_fill=(0, 0, 0)); return im
def ph(name, u, bright=0.85, **kw):
    kw.setdefault('blue', 0.05); return kb(name, W, H, u, bright=bright, **kw).copy()
def tagbox(im, txt, col, y, a, size=62):
    if a <= 0: return
    d = ImageDraw.Draw(im, 'RGBA'); f = Fo(int(size * (1 + 0.3 * (1 - a)))); w = f.getbbox(txt)[2] + 60
    d.rounded_rectangle((540 - w / 2, y - 55, 540 + w / 2, y + 55), 24, fill=(0, 0, 0, int(190 * a)), outline=col + (int(255 * a),), width=5); alpha_text(im, (540, y), txt, f, col, a, sw=3)
def dark(): return R.darkbg(W, H, (8, 12, 24)).copy().convert('RGB')
def frame(t):
    if t < S1:
        im = ph('gp1.jpg', t / 8, 0.9, z0=1.0, z1=1.12); d = ImageDraw.Draw(im, 'RGBA'); d.rectangle((0, 0, W, 600), fill=(0, 0, 0, 160))
        alpha_text(im, (540, 120), 'ピラミッドの中に', Fo(92), WHITE, 1.0, sw=5); alpha_text(im, (540, 260), '4500年 かくれていた空間', Fo(76), VOID, 1.0, sw=5)
        alpha_text(im, (540, 440), '長さは 何m？', Fo(130), ACC, 1.0, sw=6)
        d.rectangle((0, 1050, W, 1800), fill=(0, 0, 0, int(150 * ap(t, 1.0))))
        sec = M.Sec(540, 1720, 3.6); M.section(im, sec, ap(t, 1.0), 1.0, ap(t, 2.0), 0, t, 0, under=False)
        if t > 2.3: vx, vy = sec.p(80, 70); alpha_text(im, (vx, vy - 60), '？', Fo(110), VOID, ap(t, 2.3), sw=5)
        return fin(im, M.cap('gp1'))
    if t < S1B:
        im = dark(); d = ImageDraw.Draw(im, 'RGBA')
        alpha_text(im, (540, 200), '答えは', Fo(90), WHITE, ap(t, S1), sw=5); alpha_text(im, (540, 380), '30m以上', Fo(200), VOID, ap(t, S1 + 0.3), sw=7)
        tb = at('v1', '新幹線', S1); sc = 30
        for i, (lab, v, col, ts) in enumerate((('新幹線 1両（約25m）', 25, PALE, tb), ('謎の空間（30m以上）', 30, VOID, tb + 0.9))):
            u = ease((t - ts) / 0.8)
            if u <= 0: continue
            y = 720 + i * 260; alpha_text(im, (90, y - 80), lab, Fo(56), col, fade(u * 3), anchor='lm', sw=4)
            if sc * v * u > 50: d.rounded_rectangle((90, y - 35, 90 + sc * v * u, y + 45), 18, fill=(col if i else (230, 235, 240)) + (255,))
            if i == 0 and sc * v * u > 60: d.rectangle((110, y + 15, 70 + sc * v * u, y + 25), fill=(40, 90, 200, 255))
        if t > tb + 1.8: alpha_text(im, (540, 1350), '新幹線の1両より 長い', Fo(90), WHITE, ap(t, tb + 1.8), sw=5)
        return fin(im)
    if t < S3:
        im = dark(); sec = M.Sec(540, 1500, 4.4); M.section(im, sec, 1.0, 1.0, 1.0, 0, t, 0, under=False)
        alpha_text(im, (540, 260), 'しかも', Fo(90), WHITE, ap(t, S1B), sw=5)
        alpha_text(im, (540, 420), '石を1つも', Fo(120), SAND, ap(t, S1B + 0.3), sw=6); alpha_text(im, (540, 570), '動かさずに 見つけた', Fo(100), WHITE, ap(t, at('v1b', '動かさず', S1B)), sw=6)
        tz = S1B + 2.6
        if t > tz:
            tagbox(im, '動かした石：0個', SAND, 1640, ap(t, tz), 64)
            alpha_text(im, (540, 1760), '（積まれた石は 約230万個・目安）', Fb(40), PALE, ap(t, tz + 0.8), sw=3)
        if t > S1B + 1.2:
            vx, vy = sec.p(80, 58); r = 70 + 30 * ((t * 1.2) % 1.0); d = ImageDraw.Draw(im, 'RGBA')
            d.ellipse((vx - r * 1.6, vy - r, vx + r * 1.6, vy + r), outline=VOID + (int(200 * (1 - (t * 1.2) % 1.0)),), width=5)
        return fin(im)
    if t < END0:
        im = ph('sky1.jpg', (t - S3) / 5, 0.5, z0=1.2, z1=1.35, blue=0.1)
        sec = M.Sec(540, 1650, 3.6); M.section(im, sec, 1.0, 1.0, 1.0, 0, t, 0, under=False)
        M.muons(im, sec, t * 1.4, ap(t, S3 + 0.3), 24, seed=2)
        alpha_text(im, (540, 300), '本当にすごいのは', Fo(90), WHITE, ap(t, S3), sw=5); alpha_text(im, (540, 460), '見つけ方', Fo(150), MU, ap(t, at('v3', '見つけ方', S3)), sw=7)
        alpha_text(im, (540, 760), '宇宙から 降ってくる粒', Fo(96), WHITE, ap(t, at('v3', '宇宙から', S3)), sw=6)
        return fin(im, M.cap('sky1'))
    im = ph('gp1.jpg', 1.0, 0.25, blur=8, z0=1.3, z1=1.3)
    alpha_text(im, (540, 480), 'どうやって見つけた？', Fo(96), WHITE, ap(t, END0), sw=5); alpha_text(im, (540, 650), '続きは本編で', Fo(130), ACC, ap(t, END0 + 0.15), sw=6)
    th = Image.open(f'{G}/pyr_thumb.jpg').resize((680, 383)); a = ap(t, TH - 0.3, 0.3) if t > TH - 0.3 else 0; d = ImageDraw.Draw(im, 'RGBA')
    if a > 0:
        d.rectangle((0, 1000, W, 1680), fill=(0, 0, 0, int(160 * a)))
        d.rounded_rectangle((540 - 350, 1060 - 8, 540 + 350, 1060 + 383 + 8), 14, fill=(245, 246, 250, int(255 * a)))
        im.paste(th, (200, 1060), Image.new('L', (680, 383), int(255 * a))); alpha_text(im, (540, 1560 + 18 * math.sin(t * 6)), '↓ 続きは本編で', Fo(80), WHITE, a, sw=4)
        g = (t * 1.5) % 1.0; d.rounded_rectangle((540 - 350 - 30 * g, 1052 - 30 * g, 540 + 350 + 30 * g, 1451 + 30 * g), 20, outline=(255, 70, 60, int(255 * a * (1 - g))), width=6)
    return fin(im, M.cap('gp1'))
if __name__ == '__main__':
    if len(sys.argv) > 1:
        ts = [0.0, 2.5, S1 + 0.8, S1 + 4.5, S1B + 1.0, S1B + 4.0, S3 + 1, S3 + 4.0, END0 + 0.5, TH + 0.2, dur - 0.1, 4.5]
        sh = Image.new('RGB', (6 * 360, 2 * 640))
        for i, tt in enumerate(ts): sh.paste(frame(tt).convert('RGB').resize((360, 640)), ((i % 6) * 360, (i // 6) * 640))
        sh.save(f'{G}/still/short.jpg', quality=85); print(dur); sys.exit()
    json.dump({'dur': dur, 'cues': CUES, 'S': [S1, S1B, S3, END0, TC, TH]}, open(f'{G}/s_meta.json', 'w'))
    p = R.writer(f'{G}/s_video.mp4', W, H)
    for i in range(int(round(dur * 30))): p.stdin.write(frame(i / 30).convert('RGB').tobytes())
    p.stdin.close(); p.wait(); print('short', dur)
