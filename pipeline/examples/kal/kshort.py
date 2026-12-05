"""縦型ショート：46億年を1年に→人類は何時？→23:26→恐竜は12/26・人類は最後の34分→本当にすごいのはあなたの一生の長さ（本編で）"""
import json, math, sys
import numpy as np
from PIL import Image, ImageDraw
import prnd as R
from prnd import Fo, Fb, BE, PALE, GREY, ICE, ease, fade, kb, vignette, alpha_text
import kscn as M
import kdraw as K
import pcont as C
W, H = 1080, 1920; G = '/home/claude/kal'; D = json.load(open(f'{G}/dur.json'))
WHITE, RED2, ORG, LIME, BLUE = K.WHITE, K.RED2, K.ORG, K.LIME, K.BLUE
M.W, M.H = W, H
def at(key, sub, t0): s = C.NAR[key]; return t0 + D[key] * s.index(sub) / len(s)
S1 = 0.1 + D['vhook'] + 1.5; S1B = S1 + D['v1'] + 1.9; S3 = S1B + D['v1b'] + 2.0; END0 = S3 + D['v3'] + 1.8
TC = END0 + 0.1; TH = TC + D['vcta'] + 0.2; dur = TH + 2.8
CUES = [(0.1, 'vhook'), (S1, 'v1'), (S1B, 'v1b'), (S3, 'v3'), (TC, 'vcta')]
def ap(t, t0, d=0.35): return ease((t - t0) / d)
def fin(im, cap=None):
    vignette(im, 0.45); d = ImageDraw.Draw(im, 'RGBA')
    if cap: d.text((W - 20, 30), cap, font=Fb(20), fill=(225, 228, 235), anchor='ra', stroke_width=2, stroke_fill=(0, 0, 0))
    d.text((W / 2, H - 52), '※実データをもとにした、単純化した空想のシミュレーションです', font=Fb(24), fill=(215, 218, 225), anchor='ms', stroke_width=2, stroke_fill=(0, 0, 0))
    d.text((W / 2, H - 18), '地球の年齢 46億年として計算。年代は研究にもとづく目安', font=Fb(24), fill=(215, 218, 225), anchor='ms', stroke_width=2, stroke_fill=(0, 0, 0)); return im
def ph(name, u, bright=0.85, **kw):
    kw.setdefault('blue', 0.0); kw.setdefault('sat', 1.0); return kb(name, W, H, u, bright=bright, **kw).copy()
