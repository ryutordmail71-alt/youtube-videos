"""ヒグマ vs アムールトラ：本編の場面（python3 tscn.py main [still [key]] / main 0|1）"""
import json, math, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
import prnd as R
R.PH = '/home/claude/tvb/ph'
from prnd import Fo, Fb, Mi, BE, PALE, GOLD, RED, GREY, CYAN, ICE, ctext, ease, fade, kb, fog, vignette, alpha_text
import ddraw as S
import pcont as C
G = '/home/claude/tvb'; D = json.load(open(f'{G}/dur.json')); W, H = 1920, 1080
NOTE = '※実データをもとにした、単純化した空想のシミュレーションです（大きさ・重さは資料による目安）'
TIG = (255, 160, 90); BEA = (130, 195, 255)
CAP = json.load(open(f'{G}/cap.json'))
def at(key, sub, pre):
    s = C.NAR[key]; i = s.index(sub); return pre + D[key] * i / len(s)
def appear(t, t0, d=0.5): return ease((t - t0) / d)
def finish(im, gt, fogk=0.0, caption=None, src=None):
    if fogk: fog(im, gt, fogk, col=(90, 110, 140))
    vignette(im, 0.6); d = ImageDraw.Draw(im, 'RGBA')
    if caption: d.text((W - 24, 40), caption, font=Fb(26), fill=(225, 228, 235), anchor='rm', stroke_width=2, stroke_fill=(0, 0, 0))
    if src: d.text((24, H - 44), src, font=Fb(24), fill=(200, 205, 215), anchor='ls', stroke_width=2, stroke_fill=(0, 0, 0))
    d.text((W - 22, H - 12), NOTE, font=Fb(20), fill=(215, 218, 225), anchor='rs', stroke_width=2, stroke_fill=(0, 0, 0)); return im
def cap(*names): return '／'.join(CAP[n] if i == 0 else CAP[n].replace('写真：', '') for i, n in enumerate(names))
def base(name, t, Tt, dark=0.75, **kw):
    kw.setdefault('blue', 0.12); return kb(name, W, H, t / max(Tt, 1), bright=dark, **kw).copy()
def half(name, u, w, h, dark=0.8, **kw):
    kw.setdefault('blue', 0.1); return kb(name, w, h, u, bright=dark, **kw)
def box(im, x, y, w, h, a, col=GOLD):
    if a <= 0.01: return
    d = ImageDraw.Draw(im, 'RGBA'); d.rounded_rectangle((x, y, x + w, y + h), 22, fill=(6, 10, 20, int(215 * a)), outline=col + (int(255 * a),), width=4)
def fact(im, s, a, x, y, size=54, col=PALE, bcol=GOLD):
    if a <= 0.01: return
    f = Mi(size); w = f.getbbox(s)[2] + 70; box(im, x, y - size * 0.95, w, size * 1.9, a, bcol); alpha_text(im, (x + 35, y), s, f, col, a, anchor='lm', sw=0)
def human(d, x, yb, hp, a=1.0, col=(200, 210, 225)):
    c = col + (int(255 * a),); hr = hp * 0.12
    d.ellipse((x - hr, yb - hp, x + hr, yb - hp + 2 * hr), fill=c)
    bw = hp * 0.26; d.rounded_rectangle((x - bw / 2, yb - hp + 2.3 * hr, x + bw / 2, yb - hp * 0.45), max(1, hp * 0.06), fill=c)
    lw = hp * 0.1; d.rectangle((x - bw / 2, yb - hp * 0.47, x - bw / 2 + lw, yb), fill=c); d.rectangle((x + bw / 2 - lw, yb - hp * 0.47, x + bw / 2, yb), fill=c)
