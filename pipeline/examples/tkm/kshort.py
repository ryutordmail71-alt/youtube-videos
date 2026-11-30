"""縦型ショート：問い「クマムシは宇宙に放り出されても生きのびる？」→ 答え：イエス（10日）→ 人間は15秒 → 30年凍ったクマムシは本編で"""
import json, math, sys
import numpy as np
from PIL import Image, ImageDraw
import prnd as R
R.PH = '/home/claude/tkm/ph'
from prnd import Fo, Fb, Mi, BE, PALE, GOLD, GREY, ICE, ctext, ease, fade, kb, fog, vignette, alpha_text, glow
import kscn as M
import pcont as C
W, H = 1080, 1920; G = '/home/claude/tkm'; D = json.load(open(f'{G}/dur.json'))
KUMA, HUM = M.KUMA, M.HUM; WHITE = (255, 255, 255); ACC = (255, 70, 60)
def at(key, sub, t0): s = C.NAR[key]; return t0 + D[key] * s.index(sub) / len(s)
S1 = 0.1 + D['vhook'] + 0.7; S2 = S1 + D['v1'] + 0.7; S3 = S2 + D['v2'] + 0.8; END0 = S3 + D['v3'] + 0.8
TC = END0 + 0.1; TH = TC + D['vcta'] + 0.2; dur = TH + 3.0
CUES = [(0.1, 'vhook'), (S1, 'v1'), (S2, 'v2'), (S3, 'v3'), (TC, 'vcta')]
def ap(t, t0, d=0.35): return ease((t - t0) / d)
def fin(im, cap=None):
    vignette(im, 0.55); d = ImageDraw.Draw(im, 'RGBA')
    if cap: d.text((W - 20, 40), cap, font=Fb(22), fill=(225, 228, 235), anchor='rm', stroke_width=2, stroke_fill=(0, 0, 0))
    d.text((W / 2, H - 52), '※実データをもとにした、単純化した空想のシミュレーションです', font=Fb(24), fill=(215, 218, 225), anchor='ms', stroke_width=2, stroke_fill=(0, 0, 0))
    d.text((W / 2, H - 18), '数値は研究・資料による目安', font=Fb(24), fill=(215, 218, 225), anchor='ms', stroke_width=2, stroke_fill=(0, 0, 0)); return im
def ph(name, u, bright=0.85, **kw):
    kw.setdefault('blue', 0.03); return kb(name, W, H, u, bright=bright, **kw).copy()
def band(im, y0, y1, a=0.55):
    d = ImageDraw.Draw(im, 'RGBA'); d.rectangle((0, y0, W, y1), fill=(0, 0, 0, int(255 * a)))
