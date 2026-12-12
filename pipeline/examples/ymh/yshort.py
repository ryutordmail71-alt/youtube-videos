"""縦型ショート：あの世の入り口をふさぐ岩、動かすには何人？→千人（千引の岩）→いまも島根県に本当にある→本編へ"""
import json, math, sys
import numpy as np
from PIL import Image, ImageDraw
import prnd as R
R.PH = '/home/claude/ymh/ph'
from prnd import Fo, Fb, BE, PALE, GREY, ICE, ease, fade, kb, vignette, alpha_text, fog
import yscn as M
import pcont as C
import jmap as J
W, H = 1080, 1920; G = '/home/claude/ymh'; D = json.load(open(f'{G}/dur.json'))
RED2, PEACH, TEAL = M.RED2, M.PEACH, M.TEAL; WHITE = (255, 255, 255); ACC = (255, 70, 60)
def at(key, sub, t0): s = C.NAR[key]; return t0 + D[key] * s.index(sub) / len(s)
S1 = 0.1 + D['vhook'] + 0.9; S1B = S1 + D['v1'] + 2.4; S3 = S1B + D['v1b'] + 2.8; END0 = S3 + D['v3'] + 3.4
TC = END0 + 0.1; TH = TC + D['vcta'] + 0.3; dur = TH + 3.0
CUES = [(0.1, 'vhook'), (S1, 'v1'), (S1B, 'v1b'), (S3, 'v3'), (TC, 'vcta')]
def ap(t, t0, d=0.35): return ease((t - t0) / d)
def fin(im, cap, src=None):
    vignette(im, 0.5); d = ImageDraw.Draw(im, 'RGBA')
    if cap: d.text((W - 20, 30), M.cap(cap), font=Fb(22), fill=(225, 228, 235), anchor='ra', stroke_width=2, stroke_fill=(0, 0, 0))
    if src: d.text((W / 2, H - 92), src, font=Fb(24), fill=(200, 205, 215), anchor='ms', stroke_width=2, stroke_fill=(0, 0, 0))
    d.text((W / 2, H - 52), '※言い伝え・うわさをもとにした紹介です（神話は古事記より）', font=Fb(24), fill=(215, 218, 225), anchor='ms', stroke_width=2, stroke_fill=(0, 0, 0))
    d.text((W / 2, H - 18), '実在の場所の立ち入り禁止区域には入らないでください', font=Fb(24), fill=(215, 218, 225), anchor='ms', stroke_width=2, stroke_fill=(0, 0, 0)); return im
