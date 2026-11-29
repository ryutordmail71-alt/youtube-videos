"""シャチ vs ホホジロザメ：本編の場面（python3 oscn.py main [still [key]] / main 0|1）"""
import json, math, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
import prnd as R
from prnd import Fo, Fb, Mi, BE, PALE, GOLD, RED, GREY, CYAN, ICE, ctext, ease, fade, kb, fog, vignette, alpha_text
import ddraw as S
import pcont as C
G = '/home/claude/ovs'; D = json.load(open(f'{G}/dur.json')); W, H = 1920, 1080
NOTE = '※実データをもとにした、単純化した空想のシミュレーションです（大きさ・力は記録や資料による目安）'
ORC = (120, 190, 255); SHK = (255, 150, 110)
def at(key, sub, pre):
    s = C.NAR[key]; i = s.index(sub); return pre + D[key] * i / len(s)
def appear(t, t0, d=0.5): return ease((t - t0) / d)
CAP = {'o1.jpg': '写真：シャチ National Park Service', 'o2.jpg': '写真：シャチ Mike Baird（CC BY 2.0）', 'o3.jpg': '写真：シャチの群れ Murray Foubister（CC BY-SA 2.0）',
       'o4.jpg': '写真：羅臼の海のシャチ kkawamura（CC BY 4.0）', 'o5.jpg': '写真：シャチ Gregory Smith（CC BY-SA 2.0）', 'o6.jpg': '写真：シャチ NatFee（CC BY-SA 4.0）',
       's2.jpg': '写真：ホホジロザメ Sharkcrew（CC BY-SA 4.0）', 's3.jpg': '写真：ホホジロザメ Sharkcrew（CC BY-SA 4.0）', 's4.jpg': '写真：ホホジロザメ Terry Goss（CC BY 2.5）',
       's6.jpg': '写真：ガンズバーイのホホジロザメ Olga Ernst（CC BY-SA 4.0）', 'f1.jpg': '写真：ファラロン諸島 Jan Roletto（パブリックドメイン）',
       'f2.jpg': '写真：ファラロン諸島 Melissa McMasters（CC BY 2.0）', 'g1.jpg': '写真：ガンズバーイの海岸 s9-4pr（CC BY 2.0）'}
def finish(im, gt, fogk=0.05, caption=None, src=None):
    if fogk: fog(im, gt, fogk, col=(60, 100, 150))
    vignette(im, 0.6); d = ImageDraw.Draw(im, 'RGBA')
    if caption: d.text((W - 24, 40), caption, font=Fb(26), fill=(225, 228, 235), anchor='rm', stroke_width=2, stroke_fill=(0, 0, 0))
    if src: d.text((24, H - 44), src, font=Fb(24), fill=(200, 205, 215), anchor='ls', stroke_width=2, stroke_fill=(0, 0, 0))
    d.text((W - 22, H - 12), NOTE, font=Fb(20), fill=(215, 218, 225), anchor='rs', stroke_width=2, stroke_fill=(0, 0, 0)); return im
def base(name, t, Tt, dark=0.75, **kw):
    kw.setdefault('blue', 0.3); return kb(name, W, H, t / max(Tt, 1), bright=dark, **kw).copy()
