"""縦型ショート：重力2倍で最初に限界がくるのは？→世界一高い木（116m）→水は80mまで→本当に怖いのは毎日のある動き（本編で）"""
import json, math, sys
import numpy as np
from PIL import Image, ImageDraw
import prnd as R
from prnd import Fo, Fb, BE, PALE, GREY, ICE, ease, fade, kb, vignette, alpha_text
import cscn as M
import pcont as C
W, H = 1080, 1920; G = '/home/claude/grv'; D = json.load(open(f'{G}/dur.json'))
RED2, ORG, LIME, BLUE = M.RED2, M.ORG, M.LIME, M.BLUE; WHITE = (255, 255, 255)
M.W, M.H = W, H
def at(key, sub, t0): s = C.NAR[key]; return t0 + D[key] * s.index(sub) / len(s)
S1 = 0.1 + D['vhook'] + 1.4; S1B = S1 + D['v1'] + 1.4; S3 = S1B + D['v1b'] + 1.8; END0 = S3 + D['v3'] + 1.6
TC = END0 + 0.1; TH = TC + D['vcta'] + 0.2; dur = TH + 2.8
CUES = [(0.1, 'vhook'), (S1, 'v1'), (S1B, 'v1b'), (S3, 'v3'), (TC, 'vcta')]
def ap(t, t0, d=0.35): return ease((t - t0) / d)
def fin(im, cap=None):
    vignette(im, 0.5); d = ImageDraw.Draw(im, 'RGBA')
    if cap: d.text((W - 20, 30), cap, font=Fb(20), fill=(225, 228, 235), anchor='ra', stroke_width=2, stroke_fill=(0, 0, 0))
    d.text((W / 2, H - 52), '※実データをもとにした、単純化した空想のシミュレーションです', font=Fb(24), fill=(215, 218, 225), anchor='ms', stroke_width=2, stroke_fill=(0, 0, 0))
    d.text((W / 2, H - 18), 'Koch ほか（2004, Nature）ほか。数字は目安', font=Fb(24), fill=(215, 218, 225), anchor='ms', stroke_width=2, stroke_fill=(0, 0, 0)); return im
def ph(name, u, bright=0.85, **kw):
    kw.setdefault('blue', 0.0); kw.setdefault('sat', 1.0); return kb(name, W, H, u, bright=bright, **kw).copy()