def bg(name, t, T, **kw): kw.setdefault('bright', 0.5); kw.setdefault('blue', 0.3); kw.setdefault('sat', 0.6); return kb(name + '.jpg', W, H, t / max(T, 1), **kw).copy()
def frame(t):
    if t < S1:
        im = bg('hira', t, S1, z0=1.0, z1=1.12, cx0=0.62, cx1=0.62, bright=0.55); im = fog(im, t, 0.18, (90, 110, 150))
        d = ImageDraw.Draw(im, 'RGBA'); d.rectangle((0, 0, W, 760), fill=(0, 0, 0, 150))
        alpha_text(im, (540, 170), 'あの世の入り口を', Fo(96), WHITE, 1.0, sw=5); alpha_text(im, (540, 320), 'ふさぐ岩', Fo(130), WHITE, 1.0, sw=6)
        alpha_text(im, (540, 540), '動かすには 何人？', Fo(120), ACC, 1.0, sw=7)
        return fin(im, 'hira', '黄泉比良坂（島根県松江市）')
    if t < S1B:
        im = R.darkbg(W, H, (14, 12, 20)).copy().convert('RGB'); a = ap(t, S1)
        alpha_text(im, (540, 330), '答えは', Fo(90), WHITE, a, sw=5)
        alpha_text(im, (540, 560), '千人', Fo(260), ACC, ap(t, S1 + 0.15), sw=8)
        n = int(1000 * ease((t - S1 - 0.2) / 2.6)); M.people(im, n, 115, 820, cols=40, step=22, a=ap(t, S1 + 0.2), k=0.8)
        alpha_text(im, (540, 1540), f'{n:,}人の力', Fo(80), WHITE, ap(t, S1 + 0.2), sw=4)
        return fin(im, None, '千人でやっと動く岩＝言い伝え')
    if t < S3:
        im = bg('for3', t - S1B, S3 - S1B, z0=1.2, z1=1.35, bright=0.25, blur=2); im = fog(im, t, 0.16, (80, 100, 140))
        u = ease((t - S1B) / 2.2); rk = M.rock(760); x = int(1300 - 760 * u); im.paste(rk, (x - 380, 520), rk)
        alpha_text(im, (540, 230), '千引の岩', Fo(150), WHITE, ap(t, S1B + 0.3), sw=7); alpha_text(im, (540, 370), 'ちびきのいわ', Fo(54), PALE, ap(t, S1B + 0.5), sw=3)
        t2 = at('v1b', '神様が', S1B); a = ap(t, t2)
        if a > 0:
            M.box(im, 60, 1270, 960, 330, a, RED2)
            alpha_text(im, (540, 1360), '神様が この岩で', Fo(70), WHITE, a, sw=0); alpha_text(im, (540, 1470), '黄泉の国からの道を ふさいだ', Fo(62), RED2, ap(t, t2 + 0.6), sw=0)
            alpha_text(im, (540, 1560), '（古事記の神話）', Fo(40), PALE, ap(t, t2 + 0.6), sw=0)
        t3 = at('v1b', '黄泉の国', S1B); b = ap(t, t3)
        if b > 0:
            gr = np.zeros((H, W, 4), np.uint8); gr[..., 3] = (np.clip(1 - np.arange(W) / (W * 0.45), 0, 1) ** 1.5 * 200 * b)[None, :].astype(np.uint8); im.paste((0, 0, 0), (0, 0), Image.fromarray(gr[..., 3]))
            M.R.glow(im, 1000, 870, 160, (255, 220, 170), int(110 * b))
            alpha_text(im, (40, 470), '← 黄泉の国', Fo(54), (170, 150, 200), b, sw=3, anchor='lm')
            alpha_text(im, (960, 470), 'この世 →', Fo(54), (255, 230, 190), b, sw=3, anchor='rm')
        e = ap(t, at('v1b', 'と語られて', S1B))
        if e > 0: alpha_text(im, (540, 1235), '「千人」は それほど大きい というたとえ', Fo(38), PALE, e, sw=3)
        c = ap(t, S1B + D['v1b'] + 0.6)
        if c > 0:
            M.box(im, 190, 1660, 700, 110, c, PEACH); alpha_text(im, (540, 1715), '約1300年前の本「古事記」より', Fo(44), WHITE, c, sw=0)
        return fin(im, 'for3', '岩の絵はイメージ')
    if t < END0:
        if t < S3 + 4.6:
            u = ease((t - S3) / 2.4); lo0 = 137.0 + (133.0 - 137.0) * u; la0 = 37.5 + (35.3 - 37.5) * u; s = 42 + (260 - 42) * u
            view = (round(lo0, 2), round(la0, 2), round(s)); im = J.jmap(W, H, *view)
            x, y = J.P(*M.SITE, W, H, *view); d = ImageDraw.Draw(im, 'RGBA'); d.ellipse((x - 16, y - 16, x + 16, y + 16), fill=RED2 + (255,), outline=WHITE + (255,), width=4)
            r = 24 + 50 * ((t * 0.9) % 1); d.ellipse((x - r, y - r, x + r, y + r), outline=RED2 + (int(220 * (1 - (t * 0.9) % 1)),), width=5)
            alpha_text(im, (x, y + 80), '島根県 松江市', Fo(60), WHITE, ap(t, S3 + 1.2), sw=4)
            alpha_text(im, (540, 300), 'しかも この坂', Fo(90), WHITE, ap(t, S3), sw=5); alpha_text(im, (540, 440), 'いまも 本当にある', Fo(100), ACC, ap(t, at('v3', '本当に', S3)), sw=6)
            return fin(im, None, '地図：dataofjapan/land')
        im = bg('hira', t - S3 - 3.2, END0 - S3 - 3.2, z0=1.0, z1=1.12, cx0=0.62, cx1=0.6, bright=0.62)
        alpha_text(im, (540, 300), '黄泉比良坂', Fo(150), WHITE, ap(t, S3 + 4.6), sw=7); alpha_text(im, (540, 450), 'よもつひらさか', Fo(60), PALE, ap(t, S3 + 4.8), sw=3)
        alpha_text(im, (540, 1500), 'いまも 森の中に', Fo(90), ACC, ap(t, S3 + 5.2), sw=5)
        return fin(im, 'hira')
    im = R.darkbg(W, H, (8, 12, 22)).copy().convert('RGB')
    alpha_text(im, (540, 420), 'いま どんな場所？', Fo(96), WHITE, ap(t, END0), sw=5); alpha_text(im, (540, 620), '続きは本編で', Fo(130), ACC, ap(t, END0 + 0.15), sw=6)
    th = Image.open(f'{G}/ymh_thumb.jpg').resize((680, 383)); a = ap(t, END0 + 0.8, 0.3) if t > END0 + 0.8 else 0; d = ImageDraw.Draw(im, 'RGBA')
    if a > 0:
        d.rectangle((0, 1000, W, 1680), fill=(0, 0, 0, int(160 * a)))
        d.rounded_rectangle((540 - 350, 1060 - 8, 540 + 350, 1060 + 383 + 8), 14, fill=(245, 246, 250, int(255 * a)))
        im.paste(th, (200, 1060), Image.new('L', (680, 383), int(255 * a))); alpha_text(im, (540, 1560 + 18 * math.sin(t * 6)), '↓ 続きは本編で', Fo(80), WHITE, a, sw=4)
        g = (t * 1.5) % 1.0; d.rounded_rectangle((540 - 350 - 30 * g, 1052 - 30 * g, 540 + 350 + 30 * g, 1451 + 30 * g), 20, outline=(255, 70, 60, int(255 * a * (1 - g))), width=6)
    alpha_text(im, (540, 820), '石碑・しめ縄・もうひとつの入り口', Fo(52), PALE, ap(t, END0 + 0.4), sw=3)
    return fin(im, None)
if __name__ == '__main__':
    if len(sys.argv) > 1:
        ts = [0.0, 2.0, S1 + 0.5, S1 + 2.5, S1B + 1.0, S1B + 5.0, S3 + 0.5, S3 + 2.5, S3 + 4.5, END0 + 0.3, TH + 0.2, dur - 0.1]
        sh = Image.new('RGB', (6 * 360, 2 * 640))
        for i, tt in enumerate(ts): sh.paste(frame(tt).convert('RGB').resize((360, 640)), ((i % 6) * 360, (i // 6) * 640))
        sh.save(f'{G}/still/short.jpg', quality=85); print(dur); sys.exit()
    json.dump({'dur': dur, 'cues': CUES, 'S': [S1, S1B, S3, END0, TC, TH]}, open(f'{G}/s_meta.json', 'w'))
    p = R.writer(f'{G}/s_video.mp4', W, H)
    for i in range(int(round(dur * 30))): p.stdin.write(frame(i / 30).convert('RGB').tobytes())
    p.stdin.close(); p.wait(); print('short', dur)
