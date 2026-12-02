"""縦型ショート：問い「人間は何日寝ないでいられる？」→ 17時間＝お酒 → 24時間 → 答え11日（264時間）→ ネズミの数字は本編で"""
import json, math, sys
import numpy as np
from PIL import Image, ImageDraw
import prnd as R
R.PH = '/home/claude/slp/ph'
from prnd import Fo, Fb, BE, PALE, GREY, ICE, ease, fade, kb, vignette, alpha_text
import sscn as M
import pcont as C
W, H = 1080, 1920; G = '/home/claude/slp'; D = json.load(open(f'{G}/dur.json'))
WHITE, RED, ACC, NIGHT, SUN, PINK, GREEN = (255, 255, 255), (255, 60, 50), M.ACC, M.NIGHT, M.SUN, M.PINK, M.GREEN
def at(key, sub, t0): s = C.NAR[key]; return t0 + D[key] * s.index(sub) / len(s)
S1 = 0.1 + D['vhook'] + 0.6; S2 = S1 + D['v1'] + 0.7; S3 = S2 + D['v2'] + 0.7; END0 = S3 + D['v3'] + 0.8
TC = END0 + 0.1; TH = END0 + 0.8; dur = TC + D['vcta'] + 3.2
CUES = [(0.1, 'vhook'), (S1, 'v1'), (S2, 'v2'), (S3, 'v3'), (TC, 'vcta')]
def ap(t, t0, d=0.35): return ease((t - t0) / d)
def fin(im, cap=None):
    vignette(im, 0.5); d = ImageDraw.Draw(im, 'RGBA')
    if cap: d.text((W - 20, 40), cap, font=Fb(20), fill=(225, 228, 235), anchor='rm', stroke_width=2, stroke_fill=(0, 0, 0))
    d.text((W / 2, H - 52), '※実データをもとにした、単純化した空想のシミュレーションです', font=Fb(24), fill=(215, 218, 225), anchor='ms', stroke_width=2, stroke_fill=(0, 0, 0))
    d.text((W / 2, H - 18), '数値は研究による目安。寝ないでいる挑戦は危険です', font=Fb(24), fill=(215, 218, 225), anchor='ms', stroke_width=2, stroke_fill=(0, 0, 0)); return im
def ph(name, u, bright=0.85, **kw):
    kw.setdefault('blue', 0.08); return kb(name + '.jpg', W, H, u, bright=bright, **kw).copy()
def band(im, y0, y1, a=0.55):
    d = ImageDraw.Draw(im, 'RGBA'); d.rectangle((0, y0, W, y1), fill=(0, 0, 0, int(255 * a)))
def vmeter(im, y, val, a):
    d = ImageDraw.Draw(im, 'RGBA'); x, w, h = 110, 860, 60
    band(im, y - 130, y + 120, 0.6 * a)
    alpha_text(im, (W / 2, y - 80), '頭の働き ＝ お酒を飲んだときの量', Fb(40), WHITE, a, sw=2)
    d.rounded_rectangle((x, y - h / 2, x + w, y + h / 2), 30, fill=(40, 44, 56, int(230 * a)))
    n = 30; u = min(1, val / 0.12)
    for i in range(int(n * u)):
        c = tuple(int(GREEN[j] + (RED[j] - GREEN[j]) * (i / n)) for j in range(3)); x1 = x + 8 + i * (w - 16) / n
        d.rounded_rectangle((x1, y - h / 2 + 8, x1 + (w - 16) / n - 3, y + h / 2 - 8), 4, fill=c + (int(250 * a),))
    for v, lab in ((0.05, '0.05%'), (0.10, '0.10%')):
        xx = x + w * v / 0.12; d.line((xx, y - h / 2 - 10, xx, y + h / 2 + 10), fill=WHITE + (int(230 * a),), width=4); alpha_text(im, (xx, y + h / 2 + 42), lab, Fb(38), WHITE, a, sw=2)
