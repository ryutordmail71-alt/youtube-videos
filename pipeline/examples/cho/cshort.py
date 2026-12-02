"""縦型ショート：問い「1兆円を1万円札で積むと、どこまで届く？」→ 1枚0.1mm・1億円1m → 富士山・エベレストを越えて 1兆円＝1万m（答え）→ 国の予算はもっと上 → 本編で"""
import json, math, sys
import numpy as np
from PIL import Image, ImageDraw
import prnd as R
R.PH = '/home/claude/cho/ph'
from prnd import Fo, Fb, BE, GREY, ease, fade, kb, vignette, alpha_text
import cscn as M
import pcont as C
W, H = 1080, 1920; G = '/home/claude/cho'; D = json.load(open(f'{G}/dur.json'))
# 本編の描画部品を縦向きに使う
M.W, M.H, M.SX, M.SW, M.X1 = W, H, 300, 190, 1060
M.yc = lambda cam: 760 + 300 * (1 - fade((math.log10(max(cam, 1e-5)) + 3) / 1.6))
M.scale_of = lambda cam: 0.55 * H / max(2e-3, cam * 0.92)
rng = np.random.default_rng(3); M.STX = rng.uniform(0, W, 500); M.STY = rng.uniform(0, H, 500); M.STS = rng.uniform(0.8, 2.6, 500)
WHITE, RED, MON, ACC, LAND = M.WHITE, (255, 70, 60), M.MON, M.ACC, M.LAND
def at(key, sub, t0): s = C.NAR[key]; return t0 + D[key] * s.index(sub) / len(s)
S1 = 0.1 + D['vhook'] + 0.5; S2 = S1 + D['v1'] + 1.0; S3 = S2 + D['v2'] + 1.9; END0 = S3 + D['v3'] + 1.1
TC = END0 + 0.1; TH = END0 + 0.9; dur = TC + D['vcta'] + 4.0
CUES = [(0.1, 'vhook'), (S1, 'v1'), (S2, 'v2'), (S3, 'v3'), (TC, 'vcta')]
def ap(t, t0, d=0.35): return ease((t - t0) / d)
KF = [(0, 0.0001), (S1, 0.0015), (S1 + 1.6, 0.0012), (at('v1', '1億円', S1) + 0.2, 0.002), (S2 - 0.2, 1.0),
      (at('v2', 'エベレストも', S2), 3900.0), (at('v2', '1兆円は', S2) - 0.1, 9000.0), (at('v2', '1兆円は', S2) + 0.9, 10000.0), (S3, 10050.0), (END0, 400000.0), (dur, 1223000.0)]
def cam_at(t):
    for (a, da), (b, db) in zip(KF, KF[1:]):
        if a <= t <= b:
            u = (t - a) / (b - a); u = u * u * (3 - 2 * u); return math.exp(math.log(da + 2e-5) + (math.log(db + 2e-5) - math.log(da + 2e-5)) * u) - 2e-5
    return KF[-1][1]
def world(t):
    cam = cam_at(t); im = M.section(cam, t); d = ImageDraw.Draw(im, 'RGBA')
    if t > at('v2', '富士山', S2) - 0.5 and t < END0:
        mk = fade((cam - 400) / 800); a = fade((t - at('v2', '富士山', S2) + 0.5) / 0.6) * mk; M.mountain(d, 640, cam, 3776, 230, a)
        M.mountain(d, 880, cam, 8849, 200, fade((t - at('v2', 'エベレストも', S2) + 0.6) / 0.6) * mk, jag=3)
    if t > at('v2', 'ジェット', S2) and t < END0:
        y = M.yh(10000, cam)
        if -50 < y < H: M.plane(d, 640 + (t - S2) * 45, y, 50, int(255 * fade((t - at('v2', 'ジェット', S2)) / 0.5)))
    M.stack(im, cam)
    return im, cam
def meter(im, cam):
    d = ImageDraw.Draw(im, 'RGBA'); d.rounded_rectangle((560, 1180, 1050, 1460), 24, fill=(0, 0, 0, 160))
    alpha_text(im, (590, 1225), '積んだ金額', Fb(30), GREY, 1.0, anchor='lm', sw=2)
    alpha_text(im, (590, 1295), M.yen(cam), Fo(64), MON, 1.0, anchor='lm', sw=3)
    v, u = M.hgt(cam); f = BE(104); alpha_text(im, (590, 1395), v, f, WHITE, 1.0, anchor='lm', sw=2); alpha_text(im, (598 + f.getlength(v), 1410), u, Fo(42), GREY, 1.0, anchor='lm', sw=2)
def fin(im, cap=None):
    vignette(im, 0.35); d = ImageDraw.Draw(im, 'RGBA')
    if cap: d.text((W - 20, 40), cap, font=Fb(22), fill=(235, 238, 245), anchor='rm', stroke_width=2, stroke_fill=(0, 0, 0))
    d.text((W / 2, H - 52), '※実データをもとにした、単純化した空想のシミュレーションです', font=Fb(24), fill=(225, 228, 235), anchor='ms', stroke_width=2, stroke_fill=(0, 0, 0))
    d.text((W / 2, H - 18), '1万円札1枚＝厚さ約0.1mm・重さ約1gの目安で計算', font=Fb(24), fill=(225, 228, 235), anchor='ms', stroke_width=2, stroke_fill=(0, 0, 0)); return im