def dark(): return R.darkbg(W, H, (14, 20, 36)).copy().convert('RGB')
def ybar(im, u, a=1.0, marks=()): K.yearbar(im, 50, 1560, 980, 52, u, a, marks=marks)
def frame(t):
    if t < S1:
        im = ph('earth1.jpg', t / 8, 0.95, z0=1.0, z1=1.12); d = ImageDraw.Draw(im, 'RGBA'); d.rectangle((0, 0, W, 700), fill=(0, 0, 0, 140))
        alpha_text(im, (540, 150), '地球の 46億年を', Fo(96), WHITE, 1.0, sw=5); alpha_text(im, (540, 300), '1年にすると', Fo(110), WHITE, 1.0, sw=6)
        alpha_text(im, (540, 500), '人類は 何時？', Fo(150), RED2, 1.0, sw=7)
        u = ease(min(1, max(0, t - 0.4) / max(1, S1 - 1.2)))
        dd = K.date_of(u); K.calpage(im, 540, 1180, 420, dd.month, dd.day, a=1.0)
        ybar(im, u, 1.0)
        return fin(im, M.cap('earth1.jpg'))
    if t < S1B:
        im = ph('crowd1.jpg', (t - S1) / 6, 0.5, z0=1.0, z1=1.12)
        alpha_text(im, (540, 200), '答えは', Fo(90), WHITE, ap(t, S1), sw=5)
        alpha_text(im, (540, 360), '12月31日 夜', Fo(110), WHITE, ap(t, S1 + 0.2), sw=6)
        u = ease(min(1, max(0, t - S1) / 2.0)); hh = (10 + 40 / 60) + ((23 + 26 / 60) - (10 + 40 / 60)) * u; _tm = hh * 60 + 1e-6; Hh = int(_tm // 60); Mm = _tm - Hh * 60
        K.clock(im, 540, 820, 300, Hh, Mm, a=1.0, hi=(26, 60, RED2) if u >= 1 else None)
        K.digital(im, 540, 1300, f'{Hh:02d}:{int(Mm):02d}', 230, 1.0, RED2 if u >= 1 else WHITE)
        return fin(im, M.cap('crowd1.jpg'))
    if t < S3:
        im = ph('skel1.jpg', (t - S1B) / 7, 0.45, z0=1.1, z1=1.2)
        t1 = at('v1b', '人類', S1B)
        K.calpage(im, 540, 480, 520, 12, 26, '18:18', a=ap(t, S1B))
        alpha_text(im, (540, 860), '恐竜が消えた', Fo(110), ORG, ap(t, S1B + 0.3), sw=6)
        if t > t1:
            alpha_text(im, (540, 1080), '人類は 最後の', Fo(90), WHITE, ap(t, t1), sw=5); alpha_text(im, (540, 1250), '34分だけ', Fo(160), RED2, ap(t, t1 + 0.3), sw=7)
        ybar(im, 1.0, 1.0, marks=[(K.u_of(12, 26), '', ORG)])
        return fin(im, M.cap('skel1.jpg'))
    if t < END0:
        im = ph('crowd1.jpg', (t - S3) / 6, 0.3, blur=3, z0=1.2, z1=1.3)
        alpha_text(im, (540, 560), 'でも 本当にすごいのは', Fo(84), WHITE, ap(t, S3), sw=5)
        alpha_text(im, (540, 800), 'あなたの一生', Fo(150), RED2, ap(t, at('v3', 'あなた', S3)), sw=7)
        alpha_text(im, (540, 1000), 'の長さ', Fo(110), WHITE, ap(t, at('v3', 'あなた', S3) + 0.3), sw=6)
        alpha_text(im, (540, 1250), '何秒？', Fo(170), ORG, ap(t, at('v3', '長さ', S3)), sw=7)
        return fin(im, M.cap('crowd1.jpg'))
    im = ph('earth1.jpg', 1.0, 0.25, blur=8, z0=1.3, z1=1.3)
    alpha_text(im, (540, 480), 'あなたの一生は 何秒？', Fo(96), WHITE, ap(t, END0), sw=5); alpha_text(im, (540, 650), '続きは本編で', Fo(130), RED2, ap(t, END0 + 0.15), sw=6)
    th = Image.open(f'{G}/kal_thumb.jpg').resize((680, 383)); a = ap(t, TH - 0.3, 0.3) if t > TH - 0.3 else 0; d = ImageDraw.Draw(im, 'RGBA')
    if a > 0:
        d.rectangle((0, 1000, W, 1680), fill=(0, 0, 0, int(160 * a)))
        d.rounded_rectangle((540 - 350, 1060 - 8, 540 + 350, 1060 + 383 + 8), 14, fill=(245, 246, 250, int(255 * a)))
        im.paste(th, (200, 1060), Image.new('L', (680, 383), int(255 * a))); alpha_text(im, (540, 1560 + 18 * math.sin(t * 6)), '↓ 続きは本編で', Fo(80), WHITE, a, sw=4)
        g = (t * 1.5) % 1.0; d.rounded_rectangle((540 - 350 - 30 * g, 1052 - 30 * g, 540 + 350 + 30 * g, 1451 + 30 * g), 20, outline=(255, 70, 60, int(255 * a * (1 - g))), width=6)
    return fin(im)
if __name__ == '__main__':
    if len(sys.argv) > 1:
        ts = [0.0, 3.5, S1 + 0.8, S1 + 3.0, S1B + 0.5, S1B + 5.0, S3 + 1, S3 + 3.5, END0 + 0.5, TH + 0.2, dur - 0.1, dur - 1]
        sh = Image.new('RGB', (6 * 360, 2 * 640))
        for i, tt in enumerate(ts): sh.paste(frame(tt).convert('RGB').resize((360, 640)), ((i % 6) * 360, (i // 6) * 640))
        sh.save(f'{G}/still/short.jpg', quality=85); print(dur); sys.exit()
    json.dump({'dur': dur, 'cues': CUES, 'S': [S1, S1B, S3, END0, TC, TH]}, open(f'{G}/s_meta.json', 'w'))
    p = R.writer(f'{G}/s_video.mp4', W, H)
    for i in range(int(round(dur * 30))): p.stdin.write(frame(i / 30).convert('RGB').tobytes())
    p.stdin.close(); p.wait(); print('short', dur)