def dark(): return R.darkbg(W, H, (10, 26, 18)).copy().convert('RGB')
def frame(t):
    if t < S1:
        im = ph('earth1.jpg', t / 8, 0.9, z0=1.0, z1=1.15); d = ImageDraw.Draw(im, 'RGBA'); d.rectangle((0, 0, W, 760), fill=(0, 0, 0, 150))
        M.arrows(im, t, 1, n=5, alpha=80)
        alpha_text(im, (540, 140), '重力が 2倍の地球で', Fo(96), WHITE, 1.0, sw=5); alpha_text(im, (540, 330), '最初に限界が', Fo(130), WHITE, 1.0, sw=6)
        alpha_text(im, (540, 540), 'くるのは？', Fo(160), RED2, 1.0, sw=7)
        ts = [1.4, 1.9, 2.4]
        for i, (nm, p) in enumerate((('心臓', None), ('骨', 'skel1.jpg'), ('世界一高い木', 'tree2.jpg'))):
            a = ap(t, ts[i]); y = 1000 + i * 270; x = 300
            if a <= 0: continue
            if p: M.put_round(im, p, x, y, 110, a)
            else: M.round_heart(im, x, y, 110, a, t)
            alpha_text(im, (x + 170, y), nm, Fo(80), WHITE, a, anchor='lm', sw=5)
        return fin(im, M.cap('earth1.jpg'))
    if t < S1B:
        im = ph('tree2.jpg', (t - S1) / 6, 0.8, z0=1.0, z1=1.15, cy0=0.7, cy1=0.4)
        alpha_text(im, (540, 220), '答えは', Fo(90), WHITE, ap(t, S1), sw=5); alpha_text(im, (540, 420), '世界一高い木', Fo(150), RED2, ap(t, S1 + 0.3), sw=7)
        alpha_text(im, (540, 1400), '高さ 約116m', Fo(130), WHITE, ap(t, at('v1', '高さ', S1)), sw=6)
        return fin(im, M.cap('tree2.jpg'))
    if t < S3:
        im = dark(); M.arrows(im, t, 1, n=5, alpha=35)
        tb = at('v1b', '重力が', S1B)
        M.treebar(im, 330, 1550, 8.0, 1.0, wlabel=False, lim=[(130, '限界 130m')] if t < tb else [(116, '116m')], water=80 if t > tb + 0.3 else None, dead=t > tb + 1.2)
        alpha_text(im, (540, 170), '水を引き上げる限界', Fo(80), WHITE, ap(t, S1B), sw=4); alpha_text(im, (540, 300), '約130m', Fo(110), ORG, ap(t, S1B + 0.3), sw=5)
        if t > tb: alpha_text(im, (800, 1000), '重力2倍', Fo(80), RED2, ap(t, tb), sw=5); alpha_text(im, (800, 1120), '→ 約80m', Fo(100), BLUE, ap(t, tb + 0.3), sw=5)
        if t > tb + 1.2: alpha_text(im, (800, 1260), 'てっぺんが', Fo(70), WHITE, ap(t, tb + 1.2), sw=4); alpha_text(im, (800, 1360), 'かれる', Fo(90), RED2, ap(t, tb + 1.4), sw=5)
        if t > tb + 1.2:
            d = ImageDraw.Draw(im, 'RGBA')
            for k in range(14):
                u = ((t - tb - 1.2) * 0.35 + k / 14) % 1.0; x = 330 + 200 * math.sin(k * 2.3 + t * 0.8); y = 1550 - 116 * 8 + u * 116 * 8 * 0.9
                d.ellipse((x - 12, y - 7, x + 12, y + 7), fill=(170, 120, 60, int(230 * (1 - u))))
        if t > tb + 2.8: M.fact(im, '水が届かない：上の約36m', ap(t, tb + 2.8), 0, 1720, 56, WHITE, RED2, center=True)
        return fin(im)
    if t < END0:
        im = ph('crowd1.jpg', (t - S3) / 6, 0.35, blur=2, z0=1.2, z1=1.3)
        alpha_text(im, (540, 500), 'でも 人間にとって', Fo(90), WHITE, ap(t, S3), sw=5)
        alpha_text(im, (540, 720), '本当に怖いのは', Fo(130), RED2, ap(t, at('v3', '本当に', S3)), sw=7)
        alpha_text(im, (540, 950), '毎日の ある動き', Fo(110), WHITE, ap(t, at('v3', '毎日', S3)), sw=6)
        alpha_text(im, (540, 1180), '？', Fo(200), ORG, ap(t, at('v3', '毎日', S3) + 0.5), sw=6)
        return fin(im, M.cap('crowd1.jpg'))
    im = ph('tree1.jpg', 1.0, 0.25, blur=8, z0=1.3, z1=1.3)
    alpha_text(im, (540, 480), 'ある動きとは？', Fo(110), WHITE, ap(t, END0), sw=5); alpha_text(im, (540, 650), '続きは本編で', Fo(130), RED2, ap(t, END0 + 0.15), sw=6)
    th = Image.open(f'{G}/grv_thumb.jpg').resize((680, 383)); a = ap(t, TH - 0.3, 0.3) if t > TH - 0.3 else 0; d = ImageDraw.Draw(im, 'RGBA')
    if a > 0:
        d.rectangle((0, 1000, W, 1680), fill=(0, 0, 0, int(160 * a)))
        d.rounded_rectangle((540 - 350, 1060 - 8, 540 + 350, 1060 + 383 + 8), 14, fill=(245, 246, 250, int(255 * a)))
        im.paste(th, (200, 1060), Image.new('L', (680, 383), int(255 * a))); alpha_text(im, (540, 1560 + 18 * math.sin(t * 6)), '↓ 続きは本編で', Fo(80), WHITE, a, sw=4)
        g = (t * 1.5) % 1.0; d.rounded_rectangle((540 - 350 - 30 * g, 1052 - 30 * g, 540 + 350 + 30 * g, 1451 + 30 * g), 20, outline=(255, 70, 60, int(255 * a * (1 - g))), width=6)
    return fin(im)
if __name__ == '__main__':
    if len(sys.argv) > 1:
        ts = [0.0, 3.5, S1 + 0.8, S1 + 3.0, S1B + 0.5, S1B + 6.0, S3 + 1, S3 + 4.0, END0 + 0.5, TH + 0.2, dur - 0.1, dur - 1]
        sh = Image.new('RGB', (6 * 360, 2 * 640))
        for i, tt in enumerate(ts): sh.paste(frame(tt).convert('RGB').resize((360, 640)), ((i % 6) * 360, (i // 6) * 640))
        sh.save(f'{G}/still/short.jpg', quality=85); print(dur); sys.exit()
    json.dump({'dur': dur, 'cues': CUES, 'S': [S1, S1B, S3, END0, TC, TH]}, open(f'{G}/s_meta.json', 'w'))
    p = R.writer(f'{G}/s_video.mp4', W, H)
    for i in range(int(round(dur * 30))): p.stdin.write(frame(i / 30).convert('RGB').tobytes())
    p.stdin.close(); p.wait(); print('short', dur)
