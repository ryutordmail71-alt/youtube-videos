"""縦型ショート（最初の1フレーム＝問いの文字＋主役の絵。問いに1つ答えてから本編へ）"""
import json, math, sys
from PIL import Image, ImageDraw, ImageFilter
import prnd as R
from prnd import Fo, Fb, Mi, PALE, GOLD, GREY, ICE, RED, ctext, ease, fade, kb, fog, vignette, alpha_text
import kdraw as K
import pcont as C
W, H = 1080, 1920; G = '/home/claude/knk'; D = json.load(open(f'{G}/dur.json')); CAPS = json.load(open(f'{G}/ph/caps.json'))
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
def drawn(t, fx=0.6, fh=300, dark=0.85, wig=1.0, hz=0.55, shim=8, blur=0):
    im = K.field(W, H, dark, hz); K.figure(im, W * fx, H * hz + 14, fh, t, 0.9, wig=wig)
    im = K.shimmer(im, H * hz - fh - 40, H * hz + 80, shim, t)
    return im.filter(ImageFilter.GaussianBlur(blur)) if blur else im
def frame(t):
    if t < S1:   # 最初の1フレームから：問いの文字＋くねくね（明るめ）
        im = drawn(t, 0.68, 360 + 30 * t, 1.0, 1.2)
        alpha_text(im, (540, 260), '田んぼの向こうで', Mi(84), WHITE, 1.0)
        alpha_text(im, (540, 400), '揺れる 白いもの', Mi(100), WHITE, 1.0)
        alpha_text(im, (540, 1350), '見てはいけない', Mi(120), RED, 1.0, sw=4)
        alpha_text(im, (540, 1510), '理由は？', Mi(130), WHITE, 1.0)
        return fin(im, t, 0.04, ILL)
    if t < S2:
        tw = at('v1', '風も', S1)
        if t < tw:
            im = kb('paddy_wide.jpg', W, H, (t - S1) / 3, bright=0.85, blue=0.15, z0=1.0, z1=1.08, cx0=0.75, cx1=0.78)
            im = K.shimmer(im, H * 0.4, H * 0.6, 4, t)
            alpha_text(im, (540, 380), '夏の 晴れた昼', Mi(110), WHITE, ap(t, S1)); return fin(im, t, 0.03, CAPS['paddy_wide.jpg'])
        im = drawn(t, 0.55, 420, 0.8, 1.5)
        alpha_text(im, (540, 300), '風もないのに', Mi(96), PALE, ap(t, tw)); alpha_text(im, (540, 1350), 'くねくね', Mi(170), WHITE, ap(t, at('v1', '踊る', S1)))
        return fin(im, t, 0.06, ILL)
    if t < S3:
        tb = at('v2', 'でも', S2)
        if t < tb:
            im = drawn(t, 0.6, 160, 0.8, 1.0)
            alpha_text(im, (540, 360), '遠くから 見るだけなら', Mi(80), PALE, ap(t, S2)); alpha_text(im, (540, 1350), '大丈夫', Mi(150), WHITE, ap(t, at('v2', '大丈夫', S2)))
            return fin(im, t, 0.06, ILL)
        u = fade((t - tb) / max(0.1, S3 - tb)); im = drawn(t, 0.6, 200 + 600 * u ** 1.4, 0.8 - 0.4 * u, 1.0 + 0.5 * u, 0.55 + 0.25 * u, 8 + 10 * u, 3 * u)
        alpha_text(im, (540, 300), 'それが何か', Mi(90), PALE, ap(t, at('v2', 'それが', S2)))
        alpha_text(im, (540, 440), 'わかってしまうと', Mi(90), PALE, ap(t, at('v2', 'わかって', S2)))
        alpha_text(im, (540, 1500), 'もう 元には', Mi(110), RED, ap(t, at('v2', 'もう', S2)), sw=4); alpha_text(im, (540, 1650), 'もどれない', Mi(130), RED, ap(t, at('v2', 'もどれない', S2)), sw=4)
        return fin(im, t, 0.1 + 0.2 * u, ILL)
    if t < END0:
        im = R.darkbg(W, H, (12, 14, 24)).copy()
        alpha_text(im, (540, 640), 'それが 言い伝えでの', Mi(80), PALE, ap(t, S3))
        alpha_text(im, (540, 860), '「見てはいけない」', Mi(110), RED, ap(t, at('v3', '見ては', S3)), sw=4)
        alpha_text(im, (540, 1060), '理由', Mi(150), WHITE, ap(t, at('v3', '理由', S3)))
        return fin(im, t, 0.25)
    im = kb('road.jpg', W, H, (t - END0) / 8, bright=0.8, blue=0.1, z0=1.0, z1=1.1, cx0=0.5, cx1=0.5)
    im = K.shimmer(im, H * 0.3, H * 0.75, 7, t)
    alpha_text(im, (540, 300), 'でも 本当にすごいのは', Mi(80), PALE, ap(t, TC)); alpha_text(im, (540, 450), '夏の地面の温度', Mi(110), WHITE, ap(t, at('vcta', '夏の', TC)))
    if t < TH:
        alpha_text(im, (540, 1450), '何℃？', Mi(200), (255, 140, 120), ap(t, at('vcta', '温度', TC) + 0.2))
    else:
        th = Image.open(f'{G}/knk_thumb.jpg').resize((680, 383)); a = ap(t, TH, 0.3); d = ImageDraw.Draw(im, 'RGBA')
        d.rectangle((0, 1080, W, 1720), fill=(0, 0, 0, int(160 * a)))
        d.rounded_rectangle((540 - 350, 1120 - 8, 540 + 350, 1120 + 383 + 8), 14, fill=(235, 238, 245, int(255 * a)))
        im.paste(th, (200, 1120)); alpha_text(im, (540, 1600), '↓ 続きは本編で', Mi(80), WHITE, a)
    return fin(im, t, 0.05, CAPS['road.jpg'])
if __name__ == '__main__':
    if len(sys.argv) > 1:
        ts = [0.0, 1.5, S1 + 1, S1 + 4, S2 + 1.5, S2 + 6, S3 + 1, END0 + 1, TC + 3.5, TH + 1, dur - 0.1, S2 + 7.5]
        sh = Image.new('RGB', (6 * 360, 2 * 640))
        for i, tt in enumerate(ts): sh.paste(frame(tt).convert('RGB').resize((360, 640)), ((i % 6) * 360, (i // 6) * 640))
        sh.save(f'{G}/still/short.jpg', quality=85); print(dur); sys.exit()
    json.dump({'dur': dur, 'cues': CUES, 'S': [S1, S2, S3, END0, TC, TH]}, open(f'{G}/s_meta.json', 'w'))
    p = R.writer(f'{G}/s_video.mp4', W, H)
    for i in range(int(round(dur * 30))): p.stdin.write(frame(i / 30).convert('RGB').tobytes())
    p.stdin.close(); p.wait(); print('short', dur)
