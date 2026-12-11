"""縦型ショート：問い「ワシとタカ、勝つのはどっち？」→ 翼はワシが2倍以上 → じつは同じ仲間・大きいほうをワシと呼ぶだけ（答え）→ タカなのにワシより大きい鳥は本編で"""
import json, math, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
import prnd as R
R.PH = '/home/claude/wvt/ph'
R.GOLD = (226, 232, 242)
from prnd import Fo, Fb, Mi, BE, PALE, GREY, ICE, ctext, ease, fade, kb, fog, vignette, alpha_text
import wscn as M
import pcont as C
W, H = 1080, 1920; G = '/home/claude/wvt'; D = json.load(open(f'{G}/dur.json'))
WAS, TAK = M.WAS, M.TAK; WHITE = (255, 255, 255); ACC = (255, 70, 60)
def at(key, sub, t0): s = C.NAR[key]; return t0 + D[key] * s.index(sub) / len(s)
S1 = 0.1 + D['vhook'] + 0.7; S2 = S1 + D['v1'] + 0.8; S3 = S2 + D['v2'] + 1.8; END0 = S3 + D['v3'] + 0.6
TC = END0 + 0.1; TH = TC + D['vcta'] + 0.2; dur = TH + 3.4
CUES = [(0.1, 'vhook'), (S1, 'v1'), (S2, 'v2'), (S3, 'v3'), (TC, 'vcta')]
def ap(t, t0, d=0.35): return ease((t - t0) / d)
def fin(im, cap=None):
    vignette(im, 0.6); d = ImageDraw.Draw(im, 'RGBA')
    if cap: d.text((W - 20, H - 96), cap, font=Fb(22), fill=(225, 228, 235), anchor='rs', stroke_width=2, stroke_fill=(0, 0, 0))
    d.text((W / 2, H - 52), '※実データをもとにした、単純化した空想のシミュレーションです', font=Fb(24), fill=(215, 218, 225), anchor='ms', stroke_width=2, stroke_fill=(0, 0, 0))
    d.text((W / 2, H - 18), '大きさは資料による目安（翼：オオワシ・オオタカのオス）', font=Fb(24), fill=(215, 218, 225), anchor='ms', stroke_width=2, stroke_fill=(0, 0, 0)); return im
def ph(name, u, bright=0.85, **kw):
    kw.setdefault('blue', 0.05); return kb(name, W, H, u, bright=bright, **kw).copy()
