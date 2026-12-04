"""ヴォイニッチ手稿：本編の場面（python3 vscn.py main [still [key]] / main 0|1）"""
import json, math, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
import prnd as R
R.PH = '/home/claude/voy/ph'
from prnd import Fo, Fb, Mi, BE, PALE, GOLD, RED, GREY, CYAN, ICE, ease, fade, kb, vignette, alpha_text
import ddraw as S
import pcont as C
G = '/home/claude/voy'; D = json.load(open(f'{G}/dur.json')); W, H = 1920, 1080
NOTE = '※実データをもとにした、単純化した紹介です（図やグラフは目安・イメージ）'
WHITE = (255, 255, 255); INK = (235, 200, 150); SEPIA = (200, 160, 110); TEAL = (110, 220, 200); RED2 = (255, 80, 70); BLUE = (120, 180, 255)
META = json.load(open(f'{G}/ph/meta.json'))
def cap(*ns):
    if any(n == 'bein' for n in ns): return '写真：Jdbrandt（CC BY 3.0, Wikimedia Commons）'
    return '写真：イェール大学 バイネキ図書館（パブリックドメイン, Wikimedia Commons）'
def at(key, sub, pre):
    s = C.NAR[key]; i = s.index(sub); return pre + D[key] * i / len(s)
def appear(t, t0, d=0.5): return ease((t - t0) / d)
def finish(im, gt, caption=None, src=None):
    vignette(im, 0.55); d = ImageDraw.Draw(im, 'RGBA')
    if caption: d.text((W - 24, 24), caption, font=Fb(22), fill=(225, 228, 235), anchor='ra', stroke_width=2, stroke_fill=(0, 0, 0))
    if src: d.text((24, H - 44), src, font=Fb(24), fill=(200, 205, 215), anchor='ls', stroke_width=2, stroke_fill=(0, 0, 0))
    d.text((W - 22, H - 12), NOTE, font=Fb(20), fill=(215, 218, 225), anchor='rs', stroke_width=2, stroke_fill=(0, 0, 0)); return im
def base(name, t, Tt, dark=0.75, **kw):
    kw.setdefault('blue', 0.06); kw.setdefault('sat', 0.8); return kb(name, W, H, t / max(Tt, 1), bright=dark, **kw).copy()
def dark(col=(16, 14, 22)): return R.darkbg(W, H, col).copy().convert('RGB')
def box(im, x, y, w, h, a, col=INK, r=22):
    if a <= 0.01: return
    d = ImageDraw.Draw(im, 'RGBA'); d.rounded_rectangle((x, y, x + w, y + h), r, fill=(10, 8, 14, int(215 * a)), outline=col + (int(255 * a),), width=4)
def fact(im, s, a, x, y, size=54, col=PALE, bcol=INK, center=False, cx=None):
    if a <= 0.01: return
    f = Mi(size); w = f.getbbox(s)[2] + 70
    if center: x = (W if cx is None else 2 * cx) / 2 - w / 2
    box(im, x, y - size * 0.95, w, size * 1.9, a, bcol); alpha_text(im, (x + 35, y), s, f, col, a, anchor='lm', sw=0)
_PG = {}
def page(name, h, sat=0.9):
    """ページの写真をそのまま（色を残して）縮小"""
    k = (name, h)
    if k not in _PG:
        im = Image.open(f'{G}/ph/{name}').convert('RGB'); s = h / im.height
        _PG[k] = im.resize((int(im.width * s), h), Image.LANCZOS)
    return _PG[k]
def put_page(im, name, cx, cy, h, a=1.0, rot=0.0):
    if a <= 0.01: return
    p = page(name, int(h)).convert('RGBA')
    if rot: p = p.rotate(rot, expand=True, resample=Image.BICUBIC)
    sh = Image.new('RGBA', (p.width + 60, p.height + 60), (0, 0, 0, 0)); ImageDraw.Draw(sh).rectangle((30, 40, p.width + 30, p.height + 40), fill=(0, 0, 0, 170))
    sh = sh.filter(ImageFilter.GaussianBlur(14))
    if a < 1:
        p.putalpha(p.getchannel('A').point(lambda v: int(v * a))); sh.putalpha(sh.getchannel('A').point(lambda v: int(v * a)))
    x = int(cx - p.width / 2); y = int(cy - p.height / 2 + (1 - a) * 30)
    im.paste(sh, (x - 30, y - 30), sh); im.paste(p, (x, y), p)
