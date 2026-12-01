"""縦型ショート：問い「息止めの世界記録、人間は何分？」→ ふつう1分・訓練11分54秒 → 答え 29分3秒 → でもクジラは山手線3周半 → 本編で"""
import json, math, sys
import numpy as np
from PIL import Image, ImageDraw
import prnd as R
R.PH = '/home/claude/bth/ph'
from prnd import Fo, Fb, BE, PALE, GREY, ICE, ease, fade, kb, vignette, alpha_text
import bscn as M
import pcont as C
W, H = 1080, 1920; G = '/home/claude/bth'; D = json.load(open(f'{G}/dur.json'))
HUM, WHA, WHITE, ACC = M.HUM, M.WHA, (255, 255, 255), (255, 70, 60)
def at(key, sub, t0): s = C.NAR[key]; return t0 + D[key] * s.index(sub) / len(s)
S1 = 0.1 + D['vhook'] + 0.7; S2 = S1 + D['v1'] + 1.0; S3 = S2 + D['v2'] + 1.3; END0 = S3 + D['v3'] + 0.9
TC = END0 + 0.1; TH = END0 + 0.8; dur = TC + D['vcta'] + 3.6
CUES = [(0.1, 'vhook'), (S1, 'v1'), (S2, 'v2'), (S3, 'v3'), (TC, 'vcta')]
def ap(t, t0, d=0.35): return ease((t - t0) / d)
def fin(im, cap=None):
    vignette(im, 0.55); d = ImageDraw.Draw(im, 'RGBA')
    if cap: d.text((W - 20, 40), cap, font=Fb(20), fill=(225, 228, 235), anchor='rm', stroke_width=2, stroke_fill=(0, 0, 0))
    d.text((W / 2, H - 52), '※実データをもとにした、単純化した空想のシミュレーションです', font=Fb(24), fill=(215, 218, 225), anchor='ms', stroke_width=2, stroke_fill=(0, 0, 0))
    d.text((W / 2, H - 18), '記録は公表された数値・時間は目安。息止めのまねは危険です', font=Fb(24), fill=(215, 218, 225), anchor='ms', stroke_width=2, stroke_fill=(0, 0, 0)); return im
def ph(name, u, bright=0.85, **kw):
    kw.setdefault('blue', 0.08); return kb(name, W, H, u, bright=bright, **kw).copy()
def band(im, y0, y1, a=0.55):
    d = ImageDraw.Draw(im, 'RGBA'); d.rectangle((0, y0, W, y1), fill=(0, 0, 0, int(255 * a)))
