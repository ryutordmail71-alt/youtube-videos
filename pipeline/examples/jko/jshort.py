"""縦型ショート（最初の1フレーム＝問いの文字＋主役の絵。問いに1つ答えてから本編へ）"""
import json, math, sys
from PIL import Image, ImageDraw, ImageFilter, ImageEnhance
import prnd as R
from prnd import Fo, Fb, Mi, PALE, GOLD, GREY, ICE, RED, ctext, ease, fade, kb, fog, vignette, alpha_text
import jdraw as J
import pcont as C
W, H = 1080, 1920; G = '/home/claude/jko'; D = json.load(open(f'{G}/dur.json')); CAPS = json.load(open(f'{G}/ph/caps.json'))
WHITE = (245, 246, 250); ILL = '絵：うわさの姿のイメージ'
def at(key, sub, t0): s = C.NAR[key]; return t0 + D[key] * s.index(sub) / len(s)
S1 = D['vhook'] + 0.45; S2 = S1 + D['v1'] + 0.5; S3 = S2 + D['v2'] + 0.5; END0 = S3 + D['v3'] + 0.5
TC = END0 + 0.1; TH = TC + D['vcta'] + 0.3; dur = TH + 2.5
CUES = [(0.1, 'vhook'), (S1, 'v1'), (S2, 'v2'), (S3, 'v3'), (TC, 'vcta')]
def ap(t, t0, d=0.4): return ease((t - t0) / d)
def cap(im, s): ImageDraw.Draw(im).text((W - 24, 40), s, font=Fb(24), fill=(225, 228, 235), anchor='rm', stroke_width=2, stroke_fill=(0, 0, 0))
def fin(im, t, k=0.2, caption=None):
    fog(im, t, k); vignette(im, 0.7); d = ImageDraw.Draw(im, 'RGBA')
    if caption: cap(im, caption)
    R.note(d, W, H, 26); return im
def ph(name, t, u, bright=0.7, **kw): return kb(name, W, H, u, bright=bright, **kw).copy()
def corr(t, u, x=560, h=560, a=1.0, bright=0.62, phone=False):
    im = ph('passage1.jpg', t, u, bright, blue=0.35, z0=1.0, z1=1.08, cx0=0.25, cx1=0.25)
    if a > 0: J.oji(im, x, 1450, h, t, a, phone=phone)
    return im
