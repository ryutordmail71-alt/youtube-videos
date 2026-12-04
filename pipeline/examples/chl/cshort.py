"""縦型ショート：世界一辛い唐辛子はハバネロの何倍？→約8〜27倍（ペッパーX）→10万〜35万 vs 269万→本当にすごいのは1gを水に直した数字（本編で）"""
import json, math, sys
import numpy as np
from PIL import Image, ImageDraw
import prnd as R
R.PH = '/home/claude/chl/ph'
from prnd import Fo, Fb, BE, PALE, GREY, ICE, ease, fade, kb, vignette, alpha_text
import cscn as M
import pcont as C
W, H = 1080, 1920; G = '/home/claude/chl'; D = json.load(open(f'{G}/dur.json'))
HOT, ORG, LIME, BLUE = M.HOT, M.ORG, M.LIME, M.BLUE; WHITE = (255, 255, 255); ACC = (255, 70, 60)
M.W, M.H = W, H
def at(key, sub, t0): s = C.NAR[key]; return t0 + D[key] * s.index(sub) / len(s)
S1 = 0.1 + D['vhook'] + 0.9; S1B = S1 + D['v1'] + 1.6; S3 = S1B + D['v1b'] + 2.2; END0 = S3 + D['v3'] + 1.8
TC = END0 + 0.1; TH = TC + D['vcta'] + 0.2; dur = TH + 2.8
CUES = [(0.1, 'vhook'), (S1, 'v1'), (S1B, 'v1b'), (S3, 'v3'), (TC, 'vcta')]
def ap(t, t0, d=0.35): return ease((t - t0) / d)
def fin(im, cap=None):
    vignette(im, 0.5); d = ImageDraw.Draw(im, 'RGBA')
    if cap: d.text((W - 20, 30), cap, font=Fb(20), fill=(225, 228, 235), anchor='ra', stroke_width=2, stroke_fill=(0, 0, 0))
    d.text((W / 2, H - 52), '※実データをもとにした、単純化した空想のシミュレーションです', font=Fb(24), fill=(215, 218, 225), anchor='ms', stroke_width=2, stroke_fill=(0, 0, 0))
    d.text((W / 2, H - 18), 'ギネス世界記録（2023）ほか。数字は目安', font=Fb(24), fill=(215, 218, 225), anchor='ms', stroke_width=2, stroke_fill=(0, 0, 0)); return im
def ph(name, u, bright=0.85, **kw):
    kw.setdefault('blue', 0.0); kw.setdefault('sat', 1.0); return kb(name, W, H, u, bright=bright, **kw).copy()
