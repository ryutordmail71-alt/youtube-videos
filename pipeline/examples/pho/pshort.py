"""縦型ショート（15時枠：E1-B＝最初の1秒に衝撃の数字）"""
import json, math, sys
import numpy as np
from PIL import Image, ImageDraw
import prnd as R
from prnd import Fo, Fb, Mi, BE, PALE, GOLD, GREY, CYAN, ICE, RED, ctext, ease, fade, kb, vignette, alpha_text
import pdraw as P
from pdraw import GREEN
import pcont as C
W, H = 1080, 1920; G = '/home/claude/pho'; D = json.load(open(f'{G}/dur.json'))
DAY = 12.7e6 / 4184; BODY = 0.9
def at(key, sub, t0): s = C.NAR[key]; return t0 + D[key] * s.index(sub) / len(s)
S1 = D['vhook'] + 0.5; S2 = S1 + D['v1'] + 0.5; S3 = S2 + D['v2'] + 0.5; END0 = S3 + D['v3'] + 0.6
TC = END0 + 0.1; TH = TC + D['vcta'] + 0.3; dur = TH + 2.5
CUES = [(0.2, 'vhook'), (S1, 'v1'), (S2, 'v2'), (S3, 'v3'), (TC, 'vcta')]
def ap(t, t0, d=0.4): return ease((t - t0) / d)
def cap(im, s): ImageDraw.Draw(im).text((W - 24, 40), s, font=Fb(24), fill=(225, 228, 235), anchor='rm', stroke_width=2, stroke_fill=(0, 0, 0))
def fin(im, caption=None):
    vignette(im, 0.5); d = ImageDraw.Draw(im, 'RGBA')
    if caption: cap(im, caption)
    R.note(d, W, H, 26); return im
def sim(t, hr, store=False):
    im = Image.new('RGB', (W, H)); P.sky(im, hr); x, y = P.sunpos(W / 2, 1150, 470, hr)
    if 6 <= hr <= 18: P.sundisk(im, x, y, 50)
    d = ImageDraw.Draw(im, 'RGBA'); d.rectangle((0, 1130, W, H), fill=(50, 110, 55, 255))
    P.body(im, W / 2, 1100, 260, green=1.0, lying=True, glow_a=0.3 + 0.5 * P.irr(hr))
    g = DAY * BODY * P.cum(hr)
    P.meter(im, 80, 1330, 920, 64, g, 3000, (255, 200, 90), '体に当たった光', mark=2000, mark_label='必要 2,000')
    if store: P.meter(im, 80, 1580, 920, 64, g * 0.01, 3000, GREEN, 'たまったエネルギー（1%）', mark=2000)
    hh = int(hr); ImageDraw.Draw(im).text((W - 50, 130), f'{hh:02d}:{int((hr - hh) * 60) // 10 * 10:02d}', font=BE(100), fill=(255, 255, 255), anchor='rm', stroke_width=4, stroke_fill=(0, 0, 0))
    return im
