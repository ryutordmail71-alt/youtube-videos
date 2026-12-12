"""縦型ショート：問い「ワシとタカ、勝つのはどっち？」→ 翼はワシが2倍以上 → じつは同じ仲間・大きいほうをワシと呼ぶだけ（答え）→ タカなのにワシより大きい鳥は本編で"""
import json, math, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
import prnd as R
R.PH = '/home/claude/grp/ph'
R.GOLD = (226, 232, 242)
from prnd import Fo, Fb, Mi, BE, PALE, GREY, ICE, ctext, ease, fade, kb, fog, vignette, alpha_text
import gscn as M
import pcont as C
W, H = 1080, 1920; G = '/home/claude/grp'; D = json.load(open(f'{G}/dur.json'))
HUM, GOR = M.HUM, M.GOR; WHITE = (255, 255, 255); ACC = (255, 70, 60)
def at(key, sub, t0): s = C.NAR[key]; return t0 + D[key] * s.index(sub) / len(s)
S1 = 0.1 + D['vhook'] + 0.7; S2 = S1 + D['v1'] + 0.8; S3 = S2 + D['v2'] + 1.8; END0 = S3 + D['v3'] + 0.6
TC = END0 + 0.1; TH = TC + D['vcta'] + 0.2; dur = TH + 3.4
CUES = [(0.1, 'vhook'), (S1, 'v1'), (S2, 'v2'), (S3, 'v3'), (TC, 'vcta')]
def ap(t, t0, d=0.35): return ease((t - t0) / d)
def fin(im, cap=None):
    vignette(im, 0.6); d = ImageDraw.Draw(im, 'RGBA')
    if cap: d.text((W - 20, H - 96), cap, font=Fb(22), fill=(225, 228, 235), anchor='rs', stroke_width=2, stroke_fill=(0, 0, 0))
    d.text((W / 2, H - 52), '※実データをもとにした、単純化した空想のシミュレーションです', font=Fb(24), fill=(215, 218, 225), anchor='ms', stroke_width=2, stroke_fill=(0, 0, 0))
    d.text((W / 2, H - 18), '握力は資料による目安。ゴリラは測定がなく仮定の計算', font=Fb(24), fill=(215, 218, 225), anchor='ms', stroke_width=2, stroke_fill=(0, 0, 0)); return im
def ph(name, u, bright=0.85, **kw):
    kw.setdefault('blue', 0.05); return kb(name, W, H, u, bright=bright, **kw).copy()
