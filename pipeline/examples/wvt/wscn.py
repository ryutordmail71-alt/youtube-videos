"""ワシ vs タカ：本編の場面（python3 wscn.py main [still [key]] / main 0|1）"""
import json, math, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
import prnd as R
R.PH = '/home/claude/wvt/ph'
R.GOLD = (226, 232, 242)   # 黄・金は使わない（見出しは白銀）
from prnd import Fo, Fb, Mi, BE, PALE, RED, GREY, CYAN, ICE, ctext, ease, fade, kb, fog, vignette, alpha_text
GOLD = R.GOLD
import ddraw as S
import sdraw as SD
sys.path.insert(0, '/home/claude/youtube-videos/pipeline'); import sting as ST
import pcont as C
G = '/home/claude/wvt'; D = json.load(open(f'{G}/dur.json')); D['sting'] = ST.DUR; W, H = 1920, 1080
NOTE = '※実データをもとにした、単純化した空想のシミュレーションです（大きさ・速さは資料による目安）'
WAS = (255, 160, 95); TAK = (125, 195, 255); ACC = (255, 75, 65)
CAP = json.load(open(f'{G}/cap.json'))
def at(key, sub, pre):
    s = C.NAR[key]; i = s.index(sub); return pre + D[key] * i / len(s)
def appear(t, t0, d=0.5): return ease((t - t0) / d)
def finish(im, gt, fogk=0.0, caption=None, src=None):
    if fogk: fog(im, gt, fogk, col=(90, 110, 140))
    vignette(im, 0.6); d = ImageDraw.Draw(im, 'RGBA')
    if caption: d.text((W - 24, H - 46), caption, font=Fb(24), fill=(225, 228, 235), anchor='rm', stroke_width=2, stroke_fill=(0, 0, 0))
    if src: d.text((24, H - 80), src, font=Fb(24), fill=(200, 205, 215), anchor='ls', stroke_width=2, stroke_fill=(0, 0, 0))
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
def human(d, x, yb, hp, a=1.0, col=(200, 210, 225), arms=False):
    c = col + (int(255 * a),); hr = hp * 0.12
    d.ellipse((x - hr, yb - hp, x + hr, yb - hp + 2 * hr), fill=c)
    bw = hp * 0.26; d.rounded_rectangle((x - bw / 2, yb - hp + 2.3 * hr, x + bw / 2, yb - hp * 0.45), max(1, hp * 0.06), fill=c)
    lw = hp * 0.1; d.rectangle((x - bw / 2, yb - hp * 0.47, x - bw / 2 + lw, yb), fill=c); d.rectangle((x + bw / 2 - lw, yb - hp * 0.47, x + bw / 2, yb), fill=c)
    if arms: ya = yb - hp + 2.6 * hr; d.rounded_rectangle((x - hp / 2, ya, x + hp / 2, ya + lw), 4, fill=c)   # 両手を広げた幅＝身長くらい
