"""くねくね：本編の場面（python3 kscn.py main [still [key]] / main 0|1）"""
import json, math, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
import prnd as R
from prnd import Fo, Fb, Mi, PALE, GOLD, RED, GREY, ICE, ctext, ease, fade, kb, fog, vignette, alpha_text
import sdraw as S
import kdraw as K
import pcont as C
G = '/home/claude/knk'; D = json.load(open(f'{G}/dur.json')); W, H = 1920, 1080
CAPS = json.load(open(f'{G}/ph/caps.json'))
WHITE = (245, 246, 250)
def at(key, sub, pre):
    s = C.NAR[key]; i = s.index(sub); return pre + D[key] * i / len(s)
def appear(t, t0, d=0.5): return ease((t - t0) / d)
def header(im, no, title, t):
    a = appear(t, 0.0, 0.6); d = ImageDraw.Draw(im, 'RGBA')
    d.rectangle((0, 0, W, 150), fill=(0, 0, 0, int(150 * a)))
    alpha_text(im, (70, 58), f'言い伝え その{no}', Fb(40), GOLD, a, anchor='lm', sw=0)
    alpha_text(im, (70, 112), title, Mi(54), PALE, a, anchor='lm', sw=0)
def bullet(im, x, y, txt, t, t0, f=None, col=PALE, anchor='lm'):
    a = appear(t, t0, 0.6)
    if a <= 0: return
    alpha_text(im, (x + (1 - a) * 30, y), txt, f or Mi(58), col, a, anchor=anchor)
def base(name, t, Tt, dark=0.62, **kw): return kb(name, W, H, t / max(Tt, 1), bright=dark, **kw).copy()
def cap(im, s): ImageDraw.Draw(im, 'RGBA').text((W - 24, 40), s, font=Fb(26), fill=(225, 228, 235), anchor='rm', stroke_width=2, stroke_fill=(0, 0, 0))
def finish(im, gt, fogk=0.2, caption=None, src=None):
    fog(im, gt, fogk); vignette(im, 0.8); d = ImageDraw.Draw(im, 'RGBA')
    if caption: cap(im, caption)
    if src: d.text((24, 1040), src, font=Fb(22), fill=(180, 185, 195), anchor='ls')
    R.note(d, W, H); return im
def C_(name): return CAPS[name]
ILL = '絵：うわさの姿のイメージ（実在のものではありません）'
def drawn(t, gt, fx=0.62, fh=210, dark=0.78, wig=1.0, fa=1.0, hz=0.42, shim=9):
    """絵の田んぼ＋遠くのくねくね（イメージ）＋陽炎のゆらぎ"""
    im = K.field(W, H, dark, hz); yb = H * hz + 18
    K.figure(im, W * fx, yb, fh, gt, fa, wig=wig)
    im = K.shimmer(im, H * hz - fh - 40, H * hz + 60, shim, gt)
    return im
def paddy(name, t, Tt, gt, dark=0.7, hz=0.45, amp=5, **kw):
    im = base(name, t, Tt, dark, blue=0.25, **kw); return K.shimmer(im, H * hz - 140, H * hz + 120, amp, gt)
# ---------- 各場面 ----------
def s_hook(t, Tt, gt, pre):
    if t < 0.3:   # 結果のチラ見せ：陽炎の中で揺れるもの
        im = drawn(t, gt + 3, 0.5, 420, 0.7, 1.4, hz=0.55, shim=14)
        ctext(ImageDraw.Draw(im), (W / 2, 150), '見てはいけない？', Mi(110), WHITE, sw=5); return finish(im, gt, 0.1)
    tw = at('hook', '白いもの', pre); tm = at('hook', 'それを', pre); tn = at('hook', 'なぜ', pre); ta = at('hook', '答えは', pre)
    if t < tw:
        im = paddy('paddy_wide.jpg', t, tw, gt, 0.85, hz=0.5, amp=4, z0=1.0, z1=1.1, cy0=0.5, cy1=0.45)
        alpha_text(im, (110, 220), '田んぼの', Mi(80), PALE, appear(t, 0.3, 0.3), anchor='lm')
        alpha_text(im, (110, 360), 'はるか向こう', Mi(120), WHITE, appear(t, at('hook', 'はるか', pre), 0.3), anchor='lm')
        return finish(im, gt, 0.08, caption=C_('paddy_wide.jpg'))
    if t < tm:
        im = drawn(t, gt, 0.72, 230 + 40 * (t - tw), 0.72, 1.1)
        alpha_text(im, (110, 760), '白いものが', Mi(80), PALE, appear(t, tw), anchor='lm')
        alpha_text(im, (110, 900), 'くねくねと揺れている', Mi(100), WHITE, appear(t, at('hook', 'くねくね', pre)), anchor='lm')
        return finish(im, gt, 0.12, caption=ILL)
    im = drawn(t, gt, 0.86, 330, 0.5, 1.2); im = im.filter(ImageFilter.GaussianBlur(2))
    alpha_text(im, (W / 2, 300), 'それを', Mi(80), PALE, appear(t, tm))
    alpha_text(im, (W / 2, 470), '見てはいけない', Mi(170), RED, appear(t, at('hook', '見ては', pre), 0.4), sw=4)
    alpha_text(im, (W / 2, 690), 'なぜなのか、知っていますか？', Mi(72), WHITE, appear(t, tn))
    a = appear(t, ta)
    if a > 0:
        d = ImageDraw.Draw(im, 'RGBA'); d.rounded_rectangle((W / 2 - 520, 820, W / 2 + 520, 940), 24, fill=(8, 10, 18, int(220 * a)), outline=GOLD + (int(255 * a),), width=4)
        alpha_text(im, (W / 2, 880), '答えは この動画の中で', Mi(64), GOLD, a, sw=0)
    return finish(im, gt, 0.2, caption=ILL)