def dark(): return R.darkbg(W, H, (30, 14, 12)).copy().convert('RGB')
def frame(t):
    if t < S1:
        im = ph('hab1.jpg', t / 8, 0.95, z0=1.0, z1=1.15); d = ImageDraw.Draw(im, 'RGBA'); d.rectangle((0, 0, W, 700), fill=(0, 0, 0, 170))
        alpha_text(im, (540, 140), '世界一辛い唐辛子は', Fo(92), WHITE, 1.0, sw=5); alpha_text(im, (540, 320), 'ハバネロの', Fo(130), ORG, 1.0, sw=6)
        alpha_text(im, (540, 520), '何倍 辛い？', Fo(150), ACC, 1.0, sw=7)
        if t > 1.8: M.pepx(im, 540, 1250, 200, ap(t, 1.8), t); alpha_text(im, (540, 1530), '世界一は…？', Fo(80), WHITE, ap(t, 1.8), sw=5)
        return fin(im, M.cap('hab1.jpg'))
    if t < S1B:
        im = dark()
        alpha_text(im, (540, 220), '答えは', Fo(90), WHITE, ap(t, S1), sw=5); alpha_text(im, (540, 440), '約8〜27倍', Fo(170), ACC, ap(t, S1 + 0.3), sw=7)
        tx = at('v1', '世界一', S1); M.pepx(im, 540, 1000, 230, ap(t, tx - 0.3), t)
        alpha_text(im, (540, 1330), '世界一：ペッパーX', Fo(90), LIME, ap(t, tx), sw=5); alpha_text(im, (540, 1450), '（2023年 ギネス世界記録）', Fo(50), PALE, ap(t, tx + 0.4), sw=3)
        return fin(im)
    if t < S3:
        im = dark(); d = ImageDraw.Draw(im, 'RGBA'); y0 = 1500
        alpha_text(im, (540, 200), '辛さ（スコヴィル値）', Fo(76), WHITE, ap(t, S1B), sw=4)
        for i, (lab, v, col, nm) in enumerate((('10万〜35万', 350000, ORG, 'ハバネロ'), ('269万', 2693000, LIME, 'ペッパーX'))):
            ts = S1B + (0 if i == 0 else at('v1b', '二百', S1B) - S1B); a = ap(t, ts)
            if a <= 0: continue
            x = 200 + i * 420; hh = 1050 * v / 2693000 * ease((t - ts) / 0.9)
            d.rectangle((x, y0 - hh, x + 260, y0), fill=col + (240,)); alpha_text(im, (x + 130, y0 - hh - 60), lab, Fo(70), WHITE, a, sw=4)
            if i == 0: M.put_round(im, 'hab1.jpg', x + 130, y0 + 120, 80, a, ring=ORG)
            else: M.pepx(im, x + 130, y0 + 120, 80, a, t)
            alpha_text(im, (x + 130, y0 + 245), nm, Fo(52), PALE, a, sw=3)
        return fin(im)
    if t < END0:
        im = dark()
        alpha_text(im, (540, 250), '本当にすごいのは', Fo(90), WHITE, ap(t, S3), sw=5)
        alpha_text(im, (540, 470), '1グラムの辛さを', Fo(100), ORG, ap(t, at('v3', '一グラム', S3)), sw=6)
        alpha_text(im, (540, 640), '水に直した数字', Fo(100), ORG, ap(t, at('v3', '水に', S3)), sw=6)
        tq = at('v3', 'お風呂', S3)
        if t > tq:
            for i in range(min(6, int((t - tq) / 0.25) + 1)): M.tub(im, 120 + (i % 3) * 300, 900 + (i // 3) * 210, 240, 1.0, ap(t, tq + i * 0.25, 0.2))
            alpha_text(im, (540, 1450), 'お風呂 何杯分？', Fo(130), ACC, ap(t, tq), sw=6)
        return fin(im)
    im = ph('dried1.jpg', 1.0, 0.25, blur=8, z0=1.3, z1=1.3)
    alpha_text(im, (540, 480), 'お風呂 何杯？', Fo(120), WHITE, ap(t, END0), sw=5); alpha_text(im, (540, 650), '続きは本編で', Fo(130), ACC, ap(t, END0 + 0.15), sw=6)
    th = Image.open(f'{G}/chl_thumb.jpg').resize((680, 383)); a = ap(t, TH - 0.3, 0.3) if t > TH - 0.3 else 0; d = ImageDraw.Draw(im, 'RGBA')
    if a > 0:
        d.rectangle((0, 1000, W, 1680), fill=(0, 0, 0, int(160 * a)))
        d.rounded_rectangle((540 - 350, 1060 - 8, 540 + 350, 1060 + 383 + 8), 14, fill=(245, 246, 250, int(255 * a)))
        im.paste(th, (200, 1060), Image.new('L', (680, 383), int(255 * a))); alpha_text(im, (540, 1560 + 18 * math.sin(t * 6)), '↓ 続きは本編で', Fo(80), WHITE, a, sw=4)
        g = (t * 1.5) % 1.0; d.rounded_rectangle((540 - 350 - 30 * g, 1052 - 30 * g, 540 + 350 + 30 * g, 1451 + 30 * g), 20, outline=(255, 70, 60, int(255 * a * (1 - g))), width=6)
    return fin(im)
if __name__ == '__main__':
    if len(sys.argv) > 1:
        ts = [0.0, 3.5, S1 + 0.8, S1 + 4.0, S1B + 0.5, S1B + 4.0, S3 + 1, S3 + 5.0, END0 + 0.5, TH + 0.2, dur - 0.1, dur - 1]
        sh = Image.new('RGB', (6 * 360, 2 * 640))
        for i, tt in enumerate(ts): sh.paste(frame(tt).convert('RGB').resize((360, 640)), ((i % 6) * 360, (i // 6) * 640))
        sh.save(f'{G}/still/short.jpg', quality=85); print(dur); sys.exit()
    json.dump({'dur': dur, 'cues': CUES, 'S': [S1, S1B, S3, END0, TC, TH]}, open(f'{G}/s_meta.json', 'w'))
    p = R.writer(f'{G}/s_video.mp4', W, H)
    for i in range(int(round(dur * 30))): p.stdin.write(frame(i / 30).convert('RGB').tobytes())
    p.stdin.close(); p.wait(); print('short', dur)
