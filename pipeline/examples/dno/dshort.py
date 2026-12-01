"""縦型ショート：恐竜をほろぼした隕石、本当にこわかったのは何？ → 大きさ・速さ → 津波 → 答え：約620日の暗やみ → 本編へ"""
import json, math, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
sys.path.insert(0, '/home/claude/youtube-videos/pipeline/examples/mvb'); sys.path.insert(0, '/home/claude/dno')
import prnd as R
R.PH = '/home/claude/dno/ph'
from prnd import Fo, Fb, BE, PALE, GREY, ICE, ease, fade, kb, fog, vignette, alpha_text
import dscn as M
import pcont as C
W, H = 1080, 1920; G = '/home/claude/dno'; D = json.load(open(f'{G}/dur.json'))
FIRE, RED, WHITE, SEA = M.FIRE, M.RED, M.WHITE, M.SEA
def at(key, sub, t0): s = C.NAR[key]; return t0 + D[key] * s.index(sub) / len(s)
S1 = 0.1 + D['vhook'] + 0.4; S2 = S1 + D['v1'] + 0.3; S3 = S2 + D['v2'] + 0.4; END0 = S3 + D['v3'] + 0.5
TC = END0 + 0.1; TH = TC + D['vcta'] + 0.2; dur = TH + 2.8
CUES = [(0.1, 'vhook'), (S1, 'v1'), (S2, 'v2'), (S3, 'v3'), (TC, 'vcta')]
def ap(t, t0, d=0.35): return ease((t - t0) / d)
def fin(im, cap=None):
    vignette(im, 0.55); d = ImageDraw.Draw(im, 'RGBA')
    if cap: d.text((W - 20, 40), cap, font=Fb(20), fill=(225, 228, 235), anchor='rm', stroke_width=2, stroke_fill=(0, 0, 0))
    d.text((W / 2, H - 52), '※実データをもとにした、単純化した空想のシミュレーションです', font=Fb(24), fill=(215, 218, 225), anchor='ms', stroke_width=2, stroke_fill=(0, 0, 0))
    d.text((W / 2, H - 18), '研究による推定・計算（数値は目安）', font=Fb(24), fill=(215, 218, 225), anchor='ms', stroke_width=2, stroke_fill=(0, 0, 0)); return im
def earth(u, bright=0.9, z0=1.6, z1=2.0):
    fx, fy = M.EARTH_YUC[0] / 1920, M.EARTH_YUC[1] / 1920
    return kb('PIA18033.jpg', W, H, u, z0=z0, z1=z1, cx0=0.55, cy0=0.5, cx1=fx, cy1=fy, bright=bright, blue=0.0, over=1.0).copy()