def frame(t):
    im, cam = world(t)
    if t < S1:
        d = ImageDraw.Draw(im, 'RGBA'); d.rectangle((0, 150, W, 760), fill=(0, 20, 50, 110))
        alpha_text(im, (540, 260), '1兆円を', Fo(120), WHITE, 1.0, sw=5)
        alpha_text(im, (540, 420), '1万円札で積むと', Fo(100), WHITE, 1.0, sw=5)
        alpha_text(im, (540, 610), 'どこまで届く？', Fo(124), RED, 1.0, sw=7)
        meter(im, cam)
        if t > 1.3:   # 比べる相手：エベレストの写真
            a = ap(t, 1.3); w, h = 420, 280; ph = kb('ev.jpg', w, h, (t - 1.3) / 5, bright=1.0, blue=0.03, z0=1.0, z1=1.1)
            m = Image.new('L', (w, h), 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, w - 1, h - 1), 20, fill=int(255 * a))
            ImageDraw.Draw(im, 'RGBA').rounded_rectangle((600, 1480, 1040, 1770), 24, fill=(240, 240, 245, int(235 * a))); im.paste(ph, (610, 1490), m)
            alpha_text(im, (820, 1810), 'エベレスト 8,849m より高い？', Fb(36), WHITE, a, sw=3)
        return fin(im, '写真：エベレスト Carsten.nebel（CC BY-SA 3.0）' if t > 1.3 else None)
    if t < S2:
        meter(im, cam)
        alpha_text(im, (540, 260), '1枚 ＝ 0.1mm', Fo(110), WHITE, ap(t, S1), sw=6)
        t1 = at('v1', '1億円', S1)
        if t > t1: alpha_text(im, (540, 440), '1億円 ＝ 1m', Fo(120), MON, ap(t, t1), sw=6)
        return fin(im)
    if t < S3:
        meter(im, cam)
        tf = at('v2', '富士山', S2); te = at('v2', 'エベレストも', S2); tc = at('v2', '1兆円は', S2); tj = at('v2', 'ジェット', S2)
        if t < tc:
            alpha_text(im, (540, 240), '富士山を越えて', Fo(84), LAND, ap(t, tf), sw=5)
            if t > te: alpha_text(im, (540, 380), 'エベレストも越えて', Fo(84), LAND, ap(t, te), sw=5)
        else:
            alpha_text(im, (540, 230), '1兆円は', Fo(100), WHITE, ap(t, tc), sw=6)
            alpha_text(im, (540, 410), '高さ 1万m！', Fo(150), RED, ap(t, tc + 0.3), sw=7)
            if t > tj: alpha_text(im, (540, 580), 'ジェット旅客機が飛ぶ高さ', Fo(60), WHITE, ap(t, tj), sw=4)
            tw = S2 + D['v2'] - 0.4
            if t > tw:
                a = ap(t, tw); ImageDraw.Draw(im, 'RGBA').rounded_rectangle((90, 680, 990, 800), 24, fill=(10, 14, 26, int(215 * a)), outline=RED + (int(255 * a),), width=4)
                alpha_text(im, (540, 740), 'エベレストより 1,000m以上 高い', Fo(54), WHITE, a, sw=0)
        return fin(im)
    if t < END0:
        meter(im, cam)
        alpha_text(im, (540, 250), 'でも 国の1年の予算を', Fo(76), WHITE, ap(t, S3), sw=5)
        alpha_text(im, (540, 400), '積むと…', Fo(110), MON, ap(t, at('v3', '積むと', S3)), sw=6)
        alpha_text(im, (540, 580), 'もっとすごい所まで', Fo(80), RED, ap(t, at('v3', 'もっと', S3)), sw=5)
        return fin(im)
    d = ImageDraw.Draw(im, 'RGBA'); d.rectangle((0, 0, W, H), fill=(0, 0, 0, 150))
    alpha_text(im, (540, 380), 'どこまで届く？', Fo(96), WHITE, ap(t, END0), sw=5); alpha_text(im, (540, 560), '本編で', Fo(150), RED, ap(t, END0 + 0.15), sw=6)
    th = Image.open(f'{G}/cho_thumb.jpg').resize((720, 405)); a = ap(t, TH - 0.3, 0.3) if t > TH - 0.3 else 0
    if a > 0:
        d.rounded_rectangle((540 - 370, 980 - 10, 540 + 370, 980 + 405 + 10), 16, fill=(245, 246, 250, int(255 * a)))
        im.paste(th, (180, 980), Image.new('L', (720, 405), int(255 * a))); alpha_text(im, (540, 1520 + 10 * math.sin(t * 4)), '↓ 続きは本編で', Fo(80), WHITE, a, sw=4)
    return fin(im)
if __name__ == '__main__':
    if len(sys.argv) > 1:
        ts = [0.0, 1.0, S1 + 0.5, S1 + 2.8, S2 + 1, S2 + 4.5, S2 + 6.5, S3 + 0.8, S3 + 3.5, END0 + 0.5, TH + 0.2, dur - 0.1]
        sh = Image.new('RGB', (6 * 360, 2 * 640))
        for i, tt in enumerate(ts): sh.paste(frame(tt).convert('RGB').resize((360, 640)), ((i % 6) * 360, (i // 6) * 640))
        sh.save('/tmp/claude-0/short.jpg', quality=85); print(dur); sys.exit()
    json.dump({'dur': dur, 'cues': CUES, 'S': [S1, S2, S3, END0, TC, TH]}, open(f'{G}/s_meta.json', 'w'))
    p = R.writer(f'{G}/s_video.mp4', W, H)
    for i in range(int(round(dur * 30))): p.stdin.write(frame(i / 30).convert('RGB').tobytes())
    p.stdin.close(); p.wait(); print('short', dur)
