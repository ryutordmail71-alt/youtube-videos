"""人間 vs クジラ、息止め勝負：本編の場面（python3 bscn.py main [still [key]] / main 0|1）"""
import json, math, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
import prnd as R
R.PH = '/home/claude/bth/ph'
from prnd import Fo, Fb, BE, PALE, GREY, ICE, ctext, ease, fade, kb, vignette, alpha_text
import ddraw as S
import pcont as C
G = '/home/claude/bth'; D = json.load(open(f'{G}/dur.json')); W, H = 1920, 1080
NOTE = '※実データをもとにした、単純化した空想のシミュレーションです（記録は公表された数値。時間は目安）'
HUM = (255, 150, 105); WHA = (110, 200, 255); WHITE = (255, 255, 255); RED = (255, 75, 65); SEAL = (190, 170, 255); ACC = (130, 235, 225)
CAP = json.load(open(f'{G}/cap.json'))
LANES = [('ふつうの人', 1.0, HUM, '約1分'), ('訓練した人', 11.9, HUM, '11分54秒'), ('人間の世界記録', 29.05, HUM, '29分3秒'),
         ('マッコウクジラ', 60.0, WHA, '1時間以上'), ('ゾウアザラシ', 120.0, SEAL, '約2時間'), ('アカボウクジラ', 222.0, WHA, '3時間42分')]
def at(key, sub, pre):
    s = C.NAR[key]; i = s.index(sub); return pre + D[key] * i / len(s)
def appear(t, t0, d=0.45): return ease((t - t0) / d)
def finish(im, gt, caption=None, src=None):
    vignette(im, 0.6); d = ImageDraw.Draw(im, 'RGBA')
    if caption: d.text((W - 24, 24), caption, font=Fb(22), fill=(225, 228, 235), anchor='rm', stroke_width=2, stroke_fill=(0, 0, 0))
    if src: d.text((24, H - 44), src, font=Fb(24), fill=(200, 205, 215), anchor='ls', stroke_width=2, stroke_fill=(0, 0, 0))
    d.text((W - 22, H - 12), NOTE, font=Fb(20), fill=(215, 218, 225), anchor='rs', stroke_width=2, stroke_fill=(0, 0, 0)); return im
def cap(*names): return '／'.join(CAP[n] if i == 0 else CAP[n].replace('写真：', '') for i, n in enumerate(names))
def base(name, t, Tt, dark=0.75, **kw):
    kw.setdefault('blue', 0.15); return kb(name, W, H, t / max(Tt, 1), bright=dark, **kw).copy()
def box(im, x, y, w, h, a, col=ACC):
    if a <= 0.01: return
    d = ImageDraw.Draw(im, 'RGBA'); d.rounded_rectangle((x, y, x + w, y + h), 22, fill=(6, 10, 20, int(215 * a)), outline=col + (int(255 * a),), width=4)
def fact(im, s, a, x, y, size=54, col=PALE, bcol=ACC):
    if a <= 0.01: return
    f = Fo(size); w = f.getbbox(s)[2] + 70; box(im, x, y - size * 0.95, w, size * 1.9, a, bcol); alpha_text(im, (x + 35, y), s, f, col, a, anchor='lm', sw=0)
def bar(d, x0, y, L, u, col, hgt=34, a=235):
    if u > 0: d.rounded_rectangle((x0, y - hgt, x0 + max(2 * hgt, L * u), y + hgt), 14, fill=col + (a,))
