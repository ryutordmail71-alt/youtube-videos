"""縦型ショート：問い「メガロドン vs シロナガスクジラ、勝つのはどっち？」→ かむ力はメガロドン → 大きさでクジラ（答え）→ 化石の意外な答えは本編で"""
import json, math, sys
import numpy as np
from PIL import Image, ImageDraw
import prnd as R
R.PH = '/home/claude/mvb/ph'
from prnd import Fo, Fb, Mi, BE, PALE, GOLD, GREY, ICE, ctext, ease, fade, kb, fog, vignette, alpha_text
import mscn as M
import pcont as C
W, H = 1080, 1920; G = '/home/claude/mvb'; D = json.load(open(f'{G}/dur.json'))
MEG, BLU = M.MEG, M.BLU; WHITE = (255, 255, 255); ACC = (255, 70, 60)
def at(key, sub, t0): s = C.NAR[key]; return t0 + D[key] * s.index(sub) / len(s)
S1 = 0.1 + D['vhook'] + 0.6; S2 = S1 + D['v1'] + 0.4; S3 = S2 + D['v2'] + 1.0; END0 = S3 + D['v3'] + 0.4
TC = END0 + 0.1; TH = TC + D['vcta'] + 0.2; dur = TH + 2.8
CUES = [(0.1, 'vhook'), (S1, 'v1'), (S2, 'v2'), (S3, 'v3'), (TC, 'vcta')]
def ap(t, t0, d=0.35): return ease((t - t0) / d)
def fin(im, cap=None):
    vignette(im, 0.6); d = ImageDraw.Draw(im, 'RGBA')
    if cap: d.text((W - 20, 40), cap, font=Fb(20), fill=(225, 228, 235), anchor='rm', stroke_width=2, stroke_fill=(0, 0, 0))
    d.text((W / 2, H - 52), '※実データをもとにした、単純化した空想のシミュレーションです', font=Fb(24), fill=(215, 218, 225), anchor='ms', stroke_width=2, stroke_fill=(0, 0, 0))
    d.text((W / 2, H - 18), 'メガロドンの大きさ・力は化石からの推定（目安）', font=Fb(24), fill=(215, 218, 225), anchor='ms', stroke_width=2, stroke_fill=(0, 0, 0)); return im
def ph(name, u, bright=0.85, **kw):
    kw.setdefault('blue', 0.08); return kb(name, W, H, u, bright=bright, **kw).copy()
