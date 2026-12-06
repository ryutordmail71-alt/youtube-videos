"""縦型ショート：世界一長い船を立てたら東京タワーより高い？→高い！458m（+125m）→横須賀生まれ→重さは何倍？（本編で）"""
import json, math, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
import prnd as R
from prnd import Fo, Fb, PALE, ICE, ease, fade, kb, vignette, alpha_text
import sscn as M
import pcont as C
W, H = 1080, 1920; G = '/home/claude/shp'; D = json.load(open(f'{G}/dur.json'))
RED2, ORG, LIME, BLUE = M.RED2, M.ORG, M.LIME, M.BLUE; WHITE = (255, 255, 255)
def at(key, sub, t0): s = C.NAR[key]; return t0 + D[key] * s.index(sub) / len(s)
S1 = 0.1 + D['vhook'] + 1.2; S1B = S1 + D['v1'] + 1.2; S3 = S1B + D['v1b'] + 1.2; END0 = S3 + D['v3'] + 1.4
TC = END0 + 0.1; TH = TC + D['vcta'] + 0.2; dur = TH + 2.8
CUES = [(0.1, 'vhook'), (S1, 'v1'), (S1B, 'v1b'), (S3, 'v3'), (TC, 'vcta')]
def ap(t, t0, d=0.35): return ease((t - t0) / d)
def fin(im, cap=None):
    vignette(im, 0.45); d = ImageDraw.Draw(im, 'RGBA')
    if cap: d.text((W - 20, 30), cap, font=Fb(20), fill=(225, 228, 235), anchor='ra', stroke_width=2, stroke_fill=(0, 0, 0))
    d.text((W / 2, H - 52), '※実データをもとにした、単純化した空想のシミュレーションです', font=Fb(24), fill=(215, 218, 225), anchor='ms', stroke_width=2, stroke_fill=(0, 0, 0))
    d.text((W / 2, H - 18), '船の長さを高さとして比べた目安（Wikipedia "Seawise Giant" ほか）', font=Fb(24), fill=(215, 218, 225), anchor='ms', stroke_width=2, stroke_fill=(0, 0, 0)); return im
def ph(name, u, bright=0.85, **kw):
    kw.setdefault('blue', 0.0); kw.setdefault('sat', 1.0); return kb(name, W, H, u, bright=bright, **kw).copy()
