"""縦型ショート：問い「八尺様の身長、八尺は何m？」→ 1尺=約30cm×8 → 答え 約2m40cm（ドアより40cm高い）→ 1位は地図にない駅 → 本編へ"""
import json, sys, math
from PIL import Image, ImageDraw, ImageFilter
import prnd as R
from prnd import Fo, Fb, BE, ease, fade, kb, vignette, alpha_text
import pcont as C
import tscn as M
W, H = 1080, 1920; G = '/home/claude/tdj'; D = json.load(open(f'{G}/dur.json'))
ACC = M.ACC; WHITE = M.WHITE; CY = M.CY; GREY = M.GREY
def at(key, sub, t0): s = C.NAR[key]; return t0 + D[key] * s.index(sub) / len(s)
S1 = 0.1 + D['vhook'] + 1.2; S2 = S1 + D['v1'] + 0.35; S3 = S2 + D['v2'] + 0.35; END0 = S3 + D['v3'] + 0.4
TC = END0 + 0.1; TH = TC + D['vcta'] + 0.2; dur = TH + 2.3
CUES = [(0.1, 'vhook'), (S1, 'v1'), (S2, 'v2'), (S3, 'v3'), (TC, 'vcta')]
def ap(t, t0, d=0.35): return ease((t - t0) / d)
def fin(im, cap=None):
    vignette(im, 0.55); d = ImageDraw.Draw(im, 'RGBA')
    if cap: d.text((W - 20, 40), cap, font=Fb(22), fill=(225, 228, 235), anchor='rm', stroke_width=2, stroke_fill=(0, 0, 0))
    d.text((W / 2, H - 52), '※言い伝え・うわさをもとにした紹介です', font=Fb(24), fill=(215, 218, 225), anchor='ms', stroke_width=2, stroke_fill=(0, 0, 0))
    d.text((W / 2, H - 18), '実在の場所の立ち入り禁止区域には入らないでください', font=Fb(24), fill=(215, 218, 225), anchor='ms', stroke_width=2, stroke_fill=(0, 0, 0)); return im
def ph(name, u, bright=0.85, **kw):
    kw.setdefault('blue', 0.10); return kb(name, W, H, u, bright=bright, **kw).copy()
def band(im, y0, y1, a=0.55):
    d = ImageDraw.Draw(im, 'RGBA'); d.rectangle((0, y0, W, y1), fill=(0, 0, 0, int(255 * a)))
def people(im, fl, sc, g, a=1.0, show=(0, 1, 2), x0=150, num=True):
    """大人の男性 171cm／ドア 200cm／八尺様 242cm（g：八尺様の伸び）"""
    d = ImageDraw.Draw(im, 'RGBA')
    for i, (nm, v, col) in enumerate((('大人の男性', 171, (200, 205, 215)), ('家のドア', 200, CY), ('八尺様', 242, ACC))):
        if i not in show: continue
        x = x0 + i * 330; hh = v * sc * (g if i == 2 else 1)
        if i == 1:
            d.rectangle((x - 80, fl - hh, x + 80, fl), outline=col + (255,), width=8); d.ellipse((x + 50, fl - hh / 2 - 10, x + 70, fl - hh / 2 + 10), fill=col + (255,))
        elif i == 0:
            d.ellipse((x - 38, fl - hh, x + 38, fl - hh + 76), fill=col + (235,)); d.rounded_rectangle((x - 55, fl - hh + 84, x + 55, fl), 20, fill=col + (235,))
        elif hh > 100:
            d.ellipse((x - 36, fl - hh + 30, x + 36, fl - hh + 102), fill=(235, 236, 240, 210))
            d.ellipse((x - 86, fl - hh + 8, x + 86, fl - hh + 46), fill=(250, 250, 252, 245))
            d.polygon([(x - 42, fl - hh + 110), (x + 42, fl - hh + 110), (x + 84, fl), (x - 84, fl)], fill=(240, 242, 246, 210))
        alpha_text(im, (x, fl + 44), nm, Fo(44), col, a, sw=3)
        if num: alpha_text(im, (x, fl - hh - 44), f'{int(v * (g if i == 2 else 1))}cm', Fo(52), col, a, sw=3)
    d.line((40, fl, W - 40, fl), fill=(220, 224, 232, 255), width=5)
