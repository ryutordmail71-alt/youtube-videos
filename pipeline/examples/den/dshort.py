"""縦型ショート：あなたの体を電気で動かすと1日いくら？→約72円→クジラ1.4万円→本当に驚くのは1時間こいで3円→ごはん何杯かは本編で"""
import json, math, sys
import numpy as np
from PIL import Image, ImageDraw
import prnd as R
from prnd import Fo, Fb, PALE, GREY, ease, fade, kb, vignette, alpha_text
import dscn as M
import pcont as C
W, H = 1080, 1920; G = '/home/claude/den'; D = json.load(open(f'{G}/dur.json'))
RED2, ORG, WARM, TEAL, WHITE = M.RED2, M.ORG, M.WARM, M.TEAL, (255, 255, 255)
def at(key, sub, t0): s = C.NAR[key]; return t0 + D[key] * s.index(sub) / len(s)
S1 = 0.1 + D['vhook'] + 1.4; S1B = S1 + D['v1'] + 0.9; S3 = S1B + D['v1b'] + 1.0; END0 = S3 + D['v3'] + 1.4
TC = END0 + 0.1; TH = TC + D['vcta'] + 0.2; dur = TH + 2.6
CUES = [(0.1, 'vhook'), (S1, 'v1'), (S1B, 'v1b'), (S3, 'v3'), (TC, 'vcta')]
def ap(t, t0, d=0.35): return ease((t - t0) / d)
def bg(name, u, bright=0.8, **kw): kw.setdefault('blue', 0.0); kw.setdefault('sat', 1.0); return kb(name, W, H, u, bright=bright, **kw).copy()
def fin(im, cap=None):
    vignette(im, 0.45); d = ImageDraw.Draw(im, 'RGBA')
    if cap: d.text((W - 20, 30), cap, font=Fb(20), fill=(225, 228, 235), anchor='ra', stroke_width=2, stroke_fill=(0, 0, 0))
    d.text((W / 2, H - 52), '※実データをもとにした、単純化した空想のシミュレーションです', font=Fb(24), fill=(215, 218, 225), anchor='ms', stroke_width=2, stroke_fill=(0, 0, 0))
    d.text((W / 2, H - 18), '電気代は1kWh＝31円（目安単価）で計算。数字は目安', font=Fb(24), fill=(215, 218, 225), anchor='ms', stroke_width=2, stroke_fill=(0, 0, 0)); return im
