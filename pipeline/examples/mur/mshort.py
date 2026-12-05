"""縦型ショート：月の裏側は、ずっと真っ暗？→いいえ、新月の夜は真昼→2015年NASAのカメラ→本当にすごいのは直径2500kmの穴（本編で）"""
import json, math, sys
import numpy as np
from PIL import Image, ImageDraw
import prnd as R
R.PH = '/home/claude/moon/ph'
from prnd import Fo, Fb, BE, PALE, GREY, ICE, ease, fade, kb, vignette, alpha_text
import mscn as M
import pcont as C
W, H = 1080, 1920; G = '/home/claude/moon'; D = json.load(open(f'{G}/dur.json'))
TEAL, RED2, BLUE, SUN = M.TEAL, M.RED2, M.BLUE, M.SUN; WHITE = (255, 255, 255); ACC = (255, 70, 60)
M.W, M.H = W, H
def at(key, sub, t0): s = C.NAR[key]; return t0 + D[key] * s.index(sub) / len(s)
S1 = 0.1 + D['vhook'] + 0.8; S1B = S1 + D['v1'] + 1.6; S3 = S1B + D['v1b'] + 2.6; END0 = S3 + D['v3'] + 2.2
TC = END0 + 0.1; TH = TC + D['vcta'] + 0.2; dur = TH + 2.8
CUES = [(0.1, 'vhook'), (S1, 'v1'), (S1B, 'v1b'), (S3, 'v3'), (TC, 'vcta')]
def ap(t, t0, d=0.35): return ease((t - t0) / d)
def fin(im, cap):
    vignette(im, 0.5); d = ImageDraw.Draw(im, 'RGBA')
    if cap: d.text((W - 20, 30), '写真：' + M.CAPS[cap], font=Fb(22), fill=(225, 228, 235), anchor='ra', stroke_width=2, stroke_fill=(0, 0, 0))
    d.text((W / 2, H - 52), '※言い伝え・うわさをもとにした紹介です（数字はNASAの公開情報）', font=Fb(24), fill=(215, 218, 225), anchor='ms', stroke_width=2, stroke_fill=(0, 0, 0))
    d.text((W / 2, H - 18), '実在の場所の立ち入り禁止区域には入らないでください', font=Fb(24), fill=(215, 218, 225), anchor='ms', stroke_width=2, stroke_fill=(0, 0, 0)); return im
