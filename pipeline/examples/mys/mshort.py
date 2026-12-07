"""縦型ショート：問い「宇宙のうち、正体がわかっているのは何％？」→ 星も地球もあなたも → 答え5%（95%は暗黒物質と暗黒エネルギー）→ 72秒の信号も → 本編へ"""
import json, sys, math
from PIL import Image, ImageDraw, ImageFilter
import prnd as R
from prnd import Fo, Fb, BE, ease, kb, vignette, alpha_text
import pcont as C
import mscn as M
W, H = 1080, 1920; G = '/home/claude/mys'; D = json.load(open(f'{G}/dur.json'))
ACC = M.ACC; WHITE = M.WHITE; CY = M.CY; GREY = M.GREY; GOLDY = (255, 214, 150)
def at(key, sub, t0): s = C.NAR[key]; return t0 + D[key] * s.index(sub) / len(s)
S1 = 0.1 + D['vhook'] + 1.2; S2 = S1 + D['v1'] + 0.35; S3 = S2 + D['v2'] + 0.35; END0 = S3 + D['v3'] + 0.4
TC = END0 + 0.1; TH = TC + D['vcta'] + 0.2; dur = TH + 2.3
CUES = [(0.1, 'vhook'), (S1, 'v1'), (S2, 'v2'), (S3, 'v3'), (TC, 'vcta')]
def ap(t, t0, d=0.35): return ease((t - t0) / d)
def fin(im, cap=None):
    vignette(im, 0.55); d = ImageDraw.Draw(im, 'RGBA')
    if cap: d.text((W - 20, 40), cap, font=Fb(22), fill=(225, 228, 235), anchor='rm', stroke_width=2, stroke_fill=(0, 0, 0))
    d.text((W / 2, H - 52), '※実データをもとにした紹介です', font=Fb(24), fill=(215, 218, 225), anchor='ms', stroke_width=2, stroke_fill=(0, 0, 0))
    d.text((W / 2, H - 18), '数字は NASA（Planck の観測）による', font=Fb(24), fill=(215, 218, 225), anchor='ms', stroke_width=2, stroke_fill=(0, 0, 0)); return im
def ph(name, u, bright=0.85, **kw):
    kw.setdefault('blue', 0.08); return kb(name, W, H, u, bright=bright, **kw).copy()
def band(im, y0, y1, a=0.55):
    d = ImageDraw.Draw(im, 'RGBA'); d.rectangle((0, y0, W, y1), fill=(0, 0, 0, int(255 * a)))
_E = {}
def earth(dd):
    if dd not in _E:
        import numpy as np
        im = Image.open(f'{G}/ph/earth.jpg').convert('RGB'); a = np.asarray(im).astype(float).mean(2); ys, xs = np.where(a > 25)
        im = im.crop((xs.min(), ys.min(), xs.max(), ys.max())).resize((dd, dd), Image.LANCZOS)
        m = Image.new('L', (dd, dd), 0); ImageDraw.Draw(m).ellipse((2, 2, dd - 2, dd - 2), fill=255); _E[dd] = (im, m)
    return _E[dd]