# ---------- 場面 ----------
def s_hook(t, Tt, gt, pre):
    if t < 0.3:
        im = base('text1.jpg', 10, 10, 0.55, z0=2.2, z1=2.2, cy0=0.4)
        alpha_text(im, (W / 2, H / 2), '1語も 読めない', Mi(150), RED2, 1.0, sw=5); return finish(im, gt)
    t1 = at('hook', '文字は', pre); t2 = at('hook', 'なのに', pre); t3 = at('hook', '戦争で', pre); t4 = at('hook', 'この本は', pre); t5 = at('hook', 'まずは', pre)
    if t < t1:
        im = base('herb1.jpg', t, t1 + 2, 0.8, z0=1.0, z1=1.25, cy1=0.35)
        alpha_text(im, (W / 2, 150), '600年前に 作られた本', Mi(104), INK, appear(t, 0.3), sw=5)
        return finish(im, gt, caption=cap('herb1'))
    im = base('text1.jpg', t - t1, Tt - t1, 0.62, z0=1.5, z1=2.4, cx0=0.5, cy0=0.35, cx1=0.45, cy1=0.45)
    fact(im, '文字は 約3万8000語', appear(t, t1), 0, 200, 80, WHITE, INK, center=True)
    if t > t2: alpha_text(im, (W / 2, 440), 'なのに 1語も 読めない', Mi(130), RED2, appear(t, t2), sw=6)
    if t > t3: fact(im, '暗号を解いた専門家たちも だめだった', appear(t, t3), 0, 680, 56, WHITE, SEPIA, center=True)
    if t > t4: alpha_text(im, (W / 2, 880), 'この本は 何なのか？', Mi(84), INK, appear(t, t4) * (1 - appear(t, t5, 0.3)), sw=5)
    if t > t5: alpha_text(im, (W / 2, 880), 'まず：いつ 作られた？', Mi(84), TEAL, appear(t, t5), sw=5)
    return finish(im, gt, caption=cap('text1'))
def s_title(t, Tt, gt, pre):
    t1 = at('title', 'いまは', pre); t2 = at('title', '大きさは', pre); t3 = at('title', 'B5', pre); t4 = at('title', 'ページは', pre)
    t5 = at('title', 'もとは', pre); t6 = at('title', '名前は', pre); t7 = at('title', 'ページには', pre)
    if t < t7:
        im = dark((24, 18, 20)); d = ImageDraw.Draw(im, 'RGBA')
        put_page(im, 'c_1.jpg', 380, 560, 760, appear(t, 0.0, 0.6), rot=2)
        alpha_text(im, (1240, 110), 'ヴォイニッチ手稿', Mi(110), INK, appear(t, 0.1), sw=5)
        if t > t1: fact(im, 'いま：アメリカ・イェール大学の図書館', appear(t, t1), 760, 260, 48, WHITE, INK)
        if t2 < t < t4 + 0.5:
            a = appear(t, t2) * (1 - appear(t, t4 + 0.1, 0.4)); sc = 17.0; ox, oy = 900, 900
            if a > 0:
                d.rectangle((ox, oy - 23.5 * sc, ox + 16.2 * sc, oy), fill=SEPIA + (int(230 * a),), outline=WHITE + (int(255 * a),), width=3)
                d.text((ox + 8.1 * sc, oy - 11.75 * sc), 'この本', font=Fb(44), fill=(40, 25, 10, int(255 * a)), anchor='mm')
                alpha_text(im, (ox + 8.1 * sc, oy + 40), '16.2cm', Fb(38), WHITE, a, sw=2); alpha_text(im, (ox - 20, oy - 11.75 * sc), '23.5cm', Fb(38), WHITE, a, anchor='rm', sw=2)
                if t > t3:
                    b = appear(t, t3) * a; x2 = 1400
                    d.rectangle((x2, oy - 25.7 * sc, x2 + 18.2 * sc, oy), outline=BLUE + (int(255 * b),), width=5)
                    for j in range(1, 14): d.line((x2 + 10, oy - 25.7 * sc + j * 30, x2 + 18.2 * sc - 10, oy - 25.7 * sc + j * 30), fill=BLUE + (int(90 * b),), width=2)
                    alpha_text(im, (x2 + 9.1 * sc, oy + 40), 'B5のノート', Fb(38), BLUE, b, sw=2)
                    alpha_text(im, (1240, 430), 'B5のノートより ひとまわり小さい', Mi(48), WHITE, b, sw=3)
        if t > t4 + 0.4:
            a = appear(t, t4 + 0.4); fact(im, 'ページ：約240', a, 760, 420, 64, WHITE, INK)
            if t > t5: fact(im, 'もとは 少なくとも272ページ（一部なくなった）', appear(t, t5), 760, 580, 44, WHITE, SEPIA)
            if t > t6: fact(im, '名前：1912年に この本を買った 古書商から', appear(t, t6), 760, 740, 44, WHITE, SEPIA)
        return finish(im, gt, caption=cap('c_1'), src='大きさ・ページ数：Wikipedia「Voynich manuscript」（目安）')
    im = dark((24, 18, 20)); u = t - t7
    put_page(im, 'herb4.jpg', 560, 560, 860, appear(u, 0.0, 0.5), rot=-2)
    put_page(im, 'text1.jpg', 1360, 560, 860, appear(u, 0.8, 0.5), rot=2)
    alpha_text(im, (W / 2, 80), '見たことのない文字と ふしぎな絵', Mi(70), INK, appear(u, 0.2), sw=5)
    return finish(im, gt, caption=cap('herb4'))