def stars(): return M.stars(W, H, 9)
def frame(t):
    if t < S1:
        im = stars(); M.put_disc(im, 'far', 540, 1180 - 20 * t, 860 + 30 * t)
        alpha_text(im, (540, 250), '月の裏側は', Fo(120), WHITE, 1.0, sw=6); alpha_text(im, (540, 450), 'ずっと 真っ暗？', Fo(120), ACC, 1.0, sw=6)
        return fin(im, 'far')
    if t < S1B:
        im = stars(); d = ImageDraw.Draw(im, 'RGBA'); a = ap(t, S1)
        alpha_text(im, (540, 200), '答えは', Fo(90), WHITE, a, sw=5); alpha_text(im, (540, 390), 'いいえ', Fo(200), TEAL, ap(t, S1 + 0.3), sw=7)
        tb = at('v1', '新月', S1); b = ap(t, min(tb - 0.3, S1 + 0.7))
        if b > 0:
            sx, sy = 540, 760; R.glow(im, sx, sy, 200, (255, 220, 150), 160 * b); d = ImageDraw.Draw(im, 'RGBA')
            d.ellipse((sx - 90, sy - 90, sx + 90, sy + 90), fill=SUN + (int(255 * b),)); alpha_text(im, (sx + 180, sy), '太陽', Fo(50), WHITE, b, anchor='lm', sw=3)
            for k in range(4):
                for j in range(3):
                    yy = 880 + ((t * 120 + j * 70 + k * 20) % 200); d.line((440 + k * 66, yy, 440 + k * 66, min(1080, yy + 40)), fill=(255, 230, 180, int(170 * b)), width=5)
            M.mini_moon(im, 540, 1220, 130, sun_dir=math.pi / 2, a=b)
            M.earth(im, 540, 1530, 85, b)
            c = ap(t, tb); alpha_text(im, (540, 1045), '裏側＝真昼', Fo(64), SUN, c, sw=4); alpha_text(im, (800, 1400), '表側＝夜', Fo(54), BLUE, ap(t, tb + 1.2), sw=3)
            if t > tb + 2.8:
                e = ap(t, tb + 2.8); dd = ImageDraw.Draw(im, 'RGBA'); dd.rounded_rectangle((90, 1700, 990, 1820), 24, fill=(6, 10, 20, int(220 * e)), outline=TEAL + (int(255 * e),), width=4)
                alpha_text(im, (540, 1760), '見えないだけで 暗くない', Fo(62), WHITE, e, sw=0)
            if t > tb + 3.8: alpha_text(im, (260, 1530), '新月の日', Fo(56), PALE, ap(t, tb + 3.8), sw=3)
        return fin(im, None)
    if t < S3:
        im = kb('dscovr.jpg', W, H, (t - S1B) / 7, z0=1.1, z1=1.3, cx0=0.4, cy0=0.62, cx1=0.38, cy1=0.62, bright=0.95, blue=0.0, sat=1.0).copy()
        d = ImageDraw.Draw(im, 'RGBA'); d.rectangle((0, 0, W, 560), fill=(0, 0, 0, 150))
        alpha_text(im, (540, 170), '2015年 NASAのカメラ', Fo(84), WHITE, ap(t, S1B), sw=5)
        alpha_text(im, (540, 330), '日の当たる 裏側', Fo(110), SUN, ap(t, at('v1b', '日の', S1B)), sw=6)
        alpha_text(im, (540, 470), '（地球の前を横切る月）', Fo(52), PALE, ap(t, S1B + 1.2), sw=3)
        return fin(im, 'dscovr')
    if t < END0:
        im = stars(); u = (t - S3) / max(1, END0 - S3); size = 900 + 200 * u; cx, cy = 540, 1250
        M.put_disc(im, 'far', cx, cy, size); d = ImageDraw.Draw(im, 'RGBA')
        a = ap(t, at('v3', '直径', S3)); rr = size * 0.29; ey = cy + size * 0.30
        d.ellipse((cx - rr, ey - rr * 0.62, cx + rr, ey + rr * 0.62), outline=ACC + (int(255 * a),), width=12)
        alpha_text(im, (540, 230), '本当にすごいのは', Fo(90), WHITE, ap(t, S3), sw=5)
        alpha_text(im, (540, 420), '直径 2500km', Fo(150), ACC, a, sw=7); alpha_text(im, (540, 590), 'の 巨大な穴', Fo(110), WHITE, ap(t, at('v3', '巨大', S3)), sw=6)
        return fin(im, 'far')
    im = M.stars(W, H, 9); im = R.vignette(im, 0.6)
    alpha_text(im, (540, 480), '日本が入る大きさ？', Fo(100), WHITE, ap(t, END0), sw=5); alpha_text(im, (540, 650), '続きは本編で', Fo(130), ACC, ap(t, END0 + 0.15), sw=6)
    th = Image.open(f'{G}/moon_thumb.jpg').resize((680, 383)); a = ap(t, END0 + 0.8, 0.3) if t > END0 + 0.8 else 0; d = ImageDraw.Draw(im, 'RGBA')
    if a > 0:
        d.rectangle((0, 1000, W, 1680), fill=(0, 0, 0, int(160 * a)))
        d.rounded_rectangle((540 - 350, 1060 - 8, 540 + 350, 1060 + 383 + 8), 14, fill=(245, 246, 250, int(255 * a)))
        im.paste(th, (200, 1060), Image.new('L', (680, 383), int(255 * a))); alpha_text(im, (540, 1560 + 18 * math.sin(t * 6)), '↓ 続きは本編で', Fo(80), WHITE, a, sw=4)
        g = (t * 1.5) % 1.0; d.rounded_rectangle((540 - 350 - 30 * g, 1052 - 30 * g, 540 + 350 + 30 * g, 1451 + 30 * g), 20, outline=(255, 70, 60, int(255 * a * (1 - g))), width=6)
    return fin(im, None)
if __name__ == '__main__':
    if len(sys.argv) > 1:
        ts = [0.0, 2.0, S1 + 0.8, S1 + 4.0, S1 + 7.0, S1B + 1.0, S1B + 4.5, S3 + 1, S3 + 5.0, END0 + 0.5, TH + 0.2, dur - 0.1]
        sh = Image.new('RGB', (6 * 360, 2 * 640))
        for i, tt in enumerate(ts): sh.paste(frame(tt).convert('RGB').resize((360, 640)), ((i % 6) * 360, (i // 6) * 640))
        sh.save(f'{G}/still/short.jpg', quality=85); print(dur); sys.exit()
    json.dump({'dur': dur, 'cues': CUES, 'S': [S1, S1B, S3, END0, TC, TH]}, open(f'{G}/s_meta.json', 'w'))
    p = R.writer(f'{G}/s_video.mp4', W, H)
    for i in range(int(round(dur * 30))): p.stdin.write(frame(i / 30).convert('RGB').tobytes())
    p.stdin.close(); p.wait(); print('short', dur)