def frame(t):
    if t < S1:
        im = Image.new('RGB', (W, H)); im.paste(kb('fd1.jpg', W, H // 2 - 6, t / 8, bright=1.0, blue=0.03, z0=1.0, z1=1.08), (0, 0))
        im.paste(kb('sw4.jpg', W, H // 2 - 6, t / 8, bright=1.05, blue=0.03, z0=1.1, z1=1.0), (0, H // 2 + 6))
        band(im, 700, 1220, 0.6)
        alpha_text(im, (540, 800), '息止めの世界記録', Fo(96), WHITE, 1.0, sw=5); alpha_text(im, (540, 960), '人間は', Fo(110), HUM, 1.0, sw=5)
        alpha_text(im, (540, 1120), '何分？', Fo(160), ACC, 1.0, sw=6)
        M.stopwatch(im, 540, 380, 190, min(60, t * 25), HUM, 1.0)
        alpha_text(im, (540, 1720), 'クジラは？', Fo(90), WHA, ap(t, at('vhook', '人間', 0.1)), sw=5)
        return fin(im, M.cap('fd1.jpg', 'sw4.jpg'))
    if t < S2:
        im = ph('fd4.jpg', (t - S1) / 6, 0.6, z0=1.3, z1=1.45, cx0=0.55, cx1=0.6)
        t1 = at('v1', 'およそ', S1); tk = at('v1', '訓練', S1)
        alpha_text(im, (540, 230), 'ふつうの人', Fo(90), WHITE, ap(t, S1), sw=5)
        M.stopwatch(im, 300, 560, 170, min(60, max(0, t - t1) * 40), HUM, ap(t, t1)); alpha_text(im, (300, 830), '約1分', Fo(80), HUM, ap(t, t1), sw=4)
        if t > tk:
            alpha_text(im, (540, 1060), '訓練した人（ふつうの空気）', Fo(64), WHITE, ap(t, tk), sw=4)
            M.stopwatch(im, 540, 1400, 230, min(714, 60 + (t - tk) * 400), HUM, ap(t, tk))
        return fin(im, M.cap('fd4.jpg'))
    if t < S3:
        im = ph('fd1.jpg', (t - S2) / 6, 0.7, z0=1.35, z1=1.5)
        alpha_text(im, (540, 230), '酸素を吸ってから', Fo(84), WHITE, ap(t, S2), sw=5); alpha_text(im, (540, 370), '挑んだ 世界記録', Fo(90), HUM, ap(t, S2 + 0.3), sw=5)
        tr = at('v2', '二十九', S2)
        M.stopwatch(im, 540, 880, 300, min(29 * 60 + 3, 720 + max(0, t - tr) * 1200), HUM, ap(t, S2 + 0.4))
        if t > tr:
            band(im, 1260, 1620, 0.65 * ap(t, tr)); alpha_text(im, (540, 1440), '29分3秒', Fo(200), ACC, ap(t, tr), sw=8)
        alpha_text(im, (540, 1720), '2025年 ギネス世界記録', Fo(56), WHITE, ap(t, tr + 0.4), sw=4)
        return fin(im, M.cap('fd1.jpg') + '　出典：ギネス世界記録')
    if t < END0:
        im = ph('zc2.jpg', (t - S3) / 8, 0.55, z0=1.5, z1=1.7, cx0=0.4, cx1=0.45); d = ImageDraw.Draw(im, 'RGBA')
        alpha_text(im, (540, 220), 'でも 本当にすごいのは', Fo(76), WHITE, ap(t, S3), sw=5); alpha_text(im, (540, 370), 'クジラ', Fo(140), WHA, ap(t, at('v3', 'クジラ', S3)), sw=6)
        ty = at('v3', '山手線', S3); a = ap(t, ty)
        if t > ty:
            cx, cy, rx, ry = 540, 1050, 330, 290
            d.ellipse((cx - rx, cy - ry, cx + rx, cy + ry), outline=(150, 200, 90, int(255 * a)), width=16)
            alpha_text(im, (cx, cy - 40), '山手線', Fo(80), (170, 220, 110), a, sw=4); alpha_text(im, (cx, cy + 50), '1周 約1時間', Fo(52), WHITE, a, sw=3)
            laps = 3.5 * ease((t - ty) / 3.0); ang = 2 * math.pi * laps; x = cx + rx * math.sin(ang); y = cy - ry * math.cos(ang)
            d.ellipse((x - 28, y - 28, x + 28, y + 28), fill=WHA + (int(255 * a),), outline=(255, 255, 255, int(255 * a)), width=4)
            alpha_text(im, (540, 1490), f'{laps:.1f}周', Fo(130), WHA, a, sw=6)
            alpha_text(im, (540, 1660), 'のあいだ 息つぎなし', Fo(70), WHITE, ap(t, at('v3', '息を', S3)), sw=4)
        return fin(im, M.cap('zc2.jpg'))
    im = ph('zc2.jpg', 0.9, 0.3, blur=6, z0=1.7, z1=1.7, cx0=0.45, cx1=0.45)
    alpha_text(im, (540, 420), 'そのクジラの記録は', Fo(90), WHITE, ap(t, END0), sw=5); alpha_text(im, (540, 600), '本編で', Fo(150), ACC, ap(t, END0 + 0.15), sw=6)
    th = Image.open(f'{G}/bth_thumb.jpg').resize((680, 383)); a = ap(t, TH - 0.3, 0.3) if t > TH - 0.3 else 0; d = ImageDraw.Draw(im, 'RGBA')
    if a > 0:
        d.rectangle((0, 1000, W, 1680), fill=(0, 0, 0, int(160 * a)))
        d.rounded_rectangle((540 - 350, 1060 - 8, 540 + 350, 1060 + 383 + 8), 14, fill=(245, 246, 250, int(255 * a)))
        im.paste(th, (200, 1060), Image.new('L', (680, 383), int(255 * a))); alpha_text(im, (540, 1560 + 10 * math.sin(t * 4)), '↓ 続きは本編で', Fo(80), WHITE, a, sw=4)
    return fin(im, M.cap('zc2.jpg'))
if __name__ == '__main__':
    if len(sys.argv) > 1:
        ts = [0.0, 1.0, S1 + 0.5, S1 + 4.5, S2 + 1, S2 + 4.0, S3 + 0.8, S3 + 3.5, S3 + 6.0, END0 + 0.5, TH + 0.2, dur - 0.1]
        sh = Image.new('RGB', (6 * 360, 2 * 640))
        for i, tt in enumerate(ts): sh.paste(frame(tt).convert('RGB').resize((360, 640)), ((i % 6) * 360, (i // 6) * 640))
        sh.save(f'{G}/still/short.jpg', quality=85); print(dur); sys.exit()
    json.dump({'dur': dur, 'cues': CUES, 'S': [S1, S2, S3, END0, TC, TH]}, open(f'{G}/s_meta.json', 'w'))
    p = R.writer(f'{G}/s_video.mp4', W, H)
    for i in range(int(round(dur * 30))): p.stdin.write(frame(i / 30).convert('RGB').tobytes())
    p.stdin.close(); p.wait(); print('short', dur)