def band(im, name, y, h, t, Tt, a=1.0, cy=0.45):
    src = R.photo(name, W, h, bright=0.8, blue=0.3, over=1.0); u = t / max(Tt, 1)
    x0 = (src.width - W) * (0.2 + 0.6 * u); yy = int((src.height - h) * cy)
    part = src.crop((int(x0), yy, int(x0) + W, yy + h)).copy()
    if a < 1: part = Image.blend(im.crop((0, y, W, y + h)), part, a)
    im.paste(part, (0, y))
    d = ImageDraw.Draw(im, 'RGBA'); d.line((0, y, W, y), fill=GOLD + (int(160 * a),), width=2); d.line((0, y + h, W, y + h), fill=GOLD + (int(160 * a),), width=2)
def s_title(t, Tt, gt, pre):
    im = R.darkbg(W, H, (16, 22, 36)).copy(); band(im, 'paddy_rows.jpg', 560, 330, t, Tt, appear(t, 0.0, 1.0), cy=0.4)
    alpha_text(im, (W / 2, 150), 'ネットで語りつがれる都市伝説', Mi(56), GREY, appear(t, 0.1), sw=0)
    alpha_text(im, (W / 2, 340), 'くねくね', Mi(200), WHITE, appear(t, at('title', '「くねくね', pre), 0.8))
    alpha_text(im, (W / 2, 960), '田んぼの向こうで揺れる 白いもの', Mi(64), PALE, appear(t, at('title', '都市伝説', pre), 0.6))
    return finish(im, gt, 0.18, caption=C_('paddy_rows.jpg'))
def s_where(t, Tt, gt, pre):
    th = at('where', '北海道', pre); tz = at('where', 'ぜんぶ', pre); tk = at('where', '国の広さ', pre); td = at('where', 'くねくねは', pre)
    if t < th:
        im = paddy('paddy_mtn.jpg', t, th, gt, 0.75, hz=0.3, amp=3, z0=1.0, z1=1.12)
        alpha_text(im, (110, 760), '舞台は', Mi(70), PALE, appear(t, 0.2), anchor='lm')
        alpha_text(im, (110, 900), '日本の 田んぼ', Mi(120), WHITE, appear(t, at('where', '日本の', pre)), anchor='lm')
        return finish(im, gt, 0.08, caption=C_('paddy_mtn.jpg'))
    if t < tk:
        im = R.darkbg(W, H, (12, 22, 40)).copy(); u = ease((t - th) / 2.0)
        P = S.worldmap(im, W * 0.38, H * 0.55, 34 + 10 * u, 37.5, 137.5, hi=('Japan',), hi_col=(60, 120, 70))
        S.pin(im, P, 43.06, 141.35, '北海道', gt, appear(t, th), col=ICE, side='r', size=56)
        S.pin(im, P, 32.8, 130.7, '九州', gt, appear(t, at('where', '九州', pre)), col=ICE, side='l', size=56)
        bullet(im, 1180, 420, '日本の田んぼ ぜんぶで', t, tz, Mi(50), PALE)
        bullet(im, 1180, 540, '約230万ha', t, at('where', '二百', pre), Mi(110), WHITE)
        return finish(im, gt, 0.04, src='田の面積 230万ha（農林水産省 令和7年耕地面積）／地図：Natural Earth')
    if t < td:
        im = R.darkbg(W, H, (14, 20, 34)).copy()
        K.jpmap_share(im, 200, 200, 640, (t - tk) / 2.0, appear(t, tk))
        alpha_text(im, (1350, 330), '国の広さの', Mi(64), PALE, appear(t, tk), sw=0)
        alpha_text(im, (1350, 500), '約6％', Mi(200), (130, 215, 120), appear(t, at('where', '六', pre)))
        alpha_text(im, (1350, 700), '100マスのうち 6マス', Fb(44), GREY, appear(t, at('where', '六', pre) + 0.5), sw=0)
        return finish(im, gt, 0.0, src='国土 約3,780万ha（国土地理院）に対する割合。目安')
    im = paddy('paddy_hill.jpg', t - td, Tt - td, gt, 0.7, hz=0.62, amp=4, z0=1.0, z1=1.12)
    bullet(im, 110, 230, 'どこか1つの場所ではなく', t, td, Mi(62), PALE)
    bullet(im, 110, 370, 'どこにでもある 田舎の田んぼに', t, at('where', 'どこにでも', pre), Mi(70), WHITE)
    bullet(im, 110, 500, '現れる…と言われている', t, at('where', '現れる', pre), Mi(70), GOLD)
    return finish(im, gt, 0.1, caption=C_('paddy_hill.jpg'))