def frame(t):
    if t < S1:   # 最初の1フレームから：問いの文字＋男の姿
        im = corr(t, t / 6, 560, 600 + 25 * t, 1.0, 0.72)
        alpha_text(im, (540, 250), '気づくと', Mi(84), PALE, 1.0)
        alpha_text(im, (540, 390), 'だれもいない街', Mi(120), WHITE, 1.0)
        alpha_text(im, (540, 1560), '作業着の男は', Mi(100), WHITE, 1.0)
        alpha_text(im, (540, 1720), '何者？', Mi(170), RED, 1.0, sw=5)
        return fin(im, t, 0.05, ILL)
    if t < S2:
        tc = at('v1', '車も', S1); ta = at('v1', '明かり', S1)
        if t < tc:
            a = ph('esc.jpg', t, (t - S1) / 4, 0.8, blue=0.15, z0=1.0, z1=1.06)
            b = ph('passage1.jpg', t, (t - S1) / 4, 0.6, blue=0.35, cx0=0.25, cx1=0.25)
            im = Image.blend(a.convert('RGB'), b.convert('RGB'), ap(t, at('v1', '音が', S1), 1.0))
            alpha_text(im, (540, 380), 'いつもの道で', Mi(90), PALE, ap(t, S1))
            alpha_text(im, (540, 1400), 'ふと 音が消える', Mi(100), WHITE, ap(t, at('v1', 'ふと', S1)))
            return fin(im, t, 0.05, CAPS['esc.jpg'] if t < at('v1', '音が', S1) + 0.5 else CAPS['passage1.jpg'])
        if t < ta:
            im = ph('sakurada.jpg', t, (t - tc) / 3, 0.65, blue=0.35, z0=2.6, z1=2.75, cx0=0.35, cx1=0.4, cy0=1.0, cy1=1.0)
            alpha_text(im, (540, 420), '車も', Mi(140), WHITE, ap(t, tc)); alpha_text(im, (540, 620), '人も', Mi(140), WHITE, ap(t, at('v1', '人も', S1)))
            alpha_text(im, (540, 1400), 'いない', Mi(190), RED, ap(t, at('v1', 'いない', S1)), sw=5)
            return fin(im, t, 0.06, CAPS['sakurada.jpg'])
        im = ph('maru_night.jpg', t, (t - ta) / 3, 0.85, blue=0.2, z0=1.0, z1=1.06, cx0=0.45, cx1=0.5)
        alpha_text(im, (540, 420), '明かりは', Mi(110), PALE, ap(t, ta)); alpha_text(im, (540, 580), 'ついているのに', Mi(110), WHITE, ap(t, at('v1', 'ついて', S1)))
        return fin(im, t, 0.05, CAPS['maru_night.jpg'])
    if t < S3:
        u = fade((t - S2) / max(0.1, S3 - S2)); im = corr(t, 0.3 + u * 0.3, 560, 700 + 300 * u, 1.0, 0.55)
        alpha_text(im, (540, 300), 'そこへ', Mi(80), PALE, ap(t, S2)); alpha_text(im, (540, 440), '作業着の男', Mi(120), WHITE, ap(t, at('v2', '作業着', S2)))
        a = ap(t, at('v2', '「お前', S2))
        if a > 0:
            d = ImageDraw.Draw(im, 'RGBA'); d.rectangle((0, 1480, W, 1800), fill=(0, 0, 0, int(160 * a)))
            alpha_text(im, (540, 1570), '「お前、なんで', Mi(100), WHITE, a, sw=3); alpha_text(im, (540, 1710), 'ここにいるんだ」', Mi(100), WHITE, a, sw=3)
        return fin(im, t, 0.12, ILL)
    if t < END0:
        tm = at('v3', '迷いこんだ', S3); k = ap(t, at('v3', '元の世界', S3), 0.8)
        a = corr(t, 0.6, 560, 1000, 1.0 - k, 0.45); b = ph('esc.jpg', t, (t - S3) / 5, 0.8, blue=0.1, z0=1.0, z1=1.08)
        im = Image.blend(a.convert('RGB'), b.convert('RGB'), k * 0.7)
        d = ImageDraw.Draw(im, 'RGBA'); d.rectangle((0, 250, W, 1000), fill=(0, 0, 0, 120))
        alpha_text(im, (540, 340), '言い伝えでは その正体は', Mi(66), PALE, ap(t, S3))
        alpha_text(im, (540, 500), '迷いこんだ人を', Mi(90), WHITE, ap(t, tm)); alpha_text(im, (540, 640), '元の世界へ帰す', Mi(90), WHITE, ap(t, at('v3', '元の世界', S3)))
        alpha_text(im, (540, 850), '「案内人」', Mi(170), GOLD, ap(t, at('v3', '案内人', S3)), sw=4)
        return fin(im, t, 0.08, CAPS['esc.jpg'] if k > 0.5 else ILL)
    im = ph('maru_night.jpg', t, (t - END0) / 8, 0.7, blue=0.3, z0=1.05, z1=1.15, cx0=0.4, cx1=0.5)
    alpha_text(im, (540, 300), 'でも 本当にすごいのは', Mi(80), PALE, ap(t, TC)); alpha_text(im, (540, 450), '夜の東京で', Mi(110), WHITE, ap(t, at('vcta', '夜の', TC)))
    alpha_text(im, (540, 590), '人が消える数字', Mi(110), WHITE, ap(t, at('vcta', '人が', TC)))
    if t < TH:
        alpha_text(im, (540, 1400), '夜は昼の', Mi(110), PALE, ap(t, at('vcta', '数字', TC)))
        alpha_text(im, (540, 1580), '何分の1？', Mi(170), (150, 190, 255), ap(t, at('vcta', '数字', TC) + 0.3), sw=4)
    else:
        th = Image.open(f'{G}/jko_thumb.jpg').resize((680, 383)); a = ap(t, TH, 0.3); d = ImageDraw.Draw(im, 'RGBA')
        d.rectangle((0, 1080, W, 1720), fill=(0, 0, 0, int(160 * a)))
        d.rounded_rectangle((540 - 350, 1120 - 8, 540 + 350, 1120 + 383 + 8), 14, fill=(235, 238, 245, int(255 * a)))
        im.paste(th, (200, 1120)); alpha_text(im, (540, 1600), '↓ 続きは本編で', Mi(80), WHITE, a)
    return fin(im, t, 0.05, CAPS['maru_night.jpg'])
if __name__ == '__main__':
    if len(sys.argv) > 1:
        ts = [0.0, 1.5, S1 + 1, S1 + 4, S1 + 6.5, S2 + 1.5, S2 + 3.5, S3 + 1, END0 - 0.5, TC + 3.5, TH + 1, dur - 0.1]
        sh = Image.new('RGB', (6 * 360, 2 * 640))
        for i, tt in enumerate(ts): sh.paste(frame(tt).convert('RGB').resize((360, 640)), ((i % 6) * 360, (i // 6) * 640))
        sh.save(f'{G}/still/short.jpg', quality=85); print(dur); sys.exit()
    json.dump({'dur': dur, 'cues': CUES, 'S': [S1, S2, S3, END0, TC, TH]}, open(f'{G}/s_meta.json', 'w'))
    p = R.writer(f'{G}/s_video.mp4', W, H)
    for i in range(int(round(dur * 30))): p.stdin.write(frame(i / 30).convert('RGB').tobytes())
    p.stdin.close(); p.wait(); print('short', dur)