def split(t, Tt, left, right, dark=0.75, gap=8, lkw=None, rkw=None, **kw):
    """左右に写真2枚（左＝ヒグマ、右＝アムールトラ）"""
    im = Image.new('RGB', (W, H), (0, 0, 0)); u = t / max(Tt, 1)
    im.paste(half(left, u, W // 2 - gap, H, dark, **dict(dict(z0=1.0, z1=1.1), **(lkw or {})), **kw), (0, 0))
    im.paste(half(right, u, W // 2 - gap, H, dark, **dict(dict(z0=1.1, z1=1.0), **(rkw or {})), **kw), (W // 2 + gap, 0)); return im
def roundhead(im, t, no, name):
    a = appear(t, 0.0, 0.5); g = Image.new('L', (W, 230), 0); gd = ImageDraw.Draw(g)
    for i in range(230): gd.line((0, i, W, i), fill=int(200 * (1 - i / 230) ** 1.2))
    im.paste((0, 0, 0), (0, 0, W, 230), g.point(lambda v: int(v * a)))
    alpha_text(im, (W / 2, 78), f'第{no}回戦', Mi(70), GOLD, a); alpha_text(im, (W / 2, 160), name, Mi(84), PALE, appear(t, 0.25))
def labels(im, a):
    alpha_text(im, (W * 0.25, 290), 'ヒグマ（オス）', Mi(64), BEA, a); alpha_text(im, (W * 0.75, 290), 'アムールトラ（オス）', Mi(64), TIG, a)
def winner(im, t, t0, who):
    a = appear(t, t0, 0.35)
    if a <= 0.01: return
    x = {'tiger': W * 0.75, 'bear': W * 0.25, 'draw': W * 0.5}[who]; d = ImageDraw.Draw(im, 'RGBA'); s = 1 + 0.25 * (1 - a)
    txt = {'tiger': 'WIN！ トラ', 'bear': 'WIN！ ヒグマ', 'draw': '引き分け'}[who]
    col = (140, 20, 20) if who != 'draw' else (40, 50, 80)
    d.rounded_rectangle((x - 300 * s, 430 - 85 * s, x + 300 * s, 430 + 85 * s), 30, fill=col + (int(220 * a),), outline=(255, 255, 255, int(255 * a)), width=6)
    alpha_text(im, (x, 430), txt, Mi(int(90 * s)), (255, 255, 255), a)
# ---------- 場面 ----------
def s_hook(t, Tt, gt, pre):
    if t < 0.3:
        im = base('t1.jpg', 1, 2, 1.0, blue=0.0, z0=1.15, z1=1.15); ctext(ImageDraw.Draw(im), (W / 2, 160), '勝つのは どっち？', Mi(120), GOLD, sw=5); return finish(im, gt)
    ta = at('hook', '答えは', pre)
    im = split(t, Tt, 'b1.jpg', 't1.jpg', 0.95, blue=0.0)
    d = ImageDraw.Draw(im, 'RGBA'); d.rectangle((0, 0, W, 250), fill=(0, 0, 0, 120))
    alpha_text(im, (W / 2, 120), '本当に強いのは どっち？', Mi(100), PALE, 1.0)
    alpha_text(im, (W * 0.25, 900), 'ヒグマ', Mi(100), BEA, 1.0); alpha_text(im, (W * 0.75, 900), 'アムールトラ', Mi(100), TIG, 1.0)
    pul = 1 + 0.06 * math.sin(gt * 5); alpha_text(im, (W / 2, 560), 'VS', BE(int(220 * pul)), GOLD, 1.0, sw=4)
    if t > ta: fact(im, '答えは ロシアの森 22年の記録に', appear(t, ta), W / 2 - 470, 380, 56)
    return finish(im, gt, caption=cap('b1.jpg', 't1.jpg'))
def s_title(t, Tt, gt, pre):
    im = base('f1.jpg', t, Tt, 0.45, z0=1.1, z1=1.2, blur=3)
    alpha_text(im, (W / 2, 120), '実データで 3つの勝負', Mi(96), GOLD, appear(t, 0.1))
    for i, (k, s) in enumerate((('長さ', '① 体の長さ'), ('重さ', '② 重さ'), ('ジャンプ', '③ ジャンプ'))):
        tk = at('title', k, pre); a = appear(t, tk, 0.4); x = 230 + i * 510
        box(im, x, 300, 450, 150, a); alpha_text(im, (x + 225, 375), s, Mi(60), PALE, a)
    tr = at('title', '最後に', pre); fact(im, '＋ 最後に 本物の森の記録', appear(t, tr), W / 2 - 380, 590, 60, GOLD)
    tq = at('title', 'さあ', pre)
    if t > tq: alpha_text(im, (W / 2, 820), 'あなたの予想は？ ヒグマ？ トラ？', Mi(76), ICE, appear(t, tq))
    return finish(im, gt, 0.06, caption=cap('f1.jpg'))
def s_r1(t, Tt, gt, pre):
    im = split(t, Tt, 'b2.jpg', 't4.jpg', 0.8); roundhead(im, t, 1, '体の長さ（しっぽなし）'); labels(im, appear(t, 0.6))
    a = appear(t, 0.3); d = ImageDraw.Draw(im, 'RGBA'); d.rectangle((0, 640, W, 1040), fill=(0, 0, 0, int(175 * a))); ppm = 420; x0 = 330
    human(d, 170, 1000, 1.7 * ppm * 0.45, a); alpha_text(im, (170, 1000 - 1.7 * ppm * 0.45 - 24), '人 1.7m（縮小）', Fb(24), GREY, a, sw=2)
    tT = at('r1', 'アムールトラは', pre); tB = at('r1', '対する', pre); tS = at('r1', 'トラには', pre)
    uT = ease((t - tT) / 1.0)
    if uT > 0:   # トラ：1.7〜2.3m（濃い部分＝1.7m、うすい部分＝2.3mまで）
        y = 740; d.rounded_rectangle((x0, y - 34, x0 + 1.7 * ppm * uT, y + 34), 14, fill=TIG + (235,))
        if uT > 0.6: d.rounded_rectangle((x0 + 1.7 * ppm - 10, y - 34, x0 + (1.7 + 0.6 * ease((t - tT - 0.6) / 0.8)) * ppm, y + 34), 14, fill=TIG + (110,))
        alpha_text(im, (x0 + 2.3 * ppm + 24, y), 'トラ 約1.7〜2.3m', Mi(46), TIG, fade(uT * 2 - 0.5), anchor='lm')
        if t > tS:
            k = appear(t, tS); xs = x0 + 2.3 * ppm
            for xx in range(int(xs), int(xs + 1.0 * ppm * k), 30): d.line((xx, y + 44, xx + 16, y + 44), fill=TIG + (200,), width=5)
            alpha_text(im, (xs + 0.5 * ppm, y + 80), 'しっぽ 1m以上（数えない）', Fb(30), TIG, k, sw=2)
    uB = ease((t - tB) / 1.0)
    if uB > 0:
        y = 900; d.rounded_rectangle((x0, y - 34, x0 + 2.0 * ppm * uB, y + 34), 14, fill=BEA + (235,))
        alpha_text(im, (x0 + 2.0 * ppm + 24, y), 'ヒグマ 約2m', Mi(46), BEA, fade(uB * 2 - 0.5), anchor='lm')
    winner(im, t, at('r1', '一回戦は', pre) + 0.4, 'draw')
    return finish(im, gt, caption=cap('b2.jpg', 't4.jpg'), src='トラ：秋田市大森山動物園／ヒグマ：札幌市')
def s_r2(t, Tt, gt, pre):
    im = split(t, Tt, 'b1.jpg', 't3.jpg', 0.7, lkw=dict(cx0=0.45, cx1=0.5)); roundhead(im, t, 2, '重さ'); labels(im, appear(t, 0.5))
    d = ImageDraw.Draw(im, 'RGBA'); d.rectangle((0, 600, W, 1040), fill=(0, 0, 0, 175)); ppk = 3.0; x0 = 330
    rows = [('トラ', 180, 306, 'アムールトラのオス', TIG, '180〜306kg'), ('ヒグマ', 150, 400, 'ヒグマのオスは', BEA, '150〜400kg')]
    for i, (nm, lo, hi, k, col, lab) in enumerate(rows):
        u = ease((t - at('r2', k, pre)) / 1.0)
        if u <= 0: continue
        y = 700 + i * 140; alpha_text(im, (x0 - 24, y), nm, Mi(48), col, fade(u * 3), anchor='rm', sw=2)
        d.rounded_rectangle((x0, y - 42, x0 + lo * ppk * u, y + 42), 12, fill=col + (235,))
        if u > 0.5:
            v = ease((t - at('r2', k, pre) - 0.5) / 0.8); d.rounded_rectangle((x0 + lo * ppk - 10, y - 42, x0 + (lo + (hi - lo) * v) * ppk, y + 42), 12, fill=col + (120,))
        alpha_text(im, (x0 + hi * ppk + 20, y), lab, Mi(46), col, fade(u * 2 - 0.5), anchor='lm')
    tw = at('r2', '世界最大', pre)
    if tw < t < at('r2', 'でも', pre): fact(im, '世界最大の ネコの仲間', appear(t, tw), 1150, 560, 50, TIG)
    td = at('r2', '大きなヒグマ', pre)
    if t > td:
        fact(im, '差は 100kg近く ＝ 大人 約1.5人ぶん', appear(t, at('r2', '大人', pre)), 1010, 560, 46, BEA)
    winner(im, t, at('r2', '二回戦は', pre) + 0.3, 'bear')
    return finish(im, gt, caption=cap('b1.jpg', 't3.jpg'), src='トラ：ギネス世界記録・トロント動物園／ヒグマ：札幌市（いずれもオス・目安）')
def s_r3(t, Tt, gt, pre):
    tb = at('r3', 'ヒグマのジャンプ', pre); tw = at('r3', '三回戦は', pre)
    if t < tb:
        im = base('t3.jpg', t, tb, 0.8, z0=1.0, z1=1.12); roundhead(im, t, 3, 'ジャンプ')
        d = ImageDraw.Draw(im, 'RGBA'); a = appear(t, 0.4); d.rectangle((0, 560, W, 1040), fill=(0, 0, 0, int(170 * a)))
        ppm = 200; x0 = 260; yg = 960; d.line((60, yg, W - 60, yg), fill=(200, 210, 225, int(255 * a)), width=4)
        for m in range(0, 8): d.line((x0 + m * ppm, yg - 10, x0 + m * ppm, yg + 10), fill=(200, 210, 225, int(255 * a)), width=3); alpha_text(im, (x0 + m * ppm, yg + 36), f'{m}m', Fb(28), GREY, a, sw=2)
        tc = at('r3', 'ふつうの', pre)
        if t > tc:   # 乗用車（約4.5m）の影
            k = appear(t, tc); cx0 = x0 + 1.25 * ppm; cl = 4.5 * ppm
            d.rounded_rectangle((cx0, yg - 120, cx0 + cl, yg - 40), 26, fill=(150, 160, 180, int(170 * k)))
            d.rounded_rectangle((cx0 + cl * 0.22, yg - 185, cx0 + cl * 0.72, yg - 110), 30, fill=(150, 160, 180, int(170 * k)))
            for wx in (cx0 + cl * 0.2, cx0 + cl * 0.8): d.ellipse((wx - 38, yg - 76, wx + 38, yg), fill=(40, 44, 55, int(230 * k)))
            alpha_text(im, (cx0 + cl / 2, yg - 220), '乗用車 約4.5m', Fb(34), PALE, k, sw=2)
        tj = at('r3', '一回で', pre)
        for L, tt0, col in ((5.0, tj, TIG), (7.0, tj + 1.6, (255, 205, 150))):
            u = fade((t - tt0) / 1.4)
            if u <= 0: continue
            hmax = L * 0.28; pts = []   # 放物線（同じ角度で跳んだときの形）
            for j in range(41):
                s_ = u * j / 40; x = x0 + L * ppm * s_; y = yg - 4 * hmax * ppm * s_ * (1 - s_); pts.append((x, y))
            d.line(pts, fill=col + (255,), width=7); hx, hy = pts[-1]; d.ellipse((hx - 16, hy - 16, hx + 16, hy + 16), fill=col + (255,))
            if u >= 1: alpha_text(im, (x0 + L * ppm, yg - 40 - (0 if L == 5 else 0)), f'{L:.0f}m', Mi(54), col, appear(t, tt0 + 1.4), anchor='mm')
        if t > tj + 0.3: alpha_text(im, (W / 2, 640), 'トラ：ひと跳び 5〜7m', Mi(76), TIG, appear(t, tj + 0.3))
        return finish(im, gt, caption=cap('t3.jpg'), src='トラ：トロント動物園（獲物に飛びかかるとき）。弧の高さはイメージ')
    im = base('b2.jpg', t - tb, Tt - tb, 0.7, z0=1.05, z1=1.18); roundhead(im, 1, 3, 'ジャンプ')
    fact(im, 'ヒグマのジャンプ：はっきりした記録なし', appear(t, tb), 70, 380, 56, PALE, BEA)
    alpha_text(im, (1580, 560), '？', Mi(260), BEA, appear(t, tb + 0.3) * (1 - appear(t, tw + 0.1, 0.3)))
    if t > at('r3', '数字で', pre):
        d = ImageDraw.Draw(im, 'RGBA'); a = appear(t, at('r3', '数字で', pre)); d.rectangle((0, 700, W, 900), fill=(0, 0, 0, int(150 * a)))
        alpha_text(im, (W / 2, 800), '数字で比べられるのは トラだけ', Mi(60), TIG, a)
    winner(im, t, tw + 0.3, 'tiger')
    return finish(im, gt, caption=cap('b2.jpg'))
def s_rh(t, Tt, gt, pre):
    tb = at('rh', 'では', pre)
    im = base('f2.jpg', t, Tt, 0.5 if t < tb else 0.35, z0=1.0, z1=1.25, blur=2)
    a = appear(t, 0.05); alpha_text(im, (W / 2, 180), '数字の勝負', Mi(70), PALE, a)
    for i, (lab, col, sub) in enumerate((('1勝', BEA, 'イッショオ'), ('1敗', BEA, 'イッショオ'), ('引き分け 1', PALE, 'そして'))):
        pass
    alpha_text(im, (W * 0.25, 380), 'ヒグマ', Mi(70), BEA, a); alpha_text(im, (W * 0.75, 380), 'トラ', Mi(70), TIG, a)
    alpha_text(im, (W * 0.25, 500), '1勝', BE(0) if False else Mi(110), BEA, a); alpha_text(im, (W * 0.75, 500), '1勝', Mi(110), TIG, a)
    alpha_text(im, (W / 2, 500), '引き分け 1', Mi(56), PALE, appear(t, at('rh', '引き分け', pre)))
    if t > tb:
        alpha_text(im, (W / 2, 760), 'でも 本物の森では？', Mi(90), GOLD, appear(t, tb))
        alpha_text(im, (W / 2, 900), 'ここからが 本番', Mi(70), PALE, appear(t, at('rh', 'ここから', pre)))
    return finish(im, gt, 0.1, caption=cap('f2.jpg'))
def dots(im, n, x0, y0, cols, gap, r, colf, a=1.0):
    d = ImageDraw.Draw(im, 'RGBA')
    for i in range(n):
        x = x0 + (i % cols) * gap; y = y0 + (i // cols) * gap; c = colf(i)
        if c: d.ellipse((x - r, y - r, x + r, y + r), fill=c[:3] + (int(c[3] * a),))
def s_rec1(t, Tt, gt, pre):
    tr = at('rec1', '研究者', pre)
    if t < tr:
        im = Image.new('RGB', (W, H), (10, 16, 28)); u = ease(t / max(tr, 1)); sc = 34 + 10 * u
        P = SD.worldmap(im, W * 0.5, H * 0.52, sc, 44.5, 137.5, a=1.0, hi=('Japan',), hi_col=(60, 80, 120))
        d = ImageDraw.Draw(im, 'RGBA'); x, y = P(39.5, 134.0); alpha_text(im, (x, y), '日本海', Fb(40), GREY, 1.0, sw=0)
        alpha_text(im, (90, 110), '舞台：ロシアの森', Mi(64), GOLD, appear(t, 0.05), anchor='lm')
        SD.pin(im, P, 45.5, 136.3, 'シホテ・アリニ山脈', gt, appear(t, at('rec1', 'シホテ', pre) - 0.3), TIG, 'l', 54)
        SD.pin(im, P, 43.3, 142.6, '北海道', gt, appear(t, at('rec1', '北海道', pre)), BEA, 'r', 54)
        tl = at('rec1', 'ここでは', pre)
        if t > tl: fact(im, 'アムールトラと ヒグマが 同じ森で暮らす', appear(t, tl), 90, 960, 52)
        return finish(im, gt, src='地図：Natural Earth')
    im = base('tr.jpg', t - tr, Tt - tr, 0.45, z0=1.05, z1=1.18)
    alpha_text(im, (W / 2, 200), '1992〜2013年（22年間）', Mi(84), GOLD, appear(t, tr))
    alpha_text(im, (W / 2, 330), 'トラが しとめた獲物を 探して歩いた', Mi(64), PALE, appear(t, at('rec1', 'トラが', pre)))
    tf = at('rec1', '見つかった', pre)
    if t > tf:
        k = int(763 * ease((t - tf) / 1.6)); alpha_text(im, (W / 2, 620), f'{k}', BE(300), TIG, appear(t, tf)); alpha_text(im, (W / 2, 820), '見つかった獲物', Mi(66), PALE, appear(t, tf))
    return finish(im, gt, 0.05, caption=cap('tr.jpg'), src='出典：Seryodkin ほか（2018）Biology Bulletin')
def s_rec2(t, Tt, gt, pre):
    im = base('f2.jpg', t, Tt, 0.3, z0=1.1, z1=1.2, blur=6)
    tf = at('rec2', 'トラのフン', pre)
    if t < tf:
        alpha_text(im, (90, 100), 'トラが しとめた獲物 763', Mi(56), PALE, 1.0, anchor='lm')
        tb = at('rec2', 'クマは', pre); BE_ = set(np.random.default_rng(3).choice(763, 17, replace=False).tolist())   # 763のうち 17（2.2%）
        def col(i): return (BEA + (255,)) if (t > tb and i in BE_ and i <= (t - tb) * 600) else (TIG + (150,))
        dots(im, 763, 120, 200, 42, 26, 9, col)
        alpha_text(im, (1800, 300), '', Fb(10), PALE, 1.0)
        if t > tb:
            a = appear(t, tb); d = ImageDraw.Draw(im, 'RGBA'); d.rounded_rectangle((1240, 600, 1880, 960), 24, fill=(5, 10, 20, int(220 * a)), outline=BEA + (int(255 * a),), width=4)
            alpha_text(im, (1560, 680), 'クマ', Mi(64), BEA, a); alpha_text(im, (1560, 800), '2.2%', BE(150), BEA, a)
            alpha_text(im, (1560, 910), '約45回に1回', Mi(60), PALE, appear(t, at('rec2', 'およそ', pre)))
        return finish(im, gt, src='出典：Seryodkin ほか（2018）。クマ＝ヒグマとツキノワグマ（シホテ・アリニ、1992〜2013年）')
    alpha_text(im, (90, 100), 'トラのフン 430個', Mi(56), PALE, appear(t, tf), anchor='lm')
    t8 = at('rec2', '八・四', pre); BS = set(np.random.default_rng(5).choice(430, 36, replace=False).tolist())   # 430のうち 36（8.4%）
    k = int(430 * ease((t - tf) / 1.2))
    def col2(i): return (BEA + (255,)) if (t > t8 and i in BS) else ((170, 140, 110, 200) if i < k else None)
    dots(im, 430, 130, 200, 30, 34, 12, col2)
    if t > t8:
        a = appear(t, t8); d = ImageDraw.Draw(im, 'RGBA'); d.rounded_rectangle((1240, 600, 1880, 960), 24, fill=(5, 10, 20, int(220 * a)), outline=BEA + (int(255 * a),), width=4)
        alpha_text(im, (1560, 680), 'クマの毛など', Mi(56), BEA, a); alpha_text(im, (1560, 810), '8.4%', BE(150), BEA, a)
    ts = at('rec2', 'トラは', pre)
    if t > ts:
        a = appear(t, ts); d = ImageDraw.Draw(im, 'RGBA'); d.rectangle((0, 830, 1200, 1000), fill=(0, 0, 0, int(200 * a)))
        alpha_text(im, (600, 915), 'トラは クマを しとめることがある', Mi(58), TIG, a)
    return finish(im, gt, src='出典：Seryodkin ほか（2018）Biology Bulletin')
def s_rec2b(t, Tt, gt, pre):
    im = base('t3.jpg', t, Tt, 0.35, z0=1.15, z1=1.25, blur=5)
    alpha_text(im, (90, 110), '別の研究：GPSの首輪で追跡', Mi(60), GOLD, appear(t, 0.05), anchor='lm')
    alpha_text(im, (90, 210), '2009〜2012年', Mi(56), PALE, appear(t, at('rec2b', '二〇〇九', pre)), anchor='lm')
    tg = at('rec2b', 'トラに', pre)
    if t > tg and t < at('rec2b', '見つかった', pre): fact(im, 'トラに GPSの首輪 → 動きを追って 獲物を探す', appear(t, tg), 230, 450, 56)
    tf = at('rec2b', '見つかった', pre); th = at('rec2b', 'ヒグマは', pre)
    k = int(111 * ease((t - tf) / 1.2)) if t > tf else 0
    def col(i): return (BEA + (255,)) if (t > th and i == 55) else (TIG + (200,) if i < k else None)
    dots(im, 111, 230, 360, 37, 40, 15, col)
    if t > tf: alpha_text(im, (W / 2, 520 + 60), f'見つかった獲物 {k}', Mi(56), PALE, appear(t, tf))
    if t > th:
        d = ImageDraw.Draw(im, 'RGBA'); x = 230 + (55 % 37) * 40; y = 360 + (55 // 37) * 40; r = 30 + 6 * math.sin(gt * 4)
        d.ellipse((x - r, y - r, x + r, y + r), outline=BEA + (255,), width=5)
        alpha_text(im, (W / 2, 690), 'ヒグマは 1頭', Mi(90), BEA, appear(t, th))
    tn = at('rec2b', 'ふだんの', pre)
    if t > tn: fact(im, 'ふだんの獲物：シカ・イノシシ', appear(t, tn), W / 2 - 430, 880, 60)
    return finish(im, gt, caption=cap('t3.jpg'), src='出典：Miller ほか（2013）Journal of Mammalogy')
def s_rec3(t, Tt, gt, pre):
    im = base('b3.jpg', t, Tt, 0.55, z0=1.0, z1=1.15)
    alpha_text(im, (90, 130), 'でも クマも やられっぱなしではない', Mi(70), PALE, appear(t, 0.05), anchor='lm')
    alpha_text(im, (90, 250), 'トラの獲物を 横取り', Mi(90), BEA, appear(t, at('rec3', '横取り', pre) - 0.4), anchor='lm')
    for i, (k, s) in enumerate((('トラが', 'トラが はなれたあとに 食べる'), ('ときには', 'トラを 追いはらって うばう'), ('そして', 'かわりばんこに 同じ獲物を 食べる'))):
        S.card(im, 90, 400 + i * 170, 1100, 130, i + 1, s, appear(t, at('rec3', k, pre)), col=BEA)
    return finish(im, gt, 0.03, caption=cap('b3.jpg'), src='出典：Seryodkin ほか（2018）')
def s_verdict(t, Tt, gt, pre):
    tr = at('verdict', 'ただし', pre)
    im = base('t1.jpg', t, Tt, 0.8 if t < tr else 0.5, blue=0.05, z0=1.0, z1=1.15, cx0=0.5, cx1=0.55)
    alpha_text(im, (110, 160), '結論', Mi(70), PALE, appear(t, 0.05), anchor='lm')
    alpha_text(im, (110, 330), '勝つのは アムールトラ', Mi(110), TIG, appear(t, at('verdict', '勝つのは', pre)), anchor='lm')
    if t < tr: fact(im, '森の記録で 相手をしとめていたのは トラ', appear(t, at('verdict', '森の', pre)), 110, 520, 56)
    else:
        S.card(im, 110, 470, 1000, 130, 1, 'ただし クマは 約45回に1回', appear(t, tr), col=TIG)
        S.card(im, 110, 640, 1000, 130, 2, 'ヒグマは ごはんを横取りする', appear(t, at('verdict', '重さで', pre)), col=BEA)
        alpha_text(im, (110, 900), 'したたかな ライバル', Mi(76), BEA, appear(t, at('verdict', 'したたか', pre)), anchor='lm')
    return finish(im, gt, caption=cap('t1.jpg'))
def s_japan(t, Tt, gt, pre):
    im = base('b1.jpg', t, Tt, 0.75, blue=0.05, z0=1.12, z1=1.0, cx0=0.6, cx1=0.55)
    alpha_text(im, (90, 150), '日本にも ヒグマはいる', Mi(80), PALE, appear(t, 0.05), anchor='lm')
    alpha_text(im, (90, 290), '北海道のオス 約150〜400kg', Mi(80), BEA, appear(t, at('japan', '北海道の', pre)), anchor='lm')
    fact(im, '日本で いちばん大きな 陸の動物', appear(t, at('japan', '日本で', pre)), 90, 470, 56)
    tt = at('japan', '北海道には', pre)
    if t > tt: fact(im, '北海道に トラはいない → 森の いちばんの強者', appear(t, tt), 90, 900, 54, PALE, BEA)
    return finish(im, gt, caption=cap('b1.jpg'), src='出典：札幌市・北海道')
def s_outro(t, Tt, gt, pre):
    im = split(t, Tt, 'b2.jpg', 't4.jpg', 0.45, blur=2)
    alpha_text(im, (W / 2, 330), 'あなたは 最初', Mi(96), PALE, appear(t, at('outro', 'あなたは', pre)))
    alpha_text(im, (W / 2, 480), 'どっちが勝つと思った？', Mi(110), GOLD, appear(t, at('outro', 'どっち', pre)))
    alpha_text(im, (W / 2, 720), 'トラ？ クマ？ コメントで教えて！', Mi(66), ICE, appear(t, at('outro', 'トラか', pre)))
    return finish(im, gt, 0.03, caption=cap('b2.jpg', 't4.jpg'))
def s_end(t, Tt, gt, pre):
    im = base('f1.jpg', t, Tt, 0.35, z0=1.2, z1=1.25, blur=8); im = vignette(im, 0.6)
    S.endscreen(im, gt, appear(t, 0.0, 0.6)); return im
import sdraw as SD
ORDER = [('hook', s_hook, 0.15, 0.5), ('title', s_title, 0.3, 0.6), ('r1', s_r1, 0.4, 1.0), ('r2', s_r2, 0.4, 1.0), ('r3', s_r3, 0.4, 1.0),
         ('rh', s_rh, 0.3, 0.6), ('rec1', s_rec1, 0.4, 0.6), ('rec2', s_rec2, 0.4, 0.8), ('rec2b', s_rec2b, 0.4, 0.8), ('rec3', s_rec3, 0.4, 0.8),
         ('verdict', s_verdict, 0.4, 0.6), ('japan', s_japan, 0.3, 0.5), ('outro', s_outro, 0.3, 1.0)]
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