def frame(t):
    if t < S1:
        im = Image.new('RGB', (W, H)); im.paste(kb('iss024e006136.jpg', W, H // 2, t / 4.5, bright=0.95, blue=0.0, z0=1.0, z1=1.25, cx0=0.4, cx1=0.6), (0, 0))
        im.paste(kb('t6.jpg', W, H // 2, t / 4.5, bright=0.95, blue=0.0, z0=1.15, z1=1.45, cx0=0.55, cx1=0.42), (0, H // 2)); M.sat(im, 100 + 900 * fade(t / 4.5), 560 - 160 * math.sin(math.pi * fade(t / 4.5)), 60)
        band(im, 720, 1220, 0.62)
        alpha_text(im, (540, 170), '宇宙の真空', Fo(96), WHITE, 1.0, sw=5); alpha_text(im, (540, 1730), 'クマムシ（1mm以下）', Fo(80), KUMA, 1.0, sw=5)
        alpha_text(im, (540, 810), 'クマムシは', Fo(100), KUMA, 1.0, sw=5); alpha_text(im, (540, 960), '宇宙に放り出されても', Fo(84), WHITE, ap(t, 0.5, 0.25), sw=5)
        sc = 1 + 0.25 * math.sin(math.pi * fade((t - 1.2) / 0.5)); alpha_text(im, (540, 1120), '生きのびる？', Fo(int(130 * sc)), ACC, 1.0, sw=6)
        return fin(im, M.cap('iss024e006136.jpg').replace('写真：', '') + '／' + M.cap('t6.jpg').replace('写真：', ''))
    if t < S2:
        im = ph('iss024e006136.jpg', (t - S1) / 8, 0.6, z0=1.15, z1=1.25); d = ImageDraw.Draw(im, 'RGBA')
        alpha_text(im, (540, 240), '答えは', Fo(90), WHITE, ap(t, S1), sw=5); alpha_text(im, (540, 420), 'イエス！', Fo(170), KUMA, ap(t, S1 + 0.3), sw=6)
        M.sat(im, 80 + 950 * fade((t - S1) / 5), 760 - 100 * math.sin(math.pi * fade((t - S1) / 5)), 60, ap(t, S1)); tv = at('v1', '十日間', S1); day = min(10, 1 + int(max(0, t - tv) * 4)) if t > tv else 0
        if S1 + 0.8 < t < tv:
            k = ap(t, S1 + 0.8, 0.4); ins = kb('t5.jpg', 760, 430, (t - S1) / 4, bright=0.9, blue=0.0, z0=1.0, z1=1.2)
            d.rounded_rectangle((160 - 8, 650 - 8, 920 + 8, 1080 + 8), 18, fill=KUMA + (int(255 * k),))
            im.paste(ins, (160, 650), Image.new('L', ins.size, int(255 * k))); alpha_text(im, (540, 1150), '乾眠したクマムシを 人工衛星で', Fo(56), WHITE, k, sw=4)
        if t > tv:
            band(im, 640, 1080, 0.6 * ap(t, tv)); alpha_text(im, (540, 720), '乾眠して 宇宙の真空に', Fo(64), WHITE, ap(t, tv), sw=4)
            alpha_text(im, (540, 900), f'{day}日', Fo(220), KUMA, ap(t, tv), sw=6)
        tr = at('v1', '多くが', S1)
        if t > tr: band(im, 1200, 1420, 0.65 * ap(t, tr)); alpha_text(im, (540, 1310), '多くが 生き返った', Fo(96), WHITE, ap(t, tr), sw=5)
        return fin(im, M.cap('iss024e006136.jpg') + '　出典：Jönsson ほか2008')
    if t < S3:
        im = ph('iss040e117941.jpg', (t - S2) / 6, 0.55, z0=1.05, z1=1.15); d = ImageDraw.Draw(im, 'RGBA')
        alpha_text(im, (540, 300), '人間は 宇宙服なしだと', Fo(80), HUM, ap(t, S2), sw=5)
        s = min(15.0, max(0, (t - S2 - 0.5) * 5.0))
        d.ellipse((540 - 260, 560, 540 + 260, 1080), fill=(0, 0, 0, 170), outline=HUM + (255,), width=8)
        d.arc((540 - 230, 590, 540 + 230, 1050), -90, -90 + 360 * s / 15, fill=HUM + (255,), width=22)
        alpha_text(im, (540, 820), f'{s:.0f}秒', Fo(150), WHITE, 1.0, sw=5)
        alpha_text(im, (540, 1260), '約15秒で 意識を失う', Fo(90), HUM, ap(t, at('v2', '意識', S2) - 0.3), sw=5)
        return fin(im, M.cap('iss040e117941.jpg'))
    if t < END0:
        im = ph('GSFC_20171208_Archive_e001610.jpg', (t - S3) / 6, 0.55, z0=1.2, z1=1.35, cx0=0.45, cx1=0.5)
        alpha_text(im, (540, 380), 'でも 本当にすごいのは', Fo(80), WHITE, ap(t, S3), sw=5)
        alpha_text(im, (540, 600), '南極で', Fo(120), ICE, ap(t, at('v3', '南極', S3)), sw=6)
        alpha_text(im, (540, 790), '30年 凍っていた', Fo(120), WHITE, ap(t, at('v3', '三十年', S3)), sw=6)
        alpha_text(im, (540, 1000), 'クマムシが', Fo(110), KUMA, ap(t, at('v3', 'クマムシが', S3)), sw=6)
        alpha_text(im, (540, 1190), '生き返って 卵を産んだ', Fo(90), ACC, ap(t, at('v3', '生き返', S3)), sw=5)
        return fin(im, M.cap('GSFC_20171208_Archive_e001610.jpg') + '　出典：国立極地研究所')
    im = ph('t1.jpg', 0.9, 0.35, blur=4, z0=1.2, z1=1.2)
    alpha_text(im, (540, 420), '30年の話と 5つの限界テスト', Fo(68), WHITE, ap(t, END0), sw=5); alpha_text(im, (540, 600), '続きは本編で', Fo(130), ACC, ap(t, END0 + 0.15), sw=6)
    th = Image.open(f'{G}/tkm_thumb.jpg').resize((680, 383)); a = ap(t, TH - 0.3, 0.3) if t > TH - 0.3 else 0; d = ImageDraw.Draw(im, 'RGBA')
    if a > 0:
        d.rectangle((0, 1000, W, 1680), fill=(0, 0, 0, int(160 * a)))
        d.rounded_rectangle((540 - 350, 1060 - 8, 540 + 350, 1060 + 383 + 8), 14, fill=(245, 246, 250, int(255 * a)))
        im.paste(th, (200, 1060), Image.new('L', (680, 383), int(255 * a))); alpha_text(im, (540, 1560), '↓ 続きは本編で', Fo(80), WHITE, a, sw=4)
    return fin(im, M.cap('t1.jpg') + '（イメージ）')
if __name__ == '__main__':
    if len(sys.argv) > 1:
        ts = [0.0, 1.0, S1 + 0.5, S1 + 3.5, S1 + 6.5, S2 + 1, S2 + 4.0, S3 + 1.0, S3 + 5.5, END0 + 0.5, TH + 0.2, dur - 0.1]
        sh = Image.new('RGB', (6 * 360, 2 * 640))
        for i, tt in enumerate(ts): sh.paste(frame(tt).convert('RGB').resize((360, 640)), ((i % 6) * 360, (i // 6) * 640))
        sh.save(f'{G}/still/short.jpg', quality=85); print(dur); sys.exit()
    json.dump({'dur': dur, 'cues': CUES, 'S': [S1, S2, S3, END0, TC, TH]}, open(f'{G}/s_meta.json', 'w'))
    p = R.writer(f'{G}/s_video.mp4', W, H)
    for i in range(int(round(dur * 30))): p.stdin.write(frame(i / 30).convert('RGB').tobytes())
    p.stdin.close(); p.wait(); print('short', dur)
