"""縦型ショート：問い「サメとスズメバチ、日本で本当に危ないのは？」→ 1対1ならサメ → 答えはスズメバチ（年約17人＝世界のサメの約3倍）→ 理由は本編で"""
import json, math, sys
import numpy as np
from PIL import Image, ImageDraw
import prnd as R
R.PH = '/home/claude/svh/ph'
from prnd import Fo, Fb, Mi, BE, PALE, GOLD, GREY, ICE, ctext, ease, fade, kb, fog, vignette, alpha_text
import sscn as M
import pcont as C
W, H = 1080, 1920; G = '/home/claude/svh'; D = json.load(open(f'{G}/dur.json'))
SHK, HOR = M.SHK, M.HOR; WHITE = (255, 255, 255); ACC = (255, 70, 60)
def at(key, sub, t0): s = C.NAR[key]; return t0 + D[key] * s.index(sub) / len(s)
S1 = 0.1 + D['vhook'] + 0.6; S2 = S1 + D['v1'] + 0.4; S3 = S2 + D['v2'] + 1.0; END0 = S3 + D['v3'] + 0.4
TC = END0 + 0.1; TH = TC + D['vcta'] + 0.2; dur = TH + 2.8
CUES = [(0.1, 'vhook'), (S1, 'v1'), (S2, 'v2'), (S3, 'v3'), (TC, 'vcta')]
def ap(t, t0, d=0.35): return ease((t - t0) / d)
def fin(im, cap=None):
    vignette(im, 0.6); d = ImageDraw.Draw(im, 'RGBA')
    if cap: d.text((W - 20, 40), cap, font=Fb(20), fill=(225, 228, 235), anchor='rm', stroke_width=2, stroke_fill=(0, 0, 0))
    d.text((W / 2, H - 52), '※実データをもとにした、単純化した空想のシミュレーションです', font=Fb(24), fill=(215, 218, 225), anchor='ms', stroke_width=2, stroke_fill=(0, 0, 0))
    d.text((W / 2, H - 18), 'ハチ：人口動態統計／サメ：ISAF（数値は目安）', font=Fb(24), fill=(215, 218, 225), anchor='ms', stroke_width=2, stroke_fill=(0, 0, 0)); return im
def ph(name, u, bright=0.85, **kw):
    kw.setdefault('blue', 0.06); return kb(name, W, H, u, bright=bright, **kw).copy()
