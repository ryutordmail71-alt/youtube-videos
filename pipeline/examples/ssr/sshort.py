"""縦型ショート：問い「フンコロガシは体重の何倍を引っぱれる？」→ 答え 1,141倍 → でも2位 → 本編へ"""
import json, sys
from PIL import Image, ImageDraw
import prnd as R
from prnd import Fo, Fb, ease, fade, kb, vignette, alpha_text
import pcont as C
R.PH = '/home/claude/ssr/ph'
import sscn as M
W, H = 1080, 1920; G = '/home/claude/ssr'; D = json.load(open(f'{G}/dur.json'))
ACC = M.ACC; WHITE = M.WHITE; CY = M.CY
def at(key, sub, t0): s = C.NAR[key]; return t0 + D[key] * s.index(sub) / len(s)
S1 = 0.1 + D['vhook'] + 0.5; S2 = S1 + D['v1'] + 0.4; S3 = S2 + D['v2'] + 0.5; END0 = S3 + D['v3'] + 0.5
TC = END0 + 0.1; TH = TC + D['vcta'] + 0.2; dur = TH + 2.3
CUES = [(0.1, 'vhook'), (S1, 'v1'), (S2, 'v2'), (S3, 'v3'), (TC, 'vcta')]
def ap(t, t0, d=0.35): return ease((t - t0) / d)
def fin(im, cap=None):
    vignette(im, 0.6); d = ImageDraw.Draw(im, 'RGBA')
    if cap: d.text((W - 20, 40), cap, font=Fb(22), fill=(225, 228, 235), anchor='rm', stroke_width=2, stroke_fill=(0, 0, 0))
    d.text((W / 2, H - 52), '※実データをもとにした、単純化した空想のシミュレーションです', font=Fb(24), fill=(215, 218, 225), anchor='ms', stroke_width=2, stroke_fill=(0, 0, 0))
    d.text((W / 2, H - 18), '「人間なら」は単純な比例計算の目安', font=Fb(24), fill=(215, 218, 225), anchor='ms', stroke_width=2, stroke_fill=(0, 0, 0)); return im
def ph(name, u, bright=0.85, **kw):
    kw.setdefault('blue', 0.05); return kb(name, W, H, u, bright=bright, **kw).copy()
def band(im, y0, y1, a=0.55):
    d = ImageDraw.Draw(im, 'RGBA'); d.rectangle((0, y0, W, y1), fill=(0, 0, 0, int(255 * a)))
