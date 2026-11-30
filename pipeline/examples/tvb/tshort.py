"""縦型ショート：問い「ヒグマ vs トラ、勝つのはどっち？」→ 重さはヒグマ → 森の記録で答え（トラ）→ クマの作戦は本編で"""
import json, math, sys
import numpy as np
from PIL import Image, ImageDraw
import prnd as R
R.PH = '/home/claude/tvb/ph'
from prnd import Fo, Fb, Mi, BE, PALE, GOLD, GREY, ICE, ctext, ease, fade, kb, fog, vignette, alpha_text
import tscn as M
import pcont as C
W, H = 1080, 1920; G = '/home/claude/tvb'; D = json.load(open(f'{G}/dur.json'))
TIG, BEA = M.TIG, M.BEA; WHITE = (255, 255, 255); ACC = (255, 70, 60)
def at(key, sub, t0): s = C.NAR[key]; return t0 + D[key] * s.index(sub) / len(s)
S1 = 0.1 + D['vhook'] + 0.6; S2 = S1 + D['v1'] + 0.4; S3 = S2 + D['v2'] + 1.2; END0 = S3 + D['v3'] + 0.4
TC = END0 + 0.1; TH = TC + D['vcta'] + 0.2; dur = TH + 2.8
CUES = [(0.1, 'vhook'), (S1, 'v1'), (S2, 'v2'), (S3, 'v3'), (TC, 'vcta')]
def ap(t, t0, d=0.35): return ease((t - t0) / d)
def fin(im, cap=None):
    vignette(im, 0.6); d = ImageDraw.Draw(im, 'RGBA')
    if cap: d.text((W - 20, 40), cap, font=Fb(22), fill=(225, 228, 235), anchor='rm', stroke_width=2, stroke_fill=(0, 0, 0))
    d.text((W / 2, H - 52), '※実データをもとにした、単純化した空想のシミュレーションです', font=Fb(24), fill=(215, 218, 225), anchor='ms', stroke_width=2, stroke_fill=(0, 0, 0))
    d.text((W / 2, H - 18), '重さは資料による目安（オス）', font=Fb(24), fill=(215, 218, 225), anchor='ms', stroke_width=2, stroke_fill=(0, 0, 0)); return im
def ph(name, u, bright=0.85, **kw):
    kw.setdefault('blue', 0.05); return kb(name, W, H, u, bright=bright, **kw).copy()
