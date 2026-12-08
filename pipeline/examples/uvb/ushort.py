"""縦型ショート：50年ブザーだけを流す謎のラジオ、何回鳴った？→約6億回→1分25回・1日3万6000回→本当にこわいのは人の声（本編で）"""
import json, math, sys
import numpy as np
from PIL import Image, ImageDraw
import prnd as R
R.PH = '/home/claude/uvb/ph'
from prnd import Fo, Fb, BE, PALE, GREY, ICE, ease, fade, kb, vignette, alpha_text
import uscn as M
import pcont as C
W, H = 1080, 1920; G = '/home/claude/uvb'; D = json.load(open(f'{G}/dur.json'))
TEAL, RED2, BLUE, GREEN = M.TEAL, M.RED2, M.BLUE, M.GREEN; WHITE = (255, 255, 255); ACC = (255, 70, 60)
M.W, M.H = W, H
def at(key, sub, t0): s = C.NAR[key]; return t0 + D[key] * s.index(sub) / len(s)
S1 = 0.1 + D['vhook'] + 0.9; S1B = S1 + D['v1'] + 2.4; S3 = S1B + D['v1b'] + 2.8; END0 = S3 + D['v3'] + 3.4
TC = END0 + 0.1; TH = TC + D['vcta'] + 0.3; dur = TH + 3.0
CUES = [(0.1, 'vhook'), (S1, 'v1'), (S1B, 'v1b'), (S3, 'v3'), (TC, 'vcta')]
def ap(t, t0, d=0.35): return ease((t - t0) / d)
def fin(im, cap, src=None):
    vignette(im, 0.5); d = ImageDraw.Draw(im, 'RGBA')
    if cap: d.text((W - 20, 30), M.cap(cap), font=Fb(22), fill=(225, 228, 235), anchor='ra', stroke_width=2, stroke_fill=(0, 0, 0))
    if src: d.text((W / 2, H - 92), src, font=Fb(24), fill=(200, 205, 215), anchor='ms', stroke_width=2, stroke_fill=(0, 0, 0))
    d.text((W / 2, H - 52), '※言い伝え・うわさをもとにした紹介です（数字は目安）', font=Fb(24), fill=(215, 218, 225), anchor='ms', stroke_width=2, stroke_fill=(0, 0, 0))
    d.text((W / 2, H - 18), '実在の場所の立ち入り禁止区域には入らないでください', font=Fb(24), fill=(215, 218, 225), anchor='ms', stroke_width=2, stroke_fill=(0, 0, 0)); return im