def half(name, u, w, h, dark=0.8, **kw):
    kw.setdefault('blue', 0.25); return kb(name, w, h, u, bright=dark, **kw)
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
def split(t, Tt, left, right, dark=0.75, gap=8, **kw):
    """左右に写真2枚（左＝ホホジロザメ、右＝シャチ）"""
    im = Image.new('RGB', (W, H), (0, 0, 0)); u = t / max(Tt, 1)
    im.paste(half(left, u, W // 2 - gap, H, dark, z0=1.0, z1=1.1, **kw), (0, 0)); im.paste(half(right, u, W // 2 - gap, H, dark, z0=1.1, z1=1.0, **kw), (W // 2 + gap, 0)); return im
def roundhead(im, t, no, name):
    a = appear(t, 0.0, 0.5); g = Image.new('L', (W, 230), 0); gd = ImageDraw.Draw(g)
    for i in range(230): gd.line((0, i, W, i), fill=int(200 * (1 - i / 230) ** 1.2))
    im.paste((0, 0, 0), (0, 0, W, 230), g.point(lambda v: int(v * a)))
    alpha_text(im, (W / 2, 78), f'第{no}回戦', Mi(70), GOLD, a); alpha_text(im, (W / 2, 160), name, Mi(84), PALE, appear(t, 0.25))
def labels(im, a):
    alpha_text(im, (W * 0.25, 290), 'ホホジロザメ', Mi(64), SHK, a); alpha_text(im, (W * 0.75, 290), 'シャチ', Mi(64), ORC, a)
def winner(im, t, t0, who):
    a = appear(t, t0, 0.35)
    if a <= 0.01: return
    x = W * 0.75 if who == 'orca' else W * 0.25; d = ImageDraw.Draw(im, 'RGBA'); s = 1 + 0.25 * (1 - a)
    d.rounded_rectangle((x - 300 * s, 430 - 85 * s, x + 300 * s, 430 + 85 * s), 30, fill=(140, 20, 20, int(220 * a)), outline=(255, 255, 255, int(255 * a)), width=6)
    alpha_text(im, (x, 430), 'WIN！ ' + ('シャチ' if who == 'orca' else 'サメ'), Mi(int(90 * s)), (255, 255, 255), a)
def lenbars(im, t, t1, t2, t3, t4, tb, a):
    """長さの棒：人1.7m・サメ5→6m・シャチ8→9.8m・バス12m"""
    d = ImageDraw.Draw(im, 'RGBA'); d.rectangle((0, 640, W, 1040), fill=(0, 0, 0, int(170 * a))); ppm = 118; x0 = 260
    human(d, 150, 1000, 1.7 * ppm, a); alpha_text(im, (150, 1000 - 1.7 * ppm - 22), '人 1.7m', Fb(26), GREY, a, sw=2)
    def bar(y, L0, L1, tt0, tt1, col, lab0, lab1):
        u0 = ease((t - tt0) / 0.8)
        if u0 <= 0: return
        L = L0 * u0 + (L1 - L0) * ease((t - tt1) / 0.8); d.rounded_rectangle((x0, y - 32, x0 + L * ppm, y + 32), 14, fill=col + (int(235 * a),))
        alpha_text(im, (x0 + L * ppm + 20, y), lab1 if t > tt1 else lab0, Mi(46), col, a * fade(u0 * 2), anchor='lm')
    bar(720, 5.0, 6.0, t1, t2, SHK, 'サメ 約5m', 'サメ 最大 約6m')
    bar(830, 8.0, 9.8, t3, t4, ORC, 'シャチ 約8m', 'シャチ 最大 9.8m')
    if t > tb:
        k = appear(t, tb); xx = x0 + 12 * ppm
        for yy in range(660, 1000, 26): d.line((xx, yy, xx, yy + 14), fill=(230, 210, 120, int(255 * k)), width=4)
        alpha_text(im, (xx - 10, 940), '路線バス 約12m', Fb(34), GOLD, k, anchor='rm')
# ---------- 場面 ----------
def s_hook(t, Tt, gt, pre):
    if t < 0.3:
        im = base('o2.jpg', 1, 2, 1.0, blue=0.1, z0=1.15, z1=1.15); ctext(ImageDraw.Draw(im), (W / 2, 160), '勝つのは どっち？', Mi(120), GOLD, sw=5); return finish(im, gt, 0)
    ta = at('hook', '答えは', pre)
    im = split(t, Tt, 's2.jpg', 'o2.jpg', 0.95, blue=0.1)
    d = ImageDraw.Draw(im, 'RGBA'); d.rectangle((0, 0, W, 250), fill=(0, 0, 0, 120))
    alpha_text(im, (W / 2, 120), '海で 本当に強いのは どっち？', Mi(100), PALE, 1.0)
    alpha_text(im, (W * 0.25, 900), 'ホホジロザメ', Mi(90), SHK, 1.0); alpha_text(im, (W * 0.75, 900), 'シャチ', Mi(100), ORC, 1.0)
    pul = 1 + 0.06 * math.sin(gt * 5); alpha_text(im, (W / 2, 560), 'VS', BE(int(220 * pul)), GOLD, 1.0, sw=4)
    if t > ta: fact(im, '答えは 本物の「記録」の中に', appear(t, ta), W / 2 - 430, 380, 56)
    return finish(im, gt, 0, caption=CAP['o2.jpg'] + '／' + CAP['s2.jpg'][3:])
def s_title(t, Tt, gt, pre):
    im = base('o3.jpg', t, Tt, 0.45, z0=1.1, z1=1.2, blur=3)
    alpha_text(im, (W / 2, 120), '実データで 4つの勝負', Mi(96), GOLD, appear(t, 0.1))
    alpha_text(im, (W / 2, 220), 'ORCA  VS  GREAT WHITE SHARK', BE(64), (220, 222, 228), appear(t, 0.5), sw=0)
    for i, (k, s) in enumerate((('長さ', '① 長さ'), ('重さ', '② 重さ'), ('武器', '③ 武器'), ('チーム', '④ チームの力'))):
        tk = at('title', k, pre); a = appear(t, tk, 0.4); x = 160 + i * 410
        box(im, x, 340, 370, 150, a); alpha_text(im, (x + 185, 415), s, Mi(58), PALE, a)
    tr = at('title', '最後に', pre); fact(im, '＋ 最後に 本物の記録', appear(t, tr), W / 2 - 340, 600, 60, GOLD)
    tq = at('title', 'さあ', pre)
    if t > tq: alpha_text(im, (W / 2, 820), 'あなたの予想は？ シャチ？ サメ？', Mi(76), ICE, appear(t, tq))
    return finish(im, gt, 0.08, caption=CAP['o3.jpg'])
def s_r1(t, Tt, gt, pre):
    im = split(t, Tt, 's4.jpg', 'o1.jpg', 0.8); roundhead(im, t, 1, '体の長さ'); labels(im, appear(t, 0.6))
    lenbars(im, t, at('r1', 'ホホジロ', pre), at('r1', '確かな', pre), at('r1', '対する', pre), at('r1', '記録では', pre), at('r1', '路線', pre), appear(t, 0.3))
    winner(im, t, at('r1', '一回戦は', pre) + 0.4, 'orca')
    return finish(im, gt, 0, caption=CAP['o1.jpg'] + '／' + CAP['s4.jpg'][3:], src='')
def s_r2(t, Tt, gt, pre):
    im = split(t, Tt, 's3.jpg', 'o5.jpg', 0.7); roundhead(im, t, 2, '重さ'); labels(im, appear(t, 0.5))
    d = ImageDraw.Draw(im, 'RGBA'); d.rectangle((0, 600, W, 1040), fill=(0, 0, 0, 170)); ppt = 118; x0 = 380
    rows = [('ホホジロザメ', 2, 'ホホジロ', SHK, '約2トン'), ('アフリカゾウ', 6, 'アフリカ', (200, 200, 200), '約6トン'), ('シャチ', 10, 'シャチは', ORC, '10トン以上')]
    for i, (nm, v, k, col, lab) in enumerate(rows):
        u = ease((t - at('r2', k, pre)) / 0.8)
        if u <= 0: continue
        y = 680 + i * 120; alpha_text(im, (x0 - 24, y), nm, Fb(40), PALE, fade(u * 3), anchor='rm', sw=2)
        for j in range(v):   # 1トン＝1ブロック
            if j / v > u: break
            d.rounded_rectangle((x0 + j * ppt, y - 42, x0 + j * ppt + ppt - 14, y + 42), 10, fill=col + (235,))
        alpha_text(im, (x0 + v * ppt * u + 10, y), lab, Mi(46), col, fade(u * 2 - 0.5), anchor='lm')
    t5 = at('r2', '五倍', pre)
    if t > t5: fact(im, 'サメの およそ5倍', appear(t, t5), 1300, 560, 50, GOLD)
    winner(im, t, at('r2', '二回戦も', pre) + 0.3, 'orca')
    return finish(im, gt, 0, caption=CAP['o5.jpg'] + '／' + CAP['s3.jpg'][3:], src='1ブロック＝1トン（目安）')
def s_r3(t, Tt, gt, pre):
    to = at('r3', 'シャチの歯', pre); tw = at('r3', '三回戦は', pre)
    if t < to:
        im = base('s2.jpg', t, to, 0.85, blue=0.15, z0=1.0, z1=1.15, cx0=0.6, cx1=0.7); roundhead(im, t, 3, '武器')
        d = ImageDraw.Draw(im, 'RGBA'); tb = at('r3', 'かむ力', pre)
        if t > tb:
            a = appear(t, tb); d.rectangle((0, 520, 1100, 1040), fill=(0, 0, 0, int(170 * a)))
            alpha_text(im, (70, 590), 'かむ力（コンピューターで計算）', Fb(40), PALE, a, anchor='lm', sw=2); x0 = 330; ppk = 0.4
            for i, (nm, v, k, col, lab) in enumerate((('人', 80, 'ライオン', GREY, '約80kg'), ('ライオン', 560, 'ライオン', (230, 200, 120), '約560kg'), ('サメ', 1800, 'コンピュ', SHK, '最大 約1.8トン'))):
                u = ease((t - at('r3', k, pre) - i * 0.3) / 0.8)
                if u <= 0: continue
                y = 690 + i * 110; alpha_text(im, (x0 - 20, y), nm, Fb(40), PALE, fade(u * 3), anchor='rm', sw=2)
                d.rounded_rectangle((x0, y - 36, x0 + max(8, v * ppk * u), y + 36), 12, fill=col + (235,))
                alpha_text(im, (x0 + v * ppk * u + 16, y), lab, Mi(42), col, fade(u * 2 - 0.5), anchor='lm')
        tg = at('r3', '歯は', pre)
        if t > tg: fact(im, '歯は ギザギザ。抜けても 次の歯が出る', appear(t, tg), 70, 380, 48)
        return finish(im, gt, 0, caption=CAP['s2.jpg'], src='かむ力：Wroe ほか（2008）の計算。人・ライオンは同じ発表の比較')
    im = base('o4.jpg', t - to, Tt - to, 0.7, z0=1.05, z1=1.2, cx0=0.4, cx1=0.45); roundhead(im, 1, 3, '武器')
    fact(im, 'シャチの歯：1本 約10cm × 40本以上', appear(t, to), 70, 360, 56, PALE, ORC)
    tq = at('r3', 'でも', pre)
    if t > tq:
        fact(im, 'かむ力：はっきり 測られていない', appear(t, tq), 70, 540, 56, PALE, ORC)
        alpha_text(im, (1500, 560), '？', Mi(260), ORC, appear(t, tq + 0.3))
    if t > tw:
        im2 = im; d = ImageDraw.Draw(im2, 'RGBA'); d.rectangle((0, 700, W, 900), fill=(0, 0, 0, int(150 * appear(t, tw))))
        alpha_text(im2, (W / 2, 800), '数字で比べられるのは サメだけ → 3回戦は ホホジロザメ', Mi(56), SHK, appear(t, tw))
    return finish(im, gt, 0, caption=CAP['o4.jpg'], src='歯：Britannica・ギネス世界記録')
def s_r4(t, Tt, gt, pre):
    to = at('r4', 'シャチは', pre)
    im = split(t, Tt, 's3.jpg', 'o3.jpg', 0.7); roundhead(im, t, 4, 'チームの力'); labels(im, appear(t, 0.5))
    d = ImageDraw.Draw(im, 'RGBA'); d.rectangle((0, 640, W, 1040), fill=(0, 0, 0, 160))
    a1 = appear(t, at('r4', 'ふつう', pre)); d.ellipse((W * 0.25 - 40, 760, W * 0.25 + 40, 840), fill=SHK + (int(255 * a1),))
    alpha_text(im, (W * 0.25, 920), 'ふつう 1匹で 狩り', Mi(54), SHK, a1)
    if t > to:
        tn = at('r4', '群れは', pre); n = int(4 + 26 * ease((t - tn) / 2.5)) if t > tn else 4
        for i in range(n):
            rr = 12 + 4 * (i % 3); ang = i * 2.4; rad = 30 + 13 * math.sqrt(i) * 2.2
            x = W * 0.75 + rad * math.cos(ang) * 1.4; y = 815 + rad * math.sin(ang) * 0.5
            d.ellipse((x - rr, y - rr, x + rr, y + rr), fill=ORC + (int(255 * appear(t, to + i * 0.05, 0.3)),))
        alpha_text(im, (W * 0.75, 675), '家族の群れ：数頭〜数十頭', Mi(50), ORC, appear(t, tn))  # y=690
        tc = at('r4', '声で', pre); alpha_text(im, (W * 0.75, 960), '声で合図 → みんなで追いつめる', Mi(44), PALE, appear(t, tc))
    winner(im, t, at('r4', '四回戦は', pre) + 0.3, 'orca')
    return finish(im, gt, 0, caption=CAP['o3.jpg'] + '／' + CAP['s3.jpg'][3:], src='群れ：Britannica（40頭未満）')
def s_rh(t, Tt, gt, pre):
    tb = at('rh', 'でも', pre)
    im = base('o6.jpg', t, Tt, 0.5 if t < tb else 0.35, z0=1.0, z1=1.25, blur=2)
    a = appear(t, 0.05); alpha_text(im, (W / 2, 200), '数字の勝負', Mi(70), PALE, a)
    alpha_text(im, (W * 0.3, 400), '3', BE(260), ORC, a); alpha_text(im, (W / 2, 400), '－', Mi(150), PALE, a); alpha_text(im, (W * 0.7, 400), '1', BE(260), SHK, a)
    alpha_text(im, (W * 0.3, 560), 'シャチ', Mi(60), ORC, a); alpha_text(im, (W * 0.7, 560), 'ホホジロザメ', Mi(60), SHK, a)
    if t > tb:
        alpha_text(im, (W / 2, 760), 'でも 本物の海では？', Mi(90), GOLD, appear(t, tb))
        alpha_text(im, (W / 2, 900), 'ここからが 本番', Mi(70), PALE, appear(t, at('rh', 'ここから', pre)))
    return finish(im, gt, 0.12, caption=CAP['o6.jpg'])
def locator(im, a, lab, x=1500, y=300):
    if a <= 0.01: return
    d = ImageDraw.Draw(im, 'RGBA'); r = 26 + 6 * math.sin(a * 6)
    d.ellipse((x - r, y - r, x + r, y + r), outline=GOLD + (int(255 * a),), width=5); d.ellipse((x - 9, y - 9, x + 9, y + 9), fill=GOLD + (int(255 * a),))
    alpha_text(im, (x, y + 70), lab, Fb(38), PALE, a, sw=2)
def s_rec1(t, Tt, gt, pre):
    ty = at('rec1', '千九百', pre)
    if t < ty:
        im = base('f1.jpg', t, ty, 0.8, z0=1.0, z1=1.15)
        alpha_text(im, (90, 140), '記録 その1', Mi(60), GOLD, appear(t, 0.05), anchor='lm')
        alpha_text(im, (90, 250), 'ファラロン諸島', Mi(100), PALE, appear(t, at('rec1', 'ファラロン', pre) - 0.3), anchor='lm')
        alpha_text(im, (90, 350), 'アメリカ・サンフランシスコの沖', Mi(54), ICE, appear(t, at('rec1', 'アメリカ', pre)), anchor='lm')
        ta = at('rec1', '秋に', pre)
        if t > ta: fact(im, '秋：ホホジロザメが アザラシをねらって集まる', appear(t, ta), 90, 900, 52)
        return finish(im, gt, 0.05, caption=CAP['f1.jpg'])
    im = base('o5.jpg', t - ty, Tt - ty, 0.6, z0=1.0, z1=1.2)
    alpha_text(im, (W / 2, 260), '1997年10月', Mi(150), GOLD, appear(t, ty))
    to = at('rec1', 'シャチが', pre)
    if t > to:
        alpha_text(im, (W / 2, 520), 'シャチが ホホジロザメを しとめた', Mi(84), PALE, appear(t, to))
        alpha_text(im, (W / 2, 640), '（島の近くで 観察された記録）', Mi(50), ICE, appear(t, to + 0.6))
    return finish(im, gt, 0.08, caption=CAP['o5.jpg'], src='出典：Jorgensen ほか（2019）Scientific Reports')
def sharkdots(im, n, x0, y0, cols, gap, r, colf, a):
    d = ImageDraw.Draw(im, 'RGBA')
    for i in range(n):
        x = x0 + (i % cols) * gap; y = y0 + (i // cols) * gap; c = colf(i)
        if c: d.ellipse((x - r, y - r, x + r, y + r), fill=c[:3] + (int(c[3] * a),))
def s_rec2(t, Tt, gt, pre):
    im = base('f2.jpg', t, Tt, 0.3, z0=1.1, z1=1.2, blur=6); d = ImageDraw.Draw(im, 'RGBA')
    alpha_text(im, (90, 110), '記録 その2：発信機のデータ', Mi(60), GOLD, appear(t, 0.05), anchor='lm')
    t165 = at('rec2', '百六十五', pre); t09 = at('rec2', '二〇〇九', pre); t17 = at('rec2', '十七匹のサメ', pre); t8 = at('rec2', '八時間', pre); t16 = at('rec2', '十七匹のうち', pre)
    if t < t09:
        alpha_text(im, (90, 210), '2006〜2013年', Mi(56), PALE, appear(t, at('rec2', '二〇〇六', pre)), anchor='lm')
        k = int(165 * ease((t - t165) / 2.0)) if t > t165 else 0
        sharkdots(im, k, 160, 330, 33, 48, 16, lambda i: SHK + (235,), 1.0)
        if t > t165: alpha_text(im, (W / 2, 950), f'{k}匹のホホジロザメに 発信機', Mi(64), SHK, appear(t, t165))
        return finish(im, gt, 0, caption=CAP['f2.jpg'], src='出典：Jorgensen ほか（2019）Scientific Reports')
    alpha_text(im, (90, 210), '2009年', Mi(90), PALE, appear(t, t09), anchor='lm')
    # 時間の帯：0〜10時間
    x0, x1, y = 220, 1700, 380; ppH = (x1 - x0) / 10; d.line((x0, y, x1, y), fill=(200, 210, 225, 255), width=4)
    for hh in range(0, 11, 2): d.line((x0 + hh * ppH, y - 12, x0 + hh * ppH, y + 12), fill=(200, 210, 225, 255), width=3); alpha_text(im, (x0 + hh * ppH, y + 44), f'{hh}時間', Fb(28), GREY, 1.0, sw=2)
    ta = at('rec2', 'シャチの群れ', pre); ua = ease((t - ta) / 1.0)
    if ua > 0:
        d.rounded_rectangle((x0, y - 70, x0 + 2.5 * ppH * ua, y - 20), 10, fill=ORC + (240,)); alpha_text(im, (x0 + 2.5 * ppH + 20, y - 45), 'シャチがいたのは 約2時間半', Mi(44), ORC, fade(ua * 2 - 1), anchor='lm')
    # 17匹の信号
    gone = 0 if t < t17 else int(17 * ease((t - t17) / 2.5))
    def col(i):
        return SHK + (240,) if i >= gone else (90, 90, 100, 150)
    sharkdots(im, 17, 330, 580, 17, 75, 24, col, 1.0)
    alpha_text(im, (90, 580), '17匹', Mi(52), SHK, 1.0, anchor='lm')
    if t > t17: alpha_text(im, (W / 2, 690), '信号が ぱったり とだえた', Mi(56), PALE, appear(t, t17))
    if t > t8 and t < t16:
        hx = x0 + 7.8 * ppH * ease((t - t8) / 1.0); d.polygon([(hx, y - 20), (hx - 16, y - 50), (hx + 16, y - 50)], fill=GOLD + (255,))
        fact(im, '8時間たらずで 島のまわりのサメは 0匹', appear(t, t8), 260, 820, 58)
    if t > t16:
        a = appear(t, t16); d.rectangle((0, 760, W, 1000), fill=(0, 0, 0, int(200 * a)))
        alpha_text(im, (W / 2, 880), '17匹のうち 16匹が 次の年のシーズンまで もどらなかった', Mi(54), GOLD, a)
    return finish(im, gt, 0, caption=CAP['f2.jpg'], src='出典：Jorgensen ほか（2019）Scientific Reports')
def s_rec2b(t, Tt, gt, pre):
    im = base('f1.jpg', t, Tt, 0.35, z0=1.15, z1=1.25, blur=5); d = ImageDraw.Draw(im, 'RGBA')
    alpha_text(im, (W / 2, 130), 'サメが アザラシをおそった回数（100時間あたり）', Mi(56), PALE, appear(t, 0.05))
    x0 = 500; ppu = 170; rows = [('いつもの年（平均）', 6.02, (200, 200, 210)), ('1997年', 1.73, ORC), ('2009年', 1.29, ORC), ('2013年', 0.84, ORC)]
    for i, (nm, v, c) in enumerate(rows):
        u = ease((t - 0.5 - i * 0.6) / 0.8)
        if u <= 0: continue
        y = 300 + i * 140; alpha_text(im, (x0 - 24, y), nm, Fb(40), PALE, fade(u * 3), anchor='rm', sw=2)
        d.rounded_rectangle((x0, y - 40, x0 + v * ppu * u, y + 40), 12, fill=c + (235,)); alpha_text(im, (x0 + v * ppu * u + 16, y), f'{v:.2f}回', Mi(44), c, fade(u * 2 - 0.5), anchor='lm')
    tr = at('rec2b', 'いつもの', pre)
    if t > tr: fact(im, 'シャチが来た年は 3.5分の1〜7分の1に', appear(t, tr + 0.8), W / 2 - 520, 900, 62)
    return finish(im, gt, 0.05, caption=CAP['f1.jpg'], src='出典：Jorgensen ほか（2019）。シャチが来た年（1997・2009・2013年）の秋')
def s_rec3(t, Tt, gt, pre):
    t17 = at('rec3', '二〇一七', pre); tc = at('rec3', 'そのあと', pre); tr = at('rec3', '報告', pre)
    if t < t17:
        im = base('g1.jpg', t, t17, 0.75, z0=1.0, z1=1.12)
        alpha_text(im, (90, 140), '記録 その3', Mi(60), GOLD, appear(t, 0.05), anchor='lm')
        alpha_text(im, (90, 250), 'ガンズバーイ', Mi(100), PALE, appear(t, at('rec3', 'ガンズ', pre) - 0.3), anchor='lm')
        alpha_text(im, (90, 350), '南アフリカ', Mi(54), ICE, appear(t, at('rec3', '南アフリカ', pre)), anchor='lm')
        fact(im, 'ホホジロザメを見るツアーで 世界的に有名', appear(t, at('rec3', 'ホホジロ', pre)), 90, 900, 52)
        return finish(im, gt, 0.05, caption=CAP['g1.jpg'])
    if t < tr:
        im = base('s6.jpg', t - t17, tr - t17, 0.65, z0=1.0, z1=1.15)
        alpha_text(im, (90, 160), '2017年', Mi(130), GOLD, appear(t, t17), anchor='lm')
        alpha_text(im, (90, 300), '2頭のシャチが あらわれた', Mi(70), ORC, appear(t, at('rec3', '二頭', pre)), anchor='lm')
        if t > tc: fact(im, 'サメたちは この海から 姿を消した', appear(t, at('rec3', 'サメたちは', pre)), 90, 520, 58)
        return finish(im, gt, 0.05, caption=CAP['s6.jpg'], src='出典：Towner ほか（2022）、ロンドン自然史博物館')
    im = base('g1.jpg', t - tr, Tt - tr, 0.45, z0=1.12, z1=1.2, blur=3); d = ImageDraw.Draw(im, 'RGBA')
    alpha_text(im, (W / 2, 220), 'サメが ほとんど見られない時期', Mi(70), PALE, appear(t, tr))
    x0, x1, y = 260, 1660, 520; u = ease((t - tr - 0.5) / 2.0)
    d.rounded_rectangle((x0, y - 50, x0 + (x1 - x0) * u, y + 50), 16, fill=GOLD + (235,))
    for k in range(3): alpha_text(im, (x0 + (x1 - x0) * k / 2.5, y + 110), f'{k}年', Fb(36), GREY, 1.0, sw=2)
    alpha_text(im, (W / 2, 760), '2年半', Mi(190), GOLD, appear(t, tr + 1.8))
    return finish(im, gt, 0.05, caption=CAP['g1.jpg'], src='出典：SANParks（Kock・Towner 2024）')
def s_verdict(t, Tt, gt, pre):
    tr = at('verdict', '体の', pre)
    im = base('o2.jpg', t, Tt, 0.8 if t < tr else 0.5, blue=0.15, z0=1.0, z1=1.15, cx0=0.5, cx1=0.55)
    alpha_text(im, (110, 160), '結論', Mi(70), PALE, appear(t, 0.05), anchor='lm')
    alpha_text(im, (110, 330), '海で本当に強いのは シャチ', Mi(104), GOLD, appear(t, at('verdict', '海で', pre)), anchor='lm')
    ts = at('verdict', 'しかも', pre)
    if t > ts and t < tr: fact(im, 'ホホジロザメのほうが さけて逃げる', appear(t, ts), 110, 520, 60)
    if t > tr:
        for i, (k, s) in enumerate((('体の', '大きさ 9.8m'), ('重さ', '重さ 10トン以上'), ('チーム', 'チームの力'))):
            S.card(im, 110, 470 + i * 150, 900, 120, i + 1, s, appear(t, at('verdict', k, pre)))
        alpha_text(im, (110, 960), '数字でも 本物の海でも シャチが上', Mi(60), PALE, appear(t, at('verdict', '数字', pre)), anchor='lm')
    return finish(im, gt, 0.03, caption=CAP['o2.jpg'])
def s_japan(t, Tt, gt, pre):
    im = base('o4.jpg', t, Tt, 0.85, blue=0.15, z0=1.0, z1=1.12, cx0=0.4, cx1=0.5)
    alpha_text(im, (90, 150), 'シャチは 日本の海にも', Mi(80), PALE, appear(t, 0.05), anchor='lm')
    alpha_text(im, (90, 290), '北海道・知床 羅臼の海', Mi(90), GOLD, appear(t, at('japan', '北海道', pre)), anchor='lm')
    fact(im, '春〜夏 船の上から 見られることがある', appear(t, at('japan', '春から', pre)), 90, 900, 54)
    return finish(im, gt, 0.03, caption=CAP['o4.jpg'])
def s_outro(t, Tt, gt, pre):
    im = split(t, Tt, 's4.jpg', 'o1.jpg', 0.45, blur=2)
    alpha_text(im, (W / 2, 330), 'シャチに 勝てる生き物は', Mi(96), PALE, appear(t, at('outro', 'シャチに', pre)))
    alpha_text(im, (W / 2, 480), '海に いると思う？', Mi(110), GOLD, appear(t, at('outro', '海に', pre)))
    alpha_text(im, (W / 2, 720), 'いると思うなら 名前をコメントで！', Mi(66), ICE, appear(t, at('outro', 'いると思う', pre)))
    return finish(im, gt, 0.05, caption=CAP['o1.jpg'] + '／' + CAP['s4.jpg'][3:])
def s_end(t, Tt, gt, pre):
    im = base('o3.jpg', t, Tt, 0.35, z0=1.2, z1=1.25, blur=8); im = vignette(im, 0.6)
    S.endscreen(im, gt, appear(t, 0.0, 0.6)); return im
ORDER = [('hook', s_hook, 0.15, 0.5), ('title', s_title, 0.3, 0.6), ('r1', s_r1, 0.4, 1.0), ('r2', s_r2, 0.4, 1.0), ('r3', s_r3, 0.4, 1.0), ('r4', s_r4, 0.4, 1.0),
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