def frame(t):
    if t < S1:
        im = Image.new('RGB', (W, H)); im.paste(kb('yw1.jpg', W, 1100, t / 8, bright=1.0, blue=0.02, z0=1.05, z1=1.12), (0, 0))
        band(im, 1000, 1920, 0.0); d = ImageDraw.Draw(im, 'RGBA'); d.rectangle((0, 1090, W, H), fill=(8, 10, 22, 255))
        band(im, 60, 560, 0.55)
        alpha_text(im, (540, 170), '人間は', Fo(100), WHITE, 1.0, sw=5); alpha_text(im, (540, 330), '何日', Fo(180), RED, 1.0, sw=7)
        alpha_text(im, (540, 480), '寝ないでいられる？', Fo(92), WHITE, 1.0, sw=5)
        hrs = min(264, (t * 1.6) ** 2.2 * 4)
        alpha_text(im, (540, 1260), '起きてから', Fb(50), GREY, 1.0, sw=2)
        alpha_text(im, (540, 1450), f'{int(hrs)}時間', Fo(200), ACC, 1.0, sw=6)
        alpha_text(im, (540, 1680), '答えは このあとすぐ', Fo(60), WHITE, ap(t, 1.2), sw=3)
        return fin(im, M.cap('yw1'))
    if t < S2:
        im = ph('nt3', (t - S1) / 7, 0.75, z0=1.3, z1=1.45)
        alpha_text(im, (540, 230), 'たった', Fo(80), WHITE, ap(t, S1), sw=5); alpha_text(im, (540, 420), '17時間', Fo(200), NIGHT, ap(t, S1 + 0.1), sw=7)
        alpha_text(im, (540, 590), '（朝7時起きなら 夜中の12時）', Fo(50), WHITE, ap(t, S1 + 0.5), sw=3)
        tm = at('v1', '頭の', S1)
        if t > tm: vmeter(im, 1050, 0.05 * ease((t - tm) / 1.2), ap(t, tm))
        to = at('v1', 'お酒', S1)
        if t > to: band(im, 1330, 1560, 0.6 * ap(t, to)); alpha_text(im, (540, 1445), 'お酒を飲んだ人と 同じくらい', Fo(66), RED, ap(t, to), sw=4)
        return fin(im, M.cap('nt3') + '　出典：米国CDC')
    if t < S3:
        im = ph('sr1', (t - S2) / 6, 0.8, z0=1.3, z1=1.45)
        alpha_text(im, (540, 380), '24時間', Fo(200), SUN, ap(t, S2), sw=7); alpha_text(im, (540, 560), '（徹夜）', Fo(66), WHITE, ap(t, S2 + 0.2), sw=4)
        vmeter(im, 1050, 0.05 + 0.05 * ease((t - S2 - 0.3) / 1.2), 1.0)
        tk = at('v2', 'かなり', S2)
        if t > tk: band(im, 1330, 1560, 0.6 * ap(t, tk)); alpha_text(im, (540, 1445), 'かなり 酔っぱらった状態', Fo(70), RED, ap(t, tk), sw=4)
        return fin(im, M.cap('sr1') + '　出典：米国CDC')
    if t < END0:
        im = ph('dg1', (t - S3) / 9, 0.35, z0=1.3, z1=1.4, blur=3)
        alpha_text(im, (540, 230), '記録に残る答え', Fo(80), WHITE, ap(t, S3), sw=5)
        t11 = at('v3', '十一日', S3)
        if t > t11: alpha_text(im, (540, 470), '11日', Fo(260), PINK, ap(t, t11), sw=8)
        t26 = at('v3', '二百', S3)
        if t > t26: alpha_text(im, (540, 690), f'＝ {int(min(264, 200 + (t - t26) * 60))}時間', Fo(110), WHITE, ap(t, t26), sw=5)
        tz = at('v3', '難しく', S3)
        if t > t11 and t < at('v3', 'でも', S3): M.pill_days(im, 60, 790, 11, 11 * ease((t - t11) / 2.5), ap(t, t11), 78, 12, lab=True, hi=11)
        elif t > t11: M.pill_days(im, 60, 790, 11, 3 * ease((t - at('v3', 'でも', S3)) / 1.0), 1.0, 78, 12, lab=True, hi=3 if t > tz else None)
        if t > tz:
            band(im, 1440, 1700, 0.6 * ap(t, tz)); alpha_text(im, (540, 1510), '3日目 ＝ 起きてから72時間', Fo(64), PINK, ap(t, tz), sw=4)
            alpha_text(im, (540, 1620), '吐き気も出ていた', Fo(60), WHITE, ap(t, tz + 0.9), sw=4)
        t3 = at('v3', 'でも', S3)
        if t > t3:
            band(im, 940, 1420, 0.6 * ap(t, t3)); alpha_text(im, (540, 1030), 'でも 3日目にはもう', Fo(70), WHITE, ap(t, t3), sw=4)
            alpha_text(im, (540, 1180), '物を覚えるのが', Fo(84), RED, ap(t, at('v3', '物を', S3)), sw=5); alpha_text(im, (540, 1320), '難しく', Fo(84), RED, ap(t, at('v3', '物を', S3) + 0.3), sw=5)
        return fin(im, M.cap('dg1') + '　出典：NPR（2024）')
    im = ph('rt2', 0.9, 0.35, blur=5, z0=1.5, z1=1.5)
    alpha_text(im, (540, 330), 'ネズミの実験でわかった', Fo(70), WHITE, ap(t, END0), sw=5); alpha_text(im, (540, 480), 'もっと怖い数字は', Fo(84), WHITE, ap(t, END0 + 0.1), sw=5)
    alpha_text(im, (540, 650), '本編で', Fo(160), RED, ap(t, END0 + 0.2), sw=6)
    th = Image.open(f'{G}/slp_thumb.jpg').resize((680, 383)); a = ap(t, TH - 0.3, 0.3) if t > TH - 0.3 else 0; d = ImageDraw.Draw(im, 'RGBA')
    if a > 0:
        d.rectangle((0, 1000, W, 1680), fill=(0, 0, 0, int(160 * a)))
        d.rounded_rectangle((540 - 350, 1060 - 8, 540 + 350, 1060 + 383 + 8), 14, fill=(245, 246, 250, int(255 * a)))
        im.paste(th, (200, 1060), Image.new('L', (680, 383), int(255 * a))); alpha_text(im, (540, 1560 + 10 * math.sin(t * 4)), '↓ 続きは本編で', Fo(80), WHITE, a, sw=4)
    return fin(im, M.cap('rt2'))
if __name__ == '__main__':
    if len(sys.argv) > 1:
        ts = [0.0, 1.0, 2.5, S1 + 0.5, S1 + 4.5, S2 + 1, S2 + 3.0, S3 + 1.5, S3 + 7.0, END0 + 0.5, TH + 0.4, dur - 0.1]
        sh = Image.new('RGB', (6 * 360, 2 * 640))
        for i, tt in enumerate(ts): sh.paste(frame(tt).convert('RGB').resize((360, 640)), ((i % 6) * 360, (i // 6) * 640))
        sh.save(f'{G}/still/short.jpg', quality=85); print(dur); sys.exit()
    json.dump({'dur': dur, 'cues': CUES, 'S': [S1, S2, S3, END0, TC, TH]}, open(f'{G}/s_meta.json', 'w'))
    p = R.writer(f'{G}/s_video.mp4', W, H)
    for i in range(int(round(dur * 30))): p.stdin.write(frame(i / 30).convert('RGB').tobytes())
    p.stdin.close(); p.wait(); print('short', dur)
