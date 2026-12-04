"""縦型ショート：問い「ブラックホールに落ちたら、体はどうなる？」→ 答え スパゲッティ化 → 大きいと気づかない → 銀河の中心にも400万倍 → 本編へ"""
import json, sys, math
from PIL import Image, ImageDraw
import prnd as R
from prnd import Fo, Fb, ease, kb, vignette, alpha_text
import pcont as C
import uscn as M
W, H = 1080, 1920; G = '/home/claude/uch'; D = json.load(open(f'{G}/dur.json'))
ACC = M.ACC; WHITE = M.WHITE; CY = M.CY; GREY = M.GREY
def at(key, sub, t0): s = C.NAR[key]; return t0 + D[key] * s.index(sub) / len(s)
S1 = 0.1 + D['vhook'] + 0.5; S2 = S1 + D['v1'] + 0.4; S3 = S2 + D['v2'] + 0.4; END0 = S3 + D['v3'] + 0.5
TC = END0 + 0.1; TH = TC + D['vcta'] + 0.2; dur = TH + 2.3
CUES = [(0.1, 'vhook'), (S1, 'v1'), (S2, 'v2'), (S3, 'v3'), (TC, 'vcta')]
def ap(t, t0, d=0.35): return ease((t - t0) / d)
def fin(im, cap=None):
    vignette(im, 0.6); d = ImageDraw.Draw(im, 'RGBA')
    if cap: d.text((W - 20, 40), cap, font=Fb(22), fill=(225, 228, 235), anchor='rm', stroke_width=2, stroke_fill=(0, 0, 0))
    d.text((W / 2, H - 52), '※実データをもとにした、単純化した空想のシミュレーションです', font=Fb(24), fill=(215, 218, 225), anchor='ms', stroke_width=2, stroke_fill=(0, 0, 0))
    d.text((W / 2, H - 18), '数字は資料による目安・画像は想像図をふくむ', font=Fb(24), fill=(215, 218, 225), anchor='ms', stroke_width=2, stroke_fill=(0, 0, 0)); return im
def ph(name, u, bright=0.85, **kw):
    kw.setdefault('blue', 0.08); return kb(name, W, H, u, bright=bright, **kw).copy()
def band(im, y0, y1, a=0.55):
    d = ImageDraw.Draw(im, 'RGBA'); d.rectangle((0, y0, W, y1), fill=(0, 0, 0, int(255 * a)))
def fig(im, cx, cy, s, a=1.0):
    d = ImageDraw.Draw(im, 'RGBA'); hp = 300 * s; M.human(d, cx, cy + hp / 2, hp, a, (240, 245, 255), sx=1 / s ** 1.6)
