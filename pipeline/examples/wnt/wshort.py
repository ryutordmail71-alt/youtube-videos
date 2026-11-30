"""縦型ショート：問い「指名手配されている人は、いま日本に何人いる？」→ 答え：約660人（19万人に1人）→ プロでも7回に1回 → 決め手は本編で"""
import json, math, sys
import numpy as np
from PIL import Image, ImageDraw
import prnd as R
R.PH = '/home/claude/wnt/ph'
from prnd import Fo, Fb, BE, PALE, GREY, ICE, ease, fade, kb, vignette, alpha_text, glow, darkbg
import wscn as M
import pcont as C
W, H = 1080, 1920; G = '/home/claude/wnt'; D = json.load(open(f'{G}/dur.json'))
WHITE = (255, 255, 255); ACC = (255, 70, 60); BLUE = M.BLUE
def at(key, sub, t0): s = C.NAR[key]; return t0 + D[key] * s.index(sub) / len(s)
S1 = 0.1 + D['vhook'] + 0.7; S2 = S1 + D['v1'] + 0.7; S3 = S2 + D['v2'] + 0.8; END0 = S3 + D['v3'] + 0.8
TC = END0 + 0.1; TH = TC + D['vcta'] + 0.2; dur = TH + 3.0
CUES = [(0.1, 'vhook'), (S1, 'v1'), (S2, 'v2'), (S3, 'v3'), (TC, 'vcta')]
def ap(t, t0, d=0.35): return ease((t - t0) / d)
def fin(im, cap=None):
    vignette(im, 0.5); d = ImageDraw.Draw(im, 'RGBA')
    if cap: d.text((W - 20, 40), cap, font=Fb(22), fill=(225, 228, 235), anchor='rm', stroke_width=2, stroke_fill=(0, 0, 0))
    d.text((W / 2, H - 52), '※実データをもとにした、単純化した空想のシミュレーションです', font=Fb(24), fill=(215, 218, 225), anchor='ms', stroke_width=2, stroke_fill=(0, 0, 0))
    d.text((W / 2, H - 18), '数値は公的資料・研究による目安', font=Fb(24), fill=(215, 218, 225), anchor='ms', stroke_width=2, stroke_fill=(0, 0, 0)); return im
def ph(name, u, bright=0.85, **kw):
    kw.setdefault('blue', 0.05); return kb(name, W, H, u, bright=bright, **kw).copy()
def band(im, y0, y1, a=0.55):
    if a > 0.01: ImageDraw.Draw(im, 'RGBA').rectangle((0, y0, W, y1), fill=(0, 0, 0, int(255 * a)))
def gridv(z, w, h):
    g, (px, py) = M.grid(z, 1.0); s = max(w / g.width, h / g.height) * 1.05; g = g.resize((int(g.width * s) + 1, int(g.height * s) + 1)); px *= s; py *= s
    x = int(min(max(0, px - w / 2), g.width - w)); y = int(min(max(0, py - h / 2), g.height - h)); return g.crop((x, y, x + w, y + h))
