"""縦型ショート：平らな地球は何秒で丸くなる？→約4300秒→秒速10km近く→本当に怖いのは熱（隕石の3億倍）→本編で"""
import json, math, sys
import numpy as np
from PIL import Image, ImageDraw
import prnd as R
from prnd import Fo, Fb, PALE, GREY, ease, fade, kb, vignette, alpha_text
import ddraw as S
import cscn as M
import pcont as C
W, H = 1080, 1920; G = '/home/claude/flt'; D = json.load(open(f'{G}/dur.json'))
RED2, ORG, BLUE, WHITE = M.RED2, M.ORG, M.BLUE, (255, 255, 255)
def at(key, sub, t0): s = C.NAR[key]; return t0 + D[key] * s.index(sub) / len(s)
S1 = 0.1 + D['vhook'] + 1.6; S1B = S1 + D['v1'] + 1.2; S3 = S1B + D['v1b'] + 1.3; END0 = S3 + D['v3'] + 1.8
TC = END0 + 0.1; TH = TC + D['vcta'] + 0.2; dur = TH + 2.8
CUES = [(0.1, 'vhook'), (S1, 'v1'), (S1B, 'v1b'), (S3, 'v3'), (TC, 'vcta')]
def ap(t, t0, d=0.35): return ease((t - t0) / d)
_SKY = None
def sky():
    global _SKY
    if _SKY is None:
        rng = np.random.default_rng(5); im = R.darkbg(W, H, (10, 14, 30)).copy().convert('RGB'); d = ImageDraw.Draw(im)
        for _ in range(450):
            x, y = rng.random() * W, rng.random() * H; r = rng.random() ** 3 * 2.2 + 0.4; c = int(120 + 135 * rng.random()); d.ellipse((x - r, y - r, x + r, y + r), fill=(c, c, min(255, c + 20)))
        _SKY = im
    return _SKY.copy()
def fin(im, cap=None):
    vignette(im, 0.5); d = ImageDraw.Draw(im, 'RGBA')
    if cap: d.text((W - 20, 30), cap, font=Fb(20), fill=(225, 228, 235), anchor='ra', stroke_width=2, stroke_fill=(0, 0, 0))
    d.text((W / 2, H - 52), '※実データをもとにした、単純化した空想のシミュレーションです', font=Fb(24), fill=(215, 218, 225), anchor='ms', stroke_width=2, stroke_fill=(0, 0, 0))
    d.text((W / 2, H - 18), '地球と同じ重さ・量の円盤（直径4万km）で計算。数字は目安', font=Fb(24), fill=(215, 218, 225), anchor='ms', stroke_width=2, stroke_fill=(0, 0, 0)); return im
