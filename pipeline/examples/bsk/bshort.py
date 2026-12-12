"""縦型ショート：教会の扉に残る黒い焼けあと、何年前？→約450年前（1577年）→ブラック・シャック→本編へ"""
import json, math, sys
import numpy as np
from PIL import Image, ImageDraw
import prnd as R
R.PH = '/home/claude/bsk/ph'
from prnd import Fo, Fb, BE, PALE, GREY, ICE, ease, fade, kb, vignette, alpha_text, fog
import bscn as M
import pcont as C
W, H = 1080, 1920; G = '/home/claude/bsk'; D = json.load(open(f'{G}/dur.json'))
RED2, TEAL, AMBER = M.RED2, M.TEAL, M.AMBER; WHITE = (255, 255, 255); ACC = (255, 70, 60)
def at(key, sub, t0): s = C.NAR[key]; return t0 + D[key] * s.index(sub) / len(s)
S1 = 0.1 + D['vhook'] + 0.8; S1B = S1 + D['v1'] + 1.6; S3 = S1B + D['v1b'] + 0.9; END0 = S3 + D['v3'] + 1.2
TC = END0 + 0.1; TH = TC + D['vcta'] + 0.3; dur = TH + 3.0
CUES = [(0.1, 'vhook'), (S1, 'v1'), (S1B, 'v1b'), (S3, 'v3'), (TC, 'vcta')]
def ap(t, t0, d=0.35): return ease((t - t0) / d)
def fin(im, cap, src=None):
    vignette(im, 0.5); d = ImageDraw.Draw(im, 'RGBA')
    if cap: d.text((W - 20, 30), M.cap(cap), font=Fb(22), fill=(225, 228, 235), anchor='ra', stroke_width=2, stroke_fill=(0, 0, 0))
    if src: d.text((W / 2, H - 92), src, font=Fb(24), fill=(200, 205, 215), anchor='ms', stroke_width=2, stroke_fill=(0, 0, 0))
    d.text((W / 2, H - 52), '※言い伝え・うわさをもとにした紹介です', font=Fb(24), fill=(215, 218, 225), anchor='ms', stroke_width=2, stroke_fill=(0, 0, 0))
    d.text((W / 2, H - 18), '実在の場所の立ち入り禁止区域には入らないでください', font=Fb(24), fill=(215, 218, 225), anchor='ms', stroke_width=2, stroke_fill=(0, 0, 0)); return im