def s_q1(t, Tt, gt, pre):
    t1 = at('q1', '百年前', pre); t2 = at('q1', '三百年前', pre); t3 = at('q1', 'それとも', pre)
    im = base('herb1.jpg', t, Tt, 0.35, blur=3, z0=1.1, z1=1.2)
    alpha_text(im, (W / 2, 150), '予想：この本は 何年前に作られた？', Mi(84), WHITE, appear(t, 0.05), sw=5)
    for i, (s, ts, col) in enumerate((('100年前の いたずら？', t1, SEPIA), ('300年前の 作り話？', t2, BLUE), ('もっと古い？', t3, TEAL))):
        S.card(im, 460, 320 + i * 190, 1000, 150, i + 1, s, appear(t, ts, 0.4), col=col)
    return finish(im, gt, caption=cap('herb1'))
Y0, Y1 = 1350, 2050
def tx(y, x0=140, x1=1780): return x0 + (y - Y0) / (Y1 - Y0) * (x1 - x0)
def timeline(im, t, ts, show):
    d = ImageDraw.Draw(im, 'RGBA'); a = appear(t, ts); y = 720
    if a <= 0: return
    d.line((tx(Y0), y, tx(Y1), y), fill=PALE + (int(255 * a),), width=6)
    for yr in range(1400, 2051, 100):
        d.line((tx(yr), y - 14, tx(yr), y + 14), fill=PALE + (int(255 * a),), width=4); alpha_text(im, (tx(yr), y + 50), str(yr), BE(46), GREY, a, sw=2)
    if 'band' in show:
        b = appear(t, show['band']); d.rectangle((tx(1404), y - 40, tx(1438), y + 40), fill=TEAL + (int(230 * b),))
        alpha_text(im, (tx(1421), y - 90), '1404〜1438年', Mi(56), TEAL, b, sw=3); alpha_text(im, (tx(1421), y + 110), '紙が作られた', Fb(38), TEAL, b, sw=2)
    if 'now' in show:
        b = appear(t, show['now']); d.ellipse((tx(2026) - 16, y - 16, tx(2026) + 16, y + 16), fill=RED2 + (int(255 * b),))
        alpha_text(im, (tx(2026), y - 80), 'いま', Mi(52), RED2, b, sw=3)
        d.line((tx(1421), y + 170, tx(2026), y + 170), fill=INK + (int(220 * b),), width=5)
        alpha_text(im, ((tx(1421) + tx(2026)) / 2, y + 220), '約600年', Mi(64), INK, b, sw=3)
    if 'letter' in show:
        b = appear(t, show['letter']); d.polygon([(tx(1639), y - 30), (tx(1639) - 22, y - 70), (tx(1639) + 22, y - 70)], fill=BLUE + (int(255 * b),))
        alpha_text(im, (tx(1639), y - 115), '1639年 手紙に初めて登場', Fb(40), BLUE, b, sw=3)
    if 'gap' in show:
        b = appear(t, show['gap']); d.rectangle((tx(1639), y - 8, tx(2026), y + 8), fill=RED2 + (int(220 * b),))
        alpha_text(im, ((tx(1639) + tx(2026)) / 2, y - 190), '約400年 だれも読めない', Mi(72), RED2, b, sw=4)