def frame(t):
    if t < S1:
        im = bg('bulb.jpg', t / S1 * 0.6, 0.9, z0=1.0, z1=1.1, cx0=0.4, cx1=0.4, cy0=0.7, cy1=0.7)
        alpha_text(im, (540, 300), 'あなたの体を', Fo(110), WHITE, 1.0, sw=6); alpha_text(im, (540, 460), '電気で動かすと', Fo(110), WHITE, 1.0, sw=6)
        alpha_text(im, (540, 1450), '1日 いくら？', Fo(170), RED2, 1.0, sw=8)
        return fin(im, M.cap('bulb.jpg'))
    if t < S1B:
        im = bg('bulb.jpg', 0.6 + (t - S1) / (S1B - S1) * 0.4, 0.75, z0=1.0, z1=1.1, cx0=0.4, cx1=0.4, cy0=0.7, cy1=0.7)
        alpha_text(im, (540, 260), '答え', Fo(80), WHITE, ap(t, S1), sw=4)
        v = M.counter(t, at('v1', 'およそ', S1), 0.8, 0, 72); alpha_text(im, (540, 440), f'1日 約{int(v)}円', Fo(170), ORG, ap(t, at('v1', 'およそ', S1)), sw=8)
        alpha_text(im, (540, 1400), 'あなたの体は', Fo(80), WHITE, ap(t, at('v1', 'あなたの', S1)), sw=4)
        alpha_text(im, (540, 1560), '100ワットの電球', Fo(110), WARM, ap(t, at('v1', '百ワット', S1)), sw=6); alpha_text(im, (540, 1700), '1個分', Fo(110), WARM, ap(t, at('v1', '一個分', S1)), sw=6)
        return fin(im, M.cap('bulb.jpg'))
    if t < S3:
        im = bg('w_blow.jpg', (t - S1B) / (S3 - S1B), 0.85, z0=1.3, z1=1.45, cx0=0.62, cx1=0.62)
        alpha_text(im, (540, 330), 'シロナガスクジラなら', Fo(96), WHITE, ap(t, S1B), sw=5)
        alpha_text(im, (540, 1450), '1日 約1万4000円', Fo(120), RED2, ap(t, at('v1b', '一日', S1B)), sw=7)
        alpha_text(im, (540, 1600), '（体重100トンとした目安）', Fo(46), WHITE, ap(t, at('v1b', '一日', S1B)), sw=3)
        return fin(im, M.cap('w_blow.jpg'))
    if t < END0:
        im = bg('bike1.jpg', (t - S3) / (END0 - S3), 0.65, z0=1.3, z1=1.45)
        alpha_text(im, (540, 280), 'でも 本当に驚くのは', Fo(90), WHITE, ap(t, S3), sw=5)
        alpha_text(im, (540, 430), '自転車を1時間こいで', Fo(90), WHITE, ap(t, at('v3', '自転車', S3)), sw=5)
        alpha_text(im, (540, 560), '作れる電気', Fo(90), WHITE, ap(t, at('v3', '作れる', S3)), sw=5)
        alpha_text(im, (540, 1500), 'たった3円分', Fo(160), RED2, ap(t, at('v3', 'たった', S3)), sw=8)
        return fin(im, M.cap('bike1.jpg'))
    im = bg('bike1.jpg', 1.0, 0.4, z0=1.45, z1=1.5)
    M.ricebowl(im, 540, 760, 260, 1.0)
    alpha_text(im, (540, 300), 'ごはん 何杯 使う？', Fo(100), WHITE, ap(t, END0), sw=5); alpha_text(im, (540, 470), '続きは本編で', Fo(120), RED2, ap(t, END0 + 0.15), sw=6)
    th = Image.open(f'{G}/den_thumb.jpg').resize((680, 383)); a = ap(t, TH - 0.3, 0.3) if t > TH - 0.3 else 0; d = ImageDraw.Draw(im, 'RGBA')
    if a > 0:
        d.rectangle((0, 1000, W, 1680), fill=(0, 0, 0, int(160 * a)))
        d.rounded_rectangle((540 - 350, 1060 - 8, 540 + 350, 1060 + 383 + 8), 14, fill=(245, 246, 250, int(255 * a)))
        im.paste(th, (200, 1060), Image.new('L', (680, 383), int(255 * a))); alpha_text(im, (540, 1560 + 18 * math.sin(t * 6)), '↓ 続きは本編で', Fo(80), WHITE, a, sw=4)
        g = (t * 1.5) % 1.0; d.rounded_rectangle((540 - 350 - 30 * g, 1052 - 30 * g, 540 + 350 + 30 * g, 1451 + 30 * g), 20, outline=(255, 70, 60, int(255 * a * (1 - g))), width=6)
    return fin(im, M.cap('bike1.jpg'))
if __name__ == '__main__':
    if len(sys.argv) > 1:
        ts = [0.0, 2.0, S1 + 0.8, S1 + 4.0, S1B + 0.5, S1B + 3.0, S3 + 1, S3 + 5.0, END0 + 0.5, TH + 0.2, dur - 0.1, dur - 1]
        sh = Image.new('RGB', (6 * 360, 2 * 640))
        for i, tt in enumerate(ts): sh.paste(frame(tt).convert('RGB').resize((360, 640)), ((i % 6) * 360, (i // 6) * 640))
        sh.save(f'{G}/still/short.jpg', quality=85); print(dur); sys.exit()
    json.dump({'dur': dur, 'cues': CUES, 'S': [S1, S1B, S3, END0, TC, TH]}, open(f'{G}/s_meta.json', 'w'))
    p = R.writer(f'{G}/s_video.mp4', W, H)
    for i in range(int(round(dur * 30))): p.stdin.write(frame(i / 30).convert('RGB').tobytes())
    p.stdin.close(); p.wait(); print('short', dur)