def vsplit(u, top, bot, bright=0.9, tk=None, bk=None):
    im = Image.new('RGB', (W, H)); im.paste(kb(top, W, H // 2 - 6, u, bright=bright, blue=0.03, **(tk or dict(z0=1.0, z1=1.1))), (0, 0))
    im.paste(kb(bot, W, H // 2 - 6, u, bright=bright, blue=0.03, **(bk or dict(z0=1.1, z1=1.0))), (0, H // 2 + 6)); return im
def band(im, y0, y1, a=0.55):
    d = ImageDraw.Draw(im, 'RGBA'); d.rectangle((0, y0, W, y1), fill=(0, 0, 0, int(255 * a)))
def frame(t):
    if t < S1:
        im = vsplit(t / 8, 'a13.jpg', 'g4.jpg', 0.95, tk=dict(z0=1.0, z1=1.1, cy0=0.45, cy1=0.45), bk=dict(z0=1.2, z1=1.1, cx0=0.55, cx1=0.55, cy0=0.4, cy1=0.4)); band(im, 790, 1130, 0.6)
        alpha_text(im, (540, 170), '人間', Fo(140), HUM, 1.0, sw=6); alpha_text(im, (540, 1700), 'ゴリラ', Fo(140), GOR, 1.0, sw=6)
        alpha_text(im, (540, 880), 'リンゴを片手で', Fo(100), WHITE, 1.0, sw=5); alpha_text(im, (540, 1040), '握りつぶせる？', Fo(120), ACC, 1.0, sw=6)
        return fin(im, M.cap('a13.jpg', 'g4.jpg'))
    if t < S2:
        im = ph('a11.jpg', (t - S1) / 5, 0.35, z0=1.25, z1=1.35, blur=6)
        alpha_text(im, (540, 200), 'リンゴをつぶすには', Fo(80), WHITE, ap(t, S1), sw=5)
        alpha_text(im, (540, 330), '約70〜80kg', Fo(130), ACC, ap(t, at('v1', '七十', S1)), sw=6)
        tu = at('v1', 'ふつうの', S1); u = ease((t - tu) / 1.4)
        M.apple(im, 300, 680, 150, 0, ap(t, S1 + 0.3))
        M.gauge(im, 540, 1250, 330, 46 * u, ap(t, tu - 0.5), col=M.HUM)
        alpha_text(im, (540, 1680), 'ふつうの大人（平均）', Fo(64), M.HUM, ap(t, tu), sw=4)
        M.stamp(im, 760, 680, False, ap(t, at('v1', '無理', S1) - 0.2), 0.9)
        return fin(im, M.cap('a11.jpg'))
    if t < S3:
        im = ph('g10.jpg', (t - S2) / 7, 0.45, z0=1.3, z1=1.4, cx0=0.45, cx1=0.42)
        alpha_text(im, (540, 170), 'ゴリラは', Fo(90), GOR, ap(t, S2), sw=5)
        tc = at('v2', 'でも', S2)
        if t < tc:
            band(im, 600, 900, 0.6); alpha_text(im, (540, 680), '測った記録', Fo(100), WHITE, ap(t, S2 + 0.3), sw=5); alpha_text(im, (540, 820), 'なし', Fo(140), ACC, ap(t, at('v2', 'ありません', S2) - 0.3), sw=6)
            return fin(im, M.cap('g10.jpg'))
        alpha_text(im, (540, 300), 'チンパンジーの研究から計算', Fo(60), WHITE, ap(t, tc), sw=4)
        tu = at('v2', 'およそ', S2) - 0.6; u = ease((t - tu) / 1.4)
        M.gauge(im, 540, 1250, 330, 110 * u, ap(t, tc), col=GOR)
        cr = ease((t - tu - 1.3) / 0.6); M.apple(im, 300, 660, 150, cr, ap(t, tc))
        M.stamp(im, 760, 660, True, ap(t, at('v2', 'つぶせる', S2)), 0.9)
        alpha_text(im, (540, 1700), '約110kg（仮定の計算）', Fo(60), GOR, ap(t, tu + 1.2), sw=4)
        return fin(im, M.cap('g10.jpg'))
    if t < END0:
        im = ph('a13.jpg', (t - S3) / 5, 0.3, z0=1.2, z1=1.3, blur=7)
        alpha_text(im, (540, 520), 'でも 本当にすごいのは', Fo(80), WHITE, ap(t, S3), sw=5)
        alpha_text(im, (540, 720), 'ゴリラより', Fo(110), GOR, ap(t, at('v3', 'ゴリラより', S3)), sw=5)
        alpha_text(im, (540, 880), '強い数字を出した', Fo(100), WHITE, ap(t, at('v3', '強い', S3)), sw=5); alpha_text(im, (540, 1060), '人間', Fo(170), HUM, ap(t, at('v3', '人間', S3)), sw=6)
        alpha_text(im, (540, 1340), '？？？kg', Fo(150), ACC, ap(t, at('v3', '人間', S3) + 0.3), sw=6)
        return fin(im, M.cap('a13.jpg'))
    im = ph('a13.jpg', (t - END0) / 6, 0.3, blur=9, z0=1.3, z1=1.5)
    alpha_text(im, (540, 480), 'その数字は', Fo(110), WHITE, ap(t, END0), sw=5); alpha_text(im, (540, 650), '本編で', Fo(150), ACC, ap(t, END0 + 0.15), sw=6)
    th = Image.open(f'{G}/grp_thumb.jpg').resize((680, 383)); a = ap(t, TH - 0.3, 0.3) if t > TH - 0.3 else 0; d = ImageDraw.Draw(im, 'RGBA')
    if a > 0:
        d.rectangle((0, 1000, W, 1680), fill=(0, 0, 0, int(160 * a)))
        d.rounded_rectangle((540 - 350, 1060 - 8, 540 + 350, 1060 + 383 + 8), 14, fill=(245, 246, 250, int(255 * a)))
        im.paste(th, (200, 1060), Image.new('L', (680, 383), int(255 * a))); alpha_text(im, (540, 1560 + 18 * abs(math.sin(t * 4))), '↓ 続きは本編で', Fo(80), WHITE, a, sw=4)
    return fin(im)
if __name__ == '__main__':
    import os; os.makedirs(f'{G}/still', exist_ok=True)
    if len(sys.argv) > 1:
        ts = [0.0, 1.0, S1 + 0.5, S1 + 5.5, S1 + 9, S2 + 2, S2 + 6, S2 + 9.5, S3 + 0.8, S3 + 4, TH + 0.2, dur - 0.1]
        sh = Image.new('RGB', (6 * 360, 2 * 640))
        for i, tt in enumerate(ts): sh.paste(frame(tt).convert('RGB').resize((360, 640)), ((i % 6) * 360, (i // 6) * 640))
        sh.save(f'{G}/still/short.jpg', quality=85); print(dur); sys.exit()
    json.dump({'dur': dur, 'cues': CUES, 'S': [S1, S2, S3, END0, TC, TH]}, open(f'{G}/s_meta.json', 'w'))
    p = R.writer(f'{G}/s_video.mp4', W, H)
    for i in range(int(round(dur * 30))): p.stdin.write(frame(i / 30).convert('RGB').tobytes())
    p.stdin.close(); p.wait(); print('short', dur)