def dark(): return R.darkbg(W, H, (10, 22, 38)).copy().convert('RGB')
TT = Image.open(f'{G}/th/tt_cut.png'); SG = Image.open(f'{G}/th/sg_cut.png').rotate(90, expand=True, resample=Image.BICUBIC)
def pair(im, gy, sc, t, grow=1.0, hide=False):
    th = int(333 * sc); tw = TT.resize((int(TT.width * th / TT.height), th)); im.paste(tw, (300 - tw.width // 2, gy - th), tw)
    sh = int(458 * sc * grow)
    if sh > 4:
        s = SG.resize((int(SG.width * 458 * sc / SG.height * 1.7), int(458 * sc))); s = s.crop((0, s.height - sh, s.width, s.height)); im.paste(s, (760 - s.width // 2, gy - sh), s)
    if hide:
        cov = Image.new('L', (W, H), 0); ImageDraw.Draw(cov).rectangle((520, 0, W, gy - th + 40), fill=255); im.paste(R.darkbg(W, H, (10, 22, 38)), (0, 0), cov.filter(ImageFilter.GaussianBlur(30)))
def frame(t):
    gy = 1650; sc = 2.0
    if t < S1:
        im = dark(); M.ground(im, gy); pair(im, gy, sc, t, 0.15 + 0.85 * ease(t / 1.6), hide=True)
        alpha_text(im, (540, 170), '世界一長い船を', Fo(100), WHITE, 1.0, sw=5); alpha_text(im, (540, 330), '立てたら', Fo(130), WHITE, 1.0, sw=6)
        alpha_text(im, (540, 520), 'タワーより高い？', Fo(120), RED2, 1.0, sw=6)
        alpha_text(im, (300, gy - 333 * sc - 60), '東京タワー 333m', Fo(54), (200, 225, 255), 1.0, sw=4)
        alpha_text(im, (800, 1000 + 20 * math.sin(t * 3)), '？', Fo(260), ORG, ap(t, 0.6), sw=6)
        if t > 2.2: alpha_text(im, (800, 1250), '全長は？', Fo(70), WHITE, ap(t, 2.2), sw=4)
        return fin(im)
    if t < S1B:
        im = dark(); M.ground(im, gy); g = ease((t - S1 - 0.3) / 1.6); pair(im, gy, sc, t, g)
        alpha_text(im, (540, 160), '答えは 高い！', Fo(120), RED2, ap(t, S1), sw=6)
        alpha_text(im, (300, gy - 333 * sc - 60), '333m', Fo(64), (200, 225, 255), 1.0, sw=4)
        if g > 0.98:
            alpha_text(im, (760, gy - 458 * sc - 60), '458m', Fo(90), WHITE, 1.0, sw=5)
            d = ImageDraw.Draw(im, 'RGBA'); y0 = gy - 333 * sc
            for x in range(150, 980, 30): d.line((x, y0, x + 16, y0), fill=(255, 255, 255, 220), width=4)
            a = ap(t, at('v1', 'タワーより', S1)); d.line((930, gy - 458 * sc, 930, y0), fill=RED2 + (int(255 * a),), width=8)
            alpha_text(im, (540, 470), 'タワーより +125m', Fo(96), RED2, a, sw=5)
            alpha_text(im, (300, 900), 'タワーの', Fo(60), WHITE, ap(t, at('v1', 'タワーより', S1) + 1.6), sw=4); alpha_text(im, (300, 1000), '約1.4倍', Fo(90), ORG, ap(t, at('v1', 'タワーより', S1) + 1.6), sw=5)
        alpha_text(im, (540, 330), 'シーワイズ・ジャイアント（史上最長の船）', Fo(46), PALE, ap(t, S1 + 0.8), sw=3)
        return fin(im)
    if t < S3:
        im = ph('sg1.jpg', (t - S1B) / 6, 0.75, z0=1.2, z1=1.35)
        alpha_text(im, (540, 300), 'しかも', Fo(90), WHITE, ap(t, S1B), sw=5)
        alpha_text(im, (540, 470), '日本の横須賀で', Fo(110), WHITE, ap(t, S1B + 0.3), sw=6); alpha_text(im, (540, 640), '造られた', Fo(140), RED2, ap(t, at('v1b', '造られた', S1B)), sw=7)
        M.fact(im, '1979年完成・追浜の造船所', ap(t, S1B + 1.0), 0, 1450, 58, WHITE, ORG, center=True)
        return fin(im, M.cap('sg1.jpg'))
    if t < END0:
        im = dark(); d = ImageDraw.Draw(im, 'RGBA')
        alpha_text(im, (540, 300), 'でも 本当にすごいのは', Fo(80), WHITE, ap(t, S3), sw=5); alpha_text(im, (540, 450), '別の数字', Fo(130), RED2, ap(t, S3 + 0.3), sw=6)
        tq = at('v3', '重さは', S3)
        if t > tq:
            alpha_text(im, (540, 700), '重さは 東京タワーの', Fo(80), WHITE, ap(t, tq), sw=5); alpha_text(im, (540, 860), '何倍？', Fo(150), ORG, ap(t, tq + 0.4), sw=7)
            n = int(96 * fade((t - tq) / (END0 - tq)))
            for i in range(n):
                r, c = divmod(i, 12); M.tower(im, 100 + c * 80, 1080 + r * 80 + 64, 64, 1.0)
            alpha_text(im, (540, 1800), f'タワー {n}本… まだまだ', Fo(56), PALE, ap(t, tq + 0.8), sw=3)
        return fin(im)
    im = ph('sg1.jpg', 1.0, 0.25, blur=8, z0=1.3, z1=1.3)
    alpha_text(im, (540, 480), '重さは 何倍？', Fo(110), WHITE, ap(t, END0), sw=5); alpha_text(im, (540, 650), '続きは本編で', Fo(130), RED2, ap(t, END0 + 0.15), sw=6)
    th = Image.open(f'{G}/shp_thumb.jpg').resize((680, 383)); a = ap(t, TH - 0.3, 0.3) if t > TH - 0.3 else 0; d = ImageDraw.Draw(im, 'RGBA')
    if a > 0:
        d.rectangle((0, 1000, W, 1680), fill=(0, 0, 0, int(160 * a)))
        d.rounded_rectangle((540 - 350, 1060 - 8, 540 + 350, 1060 + 383 + 8), 14, fill=(245, 246, 250, int(255 * a)))
        im.paste(th, (200, 1060), Image.new('L', (680, 383), int(255 * a))); alpha_text(im, (540, 1560 + 18 * math.sin(t * 6)), '↓ 続きは本編で', Fo(80), WHITE, a, sw=4)
        g = (t * 1.5) % 1.0; d.rounded_rectangle((540 - 350 - 30 * g, 1052 - 30 * g, 540 + 350 + 30 * g, 1451 + 30 * g), 20, outline=(255, 70, 60, int(255 * a * (1 - g))), width=6)
    return fin(im)
if __name__ == '__main__':
    if len(sys.argv) > 1:
        ts = [0.0, 2.5, S1 + 0.8, S1 + 4.0, S1B + 0.5, S1B + 3.0, S3 + 1, S3 + 4.5, END0 + 0.5, TH + 0.2, dur - 1, dur - 0.1]
        sh = Image.new('RGB', (6 * 360, 2 * 640))
        for i, tt in enumerate(ts): sh.paste(frame(tt).convert('RGB').resize((360, 640)), ((i % 6) * 360, (i // 6) * 640))
        sh.save(f'{G}/still/short.jpg', quality=85); print(dur); sys.exit()
    json.dump({'dur': dur, 'cues': CUES, 'S': [S1, S1B, S3, END0, TC, TH]}, open(f'{G}/s_meta.json', 'w'))
    p = R.writer(f'{G}/s_video.mp4', W, H)
    for i in range(int(round(dur * 30))): p.stdin.write(frame(i / 30).convert('RGB').tobytes())
    p.stdin.close(); p.wait(); print('short', dur)