def bg(name, t, T, **kw): kw.setdefault('bright', 0.5); kw.setdefault('blue', 0.3); kw.setdefault('sat', 0.6); return kb(name + '.jpg', W, H, t / max(T, 1), **kw).copy()
def frame(t):
    if t < S1:
        im = bg('spec1', t, S1, z0=1.0, z1=1.15, bright=0.85, blue=0.0, sat=1.0); d = ImageDraw.Draw(im, 'RGBA'); d.rectangle((0, 0, W, 760), fill=(0, 0, 0, 175))
        alpha_text(im, (540, 170), '50年 ブザーだけを流す', Fo(84), WHITE, 1.0, sw=5); alpha_text(im, (540, 320), '謎のラジオ', Fo(120), WHITE, 1.0, sw=6)
        alpha_text(im, (540, 520), '何回 鳴った？', Fo(140), ACC, 1.0, sw=7)
        M.wave(im, 90, 980, 900, 180, t + 0.6, 1.0)
        return fin(im, 'spec1', '波形と音はイメージ（実際のブザー音ではありません）')
    if t < S1B:
        im = R.darkbg(W, H, (8, 14, 24)).copy().convert('RGB'); a = ap(t, S1)
        alpha_text(im, (540, 380), '答えは', Fo(90), WHITE, a, sw=5)
        u = ease((t - S1 - 0.2) / 1.4); v = 6e8 * u
        alpha_text(im, (540, 640), f'約{v / 1e8:.1f}億回' if u < 1 else '約6億回', Fo(170), ACC, ap(t, S1 + 0.2), sw=7)
        alpha_text(im, (540, 830), '（50年近く 鳴らし続けた とすると）', Fo(48), PALE, ap(t, S1 + 1.2), sw=3)
        M.wave(im, 90, 1200, 900, 160, t, ap(t, S1 + 0.5))
        return fin(im, None, '計算は目安：1分25回×24時間×365日×50年')
    if t < S3:
        im = bg('rx', t - S1B, S3 - S1B, z0=1.3, z1=1.5, cx0=0.4, cx1=0.6, bright=0.4); a = ap(t, S1B)
        rows = [('1分間', '約25回', at('v1b', '一分', S1B)), ('1日', '約3万6000回', at('v1b', '一日', S1B)), ('いまも', '鳴り続けている', at('v1b', 'いまも', S1B))]
        for i, (l, r, tt) in enumerate(rows):
            b = ap(t, tt - 0.1); y = 420 + i * 300
            alpha_text(im, (540, y), l, Fo(70), PALE, b, sw=4); alpha_text(im, (540, y + 120), r, Fo(110), GREEN if i == 2 else WHITE, b, sw=6)
        M.wave(im, 90, 1450, 900, 140, t, a)
        return fin(im, 'rx')
    if t < END0:
        im = bg('spec2', t - S3, END0 - S3, z0=1.2, z1=1.4, bright=0.55, blue=0.0, sat=0.9); d = ImageDraw.Draw(im, 'RGBA'); d.rectangle((0, 0, W, H), fill=(0, 0, 0, 100))
        alpha_text(im, (540, 300), '本当に こわいのは', Fo(100), WHITE, ap(t, S3), sw=6)
        alpha_text(im, (540, 480), 'ときどき入る', Fo(110), WHITE, ap(t, at('v3', 'ときどき', S3)), sw=6); alpha_text(im, (540, 660), '人の声', Fo(170), ACC, ap(t, at('v3', '人の', S3)), sw=7)
        b = ap(t, at('v3', '人の', S3) + 0.8)
        M.box(im, 70, 900, 940, 330, b, RED2)
        alpha_text(im, (540, 990), 'НЖТИ НЖТИ 34 511', Fo(76), GREEN, b, sw=0); alpha_text(im, (540, 1130), 'ГОЛОСОК 80 17 81 54', Fo(76), WHITE, ap(t, at('v3', '人の', S3) + 1.5), sw=0)
        alpha_text(im, (540, 1320), '読み上げられた言葉の例（ロシア語）', Fo(46), PALE, b, sw=3)
        return fin(im, 'spec2')
    im = M.base('pine', 1, 10, 0.3, blur=4); im = im.resize((W * 2, H * 2)).crop((W // 2, H // 2, W // 2 + W, H // 2 + H)) if False else R.darkbg(W, H, (8, 12, 22)).copy().convert('RGB')
    alpha_text(im, (540, 460), 'この声は 何を伝えている？', Fo(84), WHITE, ap(t, END0), sw=5); alpha_text(im, (540, 640), '続きは本編で', Fo(130), ACC, ap(t, END0 + 0.15), sw=6)
    th = Image.open(f'{G}/uvb_thumb.jpg').resize((680, 383)); a = ap(t, END0 + 0.8, 0.3) if t > END0 + 0.8 else 0; d = ImageDraw.Draw(im, 'RGBA')
    if a > 0:
        d.rectangle((0, 1000, W, 1680), fill=(0, 0, 0, int(160 * a)))
        d.rounded_rectangle((540 - 350, 1060 - 8, 540 + 350, 1060 + 383 + 8), 14, fill=(245, 246, 250, int(255 * a)))
        im.paste(th, (200, 1060), Image.new('L', (680, 383), int(255 * a))); alpha_text(im, (540, 1560 + 18 * math.sin(t * 6)), '↓ 続きは本編で', Fo(80), WHITE, a, sw=4)
        g = (t * 1.5) % 1.0; d.rounded_rectangle((540 - 350 - 30 * g, 1052 - 30 * g, 540 + 350 + 30 * g, 1451 + 30 * g), 20, outline=(255, 70, 60, int(255 * a * (1 - g))), width=6)
    M.wave(im, 140, 860, 800, 110, t, ap(t, END0 + 0.3), col=GREY)
    return fin(im, None)
if __name__ == '__main__':
    if len(sys.argv) > 1:
        ts = [0.0, 2.0, S1 + 0.5, S1 + 2.5, S1B + 1.0, S1B + 5.0, S3 + 0.5, S3 + 3.5, END0 + 0.3, TH + 0.2, dur - 1.0, dur - 0.1]
        sh = Image.new('RGB', (6 * 360, 2 * 640))
        for i, tt in enumerate(ts): sh.paste(frame(tt).convert('RGB').resize((360, 640)), ((i % 6) * 360, (i // 6) * 640))
        sh.save(f'{G}/still/short.jpg', quality=85); print(dur); sys.exit()
    json.dump({'dur': dur, 'cues': CUES, 'S': [S1, S1B, S3, END0, TC, TH]}, open(f'{G}/s_meta.json', 'w'))
    p = R.writer(f'{G}/s_video.mp4', W, H)
    for i in range(int(round(dur * 30))): p.stdin.write(frame(i / 30).convert('RGB').tobytes())
    p.stdin.close(); p.wait(); print('short', dur)
