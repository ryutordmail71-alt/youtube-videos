"""縦型ショート：地球に土星の輪、本当に怖いのは何？→冬、太陽が輪の後ろに→東京47日間 日差し半分以下→沖縄の数字は本編で"""
import json, math, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
import prnd as R
from prnd import Fo, Fb, PALE, ICE, ease, fade, kb, vignette, alpha_text
import sscn as M
import pcont as C
W, H = 1080, 1920; G = '/home/claude/sat'; D = json.load(open(f'{G}/dur.json'))
RED2, ORG, BLUE, TEAL, SAND = M.RED2, M.ORG, M.BLUE, M.TEAL, M.SAND; WHITE = (255, 255, 255)
def at(key, sub, t0): s = C.NAR[key]; return t0 + D[key] * s.index(sub) / len(s)
S1 = 0.1 + D['vhook'] + 1.1; S2 = S1 + D['v1'] + 1.0; S3 = S2 + D['v2'] + 1.0; END0 = S3 + D['v3'] + 1.5
TC = END0 + 0.1; TH = TC + D['vcta'] + 0.2; dur = TH + 2.6
CUES = [(0.1, 'vhook'), (S1, 'v1'), (S2, 'v2'), (S3, 'v3'), (TC, 'vcta')]
def ap(t, t0, d=0.35): return ease((t - t0) / d)
def fin(im, cap=None):
    vignette(im, 0.4); d = ImageDraw.Draw(im, 'RGBA')
    if cap: d.text((W - 20, 30), cap, font=Fb(20), fill=(225, 228, 235), anchor='ra', stroke_width=2, stroke_fill=(0, 0, 0))
    d.text((W / 2, H - 52), '※実データをもとにした、単純化した空想のシミュレーションです', font=Fb(24), fill=(215, 218, 225), anchor='ms', stroke_width=2, stroke_fill=(0, 0, 0))
    d.text((W / 2, H - 18), '土星の輪（NASA）を地球の大きさに合わせた計算・目安', font=Fb(24), fill=(215, 218, 225), anchor='ms', stroke_width=2, stroke_fill=(0, 0, 0)); return im
_NV = None
def night_v():
    global _NV
    if _NV is None: _NV = Image.open(f'{G}/sat_cover.jpg').convert('RGB')
    return _NV
def night_bg(u, z0=1.0, z1=1.08):
    src = Image.open(f'{G}/ph/c_night.jpg').convert('RGB')
    return src
_SRC = {}
def vcrop(u, z=1.0):
    """横の夜景（輪つき）から縦長を切り出してゆっくり寄る"""
    if 'n' not in _SRC:
        import ringsky
        _SRC['n'] = ringsky.tokyo_night(2400, 1600, sun=(-22.5, 97.0), yh=1150, ppd=12.0)
    s = _SRC['n']; zz = z + 0.06 * u; bw = s.height * 9 / 16 / zz; bh = s.height / zz
    x0 = s.width / 2 - bw / 2; y0 = (s.height - bh) * 0.4
    return s.resize((W, H), Image.BILINEAR, box=(x0, y0, x0 + bw, y0 + bh))
def panel(fn, key, tt):
    """本編の場面（横）を縦の中に置く"""
    k = [p for p in M.plan()[0] if p[0] == key][0]
    im = fn(tt, k[4], 0.0, k[2]).convert('RGB').crop((180, 40, 1740, 1040)).resize((1080, 692), Image.LANCZOS); return im