def frame(t):
    if t < S1:
        im = ph('dung1.jpg', t / 8, 0.9, z0=1.15, z1=1.25, cx0=0.5, cx1=0.5); band(im, 150, 700)
        alpha_text(im, (540, 260), 'フンコロガシは', Fo(110), WHITE, 1.0, sw=5)
        alpha_text(im, (540, 430), '体重の 何倍を', Fo(120), WHITE, 1.0, sw=5)
        alpha_text(im, (540, 600), '引っぱれる？', Fo(140), ACC, 1.0, sw=6)
        return fin(im, M.credit('dung1.jpg'))
    if t < S2:
        ta = at('v1', 'アリは', S1)
        if t < ta: im = ph('beetle1.jpg', (t - S1) / 4, 0.85, z0=1.0, z1=1.1); nm, val, cap = 'カブトムシ', '100倍', M.credit('beetle1.jpg') + '　日本のカブトムシ'; t0 = S1
        else: im = ph('weaver2.jpg', (t - ta) / 4, 0.85, z0=1.0, z1=1.1); nm, val, cap = 'ツムギアリ', '100倍', M.credit('weaver2.jpg'); t0 = ta
        band(im, 1150, 1560)
        alpha_text(im, (540, 1240), nm, Fo(96), WHITE, ap(t, t0), sw=5); alpha_text(im, (540, 1430), '体重の' + val, Fo(140), WHITE, ap(t, t0 + 0.25), sw=6)
        alpha_text(im, (540, 260), 'ほかの力持ちは…', Fo(80), CY, 1.0, sw=4)
        return fin(im, cap)
    if t < S3:
        th = at('v2', '人間なら', S2)
        im = R.darkbg(W, H, (40, 18, 16)).copy(); sc = 1.0 + 0.08 * ease((t - S2) / 6)
        bt = Image.open(f'{R.PH}/dung2.jpg').convert('RGB'); bw = int(880 * sc); bh = int(bt.height * bw / bt.width); bt = bt.resize((bw, bh))
        im.paste(bt, ((W - bw) // 2, 1090 - bh // 2))
        alpha_text(im, (540, 260), 'フンコロガシの仲間', Fo(84), WHITE, ap(t, S2), sw=5)
        alpha_text(im, (540, 440), '体重の', Fo(100), WHITE, ap(t, at('v2', '体重', S2)), sw=5)
        alpha_text(im, (540, 640), '1,141倍', Fo(220), ACC, ap(t, at('v2', '体重', S2) + 0.3), sw=8)
        if t > th:
            a = ap(t, th); d = ImageDraw.Draw(im, 'RGBA'); d.rounded_rectangle((90, 1480, 990, 1710), 28, fill=(120, 20, 15, int(210 * a)), outline=ACC + (int(255 * a),), width=5)
            M.human(d, 190, 1680, 170, a); alpha_text(im, (590, 1545), '人間なら', Fo(54), (255, 210, 200), a, sw=0); alpha_text(im, (590, 1640), '80トンを引っぱる', Fo(72), WHITE, a, sw=0)
        return fin(im, M.credit('dung2.jpg'))
    if t < END0:
        im = ph('orib2.jpg', (t - S3) / 5, 0.35, blur=6, z0=1.1, z1=1.2)
        alpha_text(im, (540, 520), 'でも これで', Fo(100), WHITE, ap(t, S3), sw=5); alpha_text(im, (540, 700), '2位', Fo(240), ACC, ap(t, at('v3', '二位', S3) - 0.1), sw=8)
        alpha_text(im, (540, 1000), '1位は もっと小さな', Fo(84), WHITE, ap(t, at('v3', '一位', S3)), sw=5); alpha_text(im, (540, 1140), 'あの生き物', Fo(110), CY, ap(t, at('v3', 'あの', S3)), sw=5)
        return fin(im, M.credit('orib2.jpg'))
    im = ph('orib2.jpg', 0.9, 0.3, blur=8, z0=1.2, z1=1.2)
    alpha_text(im, (540, 420), '最強生物', Fo(130), WHITE, ap(t, END0), sw=5); alpha_text(im, (540, 590), 'ランキング20', Fo(110), ACC, ap(t, END0 + 0.15), sw=5)
    if t < TH:
        for i, nm in enumerate(['bear1.jpg', 'croc1.jpg', 'cheetah1.jpg', 'mantis1.jpg', 'tardi1.jpg', 'flea1.jpg']):
            a = ap(t, END0 + 0.2 + i * 0.12, 0.25)
            if a > 0: x = 60 + (i % 3) * 330; y = 720 + (i // 3) * 200; im.paste(M.thumb(nm, 300, 169), (x, y), Image.new('L', (300, 169), int(255 * a)))
        alpha_text(im, (540, 1300), '全部は 本編で', Fo(100), WHITE, ap(t, TC + 0.3), sw=5)
    else:
        th = Image.open(f'{G}/ssr_thumb.jpg').resize((680, 383)); a = ap(t, TH, 0.3); d = ImageDraw.Draw(im, 'RGBA')
        d.rectangle((0, 1000, W, 1680), fill=(0, 0, 0, int(160 * a)))
        d.rounded_rectangle((540 - 350, 1060 - 8, 540 + 350, 1060 + 383 + 8), 14, fill=(245, 246, 250, int(255 * a)))
        im.paste(th, (200, 1060), Image.new('L', (680, 383), int(255 * a))); alpha_text(im, (540, 1560), '↓ 続きは本編で', Fo(80), WHITE, a, sw=4)
    return fin(im, M.credit('orib2.jpg'))
if __name__ == '__main__':
    if len(sys.argv) > 1:
        ts = [0.0, 1.0, S1 + 1, S1 + 3.5, S2 + 1, S2 + 4.5, S3 + 0.8, S3 + 2.5, END0 + 1, TC + 2, TH + 1.2, dur - 0.1]
        sh = Image.new('RGB', (6 * 360, 2 * 640))
        for i, tt in enumerate(ts): sh.paste(frame(tt).convert('RGB').resize((360, 640)), ((i % 6) * 360, (i // 6) * 640))
        sh.save(f'{G}/still/short.jpg', quality=85); print(dur); sys.exit()
    json.dump({'dur': dur, 'cues': CUES, 'S': [S1, S2, S3, END0, TC, TH]}, open(f'{G}/s_meta.json', 'w'))
    p = R.writer(f'{G}/s_video.mp4', W, H)
    for i in range(int(round(dur * 30))): p.stdin.write(frame(i / 30).convert('RGB').tobytes())
    p.stdin.close(); p.wait(); print('short', dur)