def frame(t):
    if t < 0.3:   # 結果のチラ見せ
        im = sim(t, 17.5); alpha_text(im, (540, 500), '2,000をこえた!?', Mi(100), GOLD, 1.0, sw=5); return fin(im)
    if t < S1:   # 最初の1秒：衝撃の数字
        im = kb('leaf2.jpg', W, H, t / 6, bright=0.8, blue=0.05, z0=1.0, z1=1.06)
        P.body(im, 540, 1000, 620, green=1.0, glow_a=0.5)
        alpha_text(im, (540, 230), '光合成できる皮膚なら', Mi(84), PALE, 1.0)
        alpha_text(im, (540, 370), 'ごはん いらない？', Mi(104), GOLD, 1.0, sw=4)
        alpha_text(im, (540, 1450), '1日 たった', Mi(80), PALE, 1.0); alpha_text(im, (540, 1620), '27kcal', Mi(190), GREEN, 1.0, sw=6)
        return fin(im, '写真：サクラの葉 Fermion（CC0）')
    if t < S2:
        t0 = S1 + 0.3; t1 = at('v1', '必要な', S1); hr = 6 + 12 * ease(fade((t - t0) / (t1 - t0)))
        im = sim(t, hr)
        alpha_text(im, (540, 330), '体に当たる日の光', Mi(70), PALE, ap(t, S1))
        alpha_text(im, (540, 480), '1日 約2,700kcal', Mi(96), GOLD, ap(t, at('v1', '二千七百', S1)), sw=4)
        if t > t1: alpha_text(im, (540, 640), '必要な2,000を こえた！', Mi(76), PALE, ap(t, t1), sw=4)
        return fin(im)
    if t < S3:
        ta = at('v2', 'とれる', S2)
        if t < ta:
            im = kb('leaf1.jpg', W, H, (t - S2) / 4, bright=0.75, z0=1.0, z1=1.1, cy0=0.45, cy1=0.5)
            alpha_text(im, (540, 380), 'でも 葉っぱの効率は', Mi(80), PALE, ap(t, S2)); alpha_text(im, (540, 560), '約1%', Mi(220), GOLD, ap(t, at('v2', 'およそ', S2)), sw=6)
            return fin(im, '写真：ゴムの木の葉 Julian Herzog（CC BY 4.0）')
        im = sim(t, 18.0, store=True); ImageDraw.Draw(im, 'RGBA').rectangle((0, 0, W, 1250), fill=(0, 0, 0, 110))
        alpha_text(im, (540, 330), 'とれるのは', Mi(80), PALE, ap(t, ta)); alpha_text(im, (540, 520), 'たった27kcal', Mi(140), GREEN, ap(t, at('v2', 'たった', S2)), sw=6)
        P.bowl(im, 540, 860, 110, fill=1 - 8 / 9 * ap(t, at('v2', 'たった', S2) + 0.6, 1.2)); alpha_text(im, (540, 1060), 'ごはん茶わん1杯の 約1/9', Mi(54), PALE, ap(t, at('v2', 'たった', S2) + 0.6))
        return fin(im)
    if t < END0:
        im = R.darkbg(W, H, (14, 22, 28)).copy(); ppm = 90; ox, oy = 60, 1500
        P.grid(im, ox, 560, W - 40, oy, ppm, 0.6)
        P.square(im, ox, oy, math.sqrt(0.9) * ppm, (255, 200, 90), 1.0, None, fill_a=200)
        u = ap(t, S3 + 0.4, 2.8); side = (math.sqrt(0.9) + (math.sqrt(66) - math.sqrt(0.9)) * u) * ppm
        P.square(im, ox, oy, side, GREEN, 1.0, None, fill_a=90)
        ta = at('v3', '教室', S3)
        if t > ta:
            a = ap(t, ta); ImageDraw.Draw(im, 'RGBA').rectangle((ox, oy - 9 * ppm, ox + 7 * ppm, oy), outline=ICE + (int(255 * a),), width=5)
            alpha_text(im, (540, 1640), '教室（7m×9m）まるごと1つぶん', Mi(58), ICE, a, sw=3)
        alpha_text(im, (540, 230), '食べずに生きるには 皮膚が', Mi(66), PALE, ap(t, S3))
        alpha_text(im, (540, 400), f'{0.9 + 65.1 * u:.0f}m²', Mi(170), GOLD, 1.0, sw=6)
        return fin(im)
    q = t - END0
    im = kb('forest.jpg', W, H, q / 6, bright=0.55, blue=0.35, z0=1.0, z1=1.08)
    alpha_text(im, (540, 300), 'じゃあ 冬なら', Mi(96), PALE, ap(q, 0)); alpha_text(im, (540, 460), '何m² 必要？', Mi(130), GOLD, ap(q, 0.2), sw=5)
    if t < TH:
        d = ImageDraw.Draw(im, 'RGBA'); d.rectangle((0, 1480, W, 1720), fill=(0, 0, 0, 150))
        alpha_text(im, (540, 1550), '答えは 画面の下の', Fo(64), PALE, ap(t, at('vcta', '答え', TC))); alpha_text(im, (540, 1650), '関連動画で ↓', Fo(76), GOLD, ap(t, at('vcta', '答え', TC) + 0.2))
    else:
        th = Image.open(f'{G}/pho_thumb.jpg').resize((680, 383)); a = ap(t, TH, 0.3); d = ImageDraw.Draw(im, 'RGBA')
        d.rectangle((0, 1080, W, 1720), fill=(0, 0, 0, int(160 * a)))
        d.rounded_rectangle((540 - 350, 1120 - 8, 540 + 350, 1120 + 383 + 8), 14, fill=(255, 210, 80, int(255 * a)))
        im.paste(th, (200, 1120)); alpha_text(im, (540, 1600), '↓ 続きは本編で', Mi(80), GOLD, a)
    return fin(im, '写真：森 Z3lvs（CC0）')
if __name__ == '__main__':
    if len(sys.argv) > 1:
        ts = [0.1, 1.0, S1 + 1, S1 + 4, S2 + 1.5, S2 + 5, S3 + 1, S3 + 4.5, END0 + 1, TC + 3, TH + 1.5, dur - 0.1]
        sh = Image.new('RGB', (6 * 360, 2 * 640))
        for i, tt in enumerate(ts): sh.paste(frame(tt).convert('RGB').resize((360, 640)), ((i % 6) * 360, (i // 6) * 640))
        sh.save(f'{G}/still/short.jpg', quality=85); print(dur); sys.exit()
    json.dump({'dur': dur, 'cues': CUES, 'S': [S1, S2, S3, END0, TC, TH]}, open(f'{G}/s_meta.json', 'w'))
    p = R.writer(f'{G}/s_video.mp4', W, H)
    for i in range(int(round(dur * 30))): p.stdin.write(frame(i / 30).convert('RGB').tobytes())
    p.stdin.close(); p.wait(); print('short', dur)