def frame(t):
    if t < S2:
        im = ph('bh1.jpg', min(1, t / S2), 0.85, z0=1.0, z1=1.3, cx0=0.45, cx1=0.43); band(im, 140, 760)
        if t < S1:
            alpha_text(im, (540, 250), 'ブラックホールに', Fo(104), WHITE, 1.0, sw=5)
            alpha_text(im, (540, 430), '落ちたら', Fo(120), WHITE, 1.0, sw=5)
            alpha_text(im, (540, 620), '体はどうなる？', Fo(120), ACC, 1.0, sw=6)
            fig(im, 760 - 40 * ease(t / 3.5), 950 + 200 * ease(t / 3.5), 0.8 + 0.8 * ease(t / 3.5))
            if t > 1.8: alpha_text(im, (540, 1640), '予想してみて！', Fo(80), CY, ap(t, 1.8), sw=4)
        else:
            s = 1 + 1.3 * ease((t - at('v1', '足と', S1)) / 3)
            alpha_text(im, (540, 250), '答えは', Fo(90), WHITE, ap(t, S1), sw=4)
            alpha_text(im, (540, 450), 'スパゲッティ化', Fo(130), ACC, ap(t, S1 + 0.5), sw=6)
            alpha_text(im, (540, 640), '体が たてに 細長く', Fo(80), WHITE, ap(t, at('v1', '体は', S1)), sw=4)
            fig(im, 760, 1150, s)
            d = ImageDraw.Draw(im, 'RGBA'); yb = 1150 + 150 * s + 20
            if t > at('v1', '足と', S1):
                a = ap(t, at('v1', '足と', S1)); d.line((880, yb - 80, 880, yb + 120), fill=ACC + (int(255 * a),), width=12); d.polygon([(856, yb + 120), (904, yb + 120), (880, yb + 160)], fill=ACC + (int(255 * a),))
                alpha_text(im, (850, yb + 60), '足は 強く引かれる', Fb(40), ACC, a, anchor='rm', sw=3)
        return fin(im, M.credit('bh1.jpg'))
    if t < S3:
        im = ph('bh3.jpg', (t - S2) / 8, 0.7, z0=1.1, z1=1.25); band(im, 160, 1000)
        alpha_text(im, (540, 260), 'でも 大きな', Fo(96), WHITE, ap(t, S2), sw=4)
        alpha_text(im, (540, 410), 'ブラックホールなら', Fo(96), WHITE, ap(t, S2 + 0.3), sw=4)
        alpha_text(im, (540, 600), '何も感じない', Fo(120), CY, ap(t, at('v2', '何も', S2)), sw=5)
        alpha_text(im, (540, 800), '光さえ 出られない', Fo(110), ACC, ap(t, at('v2', 'そこから', S2)), sw=5)
        d = ImageDraw.Draw(im, 'RGBA'); cx, cy, r = 540, 1380, 210; a = ap(t, S2 + 0.5)
        for k in range(36):
            if k % 2 == 0: d.arc((cx - r, cy - r, cx + r, cy + r), k * 10, k * 10 + 10, fill=CY + (int(230 * a),), width=6)
        alpha_text(im, (cx, cy + r + 50), '境目（事象の地平線）', Fb(44), CY, a, sw=3)
        u = (t - S2) / max(1, S3 - S2); fy = 1050 + 380 * u
        M.human(ImageDraw.Draw(im, 'RGBA'), cx, fy + 65, 130, a * (1 if fy < cy else max(0, 1 - (fy - cy) / 120)), (240, 245, 255), sx=1.0)
        return fin(im, M.credit('bh3.jpg'))
    if t < END0:
        im = ph('gc1.jpg', (t - S3) / 6, 0.8, z0=1.05, z1=1.25); band(im, 160, 820)
        alpha_text(im, (540, 270), '本当に怖いのは', Fo(96), WHITE, ap(t, S3), sw=5)
        alpha_text(im, (540, 450), 'わたしたちの銀河の中心', Fo(76), WHITE, ap(t, at('v3', 'わたし', S3)), sw=4)
        alpha_text(im, (540, 640), '太陽の400万倍', Fo(130), ACC, ap(t, at('v3', '四百万', S3) - 0.5), sw=7)
        return fin(im, M.credit('gc1.jpg'))
    im = ph('deep1.jpg', (t - END0) / 6, 0.3, blur=8, z0=1.1, z1=1.35)
    alpha_text(im, (540, 420), '宇宙の怖い話', Fo(130), WHITE, ap(t, END0), sw=5); alpha_text(im, (540, 590), '20選', Fo(130), ACC, ap(t, END0 + 0.15), sw=5)
    if t < TH:
        for i, nm in enumerate(['apo1.jpg', 'ven3.jpg', 'grs1.jpg', 'mag1.jpg', 'and1.jpg', 'pers1.jpg']):
            a = ap(t, END0 + 0.3 + i * 0.4, 0.3)
            if a > 0: x = 60 + (i % 3) * 330; y = 720 + (i // 3) * 200; im.paste(M.thumb(nm, 300, 169), (x, y), Image.new('L', (300, 169), int(255 * a)))
        alpha_text(im, (540, 1300), '全部は 本編で', Fo(100), WHITE, ap(t, TC + 0.3), sw=5)
    else:
        th = Image.open(f'{G}/uch_thumb.jpg').resize((680, 383)); a = ap(t, TH, 0.3); d = ImageDraw.Draw(im, 'RGBA')
        d.rectangle((0, 1000, W, 1680), fill=(0, 0, 0, int(160 * a)))
        d.rounded_rectangle((540 - 350, 1060 - 8, 540 + 350, 1060 + 383 + 8), 14, fill=(245, 246, 250, int(255 * a)))
        im.paste(th, (200, 1060), Image.new('L', (680, 383), int(255 * a))); alpha_text(im, (540, 1560), '↓ 続きは本編で', Fo(80), WHITE, a, sw=4)
    return fin(im, M.credit('deep1.jpg'))
if __name__ == '__main__':
    if len(sys.argv) > 1:
        ts = [0.0, 1.0, S1 + 1, S1 + 4, S2 + 1, S2 + 5, S3 + 0.8, S3 + 4, END0 + 1, TC + 2, TH + 1.2, dur - 0.1]
        sh = Image.new('RGB', (6 * 360, 2 * 640))
        for i, tt in enumerate(ts): sh.paste(frame(tt).convert('RGB').resize((360, 640)), ((i % 6) * 360, (i // 6) * 640))
        sh.save(f'{G}/still/short.jpg', quality=85); print(dur); sys.exit()
    json.dump({'dur': dur, 'cues': CUES, 'S': [S1, S2, S3, END0, TC, TH]}, open(f'{G}/s_meta.json', 'w'))
    p = R.writer(f'{G}/s_video.mp4', W, H)
    for i in range(int(round(dur * 30))): p.stdin.write(frame(i / 30).convert('RGB').tobytes())
    p.stdin.close(); p.wait(); print('short', dur)