def frame(t):
    if t < S1:
        im = Image.new('RGB', (W, H)); im.paste(kb('iss073e0842595.jpg', W, H // 2, t / 5, bright=1.0, blue=0.0, z0=1.0, z1=1.2, cx0=0.55, cx1=0.62), (0, 0))
        im.paste(gridv(0.35 + 0.25 * fade(t / 5), W, H // 2), (0, H // 2))
        band(im, 560, 1190, 0.62)
        alpha_text(im, (540, 650), '指名手配されている人は', Fo(80), WHITE, 1.0, sw=5)
        alpha_text(im, (540, 810), 'いま 日本に', Fo(100), WHITE, 1.0, sw=5)
        sc = 1 + 0.2 * math.sin(math.pi * fade((t - 1.0) / 0.5)); alpha_text(im, (540, 1010), '何人いる？', Fo(int(170 * sc)), ACC, 1.0, sw=6)
        return fin(im, M.CAP['iss073e0842595.jpg'].replace('写真：', '') + '／点の図は自作')
    if t < S2:
        tz = at('v1', '日本の人口', S1); z = ease((t - tz) / 3.5) if t > tz else 0.0
        im = gridv(0.15 + 0.85 * z, W, H) if t > tz else ph('iss073e0918643.jpg', (t - S1) / 6, 0.7, z0=1.1, z1=1.25)
        band(im, 150, 620, 0.6)
        alpha_text(im, (540, 250), '答えは', Fo(80), WHITE, ap(t, S1), sw=5); alpha_text(im, (540, 440), '約660人', Fo(200), WHITE, ap(t, S1 + 0.4), sw=6)
        if t > tz:
            band(im, 1250, 1600, 0.65 * ap(t, tz)); alpha_text(im, (540, 1330), '人口で割ると', Fo(64), PALE, ap(t, tz), sw=4)
            alpha_text(im, (540, 1480), '19万人に 1人', Fo(130), ACC, ap(t, at('v1', '十九万', S1)), sw=6)
        return fin(im, '人口：総務省統計局（2026年11月概算）／手配の数：警察庁の公表値')
    if t < S3:
        im = Image.new('RGB', (W, H)); im.paste(darkbg(W, H, (16, 24, 44)))
        alpha_text(im, (540, 260), 'でも 本当に驚くのは', Fo(76), WHITE, ap(t, S2), sw=4)
        tp = at('v2', 'パスポート', S2); te = at('v2', '別人の', S2); t7 = at('v2', '七回', S2)
        if t > tp: alpha_text(im, (540, 420), 'パスポートを作る プロの係員', Fo(64), BLUE, ap(t, tp), sw=4)
        if t > te:
            for i in range(7):
                b = ap(t, te + i * 0.15, 0.25); x = 140 + (i % 4) * 267; y = 700 + (i // 4) * 330
                M.idcard(im, x if i < 4 else x + 133, y, 260, b, mark='x' if (i == 5 and t > t7) else None)
            alpha_text(im, (540, 1120 + 160), '別人の写真を「本人」と判断', Fo(60), WHITE, ap(t, te), sw=4)
        if t > t7: alpha_text(im, (540, 1500), '7回に 1回', Fo(170), ACC, ap(t, t7), sw=6)
        if t > t7 + 1.3:
            alpha_text(im, (540, 1680), '＝ 約14%（経験の長さと関係なし）', Fo(50), WHITE, ap(t, t7 + 1.3), sw=4)
            glow(im, 140 + 133 + 267, 1030, int(180 + 30 * math.sin((t - t7) * 5)), (255, 60, 50), 70)
        return fin(im, '出典：White ほか（2014）PLOS ONE（図はイメージ）')
    if t < END0:
        im = ph('nt1.jpg', (t - S3) / 6, 0.45, z0=1.1, z1=1.25, blur=3)
        alpha_text(im, (540, 520), '何年も 見つからない人を', Fo(80), WHITE, ap(t, S3), sw=5)
        alpha_text(im, (540, 720), '最後に見つける', Fo(100), WHITE, ap(t, at('v3', '最後に', S3)), sw=5)
        alpha_text(im, (540, 950), '決め手は？', Fo(170), BLUE, ap(t, at('v3', '決め手', S3)), sw=6)
        return fin(im, M.CAP['nt1.jpg'] + '（イメージ）')
    im = ph('nt3.jpg', 0.9, 0.35, blur=4, z0=1.2, z1=1.2)
    alpha_text(im, (540, 420), '時間と あなたの目', Fo(80), WHITE, ap(t, END0), sw=5); alpha_text(im, (540, 600), '続きは本編で', Fo(130), ACC, ap(t, END0 + 0.15), sw=6)
    th = Image.open(f'{G}/out/wnt_thumb.jpg').resize((680, 383)); a = ap(t, TH - 0.3, 0.3) if t > TH - 0.3 else 0; d = ImageDraw.Draw(im, 'RGBA')
    if a > 0:
        d.rectangle((0, 1000, W, 1680), fill=(0, 0, 0, int(160 * a)))
        d.rounded_rectangle((540 - 350, 1060 - 8, 540 + 350, 1060 + 383 + 8), 14, fill=(245, 246, 250, int(255 * a)))
        im.paste(th, (200, 1060), Image.new('L', (680, 383), int(255 * a))); alpha_text(im, (540, 1560), '↓ 続きは本編で', Fo(80), WHITE, a, sw=4)
    return fin(im, M.CAP['nt3.jpg'])
if __name__ == '__main__':
    if len(sys.argv) > 1:
        ts = [0.0, 1.5, S1 + 0.5, S1 + 3.5, S1 + 6.0, S2 + 1, S2 + 5.0, S2 + 9.5, S3 + 1.0, S3 + 4.0, TH + 0.4, dur - 0.1]
        sh = Image.new('RGB', (6 * 360, 2 * 640))
        for i, tt in enumerate(ts): sh.paste(frame(tt).convert('RGB').resize((360, 640)), ((i % 6) * 360, (i // 6) * 640))
        sh.save(f'{G}/still/short.jpg', quality=85); print(dur); sys.exit()
    json.dump({'dur': dur, 'cues': CUES, 'S': [S1, S2, S3, END0, TC, TH]}, open(f'{G}/s_meta.json', 'w'))
    p = R.writer(f'{G}/s_video.mp4', W, H)
    for i in range(int(round(dur * 30))): p.stdin.write(frame(i / 30).convert('RGB').tobytes())
    p.stdin.close(); p.wait(); print('short', dur)