def vsplit(u, top, bot, bright=0.9, tk=None, bk=None):
    im = Image.new('RGB', (W, H)); im.paste(kb(top, W, H // 2 - 6, u, bright=bright, blue=0.03, **(tk or dict(z0=1.0, z1=1.1))), (0, 0))
    im.paste(kb(bot, W, H // 2 - 6, u, bright=bright, blue=0.03, **(bk or dict(z0=1.1, z1=1.0))), (0, H // 2 + 6)); return im
def band(im, y0, y1, a=0.55):
    d = ImageDraw.Draw(im, 'RGBA'); d.rectangle((0, y0, W, y1), fill=(0, 0, 0, int(255 * a)))
def frame(t):
    if t < S1:
        im = vsplit(t / 8, 'w1.jpg', 't1.jpg', 0.95, tk=dict(z0=1.0, z1=1.1, cy0=0.45, cy1=0.45), bk=dict(z0=1.3, z1=1.2, cx0=0.4, cx1=0.4, cy0=0.4, cy1=0.4)); band(im, 800, 1120, 0.6)
        alpha_text(im, (540, 170), 'ワシ', Fo(140), WAS, 1.0, sw=6); alpha_text(im, (540, 1640), 'タカ', Fo(140), TAK, 1.0, sw=6)
        alpha_text(im, (540, 880), '勝つのは', Fo(110), WHITE, 1.0, sw=5); alpha_text(im, (540, 1040), 'どっち？', Fo(150), ACC, 1.0, sw=6)
        return fin(im, M.cap('w1.jpg', 't1.jpg'))
    if t < S2:
        im = ph('w2.jpg', (t - S1) / 5, 0.6, z0=1.25, z1=1.35); d = ImageDraw.Draw(im, 'RGBA')
        alpha_text(im, (540, 230), '翼を広げると', Fo(90), WHITE, ap(t, S1), sw=5)
        band(im, 1150, 1650, 0.65); x0 = 60; ppm = 400
        for i, (nm, v, k, col, lab) in enumerate((('オオワシ', 2.4, 'オオワシは', WAS, 'オオワシ 約2.4m'), ('オオタカ', 1.06, 'オオタカの', TAK, 'オオタカ 約1.1m'))):
            u = ease((t - at('v1', k, S1)) / 0.8)
            if u <= 0: continue
            y = 1260 + i * 250
            d.rounded_rectangle((x0, y - 50, x0 + v * ppm * u, y + 50), 16, fill=col + (240,))
            alpha_text(im, (x0 + 10, y + 100), lab, Fo(60), col, fade(u * 2 - 0.5), anchor='lm', sw=3)
        tx = at('v1', '二倍', S1)
        if t > tx: alpha_text(im, (540, 420), '2倍以上！', Fo(150), ACC, ap(t, tx), sw=6)
        return fin(im, M.cap('w2.jpg'))
    if t < S3:
        im = Image.fromarray(np.asarray(R.darkbg(W, H, (16, 24, 40)))).copy(); d = ImageDraw.Draw(im, 'RGBA')
        a = ap(t, S2); alpha_text(im, (540, 200), 'じつは', Fo(100), WHITE, a, sw=5)
        tn = at('v2', '同じ', S2) - 0.3; k = ap(t, tn)
        M.circ(im, 'w3.jpg', 300, 760, 190, a, WAS, cyp=0.4, z=1.3); M.circ(im, 't5.jpg', 780, 760, 190, a, TAK, cyp=0.45, z=1.6)
        alpha_text(im, (300, 1000), 'ワシ', Fo(80), WAS, a, sw=4); alpha_text(im, (780, 1000), 'タカ', Fo(80), TAK, a, sw=4)
        alpha_text(im, (540, 400), '同じ なかま', Fo(120), ICE, k, sw=5)
        if k > 0: d.line((300, 570, 300, 500, ), fill=(220, 225, 235, int(255 * k)), width=8); d.line((300, 500, 780, 500), fill=(220, 225, 235, int(255 * k)), width=8); d.line((780, 500, 780, 570), fill=(220, 225, 235, int(255 * k)), width=8)
        tb = at('v2', '大きいほう', S2)
        if t > tb: band(im, 1060, 1240, 0.6 * ap(t, tb)); alpha_text(im, (540, 1150), '大きいほうを ワシと呼ぶだけ', Fo(70), WHITE, ap(t, tb), sw=4)
        tw = at('v2', 'だから', S2)
        if t > tw:
            band(im, 1270, 1560, 0.75 * ap(t, tw)); alpha_text(im, (540, 1340), '大きさなら いつも', Fo(80), WHITE, ap(t, tw), sw=4); alpha_text(im, (540, 1475), 'ワシの勝ち', Fo(130), WAS, ap(t, at('v2', 'ワシの勝ち', S2)), sw=6)
        return fin(im)
    if t < END0:
        im = ph('k1.jpg', (t - S3) / 5, 0.35, z0=1.3, z1=1.4, cx0=0.4, cx1=0.42, blur=7)
        alpha_text(im, (540, 520), 'ところが', Fo(100), WHITE, ap(t, S3), sw=5); alpha_text(im, (540, 700), '名前はタカなのに', Fo(100), TAK, ap(t, at('v3', '名前は', S3)), sw=5)
        alpha_text(im, (540, 900), 'ワシより', Fo(110), WHITE, ap(t, at('v3', 'ワシより', S3)), sw=5); alpha_text(im, (540, 1070), '大きい鳥が…', Fo(130), ACC, ap(t, at('v3', '大きい', S3)), sw=6)
        alpha_text(im, (540, 1360), '？', Fo(260), WHITE, ap(t, at('v3', '大きい', S3) + 0.3), sw=6)
        return fin(im)
    im = ph('k1.jpg', (t - END0) / 6, 0.3, blur=9, z0=1.4, z1=1.6, cx0=0.42, cx1=0.48)
    alpha_text(im, (540, 480), 'その鳥は', Fo(110), WHITE, ap(t, END0), sw=5); alpha_text(im, (540, 650), '本編で', Fo(150), ACC, ap(t, END0 + 0.15), sw=6)
    th = Image.open(f'{G}/wvt_thumb.jpg').resize((680, 383)); a = ap(t, TH - 0.3, 0.3) if t > TH - 0.3 else 0; d = ImageDraw.Draw(im, 'RGBA')
    if a > 0:
        d.rectangle((0, 1000, W, 1680), fill=(0, 0, 0, int(160 * a)))
        d.rounded_rectangle((540 - 350, 1060 - 8, 540 + 350, 1060 + 383 + 8), 14, fill=(245, 246, 250, int(255 * a)))
        im.paste(th, (200, 1060), Image.new('L', (680, 383), int(255 * a))); alpha_text(im, (540, 1560 + 18 * abs(math.sin(t * 4))), '↓ 続きは本編で', Fo(80), WHITE, a, sw=4)
    return fin(im)
if __name__ == '__main__':
    import os; os.makedirs(f'{G}/still', exist_ok=True)
    if len(sys.argv) > 1:
        ts = [0.0, 1.0, S1 + 0.5, S1 + 3.5, S2 + 1, S2 + 4.5, S2 + 7.5, S3 + 0.8, S3 + 2.5, END0 + 0.5, TH + 0.2, dur - 0.1]
        sh = Image.new('RGB', (6 * 360, 2 * 640))
        for i, tt in enumerate(ts): sh.paste(frame(tt).convert('RGB').resize((360, 640)), ((i % 6) * 360, (i // 6) * 640))
        sh.save(f'{G}/still/short.jpg', quality=85); print(dur); sys.exit()
    json.dump({'dur': dur, 'cues': CUES, 'S': [S1, S2, S3, END0, TC, TH]}, open(f'{G}/s_meta.json', 'w'))
    p = R.writer(f'{G}/s_video.mp4', W, H)
    for i in range(int(round(dur * 30))): p.stdin.write(frame(i / 30).convert('RGB').tobytes())
    p.stdin.close(); p.wait(); print('short', dur)