def vsplit(u, top, bot, bright=0.9, tk=None, bk=None):
    im = Image.new('RGB', (W, H)); im.paste(kb(top, W, H // 2 - 6, u, bright=bright, blue=0.03, **(tk or dict(z0=1.0, z1=1.1))), (0, 0))
    im.paste(kb(bot, W, H // 2 - 6, u, bright=bright, blue=0.03, **(bk or dict(z0=1.1, z1=1.0))), (0, H // 2 + 6)); return im
def band(im, y0, y1, a=0.55):
    d = ImageDraw.Draw(im, 'RGBA'); d.rectangle((0, y0, W, y1), fill=(0, 0, 0, int(255 * a)))
def frame(t):
    if t < S1:
        im = vsplit(t / 8, 's2.jpg', 'h_fly.jpg', 0.95, bk=dict(z0=1.2, z1=1.05)); band(im, 760, 1160, 0.6)
        alpha_text(im, (540, 160), 'サメ', Fo(130), SHK, 1.0, sw=5); alpha_text(im, (540, 1760), 'スズメバチ', Fo(120), HOR, 1.0, sw=5)
        alpha_text(im, (540, 850), '日本で 本当に危ないのは', Fo(76), WHITE, 1.0, sw=5); alpha_text(im, (540, 1040), 'どっち？', Fo(160), ACC, 1.0, sw=6)
        d = ImageDraw.Draw(im, 'RGBA'); pul = 1 + 0.08 * math.sin(t * 6)
        for i, (tt, txt, col, y) in enumerate(((0.9, 'かむ力 約1.8トン', SHK, 560), (2.0, '毒針 5〜6mm', HOR, 1330))):
            a = ap(t, tt, 0.3)
            if a > 0:
                f = Fo(int(64 * (1 + 0.3 * (1 - a)))); w = f.getbbox(txt)[2] + 60
                d.rounded_rectangle((540 - w / 2, y - 55, 540 + w / 2, y + 55), 24, fill=(0, 0, 0, int(190 * a)), outline=col + (int(255 * a),), width=5)
                alpha_text(im, (540, y), txt, f, col, a, sw=3)
        tq = 3.0
        if t > tq: alpha_text(im, (540, 1480), '答えは 国の統計に', Fo(64), WHITE, ap(t, tq), sw=4)
        return fin(im, M.cap('s2.jpg', 'h_fly.jpg'))
    if t < S2:
        im = ph('s3.jpg', (t - S1) / 6, 0.6, z0=1.3, z1=1.45, cx0=0.4, cx1=0.42)
        alpha_text(im, (540, 230), '1対1なら', Fo(100), WHITE, ap(t, S1), sw=5); alpha_text(im, (540, 400), 'サメ', Fo(170), SHK, ap(t, S1 + 0.3), sw=6)
        tk = at('v1', '一・八トン', S1)
        if t > tk:
            band(im, 1100, 1560, 0.6 * ap(t, tk)); alpha_text(im, (540, 1220), 'かむ力 約1.8トン', Fo(110), SHK, ap(t, tk), sw=6)
            alpha_text(im, (540, 1420), 'の重さで押しつける力（推定）', Fo(60), WHITE, ap(t, tk + 0.3), sw=4)
        return fin(im, M.cap('s3.jpg'))
    if t < S3:
        im = ph('h_fly.jpg', (t - S2) / 10, 0.55, z0=1.25, z1=1.4, cx0=0.5, cx1=0.5); d = ImageDraw.Draw(im, 'RGBA')
        alpha_text(im, (540, 200), 'でも 答えは', Fo(96), WHITE, ap(t, S2), sw=5); alpha_text(im, (540, 370), 'スズメバチ', Fo(150), HOR, ap(t, S2 + 0.3), sw=6)
        tn = at('v2', 'ハチに', S2)
        if t > tn:
            band(im, 520, 1100, 0.62 * ap(t, tn)); alpha_text(im, (540, 600), 'ハチに刺されて亡くなる人', Fo(60), WHITE, ap(t, tn), sw=4)
            tj = at('v2', '日本だけで', S2); alpha_text(im, (540, 730), '日本だけで 1年に', Fo(60), WHITE, ap(t, tj), sw=4)
            if t > tj + 0.2:
                u = min(1, (t - tj - 0.2) / 2.6); k = max(1, int(round(17 * u)))
                alpha_text(im, (540, 880), f'約{k}人', Fo(170), HOR, 1.0, sw=7)
                for i in range(k): M.human(d, 100 + i * 52, 1085, 80, 1.0, HOR)
        tw = at('v2', '世界中', S2)
        if t > tw:
            band(im, 1120, 1600, 0.75 * ap(t, tw)); x0 = 300; ppn = 32
            for i, (nm, v, col, lab) in enumerate((('世界のサメ', 6, SHK, '約6人'), ('日本のハチ', 17.4, HOR, '約17人'))):
                u = ease((t - tw - 0.3 * i) / 0.7)
                if u <= 0: continue
                y = 1220 + i * 150; alpha_text(im, (x0 - 20, y), nm, Fo(42), col, fade(u * 3), anchor='rm', sw=3)
                d.rounded_rectangle((x0, y - 44, x0 + max(40, v * ppn * u), y + 44), 16, fill=col + (240,)); alpha_text(im, (x0 + v * ppn * u + 16, y), lab, Fo(44), col, fade(u * 2 - 0.5), anchor='lm', sw=3)
            alpha_text(im, (540, 1530), '1年の平均で 約3倍', Fo(76), WHITE, ap(t, at('v2', '三倍', S2)), sw=5)
        return fin(im, M.cap('h_fly.jpg'))
    if t < END0:
        im = ph('h_face.jpg', (t - S3) / 5, 0.4, blur=2, z0=1.3, z1=1.45, cx0=0.4, cx1=0.4, cy0=0.6, cy1=0.6)
        alpha_text(im, (540, 640), 'でも 本当に怖いのは', Fo(90), WHITE, ap(t, S3), sw=5); alpha_text(im, (540, 860), '毒の量じゃない', Fo(120), ACC, ap(t, at('v3', '毒の', S3)), sw=6)
        return fin(im, M.cap('h_face.jpg'))
    im = ph('h_face.jpg', 0.9, 0.3, blur=8, z0=1.45, z1=1.45, cx0=0.4, cx1=0.4, cy0=0.6, cy1=0.6)
    alpha_text(im, (540, 480), 'その理由は', Fo(110), WHITE, ap(t, END0), sw=5); alpha_text(im, (540, 650), '本編で', Fo(150), ACC, ap(t, END0 + 0.15), sw=6)
    th = Image.open(f'{G}/svh_thumb.jpg').resize((680, 383)); a = ap(t, TH - 0.3, 0.3) if t > TH - 0.3 else 0; d = ImageDraw.Draw(im, 'RGBA')
    if a > 0:
        d.rectangle((0, 1000, W, 1680), fill=(0, 0, 0, int(160 * a)))
        d.rounded_rectangle((540 - 350, 1060 - 8, 540 + 350, 1060 + 383 + 8), 14, fill=(245, 246, 250, int(255 * a)))
        im.paste(th, (200, 1060), Image.new('L', (680, 383), int(255 * a))); alpha_text(im, (540, 1560), '↓ 続きは本編で', Fo(80), WHITE, a, sw=4)
    return fin(im, M.cap('h_face.jpg'))
if __name__ == '__main__':
    if len(sys.argv) > 1:
        ts = [0.0, 2.5, S1 + 0.5, S1 + 4.5, S2 + 1, S2 + 5.0, S2 + 8.5, S3 + 0.8, S3 + 2.5, END0 + 0.5, TH + 0.2, dur - 0.1]
        sh = Image.new('RGB', (6 * 360, 2 * 640))
        for i, tt in enumerate(ts): sh.paste(frame(tt).convert('RGB').resize((360, 640)), ((i % 6) * 360, (i // 6) * 640))
        sh.save(f'{G}/still/short.jpg', quality=85); print(dur); sys.exit()
    json.dump({'dur': dur, 'cues': CUES, 'S': [S1, S2, S3, END0, TC, TH]}, open(f'{G}/s_meta.json', 'w'))
    p = R.writer(f'{G}/s_video.mp4', W, H)
    for i in range(int(round(dur * 30))): p.stdin.write(frame(i / 30).convert('RGB').tobytes())
    p.stdin.close(); p.wait(); print('short', dur)