def frame(t):
    if t < S1:
        im = ph('xdf.jpg', t / S1, 0.8, z0=1.0, z1=1.15); band(im, 150, 880, 0.45)
        alpha_text(im, (540, 260), '宇宙のうち', Fo(110), WHITE, 1.0, sw=5)
        alpha_text(im, (540, 430), '正体がわかっているのは', Fo(84), WHITE, 1.0, sw=5)
        alpha_text(im, (540, 680), '何％？', Fo(220), ACC, 1.0, sw=8)
        e, m = earth(420); im.paste(e, (330, 1050), m)
        if t > 2.2: alpha_text(im, (540, 1620), '予想してみて！', Fo(80), CY, ap(t, 2.2), sw=4)
        return fin(im, '写真：NASA（ハッブル望遠鏡・地球 as17-148-22727）')
    if t < S2:
        im = ph('dm2.jpg', (t - S1) / (S2 - S1), 0.7, z0=1.1, z1=1.3); band(im, 150, 1000, 0.45)
        for i, (cue, s) in enumerate((('星も', '星'), ('地球も', '＋ 地球'), ('あなたの', '＋ あなたの体'))):
            tt = at('v1', cue, S1); alpha_text(im, (540, 280 + i * 190), s, Fo(120), WHITE, ap(t, tt - 0.1), sw=5)
        alpha_text(im, (540, 860), '知っている物質 ぜんぶで？', Fo(70), CY, ap(t, at('v1', '知って', S1)), sw=4)
        return fin(im, M.credit('dm2.jpg'))
    if t < S3:
        im = ph('xdf.jpg', (t - S2) / (S3 - S2), 0.55, z0=1.2, z1=1.35, blur=4)
        g = ease((t - S2) / 1.6)
        tdm = at('v2', '暗黒物質', S2); g2 = ease((t - tdm) / 1.2) if t > tdm else 0.0
        M.donut(im, 540, 1150, 380, [(0.049, GOLDY, ''), (0.268 + 0.683 * (1 - g2) * g, (110, 90, 210), ''), (0.683 * g2, (255, 100, 80), ''), (0.951 * (1 - g), (40, 44, 80), '')], 1.0)
        if g2 > 0:
            alpha_text(im, (930, 980), '暗黒物質', Fo(44), (180, 170, 255), g2, sw=3); alpha_text(im, (930, 1040), '27%', BE(80), (180, 170, 255), g2, sw=0)
            alpha_text(im, (215, 1420), '暗黒エネルギー', Fo(44), (255, 140, 120), g2, sw=3); alpha_text(im, (215, 1480), '68%', BE(80), (255, 140, 120), g2, sw=0)
        tq = at('v2', '正体は', S2)
        if t > tq: alpha_text(im, (540, 1760), '正体は だれにも わからない', Fo(58), WHITE, ap(t, tq), sw=4)
        e, m = earth(250); im.paste(e, (415, 1025), m)
        if t > tq:
            a = ap(t, tq, 0.4); alpha_text(im, (720, 800), '← あなたは ここ', Fo(46), GOLDY, a, anchor='lm', sw=4)
            for k, (x, y) in enumerate(((860, 1250), (260, 1150), (520, 1480))): alpha_text(im, (x, y), '？', Fo(110), WHITE, ap(t, tq + 0.4 + k * 0.4, 0.3), sw=5)
        alpha_text(im, (540, 260), '答えは', Fo(90), WHITE, ap(t, S2), sw=4)
        alpha_text(im, (540, 470), 'たった 5%', Fo(190), GOLDY, ap(t, at('v2', 'たった', S2) - 0.2), sw=7)
        t95 = at('v2', '残り', S2)
        if t > t95: alpha_text(im, (540, 660), '残り95%は 正体不明', Fo(84), ACC, ap(t, t95), sw=4)
        if t > at('v2', '暗黒物質', S2): alpha_text(im, (540, 1660), '暗黒物質 ＋ 暗黒エネルギー', Fo(66), WHITE, ap(t, at('v2', '暗黒物質', S2)), sw=4)
        return fin(im, M.credit('xdf.jpg'))
    if t < END0:
        u = (t - S3) / max(1, END0 - S3)
        im = ph('wow2.jpg', u, 0.6, z0=1.2, z1=1.4); band(im, 200, 900, 0.45)
        alpha_text(im, (540, 320), 'ほかにも', Fo(90), WHITE, ap(t, S3), sw=4)
        alpha_text(im, (540, 520), '72秒だけ届いた', Fo(120), ACC, ap(t, at('v3', '七十二', S3) - 0.2), sw=6)
        alpha_text(im, (540, 700), '宇宙からの信号', Fo(110), WHITE, ap(t, at('v3', '七十二', S3) + 0.4), sw=5)
        alpha_text(im, (540, 880), '二度と来ない', Fo(90), CY, ap(t, at('v3', '二度と', S3)), sw=4)
        wv = Image.open(f'{G}/ph/wow1.jpg').convert('RGB'); wv.thumbnail((560, 560)); a = ap(t, S3 + 0.6)
        if a > 0: im.paste(wv, (540 - wv.width // 2, 1100), Image.new('L', wv.size, int(255 * a)))
        return fin(im, M.credit('wow2.jpg'))
    im = R.darkbg(W, H, (14, 16, 34)).copy()
    alpha_text(im, (540, 380), '今も解けない謎', Fo(110), WHITE, ap(t, END0), sw=5); alpha_text(im, (540, 560), '20選', Fo(150), ACC, ap(t, END0 + 0.15), sw=6)
    if t < TH:
        for i, nm in enumerate(['sto1.jpg', 'naz1.jpg', 'dog1.jpg', 'gob1.jpg', 'pha1.jpg', 'iwa1.jpg']):
            a = ap(t, END0 + 0.3 + i * 0.3, 0.3)
            if a > 0: x = 60 + (i % 3) * 330; y = 720 + (i // 3) * 200; im.paste(M.thumb(nm, 300, 169), (x, y), Image.new('L', (300, 169), int(255 * a)))
        alpha_text(im, (540, 1300), '全部は 本編で', Fo(100), WHITE, ap(t, TC + 0.3), sw=5)
    else:
        th = Image.open(f'{G}/mys_thumb.jpg').resize((680, 383)); a = ap(t, TH, 0.3); d = ImageDraw.Draw(im, 'RGBA')
        d.rectangle((0, 1000, W, 1680), fill=(0, 0, 0, int(160 * a)))
        d.rounded_rectangle((540 - 350, 1060 - 8, 540 + 350, 1060 + 383 + 8), 14, fill=(245, 246, 250, int(255 * a)))
        im.paste(th, (200, 1060), Image.new('L', (680, 383), int(255 * a))); alpha_text(im, (540, 1560), '↓ 続きは本編で', Fo(80), WHITE, a, sw=4)
    return fin(im)
if __name__ == '__main__':
    if len(sys.argv) > 1:
        ts = [0.0, 1.0, S1 + 1, S1 + 3, S2 + 1, S2 + 6, S3 + 0.8, S3 + 3.5, END0 + 1, TC + 2.5, TH + 1.2, dur - 0.1]
        sh = Image.new('RGB', (6 * 360, 2 * 640))
        for i, tt in enumerate(ts): sh.paste(frame(tt).convert('RGB').resize((360, 640)), ((i % 6) * 360, (i // 6) * 640))
        sh.save(f'{G}/still/short.jpg', quality=85); print(dur); sys.exit()
    json.dump({'dur': dur, 'cues': CUES, 'S': [S1, S2, S3, END0, TC, TH]}, open(f'{G}/s_meta.json', 'w'))
    p = R.writer(f'{G}/s_video.mp4', W, H)
    for i in range(int(round(dur * 30))): p.stdin.write(frame(i / 30).convert('RGB').tobytes())
    p.stdin.close(); p.wait(); print('short', dur)