def board(im, x, y, w, h, t, a, nl=8):
    """ネットの掲示板の画面（内容は伏せたイメージ）"""
    d = ImageDraw.Draw(im, 'RGBA')
    d.rounded_rectangle((x, y, x + w, y + h), 18, fill=(235, 236, 230, int(240 * a)), outline=(120, 120, 120, int(255 * a)), width=3)
    d.rectangle((x, y, x + w, y + 60), fill=(60, 70, 90, int(255 * a))); alpha_text(im, (x + 30, y + 30), '怖い話を書きこむ掲示板（イメージ）', Fb(30), PALE, a, anchor='lm', sw=0)
    for i in range(nl):
        k = fade(t * 3 - i)
        if k <= 0: continue
        yy = y + 100 + i * ((h - 130) / nl); d.rectangle((x + 30, yy, x + 30 + 220, yy + 18), fill=(40, 110, 60, int(200 * a * k)))
        L = int((w - 120) * (0.5 + 0.45 * math.sin(i * 2.3)) * k); d.rectangle((x + 30, yy + 30, x + 30 + L, yy + 46), fill=(90, 90, 90, int(170 * a * k)))
def s_origin(t, Tt, gt, pre):
    ti = at('origin', 'インターネット', pre); ts = at('origin', 'それから', pre)
    if t < ts:
        im = R.darkbg(W, H, (18, 20, 30)).copy()
        alpha_text(im, (W / 2, 110), '広まったのは 2000年代のはじめ', Mi(70), WHITE, appear(t, 0.2))
        board(im, 360, 220, 1200, 640, t - ti, appear(t, ti - 0.3))
        bullet(im, W / 2, 960, 'ネットの掲示板に書きこまれた 怖い話', t, at('origin', '掲示板', pre), Mi(60), GOLD, anchor='mm')
        return finish(im, gt, 0.03, src='Wikipedia「Kunekune (urban legend)」ほか（2001年ごろの書きこみが最初と言われる）')
    im = R.darkbg(W, H, (14, 20, 34)).copy(); d = ImageDraw.Draw(im, 'RGBA'); u = ease((t - ts) / 2.0)
    x0, x1, y = 260, 1660, 560; d.line((x0, y, x0 + (x1 - x0) * u, y), fill=GOLD + (255,), width=8)
    for yr, lab in ((2001, '2000年代のはじめ'), (2026, 'いま')):
        v = (yr - 2001) / 25; k = appear(t, ts + v * 1.6)
        if k <= 0: continue
        x = x0 + (x1 - x0) * v; d.ellipse((x - 22, y - 22, x + 22, y + 22), fill=GOLD + (int(255 * k),)); alpha_text(im, (x, y + 90), lab, Mi(52), PALE, k)
    alpha_text(im, (W / 2, 320), '20年以上', Mi(170), WHITE, appear(t, at('origin', '二十年', pre)))
    alpha_text(im, (W / 2, 860), 'いまも 語りつがれている', Mi(70), GOLD, appear(t, at('origin', 'いまも', pre)))
    return finish(im, gt, 0.03)