def vsplit(u, top, bot, bright=0.9, tk=None, bk=None):
    im = Image.new('RGB', (W, H)); im.paste(kb(top, W, H // 2 - 6, u, bright=bright, blue=0.03, **(tk or dict(z0=1.0, z1=1.1))), (0, 0))
    im.paste(kb(bot, W, H // 2 - 6, u, bright=bright, blue=0.03, **(bk or dict(z0=1.1, z1=1.0))), (0, H // 2 + 6)); return im
def band(im, y0, y1, a=0.55):
    d = ImageDraw.Draw(im, 'RGBA'); d.rectangle((0, y0, W, y1), fill=(0, 0, 0, int(255 * a)))
def frame(t):
    if t < S1:
        im = vsplit(t / 8, 'jaw_t.jpg', 'w_fluke.jpg', 0.95); band(im, 790, 1130, 0.6)
        alpha_text(im, (540, 160), 'メガロドン', Fo(110), MEG, 1.0, sw=5); alpha_text(im, (540, 1745), 'シロナガスクジラ', Fo(100), BLU, 1.0, sw=5)
        alpha_text(im, (540, 880), '勝つのは', Fo(110), WHITE, 1.0, sw=5); alpha_text(im, (540, 1040), 'どっち？', Fo(150), ACC, 1.0, sw=6)
        d = ImageDraw.Draw(im, 'RGBA'); d.rounded_rectangle((300, 1180, 780, 1290), 24, fill=(0, 0, 0, 170), outline=GOLD + (255,), width=4)
        alpha_text(im, (540, 1235), '重さの差 2.5倍', Fo(64), GOLD, 1.0, sw=3)
        return fin(im, M.cap('jaw_t.jpg', 'w_fluke.jpg'))
    if t < S2:
        im = ph('tooth_hand.jpg', (t - S1) / 5, 0.6, z0=1.1, z1=1.25)
        alpha_text(im, (540, 230), 'かむ力は', Fo(100), WHITE, ap(t, S1), sw=5); alpha_text(im, (540, 400), 'メガロドン', Fo(150), MEG, ap(t, S1 + 0.3), sw=6)
        tk = at('v1', '十八トン', S1)
        if t > tk:
            band(im, 1100, 1560, 0.6 * ap(t, tk)); alpha_text(im, (540, 1230), '約18トン', Fo(190), MEG, ap(t, tk), sw=7)
            alpha_text(im, (540, 1430), 'の重さで押しつける力', Fo(70), WHITE, ap(t, tk + 0.3), sw=4)
        return fin(im, M.cap('tooth_hand.jpg'))
    if t < S3:
        im = ph('w_back2.jpg', (t - S2) / 8, 0.55, z0=1.3, z1=1.45, cx0=0.5, cx1=0.55); d = ImageDraw.Draw(im, 'RGBA')
        alpha_text(im, (540, 200), 'でも 重さは', Fo(96), WHITE, ap(t, S2), sw=5); alpha_text(im, (540, 360), 'クジラが 約2.5倍', Fo(110), BLU, ap(t, S2 + 0.3), sw=6)
        band(im, 500, 980, 0.6); x0 = 300; ppt = 4.6
        for i, (nm, v, col, lab, dl) in enumerate((('メガロドン', 61, MEG, '約61トン', 0.5), ('クジラ', 150, BLU, '150トン以上', 1.0))):
            u = ease((t - S2 - dl) / 0.8)
            if u <= 0: continue
            y = 620 + i * 230; alpha_text(im, (x0 - 20, y), nm, Fo(46), col, fade(u * 3), anchor='rm', sw=3)
            d.rounded_rectangle((x0, y - 50, x0 + v * ppt * u, y + 50), 16, fill=col + (240,))
            alpha_text(im, (x0 + 20, y + 90), lab, Fo(52), col, fade(u * 2 - 0.5), anchor='lm', sw=3)
        tl = at('v2', '長さは', S2)
        if t > tl: alpha_text(im, (540, 1080), '長さ 最大 約33m', Fo(80), WHITE, ap(t, tl), sw=4)
        tw = at('v2', '大きさで', S2)
        if t > tw:
            band(im, 1240, 1600, 0.75 * ap(t, tw)); alpha_text(im, (540, 1330), '大きさで勝つのは', Fo(80), WHITE, ap(t, tw), sw=4); alpha_text(im, (540, 1490), 'シロナガスクジラ', Fo(120), BLU, ap(t, tw + 0.2), sw=6)
        return fin(im, M.cap('w_back2.jpg') + '　出典：NOAA・Cooper ほか2022')
    if t < END0:
        im = ph('bite.jpg', (t - S3) / 5, 0.4, blur=2, z0=1.6, z1=1.8, cx0=0.45, cx1=0.47)
        alpha_text(im, (540, 520), 'ところが', Fo(100), WHITE, ap(t, S3), sw=5); alpha_text(im, (540, 720), '化石の記録に', Fo(120), GOLD, ap(t, at('v3', '化石', S3)), sw=6)
        alpha_text(im, (540, 920), 'もっと意外な', Fo(110), WHITE, ap(t, at('v3', 'もっと', S3)), sw=5); alpha_text(im, (540, 1090), '答えが…', Fo(130), ACC, ap(t, at('v3', '意外', S3)), sw=6)
        return fin(im, M.cap('bite.jpg'))
    im = ph('bite.jpg', 0.9, 0.3, blur=8, z0=1.8, z1=1.8, cx0=0.47, cx1=0.47)
    alpha_text(im, (540, 480), 'その答えは', Fo(110), WHITE, ap(t, END0), sw=5); alpha_text(im, (540, 650), '本編で', Fo(150), ACC, ap(t, END0 + 0.15), sw=6)
    th = Image.open(f'{G}/mvb_thumb.jpg').resize((680, 383)); a = ap(t, TH - 0.3, 0.3) if t > TH - 0.3 else 0; d = ImageDraw.Draw(im, 'RGBA')
    if a > 0:
        d.rectangle((0, 1000, W, 1680), fill=(0, 0, 0, int(160 * a)))
        d.rounded_rectangle((540 - 350, 1060 - 8, 540 + 350, 1060 + 383 + 8), 14, fill=(245, 246, 250, int(255 * a)))
        im.paste(th, (200, 1060), Image.new('L', (680, 383), int(255 * a))); alpha_text(im, (540, 1560), '↓ 続きは本編で', Fo(80), WHITE, a, sw=4)
    return fin(im, M.cap('bite.jpg'))
if __name__ == '__main__':
    if len(sys.argv) > 1:
        ts = [0.0, 1.0, S1 + 0.5, S1 + 3.5, S2 + 1, S2 + 4.5, S2 + 8.0, S3 + 0.8, S3 + 3.0, END0 + 0.5, TH + 0.2, dur - 0.1]
        sh = Image.new('RGB', (6 * 360, 2 * 640))
        for i, tt in enumerate(ts): sh.paste(frame(tt).convert('RGB').resize((360, 640)), ((i % 6) * 360, (i // 6) * 640))
        sh.save(f'{G}/still/short.jpg', quality=85); print(dur); sys.exit()
    json.dump({'dur': dur, 'cues': CUES, 'S': [S1, S2, S3, END0, TC, TH]}, open(f'{G}/s_meta.json', 'w'))
    p = R.writer(f'{G}/s_video.mp4', W, H)
    for i in range(int(round(dur * 30))): p.stdin.write(frame(i / 30).convert('RGB').tobytes())
    p.stdin.close(); p.wait(); print('short', dur)