def bg(name, t, T, **kw): kw.setdefault('bright', 0.5); kw.setdefault('blue', 0.3); kw.setdefault('sat', 0.6); return kb(name + '.jpg', W, H, t / max(T, 1), **kw).copy()
def frame(t):
    if t < S1:
        im = bg('door', t, S1, z0=1.0, z1=1.15, cx0=0.5, cx1=0.5, cy0=0.55, cy1=0.6, bright=0.62, blue=0.2, sat=0.7); im = fog(im, t, 0.14, (90, 110, 150))
        d = ImageDraw.Draw(im, 'RGBA'); d.rectangle((0, 0, W, 720), fill=(0, 0, 0, 150))
        alpha_text(im, (540, 150), 'イギリスの教会の扉', Fo(86), WHITE, 1.0, sw=5); alpha_text(im, (540, 300), '黒い焼けあと', Fo(130), WHITE, 1.0, sw=6)
        alpha_text(im, (540, 520), '何年前のもの？', Fo(124), ACC, 1.0, sw=7)
        return fin(im, 'door', 'ブライスバラの教会（イギリス）の北の扉')
    if t < S1B:
        im = R.darkbg(W, H, (14, 12, 20)).copy().convert('RGB'); a = ap(t, S1); d = ImageDraw.Draw(im, 'RGBA')
        alpha_text(im, (540, 330), '答えは', Fo(90), WHITE, a, sw=5)
        u = ease((t - S1 - 0.1) / 1.6); n = int(450 * u)
        alpha_text(im, (540, 600), f'約{n}年前', Fo(190), ACC if n >= 450 else WHITE, ap(t, S1 + 0.1), sw=8)
        y0, y1 = 900, 1500; d.line((540, y0, 540, y0 + (y1 - y0) * u), fill=GREY + (int(255 * a),), width=8)
        d.ellipse((540 - 18, y0 - 18, 540 + 18, y0 + 18), fill=RED2 + (int(255 * a),)); alpha_text(im, (590, y0), '1577年', Fo(70), RED2, a, anchor='lm', sw=3)
        b = ap(t, S1 + 1.6); d.ellipse((540 - 18, y1 - 18, 540 + 18, y1 + 18), fill=WHITE + (int(255 * b),)); alpha_text(im, (590, y1), '2026年 いま', Fo(70), WHITE, b, anchor='lm', sw=3)
        return fin(im, None, '1577年8月4日の言い伝え')
    if t < S3:
        im = bg('storm', t - S1B, S3 - S1B, z0=1.0, z1=1.08, bright=0.38, cx0=0.1, cx1=0.1); M.flash(im, t, S1B + 0.5, 0.6); M.bolt(im, 700, 0, 700, max(0, 1 - abs(t - S1B - 0.55) / 0.25), 3)
        u = ease((t - at('v1b', '教会に', S1B)) / 2.6); M.dog(im, 1300 - 1500 * u, 1250, 480, ap(t, at('v1b', '教会に', S1B)), t, flip=True)
        alpha_text(im, (540, 230), '1577年 嵐の日曜日', Fo(84), WHITE, ap(t, S1B), sw=5)
        alpha_text(im, (540, 380), '教会に 飛びこんだ', Fo(84), WHITE, ap(t, at('v1b', '教会に', S1B)), sw=5)
        alpha_text(im, (540, 530), '黒い犬の あと', Fo(120), ACC, ap(t, at('v1b', '黒い犬', S1B)), sw=7)
        alpha_text(im, (540, 1500), '…と言われている', Fo(60), PALE, ap(t, at('v1b', 'と言われて', S1B)), sw=3)
        return fin(im, 'storm', '犬のシルエットと雷はイメージ')
    if t < END0:
        im = R.darkbg(W, H, (8, 10, 18)).copy().convert('RGB')
        tb = at('v3', '馬ほど', S3); g = ap(t, tb, 1.2)
        hh = int(560 * (0.9 + 0.1 * ap(t, S3, 3.0)) * (1 - 0.25 * g) + 0); M.dog(im, 620 if g > 0 else 540, 1300, hh, ap(t, S3, 0.6), t)
        if g > 0:
            d = ImageDraw.Draw(im, 'RGBA'); y0 = 1300; y1 = 1300 - int(hh * 1.0)
            d.line((150, y0, 150, y0 - (y0 - y1) * g), fill=AMBER + (int(255 * g),), width=8)
            d.line((120, y1, 180, y1), fill=AMBER + (int(255 * g),), width=6); d.line((120, y0, 180, y0), fill=AMBER + (int(255 * g),), width=6)
            alpha_text(im, (200, (y0 + y1) / 2), '約1.6m', Fo(64), AMBER, ap(t, tb + 0.8), anchor='lm', sw=4)
            alpha_text(im, (200, (y0 + y1) / 2 + 80), '（馬ほど・目安）', Fo(36), PALE, ap(t, tb + 1.2), anchor='lm', sw=2)
        c = ap(t, S3 + D['v3'] + 0.1)
        if c > 0: alpha_text(im, (540, 560), 'イギリス東部の言い伝え', Fo(56), PALE, c, sw=3)
        alpha_text(im, (540, 300), 'ブラック・シャック', Fo(116), WHITE, ap(t, S3 + 0.2), sw=6)
        alpha_text(im, (540, 440), 'Black Shuck', Fb(56), PALE, ap(t, S3 + 0.4), sw=3)
        a = ap(t, at('v3', '赤く', S3)); M.box(im, 90, 1400, 900, 120, a, RED2); alpha_text(im, (540, 1460), '赤く燃える目', Fo(70), ACC, a, sw=0)
        b = ap(t, at('v3', '馬ほど', S3)); M.box(im, 90, 1560, 900, 120, b, M.SILVER); alpha_text(im, (540, 1620), '馬ほどの大きさ', Fo(70), WHITE, b, sw=0)
        return fin(im, None, 'シルエットはイメージ（言い伝え）')
    im = R.darkbg(W, H, (8, 12, 22)).copy().convert('RGB')
    alpha_text(im, (540, 420), 'いま どんな場所？', Fo(96), WHITE, ap(t, END0), sw=5); alpha_text(im, (540, 620), '続きは本編で', Fo(130), ACC, ap(t, END0 + 0.15), sw=6)
    th = Image.open(f'{G}/bsk_thumb.jpg').resize((680, 383)); a = ap(t, END0 + 0.8, 0.3) if t > END0 + 0.8 else 0; d = ImageDraw.Draw(im, 'RGBA')
    if a > 0:
        d.rectangle((0, 1000, W, 1680), fill=(0, 0, 0, int(160 * a)))
        d.rounded_rectangle((540 - 350, 1060 - 8, 540 + 350, 1060 + 383 + 8), 14, fill=(245, 246, 250, int(255 * a)))
        im.paste(th, (200, 1060), Image.new('L', (680, 383), int(255 * a))); alpha_text(im, (540, 1560 + 18 * math.sin(t * 6)), '↓ 続きは本編で', Fo(80), WHITE, a, sw=4)
        g = (t * 1.5) % 1.0; d.rounded_rectangle((540 - 350 - 30 * g, 1052 - 30 * g, 540 + 350 + 30 * g, 1451 + 30 * g), 20, outline=(255, 70, 60, int(255 * a * (1 - g))), width=6)
    alpha_text(im, (540, 820), '悪魔の指のあと・お祭り・900年前の記録', Fo(48), PALE, ap(t, END0 + 0.4), sw=3)
    return fin(im, None)
if __name__ == '__main__':
    if len(sys.argv) > 1:
        ts = [0.0, 2.0, S1 + 0.5, S1 + 2.5, S1B + 0.5, S1B + 4.0, S3 + 0.5, S3 + 4.5, END0 + 0.3, TH + 0.2, dur - 1.0, dur - 0.1]
        sh = Image.new('RGB', (6 * 360, 2 * 640))
        for i, tt in enumerate(ts): sh.paste(frame(tt).convert('RGB').resize((360, 640)), ((i % 6) * 360, (i // 6) * 640))
        sh.save(f'{G}/still/short.jpg', quality=85); print(dur); sys.exit()
    json.dump({'dur': dur, 'cues': CUES, 'S': [S1, S1B, S3, END0, TC, TH]}, open(f'{G}/s_meta.json', 'w'))
    p = R.writer(f'{G}/s_video.mp4', W, H)
    for i in range(int(round(dur * 30))): p.stdin.write(frame(i / 30).convert('RGB').tobytes())
    p.stdin.close(); p.wait(); print('short', dur)