def s_l1(t, Tt, gt, pre):
    tk = at('l1', '季節は', pre); th = at('l1', '広い田んぼ', pre); tf = at('l1', '人のような', pre)
    if t < th:
        im = paddy('paddy_wide.jpg', t, th, gt, 0.8, hz=0.5, amp=4 + 3 * fade((t - tk) / 3), z0=1.05, z1=1.2, cy0=0.5, cy1=0.5)
        header(im, 1, '夏の昼に 現れる', t)
        bullet(im, 110, 330, '季節は 夏', t, tk, Mi(80), WHITE)
        bullet(im, 110, 470, 'よく晴れた 暑い昼', t, at('l1', 'よく晴れた', pre), Mi(80), GOLD)
        return finish(im, gt, 0.05, caption=C_('paddy_wide.jpg'))
    im = drawn(t, gt, 0.66, 200 + 30 * fade((t - th) / 6), 0.8, 0.8)
    header(im, 1, '夏の昼に 現れる', t)
    bullet(im, 110, 760, 'はるか向こうに 白くて細いもの', t, th + 0.6, Mi(64), WHITE)
    bullet(im, 110, 880, '人の形？ 紙の人形？ うすい布？', t, tf, Mi(64), GOLD)
    return finish(im, gt, 0.08, caption=ILL)
def s_l2(t, Tt, gt, pre):
    tk = at('l2', 'その白い', pre); tb = at('l2', 'でも', pre)
    if t < tb:
        im = drawn(t, gt, 0.5, 380, 0.75, 1.5, hz=0.55, shim=6)
        header(im, 2, '風がないのに 動く', t)
        bullet(im, 110, 300, 'くねくね くねくね', t, at('l2', 'くねくね', pre), Mi(90), WHITE)
        bullet(im, 110, 430, 'まるで 踊っているように', t, at('l2', 'まるで', pre), Mi(64), GOLD)
        return finish(im, gt, 0.06, caption=ILL)
    im = base('paddy_close.jpg', t - tb, Tt - tb, 0.7, blue=0.3, z0=1.0, z1=1.08)
    header(im, 2, '風がないのに 動く', t)
    bullet(im, 110, 330, 'まわりの稲は 少しも揺れていない', t, tb + 0.3, Mi(68), WHITE)
    a = appear(t, at('l2', '風は', pre))
    if a > 0:
        d = ImageDraw.Draw(im, 'RGBA'); d.rounded_rectangle((W / 2 - 520, 850, W / 2 + 520, 990), 24, fill=(8, 10, 18, int(220 * a)), outline=GOLD + (int(255 * a),), width=4)
        alpha_text(im, (W / 2, 920), '風は ふいていない', Mi(80), GOLD, a, sw=0)
    return finish(im, gt, 0.02, caption=C_('paddy_close.jpg'))
def s_rh(t, Tt, gt, pre):
    im = drawn(t, gt, 0.6, 260, 0.35, 1.0); im = im.filter(ImageFilter.GaussianBlur(5))
    alpha_text(im, (W / 2, 420), 'でも、本当に怖いのは', Mi(100), PALE, appear(t, 0.1, 0.5))
    alpha_text(im, (W / 2, 620), 'ここから', Mi(150), RED, appear(t, at('rh', 'ここから', pre), 0.5), sw=4)
    return finish(im, gt, 0.35, caption=ILL)
def s_l3(t, Tt, gt, pre):
    tf = at('l3', '遠くから', pre); tc = at('l3', 'でも', pre); tw = at('l3', 'わかってしまう', pre); td = at('l3', 'だから', pre)
    if t < tc:
        im = drawn(t, gt, 0.65, 120, 0.78, 1.0)
        header(im, 3, 'わかってはいけない', t)
        bullet(im, 110, 760, '遠くから ながめるだけなら', t, tf, Mi(64), PALE)
        bullet(im, 110, 890, '大丈夫', t, at('l3', '大丈夫', pre), Mi(100), WHITE)
        return finish(im, gt, 0.08, caption=ILL)
    if t < td:
        u = fade((t - tc) / max(0.1, td - tc)); im = drawn(t, gt, 0.74, 140 + 520 * u ** 1.5, 0.75 - 0.35 * u, 1.0 + 0.6 * u, hz=0.42 + 0.3 * u, shim=9 + 8 * u)
        im = im.filter(ImageFilter.GaussianBlur(4 * u))
        header(im, 3, 'わかってはいけない', t)
        bullet(im, 110, 300, '近づいたり 目をこらしたりして', t, tc + 0.3, Mi(60), PALE)
        bullet(im, 110, 430, '「それが何か」わかってしまうと', t, at('l3', 'それが何', pre), Mi(66), WHITE)
        bullet(im, 110, 580, 'もう 元にはもどれない', t, at('l3', 'もう', pre), Mi(96), RED)
        return finish(im, gt, 0.12 + 0.2 * u, caption=ILL)
    im = R.darkbg(W, H, (10, 12, 20)).copy()
    alpha_text(im, (W / 2, 400), 'だから くねくねは', Mi(80), PALE, appear(t, td))
    alpha_text(im, (W / 2, 600), '「見てはいけない」', Mi(170), RED, appear(t, at('l3', '「見て', pre)), sw=4)
    return finish(im, gt, 0.3)