def split(t, Tt, left, right, dark=0.75, gap=8, lkw=None, rkw=None, **kw):
    im = Image.new('RGB', (W, H), (0, 0, 0)); u = t / max(Tt, 1)
    im.paste(half(left, u, W // 2 - gap, H, dark, **dict(dict(z0=1.0, z1=1.1), **(lkw or {})), **kw), (0, 0))
    im.paste(half(right, u, W // 2 - gap, H, dark, **dict(dict(z0=1.1, z1=1.0), **(rkw or {})), **kw), (W // 2 + gap, 0)); return im
def roundhead(im, t, no, name):
    a = appear(t, 0.0, 0.5); g = Image.new('L', (W, 230), 0); gd = ImageDraw.Draw(g)
    for i in range(230): gd.line((0, i, W, i), fill=int(200 * (1 - i / 230) ** 1.2))
    im.paste((0, 0, 0), (0, 0, W, 230), g.point(lambda v: int(v * a)))
    alpha_text(im, (W / 2, 78), f'第{no}回戦', Mi(70), GOLD, a); alpha_text(im, (W / 2, 160), name, Mi(84), PALE, appear(t, 0.25))
def labels(im, a):
    alpha_text(im, (W * 0.25, 290), 'オオワシ（ワシ）', Mi(64), WAS, a); alpha_text(im, (W * 0.75, 290), 'オオタカ（タカ）', Mi(64), TAK, a)
def winner(im, t, t0, who):
    a = appear(t, t0, 0.35)
    if a <= 0.01: return
    x = {'taka': W * 0.75, 'washi': W * 0.25}[who]; d = ImageDraw.Draw(im, 'RGBA'); s = 1 + 0.25 * (1 - a)
    txt = {'taka': 'WIN！ オオタカ', 'washi': 'WIN！ オオワシ'}[who]
    d.rounded_rectangle((x - 330 * s, 430 - 85 * s, x + 330 * s, 430 + 85 * s), 30, fill=(140, 20, 20, int(220 * a)), outline=(255, 255, 255, int(255 * a)), width=6)
    alpha_text(im, (x, 430), txt, Mi(int(84 * s)), (255, 255, 255), a)
def circ(im, name, cx, cy, r, a=1.0, col=PALE, cxp=0.5, cyp=0.5, z=1.0):
    if a <= 0.01: return
    p = kb(name, 2 * r, 2 * r, 0, z0=z, z1=z, cx0=cxp, cx1=cxp, cy0=cyp, cy1=cyp, bright=0.95, blue=0.0)
    m = Image.new('L', (2 * r, 2 * r), 0); ImageDraw.Draw(m).ellipse((0, 0, 2 * r - 1, 2 * r - 1), fill=int(255 * a))
    im.paste(p, (int(cx - r), int(cy - r)), m); d = ImageDraw.Draw(im, 'RGBA'); d.ellipse((cx - r - 3, cy - r - 3, cx + r + 3, cy + r + 3), outline=col + (int(255 * a),), width=6)
# ---------- 場面 ----------
def s_hook(t, Tt, gt, pre):
    if t < 0.3:
        im = base('w2.jpg', 1, 2, 1.0, blue=0.0, z0=1.1, z1=1.1); ctext(ImageDraw.Draw(im), (W / 2, 160), '勝つのは どっち？', Mi(120), PALE, sw=5); return finish(im, gt)
    tj = at('hook', '日本で', pre)
    im = split(t, Tt, 'w1.jpg', 't1.jpg', 0.95, blue=0.0, lkw=dict(cx0=0.5, cx1=0.5, cy0=0.45, cy1=0.45), rkw=dict(cx0=0.4, cx1=0.4))
    d = ImageDraw.Draw(im, 'RGBA'); d.rectangle((0, 0, W, 250), fill=(0, 0, 0, 120))
    alpha_text(im, (W / 2, 120), '本当に強いのは どっち？', Mi(100), PALE, 1.0)
    alpha_text(im, (W * 0.25, 900), 'ワシ', Mi(130), WAS, 1.0); alpha_text(im, (W * 0.75, 900), 'タカ', Mi(130), TAK, 1.0)
    pul = 1 + 0.06 * math.sin(gt * 5); alpha_text(im, (W / 2, 560), 'VS', BE(int(220 * pul)), PALE, 1.0, sw=4)
    if t > tj:
        a = appear(t, tj); d.rectangle((0, 960, W, 1040), fill=(0, 0, 0, int(150 * a)))
        alpha_text(im, (W * 0.25, 1000), '日本最大のワシ', Mi(48), WAS, a); alpha_text(im, (W * 0.75, 1000), '日本のタカの代表', Mi(48), TAK, appear(t, at('hook', 'タカの代表', pre)))
    return finish(im, gt, caption=cap('w1.jpg', 't1.jpg'))
def s_sting(t, Tt, gt, pre): return ST.sting(min(t, ST.DUR - 1e-3), None, W, H)
def s_title(t, Tt, gt, pre):
    im = base('w4.jpg', t, Tt, 0.45, z0=1.1, z1=1.2, blur=3)
    a = appear(t, 0.1); alpha_text(im, (W * 0.3, 140), 'オオワシ', Mi(96), WAS, a); alpha_text(im, (W / 2, 140), 'vs', BE(110), PALE, a); alpha_text(im, (W * 0.7, 140), 'オオタカ', Mi(96), TAK, appear(t, at('title', 'オオタカ', pre)))
    for i, (k, s) in enumerate((('翼の', '① 翼の長さ'), ('速さ', '② 速さ'), ('東京', '③ 東京で暮らせるか'))):
        tk = at('title', k, pre); a = appear(t, tk, 0.4); x = 160 + i * 560
        box(im, x, 300, 520, 150, a); alpha_text(im, (x + 260, 375), s, Mi(54), PALE, a)
    tq = at('title', 'さあ', pre)
    if t > tq: alpha_text(im, (W / 2, 640), 'あなたの予想は？', Mi(90), PALE, appear(t, tq)); alpha_text(im, (W / 2, 780), 'ワシ？ タカ？', Mi(90), ICE, appear(t, tq + 0.6))
    return finish(im, gt, 0.06, caption=cap('w4.jpg'))
def s_prof(t, Tt, gt, pre):
    tt = at('prof', 'オオタカは', pre); im = Image.new('RGB', (W, H), (8, 12, 22)); d = ImageDraw.Draw(im, 'RGBA')
    pw = W // 2 - 8; u = t / Tt
    im.paste(half('w3.jpg', u, pw, H, 0.55 if t < tt else 0.3, z0=1.05, z1=1.15, cy0=0.4, cy1=0.4), (0, 0))
    im.paste(half('t5.jpg', u, pw, H, 0.3 if t < tt else 0.6, z0=1.15, z1=1.05), (W // 2 + 8, 0))
    alpha_text(im, (W / 2, 70), 'まずは 2羽のプロフィール', Mi(56), PALE, appear(t, 0.05))
    alpha_text(im, (W * 0.25, 200), 'オオワシ', Mi(90), WAS, appear(t, at('prof', 'オオワシは', pre)))
    rows = [('体の長さ', 'オス 約89cm／メス 102cm', 'オスで'), ('体重', '6.5〜9.5kg', '体重'), ('国の', '国の天然記念物', '国の')]
    for i, (_, s, k) in enumerate(rows): fact(im, s, appear(t, at('prof', k, pre)), 60, 340 + i * 140, 50, PALE, WAS)
    if t > tt:
        alpha_text(im, (W * 0.75, 200), 'オオタカ', Mi(90), TAK, appear(t, tt))
        fact(im, 'オス 約50cm', appear(t, at('prof', '五十', pre)), W // 2 + 60, 340, 50, PALE, TAK)
        tj = at('prof', 'じつは', pre)
        if t > tj:
            a = appear(t, tj); box(im, W // 2 + 60, 460, 860, 470, a, TAK)
            alpha_text(im, (W // 2 + 490, 530), '「オオ」は 大きい ではない', Mi(50), PALE, a)
            ta = at('prof', '羽の色', pre); alpha_text(im, (W // 2 + 490, 640), '青みがかった灰色の羽', Mi(50), TAK, appear(t, ta))
            tb = at('prof', 'アオタカ', pre); alpha_text(im, (W // 2 + 490, 770), '蒼鷹（アオタカ）', Mi(80), TAK, appear(t, tb))
            alpha_text(im, (W // 2 + 490, 875), '→ オオタカ', Mi(64), PALE, appear(t, at('prof', 'それが', pre)))
    return finish(im, gt, caption=cap('w3.jpg', 't5.jpg'), src='出典：サントリー「日本の鳥百科」・オオワシ／オオタカ（Wikipedia）')
def s_r1(t, Tt, gt, pre):
    im = split(t, Tt, 'w2.jpg', 't3.jpg', 0.8, rkw=dict(cy0=0.35, cy1=0.35)); roundhead(im, t, 1, '翼を広げた長さ'); labels(im, appear(t, 0.6))
    a = appear(t, 0.3); d = ImageDraw.Draw(im, 'RGBA'); d.rectangle((0, 600, W, 1040), fill=(0, 0, 0, int(185 * a))); ppm = 540; x0 = 330
    tT = at('r1', 'オオタカは', pre); tC = at('r1', '体の', pre); tW = at('r1', '対する', pre); tH = at('r1', '大人が', pre); tX = at('r1', 'オオタカの、二倍', pre)
    uT = ease((t - tT) / 1.0)
    if uT > 0:
        y = 700; d.rounded_rectangle((x0, y - 36, x0 + 1.06 * ppm * uT, y + 36), 14, fill=TAK + (235,))
        alpha_text(im, (x0 - 24, y), 'タカ', Mi(46), TAK, fade(uT * 3), anchor='rm', sw=2)
        alpha_text(im, (x0 + 1.06 * ppm + 24, y), 'オオタカ 約1.1m（オス）', Mi(44), TAK, fade(uT * 2 - 0.5), anchor='lm')
        if tC < t < tW: alpha_text(im, (x0 + 1.06 * ppm + 24, y + 70), '体の大きさは カラスくらい', Fb(34), PALE, appear(t, tC), anchor='lm', sw=2)
    uW = ease((t - tW) / 1.2)
    if uW > 0:
        y = 850; d.rounded_rectangle((x0, y - 36, x0 + 2.4 * ppm * uW, y + 36), 14, fill=WAS + (235,))
        alpha_text(im, (x0 - 24, y), 'ワシ', Mi(46), WAS, fade(uW * 3), anchor='rm', sw=2)
        alpha_text(im, (x0 + 2.4 * ppm * uW - 20, y), 'オオワシ 約2.4m', Mi(50), (255, 255, 255), fade(uW * 2 - 1), anchor='rm', sw=3)
    if t > tH:   # 大人が両手を広げた幅（約1.7m）
        k = appear(t, tH); y = 950; d.line((x0, y, x0 + 1.7 * ppm, y), fill=(220, 225, 235, int(255 * k)), width=6)
        for xx in (x0, x0 + 1.7 * ppm): d.line((xx, y - 16, xx, y + 16), fill=(220, 225, 235, int(255 * k)), width=6)
        human(d, x0 + 1.7 * ppm + 70, 1030, 120, k, arms=True)
        alpha_text(im, (x0 + 1.7 * ppm / 2, y - 34), '大人が両手を広げた幅 約1.7m', Fb(30), PALE, k, sw=2)
    if t > tX: alpha_text(im, (1720, 700), '2倍以上！', Mi(80), ACC, appear(t, tX), sw=4)
    winner(im, t, at('r1', '一回戦は', pre) + 0.4, 'washi')
    return finish(im, gt, caption=cap('w2.jpg', 't3.jpg'), src='出典：サントリー「日本の鳥百科」（オオワシ・オオタカ）。両手の幅はイメージ')
def s_r2(t, Tt, gt, pre):
    tb = at('r2', 'オオワシの速さ', pre); tw = at('r2', '二回戦は', pre)
    if t < tb:
        im = base('t3.jpg', t, tb, 0.7, z0=1.0, z1=1.15, cy0=0.35, cy1=0.4); roundhead(im, t, 2, '速さ')
        d = ImageDraw.Draw(im, 'RGBA'); a = appear(t, 0.4); d.rectangle((0, 560, W, 1040), fill=(0, 0, 0, int(180 * a)))
        x0 = 520; ppk = 7.0
        rows = [('ふつうに飛ぶ', 80, 'ふつうに', TAK, '時速 約80km'), ('高速道路の車', 100, '高速道路', (190, 195, 205), '時速 約100km'), ('急降下', 130, '急降下', TAK, '時速 約130km')]
        order = [0, 2, 1]
        for j, i in enumerate(order):
            nm, v, k, col, lab = rows[i]; u = ease((t - at('r2', k, pre)) / 1.0)
            if u <= 0: continue
            y = 640 + j * 130; alpha_text(im, (x0 - 24, y), nm, Mi(44), col, fade(u * 3), anchor='rm', sw=2)
            d.rounded_rectangle((x0, y - 38, x0 + v * ppk * u, y + 38), 14, fill=col + (235,))
            alpha_text(im, (x0 + v * ppk + 24, y), lab, Mi(46), col, fade(u * 2 - 0.5), anchor='lm')
        alpha_text(im, (W / 2, 330), 'オオタカ', Mi(80), TAK, appear(t, at('r2', 'オオタカは', pre)))
        return finish(im, gt, caption=cap('t3.jpg'), src='出典：オオタカ（Wikipedia）。高速道路の車は 法定の最高速度 100km/h')
    im = base('w5.jpg', t - tb, Tt - tb, 0.7, z0=1.05, z1=1.18); roundhead(im, 1, 2, '速さ')
    fact(im, 'オオワシの速さ：はっきりした記録なし', appear(t, tb), 70, 380, 56, PALE, WAS)
    alpha_text(im, (1580, 600), '？', Mi(260), WAS, appear(t, tb + 0.3) * (1 - appear(t, tw + 0.1, 0.3)))
    if t > at('r2', '数字で', pre):
        d = ImageDraw.Draw(im, 'RGBA'); a = appear(t, at('r2', '数字で', pre)); d.rectangle((0, 700, W, 900), fill=(0, 0, 0, int(150 * a)))
        alpha_text(im, (W / 2, 800), '数字で比べられるのは オオタカだけ', Mi(60), TAK, a)
    winner(im, t, tw + 0.3, 'taka')
    return finish(im, gt, caption=cap('w5.jpg'))
def s_r3(t, Tt, gt, pre):
    ti = at('r3', '一方', pre); tw = at('r3', '三回戦は', pre)
    if t < ti:
        tm = at('r3', 'でも今は', pre)
        im = base('t2.jpg' if t > tm else 'torii.jpg', t, ti, 0.75, z0=1.0, z1=1.12); roundhead(im, t, 3, '東京で暮らせるか')
        if t < tm: fact(im, 'むかし：森の奥にいる鳥', appear(t, at('r3', 'むかし', pre)), 70, 360, 56)
        else:
            alpha_text(im, (W - 70, 300), 'いま：東京にすみつく', Mi(70), TAK, appear(t, tm), anchor='rm')
            for i, (k, s) in enumerate((('明治神宮', '明治神宮'), ('上野公園', '上野公園'), ('二〇二二年', '皇居でも子育て（2022年）'))):
                S.card(im, 70, 400 + i * 160, 860, 120, i + 1, s, appear(t, at('r3', k, pre)), col=TAK)
            th = at('r3', '街の', pre)
            if t > th: fact(im, '街のハトなどを狩る', appear(t, th), 70, 930, 54, PALE, TAK)
        return finish(im, gt, caption=cap('t2.jpg') + '（東京都大田区）' if t > tm else cap('torii.jpg'), src='出典：オオタカ（Wikipedia）')
    im = Image.new('RGB', (W, H), (10, 16, 28)); u = ease((t - ti) / 3)
    P = SD.worldmap(im, W * 0.5, H * 0.55, 30 + 6 * u, 45.0, 142.0, a=1.0, hi=('Japan',), hi_col=(60, 80, 120))
    roundhead(im, 1, 3, '東京で暮らせるか')
    tr = at('r3', 'ロシア', pre); th = at('r3', '北海道', pre)
    if t > tr:
        k = appear(t, tr, 1.2); d = ImageDraw.Draw(im, 'RGBA'); x0, y0 = P(53.0, 145.0); x1, y1 = P(43.5, 144.0)
        xe = x0 + (x1 - x0) * k; ye = y0 + (y1 - y0) * k; d.line((x0, y0, xe, ye), fill=WAS + (255,), width=10)
        if k > 0.95: d.polygon([(x1, y1 + 10), (x1 - 26, y1 - 34), (x1 + 24, y1 - 30)], fill=WAS + (255,))
        alpha_text(im, (x0 - 30, y0 + 10), 'オオワシ：冬にロシアから', Mi(48), WAS, k, anchor='rm')
    SD.pin(im, P, 43.3, 143.0, '北海道など', gt, appear(t, th), WAS, 'r', 50)
    tt = at('r3', '東京の空', pre)
    if t > tt:
        SD.pin(im, P, 35.68, 139.76, '東京', gt, appear(t, tt), TAK, 'l', 50)
        x, y = P(35.68, 139.76); alpha_text(im, (x + 60, y + 70), 'オオワシは まず見られない', Mi(46), PALE, appear(t, tt + 0.3), anchor='lm')
    winner(im, t, tw + 0.3, 'taka')
    return finish(im, gt, src='地図：Natural Earth　出典：オオワシ（Wikipedia）')
def s_iw(t, Tt, gt, pre):
    tc = at('iw', 'ときには', pre)
    if t < tc:
        im = base('i2.jpg', t, tc, 0.75, z0=1.0, z1=1.12, cx0=0.55, cx1=0.6)
        alpha_text(im, (90, 140), 'でも ワシにも すごい技', Mi(70), PALE, appear(t, 0.05), anchor='lm')
        alpha_text(im, (90, 270), 'イヌワシ', Mi(110), WAS, appear(t, at('iw', 'イヌワシ', pre) - 0.3), anchor='lm')
        fact(im, '翼を広げると 約1.7〜2.2m', appear(t, at('iw', '翼を', pre)), 90, 440, 52, PALE, WAS)
        fact(im, '上空から 急降下して ノウサギなどをつかまえる', appear(t, at('iw', '上空', pre)), 90, 600, 48, PALE, WAS)
        return finish(im, gt, caption=cap('i2.jpg'), src='出典：イヌワシ（Wikipedia）')
    im = base('i1.jpg', t - tc, Tt - tc, 0.8, z0=1.0, z1=1.1)
    d = ImageDraw.Draw(im, 'RGBA'); d.rectangle((0, 0, W, 300), fill=(0, 0, 0, 120))
    S.card(im, 70, 40, 820, 110, 1, '1羽が 獲物の気を引き', appear(t, tc), col=WAS)
    S.card(im, 70, 170, 820, 110, 2, 'もう1羽が うしろから', appear(t, at('iw', 'もう一羽', pre)), col=WAS)
    t2 = at('iw', '二羽で', pre)
    if t > t2: d.rectangle((0, 800, W, 980), fill=(0, 0, 0, int(160 * appear(t, t2)))); alpha_text(im, (W / 2, 890), '2羽で 協力して 狩ることも', Mi(84), WAS, appear(t, t2))
    return finish(im, gt, caption=cap('i1.jpg') + '（ノルウェー）', src='出典：イヌワシ（Wikipedia）')
def s_rh(t, Tt, gt, pre):
    tb = at('rh', 'じつは', pre)
    im = split(t, Tt, 'w1.jpg', 't1.jpg', 0.45 if t < tb else 0.28, blur=2)
    a = appear(t, 0.05); alpha_text(im, (W / 2, 180), '3つの勝負の結果', Mi(70), PALE, a)
    alpha_text(im, (W * 0.25, 380), 'ワシ', Mi(80), WAS, a); alpha_text(im, (W * 0.75, 380), 'タカ', Mi(80), TAK, a)
    alpha_text(im, (W * 0.25, 520), '1勝', Mi(120), WAS, a); alpha_text(im, (W * 0.75, 520), '2勝', Mi(120), TAK, a)
    alpha_text(im, (W * 0.75, 650), 'タカの勝ち？', Mi(64), PALE, appear(t, at('rh', 'タカの勝ち', pre)))
    if t > tb:
        alpha_text(im, (W / 2, 820), 'でも この勝負には', Mi(80), PALE, appear(t, tb)); alpha_text(im, (W / 2, 950), '大きな ひみつが…', Mi(90), ACC, appear(t, at('rh', 'ひみつ', pre)))
    return finish(im, gt, 0.08)
def s_tw1(t, Tt, gt, pre):
    im = Image.fromarray(np.asarray(R.darkbg(W, H, (16, 24, 40)))).copy(); d = ImageDraw.Draw(im, 'RGBA')
    tk = at('tw1', 'タカ科', pre) - 0.4; a = appear(t, 0.1)
    circ(im, 'w3.jpg', 560, 560, 170, a, WAS, cyp=0.4, z=1.3); circ(im, 't5.jpg', 1360, 560, 170, a, TAK, cyp=0.45, z=1.6)
    alpha_text(im, (560, 790), 'オオワシ', Mi(60), WAS, a); alpha_text(im, (1360, 790), 'オオタカ', Mi(60), TAK, a)
    if t > tk:
        k = appear(t, tk); box(im, 760, 120, 400, 130, k, PALE); alpha_text(im, (960, 185), 'タカ科', Mi(72), PALE, k)
        for x in (560, 1360): d.line((960, 250, 960, 300, ), fill=(220, 225, 235, int(255 * k)), width=6); d.line((960, 300, x, 300), fill=(220, 225, 235, int(255 * k)), width=6); d.line((x, 300, x, 390), fill=(220, 225, 235, int(255 * k)), width=6)
        alpha_text(im, (960, 360), '同じ なかま', Mi(54), ICE, appear(t, tk + 0.6))
    tn = at('tw1', 'ワシと、タカを', pre)
    if t > tn and t < at('tw1', '大きいほう', pre): fact(im, 'ワシとタカを分ける 決まりは ない', appear(t, tn), 480, 920, 56, PALE, ACC)
    tb = at('tw1', '大きいほう', pre)
    if t > tb:
        k = appear(t, tb); d.rectangle((0, 860, W, 1010), fill=(0, 0, 0, int(200 * k)))
        alpha_text(im, (480, 935), '大きいほう → ワシ', Mi(64), WAS, k); alpha_text(im, (1080, 935), '小さいほう → タカ', Mi(64), TAK, appear(t, at('tw1', '小さい', pre)))
    return finish(im, gt, src='出典：オオワシ・オオタカ（Wikipedia）、サライ「ワシとタカの違い」（2017）')
def s_tw2(t, Tt, gt, pre):
    im = split(t, Tt, 'k1.jpg', 'c1.jpg', 0.7, rkw=dict(cx0=0.45, cx1=0.45)); d = ImageDraw.Draw(im, 'RGBA')
    a = appear(t, 0.05); alpha_text(im, (W / 2, 90), 'その証拠が この2羽', Mi(70), PALE, a)
    tk = at('tw2', 'クマタカ', pre) - 0.3; tc = at('tw2', 'カンムリワシ', pre) - 0.3
    alpha_text(im, (W * 0.25, 230), 'クマタカ', Mi(90), TAK, appear(t, tk)); alpha_text(im, (W * 0.25, 330), '名前は タカ', Mi(52), PALE, appear(t, at('tw2', '名前は、タカ', pre)))
    alpha_text(im, (W * 0.75, 230), 'カンムリワシ', Mi(90), WAS, appear(t, tc)); alpha_text(im, (W * 0.75, 330), '名前は ワシ', Mi(52), PALE, appear(t, at('tw2', '名前は、ワシ', pre)))
    d.rectangle((0, 620, W, 1040), fill=(0, 0, 0, int(185 * appear(t, at('tw2', '体の長さ', pre) - 0.3)))); ppc = 13; x0 = 480
    rows = [('クマタカ', 72, 80, '体の長さ', TAK, '約72〜80cm'), ('カンムリワシ', 55, 55, '五十五', WAS, '約55cm'), ('オオタカ（メス）', 56.5, 56.5, 'メスのオオタカ', (170, 205, 240), '約56.5cm')]
    for i, (nm, lo, hi, k, col, lab) in enumerate(rows):
        u = ease((t - at('tw2', k, pre)) / 1.0)
        if u <= 0: continue
        y = 700 + i * 115; alpha_text(im, (x0 - 24, y), nm, Mi(42), col, fade(u * 3), anchor='rm', sw=2)
        d.rounded_rectangle((x0, y - 36, x0 + lo * ppc * u, y + 36), 12, fill=col + (235,))
        if hi > lo and u > 0.5: v = ease((t - at('tw2', k, pre) - 0.5) / 0.8); d.rounded_rectangle((x0 + lo * ppc - 10, y - 36, x0 + (lo + (hi - lo) * v) * ppc, y + 36), 12, fill=col + (120,))
        alpha_text(im, (x0 + hi * ppc + 24, y), lab, Mi(44), col, fade(u * 2 - 0.5), anchor='lm')
    tz = at('tw2', '名前がタカ', pre)
    if t > tz:
        k = appear(t, tz, 0.35); d.rounded_rectangle((1120, 410, 1880, 600), 26, fill=(140, 20, 20, int(225 * k)), outline=(255, 255, 255, int(255 * k)), width=5)
        alpha_text(im, (1500, 462), 'タカのほうが', Mi(60), (255, 255, 255), k); alpha_text(im, (1500, 550), 'ワシより大きい！', Mi(64), (255, 255, 255), k)
    return finish(im, gt, caption=cap('k1.jpg', 'c1.jpg'), src='出典：サントリー「日本の鳥百科」クマタカ、サライ（2017）、オオタカ（Wikipedia）。全長の目安')
def s_tw3(t, Tt, gt, pre):
    td = at('tw3', 'ところが', pre)
    im = base('h1.jpg', t, Tt, 0.75 if t < td else 0.45, z0=1.0, z1=1.15, cy0=0.4, cy1=0.4, cx0=0.55, cx1=0.55)
    alpha_text(im, (90, 140), 'タカに そっくりな鳥', Mi(64), PALE, appear(t, 0.05), anchor='lm')
    alpha_text(im, (90, 270), 'ハヤブサ', Mi(120), ICE, appear(t, at('tw3', 'ハヤブサ。', pre) - 0.3), anchor='lm')
    if t < td: fact(im, '急降下 時速300km以上', appear(t, at('tw3', '急降下', pre)), 90, 450, 60, PALE, ICE)
    else:
        a = appear(t, td); alpha_text(im, (90, 440), 'DNAの研究（2014年）', Mi(56), PALE, a, anchor='lm')
        k1 = appear(t, at('tw3', 'ワシやタカより', pre)); k2 = appear(t, at('tw3', 'インコ', pre))
        box(im, 90, 520, 560, 150, k1, WAS); alpha_text(im, (370, 595), 'ワシ・タカ', Mi(60), WAS, k1)
        box(im, 90, 720, 560, 150, k2, ACC); alpha_text(im, (370, 795), 'インコ・オウム', Mi(60), (255, 140, 130), k2)
        alpha_text(im, (700, 595), 'より遠い', Mi(56), PALE, k1, anchor='lm'); alpha_text(im, (700, 795), 'に近い なかま！', Mi(64), (255, 140, 130), k2, anchor='lm')
    return finish(im, gt, caption=cap('h1.jpg'), src='出典：ハヤブサ（Wikipedia）、Jarvis ほか（2014）Science')
def s_verdict(t, Tt, gt, pre):
    tr = at('verdict', 'でも', pre)
    im = base('w1.jpg' if t < tr else 't2.jpg', t, Tt, 0.55, blue=0.05, z0=1.0, z1=1.12)
    alpha_text(im, (110, 140), '結論', Mi(70), PALE, appear(t, 0.05), anchor='lm')
    if t < tr:
        alpha_text(im, (110, 300), '大きさなら いつも ワシ', Mi(110), WAS, appear(t, at('verdict', '大きさで', pre)), anchor='lm')
        fact(im, 'なぜなら 大きいほうを ワシと呼ぶから', appear(t, at('verdict', 'なぜなら', pre)), 110, 500, 60, PALE, WAS)
        return finish(im, gt, caption=cap('w1.jpg'))
    S.card(im, 110, 260, 1100, 130, 1, '速さ → タカも負けない', appear(t, tr), col=TAK)
    S.card(im, 110, 430, 1100, 130, 2, '街での暮らし → タカも負けない', appear(t, at('verdict', '街で', pre)), col=TAK)
    tk = at('verdict', '勝負を', pre)
    if t > tk:
        d = ImageDraw.Draw(im, 'RGBA'); k = appear(t, tk); d.rectangle((0, 700, W, 960), fill=(0, 0, 0, int(190 * k)))
        alpha_text(im, (W / 2, 770), '勝負を決めるのは 名前ではなく', Mi(64), PALE, k); alpha_text(im, (W / 2, 880), '一羽ずつの 体と 暮らし方', Mi(76), ICE, appear(t, at('verdict', '一羽', pre)))
    return finish(im, gt, caption=cap('t2.jpg'))
def s_outro(t, Tt, gt, pre):
    im = split(t, Tt, 'w5.jpg', 't1.jpg', 0.45, blur=2)
    alpha_text(im, (W / 2, 160), 'あなたの街の空にも オオタカが？', Mi(64), TAK, appear(t, 0.05))
    alpha_text(im, (W / 2, 360), 'あなたは 最初', Mi(90), PALE, appear(t, at('outro', 'あなたは', pre)))
    alpha_text(im, (W / 2, 500), 'どっちが勝つと思った？', Mi(110), PALE, appear(t, at('outro', 'どっち', pre)))
    alpha_text(im, (W / 2, 690), 'ワシ？ タカ？ コメントで教えて！', Mi(66), ICE, appear(t, at('outro', 'コメント', pre)))
    th = at('outro', 'ヒグマ', pre)
    if t > th: fact(im, '▶ ヒグマ vs アムールトラ の回も', appear(t, th), W / 2 - 430, 880, 54)
    return finish(im, gt, 0.03, caption=cap('w5.jpg', 't1.jpg'))
def s_end(t, Tt, gt, pre):
    im = base('w4.jpg', t, Tt, 0.35, z0=1.2, z1=1.25, blur=8); im = vignette(im, 0.6)
    S.endscreen(im, gt, appear(t, 0.0, 0.6)); return im
UMA_POST = {'r1': 1.0, 'tw1': 0.9, 'tw3': 1.0}
ORDER = [('hook', s_hook, 0.15, 0.4), ('sting', s_sting, 0.0, 0.0), ('title', s_title, 0.3, 0.6), ('prof', s_prof, 0.4, 0.8), ('r1', s_r1, 0.4, 1.0), ('r2', s_r2, 0.4, 1.0), ('r3', s_r3, 0.4, 1.0),
         ('iw', s_iw, 0.4, 0.8), ('rh', s_rh, 0.3, 0.6), ('tw1', s_tw1, 0.4, 0.8), ('tw2', s_tw2, 0.4, 1.0), ('tw3', s_tw3, 0.4, 0.8),
         ('verdict', s_verdict, 0.4, 0.6), ('outro', s_outro, 0.3, 1.0)]
ORDER = [(k, fn, pre, post + UMA_POST.get(k, 0)) for k, fn, pre, post in ORDER]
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
