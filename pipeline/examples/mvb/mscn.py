"""メガロドン vs シロナガスクジラ：本編の場面（python3 mscn.py main [still [key]] / main 0|1）"""
import json, math, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
import prnd as R
R.PH = '/home/claude/mvb/ph'
from prnd import Fo, Fb, Mi, BE, PALE, GOLD, RED, GREY, CYAN, ICE, ctext, ease, fade, kb, fog, vignette, alpha_text
import ddraw as S
import pcont as C
G = '/home/claude/mvb'; D = json.load(open(f'{G}/dur.json')); W, H = 1920, 1080
NOTE = '※実データをもとにした、単純化した空想のシミュレーションです（メガロドンの大きさ・力は化石からの推定、数値は目安）'
MEG = (255, 130, 95); BLU = (110, 190, 255); WHITE = (255, 255, 255)
CAP = json.load(open(f'{G}/cap.json'))
def at(key, sub, pre):
    s = C.NAR[key]; i = s.index(sub); return pre + D[key] * i / len(s)
def appear(t, t0, d=0.5): return ease((t - t0) / d)
def finish(im, gt, fogk=0.0, caption=None, src=None):
    if fogk: fog(im, gt, fogk, col=(60, 100, 150))
    vignette(im, 0.6); d = ImageDraw.Draw(im, 'RGBA')
    if caption: d.text((W - 24, 24), caption, font=Fb(22), fill=(225, 228, 235), anchor='rm', stroke_width=2, stroke_fill=(0, 0, 0))
    if src: d.text((24, H - 44), src, font=Fb(24), fill=(200, 205, 215), anchor='ls', stroke_width=2, stroke_fill=(0, 0, 0))
    d.text((W - 22, H - 12), NOTE, font=Fb(20), fill=(215, 218, 225), anchor='rs', stroke_width=2, stroke_fill=(0, 0, 0)); return im
def cap(*names): return '／'.join(CAP[n] if i == 0 else CAP[n].replace('写真：', '') for i, n in enumerate(names))
def base(name, t, Tt, dark=0.75, **kw):
    kw.setdefault('blue', 0.15); return kb(name, W, H, t / max(Tt, 1), bright=dark, **kw).copy()