def frame(t):
    if t < S1:
        im = vcrop(t / S1)
        d = ImageDraw.Draw(im, 'RGBA'); d.rectangle((0, 0, W, 640), fill=(0, 0, 0, 120))
        alpha_text(im, (540, 200), '地球に 土星の輪', Fo(112), WHITE, 1.0, sw=6)
        alpha_text(im, (540, 380), '本当に怖いのは', Fo(104), WHITE, 1.0, sw=6)
        alpha_text(im, (540, 540), '何？', Fo(150), RED2, 1.0, sw=7)
        return fin(im, M.cap('nt3.jpg'))
    if t < S2:
        im = vcrop(0.5 + (t - S1) / 8)
        d = ImageDraw.Draw(im, 'RGBA'); d.rectangle((0, 0, W, 520), fill=(0, 0, 0, 120))
        alpha_text(im, (540, 170), '輪の高さ 地上1,500〜8,100km', Fo(62), SAND, ap(t, S1), sw=4)
        alpha_text(im, (540, 330), '東京からは 南の空に', Fo(80), WHITE, ap(t, at('v1', '東京', S1)), sw=5)
        alpha_text(im, (540, 450), '大きなアーチ', Fo(96), ORG, ap(t, at('v1', '大きな', S1)), sw=5)
        return fin(im, M.cap('nt3.jpg'))
    if t < S3:
        im = R.darkbg(W, H, (8, 14, 30)).copy().convert('RGB')
        tw = at('why', '冬', M.ORDER[11][2]); te = D['why']
        tt = tw + (te - tw) * min(1, (t - S2) / (S3 - S2 - 0.3))
        im.paste(panel(M.s_why, 'why', tt), (0, 700))
        alpha_text(im, (540, 260), 'でも冬', Fo(110), WHITE, ap(t, S2), sw=6)
        alpha_text(im, (540, 440), '低い太陽が 輪の後ろに', Fo(84), RED2, ap(t, at('v2', '低い', S2)), sw=5)
        return fin(im)
    if t < END0:
        im = R.darkbg(W, H, (8, 14, 30)).copy().convert('RGB')
        k = M.ORDER[12]; tt = M.at('tkwinter', '計算', k[2]) + 1.0 + (t - S3) / (END0 - S3) * (D['tkwinter'] - 1)
        im.paste(panel(M.s_tkwinter, 'tkwinter', tt), (0, 760))
        alpha_text(im, (540, 230), '答え：東京は', Fo(90), WHITE, ap(t, S3), sw=5)
        alpha_text(im, (540, 410), '47日間', Fo(170), RED2, ap(t, at('v3', '四十七', S3)), sw=7)
        alpha_text(im, (540, 600), '日差しが 半分以下', Fo(90), ORG, ap(t, at('v3', '日差し', S3)), sw=5)
        alpha_text(im, (540, 1620), '12月はじめは ふだんの約3割', Fo(66), WHITE, ap(t, END0 - 2.2), sw=4)
        return fin(im)
    im = vcrop(1.0, 1.1); im = Image.blend(im, Image.new('RGB', im.size, (0, 0, 0)), 0.6)
    alpha_text(im, (540, 380), 'でも 本当にすごいのは', Fo(84), WHITE, ap(t, END0), sw=5)
    alpha_text(im, (540, 560), '沖縄の数字', Fo(140), RED2, ap(t, END0 + 0.3), sw=7)
    alpha_text(im, (540, 760), '続きは本編で', Fo(100), WHITE, ap(t, at('vcta', '続き', TC)), sw=5)
    th = Image.open(f'{G}/sat_thumb.jpg').resize((680, 383)); a = ap(t, TH - 0.3, 0.3) if t > TH - 0.3 else 0; d = ImageDraw.Draw(im, 'RGBA')
    if a > 0:
        d.rectangle((0, 1000, W, 1680), fill=(0, 0, 0, int(160 * a)))
        d.rounded_rectangle((540 - 350, 1060 - 8, 540 + 350, 1060 + 383 + 8), 14, fill=(245, 246, 250, int(255 * a)))
        im.paste(th, (200, 1060), Image.new('L', (680, 383), int(255 * a))); alpha_text(im, (540, 1560 + 18 * math.sin(t * 6)), '↓ 続きは本編で', Fo(80), WHITE, a, sw=4)
        g = (t * 1.5) % 1.0; d.rounded_rectangle((540 - 350 - 30 * g, 1052 - 30 * g, 540 + 350 + 30 * g, 1451 + 30 * g), 20, outline=(255, 70, 60, int(255 * a * (1 - g))), width=6)
    return fin(im)
if __name__ == '__main__':
    if len(sys.argv) > 1:
        ts = [0.0, 2.5, S1 + 0.8, S1 + 4.0, S2 + 0.5, S2 + 3.0, S3 + 1, S3 + 3.5, END0 + 0.5, TH + 0.2, dur - 1, dur - 0.1]
        sh = Image.new('RGB', (6 * 360, 2 * 640))
        for i, tt in enumerate(ts): sh.paste(frame(tt).convert('RGB').resize((360, 640)), ((i % 6) * 360, (i // 6) * 640))
        sh.save(f'{G}/still/short.jpg', quality=85); print(dur); sys.exit()
    json.dump({'dur': dur, 'cues': CUES, 'S': [S1, S2, S3, END0, TC, TH]}, open(f'{G}/s_meta.json', 'w'))
    p = R.writer(f'{G}/s_video.mp4', W, H)
    for i in range(int(round(dur * 30))): p.stdin.write(frame(i / 30).convert('RGB').tobytes())
    p.stdin.close(); p.wait(); print('short', dur)