def s_l3b(t, Tt, gt, pre):
    tu = at('l3b', '田んぼではなく', pre); tt = at('l3b', '白い布', pre)
    if t < tu:
        im = K.field(W, H, 0.6); K.figure(im, W * 0.4, H * 0.42 + 18, 260, gt, 1.0); K.figure(im, W * 0.62, H * 0.42 + 18, 260, gt + 1.3, 1.0, col=(25, 25, 30))
        im = K.shimmer(im, H * 0.42 - 300, H * 0.42 + 60, 8, gt)
        bullet(im, 110, 780, '話によっては', t, 0.2, Mi(60), PALE)
        bullet(im, 110, 900, '白ではなく 黒いものも', t, at('l3b', '白ではなく', pre), Mi(80), WHITE)
        return finish(im, gt, 0.08, caption=ILL)
    if t < tt:
        im = K.sea(W, H, 0.75); K.figure(im, W * 0.68, H * 0.45 + 10, 200, gt, 0.85); im = K.shimmer(im, H * 0.45 - 240, H * 0.45 + 60, 8, gt)
        bullet(im, 110, 420, '田んぼではなく', t, tu, Mi(70), PALE)
        bullet(im, 110, 570, '海の上に 現れる話も', t, at('l3b', '海の上', pre), Mi(96), WHITE)
        return finish(im, gt, 0.15, caption=ILL)
    im = R.darkbg(W, H, (18, 20, 30)).copy(); d = ImageDraw.Draw(im, 'RGBA')
    for i in range(7):   # 風になびく白い布（反物）のイメージ
        y = 300 + i * 9
        pts = [(560 + x, y + 70 * math.sin(x / 140 + gt * 2.0 + i * 0.05) + x * 0.15) for x in range(0, 820, 20)]
        d.line(pts, fill=(235, 236, 240, 200), width=14)
    alpha_text(im, (W / 2, 120), '白い布のような姿から', Mi(64), PALE, appear(t, tt))
    alpha_text(im, (W / 2, 720), '昔の「タンモノ様」', Mi(110), WHITE, appear(t, at('l3b', '昔の', pre)))
    alpha_text(im, (W / 2, 880), '布の言い伝えと 結びつけて語られることも', Mi(58), GOLD, appear(t, at('l3b', '布の', pre)))
    return finish(im, gt, 0.1, caption='絵：布のイメージ', src='参考：Wikipedia「Kunekune (urban legend)」')
def s_quiz(t, Tt, gt, pre):
    ts = at('quiz', '一、', pre)
    im = drawn(t, gt, 0.75, 220, 0.4, 1.0); im = im.filter(ImageFilter.GaussianBlur(4))
    alpha_text(im, (W / 2, 120), 'くねくねの正体は どれ？', Mi(84), WHITE, appear(t, at('quiz', 'くねくねの', pre)))
    S.card(im, 260, 300, 1400, 150, 1, '田んぼの かかし', appear(t, ts), col=GOLD)
    S.card(im, 260, 500, 1400, 150, 2, '鳥よけの 白い布やテープ', appear(t, at('quiz', '二、', pre)), col=GOLD)
    S.card(im, 260, 700, 1400, 150, 3, '夏の暑さが見せる まぼろし', appear(t, at('quiz', '三、', pre)), col=GOLD)
    if t < ts: alpha_text(im, (W / 2, 560), 'あなたも 考えてみて', Mi(96), PALE, appear(t, 0.1) * (1 - appear(t, ts - 0.4, 0.4)))
    return finish(im, gt, 0.12, caption=ILL)
def s_why1(t, Tt, gt, pre):
    tk = at('why1', '田んぼには', pre); tf = at('why1', '鳥よけ', pre); tt = at('why1', '遠くから見る', pre)
    if t < tk:
        im = R.darkbg(W, H, (14, 20, 34)).copy()
        alpha_text(im, (W / 2, 420), '正体の候補として', Mi(70), PALE, appear(t, 0.2))
        alpha_text(im, (W / 2, 600), 'よく言われるのが この3つ', Mi(96), WHITE, appear(t, at('why1', 'よく', pre)))
        return finish(im, gt, 0.05, src='Wikipedia「Kunekune (urban legend)」、ニコニコ大百科「くねくね」')
    if t < tf:
        im = base('scarecrow.jpg', t - tk, tf - tk, 0.8, blue=0.15, z0=1.0, z1=1.5, cx0=0.5, cx1=0.47, cy0=0.5, cy1=0.4)
        bullet(im, 110, 880, '①田んぼの かかし', t, at('why1', 'かかし', pre), Mi(84), WHITE)
        return finish(im, gt, 0.03, caption=C_('scarecrow.jpg'))
    im = base('flags.jpg', t - tf, Tt - tf, 0.8, blue=0.15, z0=1.0, z1=1.25, cx0=0.5, cx1=0.55, cy0=0.4, cy1=0.35)
    bullet(im, 110, 260, '②鳥よけの 旗やテープ', t, tf, Mi(84), WHITE)
    bullet(im, 110, 880, '遠くから見ると 人の形にも見える', t, tt, Mi(66), GOLD)
    return finish(im, gt, 0.03, caption=C_('flags.jpg'))