def s_date(t, Tt, gt, pre):
    t1 = at('date', '羊皮紙', pre); t2 = at('date', '使ったのは', pre); t3 = at('date', '四つのページ', pre); t4 = at('date', '紙が作られた', pre)
    t5 = at('date', 'いまから', pre); t6 = at('date', 'ただし', pre); t7 = at('date', 'この本が', pre); t8 = at('date', 'そこから', pre)
    if t < t4 - 0.3:
        im = base('herb2.jpg', t, t4, 0.42, z0=1.1, z1=1.35, cy0=0.3, cy1=0.6, blur=1)
        fact(im, '2009年 アメリカ・アリゾナ大学が調べた', appear(t, 0.1), 0, 150, 56, WHITE, INK, center=True)
        if t > t1: fact(im, '羊皮紙 ＝ 動物の皮で できた紙', appear(t, t1), 0, 330, 56, WHITE, SEPIA, center=True)
        if t > t2: fact(im, '炭素の量で 年代を測る（放射性炭素年代測定）', appear(t, t2), 0, 510, 50, WHITE, TEAL, center=True)
        if t > t3:
            a = appear(t, t3); alpha_text(im, (W / 2, 690), '測ったページ：4つ（絵はイメージ）', Mi(56), WHITE, a, sw=3)
            for i, n in enumerate(('herb1.jpg', 'herb3.jpg', 'astro1.jpg', 'herb2.jpg')):
                put_page(im, n, 480 + i * 320, 880, 230, appear(t, t3 + 0.3 + 0.25 * i, 0.4))
        return finish(im, gt, caption=cap('herb2'), src='アリゾナ大学（2009）。測ったのは紙（羊皮紙）の年代')
    im = dark((14, 18, 26))
    show = {'band': t4}
    if t > t5: show['now'] = t5
    if t > t7: show['letter'] = t7
    if t > t8: show['gap'] = t8
    timeline(im, t, t4 - 0.3, show)
    if t > t6 and t < t7 + 0.3: fact(im, 'わかったのは 紙の年代だけ（文字を書いた年は不明）', appear(t, t6) * (1 - appear(t, t7, 0.3)), 0, 160, 48, WHITE, SEPIA, center=True)
    if t < t6: alpha_text(im, (W / 2, 160), '紙が作られたのは…', Mi(76), PALE, appear(t, t4 - 0.3), sw=4)
    return finish(im, gt, src='アリゾナ大学（2009）・Wikipedia「Voynich manuscript」')
def s_text(t, Tt, gt, pre):
    t1 = at('text', '使われている', pre); t2 = at('text', '全部で', pre); t3 = at('text', '単語にすると', pre); t4 = at('text', 'ちがう単語', pre)
    t5 = at('text', 'でも、この文字', pre); t6 = at('text', '第一次', pre)
    im = base('text1.jpg', t, Tt, 0.5, z0=1.6, z1=2.6, cx0=0.4, cy0=0.25, cx1=0.55, cy1=0.4, sat=0.7)
    rows = [('文字の種類', '20〜25種類', t1), ('全部の文字', '17万字以上', t2), ('単語', '約3万8000語', t3), ('ちがう単語', '8000〜9000', t4)]
    if t < t5:
        for i, (k, v, ts) in enumerate(rows):
            a = appear(t, ts)
            if a <= 0: continue
            y = 220 + i * 170; box(im, 360, y - 65, 1200, 130, a, INK)
            alpha_text(im, (420, y), k, Fb(50), PALE, a, anchor='lm', sw=0); alpha_text(im, (1510, y), v, Mi(76), WHITE, a, anchor='rm', sw=0)
    else:
        alpha_text(im, (W / 2, 260), 'どの文字とも 一致しない', Mi(120), RED2, appear(t, t5), sw=6)
        if t > t6:
            fact(im, '第一次・第二次世界大戦の', appear(t, t6), 0, 560, 56, WHITE, SEPIA, center=True)
            fact(im, '暗号の専門家（アメリカ・イギリス）も 解けなかった', appear(t, t6 + 0.8), 0, 740, 56, WHITE, SEPIA, center=True)
    return finish(im, gt, caption=cap('text1'), src='数は研究者の数え方で少しちがう（目安）')