def stopwatch(im, cx, cy, r, sec, col=WHITE, a=1.0, label=None):
    """ストップウォッチ：針は秒（1周60秒）、中に時間の文字"""
    if a <= 0.01: return
    d = ImageDraw.Draw(im, 'RGBA'); A = int(255 * a)
    d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=(5, 10, 20, int(200 * a)), outline=col + (A,), width=max(4, r // 18))
    d.rounded_rectangle((cx - r * 0.14, cy - r * 1.22, cx + r * 0.14, cy - r * 1.04), 6, fill=col + (A,))
    for k in range(60):
        ang = 2 * math.pi * k / 60; l = 0.12 if k % 5 == 0 else 0.05
        d.line((cx + r * 0.92 * math.sin(ang), cy - r * 0.92 * math.cos(ang), cx + r * (0.92 - l) * math.sin(ang), cy - r * (0.92 - l) * math.cos(ang)), fill=col + (int(A * 0.8),), width=3 if k % 5 == 0 else 2)
    ang = 2 * math.pi * (sec % 60) / 60
    d.line((cx, cy, cx + r * 0.78 * math.sin(ang), cy - r * 0.78 * math.cos(ang)), fill=RED + (A,), width=max(4, r // 25)); d.ellipse((cx - 10, cy - 10, cx + 10, cy + 10), fill=RED + (A,))
    m, s = int(sec // 60), int(sec % 60); txt = label or (f'{m}:{s:02d}' if sec < 3600 else f'{m // 60}:{m % 60:02d}:{s:02d}')
    alpha_text(im, (cx, cy + r * 0.42), txt, BE(int(r * 0.42)) if txt.isascii() else Fo(int(r * 0.24)), WHITE, a, sw=2)
def header(im, t, no, name, col):
    a = appear(t, 0.0, 0.5); g = Image.new('L', (W, 230), 0); gd = ImageDraw.Draw(g)
    for i in range(230): gd.line((0, i, W, i), fill=int(200 * (1 - i / 230) ** 1.2))
    im.paste((0, 0, 0), (0, 0, W, 230), g.point(lambda v: int(v * a)))
    alpha_text(im, (90, 80), f'{no}人目', Fo(56), GREY, a, anchor='lm'); alpha_text(im, (90, 170), name, Fo(88), col, appear(t, 0.2), anchor='lm')
def ladder(im, upto, a, x=1450, y0=300, hi=None):
    """右側の「これまでの記録」一覧"""
    if a <= 0.01: return
    d = ImageDraw.Draw(im, 'RGBA'); d.rounded_rectangle((x - 30, y0 - 60, x + 440, y0 + 75 * upto + 10), 18, fill=(0, 0, 0, int(150 * a)))
    alpha_text(im, (x, y0 - 25), 'これまでの記録', Fb(30), GREY, a, anchor='lm', sw=2)
    for i in range(upto):
        nm, v, col, lab = LANES[i]; y = y0 + 40 + i * 75; aa = a * (1.0 if hi is None or hi == i else 0.55)
        alpha_text(im, (x, y), nm, Fb(32), col, aa, anchor='lm', sw=2); alpha_text(im, (x + 410, y), lab, Fb(34), WHITE, aa, anchor='rm', sw=2)
# ---------- 場面 ----------
def s_hook(t, Tt, gt, pre):
    if t < 0.3:   # 結果のチラ見せ
        im = base('zc2.jpg', 1, 2, 0.9, blue=0.05, z0=1.15, z1=1.15); stopwatch(im, W / 2, H / 2 + 40, 300, 222 * 60, ACC); return finish(im, gt)
    im = Image.new('RGB', (W, H)); u = t / Tt
    im.paste(kb('fd1.jpg', W // 2 - 8, H, u, bright=0.95, blue=0.05, z0=1.0, z1=1.1), (0, 0)); im.paste(kb('sw4.jpg', W // 2 - 8, H, u, bright=1.0, blue=0.05, z0=1.15, z1=1.05), (W // 2 + 8, 0))
    d = ImageDraw.Draw(im, 'RGBA'); d.rectangle((0, 0, W, 250), fill=(0, 0, 0, 130))
    alpha_text(im, (W / 2, 125), '息止め勝負', Fo(120), WHITE, 1.0, sw=3)
    alpha_text(im, (W * 0.25, 930), '人間', Fo(110), HUM, 1.0, sw=4); alpha_text(im, (W * 0.75, 930), 'クジラ', Fo(110), WHA, 1.0, sw=4)
    pul = 1 + 0.06 * math.sin(gt * 5); alpha_text(im, (W / 2, 560), 'VS', BE(int(220 * pul)), WHITE, 1.0, sw=4)
    t1 = at('hook', 'およそ一分', pre)
    if t > t1: stopwatch(im, W * 0.25, 660, 150, min(60, (t - t1) * 40), HUM, appear(t, t1))
    tq = at('hook', '人間の世界記録', pre)
    if t > tq: fact(im, '人間の世界記録は 何分？', appear(t, tq), 120, 380, 62, WHITE, HUM)
    tw = at('hook', 'そして', pre)
    if t > tw: fact(im, 'クジラは その何倍も…', appear(t, tw), W // 2 + 120, 380, 62, WHITE, WHA)
    return finish(im, gt, caption=cap('fd1.jpg', 'sw4.jpg'))
def s_title(t, Tt, gt, pre):
    im = base('sw0.jpg', t, Tt, 0.4, z0=1.1, z1=1.2, blur=3)
    alpha_text(im, (W / 2, 120), '実際の記録で 6つの勝負', Fo(90), WHITE, appear(t, 0.1))
    t0 = at('title', '人間と', pre)
    for i, (nm, v, col, lab) in enumerate(LANES):
        a = appear(t, t0 + i * 0.35, 0.4); x = 150 + (i % 3) * 560; y = 280 + (i // 3) * 210
        box(im, x, y, 500, 160, a, col); alpha_text(im, (x + 250, y + 55), nm, Fo(48), col, a); alpha_text(im, (x + 250, y + 118), '？', Fo(44), WHITE, a)
    tq = at('title', 'いちばん', pre)
    if t > tq: alpha_text(im, (W / 2, 860), 'いちばん長いのは だれ？ 予想してみて', Fo(72), ICE, appear(t, tq))
    return finish(im, gt, caption=cap('sw0.jpg'))
def s_s1(t, Tt, gt, pre):
    tc = at('s1', '苦しくなる', pre); tw = at('s1', 'ただし', pre)
    im = base('fd4.jpg', t, Tt, 0.7 if t < tw else 0.4, z0=1.0, z1=1.12); header(im, t, 1, 'ふつうの人', HUM)
    tr = at('s1', 'およそ三十', pre)
    if t > tr and t < tw:
        k = appear(t, tr); sec = min(90, (t - tr) * 22); stopwatch(im, 1500, 600, 250, sec, HUM, k)
        alpha_text(im, (1500, 300), '約30〜90秒', Fo(80), HUM, k)
    if tc < t < tw:
        fact(im, '苦しくなるのは 酸素が足りないから…ではない', appear(t, tc), 90, 520, 48)
        tco = at('s1', '体に', pre)
        if t > tco: fact(im, '体に 二酸化炭素（CO₂）が たまるから', appear(t, tco), 90, 700, 54, WHITE, HUM)
    if t > tw:
        a = appear(t, tw); d = ImageDraw.Draw(im, 'RGBA'); d.rounded_rectangle((260, 380, W - 260, 820), 30, fill=(40, 0, 0, int(200 * a)), outline=RED + (int(255 * a),), width=6)
        alpha_text(im, (W / 2, 480), '⚠ 無理な息止めは 急に気を失うことがあり 危険', Fo(56), WHITE, a)
        alpha_text(im, (W / 2, 660), 'まねしないでください', Fo(96), RED, appear(t, at('s1', 'まねは', pre)), sw=3)
    return finish(im, gt, caption=cap('fd4.jpg'), src='出典：The Conversation／ウーロンゴン大学（2025）。秒数は目安')
def s_s2(t, Tt, gt, pre):
    im = base('fd3.jpg', t, Tt, 0.75, z0=1.0, z1=1.15, cy0=0.45, cy1=0.4); header(im, t, 2, '訓練した人（ふつうの空気）', HUM)
    tk = at('s2', 'ふつうの空気', pre)
    if t > tk: fact(im, '水に顔をつけ じっと動かずに', appear(t, tk), 90, 360, 50)
    tr = at('s2', '十一分', pre)
    if t > tr:
        k = appear(t, tr); stopwatch(im, 1450, 560, 260, min(714, 60 + (t - tr) * 500), HUM, k)
    tx = at('s2', 'ふつうの人の', pre)
    if t > tx:
        d = ImageDraw.Draw(im, 'RGBA'); a = appear(t, tx); d.rectangle((0, 780, W, 1000), fill=(0, 0, 0, int(160 * a))); ppm = 90
        bar(d, 330, 840, 1 * ppm, 1, HUM, 22, int(200 * a)); alpha_text(im, (310, 840), 'ふつうの人', Fb(32), GREY, a, anchor='rm', sw=2)
        bar(d, 330, 930, 11.9 * ppm, ease((t - tx) / 0.8), HUM, 22, int(240 * a)); alpha_text(im, (310, 930), '訓練した人', Fb(32), HUM, a, anchor='rm', sw=2)
        alpha_text(im, (330 + 11.9 * ppm + 30, 930), '約10倍', Fo(48), WHITE, appear(t, tx + 0.8), anchor='lm')
    return finish(im, gt, caption=cap('fd3.jpg'), src='記録：ギネス世界記録（静止した息止め・2014年 11分54秒）')
def s_s3(t, Tt, gt, pre):
    im = base('fd1.jpg', t, Tt, 0.8, z0=1.0, z1=1.18); header(im, t, 3, '人間の世界記録', HUM)
    to = at('s3', '純粋な酸素', pre)
    if t > to: fact(im, '先に 純粋な酸素を 10分間 吸ってから', appear(t, to), 90, 360, 50)
    tr = at('s3', 'なんと', pre)
    if t > tr:
        k = appear(t, tr); sec = min(29 * 60 + 3, 600 + (t - tr) * 900); stopwatch(im, 1450, 560, 270, sec, HUM, k)
    tg = at('s3', '二〇二五年', pre)
    if t > tg: fact(im, '2025年 ギネス世界記録', appear(t, tg), 90, 540, 56, WHITE, HUM)
    tx = at('s3', 'ふつうの人の', pre)
    if t > tx: fact(im, 'ふつうの人（約1分）の 約30倍', appear(t, tx), 90, 720, 56)
    tl = at('s3', 'ここまでが', pre)
    if t > tl: alpha_text(im, (W / 2, 930), 'ここまでが 人間の限界', Fo(80), HUM, appear(t, tl), sw=3)
    return finish(im, gt, caption=cap('fd1.jpg'), src='出典：ギネス世界記録（2025年6月）／The Conversation（2025）')
def s_rh(t, Tt, gt, pre):
    im = R.darkbg(W, H, (8, 26, 50)).copy(); d = ImageDraw.Draw(im, 'RGBA')
    sp = 1 + 40 * ease((t - at('rh', '時計の', pre)) / 1.5)
    cx, cy, r = W / 2, 560, 300; d.ellipse((cx - r, cy - r, cx + r, cy + r), outline=(200, 220, 240, 255), width=8)
    for k in range(12): ang = 2 * math.pi * k / 12; d.line((cx + r * 0.9 * math.sin(ang), cy - r * 0.9 * math.cos(ang), cx + r * 0.8 * math.sin(ang), cy - r * 0.8 * math.cos(ang)), fill=(200, 220, 240, 255), width=6)
    mins = 29 + max(0, t - at('rh', '時計の', pre)) ** 2 * 6
    for L, ang, wdt in ((0.5, 2 * math.pi * mins / 720, 12), (0.75, 2 * math.pi * mins / 60, 7)):
        d.line((cx, cy, cx + r * L * math.sin(ang), cy - r * L * math.cos(ang)), fill=WHITE + (255,), width=wdt)
    alpha_text(im, (W / 2, 120), 'でも 海の生き物は', Fo(84), WHITE, appear(t, 0.1))
    alpha_text(im, (W / 2, 960), 'ここからが 本番', Fo(96), WHA, appear(t, at('rh', 'ここから', pre)), sw=3)
    return finish(im, gt)
def s_s4(t, Tt, gt, pre):
    th = at('s4', '人間の', pre)
    im = base('sw1.jpg' if t < th - 1 else 'sw4.jpg', t, Tt, 0.8, z0=1.0, z1=1.12); header(im, t, 4, 'マッコウクジラ', WHA)
    ti = at('s4', 'イカ', pre)
    if t > ti: fact(im, '深い海で イカを探して', appear(t, ti), 90, 360, 50)
    tr = at('s4', '一時間以上', pre)
    if t > tr: stopwatch(im, 1450, 560, 260, min(3600, 1800 + (t - tr) * 2000), WHA, appear(t, tr), label='1時間以上' if t > tr + 1 else None)
    if t > th:
        d = ImageDraw.Draw(im, 'RGBA'); a = appear(t, th); d.rectangle((0, 780, W, 1000), fill=(0, 0, 0, int(160 * a))); ppm = 18
        bar(d, 380, 840, 29 * ppm, 1, HUM, 22, int(220 * a)); alpha_text(im, (360, 840), '人間の記録', Fb(32), HUM, a, anchor='rm', sw=2)
        bar(d, 380, 930, 60 * ppm, ease((t - th) / 0.8), WHA, 22, int(240 * a)); alpha_text(im, (360, 930), 'マッコウクジラ', Fb(32), WHA, a, anchor='rm', sw=2)
        alpha_text(im, (380 + 60 * ppm + 30, 930), '2倍以上', Fo(48), WHITE, appear(t, th + 0.8), anchor='lm')
    ladder(im, 3, appear(t, 0.6), y0=280) if t < tr else None
    return finish(im, gt, caption=cap('sw1.jpg' if t < th - 1 else 'sw4.jpg'), src='出典：ナショナル ジオグラフィック（2013）。時間は目安')
def s_s5(t, Tt, gt, pre):
    tk = at('s5', 'およそ二時間', pre)
    im = base('es2.jpg' if t < tk else 'es0.jpg', t, Tt, 0.85, blue=0.05, z0=1.0, z1=1.12); header(im, t, 5, 'ゾウアザラシ', SEAL)
    ti = at('s5', 'アザラシの仲間', pre)
    if t > ti: fact(im, 'アザラシの仲間の 潜りの王者', appear(t, ti), 90, 360, 50, WHITE, SEAL)
    if t > tk: stopwatch(im, 1450, 600, 260, 7200, SEAL, appear(t, tk), label='約2時間')
    ladder(im, 4, appear(t, 0.6), y0=520, x=90) if t > tk else None
    return finish(im, gt, caption=cap('es2.jpg' if t < tk else 'es0.jpg'), src='出典：ナショナル ジオグラフィック（2013）。時間は目安')
def s_s6(t, Tt, gt, pre):
    tf = at('s6', 'ふだんの', pre); tr = at('s6', 'ところが', pre); tn = at('s6', 'なんと', pre)
    name = 'zc0.jpg' if t < tf else ('zc9.jpg' if t < tr else 'zc2.jpg')
    im = base(name, t, Tt, 0.8 if t < tn else 0.55, blue=0.08, z0=1.0, z1=1.15); header(im, t, 6, 'アカボウクジラ', WHA)
    tm = at('s6', 'マッコウクジラほど', pre)
    if tm < t < tr: fact(im, 'マッコウクジラほど 有名ではない 中くらいのクジラ', appear(t, tm), 90, 360, 48, WHITE, WHA)
    if tf < t < tr: fact(im, 'ふだんの潜水：約1時間', appear(t, tf), 90, 540, 56)
    if tr < t: fact(im, '2020年の研究', appear(t, tr), 90, 360, 50)
    if t > tn:
        k = appear(t, tn); m = min(222, (t - tn) * 120); alpha_text(im, (W / 2, 560), f'{int(m)}分', Fo(220), WHA, k, sw=6)
        tx = at('s6', '三時間', pre)
        if t > tx: alpha_text(im, (W / 2, 760), '＝ 3時間42分 息つぎなし', Fo(84), WHITE, appear(t, tx), sw=3)
        th = at('s6', '哺乳類', pre)
        if t > th: fact(im, '哺乳類で いちばん長い記録', appear(t, th), W / 2 - 430, 920, 58, WHITE, RED)
    return finish(im, gt, caption=cap(name), src='出典：Quick ほか（2020）Journal of Experimental Biology')
def race_min(t, pre):
    cues = [(at('race', '一分で', pre), 1.0), (at('race', '十二分で', pre), 11.9), (at('race', '二十九分で', pre), 29.05), (at('race', '一時間を', pre), 60.0),
            (at('race', '二時間で', pre), 120.0), (at('race', '最後まで', pre), 222.0)]
    t0 = at('race', '一分で', pre) - 1.5; pts = [(t0, 0.0)] + cues
    if t <= t0: return 0.0
    for (a, va), (b, vb) in zip(pts, pts[1:]):
        if t <= b: return va + (vb - va) * (t - a) / (b - a)
    return 222.0
def s_race(t, Tt, gt, pre):
    im = base('zc5.jpg', t, Tt, 0.35, z0=1.1, z1=1.2, blur=4); d = ImageDraw.Draw(im, 'RGBA'); d.rectangle((0, 0, W, H), fill=(4, 12, 26, 110))
    alpha_text(im, (90, 100), '6人が いっせいに潜ったら？', Fo(72), WHITE, appear(t, 0.05), anchor='lm')
    mn = race_min(t, pre); sec = mn * 60
    alpha_text(im, (W - 90, 100), f'{int(mn // 60)}:{int(mn % 60):02d}:{int(sec % 60):02d}', BE(120), ACC, appear(t, 0.05), anchor='rm', sw=2)
    alpha_text(im, (W - 90, 175), '経過時間（時:分:秒）', Fb(26), GREY, appear(t, 0.05), anchor='rm', sw=2)
    x0, x1 = 470, 1560; ppm = (x1 - x0) / 222
    for i, (nm, v, col, lab) in enumerate(LANES):
        y = 290 + i * 120; done = mn >= v
        d.line((x0, y + 45, x1, y + 45), fill=(255, 255, 255, 40), width=2)
        alpha_text(im, (x0 - 24, y), nm, Fo(40), col if not done or i == 5 else GREY, 1.0, anchor='rm', sw=2)
        L = min(mn, v) * ppm; d.rounded_rectangle((x0, y - 28, x0 + max(10, L), y + 28), 12, fill=(col if not done or i == 5 else (120, 125, 135)) + (235,))
        if done: alpha_text(im, (x0 + max(10, L) + 24, y), lab + ('  浮上' if i < 5 else ''), Fo(38), WHITE if i < 5 else WHA, 1.0, anchor='lm', sw=2)
    tb = at('race', '最後まで', pre)
    if t > tb + 0.3:
        k = appear(t, tb + 0.3); d.rounded_rectangle((x0 - 10, 290 + 5 * 120 - 45, x1 + 330, 290 + 5 * 120 + 45), 20, outline=WHA + (int(255 * k),), width=6)
    tx = at('race', '人間の世界記録の、およそ', pre)
    if t > tx: fact(im, '人間の世界記録の 約7.6倍', appear(t, tx), W / 2 - 380, 1000, 56, WHITE, WHA)
    return finish(im, gt, caption=cap('zc5.jpg'))
def heart(d, cx, cy, s, col, a):
    A = int(255 * a); d.ellipse((cx - s, cy - s * 0.8, cx, cy + s * 0.2), fill=col + (A,)); d.ellipse((cx, cy - s * 0.8, cx + s, cy + s * 0.2), fill=col + (A,))
    d.polygon([(cx - s * 0.98, cy - s * 0.18), (cx + s * 0.98, cy - s * 0.18), (cx, cy + s * 1.05)], fill=col + (A,))
def s_why1(t, Tt, gt, pre):
    im = base('zc1.jpg', t, Tt, 0.45, z0=1.0, z1=1.12, blur=2)
    alpha_text(im, (W / 2, 120), 'なぜ クジラは 長く止められる？', Fo(80), WHITE, appear(t, 0.05))
    ts = at('why1', '秘密は', pre)
    if t > ts: alpha_text(im, (W / 2, 230), '秘密は 3つ', Fo(64), ACC, appear(t, ts))
    t1 = at('why1', '一つ目', pre)
    if t > t1: S.card(im, 160, 320, 1600, 150, 1, '筋肉に 酸素をためる', appear(t, t1), col=WHA)
    tm = at('why1', 'ミオグロビン', pre)
    if t > tm:
        d = ImageDraw.Draw(im, 'RGBA'); a = appear(t, tm); d.rounded_rectangle((160, 540, 1760, 960), 26, fill=(0, 0, 0, int(160 * a)))
        alpha_text(im, (220, 610), '筋肉の「ミオグロビン」（酸素をためる たんぱく質）の量', Fo(44), WHITE, a, anchor='lm')
        ppx = 120; bar(d, 520, 730, 1 * ppx, 1, HUM, 34, int(235 * a)); alpha_text(im, (490, 730), '人間', Fo(44), HUM, a, anchor='rm')
        u = ease((t - tm - 0.6) / 1.2); bar(d, 520, 870, 10 * ppx, u, WHA, 34); alpha_text(im, (490, 870), '潜る動物', Fo(44), WHA, a, anchor='rm')
        alpha_text(im, (520 + 10 * ppx * max(u, 0.1) + 30, 870), '約10倍', Fo(56), WHITE, appear(t, tm + 1.6), anchor='lm')
    return finish(im, gt, caption=cap('zc1.jpg'), src='出典：Mirceta ほか（2013）Science／ナショナル ジオグラフィック（2013）')
def s_why2(t, Tt, gt, pre):
    th = at('why2', '実は', pre)
    if t < th:
        im = base('sw0.jpg', t, th, 0.45, z0=1.05, z1=1.15, blur=2); d = ImageDraw.Draw(im, 'RGBA')
        S.card(im, 160, 160, 1600, 150, 2, '心臓を ゆっくりにする', appear(t, 0.1), col=WHA)
        t2 = at('why2', '潜っている間', pre)
        if t > t2:   # 心臓の鼓動がだんだんゆっくりに
            a = appear(t, t2); el = t - t2; rate = max(0.5, 2.2 - el * 0.35); ph = (el * rate) % 1.0; s = 70 * (1 + 0.22 * math.exp(-ph * 8))
            heart(d, 420, 520, s, RED, a); alpha_text(im, (620, 500), 'ドクン…  ドクン……  ドクン………', Fo(50), WHITE, a, anchor='lm')
            alpha_text(im, (620, 590), '酸素の使いすぎを防ぐ', Fo(46), ACC, appear(t, at('why2', '酸素の', pre)), anchor='lm')
        t3 = at('why2', '三つ目', pre)
        if t > t3: S.card(im, 160, 720, 1600, 150, 3, '血を 脳と心臓に 優先して送る', appear(t, t3), col=WHA)
        return finish(im, gt, caption=cap('sw0.jpg'), src='出典：ナショナル ジオグラフィック（2013）／The Conversation（2025）')
    im = base('fd3.jpg', t - th, Tt - th, 0.6, z0=1.15, z1=1.25)
    fact(im, '人間にも 少しだけ 似たしくみ', appear(t, th), 90, 380, 60, WHITE, HUM)
    tf = at('why2', '顔を', pre)
    if t > tf: fact(im, '顔を水につけると 心臓がゆっくりに（潜水反射）', appear(t, tf), 90, 580, 52)
    return finish(im, gt, caption=cap('fd3.jpg'))
def s_japan(t, Tt, gt, pre):
    im = R.darkbg(W, H, (12, 30, 34)).copy(); d = ImageDraw.Draw(im, 'RGBA')
    alpha_text(im, (W / 2, 100), '日本の 身近なもので比べると', Fo(76), WHITE, appear(t, 0.05))
    cx, cy, rx, ry = 620, 600, 380, 330
    ty = at('japan', '山手線は', pre); a = appear(t, ty)
    d.ellipse((cx - rx, cy - ry, cx + rx, cy + ry), outline=(150, 200, 90, int(255 * a)), width=18)
    alpha_text(im, (cx, cy - 40), '山手線', Fo(70), (170, 220, 110), a); alpha_text(im, (cx, cy + 50), '1周 約1時間', Fo(52), WHITE, appear(t, at('japan', '一周', pre)))
    def runner(laps, col, lab, k):
        ang = 2 * math.pi * laps; x = cx + rx * math.sin(ang); y = cy - ry * math.cos(ang)
        if laps < 1:   # まわった分を太く
            pts = [(cx + rx * math.sin(2 * math.pi * laps * j / 40), cy - ry * math.cos(2 * math.pi * laps * j / 40)) for j in range(41)]
            d.line(pts, fill=col + (int(255 * k),), width=22)
        d.ellipse((x - 26, y - 26, x + 26, y + 26), fill=col + (int(255 * k),), outline=(255, 255, 255, int(255 * k)), width=4)
    th = at('japan', '人間の世界記録', pre); tw = at('japan', 'アカボウクジラの', pre)
    if t > th:
        u = ease((t - th) / 2.0); runner(29.05 / 60 * u, HUM, '', appear(t, th))
        alpha_text(im, (1150, 400), '人間の記録 29分', Fo(56), HUM, appear(t, th), anchor='lm'); alpha_text(im, (1150, 480), '→ 半周も まわれない', Fo(50), WHITE, appear(t, at('japan', '半周', pre)), anchor='lm')
    if t > tw:
        u = ease((t - tw) / 3.5); laps = 3.7 * u; runner(laps % 1.0 if laps < 3.69 else 0.7, WHA, '', appear(t, tw))
        alpha_text(im, (1150, 650), 'アカボウクジラ 3時間42分', Fo(56), WHA, appear(t, tw), anchor='lm')
        alpha_text(im, (1150, 760), f'→ 約{min(3.5, laps):.1f}周' if u < 1 else '→ 約3周半', Fo(80), WHITE, appear(t, tw + 0.5), anchor='lm', sw=2)
    tn = at('japan', 'そのあいだ', pre)
    if t > tn: fact(im, 'そのあいだ ずっと 息つぎなし', appear(t, tn), 1110, 920, 52, WHITE, WHA)
    return finish(im, gt, src='山手線1周は約1時間（目安）。3時間42分÷60分＝約3.7周')
def s_verdict(t, Tt, gt, pre):
    tb = at('verdict', 'でも', pre)
    im = base('zc9.jpg' if t < tb else 'fd1.jpg', t, Tt, 0.55, blue=0.08, z0=1.0, z1=1.12)
    alpha_text(im, (W / 2, 130), '結論：息止め勝負は クジラの圧勝', Fo(76), WHITE, appear(t, 0.05))
    if t < tb:
        alpha_text(im, (W * 0.27, 400), '人間の最高記録', Fo(54), HUM, appear(t, at('verdict', '人間の最高', pre)))
        alpha_text(im, (W * 0.27, 540), '29分3秒', Fo(120), HUM, appear(t, at('verdict', '二十九分三秒', pre)), sw=3)
        alpha_text(im, (W * 0.73, 400), 'アカボウクジラ', Fo(54), WHA, appear(t, at('verdict', 'アカボウクジラは', pre)))
        alpha_text(im, (W * 0.73, 540), '3時間42分', Fo(120), WHA, appear(t, at('verdict', '三時間', pre)), sw=3)
        alpha_text(im, (W / 2, 540), 'VS', BE(150), WHITE, appear(t, 0.3))
    else:
        alpha_text(im, (W / 2, 420), 'でも 人間の29分も', Fo(84), WHITE, appear(t, tb))
        alpha_text(im, (W / 2, 580), 'ふつうの人の 約30倍', Fo(110), HUM, appear(t, at('verdict', 'ふつうの人', pre)), sw=3)
        fact(im, '訓練と 酸素の力で ここまで伸びた', appear(t, at('verdict', '訓練と', pre)), W / 2 - 470, 820, 60)
    return finish(im, gt, caption=cap('zc9.jpg' if t < tb else 'fd1.jpg'))
def s_safety(t, Tt, gt, pre):
    im = base('fd4.jpg', t, Tt, 0.4, z0=1.1, z1=1.2, blur=3); d = ImageDraw.Draw(im, 'RGBA'); a = appear(t, 0.1)
    d.rounded_rectangle((200, 220, W - 200, 860), 30, fill=(30, 0, 0, int(200 * a)), outline=RED + (int(255 * a),), width=6)
    alpha_text(im, (W / 2, 320), '⚠ 大事なことを ひとつ', Fo(70), RED, a)
    alpha_text(im, (W / 2, 470), '世界記録は 安全の係が そばにいる場所での挑戦', Fo(54), WHITE, appear(t, at('safety', '世界記録', pre)))
    alpha_text(im, (W / 2, 660), 'プールやお風呂で 一人で', Fo(66), WHITE, appear(t, at('safety', 'プール', pre)))
    alpha_text(im, (W / 2, 770), '息止めの練習をしないで', Fo(76), RED, appear(t, at('safety', '息止めの練習', pre)), sw=3)
    return finish(im, gt, caption=cap('fd4.jpg'))
def s_outro(t, Tt, gt, pre):
    im = Image.new('RGB', (W, H)); u = t / Tt
    im.paste(kb('fd1.jpg', W // 2 - 8, H, u, bright=0.45, blue=0.1, blur=2), (0, 0)); im.paste(kb('zc2.jpg', W // 2 - 8, H, u, bright=0.45, blue=0.1, blur=2), (W // 2 + 8, 0))
    alpha_text(im, (W / 2, 360), 'あなたは 何秒', Fo(110), WHITE, appear(t, 0.1))
    alpha_text(im, (W / 2, 520), '息を止めていられる？', Fo(110), ACC, appear(t, at('outro', '息を', pre)))
    alpha_text(im, (W / 2, 740), 'コメントで 教えてね！', Fo(76), ICE, appear(t, at('outro', 'コメント', pre)))
    return finish(im, gt, caption=cap('fd1.jpg', 'zc2.jpg'))
def s_end(t, Tt, gt, pre):
    im = base('sw0.jpg', t, Tt, 0.35, z0=1.2, z1=1.25, blur=8); im = vignette(im, 0.6)
    S.endscreen(im, gt, appear(t, 0.0, 0.6)); return im
ORDER = [('hook', s_hook, 0.15, 0.4), ('title', s_title, 0.3, 0.5), ('s1', s_s1, 0.4, 0.8), ('s2', s_s2, 0.4, 0.8), ('s3', s_s3, 0.4, 1.0),
         ('rh', s_rh, 0.3, 0.8), ('s4', s_s4, 0.4, 0.8), ('s5', s_s5, 0.4, 0.8), ('s6', s_s6, 0.4, 1.0), ('race', s_race, 0.4, 1.5),
         ('why1', s_why1, 0.4, 0.8), ('why2', s_why2, 0.3, 0.8), ('japan', s_japan, 0.4, 1.0), ('verdict', s_verdict, 0.4, 0.8), ('safety', s_safety, 0.3, 0.8), ('outro', s_outro, 0.3, 1.0)]
ENDT = 12.0
def plan():
    out = []; off = 0.0
    for k, fn, pre, post in ORDER:
        Tt = pre + D[k] + post; out.append((k, fn, pre, off, Tt)); off += Tt
    out.append(('end', s_end, 0.5, off, ENDT)); off += ENDT
    return out, off
if __name__ == '__main__':
    P, total = plan()
    if len(sys.argv) > 2 and sys.argv[2] == 'still':
        import os; os.makedirs(f'{G}/still', exist_ok=True)
        only = sys.argv[3] if len(sys.argv) > 3 else None
        for k, fn, pre, off, Tt in P:
            if only and k != only: continue
            for j, u in enumerate((0.15, 0.4, 0.65, 0.92)):
                fn(Tt * u, Tt, off + Tt * u, pre).convert('RGB').resize((960, 540)).save(f'{G}/still/{k}_{j}.jpg', quality=85)
        print('stills', total); sys.exit()
    part = int(sys.argv[2]) if len(sys.argv) > 2 else None
    json.dump({'scenes': [(k, off, Tt, pre) for k, fn, pre, off, Tt in P], 'total': total}, open(f'{G}/main_plan.json', 'w'))
    n = int(round(total * 30)); rng_ = range(n) if part is None else (range(0, n // 2) if part == 0 else range(n // 2, n))
    p = R.writer(f'{G}/main_video{"" if part is None else part}.mp4', W, H); idx = 0
    for i in rng_:
        gt = i / 30
        while idx + 1 < len(P) and gt >= P[idx + 1][3]: idx += 1
        k, fn, pre, off, Tt = P[idx]
        p.stdin.write(fn(gt - off, Tt, gt, pre).convert('RGB').tobytes())
    p.stdin.close(); p.wait(); print('main video', total)
