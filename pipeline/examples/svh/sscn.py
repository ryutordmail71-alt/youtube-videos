"""サメ vs スズメバチ：本編の場面（python3 sscn.py main [still [key]] / main 0|1）"""
import json, math, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
import prnd as R
R.PH = '/home/claude/svh/ph'
from prnd import Fo, Fb, Mi, BE, PALE, GOLD, RED, GREY, CYAN, ICE, ctext, ease, fade, kb, fog, vignette, alpha_text
import ddraw as S
import pcont as C
G = '/home/claude/svh'; D = json.load(open(f'{G}/dur.json')); W, H = 1920, 1080
NOTE = '※実データをもとにした、単純化した空想のシミュレーションです（かむ力は推定。数値は目安）'
SHK = (110, 190, 255); HOR = (255, 150, 50); WHITE = (255, 255, 255); BEAR = (190, 160, 130)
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
    """左＝サメ、右＝スズメバチ"""
    im = Image.new('RGB', (W, H), (0, 0, 0)); u = t / max(Tt, 1)
    im.paste(half(left, u, W // 2 - gap, H, dark, **dict(dict(z0=1.0, z1=1.1), **(lkw or {})), **kw), (0, 0))
    im.paste(half(right, u, W // 2 - gap, H, dark, **dict(dict(z0=1.1, z1=1.0), **(rkw or {})), **kw), (W // 2 + gap, 0)); return im
def roundhead(im, t, no, name):
    a = appear(t, 0.0, 0.5); g = Image.new('L', (W, 230), 0); gd = ImageDraw.Draw(g)
    for i in range(230): gd.line((0, i, W, i), fill=int(200 * (1 - i / 230) ** 1.2))
    im.paste((0, 0, 0), (0, 0, W, 230), g.point(lambda v: int(v * a)))
    alpha_text(im, (W / 2, 78), no, Mi(70), GOLD, a); alpha_text(im, (W / 2, 160), name, Mi(84), PALE, appear(t, 0.25))
def labels(im, a, y=300):
    alpha_text(im, (W * 0.25, y), 'ホホジロザメ', Mi(64), SHK, a); alpha_text(im, (W * 0.75, y), 'スズメバチ', Mi(64), HOR, a)
def winner(im, t, t0, who, y=430, x=None):
    a = appear(t, t0, 0.35)
    if a <= 0.01: return
    x = x or {'shark': W * 0.25, 'hornet': W * 0.75}[who]; d = ImageDraw.Draw(im, 'RGBA'); s = 1 + 0.25 * (1 - a)
    txt = {'shark': 'WIN！ サメ', 'hornet': 'WIN！ スズメバチ'}[who]; ww = 270 if who == 'shark' else 380
    col = (20, 60, 140) if who == 'shark' else (150, 60, 10)
    d.rounded_rectangle((x - ww * s, y - 85 * s, x + ww * s, y + 85 * s), 30, fill=col + (int(220 * a),), outline=(255, 255, 255, int(255 * a)), width=6)
    alpha_text(im, (x, y), txt, Mi(int(84 * s)), WHITE, a)
def bar(d, x0, y, L, u, col, hgt=34, a=235):
    if u > 0: d.rounded_rectangle((x0, y - hgt, x0 + max(2 * hgt, L * u), y + hgt), 14, fill=col + (a,))
def vbar(d, x, yb, Hh, u, col, w=90, a=240):
    if u > 0: d.rounded_rectangle((x - w / 2, yb - max(8, Hh * u), x + w / 2, yb), 12, fill=col + (a,))
def people(im, x0, y0, n, hi, a, size=60, cols=9, col_hi=HOR, col_lo=(120, 125, 140)):
    d = ImageDraw.Draw(im, 'RGBA')
    for i in range(n):
        x = x0 + (i % cols) * size * 0.9; y = y0 + (i // cols) * size * 1.2
        human(d, x, y + size, size, a * (1 if i < int(round(hi)) or hi >= n else 1), col_hi if i < hi else col_lo)
# ---------- 場面 ----------
def s_hook(t, Tt, gt, pre):
    if t < 0.3:   # 結果のチラ見せ
        im = base('h_fly.jpg', 1, 2, 1.0, blue=0.0, z0=1.15, z1=1.15); alpha_text(im, (W / 2, 900), '世界中のサメの 約3倍', Mi(110), HOR, 1.0, sw=4); return finish(im, gt)
    ta = at('hook', '答えは', pre)
    im = split(t, Tt, 's2.jpg', 'h_face.jpg', 0.95, blue=0.0, rkw=dict(z0=1.15, z1=1.0, cx0=0.4, cx1=0.4, cy0=0.6, cy1=0.6))
    d = ImageDraw.Draw(im, 'RGBA'); d.rectangle((0, 0, W, 250), fill=(0, 0, 0, 130))
    alpha_text(im, (W / 2, 120), '日本で 本当に危ないのは どっち？', Mi(100), PALE, 1.0)
    alpha_text(im, (W * 0.25, 930), 'サメ', Mi(120), SHK, 1.0); alpha_text(im, (W * 0.75, 930), 'スズメバチ', Mi(120), HOR, 1.0)
    pul = 1 + 0.06 * math.sin(gt * 5); alpha_text(im, (W / 2, 560), 'VS', BE(int(220 * pul)), WHITE, 1.0, sw=4)
    if t > ta: fact(im, '答えは 国の統計に はっきり出ている', appear(t, ta), W / 2 - 500, 380, 54)
    return finish(im, gt, caption=cap('s2.jpg', 'h_face.jpg'))
def s_title(t, Tt, gt, pre):
    im = base('s4.jpg', t, Tt, 0.42, z0=1.1, z1=1.2, blur=3)
    alpha_text(im, (W / 2, 120), '実データで 3つの勝負', Mi(96), GOLD, appear(t, 0.1))
    items = (('体の大きさ', '① 体の大きさ', 450), ('武器の強さ', '② 武器の強さ', 450), ('決勝', '決勝：1年に 命をうばう数', 760))
    x = 110
    for k, s, w in items:
        tk = at('title', k, pre); a = appear(t, tk, 0.4)
        box(im, x, 300, w, 150, a, HOR if k == '決勝' else GOLD); alpha_text(im, (x + w / 2, 375), s, Mi(54), PALE, a); x += w + 40
    tq = at('title', 'あなたは', pre)
    if t > tq: alpha_text(im, (W / 2, 720), 'あなたの予想は？ サメ？ スズメバチ？', Mi(76), ICE, appear(t, tq))
    return finish(im, gt, 0.05, caption=cap('s4.jpg'))
def s_r1(t, Tt, gt, pre):
    im = split(t, Tt, 's3.jpg', 'h_ruler.jpg', 0.75, rkw=dict(z0=1.05, z1=1.15)); roundhead(im, t, '第1回戦', '体の大きさ'); labels(im, appear(t, 0.6))
    d = ImageDraw.Draw(im, 'RGBA'); d.rectangle((0, 600, W, 1040), fill=(0, 0, 0, 185)); ppm = 220; x0 = 200
    tS = at('r1', '長さ、およそ', pre); tKg = at('r1', '重さは', pre); tH = at('r1', '対する', pre); tQ = at('r1', '女王バチ', pre); tM = at('r1', '記録に', pre); tX = at('r1', '長さの差', pre)
    human(d, 120, 1010, 1.7 * ppm * 0.6, 1.0); alpha_text(im, (120, 1010 - 1.7 * ppm * 0.6 - 24), '人 1.7m', Fb(24), GREY, 1.0, sw=2)
    pp = ppm * 0.6; y = 730
    uS = ease((t - tS) / 1.2)
    if uS > 0:
        bar(d, x0, y, 6 * pp * 1.0, uS, SHK, 40); alpha_text(im, (x0 + 6 * pp + 24, y), 'ホホジロザメ 約6m', Mi(46), SHK, fade(uS * 2 - 0.5), anchor='lm')
    if t > tKg: alpha_text(im, (x0 + 6 * pp + 24, y + 60), '重さ 1.8トン以上', Fb(34), WHITE, appear(t, tKg), anchor='lm', sw=2)
    y2 = 900
    if t > tH:
        k = appear(t, tH); d.rectangle((x0, y2 - 14, x0 + max(3, 0.055 * pp), y2 + 14), fill=HOR + (int(240 * k),))
        alpha_text(im, (x0 + 60, y2), '← オオスズメバチ（日本最大のハチ）', Mi(42), HOR, k, anchor='lm')
    if t > tQ: alpha_text(im, (x0 + 60, y2 + 64), '女王バチでも 4〜5cm　最大 5.5cm（記録）', Fb(36), WHITE, appear(t, tQ), anchor='lm', sw=2)
    if t > tX: fact(im, '長さの差 約110倍', appear(t, tX), 1180, 520, 64, PALE, SHK)
    winner(im, t, at('r1', '一回戦は', pre) + 0.4, 'shark')
    return finish(im, gt, caption=cap('s3.jpg', 'h_ruler.jpg'), src='サメ：NOAA Fisheries（約20フィート・4,000ポンド以上）／ハチ：オオスズメバチ（女王40〜50mm、2005年ギネス 5.5cm）')
def s_r2(t, Tt, gt, pre):
    tH = at('r2', '対する', pre); tv = at('r2', '二回戦も', pre)
    if t < tH:
        im = base('s2.jpg', t, tH, 0.7, z0=1.0, z1=1.12, cy0=0.55, cy1=0.6); roundhead(im, t, '第2回戦', '武器の強さ')
        d = ImageDraw.Draw(im, 'RGBA'); d.rectangle((0, 600, W, 1000), fill=(0, 0, 0, 150))
        tf = at('r2', '推定', pre); u = ease((t - tf) / 1.4)
        alpha_text(im, (120, 330), 'ホホジロザメ：かむ力', Mi(62), SHK, appear(t, 0.4), anchor='lm')
        if u > 0:
            bar(d, 120, 700, 1500, u, SHK, 50); alpha_text(im, (150, 700), f'推定 約{int(18000 * u):,} N', Mi(54), WHITE, fade(u * 3), anchor='lm')
        tt = at('r2', '一・八トンの', pre)
        if t > tt: alpha_text(im, (W / 2, 880), '＝ 約1.8トンの重さで 押しつける力', Mi(64), PALE, appear(t, tt))
        return finish(im, gt, caption=cap('s2.jpg'), src='出典：Wroe ほか（2008）Journal of Zoology（推定値 約18,216N）')
    im = base('h_face.jpg', t - tH, Tt - tH, 0.75, z0=1.0, z1=1.15, cx0=0.4, cx1=0.4, cy0=0.6, cy1=0.6); roundhead(im, 1, '第2回戦', '武器の強さ')
    alpha_text(im, (120, 330), 'スズメバチ：毒針', Mi(62), HOR, appear(t, tH), anchor='lm')
    tn = at('r2', '五ミリ', pre)
    if t > tn:
        k = appear(t, tn); d = ImageDraw.Draw(im, 'RGBA'); px = 30   # 1mm=30px の目盛りと1円玉（直径20mm）
        x0, y0 = 1180, 470; d.rectangle((x0 - 20, y0 - 80, x0 + 21 * px + 20, y0 + 240), fill=(0, 0, 0, int(170 * k)))
        for i in range(0, 21): d.line((x0 + i * px, y0, x0 + i * px, y0 + (30 if i % 5 == 0 else 15)), fill=(255, 255, 255, int(230 * k)), width=3)
        d.line((x0, y0, x0 + 20 * px, y0), fill=(255, 255, 255, int(230 * k)), width=3)
        d.polygon([(x0, y0 + 80), (x0 + 6 * px, y0 + 90), (x0, y0 + 100)], fill=HOR + (int(255 * k),)); alpha_text(im, (x0 + 6 * px + 20, y0 + 90), '針 5〜6mm', Fb(36), HOR, k, anchor='lm', sw=2)
        alpha_text(im, (x0 + 10 * px, y0 + 190), '目盛りは 0〜20mm（1円玉の直径と同じ長さ）', Fb(28), GREY, k, sw=2)
        alpha_text(im, (x0 - 10, y0 - 40), '0', Fb(26), WHITE, k, sw=2); alpha_text(im, (x0 + 20 * px, y0 - 40), '20mm', Fb(26), WHITE, k, sw=2)
    tr = at('r2', '何回でも', pre)
    if t > tr: fact(im, '何回でも 刺せる', appear(t, tr), 120, 520, 54, PALE, HOR)
    tp = at('r2', '毒の中には', pre)
    if t > tp: fact(im, '毒に 仲間を呼ぶ においの成分', appear(t, tp), 120, 690, 54, PALE, HOR)
    tc = at('r2', 'それでも', pre)
    if t > tc: alpha_text(im, (W / 2, 880), '1回の力では くらべものにならない', Mi(64), PALE, appear(t, tc))
    winner(im, t, tv + 0.3, 'shark', 420, 900)
    return finish(im, gt, caption=cap('h_face.jpg'), src='オオスズメバチの毒針 約5〜6mm、毒に警報フェロモン（仲間を呼ぶ成分）を含む')
def s_rh(t, Tt, gt, pre):
    tb = at('rh', 'でも', pre); tf = at('rh', '決勝は', pre)
    im = split(t, Tt, 's6.jpg', 'h_nest.jpg', 0.5 if t < tb else 0.3, blur=2)
    a = appear(t, 0.05); alpha_text(im, (W / 2, 140), 'ここまでの結果', Mi(70), PALE, a)
    alpha_text(im, (W * 0.25, 330), 'サメ', Mi(80), SHK, a); alpha_text(im, (W * 0.75, 330), 'スズメバチ', Mi(80), HOR, a)
    alpha_text(im, (W * 0.25, 480), '2勝', Mi(130), SHK, a); alpha_text(im, (W * 0.75, 480), '0勝', Mi(130), HOR, a)
    if t > tb: alpha_text(im, (W / 2, 700), 'でも 本当の勝負は ここから', Mi(84), PALE, appear(t, tb))
    if t > tf: fact(im, '決勝：日本で 1年に 人の命をうばう数', appear(t, tf), W / 2 - 560, 880, 62, PALE, HOR)
    return finish(im, gt, 0.08, caption=cap('s6.jpg', 'h_nest.jpg'))
YEARS = [('二〇二〇年', 2020, 13), ('二〇二一年', 2021, 15), ('二〇二二年', 2022, 20), ('二〇二三年', 2023, 21), ('二〇二四年', 2024, 18)]
def s_final(t, Tt, gt, pre):
    im = base('h_stone.jpg', t, Tt, 0.3, blur=4, z0=1.05, z1=1.15); d = ImageDraw.Draw(im, 'RGBA'); d.rectangle((0, 0, W, H), fill=(8, 12, 22, 110))
    alpha_text(im, (W / 2, 100), '決勝：ハチに刺されて 亡くなった人（日本）', Mi(66), HOR, appear(t, 0.05))
    alpha_text(im, (W / 2, 175), '厚生労働省「人口動態統計」', Fb(34), GREY, appear(t, 0.3), sw=2)
    yb = 820; sc = 20; xs = [260 + i * 230 for i in range(5)]
    d.line((150, yb, 1360, yb), fill=(200, 210, 225, 230), width=4)
    for i, (k, y, n) in enumerate(YEARS):
        tk = at('final', k, pre); u = ease((t - tk) / 0.6)
        if u <= 0: continue
        vbar(d, xs[i], yb, n * sc, u, HOR, 140); alpha_text(im, (xs[i], yb + 44), f'{y}年', Fb(34), WHITE, 1.0, sw=2)
        alpha_text(im, (xs[i], yb - n * sc * u - 46), f'{n}人', Mi(56), WHITE, fade(u * 2 - 0.5))
    tm = at('final', '毎年', pre)
    if t > tm: alpha_text(im, (760, 250), '毎年 20人近く', Mi(70), HOR, appear(t, tm))
    ts = at('final', 'では、サメは', pre)
    if t > ts:
        k = appear(t, ts); box(im, 1430, 300, 430, 560, k, SHK)
        alpha_text(im, (1645, 380), 'サメ（日本）', Mi(54), SHK, k)
        tz = at('final', 'クマよりも', pre)
        if t > tz:
            k2 = appear(t, tz); alpha_text(im, (1645, 560), 'ほとんど', Mi(76), WHITE, k2); alpha_text(im, (1645, 660), 'いない', Mi(76), WHITE, k2)
            alpha_text(im, (1645, 790), '（クマより さらに少ない）', Fb(30), GREY, k2, sw=2)
    return finish(im, gt, caption=cap('h_stone.jpg'), src='ハチ：人口動態統計（スズメバチ・ジガバチ・ミツバチとの接触）／サメ：nippon.com「日本最強の殺人生物は…ハチ！」（2020）')
def s_world(t, Tt, gt, pre):
    tj = at('world', '日本のハチは', pre); tx = at('world', '日本のハチだけで', pre)
    im = base('s_blue.jpg' if t < tj else 'h_fly.jpg', t if t < tj else t - tj, tj if t < tj else Tt - tj, 0.32, blur=3, z0=1.05, z1=1.15)
    d = ImageDraw.Draw(im, 'RGBA'); d.rectangle((0, 0, W, H), fill=(8, 12, 22, 100))
    alpha_text(im, (W / 2, 100), '世界中のサメ と くらべると', Mi(70), SHK, appear(t, 0.05))
    alpha_text(im, (W / 2, 175), '人が手を出していないのに かまれて亡くなった人（世界）', Fb(34), GREY, appear(t, at('world', '人がサメに', pre)), sw=2)
    x0 = 520; ppn = 52
    rows = [('二〇二四年に', '世界のサメ 2024年', 4, SHK), ('二〇二五年', '世界のサメ 2025年', 9, SHK), ('十年の平均', '世界のサメ 10年平均', 6, SHK), ('日本のハチは', '日本のハチ 5年平均', 17.4, HOR)]
    for i, (k, nm, v, col) in enumerate(rows):
        tk = at('world', k, pre); u = ease((t - tk) / 0.8)
        if u <= 0: continue
        y = 330 + i * 140; alpha_text(im, (x0 - 24, y), nm, Mi(42), col, fade(u * 3), anchor='rm', sw=2); bar(d, x0, y, v * ppn, u, col, 44)
        lab = f'約{round(v)}人' if v != int(v) else f'{int(v)}人'
        alpha_text(im, (x0 + v * ppn * u + 24, y), lab, Mi(50), col, fade(u * 2 - 0.5), anchor='lm')
    if t > tx:
        k = appear(t, tx); d.rectangle((0, 860, W, 1010), fill=(0, 0, 0, int(170 * k)))
        alpha_text(im, (W / 2, 935), '日本のハチだけで 世界中のサメの 約3倍', Mi(80), HOR, k)
    winner(im, t, at('world', '決勝は', pre) + 0.3, 'hornet', 400, 1480)
    return finish(im, gt, caption=cap('s_blue.jpg' if t < tj else 'h_fly.jpg'), src='サメ：International Shark Attack File（フロリダ自然史博物館）2024年・2025年の報告／ハチ：人口動態統計 2020〜24年の平均')
def s_why(t, Tt, gt, pre):
    tq = at('why', '一度刺されると', pre); t5 = at('why', '刺されてから', pre); ts = at('why', '二〇二四年に', pre)
    im = base('h_face.jpg', t, Tt, 0.35, z0=1.15, z1=1.3, cx0=0.4, cx1=0.4, cy0=0.6, cy1=0.6, blur=3)
    d = ImageDraw.Draw(im, 'RGBA')
    alpha_text(im, (W / 2, 110), 'なぜ あんなに小さなハチが？', Mi(76), PALE, appear(t, 0.05))
    if t < ts:
        tl = at('why', 'じつは', pre)
        if t > tl: fact(im, 'ハチの毒の量は ほんの少し', appear(t, tl), 120, 290, 56)
        ta = at('why', '怖いのは', pre)
        if t > ta: fact(im, '怖いのは「アナフィラキシー」＝体が毒に反応しすぎる', appear(t, ta), 120, 450, 54, PALE, RED)
        if t > tq:
            k = appear(t, tq); box(im, 120, 580, 760, 220, k, GREY); alpha_text(im, (500, 640), '1度目に刺される', Mi(50), PALE, k); alpha_text(im, (500, 730), '→ 体が ハチの毒を覚える', Fb(38), GREY, k, sw=0)
            t2 = at('why', '二度目に', pre)
            if t > t2:
                k2 = appear(t, t2); box(im, 960, 580, 840, 220, k2, RED); alpha_text(im, (1380, 640), '2度目に刺されたとき', Mi(50), PALE, k2); alpha_text(im, (1380, 730), '→ 急に 血圧が下がる・息が苦しく', Fb(38), PALE, k2, sw=0)
        if t > t5: fact(im, '刺されて 約5分で 気分が悪くなることも', appear(t, t5), 120, 900, 54, PALE, RED)
        return finish(im, gt, caption=cap('h_face.jpg'), src='nippon.com（厚生労働省の統計をもとに）／PRESIDENT Online（AERA dot.、2024年6月）')
    k = appear(t, ts); alpha_text(im, (W / 2, 250), '2024年に ハチで亡くなった 18人のうち', Mi(64), PALE, k)
    tn = at('why', '十六人', pre); hi = 16 * ease((t - tn) / 1.2) if t > tn else 0
    people(im, 276, 330, 18, hi, k, size=190, cols=9)
    if t > tn: alpha_text(im, (W / 2, 950), '16人が 60代以上', Mi(90), HOR, appear(t, tn + 0.6))
    return finish(im, gt, caption=cap('h_face.jpg'), src='人口動態統計 2024年（年齢別。ハチお助け本舗のまとめで確認）')
def s_where(t, Tt, gt, pre):
    th = at('where', 'でも、スズメバチは', pre); tp = at('where', 'この写真', pre); ta = at('where', 'とくに', pre)
    if t < th:
        im = base('g1.jpg', t, th, 0.6, z0=1.0, z1=1.1)
        alpha_text(im, (W / 2, 140), 'もう1つの理由：出会う場所', Mi(76), PALE, appear(t, 0.05))
        tc = at('where', 'サメが', pre)
        if t > tc: fact(im, 'サメが 人の近くに来ることは めったにない', appear(t, tc), 200, 800, 58, PALE, SHK)
        return finish(im, gt, caption=cap('g1.jpg'))
    if t < tp:
        im = R.darkbg(W, H, (30, 26, 20)).copy(); d = ImageDraw.Draw(im, 'RGBA')
        alpha_text(im, (W / 2, 120), 'スズメバチが 巣を作る場所', Mi(76), HOR, appear(t, th))
        for i, (k, name, ph) in enumerate((('家の軒下', '家の軒下', 'h_nestball.jpg'), ('屋根裏', '屋根裏', None), ('木の根元', '木の根元の 土の中', 'h_ground.jpg'))):
            tk = at('where', k, pre); a = appear(t, tk, 0.4)
            if a <= 0.01: continue
            x = 110 + i * 580; y = 260; w, h = 520, 560
            if ph:
                p = kb(ph, w, h, (t - tk) / 6, bright=0.85, blue=0.05, z0=1.0, z1=1.1); im.paste(p, (int(x), y), Image.new('L', (w, h), int(255 * a)))
            else:   # 屋根裏の簡単な図
                d.rectangle((x, y, x + w, y + h), fill=(20, 18, 16, int(255 * a)))
                d.polygon([(x + 40, y + 330), (x + w / 2, y + 90), (x + w - 40, y + 330)], outline=(200, 190, 170, int(255 * a)), width=8)
                d.rectangle((x + 80, y + 330, x + w - 80, y + 500), outline=(200, 190, 170, int(255 * a)), width=8)
                d.line((x + 110, y + 300, x + w - 110, y + 300), fill=(200, 190, 170, int(200 * a)), width=4)
                d.ellipse((x + w / 2 - 40, y + 190, x + w / 2 + 40, y + 280), fill=HOR + (int(230 * a),)); alpha_text(im, (x + w / 2, y + 160), '巣', Fb(36), WHITE, a, sw=2)
            d.rectangle((x, y, x + w, y + h), outline=HOR + (int(255 * a),), width=4)
            alpha_text(im, (x + w / 2, y + h + 60), name, Mi(54), PALE, a)
        return finish(im, gt, caption=cap('h_nestball.jpg', 'h_ground.jpg'))
    im = base('h_fly.jpg', t - tp, Tt - tp, 0.85, blue=0.03, z0=1.0, z1=1.15, cx0=0.5, cx1=0.48, cy0=0.5, cy1=0.45)
    fact(im, '東京都 多摩市で 撮られた オオスズメバチ', appear(t, tp), 110, 160, 56, PALE, HOR)
    if t > ta:
        k = appear(t, ta); d = ImageDraw.Draw(im, 'RGBA'); x0, y0, cw = 230, 860, 120
        for m in range(1, 13):
            on = 6 <= m <= 11; x = x0 + (m - 1) * cw
            d.rounded_rectangle((x, y0, x + cw - 10, y0 + 90), 12, fill=(HOR if on else (60, 64, 76)) + (int(225 * k),))
            alpha_text(im, (x + (cw - 10) / 2, y0 + 45), f'{m}月', Fb(34), WHITE, k, sw=2)
        alpha_text(im, (W / 2, 800), '夏から秋（巣が大きくなる時期）は 要注意', Mi(56), HOR, k)
    return finish(im, gt, caption=cap('h_fly.jpg'), src='月の色分けは目安。東洋経済オンライン（2025年10月）・nippon.com')
def s_japan(t, Tt, gt, pre):
    im = base('h_nest.jpg', t, Tt, 0.3, blur=4, z0=1.05, z1=1.15); d = ImageDraw.Draw(im, 'RGBA'); d.rectangle((0, 0, W, H), fill=(8, 12, 22, 110))
    alpha_text(im, (W / 2, 110), '日本：2008〜2018年の 11年間で 亡くなった人', Mi(64), PALE, appear(t, 0.05))
    x0 = 400; ppn = 6.8
    rows = [('クマに', 'クマ', 22, BEAR), ('ハチに', 'ハチ', 191, HOR)]
    for i, (k, nm, v, col) in enumerate(rows):
        tk = at('japan', k, pre); u = ease((t - tk) / 1.0)
        if u <= 0: continue
        y = 360 + i * 200; alpha_text(im, (x0 - 30, y), nm, Mi(60), col, fade(u * 3), anchor='rm', sw=2); bar(d, x0, y, v * ppn, u, col, 56)
        alpha_text(im, (x0 + v * ppn * u + 24, y), f'{int(v * u)}人', Mi(60), col, fade(u * 2 - 0.5), anchor='lm')
    t9 = at('japan', 'およそ、九倍', pre)
    if t > t9: alpha_text(im, (W / 2, 720), 'ハチは クマの 約9倍', Mi(90), HOR, appear(t, t9))
    te = at('japan', '日本で、いちばん', pre)
    if t > te: fact(im, '日本で いちばん人の命をうばう 野生の生き物 ＝ ハチ', appear(t, te), 170, 900, 58, PALE, HOR)
    return finish(im, gt, caption=cap('h_nest.jpg'), src='クマ：環境省のまとめ／ハチ：人口動態統計（nippon.com「日本最強の殺人生物は…ハチ！」2020年）')
def s_lesson(t, Tt, gt, pre):
    im = base('h_park.jpg', t, Tt, 0.45, z0=1.0, z1=1.1, blur=2)
    alpha_text(im, (W / 2, 100), 'ハチから 身を守る', Mi(80), GOLD, appear(t, 0.05))
    items = [('近づかない', '巣を見つけたら 近づかない'), ('手で', '手で はらわない'), ('走らず', '走らず さわがず 低い姿勢で ゆっくり離れる'),
             ('白っぽい', '山や公園では 白っぽい服と 帽子'), ('刺されて', '気分が悪くなったら すぐ 救急車（119）')]
    for i, (k, s) in enumerate(items):
        tk = at('lesson', k, pre); a = appear(t, tk, 0.4)
        S.card(im, 130, 200 + i * 160, 1560, 130, i + 1, s, a, col=RED if i == 4 else HOR)
    return finish(im, gt, caption=cap('h_park.jpg'), src='nippon.com・PRESIDENT Online（医師の話）より')
def s_outro(t, Tt, gt, pre):
    im = split(t, Tt, 's2.jpg', 'h_face.jpg', 0.45, blur=2, rkw=dict(z0=1.15, z1=1.0, cx0=0.4, cx1=0.4, cy0=0.6, cy1=0.6))
    alpha_text(im, (W / 2, 160), '1対1なら サメの勝ち', Mi(80), SHK, appear(t, at('outro', '一対一', pre)))
    alpha_text(im, (W / 2, 320), 'でも 日本で本当に危ないのは スズメバチ', Mi(80), HOR, appear(t, at('outro', 'でも', pre)))
    alpha_text(im, (W / 2, 600), 'あなたは最初', Mi(90), PALE, appear(t, at('outro', 'あなたは', pre)))
    alpha_text(im, (W / 2, 740), 'どっちが危ないと思った？', Mi(100), GOLD, appear(t, at('outro', 'どっち', pre)))
    alpha_text(im, (W / 2, 900), 'コメントで教えて！', Mi(70), ICE, appear(t, at('outro', 'コメント', pre)))
    return finish(im, gt, 0.03, caption=cap('s2.jpg', 'h_face.jpg'))
def s_end(t, Tt, gt, pre):
    im = base('s4.jpg', t, Tt, 0.35, z0=1.2, z1=1.25, blur=8); im = vignette(im, 0.6)
    S.endscreen(im, gt, appear(t, 0.0, 0.6)); return im
ORDER = [('hook', s_hook, 0.15, 0.5), ('title', s_title, 0.3, 0.6), ('r1', s_r1, 0.4, 1.0), ('r2', s_r2, 0.4, 1.0),
         ('rh', s_rh, 0.3, 0.6), ('final', s_final, 0.4, 0.8), ('world', s_world, 0.3, 1.0), ('why', s_why, 0.4, 0.8), ('where', s_where, 0.4, 0.8),
         ('japan', s_japan, 0.3, 0.8), ('lesson', s_lesson, 0.3, 0.8), ('outro', s_outro, 0.3, 1.0)]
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