def half(name, u, w, h, dark=0.8, **kw):
    kw.setdefault('blue', 0.12); return kb(name, w, h, u, bright=dark, **kw)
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
    """左＝メガロドン、右＝シロナガスクジラ"""
    im = Image.new('RGB', (W, H), (0, 0, 0)); u = t / max(Tt, 1)
    im.paste(half(left, u, W // 2 - gap, H, dark, **dict(dict(z0=1.0, z1=1.1), **(lkw or {})), **kw), (0, 0))
    im.paste(half(right, u, W // 2 - gap, H, dark, **dict(dict(z0=1.1, z1=1.0), **(rkw or {})), **kw), (W // 2 + gap, 0)); return im
def roundhead(im, t, no, name):
    a = appear(t, 0.0, 0.5); g = Image.new('L', (W, 230), 0); gd = ImageDraw.Draw(g)
    for i in range(230): gd.line((0, i, W, i), fill=int(200 * (1 - i / 230) ** 1.2))
    im.paste((0, 0, 0), (0, 0, W, 230), g.point(lambda v: int(v * a)))
    alpha_text(im, (W / 2, 78), f'第{no}回戦', Mi(70), GOLD, a); alpha_text(im, (W / 2, 160), name, Mi(84), PALE, appear(t, 0.25))
def labels(im, a, y=300):
    alpha_text(im, (W * 0.25, y), 'メガロドン', Mi(64), MEG, a); alpha_text(im, (W * 0.75, y), 'シロナガスクジラ', Mi(64), BLU, a)
def winner(im, t, t0, who, y=430):
    a = appear(t, t0, 0.35)
    if a <= 0.01: return
    x = {'whale': W * 0.75, 'meg': W * 0.25}[who]; d = ImageDraw.Draw(im, 'RGBA'); s = 1 + 0.25 * (1 - a)
    txt = {'whale': 'WIN！ クジラ', 'meg': 'WIN！ メガロドン'}[who]; ww = 300 if who == 'whale' else 360
    col = (20, 60, 140) if who == 'whale' else (140, 30, 20)
    d.rounded_rectangle((x - ww * s, y - 85 * s, x + ww * s, y + 85 * s), 30, fill=col + (int(220 * a),), outline=(255, 255, 255, int(255 * a)), width=6)
    alpha_text(im, (x, y), txt, Mi(int(84 * s)), WHITE, a)
def bar(d, x0, y, L, u, col, hgt=34, a=235):
    if u > 0: d.rounded_rectangle((x0, y - hgt, x0 + max(2 * hgt, L * u), y + hgt), 14, fill=col + (a,))
# ---------- 場面 ----------
def s_hook(t, Tt, gt, pre):
    if t < 0.3:   # 結果のチラ見せ
        im = base('w_fluke.jpg', 1, 2, 1.0, blue=0.0, z0=1.15, z1=1.15); ctext(ImageDraw.Draw(im), (W / 2, 160), '勝つのは どっち？', Mi(120), GOLD, sw=5); return finish(im, gt)
    ta = at('hook', '答えは', pre); ts = at('hook', '史上最大のサメ', pre)
    im = split(t, Tt, 'jaw_t.jpg', 'w_fluke.jpg', 0.95, blue=0.0)
    d = ImageDraw.Draw(im, 'RGBA'); d.rectangle((0, 0, W, 250), fill=(0, 0, 0, 120))
    alpha_text(im, (W / 2, 120), '勝つのは どっち？', Mi(110), PALE, 1.0)
    alpha_text(im, (W * 0.25, 900), 'メガロドン', Mi(100), MEG, 1.0); alpha_text(im, (W * 0.75, 900), 'シロナガスクジラ', Mi(96), BLU, 1.0)
    if t > ts:
        alpha_text(im, (W * 0.25, 1000), '史上最大のサメ', Mi(52), PALE, appear(t, ts)); alpha_text(im, (W * 0.75, 1000), '史上最大の動物', Mi(52), PALE, appear(t, at('hook', '史上最大の動物', pre)))
    pul = 1 + 0.06 * math.sin(gt * 5); alpha_text(im, (W / 2, 560), 'VS', BE(int(220 * pul)), GOLD, 1.0, sw=4)
    if t > ta: fact(im, '答えは 化石の「かみあと」と 年代の記録に', appear(t, ta), W / 2 - 560, 380, 54)
    return finish(im, gt, caption=cap('jaw_t.jpg', 'w_fluke.jpg'))
def s_title(t, Tt, gt, pre):
    im = base('w_back.jpg', t, Tt, 0.45, z0=1.1, z1=1.2, blur=3)
    alpha_text(im, (W / 2, 120), '実データで 3つの勝負', Mi(96), GOLD, appear(t, 0.1))
    for i, (k, s) in enumerate((('長さ', '① 体の長さ'), ('重さ', '② 重さ'), ('かむ力', '③ かむ力'))):
        tk = at('title', k, pre); a = appear(t, tk, 0.4); x = 230 + i * 510
        box(im, x, 300, 450, 150, a); alpha_text(im, (x + 225, 375), s, Mi(60), PALE, a)
    tr = at('title', '最後に', pre); fact(im, '＋ 最後に 化石の記録', appear(t, tr), W / 2 - 330, 590, 60, GOLD)
    tq = at('title', 'さあ', pre)
    if t > tq: alpha_text(im, (W / 2, 820), 'あなたの予想は？ メガロドン？ クジラ？', Mi(72), ICE, appear(t, tq))
    return finish(im, gt, 0.06, caption=cap('w_back.jpg'))
def s_r1(t, Tt, gt, pre):
    im = split(t, Tt, 'jaw_b.jpg', 'w_back2.jpg', 0.75); roundhead(im, t, 1, '体の長さ'); labels(im, appear(t, 0.6))
    a = appear(t, 0.3); d = ImageDraw.Draw(im, 'RGBA'); d.rectangle((0, 600, W, 1040), fill=(0, 0, 0, int(180 * a))); ppm = 36; x0 = 250
    human(d, 130, 1000, 1.7 * ppm, a); alpha_text(im, (130, 1000 - 1.7 * ppm - 24), '人 1.7m', Fb(24), GREY, a, sw=2)
    tM = at('r1', 'メガロドンは', pre); t25 = at('r1', '二〇二五年', pre); tW = at('r1', '対する', pre); tP = at('r1', '学校の', pre)
    uM = ease((t - tM) / 1.0); y = 720
    if uM > 0:
        bar(d, x0, y, 16 * ppm, uM, MEG)
        if t > t25: k = ease((t - t25) / 1.0); d.rounded_rectangle((x0 + 16 * ppm - 10, y - 34, x0 + (16 + 8.3 * k) * ppm, y + 34), 14, fill=MEG + (100,))
        alpha_text(im, (x0 + 16 * ppm + 24 + (8.3 * ppm if t > t25 else 0), y), 'メガロドン 約16m' + ('（最大24m説）' if t > t25 else ''), Mi(44), MEG, fade(uM * 2 - 0.5), anchor='lm')
    uW = ease((t - tW) / 1.2); y2 = 880
    if uW > 0:
        bar(d, x0, y2, 33 * ppm, uW, BLU); alpha_text(im, (x0 + 33 * ppm + 24, y2), 'クジラ 最大 約33m', Mi(44), BLU, fade(uW * 2 - 1), anchor='lm')
    if t > tP:   # 25mプール
        k = appear(t, tP); xp = x0 + 25 * ppm
        for yy in range(640, 980, 26): d.line((xp, yy, xp, yy + 14), fill=(255, 255, 255, int(230 * k)), width=5)
        alpha_text(im, (xp, 640), '25mプール', Fb(34), WHITE, k, sw=3)
    winner(im, t, at('r1', '一回戦は', pre) + 0.4, 'whale')
    return finish(im, gt, caption=cap('jaw_b.jpg', 'w_back2.jpg'), src='メガロドン：Cooper ほか（2022）、Shimada ほか（2025）／クジラ：NOAA')
def s_r2(t, Tt, gt, pre):
    im = split(t, Tt, 'teeth.jpg', 'w_close.jpg', 0.7); roundhead(im, t, 2, '重さ'); labels(im, appear(t, 0.5))
    d = ImageDraw.Draw(im, 'RGBA'); d.rectangle((0, 600, W, 1040), fill=(0, 0, 0, 180)); ppt = 8.0; x0 = 330
    tM = at('r2', 'メガロドンは', pre); t94 = at('r2', '大きいほう', pre); tW = at('r2', '対する', pre)
    uM = ease((t - tM) / 1.0); y = 720
    if uM > 0:
        alpha_text(im, (x0 - 24, y), 'メガロドン', Mi(44), MEG, fade(uM * 3), anchor='rm', sw=2); bar(d, x0, y, 61 * ppt, uM, MEG, 42)
        if t > t94: k = ease((t - t94) / 0.8); d.rounded_rectangle((x0 + 61 * ppt - 10, y - 42, x0 + (61 + 33 * k) * ppt, y + 42), 12, fill=MEG + (110,))
        alpha_text(im, (x0 + (94 if t > t94 else 61) * ppt + 24, y), '約61トン' + '（大きい説 94トン）' * (t > t94), Mi(44), MEG, fade(uM * 2 - 0.5), anchor='lm')
    uW = ease((t - tW) / 1.2); y2 = 880
    if uW > 0:
        alpha_text(im, (x0 - 24, y2), 'クジラ', Mi(44), BLU, fade(uW * 3), anchor='rm', sw=2); bar(d, x0, y2, 150 * ppt, uW, BLU, 42)
        alpha_text(im, (x0 + 150 * ppt + 24, y2), '150トン以上', Mi(44), BLU, fade(uW * 2 - 0.5), anchor='lm')
    tx = at('r2', 'メガロドンの、およそ', pre)
    if t > tx: fact(im, 'クジラは メガロドンの 約2.5倍', appear(t, tx), 1050, 560, 50, PALE, BLU)
    winner(im, t, at('r2', '二回戦も', pre) + 0.3, 'whale')
    return finish(im, gt, caption=cap('teeth.jpg', 'w_close.jpg'), src='メガロドン：Cooper ほか（2022）・ロンドン自然史博物館／クジラ：NOAA（南極の大きな個体）')
def s_r3(t, Tt, gt, pre):
    tf = at('r3', 'かむ力は、推定', pre); tw = at('r3', '一方', pre); tv = at('r3', '三回戦は', pre)
    if t < tf:   # 歯の大きさ
        im = base('tooth_hand.jpg', t, tf, 0.85, blue=0.03, z0=1.0, z1=1.1); roundhead(im, t, 3, 'かむ力')
        ta = at('r3', 'メガロドンの歯', pre)
        if t > ta: fact(im, 'メガロドンの歯：最大 約18cm', appear(t, ta), 90, 330, 60, PALE, MEG)
        ts = at('r3', 'スマホ', pre)
        if t > ts:
            k = appear(t, ts); d = ImageDraw.Draw(im, 'RGBA'); x, y = 1500, 470   # スマホ（約15cm）の輪郭と18cmの棒
            d.rounded_rectangle((x, y, x + 180, y + 375), 26, outline=(255, 255, 255, int(255 * k)), width=6, fill=(0, 0, 0, int(120 * k)))
            alpha_text(im, (x + 90, y + 160), 'スマホ', Fb(34), WHITE, k, sw=2); alpha_text(im, (x + 90, y + 215), '約15cm', Fb(34), WHITE, k, sw=2)
            d.rounded_rectangle((x + 230, y - 75, x + 270, y + 375), 12, fill=MEG + (int(240 * k),)); alpha_text(im, (x + 250, y - 110), '18cm', Mi(46), MEG, k)
        return finish(im, gt, caption=cap('tooth_hand.jpg'), src='歯の大きさ：ロンドン自然史博物館。スマホの大きさは目安')
    if t < tw:   # かむ力のグラフ
        im = base('jaw_t.jpg', t - tf, tw - tf, 0.4, z0=1.05, z1=1.18, blur=3); roundhead(im, 1, 3, 'かむ力')
        d = ImageDraw.Draw(im, 'RGBA'); d.rectangle((0, 300, W, 1000), fill=(0, 0, 0, 120)); x0 = 470; ppn = 1250 / 182201
        alpha_text(im, (x0 - 24, 470), 'メガロドン', Mi(50), MEG, 1.0, anchor='rm'); u = ease((t - tf) / 1.4); bar(d, x0, 470, 182201 * ppn, u, MEG, 50)
        alpha_text(im, (x0 + 1250, 395), f'最大 約{int(18 * u)}万N', Mi(54), MEG, fade(u * 3), anchor='rm')
        t18 = at('r3', '十八トン', pre)
        if t > t18: alpha_text(im, (W / 2, 640), '＝ 約18トンの重さで 押しつける力', Mi(64), PALE, appear(t, t18))
        th = at('r3', 'いまのホホジロザメ', pre)
        if t > th:
            k = appear(t, th); alpha_text(im, (x0 - 24, 820), 'ホホジロザメ', Mi(50), GREY, k, anchor='rm'); bar(d, x0, 820, 18216 * ppn, ease((t - th) / 0.6), GREY, 50)
            alpha_text(im, (x0 + 18216 * ppn + 30, 820), '約1.8万N → メガロドンは 約10倍', Mi(48), PALE, appear(t, th + 0.5), anchor='lm')
        return finish(im, gt, caption=cap('jaw_t.jpg'), src='出典：Wroe ほか（2008）／ロンドン自然史博物館（推定値）')
    im = base('w_fluke2.jpg', t - tw, Tt - tw, 0.7, z0=1.05, z1=1.15); roundhead(im, 1, 3, 'かむ力')
    fact(im, 'シロナガスクジラ：歯がない', appear(t, tw), 90, 340, 64, PALE, BLU)
    th = at('r3', '口にある', pre)
    if t > th: fact(im, '口には オキアミを こしとる「ヒゲ」だけ', appear(t, th), 90, 520, 54, PALE, BLU)
    winner(im, t, tv + 0.3, 'meg', 780)
    return finish(im, gt, caption=cap('w_fluke2.jpg'), src='NOAA')
def s_rh(t, Tt, gt, pre):
    tb = at('rh', 'でも', pre)
    im = base('w_blow.jpg', t, Tt, 0.5 if t < tb else 0.35, z0=1.0, z1=1.25, blur=2)
    a = appear(t, 0.05); alpha_text(im, (W / 2, 160), '3つの勝負の結果', Mi(70), PALE, a)
    alpha_text(im, (W * 0.27, 330), 'メガロドン', Mi(70), MEG, a); alpha_text(im, (W * 0.73, 330), 'シロナガスクジラ', Mi(70), BLU, a)
    alpha_text(im, (W * 0.27, 480), '1勝', Mi(120), MEG, a); alpha_text(im, (W * 0.73, 480), '2勝', Mi(120), BLU, a)
    if t > tb:
        alpha_text(im, (W / 2, 720), 'でも この2頭は', Mi(80), PALE, appear(t, tb))
        alpha_text(im, (W / 2, 860), '本当に 同じ海で 出会っていた？', Mi(84), GOLD, appear(t, at('rh', 'この二頭', pre)))
    return finish(im, gt, 0.1, caption=cap('w_blow.jpg'))
def s_rec1(t, Tt, gt, pre):
    """年代の帯：2500万年前 → いま"""
    te = at('rec1', 'では', pre)
    if t < te: im = base('teeth.jpg', t, te, 0.28, blur=4, z0=1.0, z1=1.1)
    else: im = base('w_blow.jpg', t - te, Tt - te, 0.28, blur=4, z0=1.0, z1=1.1)
    d = ImageDraw.Draw(im, 'RGBA'); d.rectangle((0, 0, W, H), fill=(8, 14, 26, 120))
    X0, X1, Y = 140, 1780, 600
    zu = ease((t - te - 0.5) / 2.0); SP = 25.0 - 17.0 * zu   # 後半は「いまに近い800万年」に寄る
    def X(ma): return X1 - (X1 - X0) * ma / SP
    a = appear(t, 0.0)
    alpha_text(im, (W / 2, 110), '年代で見ると…' if zu < 0.5 else '最近の800万年に 寄ってみると…', Mi(80), GOLD, a)
    d.line((X0, Y, X1, Y), fill=(200, 210, 225, int(255 * a)), width=5)
    for ma in (range(0, 26, 5) if zu < 0.5 else range(0, 9)):
        if X(ma) < X0 - 5: continue
        d.line((X(ma), Y - 12, X(ma), Y + 12), fill=(200, 210, 225, int(255 * a)), width=4)
        alpha_text(im, (X(ma), Y + 50), 'いま' if ma == 0 else f'{ma}00万年前', Fb(30), GREY, a, sw=2)
    tm = at('rec1', 'メガロドンが', pre); u = ease((t - tm) / 1.6)
    if u > 0:
        xa = max(X(23), X0 - 40); x1 = xa + (X(3.6) - xa) * u; d.rounded_rectangle((xa, Y - 160, x1, Y - 90), 16, fill=MEG + (235,))
        alpha_text(im, (max(X(23), X0) + 30, Y - 125), 'メガロドン', Mi(46), WHITE, fade(u * 3), anchor='lm')
        if u > 0.9:
            if X(23) > X0: alpha_text(im, (X(23), Y - 205), '約2300万年前', Fb(32), MEG, appear(t, tm + 0.6), sw=2)
            alpha_text(im, (X(3.6) - 10, Y - 205), '約360万年前 絶滅', Fb(32), MEG, appear(t, tm + 1.4), anchor='rm', sw=2)
    t45 = at('rec1', '四百五十万', pre)
    if t > t45:
        k = appear(t, t45); d.line((X(4.5), Y - 60, X(4.5), Y + 120), fill=BLU + (int(255 * k),), width=4)
        alpha_text(im, (X(4.5) - 16, Y + 150), '約450万年前：クジラの大きさに 変化が始まる', Fb(32), BLU, k, anchor='rm', sw=2)
    tb = at('rec1', 'とても大きな', pre); ub = ease((t - tb) / 1.2)
    if ub > 0:
        d.rounded_rectangle((X(3.0), Y + 200, X(3.0) + (X(0) - X(3.0)) * ub + 1, Y + 270), 16, fill=BLU + (235,))
        alpha_text(im, (X(3.0) - 16, Y + 235), 'とても大きなクジラ（約200〜300万年前〜）', Mi(42), BLU, fade(ub * 2), anchor='rm', sw=2)
    ta = at('rec1', 'メガロドンが、いなく', pre)
    if t > ta:
        k = appear(t, ta); d.rectangle((X(3.6), Y - 300, X(0), Y + 300), outline=GOLD + (int(255 * k),), width=4)
        fact(im, 'メガロドンが いなくなった あと！', k, 560, 930, 60, GOLD, GOLD)
    return finish(im, gt, caption=cap('teeth.jpg' if t < te else 'w_blow.jpg'), src='出典：Boessenecker ほか（2019）PeerJ／Slater ほか（2017）Proc. R. Soc. B（シカゴ大学の発表）')
def s_rec2(t, Tt, gt, pre):
    tm = at('rec2', '立体の', pre)
    if t < tm:
        im = base('bite.jpg', t, tm, 0.85, blue=0.03, z0=1.0, z1=1.2, cx0=0.4, cx1=0.42, cy0=0.45, cy1=0.45)
        alpha_text(im, (90, 110), 'メガロドンは 何を食べていた？', Mi(70), PALE, appear(t, 0.05), anchor='lm')
        tk = at('rec2', '化石のクジラ', pre)
        if t > tk: fact(im, 'クジラの骨の化石に メガロドンの歯の かみあと', appear(t, tk), 90, 900, 54, PALE, MEG)
        return finish(im, gt, caption=cap('bite.jpg'), src='日本の博物館の展示（クジラの下あごの化石と、メガロドンの歯）')
    im = R.darkbg(W, H, (12, 26, 46)).copy(); d = ImageDraw.Draw(im, 'RGBA')
    alpha_text(im, (W / 2, 110), '2022年：立体の模型で 計算', Mi(70), GOLD, appear(t, tm))
    ppm = 42; x0 = 250
    t8 = at('rec2', '長さ八', pre); u8 = ease((t - t8) / 0.8)
    if u8 > 0:
        bar(d, x0, 400, 16 * ppm, 1.0, MEG, 40, int(235 * appear(t, tm))); alpha_text(im, (x0 + 16 * ppm + 20, 400), 'メガロドン 約16m', Mi(42), MEG, 1.0, anchor='lm')
        bar(d, x0, 540, 8 * ppm, u8, (230, 230, 240), 40); alpha_text(im, (x0 + 8 * ppm + 20, 540), '丸ごと食べられた獲物：8mまで', Mi(42), PALE, fade(u8 * 2), anchor='lm')
    ts = at('rec2', 'いまのシャチ', pre)
    if t > ts: alpha_text(im, (x0 + 8 * ppm + 20, 610), '（いまのシャチくらい）', Fb(34), GREY, appear(t, ts), anchor='lm', sw=2)
    tw_ = at('rec2', 'いまのシャチ', pre) + 1.0
    if t > tw_:
        uw = ease((t - tw_) / 1.0); bar(d, x0, 720, 33 * ppm, uw, BLU, 40); alpha_text(im, (x0 + 20, 720), 'シロナガスクジラ 約33m', Mi(40), WHITE, fade(uw * 2), anchor='lm')
    tg = at('rec2', '胃の', pre)
    if t > tg: fact(im, '胃の大きさ：約1万リットル（お風呂 約50杯分）', appear(t, tg), 250, 900, 52)
    return finish(im, gt, src='出典：Cooper ほか（2022）Science Advances（スウォンジー大学ほか）。お風呂は約200Lとした目安')
def s_rec2b(t, Tt, gt, pre):
    im = base('jaw_b.jpg', t, Tt, 0.35, z0=1.15, z1=1.25, blur=4)
    alpha_text(im, (90, 110), '1日に必要なエネルギー', Mi(64), PALE, appear(t, 0.05), anchor='lm')
    tk = at('rec2b', 'およそ十万', pre); k = int(100000 * ease((t - tk) / 1.2)) if t > tk else 0
    if t > tk: alpha_text(im, (90, 260), f'約{k:,} kcal', Mi(130), MEG, appear(t, tk), anchor='lm')
    to = at('rec2b', 'おにぎり', pre)
    if t > to and t < at('rec2b', '八メートル', pre) + 0.5:
        n = int(550 * ease((t - to) / 2.0)); d = ImageDraw.Draw(im, 'RGBA')
        for i in range(n):   # おにぎり（三角）
            x = 120 + (i % 50) * 34; y = 430 + (i // 50) * 40
            d.polygon([(x, y - 14), (x - 14, y + 12), (x + 14, y + 12)], fill=(245, 245, 240, 235)); d.rectangle((x - 8, y + 3, x + 8, y + 12), fill=(30, 40, 40, 255))
        alpha_text(im, (W - 90, 260), 'おにぎり 約550個分', Mi(60), PALE, appear(t, to + 0.6), anchor='rm')
    t2 = at('rec2b', '八メートル', pre)
    if t > t2 + 0.5:
        fact(im, '8mのクジラを1頭 → 約2か月 食べずに 海をわたれた？', appear(t, t2 + 0.5), 90, 640, 54, PALE, MEG)
    return finish(im, gt, caption=cap('jaw_b.jpg'), src='出典：Cooper ほか（2022）。おにぎりは1個約180kcalとした目安')
def s_rec3(t, Tt, gt, pre):
    im = base('w_pico.jpg', t, Tt, 0.5, z0=1.0, z1=1.12)
    alpha_text(im, (90, 110), '速さ', Mi(80), GOLD, appear(t, 0.05), anchor='lm')
    d = ImageDraw.Draw(im, 'RGBA'); d.rectangle((0, 300, W, 1000), fill=(0, 0, 0, 140)); x0 = 520; ppk = 30
    rows = [('メガロドン（ふだん）', 5, 'メガロドンが', MEG, '時速 約5km'), ('クジラ（ふだん）', 8, 'シロナガスクジラは、ふだん', BLU, '時速 約8km'), ('クジラ（短い間）', 32, 'しかも', BLU, '時速 32km以上')]
    for i, (nm, v, k, col, lab) in enumerate(rows):
        tk = at('rec3', k, pre); u = ease((t - tk) / 1.0)
        if u <= 0: continue
        y = 420 + i * 200; alpha_text(im, (x0 - 24, y), nm, Mi(42), col, fade(u * 3), anchor='rm', sw=2); bar(d, x0, y, v * ppk, u, col, 44)
        alpha_text(im, (x0 + v * ppk + 30, y), lab, Mi(48), col, fade(u * 2 - 0.5), anchor='lm')
        xx = x0 + ((gt * v * 18) % (v * ppk + 1)); d.ellipse((xx - 9, y - 9, xx + 9, y + 9), fill=(255, 255, 255, int(200 * u)))   # 速さに合わせて動く点
    ts = at('rec3', '秒速', pre)
    if ts < t < at('rec3', 'シロナガスクジラは', pre): fact(im, '秒速 約1.4m ＝ 時速 約5km', appear(t, ts), 1000, 900, 50, PALE, MEG)
    return finish(im, gt, caption=cap('w_pico.jpg'), src='メガロドン：Cooper ほか（2022）／クジラ：NOAA')
def s_verdict(t, Tt, gt, pre):
    tr = at('verdict', 'そして、本当の', pre)
    im = base('w_fluke3.jpg', t, Tt, 0.8 if t < tr else 0.45, blue=0.08, z0=1.0, z1=1.15)
    alpha_text(im, (110, 140), '結論：もし いまの海で出会ったら', Mi(64), PALE, appear(t, 0.05), anchor='lm')
    if t < tr:
        S.card(im, 110, 260, 1100, 130, 1, '丸ごと食べられるのは 8mまで', appear(t, at('verdict', 'メガロドンが', pre)), col=MEG)
        S.card(im, 110, 420, 1100, 130, 2, 'クジラは 長さ約4倍・重さ2.5倍', appear(t, at('verdict', 'シロナガスクジラは、その', pre)), col=BLU)
        alpha_text(im, (110, 720), '大きさで勝つのは', Mi(80), PALE, appear(t, at('verdict', '大きさで', pre)), anchor='lm')
        alpha_text(im, (110, 860), 'シロナガスクジラ', Mi(130), BLU, appear(t, at('verdict', '大きさで', pre) + 0.6), anchor='lm')
    else:
        alpha_text(im, (W / 2, 330), '本当の答え', Mi(80), GOLD, appear(t, tr))
        alpha_text(im, (W / 2, 500), 'この2頭は たぶん 出会っていない', Mi(96), PALE, appear(t, at('verdict', 'この二頭', pre)))
        fact(im, '巨大なクジラが増えたのは メガロドンが消えたあと', appear(t, at('verdict', '巨大な', pre)), 260, 760, 58, PALE, BLU)
    return finish(im, gt, caption=cap('w_fluke3.jpg'))
def train(d, x, y, L, hgt, a=1.0):
    """通勤電車の車両（簡単な絵）"""
    A = int(255 * a); d.rounded_rectangle((x, y - hgt, x + L, y), 14, fill=(215, 220, 228, A), outline=(90, 95, 105, A), width=3)
    d.rectangle((x, y - hgt * 0.35, x + L, y - hgt * 0.25), fill=(120, 190, 90, A))
    for i in range(6): wx = x + L * (0.07 + i * 0.155); d.rectangle((wx, y - hgt * 0.85, wx + L * 0.09, y - hgt * 0.5), fill=(60, 80, 105, A))
    for wx in (x + L * 0.15, x + L * 0.85): d.ellipse((wx - 16, y - 6, wx + 16, y + 26), fill=(40, 40, 45, A))
def s_japan(t, Tt, gt, pre):
    th = at('japan', 'そして', pre)
    if t < th:
        im = R.darkbg(W, H, (16, 30, 46)).copy(); d = ImageDraw.Draw(im, 'RGBA')
        alpha_text(im, (W / 2, 110), '日本の 身近なもので比べると', Mi(76), GOLD, appear(t, 0.05))
        ppm = 44; x0 = 200; ty = at('japan', '山手線', pre)
        if t > ty:
            k = appear(t, ty); train(d, x0, 420, 20 * ppm, 140, k); alpha_text(im, (x0 + 20 * ppm + 30, 360), '山手線の電車 1両 約20m', Mi(42), PALE, k, anchor='lm')
        tm = at('japan', 'メガロドンの十六', pre); um = ease((t - tm) / 0.8)
        if um > 0: bar(d, x0, 600, 16 * ppm, um, MEG, 40); alpha_text(im, (x0 + 16 * ppm + 30, 600), 'メガロドン 16m（1両より少し短い）', Mi(42), MEG, fade(um * 2), anchor='lm')
        tw = at('japan', 'シロナガスクジラの', pre); uw = ease((t - tw) / 1.0)
        if uw > 0:
            bar(d, x0, 800, 33 * ppm, uw, BLU, 40); alpha_text(im, (x0 + 30, 800), 'シロナガスクジラ 33m', Mi(42), WHITE, fade(uw * 2), anchor='lm')
            train(d, x0, 960, 20 * ppm, 100, appear(t, tw + 0.8)); train(d, x0 + 20 * ppm + 10, 960, 13 * ppm, 100, appear(t, tw + 1.1))
            alpha_text(im, (x0 + 33 * ppm, 880), '＝ 約1両半', Mi(44), BLU, appear(t, at('japan', '一両半', pre)), anchor='rm')
        return finish(im, gt, src='電車の長さは目安（約20m）')
    im = base('tooth_hand.jpg', t - th, Tt - th, 0.85, blue=0.03, z0=1.1, z1=1.2)
    fact(im, 'メガロドンの歯 18cm ＝ 大人の手のひらくらい', appear(t, th + 0.3), 90, 900, 60, PALE, MEG)
    return finish(im, gt, caption=cap('tooth_hand.jpg'))
def s_outro(t, Tt, gt, pre):
    im = split(t, Tt, 'jaw_t.jpg', 'w_fluke.jpg', 0.45, blur=2)
    alpha_text(im, (W / 2, 330), 'あなたは 最初', Mi(96), PALE, appear(t, at('outro', 'あなたは', pre)))
    alpha_text(im, (W / 2, 480), 'どっちが勝つと思った？', Mi(110), GOLD, appear(t, at('outro', 'どっち', pre)))
    alpha_text(im, (W / 2, 720), 'メガロドン？ クジラ？ コメントで教えて！', Mi(66), ICE, appear(t, at('outro', 'メガロドンか', pre)))
    return finish(im, gt, 0.03, caption=cap('jaw_t.jpg', 'w_fluke.jpg'))
def s_end(t, Tt, gt, pre):
    im = base('w_back.jpg', t, Tt, 0.35, z0=1.2, z1=1.25, blur=8); im = vignette(im, 0.6)
    S.endscreen(im, gt, appear(t, 0.0, 0.6)); return im
ORDER = [('hook', s_hook, 0.15, 0.5), ('title', s_title, 0.3, 0.6), ('r1', s_r1, 0.4, 1.0), ('r2', s_r2, 0.4, 1.0), ('r3', s_r3, 0.4, 1.0),
         ('rh', s_rh, 0.3, 0.6), ('rec1', s_rec1, 0.4, 0.8), ('rec2', s_rec2, 0.4, 0.8), ('rec2b', s_rec2b, 0.3, 0.6), ('rec3', s_rec3, 0.4, 0.8),
         ('verdict', s_verdict, 0.4, 0.8), ('japan', s_japan, 0.3, 0.6), ('outro', s_outro, 0.3, 1.0)]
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