def s_rh(t, Tt, gt, pre):
    im = base('text1.jpg', t, Tt, 0.28 + 0.25 * appear(t, 0.8, 1.5), blur=1, z0=3.0, z1=3.4, cy0=0.5, sat=0.6)
    alpha_text(im, (W / 2, 420), 'でも この文字には', Mi(80), PALE, appear(t, 0.05), sw=4); alpha_text(im, (W / 2, 620), 'ふしぎな クセ', Mi(150), TEAL, appear(t, at('rh', 'ふしぎ', 0.3)), sw=6)
    return finish(im, gt, caption=cap('text1'))
def word(im, x, y, w, h, col, a, lab=None):
    d = ImageDraw.Draw(im, 'RGBA'); d.rounded_rectangle((x, y, x + w, y + h), 16, fill=col + (int(230 * a),))
    if lab: d.text((x + w / 2, y + h / 2), lab, font=Mi(int(h * 0.42)), fill=(20, 20, 25, int(255 * a)), anchor='mm')
def s_quirk(t, Tt, gt, pre):
    t2 = at('quirk', '二つ目', pre); t2b = at('quirk', 'ふつうの言葉', pre); t3 = at('quirk', '三つ目', pre); t4 = at('quirk', 'これは', pre)
    t5 = at('quirk', 'でたらめに', pre); t6 = at('quirk', 'でも、言葉', pre); t7 = at('quirk', 'だから', pre)
    im = dark((16, 20, 26)); d = ImageDraw.Draw(im, 'RGBA')
    if t < t2:
        alpha_text(im, (W / 2, 100), 'クセ① 単語の長さが そろいすぎ', Mi(74), TEAL, appear(t, 0.05), sw=4)
        vals = [0.3, 4, 11, 17, 20, 17, 13, 8, 4, 2, 0.3, 0.1, 0.05, 0.03, 0.02]
        for i, v in enumerate(vals):
            n = i + 1; u = ease((t - 0.5 - i * 0.12) / 0.6)
            if u <= 0: continue
            x = 260 + i * 100; hh = v * 26 * u; ok = 2 <= n <= 10; col = TEAL if ok else RED2
            d.rectangle((x, 880 - hh, x + 70, 880), fill=col + (230,))
            alpha_text(im, (x + 35, 920), str(n), BE(46), PALE, u, sw=2)
        alpha_text(im, (1000, 980), '単語の文字数', Fb(36), GREY, appear(t, 0.5), sw=2)
        a = appear(t, at('quirk', '十文字より', pre))
        fact(im, '2文字より短い・10文字より長い単語は ほとんどない', a, 0, 270, 48, WHITE, RED2, center=True)
        return finish(im, gt, src='グラフはイメージ（Wikipedia「Voynich manuscript」の説明をもとに作図）')
    if t < t3:
        alpha_text(im, (W / 2, 100), 'クセ② 同じ単語が 続けて出てくる', Mi(74), TEAL, appear(t, t2), sw=4)
        put_page(im, 'text1.jpg', W / 2, 320, 260, appear(t, t2), rot=0)
        n = min(5, int((t - t2) / 1.1) + 1)
        for i in range(5):
            a = appear(t, t2 + 0.4 + i * 1.1)
            if a <= 0: continue
            word(im, 200 + i * 310, 560, 270, 120, TEAL, a, '単語A')
        alpha_text(im, (W / 2, 760), '同じ単語が 2回・3回… 多いと5回 続く', Mi(56), WHITE, appear(t, t2 + 1.2), sw=3)
        if t > t2b: fact(im, 'ふつうの言葉では めったに 起きない', appear(t, t2b), 0, 900, 54, WHITE, RED2, center=True)
        return finish(im, gt, src='並びは説明のためのイメージ')
    if t < t5:
        alpha_text(im, (W / 2, 100), 'クセ③ 出てくる回数の決まり', Mi(74), TEAL, appear(t, t3), sw=4)
        labs = ['1位', '2位', '3位', '4位', '5位', '6位']
        for i in range(6):
            u = ease((t - t3 - 0.6 - i * 0.35) / 0.6)
            if u <= 0: continue
            x = 330 + i * 220; hh = 560 / (i + 1) * u
            d.rectangle((x, 860 - hh, x + 150, 860), fill=(TEAL if i < 3 else GREY) + (230,))
            alpha_text(im, (x + 75, 900), labs[i], Fb(42), PALE, u, sw=2)
            if i in (1, 2): alpha_text(im, (x + 75, 860 - hh - 50), '1/2' if i == 1 else '1/3', BE(60), WHITE, u, sw=2)
        alpha_text(im, (1820, 400), '1位は 2位の約2倍', Mi(48), WHITE, appear(t, at('quirk', '二番目', pre)), anchor='rm', sw=3)
        alpha_text(im, (1820, 480), '3位の約3倍', Mi(48), WHITE, appear(t, at('quirk', '三番目の', pre)), anchor='rm', sw=3)
        if t > t4:
            fact(im, 'ジップの法則：日本語・英語など 本物の言葉の決まり', appear(t, t4), 0, 230, 46, WHITE, INK, center=True)
        return finish(im, gt, src='Wikipedia「Voynich manuscript」（ジップの法則）。グラフは目安')
    alpha_text(im, (W / 2, 110), 'だから 解けない', Mi(90), RED2, appear(t, t7), sw=5)
    S.card(im, 260, 300, 1400, 170, 1, 'でたらめにしては 言葉に似すぎ', appear(t, t5, 0.4), col=TEAL)
    S.card(im, 260, 540, 1400, 170, 2, '言葉にしては 変すぎる', appear(t, t6, 0.4), col=RED2)
    put_page(im, 'text1.jpg', 960, 920, 220, appear(t, t5 + 0.5)); put_page(im, 'herb3.jpg', 1260, 920, 220, appear(t, t5 + 0.8)); put_page(im, 'herb1.jpg', 660, 920, 220, appear(t, t5 + 1.1))
    return finish(im, gt)