def s_why2(t, Tt, gt, pre):
    tg = at('why2', '地面の温度', pre); ta = at('why2', '熱い地面', pre); tl = at('why2', '光が', pre); ts = at('why2', 'すると', pre); tk = at('why2', 'これが', pre)
    if t < ta:
        im = base('haze.jpg', t, ta, 0.8, blue=0.1, z0=1.0, z1=1.1)
        im = K.shimmer(im, H * 0.35, H * 0.7, 6, gt)
        bullet(im, 110, 250, '③そして もう1つ', t, 0.2, Mi(70), PALE)
        bullet(im, 110, 420, '夏の晴れた昼 地面は', t, at('why2', '夏の', pre), Mi(70), WHITE)
        bullet(im, 110, 590, '50℃をこえることも', t, at('why2', '五十度', pre), Mi(120), (255, 140, 120))
        return finish(im, gt, 0.02, caption=C_('haze.jpg'), src='路面が50℃をこえることも：福岡管区気象台「はれるんマガジン」')
    if t < ts:
        im = R.darkbg(W, H, (14, 20, 34)).copy()
        K.hazediagram(im, gt, (t - tl) / 2.5, appear(t, ta), show_temp=appear(t, ta + 0.5))
        alpha_text(im, (W / 2, 90), '地面の近くの空気と 上の空気で 温度がちがう', Mi(54), PALE, appear(t, ta + 0.3))
        alpha_text(im, (W / 2, 190), '→ 光が 曲がって進む', Mi(70), ICE, appear(t, tl))
        return finish(im, gt, 0.0, src='図：しくみを簡単にしたもの（曲がり方は大げさにかいています）')
    im = paddy('paddy_wide.jpg', t - ts, Tt - ts, gt, 0.85, hz=0.5, amp=4 + 10 * appear(t, ts, 1.5), z0=1.3, z1=1.5, cy0=0.5, cy1=0.5)
    bullet(im, 110, 230, '遠くの景色が', t, ts, Mi(70), PALE)
    bullet(im, 110, 380, 'ゆらゆら くねくね', t, at('why2', 'ゆらゆら', pre), Mi(110), WHITE)
    a = appear(t, tk)
    if a > 0:
        d = ImageDraw.Draw(im, 'RGBA'); d.rounded_rectangle((W / 2 - 400, 850, W / 2 + 400, 1000), 24, fill=(8, 10, 18, int(220 * a)), outline=GOLD + (int(255 * a),), width=4)
        alpha_text(im, (W / 2, 925), 'これが「陽炎」', Mi(90), GOLD, a, sw=0)
    return finish(im, gt, 0.02, caption=C_('paddy_wide.jpg') + '（ゆらぎは加工で表現）')