def vsplit(u, top, bot, bright=0.9, tk=None, bk=None):
    im = Image.new('RGB', (W, H)); im.paste(kb(top, W, H // 2 - 6, u, bright=bright, blue=0.03, **(tk or dict(z0=1.0, z1=1.1))), (0, 0))
    im.paste(kb(bot, W, H // 2 - 6, u, bright=bright, blue=0.03, **(bk or dict(z0=1.1, z1=1.0))), (0, H // 2 + 6)); return im
def band(im, y0, y1, a=0.55):
    d = ImageDraw.Draw(im, 'RGBA'); d.rectangle((0, y0, W, y1), fill=(0, 0, 0, int(255 * a)))
def frame(t):
    if t < S1:
        im = vsplit(t / 8, 'b1.jpg', 't4.jpg', 0.95, tk=dict(z0=1.0, z1=1.1, cx0=0.55, cx1=0.55), bk=dict(z0=1.1, z1=1.0, cx0=0.6, cx1=0.6)); band(im, 800, 1120, 0.6)
        alpha_text(im, (540, 170), 'ヒグマ', Fo(110), BEA, 1.0, sw=5); alpha_text(im, (540, 1800), 'アムールトラ', Fo(110), TIG, 1.0, sw=5)
        alpha_text(im, (540, 880), '勝つのは', Fo(110), WHITE, 1.0, sw=5); alpha_text(im, (540, 1040), 'どっち？', Fo(150), ACC, 1.0, sw=6)
        return fin(im, M.cap('b1.jpg', 't4.jpg'))
    if t < S2:
        im = ph('b1.jpg', (t - S1) / 5, 0.6, z0=1.15, z1=1.25, cx0=0.55, cx1=0.55); d = ImageDraw.Draw(im, 'RGBA')
        alpha_text(im, (540, 230), '重さは', Fo(100), WHITE, ap(t, S1), sw=5); alpha_text(im, (540, 400), 'ヒグマ', Fo(160), BEA, ap(t, S1 + 0.3), sw=6)
        band(im, 1150, 1650, 0.6); x0 = 230; ppk = 1.95
        for i, (nm, v, k, col, lab) in enumerate((('ヒグマ', 400, 'オスは', BEA, '最大 約400kg'), ('トラ', 300, 'トラは', TIG, '約300kg'))):
            u = ease((t - at('v1', k, S1)) / 0.8)
            if u <= 0: continue
            y = 1260 + i * 250; alpha_text(im, (x0 - 20, y), nm, Fo(56), col, fade(u * 3), anchor='rm', sw=3)
            d.rounded_rectangle((x0, y - 50, x0 + v * ppk * u, y + 50), 16, fill=col + (240,))
            alpha_text(im, (x0 + 20, y + 100), lab, Fo(60), col, fade(u * 2 - 0.5), anchor='lm', sw=3)
        return fin(im, M.cap('b1.jpg'))
    if t < S3:
        tw = at('v2', '勝つのは', S2); tb = at('v2', '四十五', S2)
        im = ph('f1.jpg', (t - S2) / 8, 0.4, z0=1.0, z1=1.1)
        alpha_text(im, (540, 200), 'ロシアの森', Fo(90), WHITE, ap(t, S2), sw=5); alpha_text(im, (540, 330), 'トラの獲物 22年分', Fo(76), TIG, ap(t, S2 + 0.4), sw=4)
        BE_ = set(np.random.default_rng(3).choice(763, 17, replace=False).tolist()); k = int(763 * ease((t - S2 - 0.6) / 1.5))
        d = ImageDraw.Draw(im, 'RGBA')
        for i in range(k):
            x = 95 + (i % 30) * 30; y = 450 + (i // 30) * 30; c = (BEA + (255,)) if (t > tb and i in BE_) else (TIG + (150,))
            r = 13 if c[3] == 255 else 10; d.ellipse((x - r, y - r, x + r, y + r), fill=c)
        if t > tb: band(im, 1260, 1480, 0.7 * ap(t, tb)); alpha_text(im, (540, 1370), '45回に1回は クマ', Fo(100), BEA, ap(t, tb), sw=5)
        if t > tw:
            band(im, 1520, 1800, 0.75 * ap(t, tw)); alpha_text(im, (540, 1600), '勝つのは', Fo(80), WHITE, ap(t, tw), sw=4); alpha_text(im, (540, 1720), 'アムールトラ', Fo(130), TIG, ap(t, tw + 0.2), sw=6)
        return fin(im, M.cap('f1.jpg') + '　出典：Seryodkin ほか2018')
    if t < END0:
        im = ph('b3.jpg', (t - S3) / 5, 0.5, z0=1.25, z1=1.4, cx0=0.6, cx1=0.62)
        alpha_text(im, (540, 520), 'ところが', Fo(100), WHITE, ap(t, S3), sw=5); alpha_text(im, (540, 700), 'クマにも', Fo(130), BEA, ap(t, at('v3', 'クマにも', S3)), sw=6)
        alpha_text(im, (540, 900), 'トラに負けない', Fo(100), WHITE, ap(t, at('v3', 'トラに', S3)), sw=5); alpha_text(im, (540, 1060), 'ある作戦が…', Fo(120), ACC, ap(t, at('v3', 'ある', S3)), sw=6)
        return fin(im, M.cap('b3.jpg'))
    im = ph('b3.jpg', 0.9, 0.3, blur=8, z0=1.4, z1=1.4, cx0=0.62, cx1=0.62)
    alpha_text(im, (540, 480), 'クマの作戦は', Fo(110), WHITE, ap(t, END0), sw=5); alpha_text(im, (540, 650), '本編で', Fo(150), ACC, ap(t, END0 + 0.15), sw=6)
    th = Image.open(f'{G}/tvb_thumb.jpg').resize((680, 383)); a = ap(t, TH - 0.3, 0.3) if t > TH - 0.3 else 0; d = ImageDraw.Draw(im, 'RGBA')
    if a > 0:
        d.rectangle((0, 1000, W, 1680), fill=(0, 0, 0, int(160 * a)))
        d.rounded_rectangle((540 - 350, 1060 - 8, 540 + 350, 1060 + 383 + 8), 14, fill=(245, 246, 250, int(255 * a)))
        im.paste(th, (200, 1060), Image.new('L', (680, 383), int(255 * a))); alpha_text(im, (540, 1560), '↓ 続きは本編で', Fo(80), WHITE, a, sw=4)
    return fin(im, M.cap('b3.jpg'))
if __name__ == '__main__':
    if len(sys.argv) > 1:
        ts = [0.0, 1.0, S1 + 0.5, S1 + 3.5, S2 + 1, S2 + 4.5, S2 + 7.0, S3 + 0.8, S3 + 2.5, END0 + 0.5, TH + 0.2, dur - 0.1]
        sh = Image.new('RGB', (6 * 360, 2 * 640))
        for i, tt in enumerate(ts): sh.paste(frame(tt).convert('RGB').resize((360, 640)), ((i % 6) * 360, (i // 6) * 640))
        sh.save(f'{G}/still/short.jpg', quality=85); print(dur); sys.exit()
    json.dump({'dur': dur, 'cues': CUES, 'S': [S1, S2, S3, END0, TC, TH]}, open(f'{G}/s_meta.json', 'w'))
    p = R.writer(f'{G}/s_video.mp4', W, H)
    for i in range(int(round(dur * 30))): p.stdin.write(frame(i / 30).convert('RGB').tobytes())
    p.stdin.close(); p.wait(); print('short', dur)