def frame(t):
    if t < S1:
        im = sky(); S.disk(im, 540, 1150, 500 + 10 * t, 0.42, 40, t * 8)
        alpha_text(im, (540, 260), '平らな地球は', Fo(110), WHITE, 1.0, sw=6); alpha_text(im, (540, 450), '何秒で', Fo(170), RED2, 1.0, sw=7)
        alpha_text(im, (540, 640), '丸くなる？', Fo(150), WHITE, 1.0, sw=7)
        if t > 1.5: alpha_text(im, (540, 1560), '地球と同じ重さ・直径4万km', Fo(54), PALE, ap(t, 1.5), sw=3)
        return fin(im)
    if t < S3:
        im = sky()
        ts = 4300 * ease((t - S1 + 0.3) / (D['v1'] * 0.8)) if t < S1B else 2600 + 1650 * fade((t - S1B) / (S3 - S1B))
        if t >= S1B: ts = min(ts, 4250)
        M.particles(im, min(ts, 4250), 540, 1180, 500, 0.45, 20 + t * 9, size=6)
        M.clock(im, ts if t < S1B else 4300, 1.0, 540, 330)
        if t < S1B:
            alpha_text(im, (540, 640), '答え', Fo(80), WHITE, ap(t, S1), sw=4)
            alpha_text(im, (540, 1530), '約4,300秒', Fo(150), RED2, ap(t, at('v1', '四千', S1)), sw=7)
            alpha_text(im, (540, 1700), '＝ 1時間と少し', Fo(80), WHITE, ap(t, at('v1', 'たった', S1)), sw=4)
        else:
            alpha_text(im, (540, 1530), 'ふちの岩が', Fo(80), WHITE, ap(t, S1B), sw=4)
            alpha_text(im, (540, 1680), '秒速10km近く', Fo(120), ORG, ap(t, at('v1b', '秒速', S1B)), sw=6)
            alpha_text(im, (540, 640), '新幹線の 約100倍', Fo(80), WHITE, ap(t, at('v1b', '新幹線', S1B)), sw=4)
        return fin(im)
    if t < END0:
        im = sky(); M.earthball(im, 540, 1050, int(300 + 22 * (t - S3)), 1.0, ease((t - S3) / 1.2), t)
        alpha_text(im, (540, 260), 'でも 本当に怖いのは', Fo(90), WHITE, ap(t, S3), sw=5)
        alpha_text(im, (540, 440), 'そのとき出る熱', Fo(120), RED2, ap(t, at('v3', 'そのとき', S3)), sw=6)
        alpha_text(im, (540, 1550), '恐竜の隕石の', Fo(80), WHITE, ap(t, at('v3', '恐竜', S3)), sw=4)
        alpha_text(im, (540, 1700), '約3億倍', Fo(150), RED2, ap(t, at('v3', '三億', S3)), sw=7)
        return fin(im, M.cap('earth.jpg'))
    im = sky(); M.earthball(im, 540, 820, 260, 0.6, 1.0, t)
    alpha_text(im, (540, 300), '地球は どうなる？', Fo(110), WHITE, ap(t, END0), sw=5); alpha_text(im, (540, 480), '続きは本編で', Fo(120), RED2, ap(t, END0 + 0.15), sw=6)
    th = Image.open(f'{G}/flt_thumb.jpg').resize((680, 383)); a = ap(t, TH - 0.3, 0.3) if t > TH - 0.3 else 0; d = ImageDraw.Draw(im, 'RGBA')
    if a > 0:
        d.rectangle((0, 1000, W, 1680), fill=(0, 0, 0, int(160 * a)))
        d.rounded_rectangle((540 - 350, 1060 - 8, 540 + 350, 1060 + 383 + 8), 14, fill=(245, 246, 250, int(255 * a)))
        im.paste(th, (200, 1060), Image.new('L', (680, 383), int(255 * a))); alpha_text(im, (540, 1560 + 18 * math.sin(t * 6)), '↓ 続きは本編で', Fo(80), WHITE, a, sw=4)
        g = (t * 1.5) % 1.0; d.rounded_rectangle((540 - 350 - 30 * g, 1052 - 30 * g, 540 + 350 + 30 * g, 1451 + 30 * g), 20, outline=(255, 70, 60, int(255 * a * (1 - g))), width=6)
    return fin(im, M.cap('earth.jpg'))
if __name__ == '__main__':
    if len(sys.argv) > 1:
        ts = [0.0, 2.0, S1 + 0.8, S1 + 3.0, S1B + 0.5, S1B + 3.0, S3 + 1, S3 + 4.0, END0 + 0.5, TH + 0.2, dur - 0.1, dur - 1]
        sh = Image.new('RGB', (6 * 360, 2 * 640))
        for i, tt in enumerate(ts): sh.paste(frame(tt).convert('RGB').resize((360, 640)), ((i % 6) * 360, (i // 6) * 640))
        sh.save(f'{G}/still/short.jpg', quality=85); print(dur); sys.exit()
    json.dump({'dur': dur, 'cues': CUES, 'S': [S1, S1B, S3, END0, TC, TH]}, open(f'{G}/s_meta.json', 'w'))
    p = R.writer(f'{G}/s_video.mp4', W, H)
    for i in range(int(round(dur * 30))): p.stdin.write(frame(i / 30).convert('RGB').tobytes())
    p.stdin.close(); p.wait(); print('short', dur)