def s_why3(t, Tt, gt, pre):
    tl = at('why3', '熱い空気の層', pre); td = at('why3', 'だから', pre); tw = at('why3', '暑さで', pre)
    if t < tl:
        im = base('road.jpg', t, tl, 0.85, blue=0.1, z0=1.0, z1=1.12)
        im = K.shimmer(im, H * 0.4, H * 0.62, 5, gt)
        bullet(im, 110, 250, '道路の先の 水たまり＝逃げ水', t, 0.3, Mi(70), WHITE)
        bullet(im, 110, 390, 'これも 同じしくみ', t, at('why3', '同じ', pre), Mi(80), GOLD)
        return finish(im, gt, 0.02, caption=C_('road.jpg'))
    if t < td:
        im = R.darkbg(W, H, (14, 20, 34)).copy(); gy = K.hazediagram(im, gt, 1.0, 1.0, show_temp=0.0)
        d = ImageDraw.Draw(im, 'RGBA'); a = appear(t, tl + 0.3)
        # 人のシルエット（大人）と、ひざ〜腰の高さの帯
        px = 620; hp = 560; d.ellipse((px - 34, gy - hp, px + 34, gy - hp + 70), fill=(200, 205, 215, int(230 * a)))
        d.rounded_rectangle((px - 50, gy - hp + 75, px + 50, gy - hp * 0.47), 30, fill=(200, 205, 215, int(230 * a)))
        d.rectangle((px - 44, gy - hp * 0.5, px - 6, gy), fill=(200, 205, 215, int(230 * a))); d.rectangle((px + 6, gy - hp * 0.5, px + 44, gy), fill=(200, 205, 215, int(230 * a)))
        k = appear(t, at('why3', 'ひざ', pre)); y0, y1 = gy - hp * 0.52, gy - hp * 0.28
        d.rectangle((0, y0, W, y1), outline=(255, 140, 120, int(255 * k)), width=5)
        alpha_text(im, (1300, (y0 + y1) / 2), 'ひざ〜腰の高さまで', Mi(64), (255, 160, 140), k)
        alpha_text(im, (W / 2, 110), '熱い空気の層', Mi(80), WHITE, a)
        return finish(im, gt, 0.0, src='福岡管区気象台「はれるんマガジン」（逃げ水）。図は簡単にしたもの')
    if t < tw:
        im = drawn(t, gt, 0.6, 220, 0.8, 1.0)
        bullet(im, 110, 260, '「夏の 晴れた昼」に現れる', t, td + 0.3, Mi(70), WHITE)
        bullet(im, 110, 400, 'とても よくできた話', t, at('why3', 'とても', pre), Mi(90), GOLD)
        return finish(im, gt, 0.06, caption=ILL)
    im = base('paddy_close.jpg', t - tw, Tt - tw, 0.6, blue=0.2, z0=1.1, z1=1.25, blur=2)
    bullet(im, 110, 330, '暑さで 体の水分が足りなくなると', t, tw, Mi(64), PALE)
    bullet(im, 110, 480, 'ないものが 見えることも', t, at('why3', 'ないもの', pre), Mi(90), WHITE)
    return finish(im, gt, 0.04, caption=C_('paddy_close.jpg'), src='熱中症・脱水によるまぼろし説：Wikipedia「Kunekune (urban legend)」')
def s_now(t, Tt, gt, pre):
    tb = at('now', '田んぼの広さ', pre); ts = at('now', 'それでも', pre); tg = at('now', '田んぼは、', pre)
    if t < tb:
        im = paddy('paddy_mtn.jpg', t, tb, gt, 0.85, hz=0.3, amp=2, z0=1.12, z1=1.0)
        alpha_text(im, (W / 2, 160), 'いま、日本の田んぼは？', Mi(84), WHITE, appear(t, 0.1)); return finish(im, gt, 0.02, caption=C_('paddy_mtn.jpg'))
    if t < ts:
        im = R.darkbg(W, H, (14, 20, 34)).copy(); d = ImageDraw.Draw(im, 'RGBA'); u = appear(t, tb, 1.2)
        alpha_text(im, (W / 2, 110), '田んぼの広さは 少しずつへっている', Mi(64), PALE, appear(t, tb))
        for i, (lab, v) in enumerate((('前の年', 231.9), ('令和7年', 230.0))):
            x = 420 + i * 1080; hgt = 600 * v / 240 * u; d.rectangle((x - 140, 900 - hgt, x + 140, 900), fill=(110, 190, 100, 235))
            alpha_text(im, (x, 960), lab, Mi(50), PALE, u, sw=0); alpha_text(im, (x, 860 - hgt), f'{v:.1f}万ha', Fb(56), WHITE, u)
        a = appear(t, at('now', '一年で', pre))
        if a > 0:
            d.rounded_rectangle((W / 2 - 330, 500, W / 2 + 330, 620), 24, fill=(8, 10, 18, int(220 * a)), outline=GOLD + (int(255 * a),), width=4)
            alpha_text(im, (W / 2, 560), '1年で 約1万9千ha へった', Mi(56), GOLD, a, sw=0)
        return finish(im, gt, 0.0, src='農林水産省「令和7年耕地面積」（田 230万ha、前年より1万9千ha減）')
    if t < tg:
        im = base('paddy_rows.jpg', t - ts, tg - ts, 0.85, blue=0.05, z0=1.0, z1=1.15)
        bullet(im, 110, 250, 'それでも 夏になると', t, ts, Mi(66), PALE)
        bullet(im, 110, 390, '日本中で 稲が青くのびていく', t, at('now', '日本中', pre), Mi(78), WHITE)
        return finish(im, gt, 0.0, caption=C_('paddy_rows.jpg'))
    im = base('paddy_hill.jpg', t - tg, Tt - tg, 0.8, blue=0.1, z0=1.12, z1=1.0)
    bullet(im, 110, 250, '田んぼは だれかが', t, tg, Mi(66), PALE)
    bullet(im, 110, 390, '大切に育てている場所', t, at('now', '大切', pre), Mi(80), WHITE)
    a = appear(t, at('now', '見つけても', pre))
    if a > 0:
        d = ImageDraw.Draw(im, 'RGBA'); d.rounded_rectangle((W / 2 - 520, 840, W / 2 + 520, 980), 24, fill=(8, 10, 18, int(220 * a)), outline=GOLD + (int(255 * a),), width=4)
        alpha_text(im, (W / 2, 910), '勝手に 入らないでね', Mi(80), GOLD, a, sw=0)
    return finish(im, gt, 0.0, caption=C_('paddy_hill.jpg'))