def s_pics(t, Tt, gt, pre):
    t1 = at('pics', 'いちばん多い', pre); t2 = at('pics', 'でも、ほとんど', pre); t3 = at('pics', '星や', pre); t4 = at('pics', '六ページ分', pre); t5 = at('pics', 'そのあとに', pre)
    if t < t2:
        im = base('herb3.jpg', t, t2, 0.8, z0=1.0, z1=1.2, cy1=0.6)
        alpha_text(im, (W / 2, 110), '絵も 謎だらけ', Mi(90), INK, appear(t, 0.05), sw=5)
        if t > t1: fact(im, 'いちばん多いのは 植物の絵：126ページ', appear(t, t1), 0, 950, 58, WHITE, TEAL, center=True)
        return finish(im, gt, caption=cap('herb3'))
    if t < t3:
        im = base('herb2.jpg', t - t2, t3 - t2, 0.8, z0=1.15, z1=1.35, cy0=0.6, cy1=0.4)
        fact(im, 'ほとんどの植物は どの植物か はっきりしない', appear(t, t2), 0, 950, 54, WHITE, RED2, center=True)
        alpha_text(im, (W / 2, 120), '？', Mi(160), WHITE, appear(t, t2 + 1.0), sw=5)
        return finish(im, gt, caption=cap('herb2'))
    if t < t4:
        im = base('astro1.jpg', t - t3, t4 - t3, 0.85, z0=1.0, z1=1.3, cy0=0.45, cy1=0.4)
        fact(im, '星や星座のような 円の絵：17ページ', appear(t, t3), 0, 950, 58, WHITE, BLUE, center=True)
        return finish(im, gt, caption=cap('astro1'))
    if t < t5:
        im = dark((20, 16, 18)); u = (t - t4) / max(1, t5 - t4)
        put_page(im, 'ros.jpg', W / 2, 520, 760 + 80 * u, appear(t, t4, 0.6))
        fact(im, '6ページ分に広がる 折り込みの図：9つの円', appear(t, t4 + 0.4), 0, 990, 52, WHITE, INK, center=True)
        return finish(im, gt, caption=cap('ros'))
    im = dark((20, 16, 18))
    put_page(im, 'pharm.jpg', 620, 490, 780, appear(t, t5, 0.5), rot=-2); put_page(im, 'c_119.jpg', 1300, 490, 780, appear(t, at('pics', '文字だけ', pre), 0.5), rot=2)
    alpha_text(im, (620, 950), '薬のびん？', Mi(58), INK, appear(t, t5 + 0.3), sw=3); alpha_text(im, (1300, 950), '文字だけの レシピ？', Mi(58), INK, appear(t, at('pics', '文字だけ', pre) + 0.3), sw=3)
    return finish(im, gt, caption=cap('pharm'), src='ページ数：Wikipedia「Voynich manuscript」（数え方で少しちがう）')