def band(im, y0, y1, a=0.55): ImageDraw.Draw(im, 'RGBA').rectangle((0, y0, W, y1), fill=(0, 0, 0, int(255 * a)))
def frame(t):
    if t < S1:
        im = earth(t / 6, 0.85); k = ease(min(1, t / S1)); M.put_ast(im, 900 - 300 * k, 700 + 300 * k, 260, -25, trail=1.0)
        band(im, 150, 520, 0.55)
        alpha_text(im, (540, 250), '恐竜をほろぼした', Fo(90), WHITE, 1.0, sw=5); alpha_text(im, (540, 410), '隕石', Fo(130), FIRE, 1.0, sw=6)
        band(im, 1250, 1620, 0.6)
        alpha_text(im, (540, 1350), '本当にこわかったのは', Fo(80), WHITE, 1.0, sw=5); alpha_text(im, (540, 1520), '何？', Fo(150), RED, 1.0, sw=6)
        return fin(im, M.cap('PIA18033.jpg', 'PIA02467.jpg'))
    if t < S2:
        im = R.darkbg(W, H, (18, 22, 34)).copy(); M.stars(im, 120, 2); d = ImageDraw.Draw(im, 'RGBA')
        alpha_text(im, (540, 230), '大きさ：富士山の', Fo(80), WHITE, ap(t, S1), sw=4); alpha_text(im, (540, 380), '約2.6倍', Fo(150), FIRE, ap(t, S1 + 0.3), sw=6)
        ppk = 52; yb = 1120; d.line((60, yb, W - 60, yb), fill=(200, 205, 215, 255), width=4)
        M.fuji(d, 250, yb, 3.776 * ppk, ap(t, S1 + 0.2)); alpha_text(im, (250, yb - 3.776 * ppk - 40), '富士山', Fo(44), WHITE, ap(t, S1 + 0.2), sw=3)
        u = ease((t - S1 - 0.4) / 0.8)
        if u > 0: M.put_ast(im, 760, yb - 10 * ppk / 2 * u, max(10, int(10 * ppk * 1.1 * u)), 70)
        alpha_text(im, (760, yb + 60), '直径 約10km（推定）', Fo(46), FIRE, fade(u * 2), sw=3)
        ts = at('v1', '速さは', S1)
        if t > ts:
            band(im, 1300, 1680, 0.6 * ap(t, ts)); alpha_text(im, (540, 1400), '速さ：東京 → 大阪を', Fo(74), WHITE, ap(t, ts), sw=4)
            alpha_text(im, (540, 1570), '20秒', Fo(170), FIRE, ap(t, ts + 0.3), sw=6)
        return fin(im, M.cap('PIA02467.jpg'))
    if t < S3:
        im = R.darkbg(W, H, (12, 26, 44)).copy(); d = ImageDraw.Draw(im, 'RGBA')
        alpha_text(im, (540, 230), '10分後', Fo(110), WHITE, ap(t, S2), sw=5); alpha_text(im, (540, 390), '高さ 約1.5kmの津波', Fo(84), SEA, ap(t, S2 + 0.2), sw=4)
        ppm = 0.5; yb = 1500; d.rectangle((0, yb, W, H), fill=(10, 40, 80, 255)); M.tower(d, 150, yb, 333 * ppm); alpha_text(im, (150, yb - 333 * ppm - 40), '東京タワー', Fo(36), WHITE, 1.0, sw=3)
        u = ease((t - S2 - 0.3) / 1.2); hh = 1500 * ppm * u; pts = [(300, yb)]
        for i in range(0, 721, 15): pts.append((300 + i, yb - hh * math.sin(math.pi * i / 720) ** 1.5 + 6 * math.sin(t * 3 + i / 50)))
        pts.append((1020, yb)); d.polygon(pts, fill=(40, 120, 200, 235)); d.line(pts[1:-1], fill=(220, 240, 255, 255), width=6)
        alpha_text(im, (660, yb - hh - 60), '東京タワーの 約4.5倍', Fo(56), WHITE, fade(u * 2 - 0.6), sw=4)
        return fin(im, '出典：Range ほか（2022）')
    if t < END0:
        u = ease(min(1, (t - S3) / 6)); im = earth(0.6, 0.9); im = Image.blend(im, Image.new('RGB', (W, H), (0, 0, 0)), 0.78 * u); im = Image.blend(im, Image.new('RGB', (W, H), (60, 55, 50)), 0.5 * u); fog(im, t, 0.25 * u, col=(110, 100, 90))
        alpha_text(im, (540, 240), '答え：そのあと', Fo(96), WHITE, ap(t, S3), sw=5)
        alpha_text(im, (540, 400), 'ちりが 太陽をかくした', Fo(84), WHITE, ap(t, at('v3', 'ちりが', S3)), sw=5)
        t6 = at('v3', 'およそ六百', S3); days = int(620 * ease((t - t6) / 1.6)) if t > t6 else 0
        if t > t6:
            band(im, 780, 1260, 0.55); alpha_text(im, (540, 900), '光合成できない暗さ', Fo(70), WHITE, ap(t, t6), sw=4)
            alpha_text(im, (540, 1110), f'約{days}日', Fo(190), RED, ap(t, t6), sw=7)
        tp = at('v3', '植物が', S3)
        if t > tp: alpha_text(im, (540, 1400), '＝ 2年近く', Fo(90), WHITE, ap(t, tp), sw=5)
        return fin(im, M.cap('PIA18033.jpg') + '（暗さは演出）　出典：Senel ほか（2023）')
    im = earth(0.6, 0.25); im = im.filter(ImageFilter.GaussianBlur(4))
    alpha_text(im, (540, 420), '24時間を 時計で追った', Fo(80), WHITE, ap(t, END0), sw=5); alpha_text(im, (540, 600), '全部は 本編で', Fo(130), FIRE, ap(t, END0 + 0.15), sw=6)
    d = ImageDraw.Draw(im, 'RGBA')
    for i, s_ in enumerate(M.STEPS):   # 時間の帯が1つずつ灯る（本編の中身の予告）
        k = ap(t, END0 + 0.6 + i * 0.3, 0.25); x = 115 + i * 170
        if i: d.line((x - 160 + 22, 800, x - 22, 800), fill=(230, 230, 235, int(220 * k)), width=5)
        d.ellipse((x - 28, 772, x + 28, 828), fill=FIRE + (int(255 * k),)); alpha_text(im, (x, 880), s_, Fo(48), WHITE, k, sw=3)
    kk = ap(t, END0 + 2.5, 0.4)
    if kk > 0: d.rectangle((0, 960, W, 1340), fill=(120, 30, 20, int(150 * kk))); alpha_text(im, (540, 1070), '衝突から', Fo(80), WHITE, kk, sw=4); alpha_text(im, (540, 1230), '620日後まで', Fo(120), FIRE, kk, sw=5)
    th = Image.open(f'{G}/dno_thumb.jpg').resize((680, 383)); a = ap(t, TH - 0.3, 0.3) if t > TH - 0.3 else 0
    if a > 0:
        d.rectangle((0, 1000, W, 1680), fill=(0, 0, 0, int(160 * a)))
        d.rounded_rectangle((540 - 350, 1060 - 8, 540 + 350, 1060 + 383 + 8), 14, fill=(245, 246, 250, int(255 * a)))
        im.paste(th, (200, 1060), Image.new('L', (680, 383), int(255 * a))); alpha_text(im, (540, 1560), '↓ 続きは本編で', Fo(80), WHITE, a, sw=4)
    return fin(im)
if __name__ == '__main__':
    if len(sys.argv) > 1:
        ts = [0.0, 1.0, S1 + 0.5, S1 + 4.0, S2 + 0.5, S2 + 3.0, S3 + 0.8, S3 + 4.0, S3 + 8.0, END0 + 0.5, TH + 0.2, dur - 0.1]
        sh = Image.new('RGB', (6 * 360, 2 * 640))
        for i, tt in enumerate(ts): sh.paste(frame(tt).convert('RGB').resize((360, 640)), ((i % 6) * 360, (i // 6) * 640))
        sh.save('/tmp/claude-0/short.jpg', quality=85); print(dur); sys.exit()
    json.dump({'dur': dur, 'cues': CUES, 'S': [S1, S2, S3, END0, TC, TH]}, open(f'{G}/s_meta.json', 'w'))
    p = R.writer(f'{G}/s_video.mp4', W, H)
    for i in range(int(round(dur * 30))): p.stdin.write(frame(i / 30).convert('RGB').tobytes())
    p.stdin.close(); p.wait(); print('short', dur)