def s_outro(t, Tt, gt, pre):
    tn = at('outro', 'その正体', pre); th = at('outro', '夏の昼', pre); tq = at('outro', 'では', pre); ta = at('outro', 'もし', pre)
    if t < th:
        im = drawn(t, gt, 0.62, 230, 0.7, 1.0)
        bullet(im, 110, 230, 'その正体は', t, tn, Mi(64), PALE)
        for i, (s, key) in enumerate((('かかし？', 'かかしか'), ('布？', '布か'), ('夏の空気の まぼろし？', 'まぼろし'))):
            bullet(im, 110 + i * 0, 380 + i * 130, s, t, at('outro', key, pre) - 0.3, Mi(76), WHITE if i < 2 else GOLD)
        return finish(im, gt, 0.08, caption=ILL)
    if t < tq:
        im = base('paddy_wide.jpg', t - th, tq - th, 0.9, blue=0.0, z0=1.0, z1=1.08)
        d = ImageDraw.Draw(im, 'RGBA'); a = appear(t, th)
        d.rounded_rectangle((W / 2 - 640, 760, W / 2 + 640, 990), 24, fill=(8, 10, 18, int(220 * a)), outline=GOLD + (int(255 * a),), width=4)
        alpha_text(im, (W / 2, 820), '夏の昼に 田んぼの道を歩くときは', Mi(56), PALE, a, sw=0)
        alpha_text(im, (W / 2, 920), '帽子と 水を 忘れずに', Mi(84), GOLD, appear(t, at('outro', '帽子', pre)), sw=0)
        return finish(im, gt, 0.0, caption=C_('paddy_wide.jpg'))
    im = drawn(t, gt, 0.7, 240, 0.45, 1.1); im = im.filter(ImageFilter.GaussianBlur(3))
    alpha_text(im, (W / 2, 110), '最後に、あなたに質問', Mi(60), PALE, appear(t, tq))
    alpha_text(im, (110, 300), 'くねくねを 見つけたら', Mi(76), PALE, appear(t, ta), anchor='lm')
    alpha_text(im, (110, 470), '目をこらして 見てみたい？', Mi(110), WHITE, appear(t, at('outro', '目をこらして', pre)), anchor='lm')
    d = ImageDraw.Draw(im, 'RGBA')
    for i, s in enumerate(['見てみたい', '見ない']):
        a = appear(t, at('outro', '目をこらして', pre) + 1.0 + i * 0.3)
        if a > 0:
            x = 110 + i * 420; d.rounded_rectangle((x, 660, x + 380, 760), 20, fill=(10, 12, 20, int(220 * a)), outline=GOLD + (int(255 * a),), width=4); ctext(d, (x + 190, 710), s, Mi(50), PALE + (int(255 * a),))
    bullet(im, 110, 880, 'コメントで教えてください', t, at('outro', 'コメント', pre), Fo(44), PALE)
    return finish(im, gt, 0.2, caption=ILL)
def s_end(t, Tt, gt, pre):
    im = base('paddy_mtn.jpg', t, Tt, 0.35, z0=1.2, z1=1.25, blur=8); im = vignette(im, 0.6)
    S.endscreen(im, gt, appear(t, 0.0, 0.6)); return im
ORDER = [('hook', s_hook, 0.15, 0.6), ('title', s_title, 0.4, 0.8), ('where', s_where, 0.4, 0.8), ('origin', s_origin, 0.4, 0.8), ('l1', s_l1, 0.6, 0.6),
         ('l2', s_l2, 0.6, 0.6), ('rh', s_rh, 0.3, 0.6), ('l3', s_l3, 0.6, 1.0), ('l3b', s_l3b, 0.4, 0.8), ('quiz', s_quiz, 0.4, 2.0), ('why1', s_why1, 0.4, 0.6),
         ('why2', s_why2, 0.4, 0.8), ('why3', s_why3, 0.3, 0.8), ('now', s_now, 0.5, 0.8), ('outro', s_outro, 0.4, 1.2)]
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
            for j, u in enumerate((0.2, 0.45, 0.7, 0.95)):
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