def frame(t):
    if t < S1:
        im = ph('hss1.jpg', t / S1, 0.65, z0=1.0, z1=1.15); R.fog(im, t, 0.18); band(im, 140, 760, 0.5)
        alpha_text(im, (540, 250), '八尺様の身長', Fo(120), WHITE, 1.0, sw=5)
        alpha_text(im, (540, 430), '「八尺」は', Fo(110), WHITE, 1.0, sw=5)
        alpha_text(im, (540, 640), '何m？', Fo(210), ACC, 1.0, sw=8)
        people(im, 1620, 2.6, 1.0, 1.0, show=(2,), x0=-120, num=False)
        alpha_text(im, (540, 1350), '？', Fo(260), WHITE, 1.0, sw=8)
        if t > 2.2: alpha_text(im, (540, 1700), '予想してみて！', Fo(80), CY, ap(t, 2.2), sw=4)
        return fin(im, M.credit('hss1.jpg'))
    if t < S2:
        im = ph('hss2.jpg', (t - S1) / (S2 - S1), 0.55, z0=1.1, z1=1.25); R.fog(im, t, 0.18); band(im, 150, 1150, 0.5)
        alpha_text(im, (540, 300), '1尺 ＝ 約30cm', Fo(120), WHITE, ap(t, S1), sw=5)
        tt = at('v1', 'それが', S1); g = ease((t - tt) / 1.6)
        d = ImageDraw.Draw(im, 'RGBA')
        for k in range(8):
            if g * 8 > k: d.rounded_rectangle((140 + k * 102, 560, 230 + k * 102, 760), 10, fill=(ACC if k == 7 else WHITE) + (230,))
        if t > tt: alpha_text(im, (540, 900), '× 8 ＝ ？', Fo(130), CY, ap(t, tt), sw=5)
        return fin(im, M.credit('hss2.jpg'))
    if t < S3:
        im = ph('hss1.jpg', (t - S2) / (S3 - S2), 0.5, z0=1.2, z1=1.3, blur=3); R.fog(im, t, 0.18)
        g = ease((t - S2 - 0.3) / 1.8); ti = at('v2', '生け垣', S2)
        if t < ti: people(im, 1600, 2.6, max(0.05, g))
        else:
            u = t - ti; d = ImageDraw.Draw(im, 'RGBA'); hy = 1250
            d.rounded_rectangle((-40, hy, W + 40, 1640), 60, fill=(28, 52, 30, 245))
            for k in range(14): d.ellipse((k * 85 - 40, hy - 40, k * 85 + 70, hy + 50), fill=(34, 64, 36, 255))
            hx = -150 + (W + 300) * fade(u / 6.0)
            d.ellipse((hx - 34, hy - 150, hx + 34, hy - 70), fill=(235, 236, 240, 220))
            d.ellipse((hx - 95, hy - 165, hx + 95, hy - 120), fill=(250, 250, 252, 250))
            d.polygon([(hx - 40, hy - 80), (hx + 40, hy - 80), (hx + 60, hy + 10), (hx - 60, hy + 10)], fill=(240, 242, 246, 200))
            alpha_text(im, (540, 1480), '生け垣', Fo(52), (190, 220, 190), 1.0, sw=3)
        alpha_text(im, (540, 230), '答えは', Fo(90), WHITE, ap(t, S2), sw=4)
        alpha_text(im, (540, 420), '約2m40cm', Fo(170), ACC, ap(t, at('v2', 'およそ', S2) - 0.2), sw=7)
        td = at('v2', '家の', S2)
        if t > td: alpha_text(im, (540, 600), 'ドアより 40cm 高い', Fo(90), CY, ap(t, td), sw=4)
        if t > ti: alpha_text(im, (540, 1760), '生け垣の上を 白い帽子だけが…', Fo(56), WHITE, ap(t, ti), sw=4)
        return fin(im, M.credit('hss1.jpg'))
    if t < END0:
        u = (t - S3) / max(1, END0 - S3)
        im = ph('ksr1.jpg', u, 0.6, z0=1.2, z1=1.4); R.fog(im, t, 0.2); band(im, 200, 760, 0.45)
        alpha_text(im, (540, 320), 'でも 1位は', Fo(100), WHITE, ap(t, S3), sw=4)
        alpha_text(im, (540, 520), '地図にない 駅', Fo(130), ACC, ap(t, at('v3', '地図', S3) - 0.2), sw=6)
        M.sign(im, 540, 1150, 400, ap(t, S3 + 0.6))
        return fin(im, M.credit('ksr1.jpg'))
    im = R.darkbg(W, H, (14, 16, 34)).copy()
    alpha_text(im, (540, 380), '日本の都市伝説', Fo(110), WHITE, ap(t, END0), sw=5); alpha_text(im, (540, 560), '20選', Fo(150), ACC, ap(t, END0 + 0.15), sw=6)
    if t < TH:
        for i, nm in enumerate(['knk1.jpg', 'yag1.jpg', 'kdn1.jpg', 'jgy1.jpg', 'gif1.jpg', 'zas1.jpg']):
            a = ap(t, END0 + 0.3 + i * 0.3, 0.3)
            if a > 0: x = 60 + (i % 3) * 330; y = 720 + (i // 3) * 200; im.paste(M.thumb(nm, 300, 169), (x, y), Image.new('L', (300, 169), int(255 * a)))
        alpha_text(im, (540, 1300), '全部は 本編で', Fo(100), WHITE, ap(t, TC + 0.3), sw=5)
    else:
        th = Image.open(f'{G}/tdj_thumb.jpg').resize((680, 383)); a = ap(t, TH, 0.3); d = ImageDraw.Draw(im, 'RGBA')
        d.rectangle((0, 1000, W, 1680), fill=(0, 0, 0, int(160 * a)))
        d.rounded_rectangle((540 - 350, 1060 - 8, 540 + 350, 1060 + 383 + 8), 14, fill=(245, 246, 250, int(255 * a)))
        im.paste(th, (200, 1060), Image.new('L', (680, 383), int(255 * a))); alpha_text(im, (540, 1560), '↓ 続きは本編で', Fo(80), WHITE, a, sw=4)
    return fin(im)
if __name__ == '__main__':
    if len(sys.argv) > 1:
        ts = [0.0, 1.0, S1 + 1, S1 + 3, S2 + 1, S2 + 6, S3 + 0.8, S3 + 3, END0 + 1, TC + 2.5, TH + 1.2, dur - 0.1]
        sh = Image.new('RGB', (6 * 360, 2 * 640))
        for i, tt in enumerate(ts): sh.paste(frame(tt).convert('RGB').resize((360, 640)), ((i % 6) * 360, (i // 6) * 640))
        sh.save(f'{G}/still/short.jpg', quality=85); print(dur); sys.exit()
    json.dump({'dur': dur, 'cues': CUES, 'S': [S1, S2, S3, END0, TC, TH]}, open(f'{G}/s_meta.json', 'w'))
    p = R.writer(f'{G}/s_video.mp4', W, H)
    for i in range(int(round(dur * 30))): p.stdin.write(frame(i / 30).convert('RGB').tobytes())
    p.stdin.close(); p.wait(); print('short', dur)