def phone(im, cx, cy, h, a, name, u):
    if a <= 0.01: return
    w = h * 0.49; d = ImageDraw.Draw(im, 'RGBA'); y = cy + (1 - a) * 60
    d.rounded_rectangle((cx - w / 2 - 18, y - h / 2 - 18, cx + w / 2 + 18, y + h / 2 + 18), 50, fill=(20, 20, 24, int(255 * a)), outline=(120, 120, 130, int(255 * a)), width=4)
    p = page(name, int(h * 1.3)); s = p.crop((int(p.width * 0.15), int(p.height * (0.05 + 0.15 * u)), int(p.width * 0.15 + w), int(p.height * (0.05 + 0.15 * u) + h)))
    im.paste(s, (int(cx - w / 2), int(y - h / 2)), Image.new('L', s.size, int(255 * a)))
def s_now(t, Tt, gt, pre):
    t1 = at('now', 'そして', pre); t2 = at('now', 'だれでも', pre); t3 = at('now', '最初に', pre)
    if t < t1:
        im = base('bein.jpg', t, t1, 0.75, z0=1.0, z1=1.15, blue=0.1, sat=0.7)
        fact(im, 'イェール大学 バイネキ図書館で 保管（MS 408）', appear(t, 0.1), 0, 940, 52, WHITE, INK, center=True)
        return finish(im, gt, caption=cap('bein'))
    im = base('herb1.jpg', t - t1, Tt - t1, 0.3, blur=4, z0=1.2, z1=1.3)
    phone(im, 560, 560, 820, appear(t, t1 + 0.3, 0.6), 'text1.jpg', (t - t1) / max(1, Tt - t1))
    fact(im, '2020年 全ページを ネットで公開', appear(t, t1), 980, 300, 58, WHITE, TEAL)
    if t > t2: fact(im, 'だれでも スマホで見られる', appear(t, t2), 980, 480, 58, WHITE, INK)
    if t > t3: alpha_text(im, (1400, 720), '最初に読むのは', Mi(70), PALE, appear(t, t3), sw=4); alpha_text(im, (1400, 860), 'あなた かも', Mi(110), RED2, appear(t, t3 + 0.6), sw=5)
    return finish(im, gt, caption=cap('herb1'), src='イェール大学のデジタル図書館（2020年公開）')
def s_outro(t, Tt, gt, pre):
    im = base('text1.jpg', t, Tt, 0.28, blur=2, z0=1.3, z1=1.4, sat=0.6)
    alpha_text(im, (W / 2, 110), '約600年前の紙に 3万8000語', Mi(66), PALE, appear(t, at('outro', 'ヴォイニッチ', pre)), sw=4)
    alpha_text(im, (W / 2, 210), 'なのに まだ 1語も読めない', Mi(72), RED2, appear(t, at('outro', 'なのに', pre)), sw=4)
    alpha_text(im, (W / 2, 350), 'あなたは 何だと思う？', Mi(72), INK, appear(t, at('outro', 'あなたは', pre)), sw=4)
    for i, (k, s, col) in enumerate((('一、', '暗号', TEAL), ('二、', '知らない言葉', BLUE), ('三、', '意味のない でたらめ', SEPIA))):
        S.card(im, 460, 430 + i * 150, 1000, 120, i + 1, s, appear(t, at('outro', k, pre), 0.4), col=col)
    alpha_text(im, (W / 2, 975), '番号で コメントしてね', Mi(56), ICE, appear(t, at('outro', '番号', pre)), sw=3)
    return finish(im, gt, caption=cap('text1'))
def s_end(t, Tt, gt, pre):
    im = base('astro1.jpg', t, Tt, 0.32, z0=1.2, z1=1.25, blur=8); im = vignette(im, 0.6)
    S.endscreen(im, gt, appear(t, 0.0, 0.6)); return im
ORDER = [('hook', s_hook, 0.15, 0.5), ('title', s_title, 0.3, 0.6), ('q1', s_q1, 0.3, 1.6), ('date', s_date, 0.3, 1.0), ('text', s_text, 0.3, 0.8), ('rh', s_rh, 0.3, 0.6),
         ('quirk', s_quirk, 0.3, 1.0), ('pics', s_pics, 0.3, 0.8), ('now', s_now, 0.3, 0.8), ('outro', s_outro, 0.3, 1.0)]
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
            for j, u in enumerate((0.1, 0.3, 0.5, 0.7, 0.92)):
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
